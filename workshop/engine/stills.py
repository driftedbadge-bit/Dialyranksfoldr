"""One still per shot for review before animating: [PART=n] python3 engine/stills.py <slug> <outdir> [u=0.8]
Interpolates [a, b] params at u, renders the noir scene (no captions), saves still-NN.jpg + a stills sheet."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import noir
from stories import STORIES
slug, out = sys.argv[1], sys.argv[2]; u = float(sys.argv[3]) if len(sys.argv) > 3 else 0.8
os.makedirs(out, exist_ok=True)
part = os.environ.get("PART")   # Part 2s share the slug: PART=2 picks the right story
# 2026-12-19: without PART the first matching story (Part 1) was used silently, so stills for projects/<slug>-part3 showed Part 1.
# Now PART falls back to the "-partN" at the end of the outdir name, and an ambiguous slug without either STOPs.
if not part:
    import re as _re
    _m = _re.search(r"-part(\d+)/?$", out.rstrip("/"))
    if _m: part = _m.group(1); print("stills: PART=%s from the outdir name" % part)
_cands = [s for s in STORIES if s["slug"] == slug and (not part or str(s.get("part", 1)) == part)]
if not _cands: sys.exit("stills: no story %s part %s" % (slug, part))
if not part and len({s.get("part", 1) for s in _cands}) > 1:
    sys.exit("stills: %s has parts %s; set PART=n or use an outdir ending in -partN" % (slug, sorted({s.get("part", 1) for s in _cands})))
S = _cands[0]
ims = []
for i, sh in enumerate(S["shots"]):
    P = {k: (v[0] + (v[1] - v[0]) * u if isinstance(v, list) and len(v) == 2 and all(isinstance(x, (int, float)) for x in v) else v)
         for k, v in sh.get("p", {}).items()}
    P["_tl"] = 1.0
    img = noir.render(sh["scene"], P, 1.0 + i * 0.37)
    im = Image.fromarray((img * 255).astype(np.uint8)); p = os.path.join(out, "still-%02d.jpg" % i)
    im.save(p, quality=80); ims.append(im.resize((225, 400)))
sheet = Image.new("RGB", (225 * 7, 400 * ((len(ims) + 6) // 7)))
for i, im in enumerate(ims): sheet.paste(im, ((i % 7) * 225, (i // 7) * 400))
sheet.save(os.path.join(out, "stills-sheet.jpg"), quality=80); print("stills", len(ims))
# Frame-1 check at the stills stage (2026-12-11): exact hook frame with card, card cover / subject / loop numbers.
try:
    import hookframe, cv2 as _cv
    wc, cl, en = hookframe.frames(S); c, b, lp = hookframe.measure(cl, en)
    sh3 = np.concatenate([_cv.resize(x, (360, 640)) for x in (wc, cl, en)], axis=1)
    Image.fromarray((np.clip(sh3, 0, 1) * 255).astype(np.uint8)).save(os.path.join(out, "hookframe.jpg"), quality=82)
    print("hookframe: card %.2f below %.2f loop %.3f%s" % (c, b, lp, "  WARN" if (c > 0.40 or b < 0.25 or lp > 0.18) else "  OK"))
except Exception as ex:
    print("hookframe skipped:", ex)
