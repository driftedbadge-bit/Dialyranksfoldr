"""Drawing kit for the 'What if' horror style. Canvas is larger than the output so the camera can push in."""
import math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.append(__import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from stick_engine import pose, figure_points, blend_pose, lerp, clamp, eo, eio, eob

CW, CH = 1350, 2400
ROBO = "/usr/share/fonts/truetype/google-fonts/ofl/roboto/Roboto[wdth,wght].ttf"
SERIF_I = "/usr/share/fonts/truetype/freefont/FreeSerifBoldItalic.ttf"
POP = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
POPM = "/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf"

_fc = {}
def cond(size, wght=800, wdth=75):
    size = max(8, int(size)); k = ("c", size, wght, wdth)
    if k not in _fc:
        f = ImageFont.truetype(ROBO, size); f.set_variation_by_axes([wght, wdth]); f.axes = (wght, wdth); _fc[k] = f
    return _fc[k]
def ft(path, size):
    size = max(8, int(size)); k = (path, size)
    if k not in _fc: _fc[k] = ImageFont.truetype(path, size)
    return _fc[k]

def vgrad(h, w, c1, c2):
    y = np.linspace(0, 1, h)[:, None, None]
    return np.broadcast_to(np.array(c1) + (np.array(c2) - np.array(c1)) * y, (h, w, 3)).astype(np.uint8)

def wallpaper(im, y0, y1, c1, c2, step=46):
    d = ImageDraw.Draw(im, "RGBA")
    for x in range(0, CW, step):
        d.rectangle((x, y0, x + step // 2, y1), fill=c2)

# ------------------------------------------------------------------ rooms
FLOOR = 1760

def room_base(wall=(24, 34, 70), wall2=(16, 24, 52), floor=(20, 20, 30)):
    im = Image.fromarray(vgrad(CH, CW, wall, wall2).copy())
    d = ImageDraw.Draw(im, "RGBA")
    wallpaper(im, 0, FLOOR, None, (255, 255, 255, 7))
    d.rectangle((0, FLOOR, CW, CH), fill=floor)
    d.rectangle((0, FLOOR - 24, CW, FLOOR), fill=(30, 36, 60))
    for i in range(14):
        x = -400 + i * 160
        d.line((CW / 2 + (x - CW / 2) * 0.35, FLOOR, x, CH), fill=(255, 255, 255, 8), width=3)
    return im, d

def window(d, x0, y0, x1, y1):
    d.rectangle((x0, y0, x1, y1), fill=(8, 14, 34), outline=(55, 62, 90), width=14)
    mx = (x0 + x1) / 2; my = (y0 + y1) / 2
    d.ellipse((x1 - 150, y0 + 40, x1 - 60, y0 + 130), fill=(210, 215, 230))
    d.line((mx, y0, mx, y1), fill=(55, 62, 90), width=10); d.line((x0, my, x1, my), fill=(55, 62, 90), width=10)

def moonbeam(d, x0, y0, x1, y1, a=26):
    d.polygon([(x0, y0), (x1, y0), (x1 + 380, FLOOR + 380), (x0 + 220, FLOOR + 380)], fill=(150, 175, 255, a))

def bg_kitchen():
    im, d = room_base((22, 34, 66), (14, 20, 44), (26, 28, 40))
    window(d, 120, 700, 520, 1150); moonbeam(d, 120, 700, 520, 1150)
    # cabinets + counter
    d.rectangle((640, 640, 1300, 900), fill=(30, 40, 70), outline=(12, 16, 30), width=6)
    for x in range(640, 1300, 165): d.line((x, 640, x, 900), fill=(12, 16, 30), width=6)
    d.rectangle((600, 1300, 1350, 1360), fill=(50, 56, 80)); d.rectangle((620, 1360, 1350, FLOOR), fill=(28, 36, 64), outline=(12, 16, 30), width=6)
    # fridge
    d.rounded_rectangle((1060, 700, 1340, FLOOR), 20, fill=(55, 62, 88), outline=(12, 16, 30), width=6)
    d.line((1060, 1120, 1340, 1120), fill=(12, 16, 30), width=6); d.rectangle((1090, 960, 1104, 1080), fill=(20, 24, 40))
    # table
    d.ellipse((330, 1610, 1010, 1700), fill=(10, 10, 16, 140))
    d.rectangle((300, 1480, 1040, 1520), fill=(70, 52, 40)); d.rectangle((340, 1520, 370, 1720), fill=(50, 36, 28)); d.rectangle((970, 1520, 1000, 1720), fill=(50, 36, 28))
    # mug
    d.rounded_rectangle((420, 1430, 470, 1480), 8, fill=(180, 180, 190))
    # pendant lamp (off)
    d.line((670, 0, 670, 980), fill=(10, 10, 18), width=6); d.polygon([(600, 1060), (740, 1060), (700, 980), (640, 980)], fill=(18, 20, 32))
    return im

def bg_bedroom(mattress=False):
    im, d = room_base((26, 38, 78), (16, 24, 52), (24, 24, 36))
    window(d, 120, 620, 500, 1080); moonbeam(d, 120, 620, 500, 1080, 22)
    # frames
    d.rectangle((640, 640, 900, 840), fill=(12, 12, 20), outline=(50, 50, 60), width=10)
    # door (right) with light under it
    d.rectangle((1040, 880, 1300, FLOOR), fill=(34, 44, 80), outline=(12, 16, 30), width=8)
    d.ellipse((1070, 1300, 1094, 1324), fill=(160, 150, 110))
    # bed (left/front)
    d.rectangle((40, 1360, 760, 1460), fill=(60, 46, 36)); d.rectangle((40, 1250, 80, 1760), fill=(50, 36, 28))
    d.rounded_rectangle((60, 1400, 780, 1640), 40, fill=(40, 60, 130))
    d.rounded_rectangle((90, 1330, 330, 1420), 40, fill=(200, 205, 220))
    # nightstand + alarm clock
    d.rectangle((790, 1440, 960, FLOOR), fill=(50, 36, 28)); d.rounded_rectangle((815, 1380, 935, 1440), 10, fill=(10, 10, 12))
    if mattress:
        d.rounded_rectangle((420, 1800, 1300, 1990), 30, fill=(60, 70, 90)); d.rounded_rectangle((440, 1780, 1280, 1830), 30, fill=(80, 90, 110))
    return im

def bg_hall():
    im, d = room_base((30, 34, 64), (16, 18, 40), (30, 24, 24))
    # front door center
    d.rectangle((420, 760, 930, FLOOR), fill=(70, 46, 34), outline=(20, 12, 8), width=10)
    for (a, b, c, e) in [(470, 820, 880, 1180), (470, 1240, 880, 1680)]:
        d.rectangle((a, b, c, e), outline=(40, 26, 18), width=8)
    d.ellipse((662, 940, 688, 966), fill=(220, 200, 120), outline=(40, 30, 10), width=4)  # peephole
    d.ellipse((840, 1260, 880, 1300), fill=(200, 180, 90))
    d.rectangle((420, FLOOR - 8, 930, FLOOR), fill=(255, 220, 150, 120))  # porch light under door
    # side window strip
    d.rectangle((980, 800, 1060, 1640), fill=(10, 14, 30), outline=(40, 30, 24), width=8)
    # stairs left
    for i in range(9):
        y = FLOOR - i * 90; x0 = 0; x1 = 300 - i * 26
        d.rectangle((x0, y - 90, x1, y), fill=(40 + i * 2, 30, 30), outline=(20, 14, 14), width=4)
    # coat rack
    d.line((1180, 1000, 1180, FLOOR), fill=(50, 36, 28), width=14); d.line((1120, 1010, 1240, 1010), fill=(50, 36, 28), width=10)
    d.polygon([(1130, 1020), (1200, 1020), (1220, 1380), (1110, 1380)], fill=(60, 30, 30))
    return im

# ------------------------------------------------------------------ characters
BODY = (14, 14, 20)
RIM = (150, 170, 220)

def hero_head(d, cx, cy, r, look=(0.2, 0.0), emo="calm", blink=False):
    d.ellipse((cx - r - 6, cy - r - 6, cx + r + 6, cy + r + 6), fill=(0, 0, 0))
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(238, 240, 246))
    d.chord((cx - r, cy - r, cx + r, cy + r), 20, 160, fill=(205, 210, 225))
    ex = cx + look[0] * r * 0.5; ey = cy - r * 0.08 + look[1] * r * 0.3
    for s in (-1, 1):
        x = ex + s * r * 0.3
        if blink: d.line((x - r * 0.08, ey, x + r * 0.08, ey), fill=(0, 0, 0), width=max(3, int(r * 0.05)))
        elif emo == "scared":
            d.ellipse((x - r * 0.11, ey - r * 0.16, x + r * 0.11, ey + r * 0.16), fill=(255, 255, 255), outline=(0, 0, 0), width=max(3, int(r * 0.04)))
            d.ellipse((x - r * 0.05, ey - r * 0.05, x + r * 0.05, ey + r * 0.07), fill=(0, 0, 0))
            d.line((x - r * 0.14, ey - r * 0.3 + s * 0, x + r * 0.12, ey - r * 0.34 - s * r * 0.06), fill=(0, 0, 0), width=max(3, int(r * 0.05)))
        else:
            d.ellipse((x - r * 0.06, ey - r * 0.1, x + r * 0.06, ey + r * 0.1), fill=(0, 0, 0))
            d.line((x - r * 0.12, ey - r * 0.25, x + r * 0.1, ey - r * 0.28), fill=(0, 0, 0), width=max(3, int(r * 0.045)))
    my = cy + r * 0.42; mx = ex
    if emo == "scared":
        d.ellipse((mx - r * 0.07, my - r * 0.08, mx + r * 0.07, my + r * 0.1), fill=(20, 0, 0))
        d.ellipse((cx + r * 0.62, cy - r * 0.35, cx + r * 0.74, cy - r * 0.15), fill=(160, 200, 255))
    else:
        d.line((mx - r * 0.12, my, mx + r * 0.1, my - r * 0.02), fill=(0, 0, 0), width=max(3, int(r * 0.05)))

def hero(d, x, yf, s, pname="stand", t=0.0, face=1, emo="calm", look=None):
    p = pose(pname, t * 1.4, t)
    P = {k: (x + v[0] * s, yf + v[1] * s) for k, v in figure_points(p, face).items()}
    segs = [("hip", "neck"), ("sh", "le"), ("le", "lhd"), ("sh", "re"), ("re", "rhd"), ("hip", "lkn"), ("lkn", "lft"), ("hip", "rkn"), ("rkn", "rft")]
    for col, w in ((RIM, 22 * s), (BODY, 15 * s)):
        for a, b in segs: d.line([P[a], P[b]], fill=col, width=int(w))
        for k in P:
            if k != "head": r = w / 2; d.ellipse((P[k][0] - r, P[k][1] - r, P[k][0] + r, P[k][1] + r), fill=col)
    hx, hy = P["head"]
    hero_head(d, hx, hy - 34 * s, 80 * s, look or (0.25 * face, 0), emo)

def hero_in_bed(d, cx, cy, s, emo="calm", look=(0.3, 0), t=0.0):
    hero_head(d, cx, cy, 70 * s, look, emo)
    d.rounded_rectangle((cx - 40 * s, cy + 40 * s, cx + 520 * s, cy + 220 * s), 60, fill=(48, 70, 150), outline=(20, 30, 70), width=6)
    d.arc((cx + 40 * s, cy + 40 * s, cx + 300 * s, cy + 180 * s), 200, 340, fill=(30, 45, 100), width=8)

def mask_face(d, cx, cy, h, grin=1.0, tilt=0.0, glow=0.0):
    w = h * 0.62
    for i, c in enumerate([(120, 125, 140), (175, 180, 195), (205, 210, 222)]):
        e = (2 - i) * h * 0.02
        d.ellipse((cx - w / 2 - e, cy - h / 2 - e, cx + w / 2 + e, cy + h / 2 + e), fill=c)
    d.ellipse((cx - w * 0.38, cy - h * 0.42, cx + w * 0.12, cy - h * 0.1), fill=(225, 230, 240))
    for s in (-1, 1):
        ex = cx + s * w * 0.22; ey = cy - h * 0.12
        d.ellipse((ex - w * 0.13, ey - h * 0.1, ex + w * 0.13, ey + h * 0.11), fill=(4, 4, 8))
        if glow: d.ellipse((ex - w * 0.03, ey - h * 0.02, ex + w * 0.03, ey + h * 0.03), fill=(255, 255, 255))
    d.ellipse((cx - w * 0.04, cy + h * 0.03, cx + w * 0.04, cy + h * 0.07), fill=(30, 30, 40))
    if grin > 0:
        gw = w * (0.25 + 0.2 * grin); gy = cy + h * 0.2; gh = h * 0.06 + h * 0.12 * grin
        d.chord((cx - gw, gy - gh, cx + gw, gy + gh), 0, 180, fill=(10, 6, 8))
        n = 14
        for i in range(n + 1):
            x = cx - gw * 0.92 + i * (gw * 1.84 / n)
            yy = gy + math.sqrt(max(0, 1 - ((x - cx) / gw) ** 2)) * gh
            d.line((x, gy + 2, x, gy + (yy - gy) * 0.7), fill=(230, 230, 220), width=max(2, int(h * 0.012)))
        d.line((cx - gw, gy, cx + gw, gy), fill=(230, 230, 220), width=max(2, int(h * 0.012)))
    else:
        d.arc((cx - w * 0.15, cy + h * 0.15, cx + w * 0.15, cy + h * 0.25), 200, 340, fill=(40, 40, 50), width=4)

def mimic(d, x, yf, s, stretch=0.0, face=0.0, grin=0.0, seated=False, hair=(50, 34, 28), t=0.0, arms="down"):
    """The thing. stretch 0 = person-sized, 1 = far too tall. face 0 = back of head, 1 = mask face."""
    tall = 1 + 1.4 * stretch
    col = (24, 26, 36); rim = (90, 100, 140)
    hip_y = yf - (0 if seated else 260 * s * tall)
    if seated: hip_y = yf - 230 * s
    neck_y = hip_y - 300 * s * tall
    head_y = neck_y - 90 * s - 160 * s * stretch
    sway = math.sin(t * 1.3) * 14 * s * stretch
    def L(a, b, w):
        d.line([a, b], fill=rim, width=int(w + 6 * s)); d.line([a, b], fill=col, width=int(w))
    hip = (x, hip_y); neck = (x + sway, neck_y); head = (x + sway * 1.5, head_y)
    if seated:
        L(hip, (x + 150 * s, hip_y), 26 * s); L((x + 150 * s, hip_y), (x + 160 * s, yf), 22 * s)
        L(hip, (x + 130 * s, hip_y + 10 * s), 26 * s); L((x + 130 * s, hip_y + 10 * s), (x + 120 * s, yf), 22 * s)
    else:
        for side in (-1, 1):
            kn = (x + side * 70 * s * tall, hip_y + 130 * s * tall)
            L(hip, kn, 22 * s); L(kn, (x + side * 40 * s * tall, yf), 18 * s)
    L(hip, neck, 34 * s)
    for side in (-1, 1):
        sh = (neck[0] + side * 60 * s, neck[1] + 30 * s)
        if arms == "reach":
            el = (sh[0] + side * 170 * s * tall, sh[1] + 80 * s); hd = (el[0] + side * 80 * s * tall, el[1] + 260 * s * tall)
        else:
            el = (sh[0] + side * 60 * s * tall, sh[1] + 220 * s * tall); hd = (el[0] + side * 20 * s, el[1] + 240 * s * tall)
        L(neck, sh, 24 * s); L(sh, el, 18 * s); L(el, hd, 14 * s)
        for f in range(4):
            a = math.radians(70 + f * 13) * (1 if side > 0 else -1)
            L(hd, (hd[0] + math.cos(math.radians(90 + side * (f * 12 - 18))) * 70 * s * (1 + stretch), hd[1] + 70 * s * (1 + stretch)), 6 * s)
    L(neck, head, 18 * s)
    hr = 95 * s
    d.ellipse((head[0] - hr * 1.15, head[1] - hr * 1.25, head[0] + hr * 1.15, head[1] + hr * 1.5), fill=hair)
    if face > 0:
        mask_face(d, head[0], head[1] + hr * 0.15, hr * 2.2, grin=grin)
    return head

def lump(d, cx, cy, s, rise=0.0, t=0.0):
    """Sleeping bag on the floor mattress. rise 0 = lying, 1 = sitting up."""
    breath = math.sin(t * 1.6) * 6 * s
    if rise < 0.05:
        d.rounded_rectangle((cx - 360 * s, cy - 90 * s - breath, cx + 360 * s, cy + 60 * s), 80, fill=(120, 40, 40), outline=(50, 14, 14), width=6)
        d.ellipse((cx - 400 * s, cy - 110 * s, cx - 240 * s, cy + 20 * s), fill=(50, 34, 28))
        return None
    h = 320 * s * eo(rise)
    d.rounded_rectangle((cx - 360 * s, cy - 40 * s, cx + 360 * s, cy + 60 * s), 60, fill=(120, 40, 40), outline=(50, 14, 14), width=6)
    d.rounded_rectangle((cx - 380 * s, cy - 40 * s - h, cx - 160 * s, cy + 40 * s), 70, fill=(120, 40, 40), outline=(50, 14, 14), width=6)
    return (cx - 270 * s, cy - 60 * s - h)

# ------------------------------------------------------------------ phone
def phone(d, cx, cy, s, mode="lock", time_="3:12", date="Tuesday, December 9", contact="Mom", msgs=(), stamp=""):
    w, h = 620 * s, 1260 * s
    x0, y0 = cx - w / 2, cy - h / 2
    d.rounded_rectangle((x0 - 6, y0 - 6, x0 + w + 6, y0 + h + 6), int(96 * s), fill=(120, 125, 140))
    d.rounded_rectangle((x0, y0, x0 + w, y0 + h), int(90 * s), fill=(5, 5, 8))
    sx0, sy0, sx1, sy1 = x0 + 22 * s, y0 + 22 * s, x0 + w - 22 * s, y0 + h - 22 * s
    d.rounded_rectangle((sx0, sy0, sx1, sy1), int(70 * s), fill=(14, 20, 46))
    d.rounded_rectangle((cx - 90 * s, sy0 + 22 * s, cx + 90 * s, sy0 + 68 * s), int(24 * s), fill=(0, 0, 0))
    if mode == "lock":
        d.text((cx, sy0 + 190 * s), date, font=ft(POPM, 30 * s), fill=(220, 225, 240), anchor="mm")
        d.text((cx, sy0 + 320 * s), time_, font=cond(190 * s, 500, 100), fill=(235, 240, 255), anchor="mm")
        for i, (who, txt) in enumerate(msgs):
            ny = sy0 + 520 * s + i * 230 * s
            d.rounded_rectangle((sx0 + 26 * s, ny, sx1 - 26 * s, ny + 200 * s), int(40 * s), fill=(60, 66, 90))
            d.rounded_rectangle((sx0 + 50 * s, ny + 26 * s, sx0 + 110 * s, ny + 86 * s), int(16 * s), fill=(60, 200, 90))
            d.rounded_rectangle((sx0 + 64 * s, ny + 42 * s, sx0 + 96 * s, ny + 66 * s), int(10 * s), fill=(255, 255, 255))
            d.text((sx0 + 130 * s, ny + 56 * s), who, font=ft(POP, 34 * s), fill=(255, 255, 255), anchor="lm")
            d.text((sx1 - 50 * s, ny + 56 * s), "now", font=ft(POPM, 26 * s), fill=(190, 195, 210), anchor="rm")
            f = ft(POPM, 30 * s); lines = _wrap(txt, f, sx1 - sx0 - 120 * s)[:2]
            for j, l in enumerate(lines):
                d.text((sx0 + 50 * s, ny + 120 * s + j * 40 * s), l, font=f, fill=(235, 238, 248), anchor="lm")
    else:
        d.rectangle((sx0, sy0 + 90 * s, sx1, sy0 + 220 * s), fill=(24, 30, 58))
        d.ellipse((cx - 40 * s, sy0 + 100 * s, cx + 40 * s, sy0 + 180 * s), fill=(110, 120, 150))
        d.text((cx, sy0 + 142 * s), contact[0], font=ft(POP, 40 * s), fill=(255, 255, 255), anchor="mm")
        d.text((cx, sy0 + 202 * s), contact, font=ft(POPM, 28 * s), fill=(230, 232, 240), anchor="mm")
        y = sy0 + 280 * s
        if stamp: d.text((cx, y), stamp, font=ft(POPM, 24 * s), fill=(160, 165, 185), anchor="mm"); y += 50 * s
        f = ft(POPM, 34 * s)
        for side, txt in msgs:
            lines = _wrap(txt, f, (sx1 - sx0) * 0.66)
            bh = 30 * s + len(lines) * 46 * s
            bw = max(f.getlength(l) for l in lines) + 50 * s
            if side == "in": bx0 = sx0 + 30 * s; col = (58, 62, 80)
            else: bx0 = sx1 - 30 * s - bw; col = (40, 120, 255)
            d.rounded_rectangle((bx0, y, bx0 + bw, y + bh), int(34 * s), fill=col)
            for j, l in enumerate(lines):
                d.text((bx0 + 25 * s, y + 38 * s + j * 46 * s), l, font=f, fill=(255, 255, 255), anchor="lm")
            y += bh + 26 * s
        d.rounded_rectangle((sx0 + 30 * s, sy1 - 110 * s, sx1 - 30 * s, sy1 - 50 * s), int(30 * s), outline=(80, 85, 110), width=3)
        d.text((sx0 + 60 * s, sy1 - 80 * s), "Message", font=ft(POPM, 26 * s), fill=(110, 115, 140), anchor="lm")
    d.rounded_rectangle((cx - 110 * s, sy1 - 30 * s, cx + 110 * s, sy1 - 20 * s), 6, fill=(230, 230, 240))

def _wrap(text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if f.getlength(t) <= maxw or not cur: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

# ------------------------------------------------------------------ peephole
def peephole_view(cx, cy, r, t, smile=1.0, press=0.0):
    im = Image.new("RGB", (CW, CH), (0, 0, 0)); d = ImageDraw.Draw(im, "RGBA")
    view = Image.fromarray(vgrad(CH, CW, (60, 50, 40), (20, 16, 14)).copy()); vd = ImageDraw.Draw(view, "RGBA")
    vd.ellipse((cx - 500, cy - 900, cx + 500, cy - 100), fill=(255, 220, 140, 40))
    vd.ellipse((cx - 70, cy - 720, cx + 70, cy - 620), fill=(255, 230, 170))
    s = 1.2 + 1.6 * press
    hy = cy - 60 + 140 * press
    vd.rectangle((cx - 260 * s, hy + 150 * s, cx + 260 * s, cy + 1200), fill=(40, 46, 70))
    vd.line((cx, hy + 150 * s, cx, hy + 500 * s), fill=(30, 34, 50), width=int(10 * s))
    # dad: normal face that smiles too wide
    hr = 170 * s
    vd.ellipse((cx - hr, hy - hr, cx + hr, hy + hr), fill=(232, 234, 242), outline=(0, 0, 0), width=8)
    vd.chord((cx - hr, hy - hr * 1.02, cx + hr, hy + hr * 0.1), 180, 360, fill=(60, 44, 36))
    for sd in (-1, 1):
        ex = cx + sd * hr * 0.32; ey = hy - hr * 0.02
        vd.ellipse((ex - hr * 0.07, ey - hr * 0.11, ex + hr * 0.07, ey + hr * 0.11), fill=(0, 0, 0))
    gw = hr * (0.25 + 0.6 * smile); gy = hy + hr * 0.35; gh = hr * (0.05 + 0.22 * smile)
    vd.chord((cx - gw, gy - gh, cx + gw, gy + gh), 0, 180, fill=(20, 6, 8))
    for i in range(17):
        x = cx - gw * 0.92 + i * gw * 1.84 / 16
        vd.line((x, gy + 2, x, gy + gh * 0.6 * math.sqrt(max(0, 1 - ((x - cx) / gw) ** 2))), fill=(240, 240, 230), width=5)
    # fisheye-ish: blur edges + circular mask
    view = view.filter(ImageFilter.GaussianBlur(1.2))
    mask = Image.new("L", (CW, CH), 0); md = ImageDraw.Draw(mask)
    md.ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(18))
    im.paste(view, (0, 0), mask)
    d.ellipse((cx - r - 30, cy - r - 30, cx + r + 30, cy + r + 30), outline=(20, 20, 24), width=60)
    return im

# ------------------------------------------------------------------ living room (Christmas Eve)
def bg_living():
    im, d = room_base((30, 26, 58), (16, 14, 36), (34, 24, 26))
    window(d, 820, 640, 1220, 1100)
    d.rectangle((828, 1040, 1212, 1092), fill=(200, 210, 230))            # snow on the sill outside
    # fireplace left-back with dead embers
    d.rectangle((40, 1180, 360, FLOOR), fill=(60, 40, 40), outline=(20, 12, 12), width=8)
    d.rectangle((20, 1150, 380, 1190), fill=(80, 56, 50))
    d.rectangle((100, 1380, 300, FLOOR), fill=(8, 6, 8))
    d.ellipse((130, 1700, 270, 1750), fill=(120, 40, 20))
    for x in (90, 190, 290): d.polygon([(x, 1190), (x + 40, 1190), (x + 44, 1290), (x - 4, 1290)], fill=(150, 30, 30))  # stockings
    # tree (center-left)
    tx = 560
    for i, (w, y0, y1) in enumerate([(420, 1350, 1700), (340, 1080, 1420), (250, 840, 1150), (150, 660, 900)]):
        d.polygon([(tx, y0), (tx + w / 2, y1), (tx - w / 2, y1)], fill=(18 + i * 3, 52 + i * 4, 34 + i * 2), outline=(8, 26, 16), width=6)
    d.rectangle((tx - 30, 1700, tx + 30, FLOOR), fill=(60, 40, 28))
    d.polygon([(tx, 600), (tx + 22, 650), (tx + 70, 655), (tx + 32, 685), (tx + 45, 735), (tx, 705), (tx - 45, 735), (tx - 32, 685), (tx - 70, 655), (tx - 22, 650)], fill=(120, 110, 70))
    # ordinary presents
    for (x0, y0, x1, col) in [(300, 1640, 460, (40, 80, 150)), (470, 1680, 590, (130, 120, 40)), (620, 1660, 760, (40, 110, 70))]:
        d.rectangle((x0, y0, x1, FLOOR + 10), fill=col, outline=(10, 10, 14), width=5)
        d.rectangle(((x0 + x1) / 2 - 8, y0, (x0 + x1) / 2 + 8, FLOOR + 10), fill=(230, 220, 200))
    return im

TREE_LIGHTS = [(560 + dx, y) for y, xs in [(760, (-40, 30)), (900, (-80, 0, 70)), (1020, (-110, -30, 60, 120)), (1150, (-150, -60, 40, 140)),
                                           (1280, (-170, -80, 10, 100, 170)), (1420, (-180, -90, 0, 90, 180)), (1560, (-160, -60, 50, 150))] for dx in xs]
LIGHT_COLS = [(255, 70, 70), (255, 210, 80), (90, 200, 255), (120, 255, 120)]

def tree_lights(d, on=1.0, t=0.0):
    n = len(TREE_LIGHTS); k = int(round(n * clamp(on)))
    for i, (x, y) in enumerate(TREE_LIGHTS):
        if i < n - k:  # lights go out from the top down
            d.ellipse((x - 10, y - 10, x + 10, y + 10), fill=(30, 30, 34)); continue
        c = LIGHT_COLS[i % 4]; tw = 0.75 + 0.25 * math.sin(t * 3 + i * 1.7)
        d.ellipse((x - 34, y - 34, x + 34, y + 34), fill=c + (int(50 * tw),))
        d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=tuple(int(v * tw) for v in c))

def snow(d, t, box=(836, 654, 1206, 1036)):
    x0, y0, x1, y1 = box
    for i in range(40):
        x = x0 + ((i * 97.3 + math.sin(t + i) * 20) % (x1 - x0)); y = y0 + ((i * 53.1 + t * 60 * (0.6 + (i % 5) * 0.15)) % (y1 - y0))
        d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(220, 225, 240, 200))

