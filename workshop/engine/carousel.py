"""Horror 'rules' carousels: 1080x1350 JPEG slides (ig-carousel skill: cover <=6 words, numbered slides,
handle on every slide, text clear of the outer 120 px, one idea per slide, recap slide, one CTA)."""
import os, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from art import cond, ft, SERIF_I, _wrap

W, H, M = 1080, 1350, 120
HI = (205, 255, 70); RED = (235, 45, 45); WHITE = (240, 242, 248); DIM = (150, 156, 175)
HANDLE = "@sumin_1232"

def bg(seed):
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.sqrt(((xx - W * 0.5) / W) ** 2 + ((yy - H * 0.42) / H) ** 2)
    base = np.clip(1 - d * 1.5, 0, 1)
    img = np.stack([10 + 18 * base, 12 + 22 * base, 24 + 48 * base], -1)
    img += rng.normal(0, 7, (H, W, 1))
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))

def text_block(d, y, text, f, fill, maxw=W - 2 * M, lh=1.18, x=W / 2):
    lines = []
    for para in text.split("\n"): lines += _wrap(para, f, maxw)
    for l in lines:
        d.text((x, y), l, font=f, fill=fill, anchor="ma"); y += int(f.size * lh)
    return y

def frame(i, n, seed):
    im = bg(seed + i); d = ImageDraw.Draw(im)
    d.text((W - M, H - 70), f"{i}/{n}", font=cond(34, 700), fill=DIM, anchor="rm")
    d.text((M, H - 70), HANDLE, font=cond(34, 700), fill=DIM, anchor="lm")
    return im, d

def build(deck, out):
    os.makedirs(out, exist_ok=True); n = len(deck["slides"]); paths = []
    for i, s in enumerate(deck["slides"], 1):
        im, d = frame(i, n, deck["seed"])
        k = s["kind"]
        if k == "cover":
            d.text((W / 2, 300), deck["place"].upper(), font=cond(44, 700), fill=RED, anchor="mm")
            y = text_block(d, 420, s["title"].upper(), cond(132, 800), WHITE, lh=1.02)
            text_block(d, y + 50, s["sub"], ft(SERIF_I, 52), HI)
            d.text((W / 2, H - 200), "SWIPE  >", font=cond(40, 700), fill=DIM, anchor="mm")
        elif k == "stake":
            text_block(d, 420, s["text"], ft(SERIF_I, 64), WHITE, lh=1.3)
        elif k == "rule":
            d.text((W / 2, 300), f"RULE {s['n']}", font=cond(60, 800), fill=RED, anchor="mm")
            y = text_block(d, 400, s["title"].upper(), cond(96, 800), WHITE, lh=1.05)
            text_block(d, y + 60, s["body"], ft(SERIF_I, 50), HI if s.get("hi") else (215, 220, 232), lh=1.3)
        elif k == "recap":
            d.text((W / 2, 230), s["title"].upper(), font=cond(64, 800), fill=RED, anchor="mm")
            y = 330
            for j, r in enumerate(s["items"], 1):
                d.text((M, y), f"{j}.", font=cond(56, 800), fill=HI, anchor="la")
                y = text_block(d, y, r, cond(56, 700), WHITE, maxw=W - 2 * M - 80, x=(M + 80 + W - M) / 2) + 40
        elif k == "cta":
            y = text_block(d, 420, s["title"].upper(), cond(110, 800), WHITE, lh=1.02)
            text_block(d, y + 50, s["sub"], ft(SERIF_I, 54), HI)
        p = os.path.join(out, f"{i:02d}.jpg"); im.save(p, quality=92); paths.append(p)
    return paths

NIGHT_SHIFT = dict(slug="01-night-shift-rules", place="Pinecrest Motel, night desk", seed=11, slides=[
    dict(kind="cover", title="Your new job has rules", sub="Break one and you don't clock out."),
    dict(kind="stake", text="The last night clerk didn't follow them.\n\nHis car is still in the parking lot. It's been there since March."),
    dict(kind="rule", n=1, title="Never give out Room 9's key", body="Room 9 has been empty since 1987. If someone asks for its key, they already have one."),
    dict(kind="rule", n=2, title="The 3 AM guest pays cash", body="Take it. Don't count it. Don't look at the year printed on the bills."),
    dict(kind="rule", n=3, title="Don't answer the lobby phone after 2 AM", body="The screen says it's the front desk calling.\n\nYou're the front desk.", hi=True),
    dict(kind="rule", n=4, title="If the manager shows up, look at his shoes", body="He doesn't work nights. Whatever is wearing his face never gets the shoes right."),
    dict(kind="rule", n=5, title="If the ice machine stops humming, hide", body="Under the desk. Lights off. Count to 300, but not out loud.", hi=True),
    dict(kind="recap", title="Screenshot this before your shift", items=[
        "Never give out Room 9's key", "The 3 AM guest pays cash. Don't look at it.",
        "Don't answer the lobby phone after 2 AM", "Check the manager's shoes", "Ice machine stops? Hide and count to 300"]),
    dict(kind="cta", title="Which rule do you break first?", sub="Comment the number. Part 2 follows the most broken rule."),
])

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "carousels"
    print(build(NIGHT_SHIFT, os.path.join(out, NIGHT_SHIFT["slug"])))
