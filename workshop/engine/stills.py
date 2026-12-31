"""One still per shot for review before animating: [PART=n] python3 engine/stills.py <slug> <outdir> [u=0.8]
Interpolates [a, b] params at u, renders the noir scene (no captions), saves still-NN.jpg + a stills sheet."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import noir
from stories import STORIES
# 2026-12-26 10:29: ALT=<dict name in stories.py> (e.g. ALT=SLED7_TELL) swaps in a prepped vote branch for the story with the
# same slug + part, for DRY voice checks, stills and renders, without editing STORIES.
if os.environ.get("ALT"):
    import stories as _st
    _alt = getattr(_st, os.environ["ALT"])
    _key = (_alt["slug"], _alt.get("part", 1))
    # 2026-12-27 07:29: a prepped next Part that is not in STORIES yet (e.g. ALT=SLED9) is ADDED instead of silently doing nothing
    if any((S["slug"], S.get("part", 1)) == _key for S in STORIES):
        STORIES = [_alt if (S["slug"], S.get("part", 1)) == _key else S for S in STORIES]
        print("ALT: %s swapped in for %s part %s" % (os.environ["ALT"], _key[0], _key[1]))
    else:
        STORIES = list(STORIES) + [_alt]
        print("ALT: %s added as %s part %s (not in STORIES yet)" % (os.environ["ALT"], _key[0], _key[1]))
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
# CAMERA FRAMING (2026-12-19 15:29 run): stills used to show the whole uncropped scene for every shot, so a story whose shots
# differ only by cam (Rocking Chair: face close-up, slipper close-up) produced 9 identical stills and framing problems (a subject
# cut off, a close-up that shows nothing) were invisible until the 15-minute render. Now each still is the shot's own base
# framing at u (cam zoom/centre, keep box), like film2.frame_at without auto-cut beats, punch, drift or shake. RAW=1 = old view.
def _eio(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def _V(v, k): return v[0] + (v[1] - v[0]) * k if isinstance(v, (list, tuple)) else v
def _framed(img, sh, u):
    import cv2
    cam = sh.get("cam", [1.0, 1.08, 0.5, 0.5]); W, H = 1080, 1920
    z = cam[0] + (cam[1] - cam[0]) * _eio(u)
    cx = _V(cam[2], u) * noir.CW; cy = _V(cam[3], u) * noir.CH
    ww, hh = noir.CW / z, noir.CH / z
    x0 = min(max(cx - ww / 2, 0), noir.CW - ww); y0 = min(max(cy - hh / 2, 0), noir.CH - hh)
    kb = sh.get("keep")
    if kb:
        if kb[2] - kb[0] <= ww: x0 = max(min(max(min(x0, kb[0]), kb[2] - ww), noir.CW - ww), 0)
        if kb[3] - kb[1] <= hh: y0 = max(min(max(min(y0, kb[1]), kb[3] - hh), noir.CH - hh), 0)
    M = np.float32([[W / ww, 0, -x0 * W / ww], [0, H / hh, -y0 * H / hh]])
    return cv2.warpAffine(img.astype(np.float32), M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
# 2026-12-31 17:29: STILL_TL may be a comma list (e.g. STILL_TL=1.0,0.3) so one call checks an action at rest AND mid-hit
# (README rule after the Pot Bang spoon was invisible in r1). The first phase writes still-NN.jpg + stills-sheet.jpg as before;
# each extra phase writes still-NN-tl<phase>.jpg + stills-sheet-tl<phase>.jpg.
_tls = [float(x) for x in os.environ.get("STILL_TL", "1.0").split(",") if x.strip()] or [1.0]
for _ti, _tl in enumerate(_tls):
    ims = []; _sfx = "" if _ti == 0 else "-tl%g" % _tl
    for i, sh in enumerate(S["shots"]):
        P = {k: (v[0] + (v[1] - v[0]) * u if isinstance(v, list) and len(v) == 2 and all(isinstance(x, (int, float)) for x in v) else v)
             for k, v in sh.get("p", {}).items()}
        P["_tl"] = _tl   # STILL_TL=0.82 previews cyclic beats (lighter flick, strobes) mid-cycle
        img = noir.render(sh["scene"], P, 1.0 + i * 0.37)
        if os.environ.get("RAW") != "1": img = _framed(img, sh, u)
        im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)); p = os.path.join(out, "still-%02d%s.jpg" % (i, _sfx))
        im.save(p, quality=80); ims.append(im.resize((225, 400)))
    sheet = Image.new("RGB", (225 * 7, 400 * ((len(ims) + 6) // 7)))
    for i, im in enumerate(ims): sheet.paste(im, ((i % 7) * 225, (i // 7) * 400))
    sheet.save(os.path.join(out, "stills-sheet%s.jpg" % _sfx), quality=80); print("stills", len(ims), "at _tl", _tl)
# Frame-1 check at the stills stage (2026-12-11): exact hook frame with card, card cover / subject / loop numbers.
try:
    import hookframe, cv2 as _cv
    wc, cl, en = hookframe.frames(S); c, b, lp = hookframe.measure(cl, en, hookframe.card_y(S))
    sh3 = np.concatenate([_cv.resize(x, (360, 640)) for x in (wc, cl, en)], axis=1)
    Image.fromarray((np.clip(sh3, 0, 1) * 255).astype(np.uint8)).save(os.path.join(out, "hookframe.jpg"), quality=82)
    print("hookframe: card %.2f below %.2f loop %.3f%s" % (c, b, lp, "  WARN" if (c > 0.40 or b < 0.25 or lp > 0.18) else "  OK"))
except Exception as ex:
    print("hookframe skipped:", ex)