def extra_present(d, cx, by, s, breathe=0.0, lid=0.0, eyes=0.0, t=0.0):
    """The extra gift. by = floor line. breathe 0..1 = how much it swells. lid 0..1 lifts the lid; eyes glow in the gap."""
    sw = 1 + breathe * 0.035 * (0.5 + 0.5 * math.sin(t * 2.6))
    w = 300 * s * sw; h = 230 * s * sw; lh = 60 * s
    d.ellipse((cx - w * 0.6, by - 20, cx + w * 0.6, by + 30), fill=(0, 0, 0, 120))
    d.rectangle((cx - w / 2, by - h, cx + w / 2, by), fill=(150, 20, 30), outline=(40, 4, 8), width=6)
    d.rectangle((cx - 12 * s, by - h, cx + 12 * s, by), fill=(220, 190, 90))
    gap = lid * 80 * s; ly = by - h - lh * 0.6 - gap
    if by - h - (ly + lh) > 4:
        d.rectangle((cx - w / 2 + 8, ly + lh, cx + w / 2 - 8, by - h + 6), fill=(2, 0, 2))
        if eyes > 0:
            ey = (ly + lh + by - h) / 2
            for sx in (-1, 1):
                ex = cx + sx * 50 * s; r = 13 * s * eyes
                d.ellipse((ex - r * 2.4, ey - r * 1.4, ex + r * 2.4, ey + r * 1.4), fill=(255, 240, 200, 60))
                d.ellipse((ex - r, ey - r * 0.6, ex + r, ey + r * 0.6), fill=(255, 250, 230))
    d.rectangle((cx - w / 2 - 14 * s, ly, cx + w / 2 + 14 * s, ly + lh), fill=(170, 26, 36), outline=(40, 4, 8), width=6)
    d.rectangle((cx - 12 * s, ly, cx + 12 * s, ly + lh), fill=(220, 190, 90))
    d.ellipse((cx - 70 * s, ly - 46 * s, cx - 4 * s, ly + 6 * s), outline=(220, 190, 90), width=int(12 * s))
    d.ellipse((cx + 4 * s, ly - 46 * s, cx + 70 * s, ly + 6 * s), outline=(220, 190, 90), width=int(12 * s))
    # tag
    tx, ty = cx + w / 2 - 40 * s, by - h * 0.55
    d.line((cx + w / 2 - 70 * s, ly + lh, tx, ty), fill=(220, 190, 90), width=3)
    d.polygon([(tx, ty), (tx + 90 * s, ty - 10 * s), (tx + 100 * s, ty + 40 * s), (tx + 10 * s, ty + 50 * s)], fill=(235, 228, 210), outline=(60, 50, 40))

