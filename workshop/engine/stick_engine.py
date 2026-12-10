"""Stick-figure 'Would you survive?' video engine. Pure Python: Pillow + numpy + ffmpeg."""
import math, os, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
GROUND = 1000
FB = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
FM = "/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf"
RED = (255, 59, 48); GREEN = (52, 199, 89); YEL = (255, 204, 0); WHITE = (255, 255, 255)

_fc = {}
def font(p, s):
    s = max(8, int(s))
    if (p, s) not in _fc: _fc[(p, s)] = ImageFont.truetype(p, s)
    return _fc[(p, s)]

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def eo(t): t = clamp(t); return 1 - (1 - t) ** 3
def eio(t): t = clamp(t); return 3 * t * t - 2 * t * t * t
def eob(t):
    t = clamp(t); c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2
def lerp(a, b, k): return a + (b - a) * k

def wrap(text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if f.getlength(t) <= maxw or not cur: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def outlined(d, xy, text, f, fill, anchor="mm", sw=6):
    d.text(xy, text, font=f, fill=fill, anchor=anchor, stroke_width=sw, stroke_fill=(0, 0, 0))

# ============================================================ stick figures
L_T, L_UA, L_FA, L_TH, L_SH, HEAD = 120, 66, 62, 84, 84, 32

def pose(name, ph=0.0, t=0.0):
    """Angles in degrees, 0 = straight down, + = toward facing direction. lean: torso tilt."""
    s = math.sin
    p = dict(lean=0, la=-12, lb=-8, ra=12, rb=8, lh=-4, lk=0, rh=4, rk=0, rot=0, dy=0)
    if name == "stand":
        p.update(la=-10 + 2 * s(t * 2), ra=10 - 2 * s(t * 2))
    elif name == "scared":
        j = 3 * s(t * 40)
        p.update(lean=-6 + j * 0.3, la=-150 + j, lb=-30, ra=150 - j, rb=30, lh=-10, lk=12, rh=10, rk=12)
    elif name == "shiver":
        j = 2.5 * s(t * 45)
        p.update(lean=8, la=40 + j, lb=110, ra=-30 + j, rb=-110, lh=-6, lk=6, rh=6, rk=6)
    elif name == "walk":
        a = s(ph * 2 * math.pi)
        p.update(lean=4, la=-25 * a, lb=-15, ra=25 * a, rb=15, lh=28 * a, lk=-18 * max(0, -a) - 8, rh=-28 * a, rk=-18 * max(0, a) - 8)
    elif name == "run":
        a = s(ph * 2 * math.pi)
        p.update(lean=16, la=-55 * a + 10, lb=-80, ra=55 * a + 10, rb=-80, lh=45 * a + 10, lk=-55 - 25 * max(0, -a), rh=-45 * a + 10, rk=-55 - 25 * max(0, a), dy=-12 * abs(a))
    elif name == "crouch":
        p.update(lean=45, la=60, lb=60, ra=40, rb=70, lh=80, lk=-140, rh=70, rk=-130)
    elif name == "yell":
        p.update(lean=-8, la=150, lb=10, ra=-150, rb=-10, lh=-12, rh=12)
    elif name == "phone":
        p.update(la=-10, lb=-6, ra=30, rb=150, lh=-4, rh=4)
    elif name == "push":
        p.update(lean=22, la=85, lb=0, ra=95, rb=-5, lh=-18, lk=-8, rh=22, rk=-4)
    elif name == "sit":
        p.update(lean=-4, la=30, lb=40, ra=36, rb=46, lh=88, lk=-88, rh=92, rk=-92)
    elif name == "climb":
        a = s(t * 9)
        p.update(lean=-4, la=170 + 15 * a, lb=0, ra=-170 + 15 * a, rb=0, lh=-10 + 20 * a, lk=10, rh=10 - 20 * a, rk=10)
    elif name == "crawl":
        a = s(ph * 2 * math.pi)
        p.update(lean=78, la=10 + 18 * a, lb=0, ra=10 - 18 * a, rb=0, lh=8 - 14 * a, lk=-95, rh=8 + 14 * a, rk=-95)
    elif name == "sit_scared":
        p.update(lean=-4, la=-150, lb=-30, ra=150, rb=30, lh=88, lk=-88, rh=92, rk=-92)
    elif name == "sit_push":
        p.update(lean=10, la=88, lb=0, ra=96, rb=-4, lh=88, lk=-88, rh=92, rk=-92)
    elif name == "sit_phone":
        p.update(lean=-4, la=30, lb=40, ra=30, rb=150, lh=88, lk=-88, rh=92, rk=-92)
    elif name == "lie":
        p.update(rot=-90, la=-15, lb=0, ra=15, rb=0, lh=-3, rh=3)
    elif name == "wave":
        p.update(la=-10, ra=150 + 20 * s(t * 10), rb=20)
    elif name == "fight":
        a = s(t * 10)
        p.update(lean=10, la=70 + 20 * a, lb=-100, ra=80 - 20 * a, rb=-110, lh=-20, lk=10, rh=20, rk=-10)
    return p

def blend_pose(p1, p2, k):
    return {key: lerp(p1[key], p2[key], k) for key in p1}

def _pt(o, ang, l, f):
    a = math.radians(ang)
    return (o[0] + f * math.sin(a) * l, o[1] + math.cos(a) * l)

def figure_points(p, face):
    f = face
    hip = (0.0, 0.0)
    lean = math.radians(p["lean"])
    neck = (hip[0] + f * math.sin(lean) * L_T, hip[1] - math.cos(lean) * L_T)
    head = (neck[0] + f * math.sin(lean) * (HEAD + 6), neck[1] - math.cos(lean) * (HEAD + 6))
    sh = (lerp(neck[0], hip[0], 0.1), lerp(neck[1], hip[1], 0.1))
    le = _pt(sh, p["la"], L_UA, f); lhd = _pt(le, p["la"] + p["lb"], L_FA, f)
    re = _pt(sh, p["ra"], L_UA, f); rhd = _pt(re, p["ra"] + p["rb"], L_FA, f)
    lkn = _pt(hip, p["lh"], L_TH, f); lft = _pt(lkn, p["lh"] + p["lk"], L_SH, f)
    rkn = _pt(hip, p["rh"], L_TH, f); rft = _pt(rkn, p["rh"] + p["rk"], L_SH, f)
    pts = dict(hip=hip, neck=neck, head=head, sh=sh, le=le, lhd=lhd, re=re, rhd=rhd, lkn=lkn, lft=lft, rkn=rkn, rft=rft)
    base = max(lft[1], rft[1])
    rot = math.radians(p["rot"]) * f
    out = {}
    for k, (x, y) in pts.items():
        y -= base
        if rot:
            # rotate around the feet
            x, y = x * math.cos(rot) - y * math.sin(rot), x * math.sin(rot) + y * math.cos(rot)
        out[k] = (x, y)
    if p["rot"]:
        lo = max(v[1] for v in out.values())
        out = {k: (v[0], v[1] - lo - 6) for k, v in out.items()}
    return out

def draw_figure(d, x, y, p, face=1, scale=1.0, color=WHITE, gender="m", emo="calm", entity=False, alpha=255):
    P = {k: (x + v[0] * scale, y + (v[1] + p.get("dy", 0)) * scale) for k, v in figure_points(p, face).items()}
    lw = int(12 * scale)
    col = color + (alpha,)
    segs = [("hip", "neck"), ("sh", "le"), ("le", "lhd"), ("sh", "re"), ("re", "rhd"),
            ("hip", "lkn"), ("lkn", "lft"), ("hip", "rkn"), ("rkn", "rft")]
    rim = (120, 0, 0, alpha) if entity else (0, 0, 0, int(alpha * 0.85))
    for pass_col, extra in ((rim, 8 * scale), (col, 0)):
        w = int(lw + extra)
        for a, b in segs:
            d.line([P[a], P[b]], fill=pass_col, width=w)
        for k in P:
            if k == "head": continue
            r = w / 2; d.ellipse((P[k][0] - r, P[k][1] - r, P[k][0] + r, P[k][1] + r), fill=pass_col)
    hx, hy = P["head"]; hr = HEAD * scale
    if gender == "f" and not entity:
        # dress
        top = (lerp(P["hip"][0], P["neck"][0], 0.45), lerp(P["hip"][1], P["neck"][1], 0.45))
        vx, vy = P["hip"][0] - top[0], P["hip"][1] - top[1]
        ln = math.hypot(vx, vy) or 1; ux, uy = vx / ln, vy / ln; px, py = -uy, ux
        bot = (P["hip"][0] + vx * 0.55, P["hip"][1] + vy * 0.55)
        for wd, col in ((58 * scale, (0, 0, 0, alpha)), (50 * scale, (225, 60, 90, alpha))):
            d.polygon([top, (bot[0] + px * wd, bot[1] + py * wd), (bot[0] - px * wd, bot[1] - py * wd)], fill=col)
        # hair: long hair behind head
        d.ellipse((hx - hr * 1.15, hy - hr * 1.15, hx + hr * 1.15, hy + hr * 1.6), fill=(70, 40, 20, alpha), outline=(0, 0, 0, alpha), width=4)
    head_fill = (15, 15, 18, alpha) if entity else (250, 250, 250, alpha)
    d.ellipse((hx - hr - 4, hy - hr - 4, hx + hr + 4, hy + hr + 4), fill=rim)
    d.ellipse((hx - hr, hy - hr, hx + hr, hy + hr), fill=head_fill)
    if gender == "f" and not entity:
        d.chord((hx - hr, hy - hr, hx + hr, hy + hr * 0.3), 180, 360, fill=(70, 40, 20, alpha))
    # face
    fx = hx + face * hr * 0.25
    ey = hy - hr * 0.1
    if entity:
        for ex in (-0.32, 0.32):
            cx = fx + ex * hr
            d.ellipse((cx - 9 * scale, ey - 6 * scale, cx + 9 * scale, ey + 6 * scale), fill=(255, 40, 30, alpha))
            d.ellipse((cx - 4 * scale, ey - 3 * scale, cx + 4 * scale, ey + 3 * scale), fill=(255, 230, 200, alpha))
        return P
    ink = (20, 20, 20, alpha)
    if emo == "dead":
        for ex in (-0.32, 0.32):
            cx = fx + ex * hr; r = 7 * scale
            d.line((cx - r, ey - r, cx + r, ey + r), fill=ink, width=int(4 * scale))
            d.line((cx - r, ey + r, cx + r, ey - r), fill=ink, width=int(4 * scale))
        d.line((fx - hr * 0.3, hy + hr * 0.45, fx + hr * 0.3, hy + hr * 0.45), fill=ink, width=int(4 * scale))
        return P
    er = (7 if emo in ("scared", "yell") else 5) * scale
    for ex in (-0.32, 0.32):
        cx = fx + ex * hr
        d.ellipse((cx - er, ey - er, cx + er, ey + er), fill=ink)
    my = hy + hr * 0.45
    if emo == "scared":
        d.ellipse((fx - 7 * scale, my - 9 * scale, fx + 7 * scale, my + 7 * scale), fill=ink)
    elif emo == "yell":
        d.ellipse((fx - 11 * scale, my - 12 * scale, fx + 11 * scale, my + 10 * scale), fill=ink)
    elif emo == "happy":
        d.arc((fx - 14 * scale, my - 16 * scale, fx + 14 * scale, my + 6 * scale), 20, 160, fill=ink, width=int(4 * scale))
    else:
        d.line((fx - 10 * scale, my, fx + 10 * scale, my), fill=ink, width=int(4 * scale))
    return P

# ============================================================ scenes
def vgrad(h, w, c1, c2):
    y = np.linspace(0, 1, h)[:, None, None]
    return np.broadcast_to(np.array(c1) + (np.array(c2) - np.array(c1)) * y, (h, w, 3)).astype(np.uint8)

def pine(d, x, base, h, col):
    w = h * 0.42
    for i in range(3):
        y0 = base - h + i * h * 0.25
        d.polygon([(x, y0), (x - w * (0.6 + i * 0.2), y0 + h * 0.45), (x + w * (0.6 + i * 0.2), y0 + h * 0.45)], fill=col)
    d.rectangle((x - h * 0.03, base - h * 0.12, x + h * 0.03, base), fill=col)

def build_bg(kind):
    rng = np.random.default_rng(11)
    if kind in ("bedroom", "fire"):
        arr = vgrad(H, W, (18, 22, 42), (8, 10, 20)) if kind == "bedroom" else vgrad(H, W, (30, 22, 22), (10, 8, 8))
        im = Image.fromarray(arr.copy()); d = ImageDraw.Draw(im, "RGBA")
        d.rectangle((0, GROUND, W, H), fill=(32, 24, 20))
        for x in range(0, W, 120): d.line((x, GROUND, x - 60, H), fill=(22, 16, 14), width=3)
        # window with moon
        d.rectangle((90, 420, 360, 720), fill=(10, 16, 40), outline=(70, 70, 90), width=10)
        d.ellipse((230, 460, 310, 540), fill=(235, 235, 210))
        d.line((225, 420, 225, 720), fill=(70, 70, 90), width=8); d.line((90, 570, 360, 570), fill=(70, 70, 90), width=8)
        # bed
        d.rounded_rectangle((60, 880, 520, 990), 14, fill=(70, 60, 110)); d.rectangle((60, 820, 90, 1000), fill=(60, 40, 30))
        d.rounded_rectangle((100, 850, 230, 900), 20, fill=(220, 220, 230))
        # nightstand + clock
        d.rectangle((560, 900, 660, 1000), fill=(60, 40, 30))
        d.rounded_rectangle((572, 860, 648, 900), 8, fill=(15, 15, 15))
        # door frame (right)
        d.rectangle((780, 520, 1000, 1000), fill=(5, 5, 8)); d.rectangle((770, 510, 1010, 520), fill=(80, 60, 45))
        d.rectangle((770, 510, 782, 1000), fill=(80, 60, 45)); d.rectangle((998, 510, 1010, 1000), fill=(80, 60, 45))
        return im
    if kind == "forest":
        im = Image.fromarray(vgrad(H, W, (24, 36, 70), (10, 14, 26)).copy()); d = ImageDraw.Draw(im, "RGBA")
        for i in range(150):
            x, y = rng.integers(0, W), rng.integers(0, 600); r = rng.uniform(1, 2.5)
            d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, int(rng.integers(80, 200))))
        d.ellipse((760, 160, 900, 300), fill=(230, 230, 210))
        d.ellipse((790, 150, 930, 290), fill=(22, 34, 66))
        for layer, (col, n, hmin, hmax, base) in enumerate([((40, 58, 80), 12, 360, 520, 880), ((24, 36, 48), 9, 480, 680, 960), ((10, 14, 18), 6, 600, 900, 1040)]):
            for i in range(n):
                pine(d, rng.integers(-60, W + 60), base + rng.integers(-20, 30), rng.integers(hmin, hmax), col)
        d.rectangle((0, GROUND, W, H), fill=(16, 22, 20))
        for i in range(3): d.rectangle((0, 820 + i * 50, W, 880 + i * 50), fill=(150, 170, 200, 14))
        return im
    if kind == "street":
        im = Image.fromarray(vgrad(H, W, (10, 12, 30), (20, 18, 40)).copy()); d = ImageDraw.Draw(im, "RGBA")
        x = -20
        while x < W:
            w = rng.integers(140, 240); h = rng.integers(300, 600)
            d.rectangle((x, GROUND - 120 - h, x + w, GROUND - 120), fill=(14, 14, 24))
            for wy in range(GROUND - 100 - h, GROUND - 160, 60):
                for wx in range(x + 20, x + w - 30, 50):
                    if rng.random() < 0.25: d.rectangle((wx, wy, wx + 24, wy + 32), fill=(240, 200, 110))
            x += w + 10
        # 24/7 store on the right
        d.rectangle((700, 640, 1080, GROUND), fill=(30, 30, 40))
        d.rectangle((730, 760, 1050, GROUND - 10), fill=(250, 240, 200))
        d.rectangle((720, 660, 1060, 740), fill=(200, 30, 40))
        d.text((890, 700), "24/7 STORE", font=font(FB, 52), fill=WHITE, anchor="mm")
        d.rectangle((0, GROUND, W, GROUND + 40), fill=(60, 60, 66)); d.rectangle((0, GROUND + 40, W, H), fill=(26, 26, 30))
        for lx in (180, 560):
            d.rectangle((lx - 6, 560, lx + 6, GROUND), fill=(50, 50, 55)); d.rectangle((lx - 40, 552, lx + 10, 566), fill=(50, 50, 55))
        return im
    if kind == "car":
        im = Image.fromarray(vgrad(H, W, (20, 70, 80), (4, 18, 30)).copy()); d = ImageDraw.Draw(im, "RGBA")
        for i in range(10):
            x = rng.integers(0, W)
            d.polygon([(x, 0), (x + 120, 0), (x + 320, 1100), (x + 220, 1100)], fill=(120, 220, 220, 12))
        d.rectangle((0, GROUND + 40, W, H), fill=(30, 40, 30))
        for i in range(14):
            x = rng.integers(0, W); h = rng.integers(60, 200)
            d.line((x, GROUND + 40, x + rng.integers(-20, 20), GROUND + 40 - h), fill=(30, 90, 50), width=8)
        return im
    raise ValueError(kind)

