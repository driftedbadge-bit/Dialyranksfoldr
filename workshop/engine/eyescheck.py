"""eyescheck.py - watch a finished render the way a viewer does, using claude-eyes (github.com/moritzkremb/claude-eyes, MIT).

    python3 engine/eyescheck.py <slug> <PART> <video.mp4>        (run from workshop/)

Indexes the render with `eyes index` (local whisper.cpp transcript + RapidOCR + cut detection + loudness), then checks:
  WORDS  what whisper HEARD vs what the story says, word by word  -> FAIL on a wrong / missing word (the user's
         "the words are sometimes wrong"). The end-card line ("comment one word...") is allowed as extra speech.
  DARK   any stretch >= 3 s where the frame averages under 20/255 (reads as a black screen on a phone)   -> WARN
  PACE   any shot longer than 3.5 s in the first 15 s (the drop-off zone), and the first-15 s cut rate vs the rest -> WARN
  CLIP   on-screen text whose box touches the left/right edge (cropped by a camera move)                   -> WARN
Exit 1 on FAIL. Prints the overview contact sheets to LOOK at (Read them) before posting.
Needs: pip install claude-eyes, whisper-cli on PATH, a ggml model (eyes setup). README "Eyes review".
"""
import sys, os, re, json, glob, subprocess, difflib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np

NUM = {"0": "zero", "1": "one", "2": "two", "3": "three", "4": "four", "5": "five", "6": "six", "7": "seven", "8": "eight",
       "9": "nine", "10": "ten", "11": "eleven", "12": "twelve"}