# ------------------------------------------------------------------ snowed-in cabin (05 Footprints)
def bg_snowyard():
    im = Image.fromarray(vgrad(CH, CW, (8, 12, 34), (30, 40, 80)).copy())
    d = ImageDraw.Draw(im, "RGBA")
    d.ellipse((180, 260, 330, 410), fill=(225, 230, 245)); d.ellipse((150, 230, 360, 440), fill=(225, 230, 245, 30))
    for i in range(60):
        x = (i * 211.7) % CW; y = 120 + (i * 97.3) % 700
        d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(230, 235, 255, 120))
    # snow ground
    g = vgrad(CH - 1080, CW, (150, 165, 205), (215, 225, 245))
    im.paste(Image.fromarray(g.copy()), (0, 1080)); d = ImageDraw.Draw(im, "RGBA")
    # pine treeline
    for i in range(16):
        x = -40 + i * 92 + (i * 37) % 40; h = 300 + (i * 71) % 180; y = 1100
        for k in range(4):
            w = 120 - k * 24; yy = y - k * h / 4
            d.polygon([(x, yy - h / 2.2), (x + w / 2, yy), (x - w / 2, yy)], fill=(6, 10, 20))
            d.polygon([(x, yy - h / 2.2), (x + w / 4, yy - h / 6), (x - w / 4, yy - h / 6)], fill=(200, 210, 235, 60))
    # cabin (right)
    d.rectangle((820, 760, CW, 1640), fill=(52, 34, 26))
    for y in range(780, 1640, 44): d.line((820, y, CW, y), fill=(30, 20, 14), width=6)
    d.polygon([(760, 790), (CW + 60, 790), (CW + 60, 600), (1100, 520)], fill=(210, 220, 240))   # snowy roof
    d.rectangle((880, 1160, 1080, 1610), fill=(34, 22, 16), outline=(16, 10, 8), width=10)       # door
    d.ellipse((1045, 1380, 1065, 1400), fill=(200, 180, 90))
    d.rectangle((1150, 980, 1330, 1160), fill=(255, 196, 110), outline=(30, 20, 14), width=12)   # warm window
    d.line((1240, 980, 1240, 1160), fill=(30, 20, 14), width=8); d.line((1150, 1070, 1330, 1070), fill=(30, 20, 14), width=8)
    d.polygon([(1150, 1160), (1330, 1160), (1420, 1500), (1080, 1500)], fill=(255, 210, 140, 30))
    d.rectangle((840, 1600, 1120, 1660), fill=(190, 200, 225)); d.rectangle((840, 1600, 1120, 1612), fill=(90, 70, 60))  # porch step
    return im

