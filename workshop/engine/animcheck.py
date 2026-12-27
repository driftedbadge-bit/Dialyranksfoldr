#!/usr/bin/env python3
"""animcheck.py - 3 s motion test of ONE shot before the full render (2026-12-27 04:29 run).

Stills show one frame; a lamp sweep that strobes, a puff that pops in, or a figure that jumps only shows in motion,
and the full render costs 10-20 min. This renders SECS (default 3) of one shot at 30 fps straight from noir.render
(no captions/camera), prints the frame-mean brightness curve, and flags:
  STROBE  a frame-to-frame brightness step > 0.03 (a flash that isn't a scripted flash shot)
  PULSE   brightness swing > 25% of the mean (a light that pumps instead of sweeping)
and saves every 6th frame into a contact sheet OUT/anim-shotNN.jpg to look at.
Usage: [PART=n] python3 engine/animcheck.py <slug> <shot index> <outdir> [secs]
"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, noir
from PIL import Image
from stories import STORIES
slug, shot, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
secs = float(sys.argv[4]) if len(sys.argv) > 4 else 3.0
part = os.environ.get("PART")
if os.environ.get("ALT"):    # 2026-12-27 07:29: same ALT=<dict> as run.py / stills.py (swap or add a prepped branch / next Part)
    import stories as _st
    _alt = getattr(_st, os.environ["ALT"])
    STORIES = [S0 for S0 in STORIES if (S0["slug"], S0.get("part", 1)) != (_alt["slug"], _alt.get("part", 1))] + [_alt]
S = [s for s in STORIES if s["slug"] == slug and (not part or str(s.get("part", 1)) == part)][0]
sh = S["shots"][shot]; os.makedirs(out, exist_ok=True)
n = int(secs * 30); means = []; thumbs = []
for f in range(n):
    u = f / max(1, n - 1); t = 1.0 + f / 30.0
    P = {k: (v[0] + (v[1] - v[0]) * u if isinstance(v, list) and len(v) == 2 and all(isinstance(x, (int, float)) for x in v) else v)
         for k, v in sh.get("p", {}).items()}
    P["_tl"] = u
    img = noir.render(sh["scene"], P, t); means.append(float(img.mean()))
    if f % 6 == 0: thumbs.append(Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).resize((270, 480)))
m = np.array(means); d = np.abs(np.diff(m)); swing = (m.max() - m.min()) / max(1e-6, m.mean())
flags = []
if d.max() > 0.03 and not sh.get("flash"): flags.append("STROBE (max step %.3f)" % d.max())
if swing > 0.25: flags.append("PULSE (swing %.0f%%)" % (swing * 100))
cols = 8; sheet = Image.new("RGB", (270 * cols, 480 * ((len(thumbs) + cols - 1) // cols)))
for i, im in enumerate(thumbs): sheet.paste(im, ((i % cols) * 270, (i // cols) * 480))
p = os.path.join(out, "anim-shot%02d.jpg" % shot); sheet.save(p, quality=75)
print("animcheck %s shot %d (%s): mean %.3f swing %.0f%% max step %.4f -> %s | sheet %s"
      % (slug, shot, sh["scene"], m.mean(), swing * 100, d.max(), "; ".join(flags) or "OK", p))