_TEENS = "ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
_TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()
def _spell(n):
    """0..99 as words (whisper writes '17', the script says 'seventeen'); bigger numbers stay digits."""
    if n < 10: return NUM[str(n)]
    if n < 20: return _TEENS[n - 10]
    return _TENS[n // 10] + ("" if n % 10 == 0 else " " + NUM[str(n % 10)])

# Spellings whisper writes differently for the SAME spoken word (US vs UK, contractions it splits): mapped to one form on
# both sides so they never count as a wrong word (Music Box: "grey" heard as "gray" was a false FAIL).
SAME = {"grey": "gray", "greys": "grays", "okay": "ok", "colour": "color", "favourite": "favorite", "theatre": "theater",
        "pyjamas": "pajamas", "towards": "toward", "mum": "mom", "mama": "mom", "alright": "all right", "whisky": "whiskey",
        "goodnight": "good night", "til": "till", "goodbye": "good bye", "everyday": "every day",
        "creek": "creak", "creeks": "creaks", "fordy": "forty", "thirdy": "thirty", "fifdy": "fifty"}

def norm(text):
    text = text.lower().replace("…", " ").replace("’", "'").replace("-", " ")
    text = re.sub(r"\ba\.?\s?m\b\.?", "am", text); text = re.sub(r"\bp\.\s?m\.?", "pm", text)   # '3 a.m.' -> '3 am'
    text = re.sub(r"\b(\d{1,4})(am|pm)\b", r"\1 \2", text)   # 2026-12-18: whisper writes '3am' glued; was a false FAIL on "three AM"
    toks = re.findall(r"[a-z0-9']+", text)
    out = []
    for t in toks:
        t = t.strip("'")
        if not t: continue
        if t.endswith("'s"): t = t[:-2] + "s"   # 2026-12-17: possessive 's sounds like plural s ("flag's" == "flags"); was a false FAIL
        if t.endswith("s'"): t = t[:-1]
        if t.isdigit() and int(t) < 100: out.extend(_spell(int(t)).split())
        elif t.isdigit() and len(t) in (3, 4) and 10 <= int(t[-2:]) < 60 and 1 <= int(t[:-2]) <= 12:
            out.extend(_spell(int(t[:-2])).split() + _spell(int(t[-2:])).split())   # whisper's '140' for a spoken 1:40
        else: out.extend(SAME.get(t, t).split())
    return out


def main():
    slug, part, mp4 = sys.argv[1], str(sys.argv[2]), os.path.abspath(sys.argv[3])
    from stories import STORIES
    import voice
    S = [s for s in STORIES if s["slug"] == slug and str(s.get("part", 1)) == part][0]
    # 2026-12-23 05:29: load the story's own pron (as run.py / hearcheck do), or the homophone check below phonemizes a word
    # like "tock" letter by letter ("voice: no pronunciation for 'tock'") and can never match what whisper wrote.
    voice.PRON.clear(); voice.PRON.update({k.lower(): v for k, v in S.get("pron", {}).items()})
    lines = [sh[k] for sh in S["shots"] for k in ("hook", "text", "say") if sh.get(k)]
    script = norm(" ".join(voice.clean(l) for l in lines))

    import shutil
    model = os.path.expanduser("~/.cache/eyes/models/ggml-small.en.bin")
    # 2026-12-25 03:29: the binaries can exist without the whisper MODEL (fresh container): eyes then indexes with an EMPTY
    # transcript ("no whisper.cpp model found"), eyescheck reported "words 0% heard", and that empty index stayed cached for the
    # same file hash, so a re-run after setup still said 0%. Check the model too, and re-index a cached model-less transcript.
    if not (shutil.which("eyes") and shutil.which("whisper-cli") and os.path.exists(model)):      # fresh container: set up once (~3-4 min)
        print("eyes / whisper-cli missing -> running engine/eyes_setup.sh")
        subprocess.run(["bash", os.path.join(os.path.dirname(os.path.abspath(__file__)), "eyes_setup.sh")], check=False)
    title = os.path.splitext(os.path.basename(mp4))[0]
    for old in glob.glob(os.path.expanduser("~/.cache/eyes/%s-*/transcript.json" % title)):
        try: stale = "no whisper.cpp model" in (json.load(open(old)).get("note") or "")
        except Exception: stale = False
        if stale:
            dd = os.path.dirname(old); os.rename(dd, dd.rstrip("/") + ".nomodel-%d" % int(os.path.getmtime(old)))
            print("eyescheck: cached index had no transcript (model was missing) -> re-indexing")
    out = subprocess.run(["eyes", "index", mp4, "--json"], capture_output=True, text=True)
    cands = sorted(glob.glob(os.path.expanduser("~/.cache/eyes/%s-*/" % title)), key=os.path.getmtime)
    if not cands: print("eyes index failed:", out.stderr[-500:]); sys.exit(2)
    d = cands[-1]
    src = json.load(open(d + "source.json"))
    if os.path.abspath(src.get("source", "")) != mp4: print("WARN cache points at", src.get("source"))
    fails, warns = [], []

    # WORDS
    tr = json.load(open(d + "transcript.json"))
    heard = norm(" ".join(s["text"] for s in tr["segments"]))
    sm = difflib.SequenceMatcher(a=script, b=heard, autojunk=False)
    for op, a0, a1, b0, b1 in sm.get_opcodes():
        if op == "equal": continue
        if op == "insert" and a0 == len(script): continue          # end-card speech after the story
        # 2026-12-18 19:55: same SOUND, other spelling (whisper wrote "coco" for the narrator's "cocoa", both kˈOkˌO) -> not a
        # wrong word. Compared through voice.phonemize, so any homophone (cocoa/coco, knight/night) passes without a SAME entry.
        if op == "replace":
            try:
                # ɔ -> ɑ: the cot-caught merger. Most US listeners (and whisper) hear tock/talk, cot/caught as one word
                # (Pocket Watch "tick... tock" was written "talk"), so a merged vowel is the same sound, not a wrong word.
                ph = lambda ws: re.sub(r"[ˈˌ\s.,?!]", "", voice.phonemize(" ".join(ws))).replace("ɔ", "ɑ")
                if ph(script[a0:a1]) == ph(heard[b0:b1]): continue
            except Exception: pass
        msg = "said %r, script %r (near script word %d)" % (" ".join(heard[b0:b1]), " ".join(script[a0:a1]), a0)
        (fails if op in ("replace", "delete") else warns).append("WORDS " + msg)
    match = sum(b.size for b in sm.get_matching_blocks()) / max(1, len(script))

    # DARK (from the video itself, 4 fps)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", mp4, "-vf", "fps=4,scale=108:192,format=gray", "-f", "rawvideo", "-"],
                         capture_output=True).stdout
    lum = np.frombuffer(raw, np.uint8).reshape(-1, 192 * 108).mean(1)
    run = 0.0
    for i, l in enumerate(list(lum) + [255]):
        if l < 20: run += 0.25
        else:
            if run >= 3.0: warns.append("DARK %.1f s near-black (avg < 20/255) at %.1f-%.1f s" % (run, i / 4 - run, i / 4))
            run = 0.0

    # PACE
    shots = json.load(open(d + "shots.json"))["shots"]
    for s in shots:
        if s["start"] < 15 and s["len"] > 3.5:
            warns.append("PACE shot at %.1f s lasts %.1f s inside the first 15 s" % (s["start"], s["len"]))
    first = sum(1 for s in shots if 0 < s["start"] < 15) * 4
    dur = json.load(open(d + "meta.json"))["duration"]
    rest = sum(1 for s in shots if s["start"] >= 15) * 60 / max(1, dur - 15)
    if first < rest * 0.8: warns.append("PACE first 15 s cuts %.0f/min vs %.0f/min after (open faster)" % (first, rest))

    # CLIP
    seen = set()
    for f in json.load(open(d + "ocr.json"))["frames"]:
        for ln in f["lines"]:
            x, y, w, h = ln["box"]
            if (x < 0.01 or x + w > 0.99) and ln.get("conf", 1) > 0.6 and len(ln["text"]) > 1:
                key = (int(f["t"]), ln["text"][:6])
                if key not in seen:
                    seen.add(key); warns.append("CLIP text %r touches the frame edge at %.1f s" % (ln["text"], f["t"]))

    print("eyescheck %s part %s: words %.0f%% heard as written, %d shots, %.1f s" % (slug, part, 100 * match, len(shots), dur))
    for m in fails: print("  FAIL", m)
    for m in warns[:25]: print("  WARN", m)
    print("  LOOK:", " ".join(sorted(glob.glob(d + "sheets/overview_*.jpg"))))
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
