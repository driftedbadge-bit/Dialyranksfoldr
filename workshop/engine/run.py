import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stories import STORIES
out = sys.argv[1] if len(sys.argv) > 1 else "out"; os.makedirs(out, exist_ok=True)
only = os.environ.get("ONLY"); part = os.environ.get("PART")
for S in STORIES:
    if only and S["slug"] != only: continue
    if part and str(S.get("part", 1)) != part: continue
    if S.get("style") == "noir":
        from film2 import render       # engine v2 (cinematic noir + word-by-word captions): use for every new Reel
    else:
        from film import render        # engine v1 (old cartoon style), kept only so old stories still render
    total = render(S, os.path.join(out, S["slug"] + "-part" + str(S.get("part", 1))))
    print("done", S["slug"], round(total, 1), "s", flush=True)
