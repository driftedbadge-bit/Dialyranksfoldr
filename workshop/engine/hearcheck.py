"""hearcheck.py - hear the narration BEFORE rendering (2026-12-19 23:29 UTC run).

    python3 engine/hearcheck.py <slug> <PART>        (run from workshop/; ~1 min)

Why: twice today eyescheck (which runs on the FINISHED render) caught a misheard word ("then a squeeze" -> "then I
squeeze", "strokes stopped" -> "stroke stopped") and each catch cost a full 10-20 min re-render. This synthesizes only
the narrator lines with voice.speak (same voices / hook pace / say= voices as film2), writes one 16 kHz wav with short
gaps, transcribes it with the same whisper.cpp model eyescheck uses, and compares word by word with eyescheck's own
norm() + homophone rule. FAIL = a word a viewer would hear wrong -> reword (or pron=) BEFORE run.py, then render once.
It does not replace eyescheck on the final mp4 (the mix, sfx and ducking can still mask words); it moves most fixes to
before the render. Needs eyes_setup.sh (whisper-cli + ~/.cache/eyes/models/ggml-small.en.bin).
"""
import sys, os, re, wave, difflib, subprocess, tempfile, shutil, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np


def alone(a, td, model, words):
    """Transcribe one line's clip on its own (0.5 s padding); True when every missing word is heard there."""
    import voice, eyescheck
    pad = np.zeros(int(0.5 * voice.SR))
    raw, w16 = os.path.join(td, "l.wav"), os.path.join(td, "l16.wav")
    with wave.open(raw, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(voice.SR)
        w.writeframes((np.clip(np.concatenate([pad, a, pad]), -1, 1) * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-ar", "16000", "-ac", "1", w16], check=True)
    r = subprocess.run(["whisper-cli", "-m", model, "-f", w16, "-np", "-nt"], capture_output=True, text=True)
    heard = eyescheck.norm(r.stdout)
    return bool(words) and all(w in heard for w in words)


def main():
    slug, part = sys.argv[1], str(sys.argv[2])
    from stories import STORIES
    import voice, eyescheck
    S = [s for s in STORIES if s["slug"] == slug and str(s.get("part", 1)) == part]
    if not S: print("no story", slug, part); sys.exit(2)
    S = S[0]
    voice.PRON.clear(); voice.PRON.update({k.lower(): v for k, v in S.get("pron", {}).items()})
    model = os.path.expanduser("~/.cache/eyes/models/ggml-small.en.bin")
    if not (shutil.which("whisper-cli") and os.path.exists(model)):
        subprocess.run(["bash", os.path.join(os.path.dirname(os.path.abspath(__file__)), "eyes_setup.sh")], check=False)
    lines, clips, line_audio = [], [], []
    gap = np.zeros(int(0.45 * voice.SR))
    for sh in S["shots"]:
        for k in ("hook", "text", "say"):
            t = sh.get(k)
            if not t: continue
            if k == "hook": a = voice.speak(t, "narrator", voice.HOOK_SPEED)
            elif k == "say":
                a = voice.speak(t, sh.get("voice", "monster"))
                if sh.get("radio"): a = voice.radio(a)
                if sh.get("muffle"): a = voice.muffled(a, 1.0 if sh["muffle"] is True else float(sh["muffle"]))
            else:
                # film2 reads the part after a "..." slower (REVEAL_SPEED); do the same so whisper hears that delivery
                parts = [p for p in re.split(r"\.\.\.|…", t) if p.strip()]
                a = np.concatenate([np.concatenate([voice.speak(p, "narrator", voice.REVEAL_SPEED if i else None), gap[:4000]])
                                    for i, p in enumerate(parts)])
            lines.append(t); clips += [a, gap]; line_audio.append(a)
    audio = np.concatenate(clips)
    td = tempfile.mkdtemp()
    raw, w16 = os.path.join(td, "n.wav"), os.path.join(td, "n16.wav")
    with wave.open(raw, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(voice.SR)
        w.writeframes((np.clip(audio, -1, 1) * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-ar", "16000", "-ac", "1", w16], check=True)
    subprocess.run(["whisper-cli", "-m", model, "-f", w16, "-oj", "-of", os.path.join(td, "t"), "-np"],
                   capture_output=True, text=True)
    tr = json.load(open(os.path.join(td, "t.json")))
    heard_txt = " ".join(s["text"] for s in tr.get("transcription", []))
    script = eyescheck.norm(" ".join(voice.clean(l) for l in lines))
    heard = eyescheck.norm(heard_txt)
    sm = difflib.SequenceMatcher(a=script, b=heard, autojunk=False)
    fails, notes = [], []
    owner = []
    for i, l in enumerate(lines):
        owner += [i] * len(eyescheck.norm(voice.clean(l)))
    ph = lambda ws: re.sub(r"[ˈˌ\s.,?!]", "", voice.phonemize(" ".join(ws)))
    for op, a0, a1, b0, b1 in sm.get_opcodes():
        if op == "equal" or (op == "insert" and a0 == len(script)): continue
        if op == "replace":
            try:
                if ph(script[a0:a1]) == ph(heard[b0:b1]): continue
            except Exception: pass
        ctx = " ".join(script[max(0, a0 - 4):a1 + 3])
        # 2026-12-29 19:29: whisper sometimes drops a word that repeats nearby ("... back seat. Feet down ..." in Feet Up)
        # although it is spoken. Re-hear the line that owns the word on its own; if it is heard there, it is a whisper
        # context drop, not a voice error (still printed as a NOTE so a run can look at it).
        li = owner[a0] if a0 < len(owner) else None
        if li is not None and alone(line_audio[li], td, model, script[a0:a1]):
            notes.append("heard %r alone in line %d (%r): whisper context drop, not a voice error" % (" ".join(script[a0:a1]), li + 1, lines[li]))
            continue
        fails.append("heard %r for %r  (... %s ...)" % (" ".join(heard[b0:b1]), " ".join(script[a0:a1]), ctx))
    match = sum(b.size for b in sm.get_matching_blocks()) / max(1, len(script))
    print("hearcheck %s part %s: %d lines, %.1f s of narration, %.0f%% heard as written" %
          (slug, part, len(lines), len(audio) / voice.SR, 100 * match))
    for n in notes: print("  NOTE", n)
    for f in fails: print("  FAIL", f)
    shutil.rmtree(td, ignore_errors=True)
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