PRINT_PATH = [(150 + (980 - 150) * u + math.sin(u * 7) * 60 * (1 - u), 1110 + (1580 - 1110) * u ** 1.4) for u in [i / 11 for i in range(12)]]

def barefoot(d, x, y, s, ang=0.0, col=(70, 80, 120, 200)):
    """One bare footprint: heel/sole oval plus five toes, pointing 'up' the path."""
    ca, sa = math.cos(ang), math.sin(ang)
    def P(px, py): return (x + px * ca - py * sa, y + px * sa + py * ca)
    pts = [P(14 * s * math.cos(a), 30 * s * math.sin(a)) for a in [i * math.pi / 10 for i in range(20)]]
    d.polygon(pts, fill=col)
    for i, (tx, tr) in enumerate([(-11, 6), (-4, 5), (3, 4.5), (9, 4), (14, 3.5)]):
        cx, cy = P(tx * s, -38 * s + abs(i - 1) * 2.5 * s); r = tr * s
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col)

def footprints(d, k=1.0, col=(70, 80, 120, 210)):
    n = int(round(len(PRINT_PATH) * clamp(k)))
    for i in range(n):
        x, y = PRINT_PATH[i]; s = 0.45 + 1.1 * (y - 1110) / 470
        nx, ny = PRINT_PATH[min(i + 1, len(PRINT_PATH) - 1)] if i < len(PRINT_PATH) - 1 else (x + 1, y + 1)
        ang = math.atan2(ny - y, nx - x) + math.pi / 2 + math.pi
        off = (14 if i % 2 else -14) * s
        barefoot(d, x + off, y, s, ang, col)

