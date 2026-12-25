"""Frame-1 + loop check BEFORE animating (2026-12-11 23:45 UTC):  [PART=n] python3 engine/hookframe.py <slug> <outdir>
Two Rings had to be re-rendered (~10 min) because the hook card covered the caller-ID, the very thing frame 1 must show.
This renders, in ~2 s and with no voice synthesis, the EXACT frame 1 the viewer sees (hook camera, boil, grade, pill, card)
next to the same frame without overlays, and the last shot's final framing (the loop target), and measures:
  - CARD COVER: share of the frame's detail (edge energy inside the central safe column) that sits under the hook card box.
    Over 0.40 -> WARN: move the hook camera (cam cy) so the impossible detail sits below/above the card.
  - SUBJECT: share of edge energy in the free area below the card (y 800-1450 px). Under 0.25 -> WARN: frame 1 shows little.
  - LOOP: mean abs difference between frame 1 (clean) and the last shot's final framing, 0..1. Over 0.18 -> WARN: no loop.
Writes hookframe.jpg (with card | clean | loop end) + prints the numbers."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
from PIL import Image
import film2
from stories import STORIES

def _seg(sh, kind, dur=2.4):
    return dict(st=0.0, dur=dur, sh=sh, words=[], kind=kind)

def card_y(story):
    return next(s for s in story["shots"] if "hook" in s).get("card_y", 520)

def frames(story):
    shots = story["shots"]
    hook = next(s for s in shots if "hook" in s)
    for s in shots: s.setdefault("_stage", None)
    # 2026-12-18 10:50: a trailing segment so the hook is NOT P[-1]. film2's LOOP-SAFE rule flips the beat order of the LAST shot,
    # so a one-segment list measured the 1.42x detail beat instead of the real wide frame 1 (Three Zips: Dad cropped out of the
    # check frame, card 0.48 WARN, while the real frame 1 showed him).
    tail = lambda: dict(_seg(hook, "text"), st=2.4)
    P = [_seg(hook, "hook"), tail()]
    with_card = np.asarray(film2.frame_at(story, P, 99.0, 0.5, 15)).astype(np.float32) / 255
    clean_sh = dict(hook); P2 = [_seg(clean_sh, "text"), tail()]
    clean = np.asarray(film2.frame_at(dict(story, part=story.get("part", 1)), P2, 99.0, 0.5, 15)).astype(np.float32) / 255
    last = shots[-1]; d = 2.4
    P3 = [_seg(last, "text", d)]
    end = np.asarray(film2.frame_at(story, P3, 99.0, d - 0.05, 70)).astype(np.float32) / 255
    return with_card, clean, end

def measure(clean, end, card_y=520):
    g = cv2.cvtColor((clean * 255).astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)
    g = cv2.GaussianBlur(g, (0, 0), 6)             # kill film grain + line boil: only shapes count
    e = np.abs(cv2.Sobel(g, cv2.CV_32F, 1, 0)) + np.abs(cv2.Sobel(g, cv2.CV_32F, 0, 1))
    x0, x1 = 40, film2.W - 230                     # Instagram safe column
    e = e * (g / 255 + 0.15)                       # bright shapes (the lit subject) weigh more than dark edges
    e[e < np.percentile(e[230:1450, x0:x1], 85)] = 0   # strongest 15% of edges = the readable shapes
    col = e[230:1450, x0:x1]; tot = col.sum() + 1e-6
    c0, c1 = card_y - 90, card_y + 260            # draw_hook: lines at card_y and card_y+165, ~150 px Anton
    card = e[c0:c1, x0:x1].sum() / tot
    if card_y == 520: below = e[800:1450, x0:x1].sum() / tot
    else: below = (col.sum() - e[230:430, x0:x1].sum() - e[max(c0, 430):min(c1, 1450), x0:x1].sum()) / tot   # free area off the card
    a = cv2.resize(clean, (270, 480)); b = cv2.resize(end, (270, 480))
    loop = float(np.abs(a - b).mean())
    return card, below, loop

if __name__ == "__main__":
    slug, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
    part = os.environ.get("PART")
    S = [s for s in STORIES if s["slug"] == slug and (not part or str(s.get("part", 1)) == part)][0]
    wc, cl, en = frames(S)
    card, below, loop = measure(cl, en, card_y(S))
    sheet = np.concatenate([cv2.resize(x, (360, 640)) for x in (wc, cl, en)], axis=1)
    Image.fromarray((np.clip(sheet, 0, 1) * 255).astype(np.uint8)).save(os.path.join(out, "hookframe.jpg"), quality=82)
    flags = []
    if card > 0.40: flags.append("WARN card covers %.0f%% of frame-1 detail: move hook cam cy" % (card * 100))
    if below < 0.25: flags.append("WARN only %.0f%% of detail below the card: frame 1 shows little" % (below * 100))
    if loop > 0.18: flags.append("WARN last shot doesn't match frame 1 (diff %.2f): no loop" % loop)
    print("hookframe %s: card %.2f  below %.2f  loop %.3f  -> %s" % (slug, card, below, loop, "; ".join(flags) or "OK"))