def draw_car(d, cx, base, water, tilt=0):
    # side view, interior visible through big window
    body = [(cx - 400, base - 40), (cx + 400, base - 40), (cx + 400, base - 260), (cx + 250, base - 290), (cx + 140, base - 470),
            (cx - 220, base - 470), (cx - 330, base - 290), (cx - 400, base - 270)]
    d.polygon(body, fill=(170, 30, 40), outline=(20, 0, 0), width=8)
    win = [(cx + 110, base - 290), (cx + 120, base - 440), (cx - 200, base - 440), (cx - 300, base - 290)]
    d.polygon(win, fill=(30, 50, 60))
    for wx in (cx - 250, cx + 260):
        d.ellipse((wx - 90, base - 130, wx + 90, base + 50), fill=(15, 15, 15)); d.ellipse((wx - 40, base - 80, wx + 40, base), fill=(90, 90, 90))
    if water > 0:
        top = base - 40 - water * 430
        d.rectangle((cx - 300, max(top, base - 440), cx + 120, base - 290), fill=(40, 120, 150, 150))

def draw_door(d, k):
    # opening door into black frame: k 0 closed .. 1 open
    w = 220 * (1 - 0.75 * k)
    d.polygon([(780, 520), (780 + w, 520 + 30 * k), (780 + w, 1000 - 30 * k), (780, 1000)], fill=(110, 80, 55), outline=(40, 25, 15))
    d.ellipse((780 + w - 34, 760, 780 + w - 14, 780), fill=(200, 170, 80))