def treeline_figure(d, x, y, s, show=1.0):
    if show <= 0: return
    a = int(255 * clamp(show))
    d.rectangle((x - 16 * s, y - 330 * s, x + 16 * s, y), fill=(4, 6, 12, a))
    d.ellipse((x - 34 * s, y - 400 * s, x + 34 * s, y - 320 * s), fill=(225, 225, 230, a))
    for ex in (-12, 12): d.ellipse((x + ex * s - 5 * s, y - 368 * s, x + ex * s + 5 * s, y - 356 * s), fill=(0, 0, 0, a))
    for side in (-1, 1): d.line((x + side * 16 * s, y - 300 * s, x + side * 40 * s, y - 60 * s), fill=(4, 6, 12, a), width=int(9 * s))

def wet_prints(d, k=1.0):
    """Wet bare prints from the front door across the hall floor and up the stairs."""
    pts = [(640 - i * 70, 1880 - i * 18) for i in range(7)] + [((300 - j * 26) / 2 + 20, FLOOR - j * 90 - 40) for j in range(9)]
    n = int(round(len(pts) * clamp(k)))
    for i in range(n):
        x, y = pts[i]; s = 1.3 if i < 7 else 0.75
        barefoot(d, x + (10 if i % 2 else -10) * s, y, s, -0.9 if i < 7 else 0.0, (110, 160, 230, 150))
        d.ellipse((x - 6, y + 30 * s, x + 4, y + 36 * s), fill=(200, 230, 255, 120))

