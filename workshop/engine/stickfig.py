"""Build a reel with the novitckii /stick-figure engine (workshop/animation-skills, MIT) using OUR voice and timings,
because its own voice/alignment packages (kokoro-onnx, sherpa-onnx, soundfile) can't be installed in this environment.

    python3 engine/stickfig.py <reel-folder>          # reel = a copy of animation-skills/skills/stick-figure/engine/template
    AUDIO_ONLY=1 ...                                   # remix sound only

Steps: script.json -> engine/voice.py narrator (one take per sentence, natural gaps) -> estimated word times
(audio/words_new.json; first take becomes words_ref.json, later takes warp the shots) -> the reel's audio.py (music+SFX)
-> render.js segments (Playwright, global) -> concat -> mux at -14 LUFS -> <reel>/<name>.mp4
"""
import json, os, shutil, subprocess, sys, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import voice
ENGINE = os.path.join(os.path.dirname(HERE), "animation-skills", "skills", "stick-figure", "engine")

def main(reel):
    reel = os.path.abspath(reel); name = os.path.basename(reel); os.chdir(reel); os.makedirs("audio", exist_ok=True)
    script = json.load(open("script.json"))
    swaps = json.load(open("captions.json")) if os.path.exists("captions.json") else {}   # caption text swaps, e.g. "twenty five" -> "25"
    if not os.path.exists("audio/vo.wav") or os.environ.get("NEW_VOICE"):
        parts = []; words = []; t = 0.0; gap = np.zeros(int(0.16 * voice.SR))
        for li, sent in enumerate(script):
            a = voice.speak(sent, "narrator"); L = len(a) / voice.SR
            cap = sent
            for k, v in swaps.items(): cap = cap.replace(k, v)
            ws = cap.split(); wt = [len(w) + 2.5 for w in ws]; tot = sum(wt); c = t
            for w, x in zip(ws, wt):
                d = L * 0.95 * x / tot; words.append({"w": w, "s": round(c, 3), "e": round(c + d, 3), "line": li}); c += d
            parts += [a, gap]; t += L + len(gap) / voice.SR
        vo = np.concatenate(parts)
        with wave.open("audio/vo.wav", "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(voice.SR); w.writeframes((np.clip(vo, -1, 1) * 32767).astype(np.int16).tobytes())
        json.dump(words, open("audio/words_new.json", "w"), indent=0)
    words = json.load(open("audio/words_new.json")); dur = words[-1]["e"] + 0.3
    if not os.path.exists("audio/words_ref.json"): shutil.copy("audio/words_new.json", "audio/words_ref.json")
    old = json.load(open("audio/words_ref.json"))
    assert len(old) == len(words), "script changed since the shots were timed: delete audio/words_ref.json and re-time web/shots.js"
    clean = [[old[0]["s"], words[0]["s"]]]
    for o, n in zip(old[1:], words[1:]):
        if o["s"] > clean[-1][0] + 1e-3 and n["s"] > clean[-1][1] + 1e-3: clean.append([o["s"], n["s"]])
    json.dump({"anchors": clean, "old_end": old[-1]["e"], "new_end": dur}, open("audio/warp.json", "w"))
    open("web/words.js", "w").write("const WORDS=" + json.dumps(words) + ";")
    open("web/warp.js", "w").write("window.WARP=" + json.dumps(json.load(open("audio/warp.json"))) + ";")
    env = dict(os.environ, PYTHONPATH=os.path.join(HERE, "shim"))
    subprocess.run([sys.executable, "audio.py"], check=True, env=env)
    if os.environ.get("AUDIO_ONLY") != "1" or not os.path.exists("silent.mp4"):
        shutil.rmtree("seg", ignore_errors=True); os.makedirs("seg")
        n = open("web/shots.js").read().count("SHOTS.push"); workers = int(os.environ.get("WORKERS", "2"))
        nenv = dict(os.environ, NODE_PATH=subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip())
        procs = []
        for w in range(workers):
            ids = ",".join(str(i) for i in range(w, n, workers))
            if ids: procs.append(subprocess.Popen(["node", os.path.join(ENGINE, "tools", "render.js"), "segments", ids],
                                                  stdout=open(f"seg/log{w}.txt", "w"), stderr=subprocess.STDOUT, env=nenv))
        for p in procs: p.wait()
        segs = sorted(f for f in os.listdir("seg") if f.startswith("shot_") and f.endswith(".mp4"))
        assert len(segs) == n, f"a shot failed to render, see {reel}/seg/log*.txt"
        open("seg/list.txt", "w").write("".join(f"file '{reel}/seg/{f}'\n" for f in segs))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "seg/list.txt", "-c", "copy", "silent.mp4"], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "silent.mp4", "-i", "audio/mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-af", "alimiter=limit=0.8:attack=2:release=60,loudnorm=I=-14:TP=-1.5:LRA=9", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-shortest", "-movflags", "+faststart", name + ".mp4"], check=True)
    print("done:", os.path.join(reel, name + ".mp4"))

if __name__ == "__main__": main(sys.argv[1])