# ============================================================ overlays
def vignette(strength=0.75):
    yy, xx = np.mgrid[0:H, 0:W]
    dd = np.sqrt(((xx - W / 2) / (W * 0.65)) ** 2 + ((yy - 760) / (H * 0.55)) ** 2)
    a = (np.clip(dd - 0.45, 0, 1) / 0.55) ** 1.5 * 255 * strength
    return Image.fromarray(a.clip(0, 255).astype(np.uint8), "L")

def grain_layers(n=5, amp=34):
    rng = np.random.default_rng(4); out = []
    for i in range(n):
        g = rng.integers(0, 255, (H // 2, W // 2), dtype=np.uint8)
        im = Image.fromarray(g, "L").resize((W, H), Image.NEAREST)
        out.append((im, Image.new("L", (W, H), amp)))
    return out

def draw_car_lower(d, cx, base):
    body = [(cx - 400, base - 40), (cx + 400, base - 40), (cx + 400, base - 260), (cx + 250, base - 290), (cx - 330, base - 290), (cx - 400, base - 270)]
    d.polygon(body, fill=(170, 30, 40), outline=(20, 0, 0), width=8)
    d.line((cx - 90, base - 280, cx - 90, base - 60), fill=(120, 20, 28), width=6)
    d.rectangle((cx - 60, base - 220, cx - 10, base - 205), fill=(60, 10, 15))
    for wx in (cx - 250, cx + 260):
        d.ellipse((wx - 90, base - 130, wx + 90, base + 50), fill=(15, 15, 15)); d.ellipse((wx - 40, base - 80, wx + 40, base), fill=(90, 90, 90))