def stair_watcher(d, show=1.0, grin=1.0):
    if show <= 0: return
    a = int(255 * clamp(show)); y = FLOOR - 8 * 90 - 90
    d.ellipse((-40, y - 170, 190, y + 40), fill=(20, 16, 18, a))
    mask_face(d, 80, y - 60, 190 * clamp(show), grin=grin)
    for i in range(4): d.line((60 + i * 22, y + 10, 70 + i * 26, y + 70), fill=(220, 220, 225, a), width=9)

# ---------------------------------------------------------------- analog TV (Emergency Alert story)
TV_GREEN = (150, 255, 170)

def tv_content(w, h, mode="static", t=0.0, lines=(), show=0.0, grin=1.0, addr=""):
    """What the old TV shows. static = snow; alert = emergency card; cam = grainy live camera of your own living room."""
    w, h = int(w), int(h)
    rng = np.random.default_rng(int(t * 30) + 7)
    if mode == "static":
        n = rng.integers(20, 235, (h // 6 + 1, w // 6 + 1), dtype=np.uint8)
        im = Image.fromarray(n).resize((w, h), Image.NEAREST).convert("RGB")
    elif mode == "alert":
        im = Image.fromarray(vgrad(h, w, (6, 10, 60), (0, 0, 20)).copy())
        d = ImageDraw.Draw(im, "RGBA")
        bh = int(h * 0.2)
        d.rectangle((0, int(h * 0.06), w, int(h * 0.06) + bh), fill=(200, 20, 20) if int(t * 2) % 2 == 0 else (150, 10, 10))
        f = cond(int(bh * 0.55), 900, 100)
        d.text((w / 2, int(h * 0.06) + bh / 2), "EMERGENCY ALERT", font=f, fill=(255, 255, 255), anchor="mm")
        fl = cond(int(h * 0.085), 800, 100); y = int(h * 0.36)
        for ln in lines:
            d.text((w / 2, y), ln.lstrip("!"), font=fl, fill=(255, 255, 255) if not ln.startswith("!") else (255, 230, 60), anchor="mm")
            y += int(h * 0.115)
        if addr:
            d.rectangle((0, int(h * 0.84), w, h), fill=(240, 240, 240))
            d.text((w / 2 - (t * 140) % (w * 0.6) + w * 0.3, int(h * 0.92)), addr, font=cond(int(h * 0.07), 800, 100), fill=(10, 10, 10), anchor="mm")
    else:  # cam
        im = Image.fromarray(vgrad(h, w, (14, 40, 22), (4, 14, 8)).copy())
        d = ImageDraw.Draw(im, "RGBA")
        fy = int(h * 0.7)
        d.rectangle((0, fy, w, h), fill=(10, 30, 16))
        d.rectangle((int(w * 0.12), int(h * 0.12), int(w * 0.36), int(h * 0.42)), outline=(40, 90, 50), width=6)   # window
        # glowing TV far wall (seen from behind the couch)
        d.rectangle((int(w * 0.42), int(h * 0.34), int(w * 0.62), int(h * 0.52)), fill=(120, 200, 140))
        # couch back and the back of your head
        d.rounded_rectangle((int(w * 0.18), int(h * 0.6), int(w * 0.84), int(h * 0.86)), 30, fill=(20, 52, 28))
        hx, hy = int(w * 0.52), int(h * 0.58)
        d.ellipse((hx - w * 0.07, hy - w * 0.08, hx + w * 0.07, hy + w * 0.06), fill=(8, 22, 12))
        if show > 0:
            a = int(255 * clamp(show)); fx, fyy = int(w * 0.52 + w * 0.17), int(h * 0.62)
            tall = h * (0.45 + 0.12 * show)
            d.rectangle((fx - w * 0.05, fyy - tall, fx + w * 0.05, fyy + h * 0.25), fill=(2, 8, 4, a))
            for sd in (-1, 1):
                d.line((fx + sd * w * 0.05, fyy - tall * 0.78, fx + sd * w * 0.12, fyy - tall * 0.1), fill=(2, 8, 4, a), width=int(w * 0.025))
            hd = h * 0.17 * (0.8 + 0.4 * show)
            fimg = Image.new("RGBA", (int(hd), int(hd * 1.1)), (0, 0, 0, 0)); fd = ImageDraw.Draw(fimg, "RGBA")
            mask_face(fd, hd / 2, hd * 0.55, hd * 0.95, grin=grin)
            fimg.putalpha(Image.fromarray((np.array(fimg.split()[3]) * clamp(show)).astype(np.uint8)))
            im.paste(fimg, (int(fx - hd / 2), int(fyy - tall - hd * 0.7)), fimg)
        g = np.array(im).astype(np.int16)
        g[..., 0] = g[..., 0] * 0.55; g[..., 2] = g[..., 2] * 0.55
        g += rng.integers(-28, 28, g.shape[:2], dtype=np.int16)[..., None]
        im = Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im, "RGBA")
        fo = cond(int(h * 0.06), 800, 100)
        d.text((int(w * 0.05), int(h * 0.05)), "LIVE  CAM 2  LIVING ROOM", font=fo, fill=TV_GREEN)
        if int(t * 2) % 2 == 0: d.ellipse((int(w * 0.86), int(h * 0.05), int(w * 0.86) + int(h * 0.05), int(h * 0.1)), fill=(255, 40, 40))
        d.text((int(w * 0.05), int(h * 0.9)), "03:33:%02d" % (int(t) % 60), font=fo, fill=TV_GREEN)
    # scanlines + roll bar
    d = ImageDraw.Draw(im, "RGBA")
    for y in range(0, h, 6): d.line((0, y, w, y), fill=(0, 0, 0, 70), width=2)
    ry = int((t * 220) % (h + 120)) - 60
    d.rectangle((0, ry, w, ry + 50), fill=(255, 255, 255, 18))
    return im

def crt(im, d, cx, cy, sw, sh, mode, t, P):
    """Draws a chunky CRT set centered on (cx, cy) with screen size sw x sh."""
    bx = sw * 0.12
    d.rounded_rectangle((cx - sw / 2 - bx, cy - sh / 2 - bx, cx + sw / 2 + bx, cy + sh / 2 + bx * 2.2), int(bx), fill=(46, 40, 36), outline=(18, 14, 12), width=10)
    for i in range(3): d.ellipse((cx + sw / 2 - bx * (1.2 + i * 0.9), cy + sh / 2 + bx * 0.9, cx + sw / 2 - bx * (0.6 + i * 0.9), cy + sh / 2 + bx * 1.5), fill=(20, 18, 16))
    scr = tv_content(sw, sh, mode, t, P.get("lines", ()), P.get("show", 0.0), P.get("grin", 1.0), P.get("addr", ""))
    m = Image.new("L", scr.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, scr.size[0], scr.size[1]), int(sw * 0.06), fill=255)
    im.paste(scr, (int(cx - sw / 2), int(cy - sh / 2)), m)
    glow = (150, 170, 255, 26) if mode != "cam" else (120, 255, 140, 22)
    d.ellipse((cx - sw * 1.1, cy - sh * 1.1, cx + sw * 1.1, cy + sh * 1.1), fill=glow)

