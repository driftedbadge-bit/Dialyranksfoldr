import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stories import STORIES
out = sys.argv[1] if len(sys.argv) > 1 else "out"; os.makedirs(out, exist_ok=True)
only = os.environ.get("ONLY"); part = os.environ.get("PART")
for S in STORIES:
    if only and S["slug"] != only: continue
    if part and str(S.get("part", 1)) != part: continue
    import voice, re as _re
    voice.PRON.clear(); voice.PRON.update({k.lower(): v for k, v in S.get("pron", {}).items()})
    lines = [sh[k] for sh in S["shots"] for k in ("hook", "text", "say") if sh.get(k)]
    del voice.MISSING[:]
    for ln in lines:
        said = voice.clean(ln)
        if _re.search(r"\d", said): voice.MISSING.append("digits in: " + said)
        voice.phonemize(said)
        if os.environ.get("SHOW_VOICE"): print("  SAY:", said)
    if voice.MISSING and not os.environ.get("VOICE_OK"):
        print("STOP: the narrator can't pronounce", voice.MISSING, "- add pron={...} to the story or reword (VOICE_OK=1 to force)"); sys.exit(2)
    if os.environ.get("DRY"): print("voice ok:", S["slug"], len(lines), "lines"); continue
    if S.get("style") == "noir":
        from film2 import render       # engine v2 (cinematic noir + word-by-word captions): use for every new Reel
    else:
        from film import render        # engine v1 (old cartoon style), kept only so old stories still render
    total = render(S, os.path.join(out, S["slug"] + "-part" + str(S.get("part", 1))))
    print("done", S["slug"], round(total, 1), "s", flush=True)
