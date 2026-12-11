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
S = [s for s in STORIES if s["slug"] == slug and (not part or str(s.get("part", 1)) == part)][0]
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