def bg_tvroom():
    im, d = room_base((18, 20, 40), (8, 9, 20), (16, 14, 20))
    window(d, 80, 520, 420, 980)
    d.rectangle((420, 1420, 930, FLOOR), fill=(40, 30, 24), outline=(14, 10, 8), width=8)   # TV stand
    return im

# ------------------------------------------------------------------ under the stairs (Secret Knock Part 2)
def hall_door_open(d, k):
    """Front door of bg_hall swinging inward: k 0 = shut, 1 = wide open (porch light spills in)."""
    if k <= 0.01: return
    x0, y0, x1, y1 = 420, 760, 930, FLOOR
    d.rectangle((x0, y0, x1, y1), fill=(8, 6, 6))
    d.polygon([(x0, y1), (x1, y1), (x1 + 260 * k, y1 + 420 * k), (x0 - 120 * k, y1 + 420 * k)], fill=(255, 210, 140, int(60 * k)))
    d.rectangle((x0 + 30, y0 + 30, x1 - 30, y1), fill=(30, 26, 22, int(160 * (1 - k))))
    w = (x1 - x0) * (1 - 0.82 * k)
    d.polygon([(x0, y0), (x0 + w, y0 - 40 * k), (x0 + w, y1 + 40 * k), (x0, y1)], fill=(70, 46, 34), outline=(20, 12, 8))

def stair_slats(im, look=(0.4, -0.1), emo="scared", show_head=True):
    """Foreground: you, peeking out from under the stairs between dark risers."""
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    d.polygon([(0, 0), (CW, 0), (CW, 380), (0, 1150)], fill=(6, 5, 8, 250))          # underside of the staircase
    for i, x in enumerate(range(-40, CW, 340)):
        d.rectangle((x, 0, x + 85, CH), fill=(8, 6, 8, 245))                        # balusters / risers
        d.line((x + 83, 0, x + 83, CH), fill=(60, 60, 90, 120), width=4)
    d.rectangle((0, CH - 260, CW, CH), fill=(5, 4, 6, 250))
    im.paste(ov, (0, 0), ov)
    if show_head:
        dd = ImageDraw.Draw(im, "RGBA")
        hero_head(dd, 170, CH - 330, 210, look=look, emo=emo)

# ------------------------------------------------------------------ closet bedroom (Goodnight Tap)
def bg_closetroom():
    im, d = room_base((24, 34, 72), (14, 20, 46), (22, 22, 34))
    window(d, 70, 600, 360, 1000); moonbeam(d, 70, 600, 360, 1000, 18)
    # bedroom door (right), shut by default
    d.rectangle((1040, 880, 1300, FLOOR), fill=(34, 44, 80), outline=(12, 16, 30), width=8)
    d.ellipse((1070, 1300, 1094, 1324), fill=(160, 150, 110))
    # closet frame + recess (doors drawn per frame)
    d.rectangle((450, 680, 850, FLOOR), fill=(4, 4, 8), outline=(70, 66, 80), width=16)
    # nightstand + clock
    d.rectangle((870, 1460, 1010, FLOOR), fill=(50, 36, 28)); d.rounded_rectangle((885, 1400, 995, 1460), 10, fill=(10, 10, 12))
    return im

def closet_doors(d, gap=0.0, eyes=0.0, fingers=0.0, t=0.0, tall=1.0):
    """Two closet doors meeting at x=650. gap 0..1 opens a dark slit; eyes / fingers appear in it."""
    x0, x1, y0, y1, mid = 458, 842, 688, FLOOR, 650
    g = 150 * gap
    lc, rc = (60, 52, 70), (56, 48, 66)
    d.rectangle((x0, y0, mid - 4, y1), fill=lc, outline=(24, 20, 30), width=6)
    d.rectangle((mid + 4 + g, y0, x1 + g * 0.2, y1), fill=rc, outline=(24, 20, 30), width=6)
    for (a, b) in ((x0, mid - 4), (mid + 4 + g, x1 + g * 0.2)):
        for k in range(4):
            yy = y0 + 70 + k * 250
            d.rectangle((a + 30, yy, b - 30, yy + 190), outline=(40, 34, 48), width=5)
    d.ellipse((mid - 34, 1230, mid - 14, 1250), fill=(150, 140, 110))
    if eyes > 0.02:
        ey = 1000 - 60 * (tall - 1)
        a = int(255 * min(1, eyes))
        for ex in (mid + 22, mid + 50):
            if ex < mid + 4 + g - 4:
                d.ellipse((ex - 10, ey - 7, ex + 10, ey + 7), fill=(235, 235, 220, a))
                d.ellipse((ex - 3, ey - 3, ex + 3, ey + 3), fill=(0, 0, 0, a))
    if fingers > 0.02:
        for i in range(4):
            fy = 1120 + i * 34 + math.sin(t * 2 + i) * 3
            L = (60 + 130 * fingers) * (1 - 0.12 * abs(i - 1.5))
            pts = [(mid + 10, fy)]
            for j in range(1, 7):
                u = j / 6
                pts.append((mid + 10 - L * u, fy + 26 * u * u + math.sin(t * 3 + i + j) * 2))
            tip = pts[-1]
            pts.append((tip[0] - 10, tip[1] + 22))
            d.line(pts, fill=(30, 28, 34), width=13, joint="curve")
            d.line(pts, fill=(196, 196, 204), width=8, joint="curve")
            for j in (2, 4):
                kx, ky = pts[j]; d.ellipse((kx - 6, ky - 6, kx + 6, ky + 6), fill=(170, 170, 180))

def tap_marks(d, x, y, t, col=(255, 255, 255, 160)):
    ph = (t * 3) % 1
    if ph < 0.25:
        for i in range(5):
            a = math.radians(-60 + i * 30)
            d.line((x + math.cos(a) * 60, y + math.sin(a) * 60, x + math.cos(a) * 120, y + math.sin(a) * 120), fill=col, width=7)

def mom_in_doorway(d, show=1.0):
    """Bedroom door open, hall light behind, Mom's silhouette leaning in."""
    d.rectangle((1040, 880, 1300, FLOOR), fill=(250, 220, 150))
    d.polygon([(1040, FLOOR), (1300, FLOOR), (1350, CH), (820, CH)], fill=(255, 220, 150, 50))
    d.polygon([(1040, 880), (1120, 860), (1120, FLOOR + 20), (1040, FLOOR)], fill=(34, 44, 80), outline=(12, 16, 30))
    if show > 0.02:
        a = int(255 * show); c = (18, 16, 22, a)
        d.ellipse((1150, 980, 1260, 1110), fill=c)
        d.rounded_rectangle((1130, 1100, 1280, 1500), 50, fill=c)
        d.polygon([(1140, 1450), (1275, 1450), (1295, FLOOR), (1120, FLOOR)], fill=c)
        d.line((1150, 1150, 1080, 1120), fill=c, width=26)
