"""Noir scene kit (engine v2): moody, cinematic night scenes built from light, not lines.

Everything is a dark silhouette lit by a few real light sources (moonlight, a lamp, a porch light, a phone screen),
with soft glow, fog and colour grading. No cartoon faces: people are silhouettes, monsters are silhouettes with eyes.
Canvas is CW x CH (portrait); film2 crops/zooms it to 1080x1920.

Every scene function: scene(P, t) -> float32 HxWx3 array in 0..1, P = dict of params (already interpolated by k).
"""
from functools import lru_cache
import math
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont

CW, CH = 900, 1600
FLOORY = 1240

# ------------------------------------------------------------------ helpers
def canvas(top, bottom):
    y = np.linspace(0, 1, CH, dtype=np.float32)[:, None, None]
    a = np.array(top, np.float32) / 255; b = np.array(bottom, np.float32) / 255
    return np.broadcast_to(a + (b - a) * y, (CH, CW, 3)).copy()

def glow(img, x, y, r, col, s=1.0, sy=1.0):
    """Additive soft light at (x, y), radius r (gaussian), sy squashes it vertically."""
    x0, x1 = int(max(0, x - 3 * r)), int(min(CW, x + 3 * r)); y0, y1 = int(max(0, y - 3 * r * sy)), int(min(CH, y + 3 * r * sy))
    if x1 <= x0 or y1 <= y0: return
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    g = np.exp(-(((xx - x) / r) ** 2 + ((yy - y) / (r * sy)) ** 2))
    img[y0:y1, x0:x1] += g[..., None] * (np.array(col, np.float32) / 255 * s)

def _bbox_pad(bb, blur):
    """Drawn bounding box grown by the blur's reach (4 sigma + 2 px), clipped to the canvas. 2026-12-23 speed-up: blurring and
    compositing only this box instead of the full 900x1600 layer gives the same pixels (the gaussian tail past 4 sigma is < 1/255)."""
    pad = int(math.ceil(4 * blur)) + 2 if blur else 0
    return max(0, bb[0] - pad), max(0, bb[1] - pad), min(CW, bb[2] + pad), min(CH, bb[3] + pad)

def _blur_box(a, blur, x0, y0, x1, y1):
    """Gaussian blur of a crop that matches blurring the full canvas: sides on the canvas edge are reflected (cv2's default
    BORDER_REFLECT_101, as before), interior sides are zero (nothing was drawn past the bounding box)."""
    p = int(math.ceil(4 * blur)) + 2
    pads = ((p if y0 == 0 else 0, p if y1 == CH else 0), (p if x0 == 0 else 0, p if x1 == CW else 0), (0, 0))
    if any(v for pr in pads[:2] for v in pr) and min(a.shape[:2]) > p:
        a = np.pad(a, pads, mode="reflect")
        a = cv2.GaussianBlur(a, (0, 0), blur, borderType=cv2.BORDER_CONSTANT)
        return a[pads[0][0]:a.shape[0] - pads[0][1], pads[1][0]:a.shape[1] - pads[1][1]]
    return cv2.GaussianBlur(a, (0, 0), blur, borderType=cv2.BORDER_CONSTANT)

def shapes(img, fn, alpha=1.0, blur=0):
    """Draw with PIL onto a mask layer: fn(draw) draws RGBA shapes; composited over img (only inside the drawn bounding box)."""
    lay = Image.new("RGBA", (CW, CH), (0, 0, 0, 0)); fn(ImageDraw.Draw(lay))
    bb = lay.getchannel("A").getbbox()
    if not bb: return
    x0, y0, x1, y1 = _bbox_pad(bb, blur)
    a = np.asarray(lay.crop((x0, y0, x1, y1)), np.float32) / 255
    if blur: a = _blur_box(a, blur, x0, y0, x1, y1)
    m = a[..., 3:4] * alpha
    sub = img[y0:y1, x0:x1]
    sub[:] = sub * (1 - m) + a[..., :3] * m

def add_layer(img, fn, s=1.0, blur=0):
    """Additive light layer drawn with PIL (light shafts, light leaks); blurred/added only inside the drawn bounding box."""
    lay = Image.new("RGB", (CW, CH), (0, 0, 0)); fn(ImageDraw.Draw(lay))
    bb = lay.getbbox()
    if not bb: return
    x0, y0, x1, y1 = _bbox_pad(bb, blur)
    a = np.asarray(lay.crop((x0, y0, x1, y1)), np.float32) / 255
    if blur: a = _blur_box(a, blur, x0, y0, x1, y1)
    img[y0:y1, x0:x1] += a * s

def bloom(img, s=0.55):
    small = cv2.resize(img, (CW // 4, CH // 4), interpolation=cv2.INTER_AREA)
    br = np.clip(small - 0.45, 0, None)
    b = cv2.GaussianBlur(br, (0, 0), 9) + cv2.GaussianBlur(br, (0, 0), 22)
    img += cv2.resize(b, (CW, CH), interpolation=cv2.INTER_LINEAR) * s

_FOG = None
def fog(img, t, amt=0.10, col=(120, 140, 190), speed=12):
    global _FOG
    if _FOG is None:
        rng = np.random.default_rng(7)
        n = sum(cv2.resize(rng.random((max(2, CH // s), max(2, CW * 2 // s)), dtype=np.float32), (CW * 2, CH), interpolation=cv2.INTER_CUBIC) / (i + 1)
                for i, s in enumerate((400, 160, 60)))
        _FOG = (n - n.min()) / (n.max() - n.min())
    off = int(t * speed) % CW
    f = _FOG[:, off:off + CW]
    ramp = np.linspace(0.4, 1.0, CH, dtype=np.float32)[:, None]
    img += (f * ramp)[..., None] * (np.array(col, np.float32) / 255 * amt)

def particles(img, t, kind="dust", n=60, box=(0, 0, CW, CH), seed=1, col=(200, 210, 255), s=0.5):
    rng = np.random.default_rng(seed); x0, y0, x1, y1 = box
    xs = rng.uniform(x0, x1, n); ys = rng.uniform(y0, y1, n); sp = rng.uniform(0.5, 1.5, n)
    for i in range(n):
        if kind == "snow":
            y = y0 + (ys[i] - y0 + t * 60 * sp[i]) % (y1 - y0); x = xs[i] + math.sin(t * sp[i] + i) * 12; r = 1.5 + sp[i] * 1.5
        else:
            y = ys[i] + math.sin(t * 0.3 * sp[i] + i) * 20; x = xs[i] + math.cos(t * 0.2 * sp[i] + i) * 20; r = 1.0 + sp[i]
        glow(img, x, y, r, col, s * (0.6 + 0.4 * math.sin(t * 2 + i)))

def grade(img, shadows=(0.02, 0.05, 0.10), gain=1.0):
    img *= gain
    img += np.array(shadows, np.float32) * (1 - np.clip(img.mean(axis=2, keepdims=True) * 3, 0, 1))
    return img

# ------------------------------------------------------------------ silhouettes
INK = (6, 6, 9, 255)

def person(d, x, fy, h, kind="adult", tall=1.0, lean=0.0, arms="down", rim=None, side=1, head_tilt=0.0, fill=INK):
    """Silhouette of a person standing with feet at (x, fy), height h. kind: adult | child | thing (too tall, too thin, hunched)."""
    thing = kind == "thing"; th = tall if thing else 1.0
    hr = h * (0.068 if kind != "child" else 0.09) / (th ** 0.3)
    sw = h * (0.12 if not thing else 0.075)
    hip_y = fy - h * 0.47 * th ** 0.6
    sh_y = fy - h * 0.80 * th ** 0.9
    lx = lean * h * 0.15
    hx = x + lx * 1.3 + head_tilt * hr + (hr * 0.5 if thing else 0)
    hy = sh_y - hr * (1.35 if not thing else 0.85)          # the thing's head hangs low, hunched forward
    polys = []
    polys.append([(x + lx - sw, sh_y + sw * 0.25), (x + lx - sw * 0.7, sh_y - sw * 0.1), (x + lx + sw * 0.7, sh_y - sw * 0.1), (x + lx + sw, sh_y + sw * 0.25),
                  (x + sw * 0.62, hip_y - h * 0.1), (x + sw * 0.7, hip_y), (x - sw * 0.7, hip_y), (x - sw * 0.62, hip_y - h * 0.1)])
    lw = sw * (0.42 if not thing else 0.35)
    for s_ in (-1, 1):
        kx = x + s_ * sw * 0.45; ky = (hip_y + fy) / 2
        polys.append([(x + s_ * sw * 0.05, hip_y), (x + s_ * sw * 0.72, hip_y), (kx + s_ * lw * 0.55, ky), (x + s_ * sw * 0.42 + s_ * lw * 0.4, fy),
                      (x + s_ * sw * 0.42 - s_ * lw * 0.45, fy), (kx - s_ * lw * 0.55, ky)])
    alen = h * 0.40 * (th ** 1.2 if thing else 1.0)
    for s_ in (-1, 1):
        sx = x + lx + s_ * sw * 0.92; sy = sh_y + sw * 0.15
        if arms == "reach": ex, ey = sx + s_ * alen * 0.5, sy + alen * 0.3
        elif arms == "up": ex, ey = sx + s_ * alen * 0.2, sy - alen * 0.9
        else: ex, ey = sx + s_ * alen * 0.10, sy + alen
        mx, my = (sx + ex) / 2 + s_ * alen * 0.04, (sy + ey) / 2
        w = h * (0.026 if not thing else 0.016)
        polys.append([(sx - w * 1.3, sy), (sx + w * 1.3, sy), (mx + w, my), (ex + w * 0.7, ey), (ex - w * 0.7, ey), (mx - w, my)])
        if thing:
            for f in range(4):
                ang = math.radians(90 + s_ * (f * 10 - 15)); L = h * 0.085
                polys.append([(ex - 1.5, ey), (ex + 1.5, ey), (ex + math.cos(ang) * L + 1, ey + math.sin(ang) * L), (ex + math.cos(ang) * L - 1, ey + math.sin(ang) * L)])
    polys.append([(hx - hr * 0.32, hy + hr * 0.7), (hx + hr * 0.32, hy + hr * 0.7), (x + lx + hr * 0.45, sh_y + 4), (x + lx - hr * 0.45, sh_y + 4)])
    if rim:
        for p in polys: d.polygon([(a + side * 3, b) for a, b in p], fill=rim)
        d.ellipse((hx - hr + side * 3, hy - hr * 1.15, hx + hr + side * 3, hy + hr * 1.15), fill=rim)
    for p in polys: d.polygon(p, fill=fill)
    for s_ in (-1, 1): d.ellipse((x + lx + s_ * sw * 0.8 - sw * 0.28, sh_y - sw * 0.05, x + lx + s_ * sw * 0.8 + sw * 0.28, sh_y + sw * 0.5), fill=fill)
    d.ellipse((hx - hr, hy - hr * 1.15, hx + hr, hy + hr * 1.15), fill=fill)
    return (hx, hy), hr

def head_of(x, fy, h, kind="adult", tall=1.0):
    thing = kind == "thing"; th = tall if thing else 1.0
    hr = h * (0.068 if kind != "child" else 0.09) / (th ** 0.3)
    sh_y = fy - h * 0.80 * th ** 0.9
    sw = h * (0.12 if not thing else 0.075)
    return x + (hr * 0.5 if thing else 0), sh_y - hr * (1.35 if not thing else 0.85), hr

def eyes(img, hx, hy, hr, k=1.0, col=(255, 250, 235), grin=0.0):
    if k <= 0: return
    for s in (-1, 1):
        glow(img, hx + s * hr * 0.38, hy - hr * 0.05, hr * 0.10, col, 2.4 * k)
        glow(img, hx + s * hr * 0.38, hy - hr * 0.05, hr * 0.45, col, 0.25 * k)
    if grin > 0:
        w = hr * (0.35 + 0.45 * grin)
        for i in range(13):
            u = (i - 6) / 6
            glow(img, hx + u * w, hy + hr * 0.45 + (1 - u * u) * hr * 0.18 * grin, hr * 0.035, (235, 230, 215), 1.5 * grin, sy=2.6)

def window(img, x0, y0, x1, y1, t, moon=1.0, snow=False, figure=0.0, fig_close=0.0, grin=0.0):
    """Night window: cold sky, moon, mullions, light shaft onto the floor."""
    sky = canvas((14, 22, 48), (30, 44, 80))[y0:y1, x0:x1]
    img[y0:y1, x0:x1] = sky
    glow(img, x1 - (x1 - x0) * 0.3, y0 + (y1 - y0) * 0.22, (x1 - x0) * 0.08, (230, 235, 255), 1.3 * moon)
    glow(img, x1 - (x1 - x0) * 0.3, y0 + (y1 - y0) * 0.22, (x1 - x0) * 0.35, (110, 140, 220), 0.35 * moon)
    def trees(d):
        rng = np.random.default_rng(3)
        for i in range(9):
            tx = x0 + rng.uniform(0, x1 - x0); th = rng.uniform(0.25, 0.45) * (y1 - y0)
            d.polygon([(tx, y1 - th), (tx - th * 0.25, y1), (tx + th * 0.25, y1)], fill=(8, 12, 22, 255))
        d.rectangle((x0, y1 - (y1 - y0) * 0.12, x1, y1), fill=(40, 48, 70, 255) if snow else (10, 14, 22, 255))
    shapes(img, trees)
    if figure > 0:
        keep = img.copy()
        hh = (y1 - y0) * (0.25 + 1.9 * fig_close); fy = y1 - (y1 - y0) * 0.05 + fig_close * hh * 0.76
        cxw = (x0 + x1) / 2
        shapes(img, lambda d: person(d, cxw, fy, hh, kind="thing", tall=1.25, fill=(4, 4, 8, 255)), alpha=figure, blur=1.2)
        hx, hy, hr = head_of(cxw, fy, hh, "thing", 1.25)
        eyes(img, hx, hy, hr, figure, grin=grin)
        if fig_close > 0.5:   # breath fog and hand on the glass
            glow(img, hx, hy + hr * 1.6, hr * 0.9, (170, 180, 210), 0.25 * figure)
        outside = np.ones((CH, CW, 1), np.float32); outside[y0:y1, x0:x1] = 0
        img[:] = img * (1 - outside) + keep * outside
    if snow: particles(img, t, "snow", 50, (x0, y0, x1, y1), col=(230, 235, 255), s=0.7)
    def frame(d):
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        d.rectangle((x0 - 14, y0 - 14, x1 + 14, y1 + 14), outline=(10, 10, 14, 255), width=22)
        d.rectangle((mx - 7, y0, mx + 7, y1), fill=(10, 10, 14, 255)); d.rectangle((x0, my - 7, x1, my + 7), fill=(10, 10, 14, 255))
    shapes(img, frame)

def shaft(img, x0, x1, ytop, floor_x0, floor_x1, col=(120, 150, 230), s=0.16):
    add_layer(img, lambda d: d.polygon([(x0, ytop), (x1, ytop), (floor_x1, CH), (floor_x0, CH)], fill=col), s, blur=18)

def door(img, x0, y0, x1, y1, open_=0.0, light=(255, 190, 120), leak=1.0, feet=0.0, figure=0.0, fig_kind="adult", fig_eyes=0.0, grin=0.0, t=0.0, swing=1):
    """A door in the wall. open_ 0..1 swings it inward; light behind it leaks under the gap and spills on the floor."""
    w = x1 - x0
    if open_ > 0.01:
        img[y0:y1, x0:x1] = np.array(light, np.float32) / 255 * 0.55
        glow(img, (x0 + x1) / 2, y0 + (y1 - y0) * 0.3, w * 0.6, light, 0.5)
        if figure > 0:
            def fig(d):
                h = (y1 - y0) * (0.92 if fig_kind != "thing" else 1.02)
                return person(d, (x0 + x1) / 2, y1, h, kind=fig_kind, tall=1.3, fill=(5, 4, 6, 255))
            shapes(img, fig, alpha=figure, blur=1.2)
            h = (y1 - y0) * (0.92 if fig_kind != "thing" else 1.02)
            hx, hy, hr = head_of((x0 + x1) / 2, y1, h, fig_kind, 1.3)
            eyes(img, hx, hy, hr, fig_eyes, grin=grin)
        add_layer(img, lambda d: d.polygon([(x0, y1), (x1, y1), (x1 + w * 0.9 * open_, CH), (x0 - w * 0.4 * open_, CH)], fill=light), 0.22 * open_, blur=14)
        pw = w * (1 - 0.85 * open_)
        if swing > 0:
            shapes(img, lambda d: d.polygon([(x0, y0), (x0 + pw, y0 - 30 * open_), (x0 + pw, y1 + 30 * open_), (x0, y1)], fill=(22, 16, 14, 255)))
        else:
            shapes(img, lambda d: d.polygon([(x1, y0), (x1 - pw, y0 - 30 * open_), (x1 - pw, y1 + 30 * open_), (x1, y1)], fill=(22, 16, 14, 255)))
    else:
        shapes(img, lambda d: (d.rectangle((x0, y0, x1, y1), fill=(20, 15, 13, 255)),
                               d.rectangle((x0 + w * 0.1, y0 + 40, x1 - w * 0.1, y0 + (y1 - y0) * 0.45), outline=(30, 23, 20, 255), width=5),
                               d.rectangle((x0 + w * 0.1, y0 + (y1 - y0) * 0.52, x1 - w * 0.1, y1 - 40), outline=(30, 23, 20, 255), width=5)))
        glow(img, x1 - w * 0.14, y0 + (y1 - y0) * 0.52, 7, (255, 220, 160), 0.6)          # knob glint
        if leak > 0:
            add_layer(img, lambda d: d.rectangle((x0 + 6, y1 - 7, x1 - 6, y1), fill=light), 1.0 * leak)
            add_layer(img, lambda d: d.polygon([(x0, y1), (x1, y1), (x1 + w * 0.35, y1 + 170), (x0 - w * 0.35, y1 + 170)], fill=light), 0.16 * leak, blur=16)
            if feet > 0:   # two shadows breaking the light under the door
                shapes(img, lambda d: [d.rectangle((cx - 36, y1 - 8, cx + 36, y1 + 1), fill=(0, 0, 0, 255)) for cx in ((x0 + x1) / 2 - 70, (x0 + x1) / 2 + 70)], alpha=feet)
                shapes(img, lambda d: [d.polygon([(cx - 36, y1), (cx + 36, y1), (cx + 60, y1 + 160), (cx - 60, y1 + 160)], fill=(0, 0, 0, 255)) for cx in ((x0 + x1) / 2 - 70, (x0 + x1) / 2 + 70)], alpha=0.8 * feet, blur=10)
    shapes(img, lambda d: d.rectangle((x0 - 18, y0 - 18, x1 + 18, y1), outline=(12, 10, 10, 255), width=18))

def room(wall=(16, 20, 34), wall2=(6, 8, 14), floor=(9, 9, 13)):
    img = canvas(wall, wall2)
    img[FLOORY:] = canvas(floor, (3, 3, 5))[FLOORY:]
    add_layer(img, lambda d: d.rectangle((0, FLOORY - 4, CW, FLOORY), fill=(40, 46, 70)), 0.5)
    return img

# ------------------------------------------------------------------ scenes
def sc_bedroom(P, t):
    """Your room at night: window right (moonlight), bed bottom-left with you in it, door left (hall light), closet back wall.
    door_open, figure (in doorway), fig_kind, eyes, grin, closet (gap 0..1), closet_eyes, lamp (bedside lamp 0..1), snow."""
    img = room((18, 22, 40), (8, 10, 18))
    window(img, 560, 330, 820, 760, t, snow=P.get("snow", False), figure=P.get("win_figure", 0), fig_close=P.get("win_close", 0), grin=P.get("win_grin", 0))
    shaft(img, 560, 820, 760, 300, 760)
    # closet on back wall
    cx0, cx1 = 250, 470; gap = P.get("closet", 0)
    shapes(img, lambda d: (d.rectangle((cx0, 520, cx1, FLOORY), fill=(14, 13, 16, 255)),
                           [d.line((x, 540, x, FLOORY - 20), fill=(24, 22, 26, 255), width=3) for x in range(cx0 + 20, cx1 - 10, 22)]))
    if gap > 0:
        mid = (cx0 + cx1) / 2
        shapes(img, lambda d: d.rectangle((mid - 70 * gap, 525, mid + 70 * gap, FLOORY - 5), fill=(0, 0, 0, 255)))
        if P.get("closet_eyes", 0): eyes(img, mid, 690, 60, P["closet_eyes"], grin=P.get("grin", 0))
        if P.get("fingers", 0):
            shapes(img, lambda d: [d.line((mid + 70 * gap - 2, y, mid + 70 * gap + 26, y + 6), fill=(150, 150, 160, 255), width=6) for y in (760, 790, 820, 850)], alpha=P["fingers"])
    door(img, 40, 560, 220, FLOORY, open_=P.get("door_open", 0), light=(255, 180, 110), leak=P.get("leak", 1.0),
         figure=P.get("figure", 0), fig_kind=P.get("fig_kind", "adult"), fig_eyes=P.get("eyes", 0), grin=P.get("grin", 0), t=t)
    # bed: you are the lump under the blanket
    def bed(d):
        d.rounded_rectangle((-40, 1180, 700, 1420), 40, fill=(10, 10, 15, 255))
        d.ellipse((60, 1110, 240, 1220), fill=(12, 12, 18, 255))                    # pillow
        d.rounded_rectangle((120, 1150, 680, 1300), 80, fill=(16, 18, 30, 255))     # blanket over you
        d.rectangle((-40, 1420, 700, 1600), fill=(5, 5, 7, 255))
    shapes(img, bed)
    add_layer(img, lambda d: d.rounded_rectangle((300, 1152, 690, 1175), 20, fill=(90, 110, 170)), 0.35, blur=6)  # moon rim on blanket
    if P.get("lamp", 0): glow(img, 760, 1100, 120, (255, 170, 90), 0.9 * P["lamp"])
    fog(img, t, 0.05)
    return img

def sc_hall(P, t):
    """Long hallway in one-point perspective, door at the far end. figure 0..1 visibility, dist 0 (far) .. 1 (close), lamp flicker."""
    img = canvas((10, 12, 20), (4, 4, 8))
    vx, vy = CW / 2, 760
    def walls(d):
        d.polygon([(0, 0), (vx - 120, vy - 260), (vx - 120, vy + 230), (0, CH)], fill=(16, 18, 28, 255))
        d.polygon([(CW, 0), (vx + 120, vy - 260), (vx + 120, vy + 230), (CW, CH)], fill=(13, 15, 24, 255))
        d.polygon([(0, CH), (vx - 120, vy + 230), (vx + 120, vy + 230), (CW, CH)], fill=(9, 9, 13, 255))
        for i, s in enumerate((0.25, 0.5, 0.75)):
            for side in (-1, 1):   # side doors
                x = vx + side * (120 + (CW / 2 - 120) * (1 - s) ** 1.6 * 0.95)
                hh = 480 * (1 - s) + 140
                d.rectangle((min(x, x + side * 40 * (1 - s)), vy + 230 - (vy + 230 - 0) * 0 - hh * 0.2 - 60, max(x, x + side * 40 * (1 - s)), vy + 230 + 200 * (1 - s)), fill=(8, 8, 12, 255))
    shapes(img, walls)
    end_open = P.get("end_open", 0.6)
    door(img, int(vx - 90), int(vy - 200), int(vx + 90), int(vy + 230), open_=end_open, light=P.get("light", (190, 205, 255)), leak=1)
    lamp = P.get("lamp", 1.0) * (0.25 if (P.get("flicker", 0) and math.sin(t * 37) * math.sin(t * 13) > 0.6) else 1.0)
    glow(img, vx, 200, 70, (255, 200, 140), 1.2 * lamp); glow(img, vx, 260, 380, (255, 170, 100), 0.22 * lamp)
    f = P.get("figure", 0)
    if f > 0:
        dist = P.get("dist", 0.0); h = 360 + 1100 * dist ** 1.5; fy = vy + 230 + 420 * dist ** 1.3
        shapes(img, lambda d: person(d, vx, fy, h, kind=P.get("fig_kind", "thing"), tall=1.3, arms=P.get("arms", "down"), fill=(3, 3, 5, 255)), alpha=f, blur=1.2)
        hx, hy, hr = head_of(vx, fy, h, P.get("fig_kind", "thing"), 1.3)
        eyes(img, hx, hy, hr, P.get("eyes", 0) * f, grin=P.get("grin", 0))
    fog(img, t, 0.08, (140, 150, 200))
    return img

def sc_frontdoor(P, t):
    """Front door from inside the dark entryway. Porch light leaks under it; feet (two shadows in the gap), knock (door shakes),
    door_open, figure, eyes, grin, peep (peephole glows), stairs on the left."""
    img = room((14, 16, 26), (6, 7, 12))
    k = P.get("knock", 0); dx = (math.sin(t * 60) * 4 if (t * 3) % 1 < 0.3 else 0) * k
    door(img, int(250 + dx), 380, int(650 + dx), FLOORY, open_=P.get("door_open", 0), light=(255, 200, 130), feet=P.get("feet", 0),
         figure=P.get("figure", 0), fig_kind=P.get("fig_kind", "adult"), fig_eyes=P.get("eyes", 0), grin=P.get("grin", 0), t=t)
    if P.get("door_open", 0) < 0.01:
        glow(img, 450 + dx, 640, 9, (255, 220, 150), 1.4 * P.get("peep", 0.6))
    def stairs(d):
        for i in range(10):
            y = FLOORY - i * 70
            d.rectangle((0, y - 70, 190 - i * 14, y), fill=(10 + i, 9, 10, 255))
            d.line((0, y - 70, 190 - i * 14, y - 70), fill=(40, 40, 55, 255), width=3)
        d.line((205, 640, 205, FLOORY), fill=(12, 10, 12, 255), width=14)
    shapes(img, stairs)
    def coats(d):
        d.line((790, 600, 790, FLOORY), fill=(10, 9, 10, 255), width=12)
        d.polygon([(745, 640), (835, 640), (860, 1000), (725, 1000)], fill=(9, 8, 10, 255))
    shapes(img, coats)
    fog(img, t, 0.05)
    return img

def sc_peephole(P, t):
    """Fisheye view through the peephole: porch light, a figure standing too close. smile 0..1, press 0..1 (face nears the glass)."""
    img = canvas((40, 30, 22), (14, 10, 8))
    glow(img, CW / 2, 330, 60, (255, 225, 160), 1.5); glow(img, CW / 2, 330, 320, (255, 180, 100), 0.35)
    press = P.get("press", 0); h = 900 + 1500 * press; fy = 1300 + 900 * press
    shapes(img, lambda d: person(d, CW / 2, fy, h, kind="adult", rim=(140, 100, 60, 255), side=1, fill=(10, 7, 6, 255)))
    hx, hy, hr = head_of(CW / 2, fy, h)
    eyes(img, hx, hy, hr, P.get("eyes", 0.0), col=(255, 240, 220), grin=P.get("smile", 0))
    # fisheye: radial distortion + circular mask
    yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32); cx, cy = CW / 2, CH * 0.45
    dx, dy = (xx - cx) / 430, (yy - cy) / 430; r = np.sqrt(dx * dx + dy * dy)
    f = 1 + 0.35 * r * r
    img = cv2.remap(img, (cx + dx * 430 / f).astype(np.float32), (cy + dy * 430 / f).astype(np.float32), cv2.INTER_LINEAR)
    mask = np.clip((1.0 - r) * 6, 0, 1)[..., None]
    return img * mask

def sc_stairs(P, t):
    """Looking up the stairs into the dark landing. figure at the top (sitting or standing), eyes, grin, light from below."""
    img = canvas((8, 9, 16), (14, 14, 22))
    def steps(d):
        for i in range(12):
            y = CH - i * 105; inset = i * 26
            d.rectangle((120 + inset, y - 95, CW - 120 - inset, y), fill=(14 + i, 13 + i, 18 + i, 255))
            d.line((120 + inset, y - 95, CW - 120 - inset, y - 95), fill=(60, 62, 80, 255), width=4)
        d.line((110, CH, 110 + 11 * 26, CH - 12 * 105), fill=(20, 18, 20, 255), width=18)
        for i in range(0, 12, 2):
            d.line((110 + i * 26, CH - i * 105, 110 + i * 26, CH - i * 105 - 170), fill=(18, 16, 18, 255), width=8)
    shapes(img, steps)
    glow(img, CW / 2, CH, 500, (255, 170, 100), 0.35)
    tl_ = P.get("top_light", 0)            # hall light at the top of the stairs (0..1): warm backlight, rims the figure
    if tl_:
        glow(img, CW / 2, CH - 12 * 105 - 60, 420, (255, 200, 140), 0.9 * tl_)
        glow(img, CW / 2, CH - 12 * 105 - 60, 120, (255, 230, 190), 1.2 * tl_)
    if P.get("figure", 0) > 0:
        st = P.get("step", 0.0)              # 0 = top step, 1 = halfway down (bigger, closer)
        i = 11 - 6 * st; h = P.get("fh", 560) * (1 + 0.9 * st); fy = CH - i * 105
        crawl = P.get("crawl", 0)
        shapes(img, lambda d: person(d, CW / 2, fy, h, kind=P.get("fig_kind", "thing"), tall=1.4, lean=0.35 * crawl, arms="up" if crawl else "down",
                                     fill=(3, 3, 5, 255)), alpha=P["figure"], blur=1.2)
        hx, hy, hr = head_of(CW / 2, fy, h, P.get("fig_kind", "thing"), 1.4)
        # rim light so the silhouette reads on a phone (from below + from the hall light)
        add_layer(img, lambda d: d.arc((hx - hr * 1.1, hy - hr * 1.3, hx + hr * 1.1, hy + hr * 1.3), 190, 350, fill=(255, 190, 130), width=5),
                  (0.35 + 0.5 * tl_) * P["figure"], blur=3)
        eyes(img, hx, hy, hr, P.get("eyes", 0), grin=P.get("grin", 0))
    if P.get("wet", 0):
        for i in range(0, 12):
            glow(img, CW / 2 + (-30 if i % 2 else 30), CH - i * 105 - 20, 14, (170, 190, 255), 0.5 * P["wet"], sy=0.4)
    fog(img, t, 0.07)
    return img

def sc_kitchen(P, t):
    """Dark kitchen: window over the sink, table centre with a figure sitting at it. fridge (open glow 0..1), figure, eyes, grin, stand (0..1 rises)."""
    img = room((14, 18, 26), (6, 8, 12), (10, 10, 12))
    window(img, 340, 360, 640, 700, t)
    shaft(img, 340, 640, 700, 200, 900, s=0.12)
    def counters(d):
        d.rectangle((0, 760, CW, 820), fill=(16, 16, 20, 255)); d.rectangle((0, 820, CW, FLOORY), fill=(10, 10, 13, 255))
        d.rectangle((40, 360, 240, FLOORY), fill=(13, 13, 16, 255))
    shapes(img, counters)
    if P.get("fridge", 0):
        add_layer(img, lambda d: d.rectangle((40, 360, 240, FLOORY), fill=(200, 230, 255)), 0.5 * P["fridge"])
        glow(img, 140, 900, 260, (180, 220, 255), 0.4 * P["fridge"])
    st = P.get("stand", 0); h = 620 + 520 * st * P.get("tall", 0)
    if P.get("figure", 1):
        def fig(d):
            fy = 1330 + 60 * (1 - st)
            return person(d, 590, fy, h * (0.78 + 0.22 * st), kind="thing" if st > 0.5 else "adult", tall=1 + 0.6 * st, fill=(4, 4, 6, 255))
        shapes(img, fig, alpha=P.get("figure", 1), blur=1.2)
        fy = 1330 + 60 * (1 - st); hh = h * (0.78 + 0.22 * st)
        hx, hy, hr = head_of(590, fy, hh, "thing" if st > 0.5 else "adult", 1 + 0.6 * st)
        eyes(img, hx, hy, hr, P.get("eyes", 0), grin=P.get("grin", 0))
    shapes(img, lambda d: (d.rectangle((300, 1160, 880, 1200), fill=(14, 12, 12, 255)), d.rectangle((330, 1200, 350, 1420), fill=(10, 9, 9, 255)),
                           d.rectangle((830, 1200, 850, 1420), fill=(10, 9, 9, 255))))
    fog(img, t, 0.05)
    return img

def sc_living(P, t):
    """Living room: TV glow, couch with you on it (back of your head), Christmas tree lights optional, figure behind the couch."""
    img = room((12, 14, 24), (5, 6, 10))
    tv = P.get("tv", 1.0)
    shapes(img, lambda d: d.rectangle((300, 560, 700, 820), fill=(6, 6, 8, 255)))
    if tv:
        flick = 0.8 + 0.2 * math.sin(t * 23) * math.sin(t * 7)
        add_layer(img, lambda d: d.rectangle((312, 572, 688, 808), fill=tuple(int(c) for c in P.get("tv_col", (120, 160, 255)))), 0.9 * tv * flick)
        glow(img, 500, 690, 420, P.get("tv_col", (120, 160, 255)), 0.35 * tv * flick)
    if P.get("tree", 0):
        shapes(img, lambda d: d.polygon([(110, 420), (0, 1200), (230, 1200)], fill=(6, 10, 8, 255)))
        rng = np.random.default_rng(5)
        for i in range(26):
            yy = rng.uniform(480, 1180); xx = 110 + rng.uniform(-1, 1) * (yy - 420) * 0.14
            glow(img, xx, yy, 9, [(255, 80, 60), (255, 200, 80), (80, 200, 255), (120, 255, 120)][i % 4], 1.2 * P["tree"] * (0.6 + 0.4 * math.sin(t * 3 + i)))
    if P.get("figure", 0):
        h = P.get("fh", 1150)
        shapes(img, lambda d: person(d, P.get("fx", 640), 1330, h, kind="thing", tall=1.35, fill=(3, 3, 5, 255)), alpha=P["figure"], blur=1.2)
        hx, hy, hr = head_of(P.get("fx", 640), 1330, h, "thing", 1.35)
        eyes(img, hx, hy, hr, P.get("eyes", 0), grin=P.get("grin", 0))
    def couch(d):
        d.rounded_rectangle((60, 1150, 840, 1420), 50, fill=(9, 9, 13, 255)); d.rectangle((0, 1420, CW, CH), fill=(4, 4, 6, 255))
        d.ellipse((380, 1010, 530, 1170), fill=(7, 7, 10, 255))                       # back of your head
        d.rounded_rectangle((330, 1140, 580, 1300), 60, fill=(7, 7, 10, 255))         # your shoulders
    shapes(img, couch)
    add_layer(img, lambda d: d.arc((380, 1010, 530, 1170), 200, 340, fill=(120, 160, 255), width=4), 0.6 * tv, blur=2)
    fog(img, t, 0.04)
    return img

def sc_snowyard(P, t):
    """Outside at night in deep snow: cabin wall/porch light at right, treeline, footprints leading to the door. prints 0..1, figure at treeline."""
    img = canvas((10, 16, 34), (40, 50, 74))
    glow(img, 720, 180, 40, (235, 240, 255), 1.2); glow(img, 720, 180, 260, (120, 150, 230), 0.25)
    def land(d):
        rng = np.random.default_rng(9)
        for i in range(18):
            x = rng.uniform(-40, CW + 40); h = rng.uniform(260, 520)
            d.polygon([(x, 880 - h), (x - h * 0.28, 900), (x + h * 0.28, 900)], fill=(6, 9, 16, 255))
        d.rectangle((0, 880, CW, CH), fill=(58, 66, 92, 255))
        d.rectangle((640, 520, CW, 1280), fill=(14, 12, 14, 255)); d.rectangle((700, 860, 820, 1280), fill=(22, 17, 15, 255))
    shapes(img, land)
    img[880:] = img[880:] * np.linspace(0.8, 1.15, CH - 880, dtype=np.float32)[:, None, None]
    glow(img, 760, 830, 30, (255, 200, 130), 1.4); glow(img, 760, 1000, 330, (255, 170, 90), 0.3)
    k = P.get("prints", 1.0); n = 14
    for i in range(int(n * k)):
        u = i / n; x = 150 + (720 - 150) * u + (14 if i % 2 else -14); y = 960 + (1270 - 960) * u
        shapes(img, lambda d, x=x, y=y, u=u: d.ellipse((x - 9 - 9 * u, y - 4 - 3 * u, x + 9 + 9 * u, y + 4 + 3 * u), fill=(26, 32, 52, 255)))
    if P.get("figure", 0):
        shapes(img, lambda d: person(d, 160, 900, 330, kind="thing", tall=1.4, fill=(3, 4, 8, 255)), alpha=P["figure"], blur=1.2)
        hx, hy, hr = head_of(160, 900, 330, "thing", 1.4)
        eyes(img, hx, hy, hr, P.get("eyes", 0))
    particles(img, t, "snow", 120, (0, 0, CW, CH), col=(230, 235, 255), s=0.6)
    return img

def sc_face(P, t):
    """Close-up of the thing in the dark: a head shape against faint backlight, eyes ignite, grin spreads. grin, eyes, red."""
    img = canvas((6, 6, 10), (2, 2, 4))
    glow(img, CW / 2, 520, 520, P.get("back", (60, 70, 110)), 0.45)
    hx, hy, hr = CW / 2 + math.sin(t * 0.9) * 6, 700 + math.sin(t * 0.7) * 5, 330
    shapes(img, lambda d: (d.ellipse((hx - hr, hy - hr * 1.25, hx + hr, hy + hr * 1.25), fill=(3, 3, 5, 255)),
                           d.polygon([(hx - hr * 0.6, hy + hr), (hx + hr * 0.6, hy + hr), (hx + hr * 2.2, CH), (hx - hr * 2.2, CH)], fill=(3, 3, 5, 255))))
    add_layer(img, lambda d: d.arc((hx - hr, hy - hr * 1.25, hx + hr, hy + hr * 1.25), 200, 340, fill=(80, 95, 150), width=5), 0.7, blur=3)
    eyes(img, hx, hy, hr, P.get("eyes", 1.0), col=P.get("eye_col", (255, 250, 235)), grin=P.get("grin", 1.0))
    return img

def sc_eye(P, t):
    """Extreme close-up of your eye in the dark; the pupil widens and the thing is reflected in it. reflect 0..1."""
    img = canvas((40, 28, 26), (20, 14, 13))
    cx, cy = CW / 2, 760
    def lids(d):
        d.ellipse((cx - 420, cy - 180, cx + 420, cy + 180), fill=(78, 70, 68, 255))
    shapes(img, lids)
    img[:] = img * 0.75
    rr = 165; pr = 50 + 45 * P.get("dilate", 0.5)
    yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32); d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2); a = np.arctan2(yy - cy, xx - cx)
    iris = (d < rr).astype(np.float32)
    tex = 0.6 + 0.4 * np.sin(a * 60 + d * 0.05) * np.exp(-d / 220)
    col = np.stack([0.20 * tex, 0.28 * tex, 0.38 * tex], -1)
    img[:] = img * (1 - iris[..., None]) + col * iris[..., None]
    img[d < pr] = 0.01
    r = P.get("reflect", 0)
    if r > 0:
        shapes(img, lambda dr: person(dr, cx + 20, cy + 70, 150, kind="thing", tall=1.3, fill=(200, 190, 170, 255)), alpha=0.35 * r)
    glow(img, cx - 60, cy - 60, 16, (255, 255, 255), 2.2)
    lid = Image.new("L", (CW, CH), 0); ImageDraw.Draw(lid).ellipse((cx - 420, cy - 180, cx + 420, cy + 180), fill=255)
    m = cv2.GaussianBlur(np.asarray(lid, np.float32) / 255, (0, 0), 14)[..., None]
    skin = canvas((52, 36, 32), (26, 18, 16))
    img[:] = img * m + skin * (1 - m)
    glow(img, cx, cy - 300, 600, (90, 110, 180), 0.12)
    return img

def sc_phone(P, t):
    """A phone glowing in the dark, held in two hands. Uses the old phone UI (art.phone) for the screen."""
    from art import phone as ui_phone
    img = canvas((5, 6, 10), (2, 2, 4))
    lay = Image.new("RGB", (CW, CH), (0, 0, 0)); d = ImageDraw.Draw(lay)
    bz = P.get("buzz", 0); dx = math.sin(t * 90) * 6 * bz
    ui_phone(d, CW / 2 + dx, 760, 0.95, mode=P.get("mode", "lock"), time_=P.get("clock", "3:12"), date=P.get("date", ""),
             contact=P.get("contact", ""), msgs=P.get("msgs", ()), stamp=P.get("stamp", ""))
    a = np.asarray(lay, np.float32) / 255
    img += a * 0.95
    glow(img, CW / 2, 760, 520, (90, 120, 220), 0.35)
    shapes(img, lambda dd: (dd.ellipse((90 + dx, 980, 330 + dx, 1500), fill=(10, 9, 10, 255)), dd.ellipse((570 + dx, 980, 810 + dx, 1500), fill=(10, 9, 10, 255))))
    return img

def _nv_screen(P, t, w=560, h=420):
    """Night-vision baby-monitor picture of a crib seen from a high corner camera. fig 0..1 (something bent over the crib),
    look 0..1 (it raises its head to the camera, eyes flare), rock (crib sways), book (it holds an open book)."""
    from PIL import ImageFont
    im = Image.new("L", (w, h), 38); d = ImageDraw.Draw(im)
    d.polygon([(0, h), (0, 150), (w, 120), (w, h)], fill=52)                       # floor
    sway = math.sin(t * 2.2) * 6 * P.get("rock", 0)
    cx0, cy0, cx1, cy1 = 120 + sway, 170, 420 + sway, 360
    d.rectangle((cx0, cy0, cx1, cy1), fill=70)                                     # mattress
    d.ellipse((cx0 + 60, cy0 + 50, cx0 + 140, cy0 + 120), fill=120)                # baby's head
    d.rounded_rectangle((cx0 + 110, cy0 + 60, cx0 + 260, cy0 + 150), 40, fill=96)  # blanket
    for x in range(int(cx0), int(cx1) + 1, 22): d.line((x, cy0 - 40, x, cy1 + 10), fill=150, width=4)   # bars
    d.line((cx0 - 4, cy0 - 40, cx1 + 4, cy0 - 40), fill=170, width=8); d.line((cx0 - 4, cy1 + 10, cx1 + 4, cy1 + 10), fill=150, width=8)
    f = P.get("fig", 0); lk = P.get("look", 0)
    if f > 0:
        lay = Image.new("L", (w, h), 0); dl = ImageDraw.Draw(lay)
        hx, hy = 330 + sway - 30 * lk, 150 - 120 * lk
        dl.polygon([(w + 40, -40), (w + 40, 260), (hx + 30, hy + 40), (hx - 10, hy - 30)], fill=255)          # long bent body from the right
        dl.ellipse((hx - 46, hy - 60, hx + 46, hy + 54), fill=255)                                         # head
        for i, ax in enumerate((cx0 + 150, cx1 - 30)):                                                    # thin arms down to the rail
            dl.line((hx + 20, hy + 40, ax, cy0 - 40), fill=255, width=10)
            for k in range(4): dl.line((ax, cy0 - 40, ax - 18 + k * 12, cy0 - 8), fill=255, width=4)
        if P.get("book", 0):
            dl.polygon([(hx - 90, hy + 70), (hx - 10, hy + 90), (hx - 20, hy + 140), (hx - 100, hy + 120)], fill=255)
        im.paste(8, mask=lay.point(lambda v: int(v * f)))
    a = np.asarray(im, np.float32) / 255
    rng = np.random.default_rng(int(t * 30) % 997)
    a = a + rng.normal(0, 0.06, a.shape).astype(np.float32)
    a[::3] *= 0.82                                                                  # scanlines
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    a *= np.clip(1.25 - np.sqrt(((xx - w / 2) / w) ** 2 + ((yy - h / 2) / h) ** 2) * 1.3, 0.2, 1)
    if P.get("glitch", 0) and (t * 7) % 1 < 0.25:
        sh = int(rng.integers(-30, 30)); a = np.roll(a, sh, axis=1)
    rgb = np.stack([a * 0.62, a * 0.95, a * 0.66], -1)
    if f > 0 and lk > 0:                                                            # eyes flare white in IR
        ex, ey = 330 + sway - 30 * lk, 150 - 120 * lk
        for s in (-1, 1):
            g = np.exp(-(((xx - ex - s * 17) / 7) ** 2 + ((yy - ey) / 6) ** 2)) * 2.2 * lk * f
            rgb += g[..., None]
    o = Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8)); od = ImageDraw.Draw(o)
    try: fnt = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 22)
    except Exception: fnt = None
    od.text((16, 12), "CAM 1  NURSERY", fill=(200, 255, 200), font=fnt)
    od.text((w - 150, h - 36), P.get("clock", "02:17 AM"), fill=(200, 255, 200), font=fnt)
    if int(t * 2) % 2 == 0: od.ellipse((w - 40, 14, w - 22, 32), fill=(255, 40, 40))
    return np.asarray(o, np.float32) / 255

def sc_monitor(P, t):
    """A baby monitor glowing in the dark in your hands: green night-vision screen of your sister's crib, sound LEDs.
    fig, look, rock, book, glitch (screen params), talk 0..1 (sound LEDs jump), clock."""
    img = canvas((4, 5, 8), (2, 2, 3))
    bz = P.get("talk", 0); dx = math.sin(t * 70) * 3 * bz
    x0, y0, x1, y1 = 140 + dx, 430, 760 + dx, 1180
    shapes(img, lambda d: (d.rounded_rectangle((x0, y0, x1, y1), 60, fill=(20, 21, 24, 255)),
                           d.rounded_rectangle((x0 + 520, y0 - 170, x0 + 560, y0 + 20), 18, fill=(18, 19, 22, 255))))
    add_layer(img, lambda d: d.rounded_rectangle((x0, y0, x1, y1), 60, outline=(70, 90, 80), width=3), 0.6, blur=2)
    scr = _nv_screen(P, t)
    sx, sy = int(x0 + 30), y0 + 40
    img[sy:sy + scr.shape[0], sx:sx + scr.shape[1]] = scr
    glow(img, (x0 + x1) / 2, sy + 210, 480, (90, 200, 120), 0.22)
    for i in range(5):                                                               # sound level LEDs
        on = bz > 0 and (0.5 + 0.5 * math.sin(t * 17 + i * 1.3)) > i / 5
        glow(img, x0 + 210 + i * 50, y0 + 560, 9, (80, 255, 120) if i < 3 else (255, 180, 60), 2.0 if on else 0.15)
    shapes(img, lambda d: [d.ellipse((x0 + 240 + c * 26, y0 + 620 + r * 26, x0 + 252 + c * 26, y0 + 632 + r * 26), fill=(8, 8, 9, 255)) for r in range(3) for c in range(6)])
    shapes(img, lambda dd: (dd.ellipse((60 + dx, 960, 300 + dx, 1500), fill=(10, 9, 10, 255)), dd.ellipse((600 + dx, 960, 840 + dx, 1500), fill=(10, 9, 10, 255))))
    return img

def sc_book(P, t):
    """An open picture book under a warm bedside lamp. page = the right-hand page number; end=1 prints 'The End.'
    hand 0..1 (Dad's hand closing it), dark 0..1 (lamp off, moonlight only)."""
    from PIL import ImageFont
    dk = P.get("dark", 0)
    img = canvas((24, 16, 10), (8, 5, 4))
    glow(img, 620, 200, 380, (255, 170, 90), 0.8 * (1 - dk))
    glow(img, 450, 800, 700, (80, 100, 170), 0.15 * dk)
    def pages(d):
        d.polygon([(90, 520), (450, 560), (450, 1180), (70, 1130)], fill=(205, 186, 150, 255))
        d.polygon([(450, 560), (810, 520), (830, 1130), (450, 1180)], fill=(222, 204, 168, 255))
        d.line((450, 560, 450, 1180), fill=(120, 100, 80, 255), width=6)
        for i in range(7):
            y = 640 + i * 48
            d.line((140, y, 400, y + 14), fill=(110, 95, 80, 255), width=9)
        d.ellipse((540, 620, 740, 800), fill=(60, 50, 60, 255))                     # picture: a moon over a house
        d.polygon([(560, 900), (640, 830), (720, 900), (720, 980), (560, 980)], fill=(70, 58, 55, 255))
    shapes(img, pages)
    try:
        fs = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-BoldItalic.ttf", 52)
        fn = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf", 34)
    except Exception: fs = fn = None
    lay = Image.new("RGBA", (CW, CH), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    if P.get("end", 0): d.text((650, 1050), "The End.", font=fs, fill=(70, 45, 35, 255), anchor="mm")
    d.text((780, 1110), str(P.get("page", 12)), font=fn, fill=(70, 55, 45, 255), anchor="mm")
    d.text((120, 1090), str(P.get("page", 12) - 1), font=fn, fill=(70, 55, 45, 255), anchor="mm")
    a = np.asarray(lay, np.float32) / 255; m = a[..., 3:4]; img[:] = img * (1 - m) + a[..., :3] * m
    img[:] = img * (1 - 0.65 * dk)
    if P.get("hand", 0):
        shapes(img, lambda dd: dd.rounded_rectangle((640, 1000 - 300 * P["hand"], 900, 1260 - 300 * P["hand"]), 70, fill=(14, 10, 9, 255)), blur=2)
    fog(img, t, 0.03, (200, 150, 110))
    return img

def _wave_arm(d, x, sh_y, h, up, side, t, fill):
    """One raised arm waving from the shoulder (up 0..1)."""
    if up <= 0: return
    L = h * 0.36; ang = math.radians(-90 * up + side * (20 + 18 * math.sin(t * 7)) * up)
    sx = x + side * h * 0.10; sy = sh_y + h * 0.02
    ex, ey = sx + math.cos(ang) * L * side * (1 - up) + math.sin(-ang) * 0 , sy - L * up + L * (1 - up)
    ex = sx + side * (L * 0.25 + math.sin(t * 7) * L * 0.18 * up)
    w = h * 0.022
    d.polygon([(sx - w, sy), (sx + w, sy), (ex + w * 0.7, ey), (ex - w * 0.7, ey)], fill=fill)
    d.ellipse((ex - w * 1.6, ey - w * 2.4, ex + w * 1.6, ey + w * 0.6), fill=fill)

def sc_mirror(P, t):
    """Bathroom mirror at night, one warm vanity light above it. You (left) and your little sister (right) seen from behind in
    the foreground; your reflections face you inside the mirror. wave (both real arms up 0..1), sis_wave (only her REFLECTION waves),
    ref_eyes (her reflection's eyes glow), ref_grin, you_still (your reflection turns its head to her 0..1), lean (her reflection
    leans toward the glass 0..1), light (vanity light 0..1)."""
    lt = P.get("light", 1.0) * (0.35 if (P.get("flicker", 0) and math.sin(t * 31) * math.sin(t * 11) > 0.55) else 1.0)
    img = room((22, 20, 26), (8, 8, 11), (12, 11, 13))
    mx0, my0, mx1, my1 = 150, 330, 750, 1010
    ref = canvas((26, 30, 44), (10, 11, 16))
    glow(ref, 450, 330, 260, (255, 190, 120), 0.45 * lt)                       # vanity light reflected
    shapes(ref, lambda d: d.rectangle((0, 900, CW, CH), fill=(16, 16, 20, 255)))  # reflected back wall/door
    shapes(ref, lambda d: d.rectangle((560, 470, 720, 900), fill=(10, 10, 13, 255)))   # dark doorway behind you, in the mirror
    lean = P.get("lean", 0)
    def refl(d):
        person(d, 320, 1180, 760, kind="adult", fill=(18, 16, 18, 255), rim=(90, 70, 55, 255), side=1, head_tilt=-0.6 * P.get("you_still", 0))
        person(d, 560 - 40 * lean, 1180, 560 + 140 * lean, kind="child" if lean < 0.5 else "thing", tall=1.0 + 0.3 * lean,
               fill=(18, 16, 18, 255), rim=(90, 70, 55, 255), side=-1)
        _wave_arm(d, 320, 1180 - 760 * 0.80, 760, P.get("wave", 0), 1, t, (18, 16, 18, 255))
        _wave_arm(d, 560 - 40 * lean, 1180 - (560 + 140 * lean) * 0.80, 560 + 140 * lean, max(P.get("wave", 0), P.get("sis_wave", 0)), -1, t, (18, 16, 18, 255))
    shapes(ref, refl, blur=1.0)
    hx, hy, hr = head_of(560 - 40 * lean, 1180, 560 + 140 * lean, "child" if lean < 0.5 else "thing", 1.0 + 0.3 * lean)
    eyes(ref, hx, hy, hr, P.get("ref_eyes", 0), grin=P.get("ref_grin", 0))
    img[my0:my1, mx0:mx1] = ref[my0:my1, mx0:mx1] * 0.9
    add_layer(img, lambda d: d.line((mx0 + 60, my0 + 40, mx0 + 260, my1 - 300), fill=(120, 130, 160), width=30), 0.05, blur=20)  # glass sheen
    shapes(img, lambda d: d.rectangle((mx0 - 14, my0 - 14, mx1 + 14, my1 + 14), outline=(30, 26, 24, 255), width=16))
    shapes(img, lambda d: d.rounded_rectangle((330, 250, 570, 290), 16, fill=(40, 34, 30, 255)))
    glow(img, 450, 290, 30, (255, 220, 160), 1.6 * lt); glow(img, 450, 330, 330, (255, 180, 110), 0.35 * lt)
    shapes(img, lambda d: (d.rectangle((60, 1040, 840, 1100), fill=(30, 28, 30, 255)), d.rectangle((90, 1100, 810, 1600), fill=(12, 11, 13, 255))))
    add_layer(img, lambda d: d.line((60, 1040, 840, 1040), fill=(255, 190, 120), width=4), 0.35 * lt, blur=2)
    def backs(d):   # the real you and your sister, from behind
        person(d, 290, 1960, 980, kind="adult", fill=(4, 4, 6, 255))
        person(d, 620, 1960, 700, kind="child", fill=(4, 4, 6, 255))
        _wave_arm(d, 290, 1960 - 980 * 0.80, 980 * 0.8, P.get("wave", 0), -1, t, (4, 4, 6, 255))
        _wave_arm(d, 620, 1960 - 700 * 0.80, 700 * 0.8, P.get("wave", 0), 1, t, (4, 4, 6, 255))
    shapes(img, backs, blur=2.5)
    for x, h, k in ((290, 980, "adult"), (620, 700, "child")):
        hx, hy, hr = head_of(x, 1960, h, k)
        add_layer(img, lambda d, hx=hx, hy=hy, hr=hr: d.arc((hx - hr, hy - hr * 1.15, hx + hr, hy + hr * 1.15), 200, 340, fill=(255, 170, 100), width=4), 0.5 * lt, blur=3)
    fog(img, t, 0.03, (200, 170, 140))
    return img

def sc_driveway(P, t):
    """Looking down from your upstairs window at the driveway: a car idling with its headlights on, fog in the beams.
    car 0..1 (visible), lights 0..1, blink (headlights flash on/off), honk 0..1 (car rocks), door (driver door open 0..1),
    figure 0..1 (something standing in the beams), eyes, wave (arm up 0..1), close 0..1 (it walks toward the house)."""
    img = canvas((8, 12, 26), (22, 26, 40))
    glow(img, 150, 170, 26, (225, 232, 255), 1.0); glow(img, 150, 170, 200, (100, 130, 210), 0.22)
    def land(d):
        rng = np.random.default_rng(21)
        for i in range(14):
            x = rng.uniform(-40, CW + 40); h = rng.uniform(140, 300)
            d.polygon([(x, 560 - h), (x - h * 0.3, 575), (x + h * 0.3, 575)], fill=(5, 8, 14, 255))
        d.rectangle((0, 560, CW, CH), fill=(12, 16, 20, 255))                                   # lawn
        d.polygon([(330, 560), (570, 560), (900, CH), (60, CH)], fill=(30, 30, 36, 255))         # driveway
        d.rectangle((0, 540, CW, 575), fill=(20, 20, 26, 255))                                   # street
        d.line((690, 300, 690, 560), fill=(8, 8, 10, 255), width=8)                              # street lamp pole
    shapes(img, land)
    glow(img, 690, 300, 16, (255, 190, 120), 1.0); glow(img, 690, 520, 140, (255, 160, 80), 0.18, sy=0.5)
    k = P.get("car", 1.0); L = P.get("lights", 1.0)
    if P.get("blink", 0) and (t * 2.6) % 1 < 0.45: L *= 0.05
    rock = math.sin(t * 40) * 5 * P.get("honk", 0) if (t * 1.6) % 1 < 0.5 else 0
    cx, cy = 450, 1020 + rock
    if k > 0:
        def car(d):
            d.rounded_rectangle((cx - 260, cy - 60, cx + 260, cy + 110), 40, fill=(5, 5, 8, 255))
            d.polygon([(cx - 170, cy - 60), (cx - 120, cy - 170), (cx + 120, cy - 170), (cx + 170, cy - 60)], fill=(5, 5, 8, 255))
            d.polygon([(cx - 140, cy - 70), (cx - 105, cy - 150), (cx + 105, cy - 150), (cx + 140, cy - 70)], fill=(16, 20, 30, 255))  # windshield
            d.rectangle((cx - 270, cy + 100, cx + 270, cy + 140), fill=(3, 3, 5, 255))
        shapes(img, car, alpha=k)
        add_layer(img, lambda d: d.arc((cx - 250, cy - 175, cx + 250, cy + 40), 200, 340, fill=(90, 100, 140), width=4), 0.4 * k, blur=3)
        dd = P.get("door", 0)
        if dd > 0:   # driver door swings open: dome light glows inside
            glow(img, cx - 60, cy - 110, 60, (255, 210, 150), 0.9 * dd)
            shapes(img, lambda d: d.polygon([(cx - 260, cy - 50), (cx - 260 - 140 * dd, cy - 30), (cx - 260 - 140 * dd, cy + 100), (cx - 260, cy + 100)], fill=(4, 4, 6, 255)))
        if L > 0:   # beams toward the house (toward camera, down-screen)
            for hx in (cx - 190, cx + 190):
                add_layer(img, lambda d, hx=hx: d.polygon([(hx - 30, cy + 20), (hx + 30, cy + 20), (hx + (hx - cx) * 1.2 + 260, CH), (hx + (hx - cx) * 1.2 - 260, CH)], fill=(255, 235, 190)), 0.16 * L * k, blur=30)
                glow(img, hx, cy + 20, 30, (255, 250, 230), 2.4 * L * k); glow(img, hx, cy + 20, 120, (255, 230, 180), 0.5 * L * k)
            glow(img, cx, cy + 20, 420, (255, 230, 180), 0.08 * L * k, sy=0.4)
    f = P.get("figure", 0)
    if f > 0:
        c = P.get("close", 0); fx = cx - 110 + 40 * c; fy = cy + 250 + 300 * c; fh = 460 + 500 * c
        rim = None
        glow(img, fx, fy - fh * 0.55, fh * 0.35, (255, 225, 170), 0.35 * f * L, sy=1.6)   # backlit by the headlights
        shapes(img, lambda d: person(d, fx, fy, fh, kind="thing", tall=1.3, arms="up" if P.get("wave", 0) > 0.5 else "down",
                                     rim=rim, side=1, fill=(3, 3, 5, 255)), alpha=f, blur=1.0)
        hx, hy, hr = head_of(fx, fy, fh, "thing", 1.3)
        eyes(img, hx, hy, hr, P.get("eyes", 0) * f, grin=P.get("grin", 0))
    fog(img, t, 0.09, col=(150, 150, 170))
    def frame(d):   # your window frame from inside
        d.rectangle((0, 0, CW, 110), fill=(4, 4, 6, 255)); d.rectangle((0, 1500, CW, CH), fill=(4, 4, 6, 255))
        d.rectangle((0, 0, 60, CH), fill=(4, 4, 6, 255)); d.rectangle((CW - 60, 0, CW, CH), fill=(4, 4, 6, 255))
        d.rectangle((CW / 2 - 9, 110, CW / 2 + 9, 1500), fill=(5, 5, 7, 255)); d.rectangle((60, 800, CW - 60, 816), fill=(5, 5, 7, 255))
    shapes(img, frame)
    add_layer(img, lambda d: d.rectangle((60, 1490, CW - 60, 1500), fill=(80, 90, 130)), 0.4, blur=4)
    return img

def xmas_lights(img, pts, t, s=1.0, seed=3):
    """A string of small coloured Christmas bulbs along a list of points (twinkling)."""
    cols = [(255, 70, 50), (255, 200, 80), (80, 190, 255), (120, 255, 130)]
    shapes(img, lambda d: d.line(pts, fill=(10, 10, 10, 255), width=3))
    for i, (x, y) in enumerate(pts):
        k = s * (0.65 + 0.35 * math.sin(t * 2.6 + i * 1.7 + seed))
        glow(img, x, y, 7, cols[i % 4], 1.6 * k); glow(img, x, y, 40, cols[i % 4], 0.2 * k)

def gift_pile(img, boxes, tint=(255, 190, 120), lit=1.0):
    """Wrapped presents as dark boxes with a ribbon cross catching the light. boxes = [(x0, y0, x1, y1), ...]."""
    def draw(d):
        for i, (x0, y0, x1, y1) in enumerate(boxes):
            d.rectangle((x0, y0, x1, y1), fill=[(58, 16, 18, 255), (16, 42, 26, 255), (52, 40, 18, 255)][i % 3])
    shapes(img, draw)
    for x0, y0, x1, y1 in boxes:   # paper sheen from the warm light
        add_layer(img, lambda d, b=(x0, y0, x1, y1): d.rectangle((b[0], b[1], b[2], b[1] + 10), fill=tint), 0.18 * lit, blur=4)
    def ribbons(d):
        for x0, y0, x1, y1 in boxes:
            cx = (x0 + x1) / 2; cy = (y0 + y1) / 2
            d.rectangle((cx - 5, y0, cx + 5, y1), fill=tint); d.rectangle((x0, cy - 5, x1, cy + 5), fill=tint)
            d.ellipse((cx - 22, y0 - 16, cx - 2, y0 + 2), outline=tint, width=5); d.ellipse((cx + 2, y0 - 16, cx + 22, y0 + 2), outline=tint, width=5)
    add_layer(img, ribbons, 0.55 * lit, blur=1)

def sc_giftcloset(P, t):
    """The hall closet where presents get wrapped: closed door with warm light under it, Christmas lights around the frame,
    presents stacked on both sides. hum 0..1 (the light under the door breathes with the humming), feet (shadows break the
    light), tag 0..1 (a gift tag slides out under the door), open (door ajar), figure/eyes/grin (in the gap), dark (lights die 0..1)."""
    img = room((30, 22, 28), (12, 9, 12), (16, 12, 13))
    dk = 1 - 0.85 * P.get("dark", 0)
    glow(img, 450, 300, 70, (255, 200, 140), 0.9 * dk); glow(img, 450, 420, 420, (255, 170, 110), 0.22 * dk)   # hall night-light above the closet
    hum = P.get("hum", 0); breathe = 1 + 0.35 * hum * math.sin(t * 5.5) * math.sin(t * 1.3 + 0.5)
    x0, y0, x1, y1 = 300, 520, 600, FLOORY
    door(img, x0, y0, x1, y1, open_=P.get("open", 0), light=(255, 185, 110), leak=1.0 * breathe * dk, feet=P.get("feet", 0),
         figure=P.get("figure", 0), fig_kind="thing", fig_eyes=P.get("eyes", 0), grin=P.get("grin", 0), t=t)
    if P.get("gap_eyes", 0):   # something looking out through the gap of the barely open door
        eyes(img, x1 - 15, 820, 30, P["gap_eyes"], grin=P.get("grin", 0))
    n = 22; pts = []
    for i in range(n + 1):
        u = i / n
        if u < 0.35: pts.append((x0 - 34, y1 - 40 - (y1 - 40 - (y0 - 34)) * u / 0.35))
        elif u < 0.65: pts.append((x0 - 34 + (x1 - x0 + 68) * (u - 0.35) / 0.3, y0 - 34 + 14 * math.sin((u - 0.35) / 0.3 * math.pi)))
        else: pts.append((x1 + 34, y0 - 34 + (y1 - 40 - (y0 - 34)) * (u - 0.65) / 0.35))
    xmas_lights(img, pts, t, 1.0 * dk)
    gift_pile(img, [(60, 1120, 230, 1240), (90, 1020, 210, 1120), (700, 1100, 860, 1240), (730, 990, 830, 1100), (640, 1160, 720, 1240)], lit=dk)
    tg = P.get("tag", 0)
    if tg > 0:
        tx = 450 + 40 * tg; ty = y1 + 10 + 120 * tg
        add_layer(img, lambda d: d.polygon([(tx - 110, ty - 30), (tx + 95, ty - 30), (tx + 120, ty), (tx + 95, ty + 30), (tx - 110, ty + 30)], fill=(225, 215, 195)), 0.85 * tg)
        add_layer(img, lambda d: d.line((tx - 135, ty, tx - 110, ty), fill=(200, 40, 40), width=5), 0.8 * tg)
        try:
            from PIL import ImageFont as _F
            f = _F.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-BoldItalic.ttf", 26)
            lay = Image.new("RGBA", (CW, CH), (0, 0, 0, 0)); ImageDraw.Draw(lay).text((tx + 5, ty), P.get("tag_text", "for you"), font=f, fill=(60, 30, 25, int(255 * tg)), anchor="mm")
            a = np.asarray(lay, np.float32) / 255; m = a[..., 3:4]; img[:] = img * (1 - m) + a[..., :3] * m
        except Exception: pass
    img[:] = img * (0.35 + 0.65 * dk)
    fog(img, t, 0.04, (220, 170, 130))
    return img

def sc_stairview(P, t):
    """From the top of the stairs, through the banister, down into the living room: Christmas tree lights, Grandma asleep on the
    couch under a blanket. eyes 0..1 (her eyes are open, two small glints), shh 0..1 (a finger raised to her lips), tree 0..1,
    empty 0..1 (couch empty), closet_glow 0..1 (warm light from the hall closet spilling at left)."""
    img = canvas((10, 10, 18), (6, 6, 10))
    def lower(d):
        d.rectangle((0, 760, CW, CH), fill=(12, 11, 15, 255))                       # living-room floor seen from above
        d.rectangle((0, 600, CW, 760), fill=(15, 14, 20, 255))                       # far wall
    shapes(img, lower)
    tr = P.get("tree", 1.0)
    shapes(img, lambda d: d.polygon([(170, 430), (40, 900), (300, 900)], fill=(6, 10, 8, 255)))
    rng = np.random.default_rng(7)
    for i in range(30):
        yy = rng.uniform(480, 880); xx = 170 + rng.uniform(-1, 1) * (yy - 430) * 0.26
        glow(img, xx, yy, 8, [(255, 80, 60), (255, 200, 80), (80, 200, 255), (120, 255, 120)][i % 4], 1.3 * tr * (0.6 + 0.4 * math.sin(t * 3 + i)))
    glow(img, 170, 700, 300, (255, 170, 110), 0.18 * tr)
    if P.get("closet_glow", 0):
        glow(img, 40, 700, 220, (255, 180, 100), 0.35 * P["closet_glow"] * (1 + 0.3 * math.sin(t * 5.5)))
    em = P.get("empty", 0)
    glow(img, 600, 1010, 300, (255, 160, 100), 0.22 * tr, sy=0.6)   # tree light washing over the couch
    def couch(d):
        d.rounded_rectangle((330, 900, 860, 1130), 50, fill=(10, 9, 13, 255))        # couch back
        d.rounded_rectangle((330, 1020, 860, 1180), 40, fill=(13, 12, 17, 255))      # seat
        d.rounded_rectangle((300, 960, 380, 1180), 30, fill=(9, 8, 12, 255)); d.rounded_rectangle((810, 960, 890, 1180), 30, fill=(9, 8, 12, 255))
    shapes(img, couch)
    if em < 1:
        def gran(d):
            d.ellipse((380, 960, 470, 1040), fill=(20, 18, 22, 255))                 # head on the armrest
            d.ellipse((392, 944, 452, 984), fill=(26, 24, 28, 255))                  # hair bun
            d.rounded_rectangle((440, 985, 820, 1075), 45, fill=(52, 34, 44, 255))   # blanket mound
            for x in range(470, 810, 34): d.line((x, 990, x + 10, 1070), fill=(70, 46, 58, 255), width=3)   # knit lines
            if P.get("shh", 0) > 0:
                k = P["shh"]; d.line((470, 1060, 452, 1060 - 50 * k), fill=(20, 18, 22, 255), width=12)
        shapes(img, gran, alpha=1 - em, blur=1.2)
        add_layer(img, lambda d: d.arc((380, 960, 470, 1040), 150, 260, fill=(255, 150, 110), width=4), 0.5 * tr * (1 - em), blur=2)
        if P.get("eyes", 0):
            for ex in (412, 438):
                glow(img, ex, 1000, 4, (255, 245, 225), 1.6 * P["eyes"] * (1 - em)); glow(img, ex, 1000, 14, (255, 230, 200), 0.2 * P["eyes"] * (1 - em))
    def rail(d):   # banister in the foreground
        d.rectangle((0, 1320, CW, 1370), fill=(5, 4, 5, 255))
        for x in range(60, CW, 170): d.rectangle((x, 0, x + 16, 1330), fill=(4, 3, 4, 255))
        d.rectangle((0, 1370, CW, CH), fill=(7, 6, 8, 255))
    shapes(img, rail, blur=3.5)
    add_layer(img, lambda d: [d.line((x + 14, 300, x + 14, 1320), fill=(255, 160, 110), width=3) for x in range(60, CW, 170)], 0.12 * tr, blur=3)
    fog(img, t, 0.05, (190, 160, 150))
    return img

def dog(d, x, fy, h, fill=INK, head_turn=0.0, hackles=0.0):
    """Silhouette of a medium dog sitting on its haunches, facing the camera, paws at (x, fy), height h."""
    w = h * 0.5
    d.ellipse((x - w * 0.75, fy - h * 0.45, x + w * 0.75, fy + h * 0.03), fill=fill)                    # haunches
    d.polygon([(x - w * 0.55, fy - h * 0.25), (x - w * 0.42, fy - h * 0.62), (x - w * 0.2, fy - h * 0.72), (x + w * 0.2, fy - h * 0.72),
               (x + w * 0.42, fy - h * 0.62), (x + w * 0.55, fy - h * 0.25)], fill=fill)               # chest
    for s_ in (-1, 1):                                                                                   # front legs + paws
        d.rectangle((x + s_ * w * 0.22 - w * 0.09, fy - h * 0.40, x + s_ * w * 0.22 + w * 0.09, fy), fill=fill)
        d.ellipse((x + s_ * w * 0.22 - w * 0.14, fy - h * 0.05, x + s_ * w * 0.22 + w * 0.14, fy + h * 0.02), fill=fill)
    if hackles > 0:                                                                                      # raised fur along the shoulders
        for i in range(11):
            u = (i - 5) / 5; bx = x + u * w * 0.45; by = fy - h * 0.66 + abs(u) * h * 0.04
            d.polygon([(bx - w * 0.05, by), (bx + w * 0.05, by), (bx + u * w * 0.08, by - h * 0.08 * hackles)], fill=fill)
    hx = x + head_turn * w * 0.2; hy = fy - h * 0.80; hr = h * 0.17
    d.ellipse((hx - hr, hy - hr, hx + hr, hy + hr * 0.95), fill=fill)
    d.ellipse((hx - hr * 0.5, hy + hr * 0.1, hx + hr * 0.5, hy + hr * 1.25), fill=fill)                # muzzle
    for s_ in (-1, 1):                                                                                   # floppy ears hanging at the sides
        d.polygon([(hx + s_ * hr * 0.55, hy - hr * 0.85), (hx + s_ * hr * 1.3, hy - hr * 0.35), (hx + s_ * hr * 1.15, hy + hr * 0.7), (hx + s_ * hr * 0.75, hy + hr * 0.55)], fill=fill)
    return hx, hy, hr

def sc_porch(P, t):
    """From your upstairs window down at the front yard: porch roof edge at the bottom with the porch light under it,
    the front walk, lawn, mailbox, a bare tree, a street lamp far off, moon.
    light 0..1 (porch light; set click to flicker it off), dog 0..1 (Grandpa's dog sitting on the lawn, facing the house),
    dog_eyes 0..1 (eyeshine), growl 0..1 (hackles up + dog trembles), leash 0..1 (leash trailing behind it on the grass),
    close 0..1 (dog nearer the porch), walker 0..1 (an old man walking the dog away down the street), stare (dog looks up at your window)."""
    img = canvas((7, 11, 24), (18, 22, 34))
    glow(img, 700, 190, 30, (228, 234, 255), 1.1); glow(img, 700, 190, 230, (100, 130, 210), 0.24)
    def land(d):
        rng = np.random.default_rng(33)
        for i in range(12):
            x = rng.uniform(-40, CW + 40); h = rng.uniform(120, 260)
            d.polygon([(x, 600 - h), (x - h * 0.3, 612), (x + h * 0.3, 612)], fill=(5, 8, 14, 255))
        d.rectangle((0, 600, CW, CH), fill=(13, 18, 20, 255))                                   # lawn
        d.rectangle((0, 585, CW, 615), fill=(20, 20, 26, 255))                                  # street
        d.polygon([(410, 612), (490, 612), (560, 1330), (340, 1330)], fill=(22, 23, 29, 255))   # front walk
        d.line((140, 330, 140, 600), fill=(8, 8, 10, 255), width=7)                            # street lamp
        d.rectangle((640, 560, 652, 660), fill=(6, 6, 9, 255)); d.rounded_rectangle((612, 520, 690, 572), 14, fill=(6, 6, 9, 255))  # mailbox
        tx, ty = 200, 980                                                                       # bare tree on the lawn
        d.polygon([(tx - 14, ty), (tx + 14, ty), (tx + 6, ty - 420), (tx - 6, ty - 420)], fill=(4, 5, 8, 255))
        for a, L in ((-0.9, 230), (-0.5, 260), (0.4, 240), (0.9, 200), (-0.2, 300), (0.15, 280)):
            y0 = ty - 200 - abs(a) * 120
            d.line((tx, y0, tx + math.sin(a) * L, y0 - math.cos(a) * L), fill=(4, 5, 8, 255), width=6)
    shapes(img, land)
    glow(img, 140, 330, 14, (255, 190, 120), 0.9); glow(img, 140, 580, 120, (255, 160, 80), 0.15, sy=0.5)
    L = P.get("light", 1.0)
    if P.get("click", 0):   # buzz, then dies
        c = P["click"]; L = L * (1 if (t * 9) % 1 < 0.6 else 0.3) if c < 0.5 else L
    if L > 0:   # porch light pool on the walk and lawn below the roof edge
        glow(img, 450, 1330, 380, (255, 190, 120), 0.55 * L, sy=0.55)
        glow(img, 450, 1300, 160, (255, 215, 160), 0.45 * L, sy=0.5)
    wk = P.get("walker", 0)
    if wk > 0:
        wx = 300 + 40 * math.sin(t * 0.3)
        shapes(img, lambda d: (person(d, wx, 606, 120, kind="adult", fill=(4, 4, 7, 255)), dog(d, wx + 46, 606, 40, fill=(4, 4, 7, 255)),
                               d.line((wx + 14, 540, wx + 46, 580), fill=(4, 4, 7, 255), width=2)), alpha=wk)
    dk = P.get("dog", 0)
    if dk > 0:
        c = P.get("close", 0); g = P.get("growl", 0)
        dx = 640 - 20 * c + (math.sin(t * 55) * 2.5 * g); dfy = 1080 + 170 * c; dh = 190 + 130 * c
        if P.get("leash", 0):
            k = P["leash"]
            shapes(img, lambda d: d.line([(dx - 4, dfy - dh * 0.72), (dx - 60, dfy - dh * 0.2), (dx - 140, dfy + 8), (dx - 260, dfy - 10), (dx - 420 * k, dfy - 70)],
                                         fill=(3, 3, 5, 255), width=4), blur=0.6)
        if L > 0: glow(img, dx, dfy - dh * 0.5, dh * 0.7, (255, 200, 140), 0.18 * L)   # rim from the porch light
        res = {}
        add_layer(img, lambda d: dog(d, dx + 3, dfy - 3, dh, fill=(70, 85, 130), hackles=g), 0.5 * dk, blur=2)
        shapes(img, lambda d: res.update(h=dog(d, dx, dfy, dh, fill=(3, 3, 5, 255), hackles=g)), alpha=dk, blur=0.8)
        hx, hy, hr = res["h"]
        ek = P.get("dog_eyes", 0) * dk
        if ek > 0:
            up = -hr * 0.15 if P.get("stare", 0) else 0
            for s_ in (-1, 1):
                glow(img, hx + s_ * hr * 0.36, hy + up, hr * 0.13, (200, 255, 190), 2.6 * ek)
                glow(img, hx + s_ * hr * 0.36, hy + up, hr * 0.5, (120, 220, 140), 0.25 * ek)
    fog(img, t, 0.08, col=(150, 150, 175))
    def frame(d):   # porch roof edge + your window frame from inside
        d.polygon([(0, 1360), (CW, 1360), (CW, 1500), (0, 1500)], fill=(5, 5, 8, 255))
        d.rectangle((0, 0, CW, 110), fill=(4, 4, 6, 255)); d.rectangle((0, 1500, CW, CH), fill=(4, 4, 6, 255))
        d.rectangle((0, 0, 60, CH), fill=(4, 4, 6, 255)); d.rectangle((CW - 60, 0, CW, CH), fill=(4, 4, 6, 255))
        d.rectangle((CW / 2 - 9, 110, CW / 2 + 9, 1500), fill=(5, 5, 7, 255)); d.rectangle((60, 800, CW - 60, 816), fill=(5, 5, 7, 255))
    shapes(img, frame)
    if L > 0:   # the fixture itself glows on the roof edge (seen from above)
        glow(img, 450, 1368, 14, (255, 235, 190), 2.2 * L); glow(img, 450, 1368, 60, (255, 190, 120), 0.5 * L)
    add_layer(img, lambda d: d.rectangle((60, 1352, CW - 60, 1360), fill=(255, 190, 120)), 0.25 * L, blur=4)
    return img

def sc_black(P, t):
    """Text card. Never dead black (2026-12-11 quality pass): a faint breathing glow, slow dust and haze keep it alive."""
    img = canvas((3, 3, 5), (0, 0, 0))
    glow(img, CW / 2, CH * 0.55, 700, P.get("tint", (40, 50, 90)), 0.10 * (0.8 + 0.2 * math.sin(t * 1.3)))
    particles(img, t, "dust", n=28, seed=11, s=0.25)
    fog(img, t, 0.03)
    if P.get("red", 0): glow(img, CW / 2, CH / 2, 600, (160, 10, 10), 0.3 * P["red"])
    return img

# ------------------------------------------------------------------ non-horror formats (2026-12-10): "ranks" countdowns
def aurora(img, t, s=1.0, hue=(80, 255, 170), y=300, seed=4):
    """Animated aurora curtains: soft vertical streaks along a slow wave, brightest at the lower edge."""
    if s <= 0: return
    rng = np.random.default_rng(seed)
    for i in range(90):
        u = i / 89; x = -60 + u * (CW + 120)
        yy = y + math.sin(u * 5.5 + t * 0.35) * 70 + math.sin(u * 13 + t * 0.8) * 18
        h = 260 + 120 * math.sin(u * 7 + t * 0.5 + rng.uniform(0, 3))
        k = s * (0.55 + 0.45 * math.sin(u * 9 + t * 1.1 + i)) * 0.32
        glow(img, x, yy - h * 0.3, 16, hue, k * 0.75, sy=h / 16 * 0.5)
        glow(img, x, yy, 14, (min(255, hue[0] + 60), 255, 210), k * 0.5, sy=2.5)

def sc_polar(P, t):
    """Polar night: star sky, optional aurora, ice ridges, snowfield, blowing snow.
    aurora 0..1, ice (ridge height 0..1), houses (n lit cabins with chimney smoke), trees 0..1, station 0..1 (research dome with red beacons),
    sat 0..1 (a satellite crossing the sky), wind 0..1 (snow streaming sideways), frost 0..1 (ice crystals growing at the frame edges), warm (lamp tint)."""
    img = canvas((3, 6, 18), (24, 34, 62))
    rng = np.random.default_rng(int(P.get("seed", 5)))
    for i in range(140):
        x, y = rng.uniform(0, CW), rng.uniform(0, 820); glow(img, x, y, rng.uniform(0.8, 1.8), (220, 230, 255), rng.uniform(0.3, 1.0) * (0.7 + 0.3 * math.sin(t * 3 + i)))
    aurora(img, t, P.get("aurora", 0), hue=P.get("hue", (80, 255, 170)))
    if P.get("sat", 0):
        u = (t * 0.07) % 1; glow(img, 120 + u * 700, 260 - u * 120, 3, (255, 255, 255), 2.0 * P["sat"]); glow(img, 120 + u * 700, 260 - u * 120, 18, (160, 200, 255), 0.4 * P["sat"])
    ice = P.get("ice", 0.5)
    def ridges(d):
        for layer, (base, col) in enumerate(((880, (30, 40, 68)), (960, (44, 56, 88)))):
            pts = [(0, CH)]
            for x in range(0, CW + 60, 60):
                pts.append((x, base - ice * (120 - layer * 40) * (0.5 + 0.5 * math.sin(x * 0.011 + layer * 2 + 1)) - 30 * math.sin(x * 0.03 + layer)))
            pts.append((CW, CH)); d.polygon(pts, fill=col + (255,))
        d.rectangle((0, 1040, CW, CH), fill=(70, 84, 120, 255))
    shapes(img, ridges, blur=0.8)
    img[1040:] = img[1040:] * np.linspace(0.6, 1.05, CH - 1040, dtype=np.float32)[:, None, None]   # snow catches the sky light
    def sastrugi(d):   # wind-carved snow ridges in the foreground, lit on one side
        r3 = np.random.default_rng(7)
        for i in range(34):
            y = 1060 + (i / 34) ** 1.6 * 540; x = r3.uniform(-100, CW); L = 60 + 260 * (i / 34)
            d.polygon([(x, y), (x + L, y - 6 - 18 * i / 34), (x + L * 1.15, y + 2)], fill=(120, 136, 176, 200))
            d.line((x, y + 3, x + L * 1.1, y + 4), fill=(30, 38, 62, 220), width=2 + i // 10)
    shapes(img, sastrugi, blur=1.2)
    if P.get("moon", 0): glow(img, 700, 380, 34, (235, 240, 255), 1.3 * P["moon"]); glow(img, 700, 380, 240, (110, 140, 220), 0.2 * P["moon"])
    tr = P.get("trees", 0)
    if tr:
        def trees(d):
            r2 = np.random.default_rng(11)
            for i in range(int(26 * tr)):
                x = r2.uniform(-30, CW + 30); h = r2.uniform(120, 330); b = 1040 + r2.uniform(-10, 40)
                d.polygon([(x, b - h), (x - h * 0.2, b), (x + h * 0.2, b)], fill=(8, 12, 22, 255))
        shapes(img, trees)
    n = int(P.get("houses", 0))
    for i in range(n):
        x = 140 + i * (620 / max(1, n - 1)) if n > 1 else 450; y = 1060 + (i % 2) * 40; w = 120 - (i % 2) * 20
        shapes(img, lambda d, x=x, y=y, w=w: (d.rectangle((x - w / 2, y - w * 0.55, x + w / 2, y), fill=(12, 10, 12, 255)),
                                             d.polygon([(x - w * 0.62, y - w * 0.52), (x, y - w * 0.95), (x + w * 0.62, y - w * 0.52)], fill=(90, 100, 130, 255)),
                                             d.rectangle((x + w * 0.18, y - w * 1.0, x + w * 0.3, y - w * 0.7), fill=(12, 10, 12, 255))))
        glow(img, x - w * 0.15, y - w * 0.28, 9, (255, 190, 110), 1.6); glow(img, x - w * 0.15, y - w * 0.2, 90, (255, 160, 80), 0.22)
        for k in range(9):   # chimney smoke rising straight up in still frozen air
            u = ((t * 0.25 + k / 9) % 1); glow(img, x + w * 0.24 + math.sin(u * 4 + k) * 10 * u, y - w * 1.05 - u * 330, 16 + 40 * u, (150, 160, 190), 0.10 * (1 - u))
    st = P.get("station", 0)
    if st:
        def stn(d):
            d.ellipse((520, 980, 720, 1080), fill=(70, 78, 104, 255)); d.rectangle((300, 1000, 470, 1062), fill=(26, 28, 38, 255))
            d.line((620, 990, 620, 860), fill=(20, 22, 30, 255), width=5); d.line((380, 1000, 380, 900), fill=(20, 22, 30, 255), width=4)
        shapes(img, stn, alpha=st)
        b = 0.5 + 0.5 * math.sin(t * 4)
        glow(img, 620, 860, 6, (255, 50, 40), 2.2 * b * st); glow(img, 380, 900, 5, (255, 50, 40), 2.0 * (1 - b) * st)
        for x in (330, 360, 410, 440): glow(img, x, 1030, 6, (255, 200, 120), 1.4 * st)
    w = P.get("wind", 0.3)
    for i in range(int(90 * (0.4 + w))):
        sp = 0.5 + (i * 0.618) % 1; x = ((i * 97.3 + t * (80 + 520 * w) * sp) % (CW + 200)) - 100; y = 400 + (i * 53.1) % 1150 + math.sin(t * sp + i) * 20
        glow(img, x, y, 1.4 + sp, (230, 238, 255), 0.55 * (0.5 + 0.5 * sp), sy=1.0 / (1 + 2.5 * w))
    fr = P.get("frost", 0)
    if fr:
        yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)
        e = np.minimum(np.minimum(xx, CW - xx), np.minimum(yy, CH - yy)) / (150 * fr + 1)
        nz = cv2.resize(np.random.default_rng(13).random((CH // 12, CW // 12)).astype(np.float32), (CW, CH), interpolation=cv2.INTER_CUBIC)
        crystals = np.clip((np.clip(1 - e, 0, 1) ** 1.5) * 1.6 - nz * 0.9, 0, 1)
        img += crystals[..., None] * np.array([0.5, 0.6, 0.75], np.float32) * 0.55 * fr
    fog(img, t, 0.06, (150, 170, 220), speed=30 + 60 * w)
    return img

def heat_haze(img, t, s=1.0, y0=700, y1=CH):
    """Heat shimmer: rows wobble sideways (and a little up/down) like air over hot ground; strongest just above the horizon band.
    Reusable for any hot scene (desert, asphalt, fire). s 0..1."""
    if s <= 0: return img
    yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)
    band = np.clip((yy - y0) / 120.0, 0, 1) * np.clip((y1 - yy) / 200.0, 0, 1)
    dx = (np.sin(yy * 0.11 + t * 9.0) * np.sin(xx * 0.017 + t * 2.3) * 4.5 + np.sin(yy * 0.37 - t * 13) * 1.6) * band * s
    dy = np.sin(xx * 0.05 + t * 7.0) * 1.8 * band * s
    return cv2.remap(img, xx + dx, yy + dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def sc_desert(P, t):
    """Desert under a punishing sun (2026-12-11, Reel 19 Hottest Ever). One motivated source: the sun (sun 0..1, sun_x, sun_y).
    dusk 0..1 (white noon -> orange low sun), dunes 0..1 (lit/shadowed sand ridges), flat 0..1 (cracked salt-flat foreground),
    rock 0..1 (red mesas, outback), town n (flat-roof houses + palms, shimmering), sign 0..1 (roadside thermometer post),
    yardang 0..1 (Lut-style wind-carved ridges in rows), sat 0..1 (satellite crossing), dust 0..1 (blowing sand), heat 0..1 (shimmer),
    mirage 0..1 (sky reflected on the ground band), seed."""
    du = P.get("dusk", 0.3); HZ = int(P.get("hz", 960))
    top = tuple(int(a + (b - a) * du) for a, b in zip((80, 125, 190), (60, 50, 90)))
    mid = tuple(int(a + (b - a) * du) for a, b in zip((232, 190, 140), (255, 150, 70)))
    img = canvas(top, mid)
    sx, sy, sn = P.get("sun_x", 640), P.get("sun_y", 360 + 260 * du), P.get("sun", 1.0)
    glow(img, sx, sy, 230, (255, 170, 90), 0.28 * sn); glow(img, sx, sy, 70, (255, 220, 170), 0.45 * sn); glow(img, sx, sy, 34, (255, 250, 230), 1.6 * sn)
    rng = np.random.default_rng(int(P.get("seed", 3)))
    sat = P.get("sat", 0)
    if sat:
        for i in range(60): glow(img, rng.uniform(0, CW), rng.uniform(0, 500), 1.2, (255, 255, 255), 0.25 * sat)
        u = (t * 0.08) % 1; glow(img, 80 + u * 760, 240 - u * 90, 3, (255, 255, 255), 2.2 * sat); glow(img, 80 + u * 760, 240 - u * 90, 16, (255, 220, 160), 0.35 * sat)
    sand_hi = np.array((236, 170, 104)) * (1 - 0.25 * du); sand_lo = np.array((120, 64, 40))
    rk = P.get("rock", 0)
    if rk:
        def mesas(d):
            for (x0, w, h) in ((60, 260, 150), (420, 180, 95), (640, 300, 190)):
                d.polygon([(x0, HZ), (x0 + 30, HZ - h), (x0 + w - 40, HZ - h - 8), (x0 + w, HZ)], fill=(150, 64, 40, 255))
                d.polygon([(x0 + w * 0.55, HZ - h - 6), (x0 + w - 40, HZ - h - 8), (x0 + w, HZ), (x0 + w * 0.62, HZ)], fill=(96, 40, 30, 255))
        shapes(img, mesas, alpha=rk, blur=1.0)
    dn = P.get("dunes", 0.6)
    def dunes(d):
        for layer in range(3):
            base = HZ + 10 + layer * 70; amp = dn * (60 + layer * 50)
            pts = [(0, CH)]
            for x in range(0, CW + 30, 30):
                pts.append((x, base - amp * (0.5 + 0.5 * math.sin(x * 0.006 + layer * 2.1 + 0.4)) - 14 * math.sin(x * 0.021 + layer)))
            pts.append((CW, CH))
            k = 0.55 + layer * 0.2
            d.polygon(pts, fill=tuple(int(c) for c in (sand_lo + (sand_hi - sand_lo) * k)) + (255,))
            # lit rim along the crest (sun behind/right), shade falls on the near face
            crest = pts[1:-1]
            d.line(crest, fill=(255, 226, 170, 210), width=3)
            d.line([(x, y + 10 + layer * 6) for x, y in crest], fill=tuple(int(c * 0.7) for c in (sand_lo + (sand_hi - sand_lo) * k)) + (170,), width=14 + layer * 8)
    shapes(img, dunes, blur=2.0)
    def ripples(d):   # wind ripples in the near sand: thin dark/light pairs, wider and further apart toward the camera
        r4 = np.random.default_rng(5)
        for i in range(70):
            f = (i / 70) ** 1.4; y = HZ + 140 + f * (CH - HZ - 140); x0 = r4.uniform(-200, CW); L = 120 + 500 * f; a = 4 + 10 * f
            pts = [(x0 + u * L, y + a * math.sin(u * 6.3 + i)) for u in np.linspace(0, 1, 14)]
            d.line(pts, fill=(110, 58, 36, 120), width=1 + int(3 * f)); d.line([(x, y - 2 - 2 * f) for x, y in pts], fill=(255, 214, 160, 90), width=1 + int(2 * f))
    shapes(img, ripples, alpha=dn, blur=0.7)
    yd = P.get("yardang", 0)
    if yd:
        def ridges(d):
            for i in range(14):
                y = HZ + 20 + (i / 14) ** 1.5 * 560; L = 120 + 420 * i / 14; x = (i * 211) % CW - 120
                d.polygon([(x, y), (x + L * 0.2, y - 14 - 40 * i / 14), (x + L, y - 4), (x + L, y + 6)], fill=(170, 96, 60, 255))
                d.polygon([(x, y), (x + L * 0.2, y - 14 - 40 * i / 14), (x + L * 0.25, y + 8)], fill=(92, 46, 32, 255))
        shapes(img, ridges, alpha=yd, blur=0.8)
    fl = P.get("flat", 0)
    if fl:
        g = canvas((228, 214, 196), (196, 176, 150))
        m = np.zeros((CH, CW, 1), np.float32); m[HZ + 60:] = fl
        img[:] = img * (1 - m) + g * m
        def cracks(d):
            r3 = np.random.default_rng(21)
            for i in range(120):
                y = HZ + 60 + (r3.random() ** 1.7) * (CH - HZ - 60); x = r3.uniform(0, CW); L = 10 + 90 * (y - HZ) / (CH - HZ)
                ang = r3.uniform(0, math.pi)
                d.line((x, y, x + L * math.cos(ang), y + L * math.sin(ang) * 0.35), fill=(110, 90, 70, 230), width=1 + int(3 * (y - HZ) / (CH - HZ)))
        shapes(img, cracks, alpha=fl, blur=0.6)
    n = int(P.get("town", 0))
    for i in range(n):
        x = 90 + i * (720 / max(1, n - 1)) if n > 1 else 450; w = 110 + (i * 37) % 60; h = 70 + (i * 53) % 60; y = HZ + 30
        shapes(img, lambda d, x=x, w=w, h=h, y=y: (d.rectangle((x - w / 2, y - h, x + w / 2, y), fill=(218, 190, 150, 255)),
                                                d.rectangle((x - w / 2, y - h, x - w / 2 + w * 0.35, y), fill=(150, 116, 84, 255)),
                                                d.rectangle((x + w * 0.1, y - h * 0.6, x + w * 0.22, y - h * 0.35), fill=(40, 30, 28, 255))))
        if i % 2 == 0:   # date palm, fronds sway in the hot wind
            px = x + w * 0.65
            shapes(img, lambda d, px=px, y=y: (d.line((px, y, px + 8, y - 170), fill=(70, 44, 30, 255), width=8),
                                               [d.line((px + 8, y - 170, px + 8 + 70 * math.cos(a + 0.08 * math.sin(t * 2 + a)), y - 170 + 40 * math.sin(a) + 30),
                                                       fill=(52, 80, 40, 255), width=6) for a in np.linspace(-2.9, -0.2, 6)]))
    sg = P.get("sign", 0)
    if sg:
        def sign(d):
            d.rectangle((640, 980, 656, 1420), fill=(60, 52, 48, 255)); d.rectangle((560, 900, 740, 1010), fill=(120, 40, 30, 255))
            d.rectangle((574, 914, 726, 996), fill=(30, 22, 20, 255))
        shapes(img, sign, alpha=sg)
        glow(img, 650, 955, 30, (255, 120, 50), 0.9 * sg * (0.85 + 0.15 * math.sin(t * 6)))
    mi = P.get("mirage", 0.5)
    if mi:   # the sky reflected on the hot ground just below the horizon
        band = img[HZ - 120:HZ][::-1].copy(); hgt = band.shape[0]
        a = (np.linspace(0.55, 0, hgt, dtype=np.float32) * mi)[:, None, None]
        img[HZ:HZ + hgt] = img[HZ:HZ + hgt] * (1 - a) + band * a
    img = heat_haze(img, t, P.get("heat", 0.7), y0=HZ - 260, y1=HZ + 220)
    ds = P.get("dust", 0.3)
    for i in range(int(110 * ds)):
        sp = 0.4 + (i * 0.618) % 1; x = ((i * 89.1 + t * (60 + 340 * ds) * sp) % (CW + 200)) - 100; y = HZ - 200 + (i * 47.3) % 820
        glow(img, x, y, 1.2 + sp, (255, 210, 150), 0.35 * sp, sy=0.6)
    fog(img, t, 0.07 + 0.08 * ds, (255, 190, 130), speed=40 + 80 * ds)
    # vignette keeps the eye on the sun side
    yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)
    v = 1 - 0.38 * (((xx - CW * 0.55) / CW) ** 2 + ((yy - CH * 0.45) / CH) ** 2) * 2.2
    img *= np.clip(v, 0.45, 1)[..., None]
    return img

def sc_underbed(P, t):
    """POV lying under your bed (2026-12-10, Sleepover P2). Top: bed underside (slats, sagging springs). A low gap shows the room
    at floor level: far wall + door light (left), moonlight shaft on the boards, the sleeping bag on the floor. Foreground: you on
    the floor. Params: jay (friend's head lying beside you, rim-lit), jay_eyes, shush (finger to lips), hand (hand on your wrist),
    bag (0..1), unzip (0..1 zip opens, bag sags empty), feet (0..1 bare feet slide in to the bed), kneel (0..1 knees drop),
    head (0..1 a head lowers into the gap sideways, hair hanging), eyes, grin."""
    GT, HZ = 560, 985                                   # bed rail bottom edge, far wall base
    img = canvas((10, 12, 22), (4, 4, 8))
    # far wall + floor in the gap
    img[GT:HZ] = canvas((22, 26, 46), (14, 16, 28))[GT:HZ]
    fl = canvas((16, 16, 24), (6, 6, 9)); img[HZ:] = fl[HZ:]
    def boards(d):
        vx = 470
        for i in range(-9, 11):
            d.line((vx + i * 40, HZ, vx + i * 260, CH), fill=(24, 24, 34, 255), width=2)
        for j, y in enumerate((1010, 1045, 1095, 1170, 1280, 1440)):
            d.line((0, y, CW, y), fill=(20, 20, 28, 255), width=1)
    shapes(img, boards, 0.8)
    # door far left: warm light leaking under it
    dl = P.get("door_light", 1.0)
    shapes(img, lambda d: d.rectangle((40, GT - 10, 210, HZ), fill=(12, 12, 18, 255)))
    add_layer(img, lambda d: d.polygon([(40, HZ - 6), (210, HZ - 6), (330, HZ + 60), (-60, HZ + 60)], fill=(255, 170, 90)), 0.35 * dl, blur=14)
    glow(img, 125, HZ - 4, 70, (255, 175, 95), 0.5 * dl, sy=0.15)
    # moonlight shaft across the boards (window off-frame right)
    add_layer(img, lambda d: d.polygon([(560, HZ), (900, HZ), (900, 1250), (330, 1250)], fill=(120, 150, 235)), 0.22, blur=22)
    # the sleeping bag on the floor, mid distance
    bag = P.get("bag", 1.0); uz = P.get("unzip", 0.0)
    if bag > 0:
        def sbag(d):
            top = 905 + 45 * uz                                         # sags when empty
            d.rounded_rectangle((340, top, 800, 1035), 60, fill=(26, 30, 48, 255))
            d.ellipse((300, top - 15, 430, 1040), fill=(30, 34, 54, 255))   # hood end
            if uz > 0:
                d.polygon([(400, top + 20), (400 + 380 * uz, top + 30), (400 + 380 * uz, top + 70), (400, top + 75)], fill=(2, 2, 4, 255))
        shapes(img, sbag, bag)
        add_layer(img, lambda d: d.line((360, 912 + 45 * uz, 780, 912 + 45 * uz), fill=(140, 160, 220), width=6), 0.35 * bag, blur=4)
        if P.get("bag_eyes", 0) > 0 and uz < 0.5: eyes(img, 372, 968, 46, P["bag_eyes"] * bag)
        if uz > 0: glow(img, 400 + 380 * uz, 930 + 45 * uz, 10, (200, 210, 255), 1.2 * min(1, uz * 3) * (1 - uz) * bag)   # zipper pull glint
    particles(img, t, "dust", 45, (0, GT, CW, HZ + 120), seed=5, col=(170, 190, 255), s=0.35)
    # bare feet sliding in from the right, then knees
    ft = P.get("feet", 0.0); kn = P.get("kneel", 0.0)
    if ft > 0:
        off = (1 - ft) * 520
        def feet(d):
            for fx in (520 + off, 660 + off):
                if kn < 0.5:
                    d.polygon([(fx - 40, GT), (fx + 38, GT), (fx + 22, 1125), (fx - 16, 1125)], fill=(5, 5, 8, 255)); d.ellipse((fx - 30, 1095, fx + 10, 1150), fill=(5, 5, 8, 255))      # tapered shin + heel
                    d.polygon([(fx - 40, 1110), (fx + 40, 1110), (fx + 120, 1170), (fx - 36, 1180)], fill=(5, 5, 8, 255))  # long foot
                    for k in range(5): d.line((fx + 70 + k * 12, 1150 + k * 3, fx + 112 + k * 12, 1172 + k * 2), fill=(5, 5, 8, 255), width=7)
            if kn > 0:
                ky = GT + (1150 - GT) * eio_(kn)
                for fx in (500 + off, 690 + off):
                    d.ellipse((fx - 70, ky - 80, fx + 70, ky + 40), fill=(5, 5, 8, 255))
                    d.rectangle((fx - 62, GT - 10, fx + 62, max(GT - 10, ky - 20)), fill=(5, 5, 8, 255))
        glow(img, 600 + off * 0.5, 1150, 260, (110, 140, 230), 0.35 * ft, sy=0.25)
        shapes(img, feet)
        add_layer(img, lambda d: [d.line((fx - 36, 1112, fx + 118, 1168), fill=(140, 165, 235), width=3) for fx in (520 + off, 660 + off)], 0.6 * (1 - kn), blur=2)
        add_layer(img, lambda d: [d.line((fx + 34, GT + 40, fx + 38, 1125), fill=(110, 135, 210), width=4) for fx in (520 + off, 660 + off)], 0.5 * (1 - kn), blur=3)
    # a head lowering into the gap from above, sideways, hair hanging down
    hd = P.get("head", 0.0)
    if hd > 0:
        hx, hy = 600, GT - 200 + 470 * eio_(hd)
        def head(d):
            rng_ = np.random.default_rng(11)
            for i in range(34):
                u = i / 33; x = hx - 130 + u * 260; L = hy + 150 + rng_.uniform(0, 140)
                sw_ = math.sin(t * 1.1 + i * 0.7) * 6
                d.polygon([(x - 6, GT - 20), (x + 6, GT - 20), (x + (u - 0.5) * 120 + sw_ + 2, L), (x + (u - 0.5) * 120 + sw_ - 2, L)], fill=(4, 4, 7, 255))
            d.ellipse((hx - 150, hy - 120, hx + 150, hy + 150), fill=(4, 4, 7, 255))
        shapes(img, head)
        add_layer(img, lambda d: d.arc((hx - 150, hy - 120, hx + 150, hy + 150), 300, 60, fill=(120, 145, 220), width=6), 0.6 * hd, blur=3)
        eyes(img, hx, hy + 10, 150, P.get("eyes", 0) * hd, grin=P.get("grin", 0))
    # the bed underside on top: frame rail, slats, sagging springs
    def bedunder(d):
        d.rectangle((0, 0, CW, GT), fill=(9, 9, 13, 255))
        for i in range(9):
            y = 40 + i * 58; sag = 30
            d.line((0, y, CW, y), fill=(16, 15, 20, 255), width=16)
        for x in range(0, CW, 70):
            for y in range(70, GT - 60, 58):
                d.arc((x, y, x + 60, y + 36), 0, 180, fill=(22, 22, 28, 255), width=2)
        d.rectangle((0, GT - 46, CW, GT), fill=(13, 12, 16, 255))          # side rail
    shapes(img, bedunder)
    add_layer(img, lambda d: d.line((0, GT - 2, CW, GT - 2), fill=(90, 110, 170), width=3), 0.5, blur=2)
    # foreground floor (you): dark and close
    shapes(img, lambda d: d.polygon([(0, 1330), (CW, 1380), (CW, CH), (0, CH)], fill=(5, 5, 7, 255)), blur=6)
    # Jay lying beside you, foreground left, rim lit from the door
    jy = P.get("jay", 0.0)
    if jy > 0:
        jx, jyy, jr = 210, 1270, 160
        def jay(d):
            d.ellipse((jx - jr, jyy - jr * 1.1, jx + jr, jyy + jr * 1.1), fill=(6, 6, 9, 255))
            for i, (ox, oy, rr) in enumerate(((-110, -150, 70), (-40, -185, 80), (40, -180, 75), (110, -140, 65), (-150, -60, 60))):
                d.ellipse((jx + ox - rr, jyy + oy - rr * 0.8, jx + ox + rr, jyy + oy + rr * 0.8), fill=(6, 6, 9, 255))     # messy hair, soft lumps
            d.polygon([(jx - jr, jyy + jr * 0.7), (jx + jr * 1.2, jyy + jr * 0.6), (jx + jr * 2.2, CH), (jx - jr * 1.4, CH)], fill=(6, 6, 9, 255))
            if P.get("shush", 0) > 0:
                sh = P["shush"]
                d.rounded_rectangle((jx + 14, jyy + 70 - 110 * sh, jx + 46, jyy + 260), 14, fill=(8, 8, 11, 255))
        add_layer(img, lambda d: d.arc((jx - jr - 40, jyy - jr * 1.1 - 60, jx + jr, jyy + jr * 1.1), 200, 280, fill=(255, 170, 100), width=4), 0.5 * jy, blur=4)
        je = P.get("jay_eyes", 0.0)
        if je > 0:
            for s_ in (-1, 1):
                ex, ey = jx + s_ * 55 + 18, jyy - 4 + s_ * 6
                shapes(img, lambda d, ex=ex, ey=ey: (d.ellipse((ex - 22, ey - 11, ex + 22, ey + 11), fill=(150, 146, 140, 255)), d.ellipse((ex - 8, ey - 8, ex + 8, ey + 8), fill=(10, 8, 8, 255))), je * jy)
                glow(img, ex - 6, ey - 6, 4, (255, 255, 255), 1.2 * je * jy)
    hand = P.get("hand", 0.0)
    if hand > 0:
        def hnd(d):
            x0 = -220 + 560 * eio_(hand)
            d.polygon([(-60, 1330), (x0, 1235), (x0 + 30, 1290), (-60, 1420)], fill=(7, 7, 10, 255))
            for k in range(4): d.rounded_rectangle((x0 - 14 + k * 30, 1200 + k * 6, x0 + 12 + k * 30, 1320), 12, fill=(7, 7, 10, 255))
        glow(img, 300, 1280, 200, (255, 170, 100), 0.18 * hand, sy=0.5)
        shapes(img, hnd)
        add_layer(img, lambda d: (d.line((-60, 1328, -220 + 560 * eio_(hand), 1233), fill=(255, 175, 110), width=5),
                                  [d.line((-234 + 560 * eio_(hand) + k * 30, 1202 + k * 6, -234 + 560 * eio_(hand) + k * 30, 1300), fill=(255, 175, 110), width=3) for k in range(4)]), 0.6 * hand, blur=2)
    fog(img, t, 0.05)
    return img

def sc_walkie(P, t):
    """Close-up on your nightstand at night: a kid's walkie-talkie stands upright, moonlit window behind (soft), your little
    brother asleep on the pillow in the near foreground. One motivated source: the moon (cold rim light); the walkie adds a
    small LCD glow and an LED. Params: rx 0..1 (receiving: LED red + pulsing, LCD flickers, grille glows faintly), kid 0..1
    (brother's head on the pillow, bottom-left), kid_eyes 0..1 (his eyes open, looking at you), hand 0..1 (your hand reaching
    in from the right toward the talk button), wide 0..1 (pulls the walkie smaller / further back), lamp (warm nightlight)."""
    img = canvas((12, 16, 32), (5, 6, 11))
    wide = P.get("wide", 0.0); rx = P.get("rx", 0.0)
    # soft moonlit window, out of focus behind
    win = canvas((22, 32, 66), (34, 48, 88))[200:900, 520:860]
    img[200:900, 520:860] = img[200:900, 520:860] * 0.3 + win * 0.7
    glow(img, 760, 330, 60, (230, 235, 255), 1.0); glow(img, 760, 330, 260, (110, 140, 220), 0.35)
    shapes(img, lambda d: (d.rectangle((686, 200, 700, 900), fill=(8, 9, 14, 255)), d.rectangle((520, 540, 860, 556), fill=(8, 9, 14, 255))), blur=6)
    shaft(img, 520, 860, 900, 260, 900, s=0.10)
    # nightstand top (lit edge) and front
    ty = 1080 - 60 * wide
    shapes(img, lambda d: (d.polygon([(0, ty), (CW, ty - 30), (CW, CH), (0, CH)], fill=(14, 11, 12, 255)),))
    add_layer(img, lambda d: d.line((0, ty, CW, ty - 30), fill=(120, 140, 200), width=4), 0.5, blur=2)
    if P.get("lamp", 0): glow(img, 140, ty - 40, 70, (255, 170, 90), 0.8 * P["lamp"])
    # the walkie (breathes very slightly with the handheld camera, sways on rx)
    sc = 1.0 - 0.35 * wide; cx = 520 + math.sin(t * 0.8) * 3; by = ty - 18
    bw, bh = 210 * sc, 430 * sc; x0, x1, y0 = cx - bw / 2, cx + bw / 2, by - bh
    def body(d):
        d.line((x0 + bw * 0.22, y0 + 10, x0 + bw * 0.22 - 6, y0 - 230 * sc), fill=(10, 10, 12, 255), width=int(16 * sc))    # antenna
        d.rounded_rectangle((x0, y0, x1, by), int(34 * sc), fill=(26, 24, 28, 255))
        d.rounded_rectangle((x0 + 18 * sc, y0 + 40 * sc, x1 - 18 * sc, y0 + 120 * sc), int(10 * sc), fill=(8, 10, 8, 255))   # LCD
        for i in range(7):                                                                                                  # grille
            yy = y0 + (160 + i * 30) * sc
            d.rounded_rectangle((x0 + 34 * sc, yy, x1 - 34 * sc, yy + 12 * sc), int(6 * sc), fill=(6, 6, 8, 255))
        d.rounded_rectangle((x0 - 14 * sc, y0 + 150 * sc, x0 + 4 * sc, y0 + 270 * sc), int(6 * sc), fill=(36, 32, 36, 255))   # talk button
        d.ellipse((x1 - 60 * sc, y0 - 34 * sc, x1 - 16 * sc, y0 + 4 * sc), fill=(18, 18, 20, 255))                            # knob
    shapes(img, body)
    add_layer(img, lambda d: d.rounded_rectangle((x1 - 14 * sc, y0 + 30, x1, by - 30), int(8 * sc), fill=(110, 130, 200)), 0.45, blur=5)  # moon rim
    pulse = 0.5 + 0.5 * math.sin(t * 18) * math.sin(t * 7.3)
    lcd = (255, 170, 60)
    lk = 0.55 + rx * (0.45 * pulse)
    add_layer(img, lambda d: d.rounded_rectangle((x0 + 22 * sc, y0 + 44 * sc, x1 - 22 * sc, y0 + 116 * sc), int(8 * sc), fill=lcd), 0.35 * lk, blur=2)
    add_layer(img, lambda d: [d.rectangle((x0 + (40 + j * 26) * sc, y0 + (64 + (6 if (j + int(t * 9 * rx)) % 3 == 0 else 0)) * sc,
                                           x0 + (54 + j * 26) * sc, y0 + 98 * sc), fill=(255, 210, 120)) for j in range(int(1 + 4 * (0.3 + 0.7 * rx * pulse)))], 0.55 * lk, blur=1)
    glow(img, cx, y0 + 80 * sc, 120 * sc, lcd, 0.18 * lk)
    led = (255, 40, 30) if rx > 0.05 else (60, 255, 120)
    glow(img, x1 - 38 * sc, y0 - 14 * sc, 7 * sc, led, 2.0 * (0.4 + 0.6 * (pulse if rx > 0.05 else 1)))
    glow(img, x1 - 38 * sc, y0 - 14 * sc, 50 * sc, led, 0.25 * (0.3 + 0.7 * rx * pulse))
    if rx > 0: glow(img, cx, y0 + 250 * sc, 110 * sc, (255, 80, 60), 0.10 * rx * pulse)
    # your hand reaching for the talk button from the right edge
    hk = P.get("hand", 0.0)
    if hk > 0:
        hx = CW + 40 - (CW + 40 - x1 - 30) * eio_(hk); hy = y0 + 230 * sc
        shapes(img, lambda d: (d.polygon([(CW + 60, hy + 90), (hx + 60, hy + 40), (hx + 20, hy - 30), (CW + 60, hy - 80)], fill=(8, 7, 8, 255)),
                               d.rounded_rectangle((hx - 10, hy - 22, hx + 70, hy + 6), 12, fill=(8, 7, 8, 255))), blur=1.5)
        add_layer(img, lambda d: d.line((hx - 6, hy - 20, CW, hy - 70), fill=(110, 130, 200), width=4), 0.35 * hk, blur=3)
    # brother asleep in the foreground (out of focus, big, moon rim on hair)
    k = P.get("kid", 0.0)
    if k > 0:
        br = math.sin(t * 1.6) * 6 * (1 - P.get("kid_eyes", 0.0))          # slow sleeping breath lifts the blanket
        def kid(d):
            d.ellipse((-180, 1230, 560, 1700), fill=(20, 23, 36, 255))              # pillow
            d.ellipse((60, 1060, 380, 1380), fill=(9, 8, 11, 255))                  # head
            for i, (hx_, hy_, r_) in enumerate(((110, 1080, 60), (190, 1055, 70), (280, 1068, 62), (340, 1110, 48))):
                d.ellipse((hx_ - r_, hy_ - r_ * 0.8, hx_ + r_, hy_ + r_ * 0.8), fill=(9, 8, 11, 255))   # messy hair
            d.rounded_rectangle((-220, 1360 - br, 780, 1700), 140, fill=(16, 19, 32, 255))  # blanket edge
        shapes(img, kid, alpha=k, blur=4)
        add_layer(img, lambda d: d.arc((40, 995, 400, 1390), 225, 335, fill=(140, 160, 230), width=14), 0.8 * k, blur=5)   # moon rim
        glow(img, 330, 1230, 90, (255, 160, 70), 0.16 * k * (0.6 + 0.4 * rx))                                                # walkie LCD on his cheek
        add_layer(img, lambda d: d.arc((-220, 1360 - br, 780, 1500), 200, 300, fill=(110, 130, 200), width=6), 0.45 * k, blur=4)
        ke = P.get("kid_eyes", 0.0)
        if ke > 0:
            for ex in (170, 270):
                glow(img, ex, 1225, 8, (240, 240, 250), 1.8 * ke); glow(img, ex, 1225, 34, (150, 170, 230), 0.22 * ke)
        else:
            add_layer(img, lambda d: [d.arc((ex - 22, 1205, ex + 22, 1235), 20, 160, fill=(90, 100, 140), width=4) for ex in (170, 270)], 0.5 * k, blur=1)  # closed eyes
    particles(img, t, "dust", 40, (0, 300, CW, 1300), seed=5, col=(180, 190, 240), s=0.35)
    fog(img, t, 0.04)
    return img

# ------------------------------------------------------------------ night sky + meteors (2026-12-11, Reel 21 Meteor Showers)
_MW = None
def _milkyway():
    """Cached Milky Way texture: a diagonal band of layered noise with dark dust lanes (computed once)."""
    global _MW
    if _MW is None:
        rng = np.random.default_rng(21)
        n = sum(cv2.resize(rng.random((max(2, CH // q), max(2, CW // q)), dtype=np.float32), (CW, CH), interpolation=cv2.INTER_CUBIC) / (i + 1)
                for i, q in enumerate((300, 90, 30, 10)))
        n = (n - n.min()) / (n.max() - n.min())
        yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)
        dist = ((yy - 0.95 * xx - 60) / 1.38)                       # distance from the band axis (bottom-left to top-right)
        band = np.exp(-(dist / 230) ** 2)
        lanes = np.clip(1 - 0.75 * np.exp(-((dist + 40 + 90 * (n - 0.5)) / 60) ** 2), 0, 1)
        lanes = cv2.GaussianBlur(lanes.astype(np.float32), (0, 0), 6)
        _MW = (band * (0.35 + 0.9 * n) * lanes).astype(np.float32)
    return _MW

_MET = None
def _meteor_list():
    """400 meteors over 200 s with fixed random starts, so showers stay continuous across cuts. (ts, dur, angle, d0, L, hash, width)"""
    global _MET
    if _MET is None:
        r = np.random.default_rng(1213)
        _MET = [(r.uniform(0, 200), r.uniform(0.45, 0.95), r.uniform(-math.pi, math.pi), r.uniform(30, 260), r.uniform(160, 520), r.random(), r.uniform(1.6, 3.2))
                for _ in range(900)]
    return _MET

def meteor(img, x0, y0, ang, d0, L, u, col, w=2.4, s=1.0):
    """One meteor streak at progress u (0..1): it flies away from its radiant (x0,y0) along ang, fast at first and easing out,
    with a tapered trail and a bright head that flares then burns out (sin envelope). Eased, never constant speed."""
    if not (0 <= u <= 1): return
    e = 1 - (1 - u) ** 2.2; bright = s * math.sin(math.pi * u) ** 0.6
    ca, sa = math.cos(ang), math.sin(ang)
    hx, hy = x0 + ca * (d0 + L * e), y0 + sa * (d0 + L * e)
    tl = L * (0.18 + 0.32 * u)                                     # the trail grows as it burns
    lay = np.zeros((CH, CW), np.float32)
    for k in range(7):
        a0, a1 = k / 7, (k + 1) / 7
        p0 = (int(hx - ca * tl * (1 - a0)), int(hy - sa * tl * (1 - a0))); p1 = (int(hx - ca * tl * (1 - a1)), int(hy - sa * tl * (1 - a1)))
        cv2.line(lay, p0, p1, float(a1 ** 1.6), max(1, int(round(w * (0.4 + 0.6 * a1)))), cv2.LINE_AA)
    lay = cv2.GaussianBlur(lay, (0, 0), 1.1)
    img += lay[..., None] * (np.array(col, np.float32) / 255 * 1.6 * bright)
    glow(img, hx, hy, 3 + w, (255, 255, 255), 1.8 * bright); glow(img, hx, hy, 14 + 4 * w, col, 0.35 * bright)
    return hx, hy, bright

def sc_sky(P, t):
    """Stargazing night (2026-12-11, Reel 21). One motivated source: starlight (+ a thin moon, + meteor flashes on the ground).
    rate 0..1 (meteors per second), rx/ry radiant, col (meteor colour), milky 0..1 (Milky Way band), moon 0..1 (thin crescent, low),
    snow 0..1 (winter ground), trees 0..1 (pine line), people 0..1 (two stargazers on the hill, one pointing), lamp 0..1 (red headlamp),
    fireball (time in seconds inside the shot clock when one huge green fireball crosses, uses P['_tl']), comet 0..1 (Halley-style comet),
    asteroid 0..1 (Phaethon: a lumpy rock baking near the sun, shedding grit), radiant 0..1 (soft marker ring), warm 0..1 (summer night tint), seed."""
    wm = P.get("warm", 0)
    img = canvas(tuple(int(a + (b - a) * wm) for a, b in zip((2, 4, 14), (6, 6, 20))), tuple(int(a + (b - a) * wm) for a, b in zip((22, 30, 58), (40, 30, 60))))
    mw = P.get("milky", 0.6)
    if mw: img += _milkyway()[..., None] * np.array([0.20, 0.20, 0.30], np.float32) * mw
    rng = np.random.default_rng(int(P.get("seed", 7)))
    for i in range(240):
        x, y = rng.uniform(0, CW), rng.uniform(0, 1050); r0 = rng.uniform(0.7, 2.0); tint = rng.choice([0, 1, 2])
        c = ((255, 230, 200), (220, 230, 255), (255, 255, 255))[tint]
        glow(img, x, y, r0, c, rng.uniform(0.35, 1.1) * (0.75 + 0.25 * math.sin(t * rng.uniform(2, 5) + i)))
    mo = P.get("moon", 0)
    if mo:
        glow(img, 760, 900, 22, (255, 240, 210), 1.0 * mo); glow(img, 774, 893, 21, (255, 240, 210), -1.0 * mo)   # crescent: a lit disc with a dark bite
        glow(img, 760, 900, 160, (120, 130, 200), 0.10 * mo)
    rx, ry = P.get("rx", 560), P.get("ry", 300); col = tuple(P.get("col", (210, 230, 255)))
    if P.get("radiant", 0):
        pulse = 0.8 + 0.2 * math.sin(t * 3)
        glow(img, rx, ry, 30, col, 0.25 * P["radiant"] * pulse); glow(img, rx, ry, 70, col, 0.10 * P["radiant"])
    cm = P.get("comet", 0)
    if cm:
        cx, cy = 300 + t * 2, 360
        for k in range(40):   # dust tail fanning away from the (offscreen) sun, ion tail straight and blue
            u = k / 40
            glow(img, cx + 420 * u, cy - 160 * u + 30 * u * u, 10 + 50 * u, (235, 225, 200), 0.16 * cm * (1 - u) ** 1.3)
            glow(img, cx + 460 * u, cy - 230 * u, 5 + 14 * u, (120, 170, 255), 0.12 * cm * (1 - u))
        glow(img, cx, cy, 6, (255, 255, 240), 2.0 * cm); glow(img, cx, cy, 30, (200, 230, 255), 0.5 * cm)
    ast = P.get("asteroid", 0)
    if ast:
        ax, ay, R = 430, 500, 150; rot = t * 0.22
        glow(img, CW + 60, ay - 80, 300, (255, 190, 120), 0.30 * ast)                      # the sun just off frame right: the one light
        rr = lambda a: R * (0.84 + 0.14 * math.sin(3 * a + 1.3) + 0.07 * math.sin(7 * a + 0.4))
        pts = [(ax + rr(a) * math.cos(a + rot), ay + 0.8 * rr(a) * math.sin(a + rot)) for a in np.linspace(0, 2 * math.pi, 64, endpoint=False)]
        mask = Image.new("L", (CW, CH), 0); ImageDraw.Draw(mask).polygon(pts, fill=255)
        m = np.asarray(mask, np.float32) / 255
        dist = cv2.distanceTransform((m > 0.5).astype(np.uint8), cv2.DIST_L2, 5)
        xx = np.arange(CW, dtype=np.float32)[None, :]
        lit = np.clip((xx - ax) / R, -1, 1) * 0.5 + 0.5                                    # lit from the right, terminator across the middle
        rim = np.exp(-dist / 7) * (lit ** 2)
        nz = cv2.resize(np.random.default_rng(17).random((40, 24)).astype(np.float32), (CW, CH), interpolation=cv2.INTER_CUBIC)
        rock = (0.05 + 0.32 * lit ** 2.2 * (0.7 + 0.5 * nz))[..., None] * np.array([1.0, 0.72, 0.52], np.float32) + rim[..., None] * np.array([1.0, 0.75, 0.45], np.float32) * 0.9
        for (cx_, cy_, cr) in ((ax + 40, ay - 30, 22), (ax - 30, ay + 40, 16), (ax + 80, ay + 50, 12)):   # craters: dark bowl, lit far rim
            glow(rock, cx_, cy_, cr, (255, 255, 255), -0.10); glow(rock, cx_ + cr * 0.6, cy_, cr * 0.4, (255, 200, 150), 0.08)
        img[:] = img * (1 - m[..., None] * ast) + rock * m[..., None] * ast
        for i in range(40):   # it cracks in the heat and sheds grit: the trail Earth flies through every December
            u = ((t * 0.16 + i / 40) % 1)
            glow(img, ax - R * 0.6 - u * 430 + math.sin(i * 3.1) * 30 * u, ay + 10 + math.sin(i * 1.7) * 80 * u, 1.3 + 2 * u, (230, 205, 175), 0.8 * ast * (1 - u))
    rate = P.get("rate", 0.4)
    flash = 0.0
    for (ts, du, ang, d0, L, h, w) in _meteor_list():
        if h > rate: continue
        u = (t - ts) / du
        if 0 <= u <= 1:
            r = meteor(img, rx, ry, ang, d0, L, u, col, w)
            if r: flash = max(flash, r[2] * 0.15)
    fb = P.get("fireball")
    if fb is not None:
        u = (P.get("_tl", 0) - fb) / 1.3
        if 0 <= u <= 1:
            r = meteor(img, 120, 120, 0.62, 0, 900, u, (150, 255, 170), w=6, s=1.6)
            flash = max(flash, r[2] * 0.6)
            for k in range(5):   # fragments breaking off behind the head
                if u > 0.55: glow(img, r[0] - 40 * (k + 1) * (u - 0.5), r[1] - 26 * (k + 1) * (u - 0.5), 3, (200, 255, 210), 1.2 * (1 - u))
    HZ = 1150; sn = P.get("snow", 0)
    def land(d):
        far = [(0, CH)] + [(x, HZ - 70 - 50 * math.sin(x * 0.006 + 1) - 20 * math.sin(x * 0.02)) for x in range(0, CW + 30, 30)] + [(CW, CH)]
        d.polygon(far, fill=(14, 16, 28, 255))
        near = [(0, CH)] + [(x, HZ + 60 - 90 * math.exp(-((x - 330) / 300) ** 2) + 8 * math.sin(x * 0.05)) for x in range(0, CW + 20, 20)] + [(CW, CH)]
        lo = tuple(int(a + (b - a) * sn) for a, b in zip((6, 7, 10), (46, 54, 80)))
        d.polygon(near, fill=lo + (255,))
    shapes(img, land, blur=0.8)
    if sn:   # snow crust catches the starlight toward the camera
        img[HZ - 20:] += np.linspace(0, 0.06, CH - HZ + 20, dtype=np.float32)[:, None, None] * sn
    if P.get("trees", 0):
        def trees(d):
            r2 = np.random.default_rng(31)
            for i in range(int(30 * P["trees"])):
                x = r2.uniform(500, CW + 40); h = r2.uniform(90, 260); b = HZ - 40 + r2.uniform(-10, 30) + (x - 500) * 0.05
                for j in range(5):
                    wj = h * (0.24 - 0.04 * j); yj = b - h * (0.15 + 0.18 * j)
                    d.polygon([(x, yj - h * 0.28), (x - wj, yj + h * 0.1), (x + wj, yj + h * 0.1)], fill=(4, 5, 9, 255))
        shapes(img, trees)
    pp = P.get("people", 0)
    if pp:
        def ppl(d):
            person(d, 300, HZ - 26, 240, arms="up", side=1, head_tilt=-0.25, fill=(3, 3, 6, 255))
            person(d, 380, HZ - 24, 190, kind="child", side=-1, head_tilt=-0.3, fill=(3, 3, 6, 255))
        shapes(img, ppl, alpha=pp)
        glow(img, 300, HZ - 26 - 240 * 0.9, 5, (255, 40, 30), 1.4 * P.get("lamp", 0) * pp)    # red astronomer's headlamp
        glow(img, 300, HZ - 26 - 240 * 0.9, 40, (255, 30, 20), 0.15 * P.get("lamp", 0) * pp)
    if flash:   # a bright meteor lights the ground for a moment
        img[HZ - 200:] += flash * np.array([0.10, 0.14, 0.12], np.float32) * np.linspace(0.3, 1, CH - HZ + 200, dtype=np.float32)[:, None, None]
    particles(img, t, "snow" if sn > 0.5 else "dust", 30, (0, 0, CW, CH), seed=9, col=(200, 210, 255), s=0.25)
    fog(img, t, 0.035, (110, 130, 190), speed=8)
    return img

# ------------------------------------------------------------------ video call (2026-12-11, Reel 22 Lullaby)
def _call_screen(P, t, w=520, h=1000):
    """Mom on a video call from a dim hotel room, lit only by her own phone (cool light from below). Behind her, left, a bathroom
    door stands open on black. Params: mom 0..1, sing 0..1 (her mouth moves), door 0..1 (how open), fig 0..1 (something in that
    doorway), mouth 0..1 (it mouths along), lean 0..1 (it comes forward, over her shoulder), feyes 0..1, freeze 0..1 (video stutters)."""
    tt = t if P.get("freeze", 0) < 0.5 else math.floor(t * 3) / 3        # a frozen call holds frames
    im = canvas((34, 26, 22), (14, 11, 10))[:h, :w].copy()
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    # bathroom doorway, upper left: a black slot, door leaf swung in, faint tile edge
    do = P.get("door", 1.0); dx0, dx1, dy0, dy1 = 40, 200, 150, 760
    im[dy0:dy1, dx0:dx1] *= 1 - 0.92 * do
    leaf = int(dx0 + (dx1 - dx0) * (1 - do))
    im[dy0:dy1, leaf:dx1] = np.maximum(im[dy0:dy1, leaf:dx1], 0) * (1 if do < 0.98 else 1)
    im[dy0:dy1, dx1:dx1 + 10] = (0.18, 0.13, 0.10)                                         # door frame catching the phone light
    # headboard + wall lamp (off), out of focus
    im[560:640, 260:w] = (0.10, 0.07, 0.06)
    # something in the doorway
    f = P.get("fig", 0.0); ln = P.get("lean", 0.0)
    if f > 0:
        lay = Image.new("L", (w, h), 0); d = ImageDraw.Draw(lay)
        hx = 120 + 150 * ln; hy = 300 + 80 * ln; hr = 44 + 46 * ln
        d.polygon([(hx - hr * 1.3, h), (hx - hr * 0.9, hy + hr * 1.2), (hx + hr * 0.9, hy + hr * 1.2), (hx + hr * 1.4, h)], fill=255)
        d.ellipse((hx - hr, hy - hr * 1.25, hx + hr, hy + hr * 1.25), fill=255)
        m = cv2.GaussianBlur(np.asarray(lay, np.float32) / 255, (0, 0), 3) * f
        pale = np.array((0.16, 0.15, 0.15), np.float32)
        im = im * (1 - m[..., None]) + pale * m[..., None] * (0.55 + 0.45 * np.clip((yy - hy + hr) / (3 * hr), 0, 1))[..., None] * 0.6
        im[..., :] = im * (1 - 0.0 * m[..., None])
        # face: barely-there features, mouth moving with Mom's
        mo = P.get("mouth", 0.0) * (0.5 + 0.5 * math.sin(tt * 9.0))
        for s_ in (-1, 1):
            g = np.exp(-(((xx - hx - s_ * hr * 0.36) / (hr * 0.16)) ** 2 + ((yy - hy + hr * 0.1) / (hr * 0.12)) ** 2))
            im -= g[..., None] * 0.10 * f
        g = np.exp(-(((xx - hx) / (hr * (0.18 + 0.12 * mo))) ** 2 + ((yy - hy - hr * 0.5) / (hr * (0.05 + 0.22 * mo))) ** 2))
        im -= g[..., None] * 0.16 * f
        fe = P.get("feyes", 0.0)
        if fe > 0:
            for s_ in (-1, 1):
                g = np.exp(-(((xx - hx - s_ * hr * 0.36) / (hr * 0.07)) ** 2 + ((yy - hy + hr * 0.1) / (hr * 0.06)) ** 2))
                im += g[..., None] * np.array((1.0, 0.98, 0.9), np.float32) * 1.6 * fe * f
    # Mom: shoulders + head, lit from below by her phone
    mk = P.get("mom", 1.0)
    if mk > 0:
        mx, my, mr = 330, 600, 120
        lay = Image.new("L", (w, h), 0); d = ImageDraw.Draw(lay)
        d.ellipse((mx - mr * 2.4, my + mr * 1.15, mx + mr * 2.4, my + mr * 4.2), fill=255)        # shoulders
        d.rectangle((mx - mr * 0.36, my + mr * 0.6, mx + mr * 0.36, my + mr * 1.6), fill=255)     # neck
        d.ellipse((mx - mr * 0.82, my - mr * 1.08, mx + mr * 0.82, my + mr * 1.05), fill=255)     # face
        sil = cv2.GaussianBlur(np.asarray(lay, np.float32) / 255, (0, 0), 2.5) * mk
        lit = np.clip(0.95 - np.abs(yy - (my + mr * 0.45)) / (mr * 1.7), 0.06, 0.85)                 # brightest at the chin, falls off both ways
        skin = np.array((0.60, 0.64, 0.76), np.float32) * lit[..., None]
        body = (yy > my + mr * 1.45).astype(np.float32)[..., None]                                 # below the collar: dark sweater
        col = skin * (1 - body) + np.array((0.07, 0.07, 0.10), np.float32) * (0.6 + 0.8 * lit[..., None]) * body
        im = im * (1 - sil[..., None]) + col * sil[..., None] * 0.85
        hair = Image.new("L", (w, h), 0); hd = ImageDraw.Draw(hair)
        hd.ellipse((mx - mr * 1.05, my - mr * 1.35, mx + mr * 1.05, my + mr * 0.2), fill=255)
        hd.ellipse((mx - mr * 0.7, my - mr * 0.75, mx + mr * 0.7, my + mr * 1.05), fill=0)
        hd.ellipse((mx - mr * 1.2, my - mr * 0.6, mx - mr * 0.6, my + mr * 1.9), fill=255)
        hd.ellipse((mx + mr * 0.6, my - mr * 0.6, mx + mr * 1.2, my + mr * 1.9), fill=255)
        hm = cv2.GaussianBlur(np.asarray(hair, np.float32) / 255, (0, 0), 3) * mk
        im = im * (1 - hm[..., None] * 0.92) + np.array((0.05, 0.04, 0.04), np.float32) * hm[..., None] * 0.92
        for s_ in (-1, 1):                                                                         # eye sockets, eyes catching the screen
            g = np.exp(-(((xx - mx - s_ * mr * 0.34) / (mr * 0.17)) ** 2 + ((yy - my + mr * 0.08) / (mr * 0.10)) ** 2))
            im -= g[..., None] * 0.30 * mk
            g = np.exp(-(((xx - mx - s_ * mr * 0.34) / (mr * 0.04)) ** 2 + ((yy - my + mr * 0.08) / (mr * 0.035)) ** 2))
            im += g[..., None] * 0.55 * mk
        tu = P.get("mturn", 0.0)
        if tu > 0:                                                                                 # she turns to look behind her: back of the head
            bm = Image.new("L", (w, h), 0); bd = ImageDraw.Draw(bm)
            bd.ellipse((mx - mr * 0.9 - 30 * tu, my - mr * 1.2, mx + mr * 0.9 - 30 * tu, my + mr * 1.2), fill=255)
            bmm = cv2.GaussianBlur(np.asarray(bm, np.float32) / 255, (0, 0), 4) * tu * mk
            im = im * (1 - bmm[..., None]) + np.array((0.05, 0.045, 0.045), np.float32) * bmm[..., None] * (0.8 + 0.6 * np.clip((yy - my) / (2 * mr), 0, 1))[..., None]
        sg = P.get("sing", 0.0) * (0.45 + 0.55 * abs(math.sin(tt * 4.5))) * (1 - tu)
        g = np.exp(-(((xx - mx) / (mr * (0.20 + 0.06 * sg))) ** 2 + ((yy - my - mr * 0.52) / (mr * (0.035 + 0.11 * sg))) ** 2))
        im -= g[..., None] * 0.45 * mk
        g = np.exp(-(((xx - mx) / (mr * 0.7)) ** 2 + ((yy - my - mr * 0.9) / (mr * 0.5)) ** 2))   # under-light bloom on chin
        im += g[..., None] * np.array((0.10, 0.12, 0.16), np.float32) * mk
    # video-call look: soft, slightly blocky, noisy, cool
    small = cv2.resize(np.clip(im, 0, 1), (w // 5, h // 5), interpolation=cv2.INTER_AREA)
    im = cv2.resize(small, (w, h), interpolation=cv2.INTER_CUBIC)
    rng = np.random.default_rng(int(tt * 24) % 997)
    im += rng.normal(0, 0.018, im.shape).astype(np.float32)
    if P.get("freeze", 0) > 0.5 and (t * 5) % 1 < 0.2:
        sh = int(rng.integers(-24, 24)); im[h // 3: h // 2] = np.roll(im[h // 3: h // 2], sh, axis=1)
    return np.clip(im, 0, 1)

def _self_view(P, t, w, h):
    """Your own front-camera picture on the call (2026-12-11, Reel 27 Lullaby Part 2). One source: your phone screen, a cool light
    from below on your face. Behind you, your bedroom wall and the door you closed. Params: pdoor 0..1 (door open on a black hall),
    pfig 0..1 (something pale standing in it), plean 0..1 (it bends down beside your ear), peyes 0..1, pmouth 0..1 (its mouth opens
    and stays open, waiting), you 0..1. Same soft, noisy video-call look as Mom's picture."""
    W, H = 280, 440                                        # drawn at a fixed size, resized to the pip box
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    im = np.zeros((H, W, 3), np.float32) + np.array((0.045, 0.05, 0.08), np.float32)
    im *= (0.55 + 0.6 * np.clip(1 - yy / H, 0, 1))[..., None] ** 0.3
    # the door, upper right of the picture: frame catching screen light, a black gap growing as it swings
    do = P.get("pdoor", 0.0); dx0, dx1, dy0, dy1 = 168, 262, 36, 330
    im[dy0:dy1, dx0 - 6:dx0] = (0.10, 0.11, 0.16); im[dy0 - 6:dy0, dx0 - 6:dx1 + 6] = (0.10, 0.11, 0.16)
    gap = int((dx1 - dx0) * do)
    if gap > 0: im[dy0:dy1, dx0:dx0 + gap] = (0.008, 0.008, 0.012)
    im[dy0:dy1, dx0 + gap:dx1] = (0.07, 0.075, 0.10)            # the door leaf
    # something in the doorway
    f = P.get("pfig", 0.0); ln = P.get("plean", 0.0)
    if f > 0:
        hx = dx0 + 44 - 70 * ln; hy = 110 + 70 * ln; hr = 24 + 16 * ln
        lay = Image.new("L", (W, H), 0); d = ImageDraw.Draw(lay)
        sy_ = hy + hr * 1.55                                                # neck, sloped shoulders, narrow waist, long arms
        d.polygon([(hx - hr * 0.3, hy + hr), (hx + hr * 0.3, hy + hr), (hx + hr * 0.35, sy_ - hr * 0.2), (hx + hr * 1.7, sy_ + hr * 0.25),
                   (hx + hr * 1.15, H), (hx - hr * 1.15, H), (hx - hr * 1.7, sy_ + hr * 0.25), (hx - hr * 0.35, sy_ - hr * 0.2)], fill=255)
        for s_ in (-1, 1):
            d.polygon([(hx + s_ * hr * 1.5, sy_ + hr * 0.2), (hx + s_ * hr * 1.85, sy_ + hr * 0.4), (hx + s_ * hr * 1.75, sy_ + hr * 4.6),
                       (hx + s_ * hr * 1.45, sy_ + hr * 4.7)], fill=255)
        d.ellipse((hx - hr, hy - hr * 1.3, hx + hr, hy + hr * 1.3), fill=255)
        if ln < 0.3:                                                        # still inside the doorway: only what the gap shows
            d.rectangle((0, 0, dx0 - 2, H), fill=0); d.rectangle((dx0 + gap + 1, 0, W, dy1), fill=0)
        m = cv2.GaussianBlur(np.asarray(lay, np.float32) / 255, (0, 0), 2) * f
        shade = 0.55 + 0.45 * np.clip(1 - (yy - hy) / (4 * hr), 0, 1)
        im = im * (1 - m[..., None]) + np.array((0.30, 0.30, 0.31), np.float32) * (shade * m)[..., None]
        for s_ in (-1, 1):                                                  # sockets
            g = np.exp(-(((xx - hx - s_ * hr * 0.36) / (hr * 0.18)) ** 2 + ((yy - hy + hr * 0.1) / (hr * 0.14)) ** 2))
            im -= g[..., None] * 0.22 * f
        mo = P.get("pmouth", 0.0)
        g = np.exp(-(((xx - hx) / (hr * (0.16 + 0.10 * mo))) ** 2 + ((yy - hy - hr * 0.55) / (hr * (0.05 + 0.30 * mo))) ** 2))
        im -= g[..., None] * 0.30 * f
        fe = P.get("peyes", 0.0)
        if fe > 0:
            for s_ in (-1, 1):
                g = np.exp(-(((xx - hx - s_ * hr * 0.36) / (hr * 0.11)) ** 2 + ((yy - hy + hr * 0.1) / (hr * 0.095)) ** 2))
                im += g[..., None] * np.array((1.0, 0.97, 0.88), np.float32) * 2.2 * fe * f
    # you: head + shoulders, low in the frame, lit from below by this screen
    yk = P.get("you", 1.0)
    if yk > 0:
        mx, my, mr = 112, 300, 62
        lay = Image.new("L", (W, H), 0); d = ImageDraw.Draw(lay)
        d.ellipse((mx - mr * 2.2, my + mr * 1.1, mx + mr * 2.2, my + mr * 4), fill=255)
        d.rectangle((mx - mr * 0.34, my + mr * 0.6, mx + mr * 0.34, my + mr * 1.5), fill=255)
        d.ellipse((mx - mr * 0.8, my - mr * 1.05, mx + mr * 0.8, my + mr * 1.0), fill=255)
        sil = cv2.GaussianBlur(np.asarray(lay, np.float32) / 255, (0, 0), 1.6) * yk
        lit = np.clip(0.9 - np.abs(yy - (my + mr * 0.5)) / (mr * 1.6), 0.05, 0.8)
        col = np.array((0.42, 0.48, 0.66), np.float32) * lit[..., None]
        col = np.where((yy > my + mr * 1.4)[..., None], np.array((0.05, 0.05, 0.08), np.float32), col)
        im = im * (1 - sil[..., None]) + col * sil[..., None]
        hair = Image.new("L", (W, H), 0); hd = ImageDraw.Draw(hair)
        hd.ellipse((mx - mr * 0.95, my - mr * 1.25, mx + mr * 0.95, my + mr * 0.1), fill=255)
        hd.ellipse((mx - mr * 0.68, my - mr * 0.7, mx + mr * 0.68, my + mr * 1.0), fill=0)
        hm = cv2.GaussianBlur(np.asarray(hair, np.float32) / 255, (0, 0), 2) * yk
        im = im * (1 - hm[..., None] * 0.9) + 0.03 * hm[..., None]
        for s_ in (-1, 1):
            g = np.exp(-(((xx - mx - s_ * mr * 0.33) / (mr * 0.16)) ** 2 + ((yy - my + mr * 0.05) / (mr * 0.10)) ** 2))
            im -= g[..., None] * 0.22 * yk
            g = np.exp(-(((xx - mx - s_ * mr * 0.33) / (mr * 0.045)) ** 2 + ((yy - my + mr * 0.05) / (mr * 0.04)) ** 2))
            im += g[..., None] * 0.5 * yk
    # video-call look
    small = cv2.resize(np.clip(im, 0, 1), (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    im = cv2.resize(small, (W, H), interpolation=cv2.INTER_CUBIC)
    rng = np.random.default_rng(int(t * 24) % 991 + 7)
    im += rng.normal(0, 0.016, im.shape).astype(np.float32)
    return np.clip(cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA), 0, 1)

# videocall static layers (2026-12-11 16:40 UTC): the phone body, rim, buttons, hands and blanket never change shape, they only
# follow the hand sway (whole pixels, which is all PIL draws anyway). Drawn once at zero sway, then shifted (0.47 -> 0.30 s/frame).
def _vc_layer(fn, blur=0):
    lay = Image.new("RGBA", (CW, CH), (0, 0, 0, 0)); fn(ImageDraw.Draw(lay))
    a = np.asarray(lay, np.float32) / 255
    if blur: a = cv2.GaussianBlur(a, (0, 0), blur)
    m = np.ascontiguousarray(a[..., 3:4]); return (m, np.ascontiguousarray(a[..., :3] * m))

def _vc_add(fn, s, blur=0):
    lay = Image.new("RGB", (CW, CH), (0, 0, 0)); fn(ImageDraw.Draw(lay))
    a = np.asarray(lay, np.float32) / 255
    if blur: a = cv2.GaussianBlur(a, (0, 0), blur)
    return a * s

def _vc_shift(a, dx, dy, rep=False):
    if dx == 0 and dy == 0: return a
    M = np.float32([[1, 0, dx], [0, 1, dy]])
    out = cv2.warpAffine(a, M, (CW, CH), flags=cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE if rep else cv2.BORDER_CONSTANT)
    return out.reshape(a.shape)

def _vc_over(img, L, dx, dy, rep=False):
    m, cm = L; m = _vc_shift(m, dx, dy, rep); cm = _vc_shift(cm, dx, dy, rep)
    img *= (1 - m); img += cm

@lru_cache(maxsize=1)
def _vc_static():
    x0, y0, x1, y1 = 170, 190, 730, 1370; by = y1 - 110
    V = {"bg": canvas((6, 7, 12), (3, 3, 5))}
    V["body"] = _vc_layer(lambda d: d.rounded_rectangle((x0, y0, x1, y1), 70, fill=(14, 14, 17, 255)))
    V["outline"] = _vc_add(lambda d: d.rounded_rectangle((x0, y0, x1, y1), 70, outline=(70, 80, 110), width=3), 0.5, blur=2)
    def btns(d):
        for cx, col in ((x0 + 150, (40, 42, 50, 220)), ((x0 + x1) / 2, (150, 30, 34, 235)), (x1 - 150, (40, 42, 50, 220))):
            d.ellipse((cx - 36, by - 36, cx + 36, by + 36), fill=col)
        d.rounded_rectangle(((x0 + x1) / 2 - 18, by - 5, (x0 + x1) / 2 + 18, by + 7), 6, fill=(230, 230, 235, 255))
    V["btns"] = _vc_layer(btns)
    def hands(d):
        d.polygon([(0, CH), (0, 1180), (x0 - 10, y1 - 260), (x0 + 60, y1 - 200), (x0 + 90, y1 + 40), (300, CH)], fill=(10, 9, 11, 255))
        d.polygon([(CW, CH), (CW, 1180), (x1 + 10, y1 - 260), (x1 - 60, y1 - 200), (x1 - 90, y1 + 40), (600, CH)], fill=(10, 9, 11, 255))
        d.ellipse((x0 + 20, y1 - 250, x0 + 110, y1 - 160), fill=(10, 9, 11, 255)); d.ellipse((x1 - 110, y1 - 250, x1 - 20, y1 - 160), fill=(10, 9, 11, 255))
    V["hands"] = _vc_layer(hands, blur=2.5)
    V["rims"] = _vc_add(lambda d: (d.arc((x0 + 20, y1 - 250, x0 + 110, y1 - 160), 180, 320, fill=(100, 120, 190), width=5),
                                   d.arc((x1 - 110, y1 - 250, x1 - 20, y1 - 160), 220, 360, fill=(100, 120, 190), width=5)), 0.6, blur=3)
    V["blanket"] = _vc_layer(lambda d: d.polygon([(0, 1480), (CW, 1440), (CW, CH), (0, CH)], fill=(12, 14, 24, 255)), blur=8)
    return V

def sc_videocall(P, t):
    """Your phone at night, held in both hands, on a video call with Mom (2026-12-11, Reel 22 Lullaby). One motivated source:
    the phone screen (cool light on your thumbs and the blanket). Screen params as _call_screen, plus clock (call timer start,
    seconds), notes 0..1 (faint music notes drift off the screen while she sings), pip 0..1 (your own little self-view)."""
    sway = math.sin(t * 0.9) * 4; bob = math.sin(t * 1.3) * 3
    x0, y0, x1, y1 = 170 + sway, 190 + bob, 730 + sway, 1370 + bob
    V = _vc_static(); dx, dy = int(round(sway)), int(round(bob))
    img = V["bg"].copy()
    _vc_over(img, V["body"], dx, dy); img += _vc_shift(V["outline"], dx, dy)          # phone body + rim (cached, shifted)
    scr = _call_screen(P, t)
    sx, sy = int(x0 + 20), int(y0 + 90)
    sh_, sw_ = min(scr.shape[0], CH - sy), min(scr.shape[1], CW - sx)
    img[sy:sy + sh_, sx:sx + sw_] = scr[:sh_, :sw_]
    ek = P.get("ended", 0.0)
    if ek > 0:   # call dropped (2026-12-12, Lullaby P3): the screen dies to black glass that reflects you + what's behind you
        rf = _self_view(dict(P, you=1.0), t, 520, 820)
        rf = cv2.GaussianBlur(rf, (0, 0), 2.2) * 0.42 + 0.012           # a reflection is dim and soft, never a picture
        yy_, xx_ = np.mgrid[0:sh_, 0:sw_].astype(np.float32)
        black = np.zeros((sh_, sw_, 3), np.float32) + 0.012
        r0 = 120; black[r0:r0 + min(820, sh_ - r0)] += rf[:min(820, sh_ - r0), :sw_]
        sheen = np.exp(-(((xx_ - yy_ * 0.55 - 40 - 30 * math.sin(t * 0.7)) / 70) ** 2))[..., None] * 0.035   # glass sheen
        black += sheen
        img[sy:sy + sh_, sx:sx + sw_] = img[sy:sy + sh_, sx:sx + sw_] * (1 - ek) + black * ek
    # call UI: name + timer on top, self-view, buttons
    from PIL import ImageFont
    try: f1 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 34); f2 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 24)
    except Exception: f1 = f2 = None
    sec = int(P.get("clock", 64) + t)
    def ui(d):
        d.text(((x0 + x1) / 2, y0 + 128), P.get("name", "Mom"), fill=(245, 245, 250), font=f1, anchor="mm")
        if ek >= 0.5:
            d.text(((x0 + x1) / 2, y0 + 168), "Call ended", fill=(235, 90, 90), font=f2, anchor="mm"); return
        d.text(((x0 + x1) / 2, y0 + 168), "%d:%02d" % (sec // 60, sec % 60), fill=(215, 220, 230), font=f2, anchor="mm")
        by = y1 - 120
        d.text(((x0 + x1) / 2, y0 + 128), P.get("name", "Mom"), fill=(245, 245, 250), font=f1, anchor="mm")
    add_layer(img, ui, 0.95)
    _vc_over(img, V["btns"], dx, dy)
    pk = P.get("pip", 1.0) * (1 - ek)
    if pk > 0 and P.get("psz", 1.0) <= 1.0 and not any(P.get(k, 0) for k in ("pdoor", "pfig")):   # plain self-view (Part 1)
        px0, py0 = int(x1 - 175), int(y0 + 230)
        img[py0:py0 + 220, px0:px0 + 140] = img[py0:py0 + 220, px0:px0 + 140] * (1 - pk) + np.array((0.05, 0.06, 0.10), np.float32) * pk
        glow(img, px0 + 70, py0 + 120, 40, (120, 140, 200), 0.5 * pk, sy=1.25)
        add_layer(img, lambda d: d.rounded_rectangle((px0, py0, px0 + 140, py0 + 220), 16, outline=(200, 205, 220), width=2), 0.6 * pk)
    elif pk > 0:   # Part 2: a real self-view (your face + your bedroom door behind you); psz grows it toward the screen centre
        s = P.get("psz", 1.0)
        pw, ph = int(140 * s), int(220 * s)
        px1 = int(x1 - 35 - (s - 1) * 70); py0 = int(y0 + 215)
        px0 = max(int(x0 + 24), px1 - pw); pw = px1 - px0
        sv = _self_view(P, t, pw, ph)
        ph2 = min(ph, CH - py0)
        img[py0:py0 + ph2, px0:px0 + pw] = img[py0:py0 + ph2, px0:px0 + pw] * (1 - pk) + sv[:ph2] * pk
        add_layer(img, lambda d: d.rounded_rectangle((px0, py0, px0 + pw, py0 + ph), int(16 * s), outline=(200, 205, 220), width=max(2, int(2 * s))), 0.7 * pk)
    # music notes drifting off the screen while she sings
    nk = P.get("notes", 0.0)
    if nk > 0:
        for i in range(4):
            ph = (t * 0.35 + i / 4) % 1
            nx = x1 - 40 + ph * 120 + math.sin(t * 2 + i) * 18; ny = y0 + 600 - ph * 420
            a = math.sin(math.pi * ph) * nk
            add_layer(img, lambda d, nx=nx, ny=ny: (d.ellipse((nx - 12, ny + 8, nx + 6, ny + 22), fill=(200, 210, 255)), d.line((nx + 4, ny + 14, nx + 4, ny - 26), fill=(200, 210, 255), width=4),
                                                      d.line((nx + 4, ny - 26, nx + 22, ny - 16), fill=(200, 210, 255), width=4)), 0.5 * a, blur=1.5)
    # screen light spills onto your thumbs, the blanket and the air
    glow(img, (x0 + x1) / 2, (y0 + y1) / 2, 520, (110, 130, 200), 0.22)
    glow(img, (x0 + x1) / 2, y1 + 120, 300, (120, 140, 210), 0.18, sy=0.4)
    _vc_over(img, V["hands"], dx, dy, rep=True); img += _vc_shift(V["rims"], dx, dy)  # your hands + screen-lit thumbs
    _vc_over(img, V["blanket"], 0, 0)                                                     # blanket edge (static)
    particles(img, t, "dust", 30, (0, 0, CW, CH), seed=22, col=(150, 170, 230), s=0.3)
    fog(img, t, 0.03)
    return img

# ------------------------------------------------------------------ gamer's room + live search bar (2026-12-11, Reel 23 Most Searched Games)
def _search_screen(P, t, w=600, h=380):
    """A dark-mode search page drawn on the monitor: a search bar where the query types itself (P q, typing starts at
    _tl 0.15, ~16 chars/s, blinking caret), result lines that fade in under it, and a trend chart whose line climbs (P chart 0..1)
    in the accent colour (P hue). P rank (1..5) adds a big faint rank number in the corner. Generic UI, no real logo."""
    from PIL import ImageFont
    hue = tuple(int(c) for c in P.get("hue", (120, 170, 255)))
    im = Image.new("RGB", (w, h), (14, 15, 20)); d = ImageDraw.Draw(im)
    try:
        fb = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 30); fr = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
    except Exception: fb = fr = None
    q = str(P.get("q", "")); tl = P.get("_tl", t)
    n = len(q) if P.get("typed", 0) >= 1 else int(max(0, min(len(q), (tl - 0.15) * 16)))
    d.rounded_rectangle((30, 30, w - 30, 92), 31, fill=(34, 36, 46), outline=hue, width=3)
    d.ellipse((52, 48, 74, 70), outline=(200, 205, 220), width=3); d.line((71, 67, 80, 76), fill=(200, 205, 220), width=3)   # magnifier
    shown = q[:n]
    if fb:   # shrink the font to fit the whole query instead of scrolling it off the left edge
        sz = 30
        while sz > 16 and ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", sz).getlength(q) > w - 150: sz -= 2
        fb = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", sz)
    d.text((96, 61), shown, font=fb, fill=(240, 242, 248), anchor="lm")
    if (t * 2.2) % 1 < 0.55:
        cx = 98 + (fb.getlength(shown) if fb else 10 * len(shown)); d.line((cx, 44, cx, 78), fill=(240, 242, 248), width=3)
    done = n >= len(q)
    if done:
        a = min(1.0, max(0.0, (tl - 0.15 - len(q) / 16) * 2.5)) if P.get("typed", 0) < 1 else 1.0
        for i, ww in enumerate((0.62, 0.48, 0.55)):
            c = tuple(int(36 + 30 * a) for _ in range(3))
            d.rounded_rectangle((40, 120 + i * 34, 40 + (w - 80) * ww, 136 + i * 34), 8, fill=c)
    ch = P.get("chart", 0.0)
    if ch > 0:
        x0, y0, x1, y1 = 40, 240, w - 40, h - 26
        d.line((x0, y1, x1, y1), fill=(60, 64, 78), width=2)
        pts = []
        for i in range(41):
            u = i / 40
            if u > ch: break
            v = 0.12 + 0.55 * u ** 2.2 + 0.05 * math.sin(i * 1.7) + 0.06 * math.sin(i * 0.6 + 1)
            pts.append((x0 + (x1 - x0) * u, y1 - (y1 - y0) * min(1, v + (0.3 * u ** 6))))
        if len(pts) > 1:
            d.polygon(pts + [(pts[-1][0], y1), (pts[0][0], y1)], fill=tuple(int(c * 0.25) for c in hue))
            d.line(pts, fill=hue, width=5, joint="curve")
            d.ellipse((pts[-1][0] - 8, pts[-1][1] - 8, pts[-1][0] + 8, pts[-1][1] + 8), fill=(255, 255, 255))
    a = np.asarray(im, np.float32) / 255
    a = a * (0.92 + 0.08 * np.sin(np.arange(h)[:, None, None] * 2.2))          # fine scanline texture
    return a

def sc_gamer(P, t):
    """A teen's gaming setup at night, seen over their shoulder (2026-12-11, Reel 23). One motivated source: the monitor (its
    accent hue P hue spills on the desk, the wall and the rim of the player's head + headset). The screen runs _search_screen
    (q, typed, chart, hue). Params: kid 0..1 (player silhouette in the chair, foreground), wide 0..1 (pulls back to show the
    shelf + window blinds), leds 0..1 (RGB strip under the desk edge, slowly cycling), mug (steam rising), burst 0..1 (gold
    confetti + light pulse for a number 1 reveal), lean 0..1 (the player leans in toward the screen)."""
    hue = tuple(int(c) for c in P.get("hue", (120, 170, 255)))
    img = canvas((10, 11, 18), (5, 5, 8))
    wide = P.get("wide", 0.0)
    # back wall: shelf with game-box silhouettes, a poster frame, closed blinds with a thin cold line of street light
    def wall(d):
        d.rectangle((40, 260, 330, 272), fill=(16, 16, 22, 255))
        for i, (bw, bh) in enumerate(((34, 120), (30, 110), (36, 126), (28, 104), (40, 118), (30, 112))):
            x = 52 + sum(b[0] + 6 for b in ((34, 120), (30, 110), (36, 126), (28, 104), (40, 118), (30, 112))[:i])
            d.rectangle((x, 260 - bh, x + bw, 260), fill=(13, 13, 19, 255))
        d.rectangle((600, 150, 840, 470), fill=(12, 12, 18, 255))
    shapes(img, wall, blur=3)
    for i in range(9):
        add_layer(img, lambda d, i=i: d.line((610, 165 + i * 34, 830, 165 + i * 34), fill=(70, 90, 140), width=2), 0.18, blur=1.5)
    # monitor on the desk
    mx0, my0, mx1, my1 = 140, 610, 760, 1010
    scr = _search_screen(P, t, mx1 - mx0 - 20, my1 - my0 - 20)
    br = 1.0 + 0.6 * P.get("burst", 0.0) * max(0.0, math.sin(t * 9))
    shapes(img, lambda d: (d.rounded_rectangle((mx0, my0, mx1, my1), 14, fill=(6, 6, 8, 255)),
                           d.rectangle((420, my1, 480, 1110), fill=(8, 8, 10, 255)), d.ellipse((340, 1095, 560, 1130), fill=(8, 8, 10, 255))))
    img[my0 + 10:my1 - 10, mx0 + 10:mx1 - 10] = np.clip(scr * br, 0, 1)
    # the screen is the light: spill on wall, desk, air
    hcol = tuple(min(255, int(c * 0.7 + 60)) for c in hue)
    glow(img, 450, 810, 520, hcol, 0.30 * br)
    glow(img, 450, 1130, 420, hcol, 0.22 * br, sy=0.3)
    # desk with lit front edge + keyboard, mouse, mug
    dy = 1120
    shapes(img, lambda d: (d.polygon([(0, dy), (CW, dy - 10), (CW, CH), (0, CH)], fill=(12, 11, 13, 255)),
                           d.rounded_rectangle((230, dy + 40, 640, dy + 92), 10, fill=(20, 20, 26, 255)),
                           d.ellipse((690, dy + 42, 746, dy + 110), fill=(20, 20, 26, 255)),
                           d.rounded_rectangle((60, dy - 120, 150, dy + 10), 14, fill=(18, 16, 18, 255))))
    add_layer(img, lambda d: d.line((0, dy, CW, dy - 10), fill=hcol, width=4), 0.45, blur=2)
    lk = P.get("leds", 0.6)
    if lk > 0:   # keyboard + desk-edge RGB, a slow travelling rainbow
        for i in range(14):
            hh = (i / 14 + t * 0.12) % 1
            c = tuple(int(255 * v) for v in (0.5 + 0.5 * math.cos(6.283 * (hh)), 0.5 + 0.5 * math.cos(6.283 * (hh - 0.33)), 0.5 + 0.5 * math.cos(6.283 * (hh - 0.66))))
            glow(img, 250 + i * 28, dy + 66, 16, c, 0.35 * lk)
            glow(img, i * 66 + 20, dy + 26, 40, c, 0.16 * lk, sy=0.3)
    # steam from the mug: soft rising wisps
    if P.get("mug", 1.0) > 0:
        for j in range(3):
            ph = (t * 0.28 + j / 3) % 1
            sx = 105 + math.sin(t * 1.3 + j * 2) * 14 * ph; sy = dy - 130 - ph * 220
            glow(img, sx, sy, 22 + 30 * ph, (170, 180, 210), 0.10 * math.sin(math.pi * ph) * P.get("mug", 1.0))
    # the player, over-the-shoulder, foreground, rim-lit by the screen
    k = P.get("kid", 1.0); ln = P.get("lean", 0.0)
    if k > 0:
        hx, hy = 470, 1290 - 70 * ln; hr = 150 + 20 * ln
        def kid(d):
            d.rounded_rectangle((170, 1180, 770, CH + 60), 120, fill=(8, 8, 11, 255))                 # chair back
            d.ellipse((hx - hr * 1.9, hy + hr * 0.75, hx + hr * 1.9, hy + hr * 3.4), fill=(6, 6, 8, 255))   # shoulders
            d.ellipse((hx - hr, hy - hr * 1.05, hx + hr, hy + hr * 1.05), fill=(6, 6, 8, 255))         # head
            d.arc((hx - hr * 1.12, hy - hr * 1.25, hx + hr * 1.12, hy + hr * 0.9), 190, 350, fill=(14, 14, 18, 255), width=26)   # headset band
            d.rounded_rectangle((hx - hr * 1.2, hy - hr * 0.2, hx - hr * 0.85, hy + hr * 0.55), 30, fill=(14, 14, 18, 255))       # ear cups
            d.rounded_rectangle((hx + hr * 0.85, hy - hr * 0.2, hx + hr * 1.2, hy + hr * 0.55), 30, fill=(14, 14, 18, 255))
        shapes(img, kid, alpha=k, blur=5)
        add_layer(img, lambda d: (d.arc((hx - hr, hy - hr * 1.05, hx + hr, hy + hr * 1.05), 200, 340, fill=hcol, width=10),
                                  d.arc((hx - hr * 1.12, hy - hr * 1.25, hx + hr * 1.12, hy + hr * 0.9), 200, 340, fill=hcol, width=6)), 0.55 * k, blur=5)
        add_layer(img, lambda d: (d.arc((hx - hr * 1.9, hy + hr * 0.75, hx + hr * 1.9, hy + hr * 3.4), 200, 340, fill=hcol, width=8),
                                  d.rounded_rectangle((hx - hr * 1.2, hy - hr * 0.2, hx - hr * 0.85, hy + hr * 0.55), 30, outline=hcol, width=4),
                                  d.rounded_rectangle((hx + hr * 0.85, hy - hr * 0.2, hx + hr * 1.2, hy + hr * 0.55), 30, outline=hcol, width=4)), 0.4 * k, blur=4)   # screen light on shoulders + ear cups
        glow(img, hx, hy - hr * 0.9, hr * 1.3, hcol, 0.10 * k, sy=0.5)    # light catching the top of the hair
    # number-1 burst: gold confetti falling through the screen light
    bk = P.get("burst", 0.0)
    if bk > 0:
        rng = np.random.default_rng(7)
        for i in range(70):
            x = rng.uniform(60, CW - 60); v = rng.uniform(120, 260); ph = rng.uniform(0, 6.28)
            y = (rng.uniform(0, CH) + t * v) % (CH * 0.85)
            c = (255, 214, 64) if i % 3 else tuple(min(255, c_ + 60) for c_ in hue)
            sz = 5 + 4 * abs(math.sin(t * 5 + ph))
            add_layer(img, lambda d, x=x, y=y, c=c, sz=sz, ph=ph: d.rectangle((x - sz, y - 3, x + sz, y + 3), fill=c), 0.8 * bk)
        glow(img, 450, 810, 700, (255, 214, 64), 0.12 * bk * (0.5 + 0.5 * math.sin(t * 6)))
    particles(img, t, "dust", 50, (100, 500, 800, 1150), seed=31, col=hcol, s=0.35)
    fog(img, t, 0.03, col=hcol)
    if wide > 0:
        img[:] = img * (1 - 0.0 * wide)
    return img


# ------------------------------------------------------------------ attic skylight over your bed (2026-12-11, Reel 24 Sleigh Bell)
def _sleigh_bell(img, bx, by, r, ang, k=1.0, glint=1.0):
    """A brass sleigh bell hanging from a leather strap at (bx, by) swinging by ang (radians). Lit by the moon (cold rim) only."""
    L = r * 2.6; cx = bx + math.sin(ang) * L; cy = by + math.cos(ang) * L
    def b(d):
        d.line((bx, by, cx, cy - r * 0.8), fill=(30, 20, 14, 255), width=max(3, int(r * 0.22)))
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(70, 52, 24, 255))
        d.line((cx - r * 0.75, cy + r * 0.15, cx + r * 0.75, cy + r * 0.15), fill=(14, 10, 6, 255), width=max(2, int(r * 0.16)))
        d.ellipse((cx - r * 0.22, cy + r * 0.25, cx + r * 0.22, cy + r * 0.55), fill=(14, 10, 6, 255))
    shapes(img, b, alpha=k)
    add_layer(img, lambda d: d.arc((cx - r, cy - r, cx + r, cy + r), 200, 300, fill=(255, 230, 160), width=max(2, int(r * 0.2))), 0.7 * k, blur=1.5)
    glow(img, cx - r * 0.5, cy - r * 0.55, r * 0.10, (255, 240, 200), 1.6 * k * glint)
    glow(img, cx, cy, r * 2.2, (200, 170, 110), 0.10 * k * glint)
    return cx, cy

def sc_roof(P, t):
    """Lying in bed in the attic room, looking up through the skylight in the sloped ceiling: snowy roof, chimney, moon, falling
    snow. One motivated source: the moon through the glass (cold shaft onto your blanket); frost creeps round the glass edges.
    Params: prints 0..1 (bare footprints across the roof snow, drawn chimney -> glass), fig 0..1 (a long thin thing crouched on the
    glass, head hanging over it), feyes 0..1, lean 0..1 (its face pressed closer to the glass), bell 0..1 (Dad's sleigh bell in its
    hand), ring 0..1 (bell swings), hand 0..1 (its long fingers spread on the glass), lamp (warm nightlight), wide 0..1."""
    # Static layers are CACHED (_roof_static): the old version rebuilt sky, roof, frost noise and the whole frame/bed chain every
    # frame (~0.87 s/frame). Only the moving parts (fog, prints, the thing, snow, lamp, dust) are drawn per frame now.
    bg, out0, m, A, B = _roof_static(round(float(P.get("frost", 1.0)), 2))
    x0t, x1t, y0, x1b, x0b, y1 = _ROOF_Q
    img = bg.copy(); out = out0.copy()
    fog(out, t, 0.06, col=(150, 160, 200), speed=5)
    pk = P.get("prints", 0.0)
    if pk > 0:
        n = 9
        for i in range(int(n * pk + 0.999)):
            u = i / (n - 1); px = 300 + (440 - 300) * u + (20 if i % 2 else -20); py = 730 + (990 - 730) * u ** 1.5
            a = min(1.0, n * pk - i)
            sz = 12 + 22 * u
            def foot(d, px=px, py=py, sz=sz, sd=(1 if i % 2 else -1)):   # sole + heel + five toes, pressed into the snow
                d.ellipse((px - sz * 0.32, py - sz * 0.5, px + sz * 0.32, py + sz * 0.25), fill=(14, 16, 30, 255))
                d.ellipse((px - sz * 0.26, py + sz * 0.15, px + sz * 0.26, py + sz * 0.6), fill=(14, 16, 30, 255))
                for k in range(5):
                    tx = px + (k - 2) * sz * 0.17 * sd * -1; ty = py - sz * (0.62 + 0.06 * (2 - abs(k - 1.5)))
                    d.ellipse((tx - sz * 0.07, ty - sz * 0.08, tx + sz * 0.07, ty + sz * 0.08), fill=(14, 16, 30, 255))
            shapes(out, foot, alpha=0.85 * a, blur=1)
    fk = P.get("fig", 0.0)
    if fk > 0:
        ln = eio_(P.get("lean", 0.0)); hx = 575 + 14 * math.sin(t * 0.7); hy = 760 + 140 * ln; hr = 70 + 40 * ln
        def thing(d):
            d.polygon([(hx - 260, 1010), (hx - 120, hy + hr * 0.3), (hx + 90, hy + hr * 0.2), (hx + 300, 1010)], fill=(3, 3, 6, 255))   # hunched back
            for sd in (-1, 1):   # long thin arms: shoulder high and wide, elbow out, wrist down at the glass edge
                sx_, sy_ = hx + sd * hr * 1.5, hy + hr * 0.6; ex_, ey_ = hx + sd * hr * 3.4, hy - hr * 0.4; wx_, wy_ = hx + sd * hr * 2.6, 1005
                d.line((sx_, sy_, ex_, ey_), fill=(3, 3, 6, 255), width=int(hr * 0.32)); d.line((ex_, ey_, wx_, wy_), fill=(3, 3, 6, 255), width=int(hr * 0.26))
                d.ellipse((ex_ - hr * 0.2, ey_ - hr * 0.2, ex_ + hr * 0.2, ey_ + hr * 0.2), fill=(3, 3, 6, 255))
            d.ellipse((hx - hr, hy - hr * 1.2, hx + hr, hy + hr * 1.2), fill=(2, 2, 5, 255))
        shapes(out, thing, alpha=fk, blur=1.0)
        add_layer(out, lambda d: d.arc((hx - hr, hy - hr * 1.2, hx + hr, hy + hr * 1.2), 200, 320, fill=(150, 170, 230), width=5), 0.55 * fk, blur=2)
        eyes(out, hx, hy, hr, P.get("feyes", 0.0) * fk)
        bk = P.get("bell", 0.0)
        if bk > 0:
            ax, ay = hx - hr * 1.7, hy - hr * 0.3   # strap pinched in long fingers raised by its cheek
            shapes(out, lambda d: [d.line((hx - hr * 1.3, hy + hr * 0.7, ax, ay - 6), fill=(3, 3, 6, 255), width=int(hr * 0.22))] +
                   [d.line((ax, ay - 6, ax + (f - 1) * 14, ay - 34), fill=(3, 3, 6, 255), width=7) for f in range(3)], alpha=fk)
            ang = P.get("ring", 0.0) * 0.5 * math.sin(t * 9.0) * math.exp(-((t * 0.7) % 1.6))
            _sleigh_bell(out, ax, ay, 34, ang, bk * fk)
        hk = P.get("hand", 0.0)
        if hk > 0:
            gx, gy = 330, 900
            def hand(d):
                d.ellipse((gx - 40, gy - 30, gx + 40, gy + 30), fill=(2, 2, 4, 255))
                for f in range(4):
                    ang = math.radians(-150 + f * 28); L = 130 * eio_(hk)
                    d.line((gx, gy, gx + math.cos(ang) * L, gy + math.sin(ang) * L), fill=(2, 2, 4, 255), width=12)
            shapes(out, hand, alpha=fk * hk)
    particles(out, t, "snow", 70, (x0b, y0, x1b, y1), col=(230, 235, 255), s=0.8)
    img[:] = img * (1 - m) + out * m
    img[:] = img * A + B                     # frost, glass streak, frame, moon shaft, blanket (static, folded into one affine map)
    ok = eio_(P.get("open", 0.0))
    if ok > 0:   # Part 2: the skylight swings open from the bottom: the lifted pane's edge catches the moon, the bottom of the opening
        lift = 110 * ok                      # is raw night (no glass, no frost), and snow falls INTO the room onto your blanket
        def gap(d):
            d.polygon([(x0b + 18, y1 - lift), (x1b - 18, y1 - lift), (x1b - 6, y1 - 4), (x0b + 6, y1 - 4)], fill=(70, 82, 120, 255))
        shapes(img, gap, alpha=0.85 * ok, blur=2)
        add_layer(img, lambda d: d.line((x0b + 10, y1 - lift, x1b - 10, y1 - lift), fill=(215, 228, 255), width=7), 0.95 * ok, blur=2)   # lifted pane edge
        glow(img, (x0b + x1b) / 2, y1 + 60, 300, (120, 150, 230), 0.28 * ok, sy=0.5)
        particles(img, t, "snow", int(110 * ok) + 1, (x0b - 60, y1 - lift, x1b + 60, 1500), seed=21, col=(230, 236, 255), s=1.1 * ok)
    ik = P.get("inside", 0.0)
    if ik > 0:   # Part 2: it's in the room now, a long thin body bent in from the top-left, head hanging over your face
        ln = eio_(P.get("lean", 0.0)); hx = 330 + 120 * ln + 8 * math.sin(t * 0.6); hy = 820 + 260 * ln; hr = 120 + 60 * ln
        def body(d):
            d.polygon([(-60, -40), (150, -40), (hx + hr * 0.45, hy - hr * 0.9), (hx - hr * 0.7, hy + hr * 0.1), (-60, 560)], fill=(2, 2, 4, 255))   # thin hunched torso
            d.ellipse((hx - hr, hy - hr * 1.25, hx + hr, hy + hr * 1.25), fill=(2, 2, 4, 255))
            ax, ay = 600, 1255                                                    # one long arm down to your pillow (where the bell sits)
            ex_, ey_ = hx + hr * 1.6, hy + hr * 0.35                             # elbow up and out, wrist down: spider-like
            d.line((hx + hr * 0.3, hy + hr * 0.6, ex_, ey_), fill=(2, 2, 4, 255), width=int(hr * 0.24))
            d.line((ex_, ey_, ax, ay), fill=(2, 2, 4, 255), width=int(hr * 0.18))
            for f in range(4):
                a_ = math.radians(40 + f * 22); d.line((ax, ay, ax + math.cos(a_) * hr * 0.9, ay + math.sin(a_) * hr * 0.9), fill=(2, 2, 4, 255), width=int(hr * 0.07))
        shapes(img, body, alpha=ik, blur=1.5)
        add_layer(img, lambda d: d.arc((hx - hr, hy - hr * 1.25, hx + hr, hy + hr * 1.25), 280, 400, fill=(150, 175, 240), width=6), 0.7 * ik, blur=3)   # moon rim
        add_layer(img, lambda d: d.line((150, -40, hx + hr * 0.45, hy - hr * 0.9), fill=(120, 145, 220), width=5), 0.45 * ik, blur=4)   # moonlit spine
        eyes(img, hx, hy + hr * 0.1, hr * 0.9, P.get("feyes", 0.0) * ik)
    pb = P.get("pbell", 0.0)
    if pb > 0:   # Dad's sleigh bell set down on your pillow, lit by the moon shaft
        ang = P.get("ring", 0.0) * 0.5 * math.sin(t * 9.0) * math.exp(-((t * 0.7) % 1.6))
        glow(img, 640, 1360, 120, (120, 150, 230), 0.25 * pb, sy=0.4)
        _sleigh_bell(img, 640, 1300, 46, ang, pb)
    if P.get("lamp", 0): glow(img, 90, 1450, 90, (255, 170, 90), 0.7 * P["lamp"])
    particles(img, t, "dust", 40, (0, 1000, CW, 1500), seed=7, col=(180, 190, 240), s=0.35)
    fog(img, t, 0.03)
    return img

_ROOF_Q = (250, 650, 230, 740, 160, 1010)

@lru_cache(maxsize=4)
def _roof_static(frost_k):
    x0t, x1t, y0, x1b, x0b, y1 = _ROOF_Q
    bg = canvas((10, 9, 14), (4, 4, 7))
    shapes(bg, lambda d: [d.line((0, 120 + i * 120, CW, 60 + i * 120), fill=(16, 14, 18, 255), width=3) for i in range(-6, 14)])   # ceiling planks
    out = canvas((10, 16, 38), (30, 42, 78))
    mask = Image.new("L", (CW, CH), 0); ImageDraw.Draw(mask).polygon([(x0t, y0), (x1t, y0), (x1b, y1), (x0b, y1)], fill=255)
    m = (np.asarray(mask, np.float32) / 255.0)[..., None]
    glow(out, 560, 360, 46, (235, 238, 255), 1.4); glow(out, 560, 360, 260, (110, 140, 220), 0.4)
    def roofline(d):
        d.polygon([(0, 720), (CW, 640), (CW, CH), (0, CH)], fill=(52, 60, 88, 255))           # the snowy slope rising towards you
        d.rectangle((230, 560, 350, 712), fill=(12, 10, 14, 255))                              # brick chimney
        for k in range(5): d.line((230, 590 + k * 26, 350, 590 + k * 26), fill=(22, 16, 18, 255), width=3)
        d.rounded_rectangle((218, 546, 362, 572), 8, fill=(80, 90, 122, 255))                  # snow cap
    shapes(out, roofline)
    add_layer(out, lambda d: d.line((0, 720, CW, 640), fill=(170, 190, 240), width=5), 0.6, blur=3)   # moonlit snow edge
    edge = np.asarray(mask.filter(ImageFilter.GaussianBlur(26)), np.float32) / 255.0
    rng = np.random.default_rng(11); noise = rng.random((CH // 4, CW // 4)).astype(np.float32)
    noise = np.asarray(Image.fromarray((noise * 255).astype(np.uint8)).resize((CW, CH), Image.BICUBIC), np.float32) / 255.0
    frost = np.clip((1 - edge) * 2.2, 0, 1) * m[..., 0] * (0.5 + 0.5 * noise) * (0.6 + 0.15 * frost_k)
    def post(img):   # every op here is img*(1-a)+c*a or img+a, so the chain is one per-pixel affine map
        img[:] = img * (1 - frost[..., None] * 0.6) + np.array([0.55, 0.62, 0.80], np.float32) * frost[..., None] * 0.6
        add_layer(img, lambda d: d.line((x1t - 60, y0 + 20, x1b - 140, y1 - 30), fill=(200, 210, 255), width=26), 0.05, blur=14)
        def frame(d):
            d.polygon([(x0t - 30, y0 - 30), (x1t + 30, y0 - 30), (x1b + 34, y1 + 34), (x0b - 34, y1 + 34)], outline=(8, 7, 9, 255), width=40)
            d.line((CW / 2, y0, CW / 2, y1), fill=(8, 7, 9, 255), width=12)
        shapes(img, frame)
        add_layer(img, lambda d: d.line((x0b + 6, y1 - 4, x1b - 6, y1 - 4), fill=(140, 160, 230), width=6), 0.5, blur=2)
        shaft(img, x0b, x1b, y1, 40, CW - 40, s=0.12)
        def bed(d):
            d.polygon([(-60, 1380), (300, 1260), (560, 1300), (CW + 60, 1250), (CW + 60, CH), (-60, CH)], fill=(18, 20, 34, 255))
            d.ellipse((240, 1180, 560, 1420), fill=(20, 22, 38, 255))   # your knees under the blanket
        shapes(img, bed, blur=5)
        add_layer(img, lambda d: d.arc((240, 1180, 560, 1420), 200, 330, fill=(140, 160, 230), width=8), 0.6, blur=4)
        return img
    B = post(np.zeros((CH, CW, 3), np.float32)); A = post(np.ones((CH, CW, 3), np.float32)) - B
    return bg, out, m, A, B

# ------------------------------------------------------------------ Reel 25 Candle (2026-12-11)
def storm_snow(img, t, n=140, box=(0, 0, CW, CH), wind=0.6, seed=5, s=0.7, near=0):
    """Wind-driven snow: flakes fall at a slant (wind 0..1), gusting; `near` big soft flakes drift past the lens (depth)."""
    rng = np.random.default_rng(seed); x0, y0, x1, y1 = box; W_, H_ = x1 - x0, y1 - y0
    xs = rng.uniform(0, W_, n); ys = rng.uniform(0, H_, n); sp = rng.uniform(0.6, 1.6, n)
    gust = 1 + 0.35 * math.sin(t * 0.9) + 0.15 * math.sin(t * 2.3)
    for i in range(n):
        y = (ys[i] + t * 140 * sp[i]) % H_; x = (xs[i] + t * 220 * wind * sp[i] * gust + math.sin(t * 1.7 + i) * 8) % W_
        glow(img, x0 + x, y0 + y, 1.2 + sp[i] * 1.3, (225, 232, 255), s * (0.55 + 0.45 * sp[i] / 1.6))
    for i in range(near):
        y = (rng.uniform(0, H_) + t * 260) % H_; x = (rng.uniform(0, W_) + t * 400 * wind * gust) % W_
        glow(img, x0 + x, y0 + y, 9 + 6 * rng.random(), (200, 210, 240), 0.18)

def candle_flame(img, x, y, sc, t, k=1.0, blown=0.0):
    """One candle: wax stick + brass dish, a flickering teardrop flame and its warm light (the scene's only warm source).
    sc = size scale (perspective), k = lit 0..1, blown 0..1 bends the flame sideways and thins it (someone breathing on it)."""
    fl = (0.82 + 0.10 * math.sin(t * 23) + 0.06 * math.sin(t * 41 + 1.3) + 0.05 * math.sin(t * 7.1)) * k
    shapes(img, lambda d: [d.rounded_rectangle((x - 9 * sc, y, x + 9 * sc, y + 58 * sc), int(3 * sc), fill=(40, 30, 22, 255)),
                           d.ellipse((x - 30 * sc, y + 52 * sc, x + 30 * sc, y + 66 * sc), fill=(26, 20, 14, 255))])
    if k <= 0: return
    add_layer(img, lambda d: d.rounded_rectangle((x - 9 * sc, y, x + 9 * sc, y + 58 * sc), int(3 * sc), fill=(150, 110, 70)), 0.55 * fl, blur=2)   # lit wax
    add_layer(img, lambda d: d.arc((x - 30 * sc, y + 52 * sc, x + 30 * sc, y + 66 * sc), 180, 360, fill=(200, 150, 80), width=max(2, int(3 * sc))), 0.6 * fl, blur=1)
    sway = math.sin(t * 5.3) * 2.5 * sc + blown * 14 * sc
    fx, fy = x + sway, y - 20 * sc * (1 - 0.4 * blown)
    add_layer(img, lambda d: d.ellipse((fx - 6 * sc, fy - 17 * sc, fx + 6 * sc, fy + 12 * sc), fill=(255, 210, 140)), 1.3 * fl, blur=max(1, int(2 * sc)))
    glow(img, fx, fy + 2 * sc, 4 * sc, (255, 245, 220), 2.2 * fl)
    glow(img, fx, fy, 60 * sc, (255, 170, 80), 0.55 * fl)
    glow(img, fx, fy, 260 * sc, (255, 140, 60), 0.16 * fl)

def _dad_flashlight(img, x, fy, h, t, look=0.0, shovel=1.0, k=1.0):
    """Dad out in the storm: small adult silhouette with a shovel and a flashlight. look 0..1 swings the beam up at the house."""
    shapes(img, lambda d: person(d, x, fy, h, kind="adult", arms="down", fill=(6, 7, 12, 255)), alpha=k)
    if shovel > 0:
        dig = math.sin(t * 2.2) * 0.5 * (1 - look)
        shapes(img, lambda d: [d.line((x + h * 0.12, fy - h * 0.45, x + h * (0.42 + 0.06 * dig), fy - h * 0.02), fill=(8, 8, 12, 255), width=max(2, int(h * 0.03))),
                               d.polygon([(x + h * (0.38 + 0.06 * dig), fy - h * 0.04), (x + h * (0.52 + 0.06 * dig), fy - h * 0.06), (x + h * (0.5 + 0.06 * dig), fy + h * 0.03), (x + h * (0.36 + 0.06 * dig), fy + h * 0.03)], fill=(8, 8, 12, 255))], alpha=k)
    hx, hy = x - h * 0.14, fy - h * 0.5
    ang = math.radians(60 - 150 * eio_(look) + 8 * math.sin(t * 1.3))   # 60 deg = down at the snow; -90 = straight up at us
    L = h * (2.2 + 1.5 * look)
    ex, ey = hx + math.cos(ang) * L * (1 - look * 0.6), hy + math.sin(ang) * L
    add_layer(img, lambda d: d.polygon([(hx, hy - 3), (hx, hy + 3), (ex + h * 0.6, ey), (ex - h * 0.6, ey)], fill=(170, 185, 230)), 0.32 * k, blur=int(h * 0.12) + 2)
    if look < 0.5: glow(img, ex, ey, h * 0.6, (200, 210, 255), 0.35 * k * (1 - look * 2), sy=0.35)
    glow(img, hx, hy, h * 0.05, (240, 245, 255), 2.0 * k * (1 + 2 * look))
    glow(img, hx, hy, h * (0.3 + 0.5 * look), (190, 205, 255), (0.25 + 0.4 * look) * k)

def _yard_view(out, x0, y0, x1, y1, t, P, sc=1.0):
    """Snowy driveway at night in a storm, as seen from upstairs: buried car, Dad with a flashlight, the treeline."""
    Wd, Hd = x1 - x0, y1 - y0; gy = y0 + Hd * 0.38
    def land(d):
        d.rectangle((x0, gy, x1, y1), fill=(46, 52, 74, 255))
        rng = np.random.default_rng(11)
        for i in range(14):
            tx = x0 + rng.uniform(-0.05, 1.05) * Wd; th = rng.uniform(0.18, 0.34) * Hd
            d.polygon([(tx, gy - th), (tx - th * 0.28, gy + 4), (tx + th * 0.28, gy + 4)], fill=(10, 13, 22, 255))
        cx, cy = x0 + Wd * 0.3, y0 + Hd * 0.62; cw = Wd * 0.26                      # the car, half buried
        d.rounded_rectangle((cx - cw, cy - cw * 0.32, cx + cw, cy + cw * 0.22), int(cw * 0.2), fill=(12, 13, 20, 255))
        d.rounded_rectangle((cx - cw * 0.6, cy - cw * 0.6, cx + cw * 0.5, cy - cw * 0.2), int(cw * 0.15), fill=(12, 13, 20, 255))
        d.ellipse((cx - cw * 0.65, cy - cw * 0.72, cx + cw * 0.55, cy - cw * 0.5), fill=(70, 78, 104, 255))   # snow on the roof
        d.ellipse((cx - cw * 1.2, cy + cw * 0.05, cx + cw * 1.2, cy + cw * 0.5), fill=(56, 62, 88, 255))      # drift
    shapes(out, land)
    out[int(gy):int(y1), int(x0):int(x1)] *= np.linspace(0.85, 1.15, int(y1) - int(gy), dtype=np.float32)[:, None, None]
    if P.get("lit", 0) > 0:   # the hall window's candle throws a warm patch onto the snow below the house
        glow(out, x0 + Wd * 0.78, y1 - Hd * 0.08, Wd * 0.2, (255, 160, 80), 0.25 * P["lit"], sy=0.45)
    if P.get("dad", 1.0) > 0:
        _dad_flashlight(out, x0 + Wd * 0.62, y0 + Hd * 0.66, Hd * 0.26 * sc, t, look=P.get("look", 0.0), k=P.get("dad", 1.0))
    fog(out, t, 0.10, (150, 160, 200), speed=25)
    storm_snow(out, t, 90, (x0, y0, x1, y1), wind=0.7, s=0.6)

def sc_candle(P, t):
    """Power cut in a winter storm (Reel 25 Candle). One motivated warm source: Dad's candle. view="hall": POV from your bedroom
    doorway down the dark upstairs hall; end window shows the storm, the driveway and Dad's flashlight out by the car.
    Params: lit 0..1 (candle burning), carry 0..1 (candle carried toward you: 0 on the table under the window, 1 at your door),
    fig 0..1 (the tall thing carrying it, underlit by the flame), feyes, dad 0..1, look 0..1 (Dad's beam swings up at the house),
    blown 0..1 (flame bends), wide. view="yard": out your bedroom window at the driveway (frosted frame, heavy slanted snow)."""
    view = P.get("view", "hall")
    if view == "yard":
        img = canvas((14, 18, 32), (30, 36, 56))
        _yard_view(img, 0, 0, CW, CH, t, P, sc=1.0)
        storm_snow(img, t, 30, (0, 0, CW, CH), wind=0.8, seed=8, s=0.5, near=6)
        def frame(d):   # your window frame in the foreground (depth), frost in the corners
            d.rectangle((0, 0, CW, CH), outline=(8, 8, 12, 255), width=46); d.rectangle((CW / 2 - 12, 0, CW / 2 + 12, CH), fill=(8, 8, 12, 255))
            d.rectangle((0, CH * 0.52 - 12, CW, CH * 0.52 + 12), fill=(8, 8, 12, 255))
        shapes(img, frame)
        for (fx, fy) in ((60, 60), (CW - 60, 60), (60, CH - 60), (CW - 60, CH - 60)):
            glow(img, fx, fy, 170, (170, 190, 230), 0.22)
        return img
    img = canvas((9, 10, 16), (4, 4, 7))
    vx, vy = CW / 2, 760
    ex0, ex1, ey0, ey1 = 290, 610, 520, 1000     # end wall
    def walls(d):
        d.polygon([(0, 0), (ex0, ey0), (ex0, ey1), (0, CH)], fill=(17, 17, 24, 255))
        d.polygon([(CW, 0), (ex1, ey0), (ex1, ey1), (CW, CH)], fill=(14, 14, 21, 255))
        d.polygon([(0, CH), (ex0, ey1), (ex1, ey1), (CW, CH)], fill=(11, 10, 12, 255))
        d.polygon([(0, 0), (CW, 0), (ex1, ey0), (ex0, ey0)], fill=(8, 8, 12, 255))
        d.rectangle((ex0, ey0, ex1, ey1), fill=(15, 15, 22, 255))
        for side, xs in ((-1, (150, 220)), (1, (680, 750))):   # side doors (bedrooms), dark
            for xd in xs[:1]:
                u = (xd if side < 0 else CW - xd) / ex0
                top = ey0 * u * 1.0 + 0; bot = CH - (CH - ey1) * u
                d.polygon([(xd, top + (ey0 - top) * 0.25), (xd + side * 60, top + (ey0 - top) * 0.32), (xd + side * 60, bot - (bot - ey1) * 0.32), (xd, bot - (bot - ey1) * 0.25)], fill=(6, 6, 9, 255))
        for i in range(1, 9):   # floorboards converging
            fx = i / 9; d.line((ex0 + (ex1 - ex0) * fx, ey1, CW * (fx * 1.6 - 0.3), CH), fill=(15, 13, 15, 255), width=3)
    shapes(img, walls)
    wx0, wx1, wy0, wy1 = 336, 574, 580, 880       # window at the end of the hall
    yard = canvas((14, 18, 32), (28, 34, 52))
    _yard_view(yard, wx0, wy0, wx1, wy1, t, P, sc=1.8)
    m = np.zeros((CH, CW, 1), np.float32); m[wy0:wy1, wx0:wx1] = 1
    img[:] = img * (1 - m) + yard * m
    glow(img, (wx0 + wx1) / 2, wy1 + 40, 260, (110, 130, 200), 0.12, sy=0.5)          # cold snow-light spilling in
    shapes(img, lambda d: [d.rectangle((wx0 - 10, wy0 - 10, wx1 + 10, wy1 + 10), outline=(7, 7, 10, 255), width=16),
                           d.rectangle(((wx0 + wx1) / 2 - 5, wy0, (wx0 + wx1) / 2 + 5, wy1), fill=(7, 7, 10, 255)),
                           d.rectangle((300, 900, 600, 930), fill=(12, 10, 10, 255)), d.rectangle((320, 930, 340, 1000), fill=(10, 8, 8, 255)),
                           d.rectangle((560, 930, 580, 1000), fill=(10, 8, 8, 255))])   # little hall table under the window
    lit, carry, fk = P.get("lit", 0.0), eio_(P.get("carry", 0.0)), P.get("fig", 0.0)
    if lit > 0:   # warm light washes the hall, falling off with distance from the flame
        pass
    if fk > 0:
        h = 520 + 700 * carry ** 1.4; fx = 345 + 60 * carry; fyy = 1000 + 700 * carry ** 1.3
        cx, cy, sc = fx - h * 0.11, fyy - h * 0.56, 0.9 + 2.0 * carry ** 1.5
        glow(img, cx, cy, 700 * sc ** 0.6, (255, 140, 60), 0.10 * lit)
        shapes(img, lambda d: person(d, fx, fyy, h, kind="thing", tall=1.35, arms="down", fill=(3, 3, 6, 255)), alpha=fk, blur=1.0)
        shapes(img, lambda d: [d.line((fx - h * 0.05, fyy - h * 0.66, cx, cy + 50 * sc), fill=(3, 3, 6, 255), width=max(3, int(h * 0.02)))] +
               [d.line((cx, cy + 56 * sc, cx + (f - 1.5) * 9 * sc, cy + 72 * sc), fill=(3, 3, 6, 255), width=max(2, int(4 * sc))) for f in range(4)], alpha=fk)
        hx, hy, hr = head_of(fx, fyy, h, "thing", 1.35)
        glow(img, cx, cy - h * 0.10, h * 0.10, (255, 150, 70), 0.30 * lit * fk, sy=1.6)   # underlight on its chest and chin
        glow(img, hx, hy + hr * 0.6, hr * 0.9, (255, 140, 60), 0.22 * lit * fk, sy=0.6)
        eyes(img, hx, hy, hr, P.get("feyes", 0.0) * fk, col=(255, 225, 180))
        candle_flame(img, cx, cy, sc, t, lit, P.get("blown", 0.0))
    else:
        glow(img, 450, 820, 600, (255, 140, 60), 0.10 * lit)
        candle_flame(img, 450, 840, 0.9, t, lit, P.get("blown", 0.0))
    shapes(img, lambda d: [d.rectangle((0, 0, 64, CH), fill=(5, 5, 8, 255)), d.rectangle((CW - 64, 0, CW, CH), fill=(5, 5, 8, 255)),
                           d.rectangle((0, 0, CW, 50), fill=(5, 5, 8, 255))])   # your own doorframe: foreground depth
    if lit > 0: add_layer(img, lambda d: d.line((64, 50, 64, CH), fill=(120, 80, 50), width=3), 0.4 * lit, blur=2)
    fog(img, t, 0.05, (140, 140, 170), speed=6)
    particles(img, t, "dust", 26, (80, 300, CW - 80, 1500), col=(255, 200, 150), s=0.25 * max(lit, 0.3))
    return img


# ------------------------------------------------------------------ frozen pond (Reel 26 Thin Ice)
_POND_BG = {}
def _pond_bg(view):
    """Static layers of the pond scene, built once and cached (sky, moon, stars, treeline, ice texture): the per-frame cost is only
    the moving parts, so a 50 s render does not redo ~1 s of numpy per frame."""
    if view in _POND_BG: return _POND_BG[view].copy()
    rng = np.random.default_rng(26)
    if view == "down":   # looking straight down through black ice at your skates: depth bubbles, white fracture planes
        img = canvas((12, 18, 30), (8, 12, 22))
        for _ in range(260):   # trapped air bubbles at different depths (small = deep, dim)
            x, y, r = rng.uniform(0, CW), rng.uniform(0, CH), rng.uniform(1.5, 9)
            glow(img, x, y, r, (170, 190, 220), 0.10 + 0.05 * r / 9)
        lay = Image.new("RGB", (CW, CH)); d = ImageDraw.Draw(lay)
        for _ in range(14):    # old pressure cracks, frozen in
            x, y = rng.uniform(0, CW), rng.uniform(0, CH); a = rng.uniform(0, math.pi)
            pts = [(x, y)]
            for k in range(6):
                a += rng.uniform(-0.5, 0.5); x += math.cos(a) * 60; y += math.sin(a) * 60; pts.append((x, y))
            d.line(pts, fill=(120, 140, 170), width=2)
        img += cv2.GaussianBlur(np.asarray(lay, np.float32) / 255, (0, 0), 1.2) * 0.35
        _POND_BG[view] = img; return img.copy()
    img = canvas((6, 9, 22), (22, 32, 60))
    for _ in range(140):
        glow(img, rng.uniform(0, CW), rng.uniform(0, 520), rng.uniform(0.8, 1.8), (220, 230, 255), rng.uniform(0.3, 1.0))
    mx, my = 640, 230
    glow(img, mx, my, 34, (240, 244, 255), 1.6); glow(img, mx, my, 150, (120, 150, 230), 0.35); glow(img, mx, my, 420, (60, 80, 150), 0.18)
    HZ = 600
    def land(d):
        d.rectangle((0, HZ, CW, CH), fill=(26, 34, 52, 255))                       # the ice sheet
        for i in range(34):                                                         # far treeline: pines on the far bank
            tx = i / 33 * CW * 1.1 - 40 + rng.uniform(-14, 14); th = rng.uniform(90, 200)
            d.polygon([(tx, HZ - th), (tx - th * 0.24, HZ + 4), (tx + th * 0.24, HZ + 4)], fill=(6, 8, 14, 255))
        d.rectangle((0, HZ - 6, CW, HZ + 10), fill=(40, 46, 66, 255))              # snow line on the far shore
        d.rectangle((70, HZ - 34, 118, HZ - 4), fill=(8, 9, 14, 255))               # little cabin on the far bank
        d.polygon([(62, HZ - 34), (94, HZ - 58), (126, HZ - 34)], fill=(8, 9, 14, 255))
    shapes(img, land)
    glow(img, 84, HZ - 20, 4, (255, 190, 110), 1.6); glow(img, 84, HZ - 20, 26, (255, 150, 70), 0.25)   # its lit window, tiny + warm
    ice = np.zeros((CH, CW, 3), np.float32)
    yy = np.linspace(0, 1, CH - HZ, dtype=np.float32)[:, None]
    xx = np.linspace(-1, 1, CW, dtype=np.float32)[None, :]
    streak = np.exp(-((xx - 0.42) / (0.05 + 0.22 * yy)) ** 2) * (0.55 - 0.35 * yy)   # the moon's reflection, widening toward us
    ice[HZ:, :, :] = streak[..., None] * np.array([0.55, 0.62, 0.80], np.float32)
    lay = Image.new("RGB", (CW, CH)); d = ImageDraw.Draw(lay)
    for _ in range(60):   # skate scratches and wind-swept snow streaks, flattened by perspective
        y = rng.uniform(HZ + 20, CH); w = 30 + (y - HZ) * 0.5 * rng.uniform(0.3, 1.0); x = rng.uniform(-50, CW)
        d.line((x, y, x + w, y + rng.uniform(-4, 4) * (y - HZ) / 400), fill=(90, 105, 135), width=1 + int((y - HZ) / 400))
    for _ in range(9):    # thin drifts of snow lying on the ice
        y = rng.uniform(HZ + 40, CH); w = 80 + (y - HZ) * 0.9; x = rng.uniform(-100, CW)
        d.ellipse((x, y, x + w, y + 6 + (y - HZ) * 0.03), fill=(70, 80, 104))
    ice += cv2.GaussianBlur(np.asarray(lay, np.float32) / 255, (0, 0), 1.0) * 0.45
    img += ice
    _POND_BG[view] = img; return img.copy()

def _under_ice(img, x, y, s, t, k=1.0, scarf=1.0, feyes=0.0, reach=0.5):
    """A pale body pressed flat against the underside of the ice, seen through it from the bank: head toward us, body
    foreshortened away (q squashes depth), arms spread wide with palms flat on the ice. Soft and blue-shifted by the ice.
    (x, y) = head, s = scale (perspective). Wearing a red scarf (Dad's)."""
    if k <= 0: return
    q = 0.42; wob = math.sin(t * 0.8) * 3 * s; c = (120, 138, 166, 255)
    def body(d):
        d.ellipse((x - 40 * s, y - 110 * s * q, x + 40 * s, y + 6 * s * q), fill=c)                             # shoulders
        d.polygon([(x - 38 * s, y - 60 * s * q), (x + 38 * s, y - 60 * s * q), (x + 26 * s, y - 330 * s * q), (x - 26 * s, y - 330 * s * q)], fill=c)  # torso, away
        for sd in (-1, 1):
            sx, sy = x + sd * 34 * s, y - 70 * s * q
            ex, ey = x + sd * (95 + 35 * reach) * s, y + (20 + 160 * reach) * s * q
            d.line((sx, sy, ex, ey), fill=c, width=int(15 * s))
            d.ellipse((ex - 16 * s, ey - 12 * s * q * 2, ex + 16 * s, ey + 16 * s * q * 2), fill=c)                # palm, flat on the ice
            for f in range(4):
                a = math.radians(90 + sd * (f * 16 - 26)); L = 36 * s
                d.line((ex, ey, ex + math.cos(a) * L, ey + math.sin(a) * L * q * 1.6), fill=c, width=max(2, int(6 * s)))
        d.ellipse((x - 34 * s + wob, y - 30 * s * q * 1.8, x + 34 * s + wob, y + 34 * s * q * 1.8), fill=c)         # head, face up against the ice
    shapes(img, body, alpha=0.58 * k, blur=max(2, int(3 * s)))
    # dark hair fanned out around the head (floating under the ice) so the head reads as a head against the pale body
    shapes(img, lambda d: [d.line((x + wob + math.cos(a) * 30 * s, y + math.sin(a) * 30 * s * q * 1.8, x + wob + math.cos(a + 0.25 * math.sin(t + a)) * 66 * s, y + math.sin(a) * 66 * s * q * 1.8), fill=(18, 22, 34, 255), width=max(3, int(9 * s))) for a in np.linspace(math.pi * 0.08, math.pi * 0.92, 9)],
           alpha=0.55 * k, blur=max(1, int(2 * s)))
    # the face itself, paler than the body (it is pressed hardest against the ice) so the head reads at phone size
    shapes(img, lambda d: d.ellipse((x - 30 * s + wob, y - 27 * s * q * 1.8, x + 30 * s + wob, y + 31 * s * q * 1.8), fill=(150, 166, 192, 255)), alpha=0.5 * k, blur=max(1, int(2 * s)))
    shapes(img, lambda d: [d.polygon([(x + sd * 6 * s, y - 320 * s * q), (x + sd * 26 * s, y - 320 * s * q), (x + sd * 24 * s, y - 470 * s * q), (x + sd * 10 * s, y - 470 * s * q)], fill=c) for sd in (-1, 1)],
           alpha=0.28 * k, blur=max(3, int(7 * s)))   # legs: deeper under the ice, so fainter and softer
    shapes(img, lambda d: [d.ellipse((x + sx * 11 * s - 7 * s + wob, y - 2 * s, x + sx * 11 * s + 7 * s + wob, y + 9 * s), fill=(14, 18, 30, 255)) for sx in (-1, 1)] +
           [d.ellipse((x - 8 * s + wob, y + 16 * s, x + 8 * s + wob, y + 23 * s), fill=(40, 50, 70, 255))], alpha=0.85 * k, blur=max(1, int(1.5 * s)))  # sockets + mouth
    if scarf > 0:
        shapes(img, lambda d: [d.ellipse((x - 36 * s, y + 10 * s * q, x + 36 * s, y + 40 * s * q), fill=(160, 26, 32, 255)),
                               d.polygon([(x + 14 * s, y + 30 * s * q), (x + 32 * s, y + 30 * s * q), (x + 52 * s + wob, y + 170 * s * q), (x + 32 * s + wob, y + 172 * s * q)], fill=(150, 24, 30, 255))],
               alpha=0.8 * k * scarf, blur=max(1, int(2.5 * s)))
    glow(img, x, y - 100 * s * q, 160 * s, (90, 120, 170), 0.07 * k, sy=0.45)   # cold sheen where it presses on the ice
    if feyes > 0:
        for sx in (-1, 1): glow(img, x + sx * 11 * s + wob, y + 3 * s, 2.4 * s, (225, 240, 255), 1.6 * feyes * k); glow(img, x + sx * 11 * s + wob, y + 3 * s, 7 * s, (180, 210, 255), 0.18 * feyes * k)   # smaller so the face keeps its features

def _cracks(img, x, y, s, amt, seed=4):
    """White fracture lines radiating from (x, y); amt 0..1 grows them outward (ice giving way)."""
    if amt <= 0: return
    rng = np.random.default_rng(seed)
    def fn(d):
        for i in range(9):
            a = rng.uniform(0, 2 * math.pi); px, py = x, y; L = rng.uniform(60, 170) * s * amt
            pts = [(px, py)]
            for k in range(5):
                a += rng.uniform(-0.45, 0.45); px += math.cos(a) * L / 5; py += math.sin(a) * L / 5 * 0.45; pts.append((px, py))
            d.line(pts, fill=(200, 220, 255), width=max(1, int(2.2 * s)))
    add_layer(img, fn, 0.6, blur=1)
    add_layer(img, fn, 0.2, blur=4)

def _thump_rings(img, x, y, s, tl, times):
    """Each stomp from below = a ring of light that runs out through the ice from (x, y) and fades (it reads as a sound you can see)."""
    if isinstance(times, (int, float)): times = (times,)
    for tp in times or ():
        u = tl - tp
        if u < 0 or u > 1.1: continue
        r = (20 + 260 * (1 - (1 - u / 1.1) ** 3)) * s; a = (1 - u / 1.1) ** 2
        add_layer(img, lambda d: d.ellipse((x - r, y - r * 0.35, x + r, y + r * 0.35), outline=(170, 200, 255), width=max(2, int(4 * s))), 0.45 * a, blur=3)
        glow(img, x, y, 50 * s, (160, 190, 255), 0.22 * a * (u < 0.3))

def sc_pond(P, t):
    """Frozen pond at night (Reel 26 Thin Ice). One motivated cold source: the moon (its streak on the ice); Dad's flashlight is the
    second, warm-white and moving. view="bank": from the shore over the ice. Params: dad 0..1 (Dad beside you in the left foreground),
    dadice 0..1 (Dad out on the ice instead, small, mid-pond), beam 0..1 (his flashlight finds the shape), under 0..1 (the pale shape
    under the ice), near 0..1 (where it is: 0 mid-pond, 1 right under the bank), scarf, feyes, crack 0..1, thumps = [times in the
    shot clock] (rings of light), skates 0..1 (your skates on the ice edge, bottom). view="down": straight down through black ice at
    your skates, the hand pressed under them (hand 0..1)."""
    tl = P.get("_tl", t); view = P.get("view", "bank")
    if view == "down":
        img = _pond_bg("down")
        hk = P.get("hand", 0.0)
        if hk > 0:   # a pale palm and fingers pressed flat to the underside, right between your blades
            def hand(d):
                c = (150, 166, 190, 255); cx, cy = 450, 860
                d.ellipse((cx - 110, cy - 90, cx + 110, cy + 120), fill=c)
                for f, (dx, L) in enumerate(((-95, 170), (-40, 230), (15, 240), (70, 215))):
                    d.line((cx + dx, cy - 40, cx + dx * 1.25, cy - 40 - L), fill=c, width=40)
                d.line((cx + 105, cy + 20, cx + 210, cy - 70), fill=c, width=42)
                d.polygon([(cx - 90, cy + 100), (cx + 80, cy + 100), (cx + 50, cy + 520), (cx - 60, cy + 520)], fill=c)
            shapes(img, hand, alpha=0.6 * hk, blur=7)
        _thump_rings(img, 450, 860, 1.6, tl, P.get("thumps"))
        _cracks(img, 450, 860, 2.2, P.get("crack", 0.0), seed=9)
        def skates(d):   # your two skates from above: boot, laces, blade glinting
            for sx in (250, 650):
                d.rounded_rectangle((sx - 85, 1000, sx + 85, 1600), 70, fill=(10, 10, 14, 255))
                d.rounded_rectangle((sx - 60, 1040, sx + 60, 1300), 50, fill=(18, 18, 24, 255))
                for i in range(6): d.line((sx - 40, 1300 + i * 40, sx + 40, 1310 + i * 40), fill=(70, 70, 82, 255), width=6)
        shapes(img, skates)
        for sx in (250, 650):
            add_layer(img, lambda d, sx=sx: d.line((sx, 960, sx, 1010), fill=(220, 230, 255), width=4), 0.8, blur=2)
        glow(img, 450, 300, 600, (90, 110, 170), 0.08)
        particles(img, t, "snow", 40, (0, 0, CW, CH), col=(220, 230, 255), s=0.4)
        return img
    img = _pond_bg("bank")
    near = eio_(P.get("near", 0.0)); uk = P.get("under", 0.0)
    ux, uy = 470 - 40 * near, 760 + 560 * near ** 1.2; us = 0.55 + 1.9 * near ** 1.3
    if uk > 0:
        _under_ice(img, ux, uy, us, t, uk, P.get("scarf", 1.0), P.get("feyes", 0.0), reach=0.3 + 0.7 * near)
    cyy = uy - 150 * us * 0.42          # stomps land on its chest, behind the head, so the face stays readable
    _thump_rings(img, ux, cyy, us * 1.2, tl, P.get("thumps"))
    _cracks(img, ux, cyy, us * 1.2, P.get("crack", 0.0))
    dk = P.get("dadice", 0.0)
    if dk > 0:   # Dad out on the ice, testing it: small silhouette mid-pond with a long moon shadow
        walk = math.sin(tl * 3.0) * 6
        shapes(img, lambda d: d.polygon([(470, 830), (500, 828), (620, 880), (590, 884)], fill=(10, 13, 22, 255)), alpha=0.6 * dk, blur=3)
        shapes(img, lambda d: person(d, 480 + walk, 830, 220, kind="adult", fill=(5, 6, 10, 255), rim=(70, 90, 140, 255), side=1), alpha=dk)
    bk = P.get("beam", 0.0)
    dad = P.get("dad", 0.0)
    if dad > 0:
        hx, hy = 225, 1060
        if bk > 0:   # flashlight cone across the ice onto the shape
            add_layer(img, lambda d: d.polygon([(hx, hy - 6), (hx, hy + 6), (ux + 120 * us, uy + 20), (ux - 120 * us, uy - 20)], fill=(200, 205, 225)), 0.20 * bk, blur=14)
            glow(img, ux, uy - 20 * us, 120 * us, (230, 232, 245), 0.09 * bk, sy=0.4)   # 2026-12-11: was 0.22 at chest -> blew the body into a white blob
        def dadfig(d):
            (hx_, hy_), hr_ = person(d, 110, 1760, 1080, kind="adult", fill=(4, 5, 8, 255), rim=(60, 80, 130, 255), side=1, head_tilt=0.3 * bk)
            d.chord((hx_ - hr_ * 1.08, hy_ - hr_ * 1.45, hx_ + hr_ * 1.08, hy_ + hr_ * 0.55), 180, 360, fill=(4, 5, 8, 255))   # winter beanie
            d.ellipse((hx_ - hr_ * 0.3, hy_ - hr_ * 1.7, hx_ + hr_ * 0.3, hy_ - hr_ * 1.15), fill=(4, 5, 8, 255))
        shapes(img, dadfig, alpha=dad)
        if bk > 0: glow(img, hx, hy, 14, (255, 250, 235), 1.6 * bk)
        shapes(img, lambda d: d.polygon([(110, 1060), (215, 1060), (205, 1110), (120, 1110)], fill=(110, 20, 26, 255)), alpha=0.0)   # (Dad's scarf is gone: he lost it out here)
    def bank(d):   # the near bank: snow mound and dead reeds, foreground depth
        d.polygon([(0, 1380), (260, 1430), (520, 1500), (900, 1470), (900, 1600), (0, 1600)], fill=(34, 40, 58, 255))
        rng = np.random.default_rng(2)
        for i in range(26):
            x = rng.uniform(560, 900); h = rng.uniform(120, 300)
            d.line((x, 1500, x + rng.uniform(-30, 30), 1500 - h), fill=(8, 9, 14, 255), width=4)
    shapes(img, bank, blur=1)
    if P.get("skates", 0.0) > 0:   # your skates, already on the ice at the bottom edge
        shapes(img, lambda d: [d.rounded_rectangle((330, 1440, 450, 1640), 40, fill=(10, 10, 14, 255)), d.rounded_rectangle((470, 1450, 590, 1650), 40, fill=(10, 10, 14, 255))], alpha=P["skates"])
    storm_snow(img, t, 50, (0, 0, CW, CH), wind=0.15, s=0.45, near=2)
    fog(img, t, 0.06, (120, 140, 190), speed=5)
    return img


# ------------------------------------------------------------------ monthly photo album (2026-12-11, Reel 28 Monthly Photo)
from functools import lru_cache
MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
MONTH_NAMES = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]

def _stamp(img, txt, x, y, size=44):
    """Orange digital date stamp burned into a photo (old-camera look), with its own soft glow."""
    from PIL import ImageFont
    try: f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", size)
    except Exception: f = None
    add_layer(img, lambda d: d.text((x, y), txt, fill=(255, 140, 40), font=f, anchor="rs"), 0.35, blur=5)
    add_layer(img, lambda d: d.text((x, y), txt, fill=(255, 150, 60), font=f, anchor="rs"), 0.85)

@lru_cache(maxsize=40)
def _photo(kind, m=1, hand=0, empty=0):
    """A still flash photo (cached: photos don't move). One motivated source: the camera flash, so the foreground is lit
    warm-white and everything falls off into the dark with distance.
    kind 'drive': you at the end of the gravel driveway at dusk, pines behind; m = month 1..11, the pale thing one step closer each
    month (treeline -> fence -> halfway -> right behind you); hand=1 its long fingers on your shoulder.
    kind 'room': tonight's photo - you asleep in bed, shot from the doorway; the black window above the bed reflects the flash
    and the one holding the phone (the thing, eyeshine).
    empty=1 (drive): the same photo with the thing GONE (Monthly Photo Part 2: it left the pictures).
    kind 'behind': a flash photo taken from right behind you, in bed, a second ago: the back of your head, your phone glowing
    with this album, and its long pale fingers resting on your shoulder (you never felt them)."""
    rng = np.random.default_rng(40 + m)
    if kind == "drive":
        img = canvas((14, 18, 38), (20, 19, 23))
        glow(img, 450, 690, 560, (120, 80, 120), 0.30, sy=0.28)                  # last dusk glow behind the trees
        def land(d):
            r = np.random.default_rng(12)
            for i in range(30):
                x = r.uniform(-40, CW + 40); h = r.uniform(170, 360)
                d.polygon([(x, 705 - h), (x - h * 0.2, 712), (x + h * 0.2, 712)], fill=(7, 9, 13, 255))
            d.rectangle((0, 705, CW, CH), fill=(17, 18, 21, 255))
            d.polygon([(360, 705), (540, 705), (CW + 120, CH), (-120, CH)], fill=(36, 34, 36, 255))   # driveway widening toward us
            for i in range(9):                                                                         # fence along the left
                fx = 300 - i * 40; fy0 = 730 + i * 34; fh = 40 + i * 11
                d.rectangle((fx - 3 - i, fy0 - fh, fx + 3 + i, fy0), fill=(10, 10, 12, 255))
            d.line([(300 - k * 40, 730 + k * 34 - (40 + k * 11) * 0.7) for k in range(9)], fill=(10, 10, 12, 255), width=4)
        shapes(img, land)
        # gravel texture lit by the flash
        g = rng.random((CH - 705, CW)).astype(np.float32)
        ramp = np.linspace(0, 1, CH - 705, dtype=np.float32)[:, None] ** 1.5
        img[705:] += ((g > 0.93) * 0.06 * ramp)[..., None]
        u = (m - 1) / 10.0
        fy = 712 + (1470 - 712) * u ** 1.15; h = 150 + (1150 - 150) * u ** 1.3; x = 650 - 110 * u
        pale = 0.18 + 0.52 * u ** 1.2                                             # the flash catches it more as it gets closer
        col = tuple(int(c * pale) for c in (210, 208, 200)) + (255,)
        if not empty:
            res = {}
            shapes(img, lambda d: res.update(h=person(d, x, fy, h, kind="thing", tall=1.35, fill=col)), blur=max(0.6, 2.2 - 2 * u))
            (hx, hy), hr = res["h"]
            eyes(img, hx, hy, hr, k=0.55 + 0.45 * u, col=(255, 236, 205))             # flash eyeshine
        glow(img, 450, 1400, 560, (255, 235, 210), 0.42, sy=0.8)                       # flash falloff on the foreground
        kid = {}
        def you(d):
            kid.update(h=person(d, 430, 1560, 700, kind="child", fill=(150, 44, 42, 255)))     # you, red winter coat
        shapes(img, you, blur=0.6)
        (kx, ky), kr = kid["h"]
        shapes(img, lambda d: (d.ellipse((kx - kr * 0.9, ky - kr * 1.0, kx + kr * 0.9, ky + kr * 1.05), fill=(214, 176, 150, 255)),
                               d.chord((kx - kr * 1.02, ky - kr * 1.22, kx + kr * 1.02, ky + kr * 0.5), 180, 360, fill=(52, 36, 30, 255)),
                               d.arc((kx - kr * 0.35, ky + kr * 0.25, kx + kr * 0.35, ky + kr * 0.6), 30, 150, fill=(140, 90, 80, 255), width=3)), blur=0.8)
        glow(img, kx - kr * 0.3, ky - kr * 0.4, kr * 0.5, (255, 240, 220), 0.25)       # flash hot spot on your face
        if hand and not empty:
            def fingers(d):
                sx, sy = kx + kr * 1.6, ky + kr * 2.2
                for f in range(4):
                    a = math.radians(205 + f * 9); L = kr * (1.7 + 0.15 * (f % 2))
                    d.line([(sx + 60, sy - 90), (sx + f * 6, sy - 10 + f * 4), (sx + math.cos(a) * L, sy + 30 - math.sin(a) * L * 0.4 + f * 12)],
                           fill=(205, 202, 194, 255), width=9, joint="curve")
            shapes(img, fingers, blur=1.0)
        img *= np.clip(1.15 - ((np.mgrid[0:CH, 0:CW][1] - CW / 2) ** 2 / (CW * 0.75) ** 2
                               + (np.mgrid[0:CH, 0:CW][0] - CH * 0.6) ** 2 / (CH * 0.8) ** 2), 0.35, 1)[..., None]   # lens vignette
        _stamp(img, "01 %s '26" % MONTHS[m - 1], CW - 50, 1170)
    elif kind == "behind":
        img = canvas((9, 10, 15), (14, 12, 14))
        def roomb(d):
            d.rectangle((0, 0, CW, 900), fill=(36, 34, 40, 255))                            # wall behind the bed, in the flash
            d.rectangle((0, 900, CW, CH), fill=(26, 24, 28, 255))
            d.rounded_rectangle((-40, 860, CW + 40, CH + 40), 50, fill=(54, 60, 80, 255))   # duvet, blue
            for k in range(6):                                                              # duvet folds
                d.arc((-200 + k * 190, 900 + (k % 2) * 40, 160 + k * 190, 1300), 200, 330, fill=(40, 45, 62, 255), width=6)
            d.rounded_rectangle((80, 500, 820, 880), 60, fill=(64, 52, 44, 255))            # wooden headboard ahead of you
            d.rounded_rectangle((110, 530, 790, 850), 46, outline=(84, 70, 60, 255), width=8)
        shapes(img, roomb, blur=0.8)
        glow(img, 450, 780, 260, (150, 170, 230), 0.35)                                     # your phone's glow on the headboard
        def you(d):
            d.ellipse((240, 640, 660, 1110), fill=(30, 22, 20, 255))                       # back of your head (hair)
            d.polygon([(120, CH), (170, 1160), (300, 1060), (600, 1060), (730, 1160), (780, CH)], fill=(110, 36, 36, 255))   # red hoodie shoulders
            for k in range(14):                                                             # hair strands catching the flash
                x = 270 + k * 28; d.arc((x - 40, 660, x + 40, 1090), 250, 290, fill=(70, 54, 46, 255), width=3)
        shapes(img, you, blur=0.9)
        # the phone in your hands, peeking past the left of your head: tiny lit album grid
        def ph(d):
            d.rounded_rectangle((168, 990, 272, 1180), 14, fill=(20, 20, 24, 255))
            for r_ in range(4):
                for c_ in range(3):
                    d.rectangle((177 + c_ * 30, 1016 + r_ * 38, 201 + c_ * 30, 1046 + r_ * 38), fill=(120, 118, 125, 255))
        shapes(img, ph, blur=0.6)
        glow(img, 220, 1085, 80, (170, 190, 255), 0.35)
        if hand:   # its long fingers draped over your right shoulder from above/behind; grey-white, knuckles shaded, no blow-out
            def fingers(d):
                # wrist + back of the hand reaching in from the dark top right, tapering, rounded knuckle ridge
                d.polygon([(CW + 20, 640), (CW + 20, 780), (820, 930), (720, 1010), (640, 990), (690, 900), (800, 760)], fill=(128, 124, 120, 255))
                d.ellipse((630, 900, 800, 1030), fill=(136, 132, 127, 255))
                for f in range(4):
                    bx = 650 + f * 38; by = 975 + f * 10
                    pts = [(bx + 10, by), (bx - 2, by + 80), (bx - 20 - f * 3, by + 165), (bx - 40 - f * 5, by + 230 + (f % 2) * 20)]
                    d.line(pts, fill=(142, 138, 132, 255), width=30, joint="curve")
                    d.line([(p_[0] + 7, p_[1]) for p_ in pts], fill=(165, 160, 154, 255), width=8, joint="curve")      # flash catching one edge
                    d.arc((bx - 22, by + 66, bx + 14, by + 96), 200, 340, fill=(96, 92, 90, 255), width=4)              # knuckle crease
                    d.ellipse((bx - 54 - f * 5, by + 214 + (f % 2) * 20, bx - 28 - f * 5, by + 244 + (f % 2) * 20), fill=(104, 96, 94, 255))  # long nail
            shapes(img, fingers, blur=1.0)
            glow(img, 700, 1060, 140, (255, 240, 225), 0.10)
        glow(img, 450, 1200, 620, (255, 235, 210), 0.18, sy=0.8)                            # flash falloff, strongest close to the lens
        img *= np.clip(1.15 - ((np.mgrid[0:CH, 0:CW][1] - CW / 2) ** 2 / (CW * 0.75) ** 2
                               + (np.mgrid[0:CH, 0:CW][0] - CH * 0.6) ** 2 / (CH * 0.8) ** 2), 0.3, 1)[..., None]
        _stamp(img, "12 DEC '26  2:31 AM", CW - 50, 1170, 40)
    else:
        img = canvas((10, 11, 16), (16, 14, 15))
        def roomd(d):
            d.rectangle((0, 0, CW, 980), fill=(42, 40, 46, 255))                            # wall in the flash
            d.rectangle((470, 170, 840, 700), fill=(8, 9, 14, 255))                         # black window over the bed
            d.rectangle((470, 170, 840, 700), outline=(70, 66, 70, 255), width=14)
            d.line((655, 170, 655, 700), fill=(70, 66, 70, 255), width=10); d.line((470, 435, 840, 435), fill=(70, 66, 70, 255), width=10)
            d.rectangle((0, 980, CW, CH), fill=(30, 26, 28, 255))                           # floor
            d.rounded_rectangle((60, 820, 860, 1380), 40, fill=(58, 64, 84, 255))         # bed, blue duvet
            d.rounded_rectangle((90, 760, 430, 900), 40, fill=(150, 148, 146, 255))         # pillow
            d.ellipse((150, 720, 330, 880), fill=(52, 36, 30, 255))                         # your hair
            d.ellipse((190, 770, 320, 890), fill=(206, 170, 146, 255))                      # your sleeping face
            d.arc((215, 815, 255, 835), 10, 170, fill=(90, 60, 55, 255), width=4); d.arc((262, 815, 302, 835), 10, 170, fill=(90, 60, 55, 255), width=4)
            d.chord((40, 860, 880, 1180), 180, 360, fill=(66, 72, 94, 255))              # duvet over you
        shapes(img, roomd, blur=0.7)
        # the window reflects the room: the doorway behind the photographer, and the photographer (the thing holding Dad's phone)
        res = {}
        tmp = img.copy()   # the reflection lives only inside the glass
        shapes(tmp, lambda d: res.update(h=person(d, 640, 760, 470, kind="thing", tall=1.3, arms="down", fill=(150, 150, 152, 255))), alpha=0.75, blur=1.6)
        img[184:687, 484:827] = tmp[184:687, 484:827] * 0.9
        (hx, hy), hr = res["h"]
        glow(img, 600, 395, 16, (255, 255, 250), 3.0); glow(img, 600, 395, 70, (255, 245, 230), 0.6)   # its phone's flash in the glass
        eyes(img, hx, hy, hr, k=1.0, col=(255, 236, 205))
        glow(img, 330, 900, 520, (255, 235, 210), 0.10, sy=0.8)
        img *= np.clip(1.15 - ((np.mgrid[0:CH, 0:CW][1] - CW / 2) ** 2 / (CW * 0.75) ** 2
                               + (np.mgrid[0:CH, 0:CW][0] - CH * 0.55) ** 2 / (CH * 0.8) ** 2), 0.3, 1)[..., None]
        _stamp(img, "11 DEC '26  2:14 AM", CW - 50, 1170, 40)
    img += (rng.standard_normal((CH, CW, 1)).astype(np.float32) * 0.025)                # film grain, baked into the photo
    return np.clip(img, 0, 1)

@lru_cache(maxsize=40)
def _thumb(kind, m, hand, w, h, crop=False, empty=0):
    ph = _photo(kind, m, hand, empty)
    if crop:   # gallery tiles: centre-crop to the tile's aspect instead of squashing the photo
        ch = int(CW * h / w); y0 = max(0, min(CH - ch, int(CH * 0.62 - ch / 2))); ph = ph[y0:y0 + ch]
    return cv2.resize(ph, (w, h), interpolation=cv2.INTER_AREA)

def _album_chat(d, P, t, w, h, fs):
    """Album activity at the bottom of the screen: typing 0..1 = 'Dad is typing' with three pulsing dots;
    msg = a message bubble from Dad (wrapped), msgk 0..1 fades it in."""
    from PIL import ImageFont
    try: fs = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 27)
    except Exception: pass
    tk = P.get("typing", 0); mk = P.get("msgk", 1 if P.get("msg") else 0)
    if tk > 0 and not P.get("msg"):
        a = int(255 * min(1, tk * 2))
        Y = h - 240
        d.rounded_rectangle((70, Y - 78, 330, Y), 30, fill=(46, 48, 58, int(0.92 * a)))
        d.text((94, Y - 39), "Dad", fill=(150, 200, 255, a), font=fs, anchor="lm")
        for k in range(3):
            ph_ = (math.sin(t * 6 - k * 0.9) + 1) / 2
            r = 7 + 3 * ph_; cx = 180 + k * 34
            d.ellipse((cx - r, Y - 39 - r, cx + r, Y - 39 + r), fill=(200, 200, 210, int(a * (0.45 + 0.55 * ph_))))
    if P.get("msg") and mk > 0:
        import textwrap
        lines = textwrap.wrap(P["msg"], 22); a = int(255 * min(1, mk * 2))
        bh = 62 + 40 * len(lines)
        Y = h - 240
        d.rounded_rectangle((60, Y - bh, w - 50, Y), 30, fill=(46, 48, 58, int(0.95 * a)))
        d.text((84, Y - bh + 30), "Dad", fill=(150, 200, 255, a), font=fs, anchor="lm")
        for i, ln in enumerate(lines):
            d.text((84, Y - bh + 72 + 40 * i), ln, fill=(240, 240, 245, a), font=fs, anchor="lm")

def _album_screen(P, t, w=520, h=1000):
    """The phone screen: view 'grid' = the shared album 'Driveway 2026' (12 monthly thumbnails, sel = highlighted month,
    new 0..1 = tonight's December photo uploads into the empty last cell); view 'photo' = one photo full width with its header."""
    from PIL import ImageFont
    scr = np.zeros((h, w, 3), np.float32) + np.array((0.035, 0.035, 0.045), np.float32)
    try: fb = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 30); fs = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 21)
    except Exception: fb = fs = None
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    if P.get("view", "grid") == "grid":
        d.text((24, 40), "Driveway 2026", fill=(240, 240, 245), font=fb); d.text((24, 84), "Shared album \u00b7 Dad", fill=(150, 155, 170), font=fs)
        tw = (w - 24 * 2 - 8 * 2) // 3; th = int(tw * 1.15)
        sel = P.get("sel", -1); nk = P.get("new", 0)
        for i in range(12):
            r_, c_ = divmod(i, 3); x = 24 + c_ * (tw + 8); y = 125 + r_ * (th + 8)
            if y + th > h: break
            if i < 11:
                scr[y:y + th, x:x + tw] = _thumb("drive", i + 1, int(i == 10), tw, th, True, int(P.get("cleared", 0) > 0.5))
            else:
                scr[y:y + th, x:x + tw] = 0.09
                nkind = P.get("newkind", "room")
                if nk > 0: scr[y:y + th, x:x + tw] = scr[y:y + th, x:x + tw] * (1 - nk) + _thumb(nkind, 12, int(nkind == "behind"), tw, th, True) * nk
                else: d.text((x + tw / 2, y + th / 2), "+", fill=(120, 120, 130), font=fb, anchor="mm")
            d.text((x + 8, y + th - 10), MONTHS[i], fill=(255, 255, 255, 230), font=fs, anchor="ls")
            if abs(sel - i) < 0.5: d.rectangle((x - 3, y - 3, x + tw + 3, y + th + 3), outline=(255, 255, 255, 255), width=4)
        if nk > 0:
            d.rounded_rectangle((20, 8, w - 20, 78), 22, fill=(40, 42, 52, int(235 * min(1, nk * 2))))
            d.text((w / 2, 43), "Dad added 1 photo \u00b7 now", fill=(240, 240, 245, int(255 * min(1, nk * 2))), font=fs, anchor="mm")
        _album_chat(d, P, t, w, h, fs)
    else:
        kind = P.get("kind", "drive"); m = int(round(P.get("m", 1)))
        ph = int(w * CH / CW)
        y0 = 120
        scr[y0:y0 + ph] = _thumb(kind, m, int(P.get("hand", 0)), w, ph, False, int(P.get("empty", 0) > 0.5))[:max(0, min(ph, h - y0))]
        dk = P.get("deleted", 0)
        if dk > 0: scr[y0:y0 + ph] *= (1 - dk)                                            # the deleted photo fades to black
        title = {"room": "Tonight", "behind": "Just now"}.get(kind) or MONTH_NAMES[m - 1] + " 1"
        d.text((24, 36), title, fill=(240, 240, 245), font=fb)
        d.text((24, 78), "Added by Dad" + {"room": " \u00b7 2 min ago", "behind": " \u00b7 1 sec ago"}.get(kind, ""), fill=(150, 155, 170), font=fs)
        sk = P.get("sheet", 0)
        if sk > 0:   # iOS-style action sheet sliding up: Delete Photo (red) / Cancel; press = the red row lights up
            e = 1 - (1 - min(1, sk)) ** 3; yb = h - 20 - 250 * e + 250
            pr = P.get("press", 0)
            d.rectangle((0, 0, w, h), fill=(0, 0, 0, int(110 * e)))
            d.rounded_rectangle((18, yb - 250, w - 18, yb - 120), 22, fill=(int(48 + 60 * pr), 46, 52, 245))
            d.text((w / 2, yb - 185), "Delete Photo", fill=(255, 80, 70), font=fb, anchor="mm")
            d.rounded_rectangle((18, yb - 105, w - 18, yb - 20), 22, fill=(48, 48, 54, 245))
            d.text((w / 2, yb - 62), "Cancel", fill=(120, 170, 255), font=fb, anchor="mm")
        _album_chat(d, P, t, w, h, fs)
    a = np.asarray(lay, np.float32) / 255
    scr = scr * (1 - a[..., 3:4]) + a[..., :3] * a[..., 3:4]
    return scr

def sc_photos(P, t):
    """Your phone at night, scrolling Dad's shared album 'Driveway 2026' (Reel 28 Monthly Photo). Same hand-held phone as the
    video call (one source: the screen). Params: view grid|photo, sel, new (grid); kind drive|room, m, hand (photo);
    glare 0..1 = a slow screen reflection sheen; flashk 0..1 = a camera flash going off behind YOU (white bloom from the top)."""
    sway = math.sin(t * 0.9) * 4; bob = math.sin(t * 1.3) * 3
    x0, y0, x1, y1 = 170 + sway, 190 + bob, 730 + sway, 1370 + bob
    V = _vc_static(); dx, dy = int(round(sway)), int(round(bob))
    img = V["bg"].copy()
    _vc_over(img, V["body"], dx, dy); img += _vc_shift(V["outline"], dx, dy)          # phone body + rim (cached, shifted)
    scr = _album_screen(P, t)
    sx, sy = int(x0 + 20), int(y0 + 90)
    sh_, sw_ = min(scr.shape[0], CH - sy), min(scr.shape[1], CW - sx)
    img[sy:sy + sh_, sx:sx + sw_] = scr[:sh_, :sw_]
    gk = P.get("glare", 0.5)
    if gk > 0:   # a slow diagonal sheen sliding over the glass
        gx = x0 + ((t * 70) % 900) - 200
        add_layer(img, lambda d: d.polygon([(gx, y0), (gx + 90, y0), (gx - 260, y1), (gx - 350, y1)], fill=(255, 255, 255)), 0.035 * gk, blur=30)
    glow(img, (x0 + x1) / 2, (y0 + y1) / 2, 520, (150, 150, 170), 0.18)
    glow(img, (x0 + x1) / 2, y1 + 120, 300, (150, 150, 170), 0.15, sy=0.4)
    def hands(d):
        d.polygon([(0, CH), (0, 1180), (x0 - 10, y1 - 260), (x0 + 60, y1 - 200), (x0 + 90, y1 + 40), (300, CH)], fill=(10, 9, 11, 255))
        d.polygon([(CW, CH), (CW, 1180), (x1 + 10, y1 - 260), (x1 - 60, y1 - 200), (x1 - 90, y1 + 40), (600, CH)], fill=(10, 9, 11, 255))
        d.ellipse((x0 + 20, y1 - 250, x0 + 110, y1 - 160), fill=(10, 9, 11, 255)); d.ellipse((x1 - 110, y1 - 250, x1 - 20, y1 - 160), fill=(10, 9, 11, 255))
    shapes(img, hands, blur=2.5)
    add_layer(img, lambda d: (d.arc((x0 + 20, y1 - 250, x0 + 110, y1 - 160), 180, 320, fill=(130, 130, 160), width=5),
                              d.arc((x1 - 110, y1 - 250, x1 - 20, y1 - 160), 220, 360, fill=(130, 130, 160), width=5)), 0.6, blur=3)
    shapes(img, lambda d: d.polygon([(0, 1480), (CW, 1440), (CW, CH), (0, CH)], fill=(18, 20, 34, 255)), blur=8)   # duvet edge
    fk = P.get("flashk", 0)
    if fk > 0:
        glow(img, CW / 2, -60, 520, (255, 250, 240), 1.2 * fk, sy=0.8)   # a flash from behind you: bright edge, not a white-out
    particles(img, t, "dust", 30, (0, 0, CW, CH), seed=23, col=(170, 170, 200), s=0.3)
    fog(img, t, 0.03)
    return img


# ------------------------------------------------------------------ tree (Reel 30 Pickle, 2026-12-11)
TREE_CX, TREE_TOP, TREE_BASE, TREE_HW = 360, 230, 1235, 330

def _tree_half(y):
    """Half-width of the tree at height y (tiered: each tier flares out then steps in)."""
    u = (y - TREE_TOP) / (TREE_BASE - TREE_TOP)
    if u < 0: return 0.0
    tiers = 6; f = (u * tiers) % 1.0
    return TREE_HW * (0.12 + 0.88 * u) * (0.78 + 0.22 * f)

@lru_cache(maxsize=1)
def _tree_static():
    """Cached layers of the living-room tree scene: room + floor + tree body (tiered, needle texture, hollow dark core,
    ornaments) + armchair. Returns (base RGB, tree RGBA) as float32 arrays. Only lights, pickle, arm, eyes, Dad and snow move."""
    img = room((14, 16, 26), (6, 7, 12), (11, 10, 13))
    glow(img, TREE_CX, 900, 520, (255, 150, 90), 0.16)                      # warm tree light on the wall
    glow(img, TREE_CX, TREE_BASE + 40, 380, (255, 160, 100), 0.20, sy=0.25) # pooled on the floor
    rng = np.random.default_rng(11)
    lay = Image.new("RGBA", (CW, CH), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    # tiers, back to front: jagged drooping skirts
    for i in range(7):
        y0 = TREE_TOP + i * (TREE_BASE - TREE_TOP) / 6.6; y1 = min(TREE_BASE, y0 + (TREE_BASE - TREE_TOP) / 4.2)
        hw = _tree_half(y1 - 1)
        pts = [(TREE_CX, y0)]
        n = 9
        for j in range(n + 1):
            x = TREE_CX + hw - 2 * hw * j / n
            pts.append((x + rng.uniform(-12, 12), y1 + (18 if j % 2 == 0 else -6) + rng.uniform(-8, 8)))
        g = 13 + i * 1.2
        d.polygon(pts, fill=(int(g * 0.45), int(g), int(g * 0.62), 255))
    # needle texture: short angled strokes, lighter on the left (lamp side) edges
    for _ in range(5200):
        y = rng.uniform(TREE_TOP + 20, TREE_BASE); hw = _tree_half(y)
        if hw < 6: continue
        x = TREE_CX + rng.uniform(-hw, hw)
        edge = abs(x - TREE_CX) / hw
        L = rng.uniform(8, 20); a = rng.uniform(0.3, 1.0) * (1 if x > TREE_CX else -1)
        c = int(16 + 26 * edge * rng.uniform(0.5, 1.0))
        d.line((x, y, x + L * a, y + L * 0.55), fill=(int(c * 0.5), c, int(c * 0.66), 255), width=2)
    # hollow dark core where the trunk is (something can hide in it)
    core = Image.new("L", (CW, CH), 0); ImageDraw.Draw(core).polygon([(TREE_CX, 430), (TREE_CX - 120, 1180), (TREE_CX + 120, 1180)], fill=255)
    core = np.asarray(core.filter(ImageFilter.GaussianBlur(40)), np.float32) / 255
    a = np.asarray(lay, np.float32) / 255
    a[..., :3] *= (1 - 0.75 * core[..., None])
    # trunk + stand + presents underneath
    base = img
    m = a[..., 3:4]; base[:] = base * (1 - m) + a[..., :3] * m
    shapes(base, lambda d: (d.rectangle((TREE_CX - 22, TREE_BASE - 40, TREE_CX + 22, TREE_BASE + 15), fill=(14, 9, 7, 255)),
                            d.ellipse((TREE_CX - 90, TREE_BASE, TREE_CX + 90, TREE_BASE + 34), fill=(40, 10, 12, 255))))
    gift_pile(base, [(80, 1190, 230, 1290), (230, 1225, 330, 1300), (440, 1200, 590, 1300), (500, 1140, 580, 1200)], lit=0.9)
    # glass ornaments: a dark ball + coloured body + one specular highlight from the lights
    orn = []
    for _ in range(16):
        y = rng.uniform(TREE_TOP + 120, TREE_BASE - 80); hw = _tree_half(y) * 0.85
        x = TREE_CX + rng.uniform(-hw, hw); r = rng.uniform(12, 18)
        col = [(150, 20, 30), (20, 60, 150), (170, 130, 30), (120, 120, 140)][len(orn) % 4]
        orn.append((x, y, r, col))
    for x, y, r, col in orn:
        shapes(base, lambda d, x=x, y=y, r=r, col=col: (d.line((x, y - r - 10, x, y - r), fill=(60, 55, 40, 255), width=2),
                                                         d.ellipse((x - r, y - r, x + r, y + r), fill=col + (255,))))
        glow(base, x - r * 0.35, y - r * 0.35, r * 0.18, (255, 235, 210), 1.4)
        glow(base, x, y, r * 1.6, col, 0.15)
    # armchair at right (Dad sits in it): high back, arm, seat; rim of warm light on its left edge
    def chair(d):
        d.rounded_rectangle((610, 860, 900, 1330), 60, fill=(12, 10, 14, 255))
        d.rounded_rectangle((570, 1080, 680, 1360), 40, fill=(15, 12, 16, 255))
        d.rectangle((560, 1330, 900, 1400), fill=(8, 7, 9, 255))
    shapes(base, chair, blur=1.0)
    add_layer(base, lambda d: d.arc((570, 1080, 680, 1360), 150, 230, fill=(255, 150, 100), width=5), 0.35, blur=3)
    # string of lights: positions spiral down the tiers (stored for per-frame glow)
    lights = []
    for k in range(70):
        u = k / 70; y = TREE_TOP + 40 + u * (TREE_BASE - TREE_TOP - 80)
        hw = _tree_half(y) * 0.92; x = TREE_CX + hw * math.sin(u * 2 * math.pi * 5.5)
        if math.cos(u * 2 * math.pi * 5.5) < -0.35: continue    # behind the tree
        lights.append((x, y))
    return base, tuple(lights)

def _pickle_xy(py):
    y = TREE_TOP + 110 + py * (TREE_BASE - TREE_TOP - 210)
    x = TREE_CX + _tree_half(y) * 0.42
    return x, y

def _pickle(img, x, y, sway, k=1.0, glint=1.0, sc=1.35):
    """The glass pickle ornament: a long bumpy green gherkin hanging from a gold cap, lit green glass with a hot highlight."""
    ang = 0.12 * sway
    def p(d):
        d.line((x, y - 70 * sc, x, y - 52 * sc), fill=(150, 130, 60, 255), width=3)
        pts = []
        for i in range(25):
            v = i / 24; yy = y - 50 * sc + v * 110 * sc
            w = sc * (20 * math.sin(math.pi * (0.08 + 0.84 * v)) + 2.5 * math.sin(v * 31))
            pts.append((x + w + ang * (yy - y + 50), yy))
        for i in range(24, -1, -1):
            v = i / 24; yy = y - 50 * sc + v * 110 * sc
            w = sc * (20 * math.sin(math.pi * (0.08 + 0.84 * v)) + 2.5 * math.cos(v * 27))
            pts.append((x - w + ang * (yy - y + 50), yy))
        d.polygon(pts, fill=(46, 120, 40, 255))
        d.rounded_rectangle((x - 10 * sc, y - 58 * sc, x + 10 * sc, y - 46 * sc), 3, fill=(190, 160, 70, 255))
    shapes(img, p, alpha=k, blur=0.6)
    for i in range(5):   # bumps catching light
        glow(img, x - 8 * sc + ang * (i * 20), y + (-30 + i * 18) * sc, 3.5 * sc, (170, 255, 150), 0.9 * k)
    glow(img, x - 9 * sc, y - 22 * sc, 6 * sc, (235, 255, 220), 1.6 * k * glint, sy=2.2)
    glow(img, x, y + 5, 60, (90, 220, 90), 0.20 * k * glint)

def sc_tree(P, t):
    """Living-room Christmas tree at night, Dad asleep in the armchair beside it, snow in the window behind.
    py 0..1 = where the glass pickle hangs (0 by the star, 1 lowest branch); pk 0..1 pickle visible; arm 0..1 = a long pale arm
    slides out of the dark core and its fingers close around the pickle; teyes 0..1 = two eyes deep in the branches; lights 0..1;
    dad 0..1 (asleep in the chair, chest rising with the snore); dadeyes 0..1; sway 0..1 = ornaments + pickle swing (it moved)."""
    base, lights = _tree_static()
    img = base.copy()
    window(img, 600, 220, 840, 640, t, moon=0.8, snow=True)
    glow(img, 720, 430, 260, (120, 150, 230), 0.10)
    li = P.get("lights", 1.0)
    cols = [(255, 70, 50), (255, 200, 80), (80, 190, 255), (120, 255, 130)]
    lrun = P.get("lightsrun", None)   # Glass Pickle P3: lights come back on one branch at a time, top -> bottom (0..1 = how far down)
    for i, (x, y) in enumerate(lights):
        k = li * (0.62 + 0.38 * math.sin(t * 2.3 + i * 1.9))
        if lrun is not None:
            k *= float(np.clip(((TREE_TOP + lrun * (TREE_BASE - TREE_TOP + 60)) - y) / 40.0, 0, 1))
        glow(img, x, y, 6, cols[i % 4], 1.7 * k); glow(img, x, y, 34, cols[i % 4], 0.16 * k)
    if "star" in P:   # Only Dad Knows #2 (2026-12-14): a real 5-point star; starflip 0..1 turns it point-down
        sk = P.get("star", 1.0); fl = P.get("starflip", 0.0)
        if sk > 0:
            ang0 = -math.pi / 2 + math.pi * fl
            sxc, syc = TREE_CX, TREE_TOP - 18
            pts = [(sxc + (40 if i % 2 == 0 else 16) * math.cos(ang0 + i * math.pi / 5), syc + (40 if i % 2 == 0 else 16) * math.sin(ang0 + i * math.pi / 5)) for i in range(10)]
            shapes(img, lambda d: d.polygon(pts, fill=(230, 190, 90, 255)), alpha=sk, blur=0.8)
            glow(img, sxc, syc, 18, (255, 220, 140), 1.2 * li * sk); glow(img, sxc, syc, 90, (255, 200, 120), 0.3 * li * sk)
    else:
        glow(img, TREE_CX, TREE_TOP - 6, 16, (255, 220, 140), 1.6 * li); glow(img, TREE_CX, TREE_TOP - 6, 90, (255, 200, 120), 0.3 * li)   # star
    # Dad asleep in the chair: head tipped back against the wing, hands on his chest, chest rising slowly
    dk = P.get("dad", 1.0)
    if dk > 0:
        br = 6 * math.sin(t * 1.4)
        def dad(d):
            d.rounded_rectangle((640, 985 - br, 880, 1235), 70, fill=(58, 20, 24, 255))   # red flannel torso
            for yy in range(1005, 1230, 34): d.line((650, yy - br, 875, yy - br), fill=(30, 10, 14, 255), width=5)   # check lines
            for xx in range(665, 880, 40): d.line((xx, 995 - br, xx, 1230), fill=(30, 10, 14, 255), width=5)
            d.rounded_rectangle((650, 1180, 900, 1330), 40, fill=(24, 24, 34, 255))         # jeans
            d.ellipse((680, 890, 790, 1010), fill=(62, 44, 38, 255))                         # head tipped back on the wing
            d.chord((680, 930, 790, 1030), 0, 180, fill=(26, 18, 16, 255))                   # beard
            d.ellipse((664, 925, 694, 965), fill=(70, 50, 42, 255))                          # nose toward the tree
            d.arc((700, 930, 730, 950), 20, 160, fill=(20, 14, 12, 255), width=3)            # closed eye
            d.ellipse((690, 1070 - br, 760, 1120 - br), fill=(88, 62, 52, 255)); d.ellipse((745, 1080 - br, 815, 1130 - br), fill=(88, 62, 52, 255))  # hands
        shapes(img, dad, alpha=dk, blur=1.0)
        add_layer(img, lambda d: d.arc((664, 890, 790, 1010), 120, 250, fill=(255, 160, 110), width=6), 0.6 * dk * li, blur=2)
        add_layer(img, lambda d: d.arc((640, 985 - br, 880, 1235), 160, 230, fill=(255, 140, 100), width=7), 0.4 * dk * li, blur=3)
        glow(img, 700, 960, 90, (255, 150, 100), 0.10 * dk * li)
        if P.get("dadeyes", 0) > 0:
            for ex in (715, 745):
                glow(img, ex, 940, 3.5, (255, 245, 225), 1.8 * P["dadeyes"] * dk)
    # Only Dad Knows #2: something tall enough to reach the star without a ladder, standing left of the tree.
    # tall 0..1 (visible), tall_eyes 0..1, reach 0..1 (its long arm rises to the star), tall_x (centre x)
    tk = P.get("tall", 0)
    if tk > 0:
        fx0 = P.get("tall_x", 150); rch = P.get("reach", 0.0)
        hx, hy = fx0, 168
        shx, shy = fx0 + 20, 300
        tx = shx + (TREE_CX - 30 - shx) * rch; ty = shy + 260 * (1 - rch) + (TREE_TOP - 10 - shy) * rch
        def tall(d):
            d.ellipse((hx - 34, hy - 48, hx + 34, hy + 52), fill=(14, 12, 18, 255))                       # long head
            d.polygon([(hx - 12, hy + 40), (hx + 12, hy + 40), (hx + 16, shy - 10), (hx - 16, shy - 10)], fill=(14, 12, 18, 255))   # neck
            d.polygon([(fx0 - 46, shy - 14), (fx0 + 46, shy - 14), (fx0 + 34, 900), (fx0 - 34, 900)], fill=(14, 12, 18, 255))       # torso
            d.polygon([(fx0 - 32, 890), (fx0 - 6, 890), (fx0 - 14, 1330), (fx0 - 40, 1330)], fill=(12, 10, 16, 255))              # legs
            d.polygon([(fx0 + 6, 890), (fx0 + 32, 890), (fx0 + 38, 1330), (fx0 + 12, 1330)], fill=(12, 10, 16, 255))
            d.line([(fx0 - 40, shy), (fx0 - 70, 620), (fx0 - 60, 980)], fill=(14, 12, 18, 255), width=14)                         # hanging arm
            d.line([(shx + 20, shy), ((shx + tx) / 2 + 10, (shy + ty) / 2 - 30 * rch), (tx, ty)], fill=(14, 12, 18, 255), width=13)   # reaching arm
            for j in range(4):
                d.line([(tx, ty), (tx + 18 + 6 * j, ty - 30 + 14 * j)], fill=(14, 12, 18, 255), width=5)
        glow(img, fx0 - 10, 560, 300, (255, 150, 90), 0.55 * tk * li)        # tree lights wash the wall behind it, so the silhouette reads
        glow(img, fx0, 200, 170, (255, 170, 120), 0.35 * tk * li)
        shapes(img, tall, alpha=tk, blur=1.2)
        add_layer(img, lambda d: d.line([(fx0 + 44, shy), (fx0 + 34, 900), (fx0 + 38, 1330)], fill=(255, 170, 110), width=6), 0.9 * tk * li, blur=3)   # tree-light rim
        add_layer(img, lambda d: d.arc((hx - 34, hy - 48, hx + 34, hy + 52), 290, 70, fill=(255, 170, 110), width=6), 0.9 * tk * li, blur=2)
        if P.get("tall_eyes", 0) > 0:
            eyes(img, hx, hy, 40, P["tall_eyes"] * tk)
    # eyes deep in the tree
    te = P.get("teyes", 0)
    if te > 0:
        ey = P.get("ey", 760)
        y0 = int(ey - 200); yy, xx = np.mgrid[y0:y0 + 400, TREE_CX - 220:TREE_CX + 220].astype(np.float32)
        g = np.exp(-(((xx - TREE_CX) / 110) ** 2 + ((yy - ey) / 80) ** 2))   # a soft pocket of dark around the face
        img[y0:y0 + 400, TREE_CX - 220:TREE_CX + 220] *= (1 - 0.6 * te * g)[..., None]
        eyes(img, TREE_CX - 6, ey, 64, te)
    # the pickle + the arm that holds it
    sway = P.get("sway", 0) * math.sin(t * 7)
    px, pyy = _pickle_xy(P.get("py", 0.9))
    arm = P.get("arm", 0)
    if arm > 0:
        sx, sy = TREE_CX - 10, pyy - 40                       # shoulder hidden in the dark core
        ex, ey2 = sx + (px - sx) * arm, pyy - 10 + 30 * (1 - arm)
        def armf(d):
            n = 14; top, bot = [], []
            for i in range(n + 1):
                v = i / n; x = sx + (ex - sx) * v; y = sy + (ey2 - sy) * v - 18 * math.sin(math.pi * v)
                w = 11 - 5 * v
                top.append((x, y - w)); bot.append((x, y + w))
            d.polygon(top + bot[::-1], fill=(150, 150, 158, 255))
            if arm > 0.85:   # long fingers curling round the pickle
                for j, dy in enumerate((-40, -16, 8, 32)):
                    d.line([(ex - 4, ey2 + dy * 0.3), (px + 26, pyy + dy), (px + 34, pyy + dy + 14)], fill=(160, 160, 168, 255), width=6)
        _pickle(img, px, pyy, sway, P.get("pk", 1.0))
        lay = Image.new("RGBA", (CW, CH), (0, 0, 0, 0)); armf(ImageDraw.Draw(lay))
        a = cv2.GaussianBlur(np.asarray(lay, np.float32) / 255, (0, 0), 1.4)
        ramp = np.clip((np.arange(CW, dtype=np.float32) - sx) / 110.0, 0, 1)[None, :, None]   # the arm comes out of the dark
        m = a[..., 3:4] * ramp; lit = 0.55 + 0.45 * ramp                                      # and catches more light near the hand
        img[:] = img * (1 - m) + a[..., :3] * lit * m
        add_layer(img, lambda d: d.line([(sx + (ex - sx) * v, sy + (ey2 - sy) * v - 18 * math.sin(math.pi * v) - 13 + 6 * v) for v in np.linspace(0, 1, 12)],
                                        fill=(255, 190, 150), width=4), 0.5, blur=2)   # tree-light rim on the top of the arm
    else:
        _pickle(img, px, pyy, sway, P.get("pk", 1.0))
    # Glass Pickle P3 (2026-12-16): the HIDING view. hide 0..1 = we are crouched BEHIND Dad's armchair: its back fills the lower right
    # foreground (rim-lit by the tree on its left edge), Dad crouched beside us peeking round the corner, finger to his lips (dadhide 0..1,
    # dadlook 0..1 = his eye glint). curl 0..1 = long pale fingers curl over the top edge of the chair back, right above our heads.
    hk = P.get("hide", 0)
    if hk > 0:
        CX0, CY0 = 470, 1040
        def fgchair(d):
            d.rounded_rectangle((CX0, CY0, CW + 60, CH + 80), 110, fill=(9, 8, 11, 255))
            for yy in range(CY0 + 120, CH, 95): d.line((CX0 + 40, yy, CW, yy + 8), fill=(13, 11, 15, 255), width=3)   # upholstery seams
        shapes(img, fgchair, alpha=hk, blur=1.5)
        add_layer(img, lambda d: d.arc((CX0, CY0, CX0 + 260, CY0 + 260), 180, 265, fill=(255, 150, 100), width=7), 0.55 * hk * li + 0.12 * hk, blur=3)
        add_layer(img, lambda d: d.line((CX0 + 2, CY0 + 120, CX0 + 6, CH), fill=(255, 140, 90), width=6), 0.35 * hk * li + 0.08 * hk, blur=4)
        dh = P.get("dadhide", 0) * hk
        if dh > 0:
            hx, hy = CX0 + 30, CY0 + 260
            def dadc(d):
                d.ellipse((hx - 70, hy - 75, hx + 60, hy + 70), fill=(48, 34, 30, 255))                 # head, peeking round the chair
                d.chord((hx - 70, hy - 20, hx + 58, hy + 95), 0, 180, fill=(24, 17, 15, 255))           # beard
                d.ellipse((hx - 92, hy - 10, hx - 58, hy + 30), fill=(58, 42, 36, 255))                 # nose toward the tree
                d.rounded_rectangle((hx - 60, hy + 70, hx + 80, hy + 330), 50, fill=(50, 17, 21, 255))  # red flannel shoulder
                d.rounded_rectangle((hx - 104, hy + 18, hx - 84, hy + 100), 10, fill=(80, 58, 48, 255)) # finger to his lips
                d.ellipse((hx - 118, hy + 80, hx - 70, hy + 140), fill=(80, 58, 48, 255))               # hand
            shapes(img, dadc, alpha=dh, blur=1.0)
            add_layer(img, lambda d: d.arc((hx - 70, hy - 75, hx + 60, hy + 70), 130, 250, fill=(255, 160, 110), width=6), 0.7 * dh * li + 0.15 * dh, blur=2)
            if P.get("dadlook", 0) > 0:
                glow(img, hx - 44, hy - 18, 4.5, (255, 245, 225), 2.0 * P["dadlook"] * dh)
        ck = P.get("curl", 0) * hk
        if ck > 0:
            TY = 862   # top edge of the chair back (the part we see above us)
            def tfingers(d):
                for j, fx in enumerate((662, 700, 738, 774)):
                    L = (95 + 22 * (1 - abs(j - 1.5) / 1.5)) * ck          # middle fingers longest
                    pts = []
                    for v in np.linspace(0, 1, 9):                            # tapered, slightly hooked finger hanging toward us
                        x = fx + 10 * math.sin(v * 1.6) * ck; y = TY - 14 + L * v; w = 10 - 5.5 * v
                        pts.append((x - w, y, x + w, y))
                    d.polygon([(q[0], q[1]) for q in pts] + [(q[2], q[3]) for q in pts[::-1]], fill=(128, 128, 136, 255))
                    d.ellipse((fx - 12, TY - 22, fx + 12, TY + 2), fill=(140, 140, 148, 255))   # knuckle on the top edge
                    d.line([(fx - 6, TY + L * 0.35), (fx + 6, TY + L * 0.35)], fill=(90, 90, 98, 255), width=2)   # joint crease
            shapes(img, tfingers, alpha=min(1.0, ck * 1.4), blur=1.2)
            add_layer(img, lambda d: d.arc((650, TY - 26, 790, TY + 10), 200, 340, fill=(255, 190, 150), width=3), 0.45 * ck * li, blur=2)
    particles(img, t, "dust", 26, (0, 0, CW, CH), seed=31, col=(255, 210, 170), s=0.25)
    fog(img, t, 0.035, (200, 160, 140))
    img[:] = img * (0.45 + 0.55 * li) if li < 1 else img
    return img


# ------------------------------------------------------------------ landline (Reel 31 Two Rings, 2026-12-11)
_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
LL_PX, LL_PY = 250, 600          # wall phone centre

@lru_cache(maxsize=2)
def _ll_static():
    """Kitchen corner at night (static, cached): wall, counter, answering machine, wall phone body, the doorway into the living room
    with the couch. Returns (img, mom_layer) where mom_layer = RGBA of Mom asleep on the couch (composited with alpha per frame)."""
    img = room((15, 17, 24), (6, 7, 10), (9, 9, 11))
    # living room seen through the doorway: dark blue room, couch against the far wall
    x0, y0, x1, y1 = 520, 330, 860, FLOORY
    img[y0:y1, x0:x1] = canvas((10, 13, 26), (4, 5, 10))[y0:y1, x0:x1]
    def far(d):
        d.rectangle((x0, 1010, x1, y1), fill=(7, 8, 12, 255))                                  # far floor
        d.rounded_rectangle((x0 - 10, 880, x1 + 30, 1060), 30, fill=(16, 18, 30, 255))          # couch back + seat
        d.rounded_rectangle((x0 + 4, 840, x0 + 80, 1060), 26, fill=(18, 20, 34, 255))           # armrest (her head end)
        d.rectangle((x0 + 120, 330, x0 + 230, 520), outline=(20, 24, 40, 255), width=6)        # picture frame on the far wall
    shapes(img, far)
    # kitchen wall: counter + cabinets on the left, the doorway frame
    def kit(d):
        d.rectangle((0, 900, 500, 960), fill=(20, 19, 22, 255)); d.rectangle((0, 960, 500, FLOORY), fill=(11, 11, 13, 255))
        for cx in (20, 180, 340): d.rectangle((cx, 990, cx + 140, 1200), outline=(17, 16, 19, 255), width=5)
        d.rectangle((x0 - 26, y0 - 26, x0, y1), fill=(12, 11, 13, 255)); d.rectangle((x1, y0 - 26, x1 + 26, y1), fill=(12, 11, 13, 255))
        d.rectangle((x0 - 26, y0 - 26, x1 + 26, y0), fill=(12, 11, 13, 255))
        # answering machine on the counter under the phone
        d.rounded_rectangle((150, 820, 390, 902), 10, fill=(14, 14, 17, 255))
        d.rectangle((200, 838, 300, 878), fill=(8, 8, 10, 255))                                 # tape window
        for i in range(4): d.ellipse((318 + i * 15, 850, 328 + i * 15, 860), fill=(30, 30, 34, 255))
        # wall phone: cream body, keypad, LCD bezel, the hook
        px, py = LL_PX, LL_PY
        d.rounded_rectangle((px - 95, py - 170, px + 95, py + 150), 22, fill=(118, 108, 92, 255))
        d.rounded_rectangle((px - 70, py - 140, px + 70, py - 60), 8, fill=(30, 34, 28, 255))    # LCD bezel
        for r in range(4):
            for c in range(3):
                bx, by = px - 48 + c * 48, py - 20 + r * 38
                d.rounded_rectangle((bx - 17, by - 12, bx + 17, by + 12), 5, fill=(140, 130, 112, 255), outline=(90, 82, 70, 255), width=2)
    shapes(img, kit, blur=0.8)
    # Mom asleep on the couch, lying along it, head on the armrest, blanket to her shoulders, face turned up into the TV light
    lay = Image.new("RGBA", (CW, CH), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((x0 + 70, 880, x1 + 10, 975), 40, fill=(74, 62, 92, 255))                # blanket over her
    for fx_ in (640, 700, 770): d.arc((fx_ - 40, 900, fx_ + 40, 990), 200, 330, fill=(52, 44, 66, 255), width=4)   # folds
    d.ellipse((x0 + 92, 870, x0 + 172, 960), fill=(74, 62, 92, 255))                             # shoulder under the blanket
    d.ellipse((x0 + 20, 815, x0 + 120, 915), fill=(20, 14, 13, 255))                             # hair spread on the armrest
    d.ellipse((x0 + 40, 832, x0 + 116, 912), fill=(96, 80, 76, 255))                             # face
    d.arc((x0 + 60, 862, x0 + 80, 874), 20, 160, fill=(40, 30, 28, 255), width=3)                # closed eyes
    d.arc((x0 + 86, 862, x0 + 106, 874), 20, 160, fill=(40, 30, 28, 255), width=3)
    d.chord((x0 + 22, 812, x0 + 120, 880), 180, 360, fill=(22, 15, 14, 255))                     # fringe
    mom = cv2.GaussianBlur(np.asarray(lay, np.float32) / 255, (0, 0), 1.2)
    return img, mom

def _ll_handset(d, px, py, dx, dy):
    """The handset hanging on the side hook (drawn per frame because it rattles when it rings)."""
    hx = px + 118 + dx; top = py - 175 + dy
    d.rounded_rectangle((hx - 26, top, hx + 26, top + 330), 24, fill=(124, 114, 98, 255))
    d.ellipse((hx - 40, top - 16, hx + 40, top + 62), fill=(124, 114, 98, 255))                  # earpiece
    d.ellipse((hx - 40, top + 268, hx + 40, top + 346), fill=(124, 114, 98, 255))                # mouthpiece
    for i in range(3): d.ellipse((hx - 16 + i * 12, top + 14, hx - 10 + i * 12, top + 20), fill=(70, 64, 54, 255))

def _ll_cord(d, x0, y0, x1, y1, coils=14, r=13, col=(110, 100, 86, 255)):
    pts = []
    for i in range(coils * 12 + 1):
        v = i / (coils * 12); a = v * coils * 2 * math.pi
        x = x0 + (x1 - x0) * v + math.cos(a) * r; y = y0 + (y1 - y0) * v + math.sin(v * math.pi) * 60 + math.sin(a) * r * 0.6
        pts.append((x, y))
    d.line(pts, fill=col, width=5)

def _ll_lcd(img, x0, y0, x1, y1, lines, k=1.0, sizes=None):
    """Green backlit caller-ID LCD with dark segment text."""
    if k <= 0: return
    add_layer(img, lambda d: d.rectangle((x0, y0, x1, y1), fill=(120, 190, 90)), 0.75 * k)
    glow(img, (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) * 0.55, (120, 220, 110), 0.22 * k, sy=0.6)
    sizes = sizes or [int((y1 - y0) * 0.42)] + [int((y1 - y0) * 0.24)] * (len(lines) - 1)
    def txt(d):
        y = y0 + (y1 - y0) * 0.08
        for ln, sz in zip(lines, sizes):
            f = ImageFont.truetype(_MONO, sz); w = f.getlength(ln)
            room_w = (x1 - x0) * 0.88                      # shrink-to-fit: keep 6% margin each side (YOUR CELL touched the edge)
            if w > room_w:
                sz = max(10, int(sz * room_w / w)); f = ImageFont.truetype(_MONO, sz); w = f.getlength(ln)
            d.text(((x0 + x1) / 2 - w / 2, y), ln, font=f, fill=(14, 30, 12, 255)); y += sz * 1.15
    shapes(img, txt, alpha=min(1.0, 0.4 + 0.6 * k))

def sc_landline(P, t):
    """Kitchen wall phone at night (Reel 31 Two Rings). view="wall": the cream wall phone with a caller-ID LCD + handset on its hook,
    answering machine on the counter, and through the doorway Mom asleep on the couch in blue TV glow. view="id": close-up of the
    caller-ID LCD. view="pantry": turning around: the pantry door behind you, a tall thing inside holding Mom's lit phone.
    Params: ring 0..1 (handset rattles, LCD pulses), lcd 0..1, who (LCD top line, default "MOM CELL"), when ("11:40 PM"), calls ("RING 2"),
    mom 0..1, momphone 0..1 (her phone lit on her chest; 0 = gone), momeyes 0..1, led 0..1 (machine's red LED; machine 0..1 = recording,
    tape glows + LED solid), open 0..1 + figure 0..1 + feyes 0..1 + tphone 0..1 for the pantry."""
    view = P.get("view", "wall")
    ring = P.get("ring", 0)
    if view == "id":
        img = canvas((20, 19, 17), (8, 8, 8))
        shapes(img, lambda d: (d.rounded_rectangle((60, 380, 840, 1300), 60, fill=(118, 108, 92, 255)),
                               d.rounded_rectangle((110, 480, 790, 900), 18, fill=(30, 34, 28, 255))), blur=1.0)
        jx = math.sin(t * 95) * 3 * ring
        k = P.get("lcd", 1.0) * (0.85 + 0.15 * ring * (0.5 + 0.5 * math.sin(t * 40)))
        _ll_lcd(img, 135 + jx, 505, 765 + jx, 875, [P.get("who", "MOM CELL"), P.get("when", "11:40 PM"), P.get("calls", "RING 2")], k,
                sizes=[118, 64, 64])
        add_layer(img, lambda d: d.arc((60, 380, 840, 1300), 200, 320, fill=(140, 210, 120), width=6), 0.25 * k, blur=6)
        for r in range(2):
            for c in range(3):
                bx, by = 250 + c * 200, 1010 + r * 150
                shapes(img, lambda d, bx=bx, by=by: d.rounded_rectangle((bx - 70, by - 45, bx + 70, by + 45), 14, fill=(140, 130, 112, 255),
                                                                         outline=(90, 82, 70, 255), width=4), blur=1.0)
        glow(img, 450, 690, 420, (120, 220, 110), 0.10 * k)
        particles(img, t, "dust", 18, (0, 0, CW, CH), seed=41, col=(180, 230, 170), s=0.2)
        return img
    if view == "pantry":
        img = room((13, 14, 20), (5, 6, 9), (9, 9, 11))
        x0, y0, x1, y1 = 260, 330, 640, FLOORY
        door(img, x0, y0, x1, y1, open_=P.get("open", 0), light=(28, 30, 40), leak=0.0, t=t)
        fig = P.get("figure", 0)
        if fig > 0 and P.get("open", 0) > 0.05:
            h = (y1 - y0) * 0.80; cx = (x0 + x1) / 2 + 20
            keep = img.copy()
            shapes(img, lambda d: person(d, cx, y1, h, kind="thing", tall=1.3, fill=(3, 3, 5, 255)), alpha=fig, blur=1.2)
            th = 1.3; sw = h * 0.075; sh_y = y1 - h * 0.8 * th ** 0.9; alen = h * 0.40 * th ** 1.2
            ex, ey = cx + sw * 0.92 + alen * 0.10, sh_y + sw * 0.15 + alen
            tp = P.get("tphone", 0) * fig
            if tp > 0:   # Mom's phone in its fingers, screen lit: the only light in the pantry, catching the fingers and the chest
                add_layer(img, lambda d: d.rounded_rectangle((ex - 20, ey - 8, ex + 20, ey + 62), 6, fill=(200, 220, 255)), 0.9 * tp)
                glow(img, ex, ey + 30, 120, (140, 170, 255), 0.35 * tp)
                add_layer(img, lambda d: d.line([(ex - 4, sh_y + 60), (ex - 2, ey - 10)], fill=(140, 160, 230), width=3), 0.35 * tp, blur=2)
            hx, hy, hr = head_of(cx, y1, h, "thing", 1.3)
            eyes(img, hx, hy, hr, P.get("feyes", 0) * fig)
            inside = np.zeros((CH, CW, 1), np.float32); inside[y0:y1, x0:x1] = 1
            img[:] = img * inside + keep * (1 - inside)
        # your own shadow on the floor from the LCD behind you
        add_layer(img, lambda d: d.polygon([(0, CH), (CW, CH), (CW * 0.7, FLOORY + 80), (CW * 0.3, FLOORY + 80)], fill=(110, 190, 90)), 0.05, blur=30)
        fog(img, t, 0.04)
        return img
    base, momL = _ll_static()
    img = base.copy()
    # TV glow in the living room (off-screen right), flickering on Mom and the couch
    fl = 0.8 + 0.2 * math.sin(t * 23) * math.sin(t * 7)
    glow(img, 860, 760, 320, (90, 130, 255), 0.28 * fl)
    mk = P.get("mom", 1.0)
    if mk > 0:
        br = 2.5 * math.sin(t * 1.3)
        m = momL[..., 3:4] * mk
        sh = np.roll(momL, int(round(br)), axis=0) if br else momL
        img[:] = img * (1 - sh[..., 3:4] * mk) + sh[..., :3] * sh[..., 3:4] * mk
        add_layer(img, lambda d: (d.arc((560, 832, 636, 912), 250, 70, fill=(120, 160, 255), width=5), d.line([(600, 882), (880, 882)], fill=(120, 160, 255), width=5)), 0.55 * mk * fl, blur=2)
        glow(img, 598, 872, 70, (110, 150, 255), 0.18 * mk * fl)
        mp = P.get("momphone", 0)
        if mp > 0:
            add_layer(img, lambda d: d.rounded_rectangle((660, 878, 716, 898), 4, fill=(190, 210, 255)), 0.8 * mp)
            glow(img, 688, 885, 60, (150, 180, 255), 0.3 * mp)
        if P.get("momeyes", 0) > 0:
            for ex in (590, 616): glow(img, ex, 868, 3.2, (255, 245, 230), 1.6 * P["momeyes"] * mk)
    # the phone: LCD, handset (rattles when ringing), coiled cord
    jx = math.sin(t * 95) * 4 * ring; jy = math.cos(t * 81) * 2 * ring
    k = P.get("lcd", 1.0) * (0.8 + 0.2 * ring * (0.5 + 0.5 * math.sin(t * 40)))
    _ll_lcd(img, LL_PX - 64, LL_PY - 134, LL_PX + 64, LL_PY - 66, [P.get("who", "MOM CELL").split()[0], P.get("calls", "RING 2")], k, sizes=[34, 20])
    shapes(img, lambda d: (_ll_handset(d, LL_PX, LL_PY, jx, jy), _ll_cord(d, LL_PX + 118 + jx, LL_PY + 170 + jy, LL_PX + 40, LL_PY + 165, coils=9, r=11)), blur=0.8)
    add_layer(img, lambda d: d.arc((LL_PX + 78 + jx, LL_PY - 190 + jy, LL_PX + 158 + jx, LL_PY + 170 + jy), 270, 360, fill=(140, 220, 120)), 0.25 * k, blur=3)
    glow(img, LL_PX, LL_PY - 100, 170, (110, 210, 100), 0.12 * k)
    if ring > 0: glow(img, LL_PX + 118, LL_PY - 140, 60, (230, 230, 210), 0.10 * ring * (0.5 + 0.5 * math.sin(t * 40)))
    # answering machine LED / recording
    mc = P.get("machine", 0); led = P.get("led", 1.0) * (1.0 if mc > 0.5 else (0.5 + 0.5 * (math.sin(t * 6) > 0)))
    glow(img, 352, 838, 5, (255, 40, 30), 2.0 * led); glow(img, 352, 838, 30, (255, 40, 30), 0.25 * led)
    if mc > 0:
        add_layer(img, lambda d: d.rectangle((202, 840, 298, 876), fill=(255, 150, 70)), 0.25 * mc); glow(img, 250, 858, 70, (255, 140, 60), 0.18 * mc)
    particles(img, t, "dust", 24, (0, 0, CW, CH), seed=43, col=(170, 210, 255), s=0.22)
    fog(img, t, 0.035, (120, 140, 200))
    return img



# ------------------------------------------------------------------ your bedroom door, from the bed (2026-12-12, Reel 32 Lullaby P3)
@lru_cache(maxsize=1)
def _bd_static():
    """Static layers of the door view (cached): wall with faint striped paper, door frame, the black hall with a far moonlit window."""
    img = canvas((14, 15, 22), (7, 7, 10))
    yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)
    img *= (0.93 + 0.07 * (np.sin(xx / 9.0) > 0.6))[..., None]                         # old striped wallpaper (texture)
    rng = np.random.default_rng(32)
    img *= (0.94 + 0.06 * cv2.GaussianBlur(rng.random((CH, CW)).astype(np.float32), (0, 0), 3))[..., None]
    shapes(img, lambda d: d.rectangle((0, 1240, CW, CH), fill=(11, 10, 12, 255)))     # floorboards
    add_layer(img, lambda d: [d.line((0, 1240 + i * i * 9, CW, 1240 + i * i * 9), fill=(40, 42, 56), width=2) for i in range(1, 9)], 0.35, blur=1)
    shapes(img, lambda d: d.rectangle((70, 330, 330, 620), fill=(20, 21, 30, 255)))   # a poster on the wall (blank, no brand)
    add_layer(img, lambda d: d.rectangle((70, 330, 330, 620), outline=(90, 100, 140), width=3), 0.25, blur=1)
    return img

def sc_bedroomdoor(P, t):
    """POV sitting up in bed, your phone lowered in your lap (its glow is the one motivated source, from below), looking at your
    own bedroom door: open on a black hall that runs away to a far moonlit window. Params: turn 0..1 (the camera whips round from
    the left wall to the door, eased, with smear), door 0..1 (how open), hall 0..1 (far window brightness), phone 0..1 (glow)."""
    tk = eio_(P.get("turn", 1.0)); pan = int((1 - tk) * 520)
    img = _bd_static().copy()
    dx0, dx1, dy0, dy1 = 380, 700, 360, 1250                                          # the doorway
    do = P.get("door", 1.0); hl = P.get("hall", 1.0)
    # the hall: black, a long corridor with a tiny moonlit window at the end (depth), a faint floor line leading to it
    hall = canvas((3, 3, 5), (2, 2, 3))[dy0:dy1, dx0:dx1]
    img[dy0:dy1, dx0:dx1] = hall
    wx, wy = (dx0 + dx1) / 2 + 20, 690
    vx0, vx1, vy0, vy1 = wx - 34, wx + 34, wy - 70, wy + 120                          # far end of the hall (vanishing box)
    def walls(d):                                                                     # side walls + ceiling + floor of the corridor
        d.polygon([(dx0, dy0), (vx0, vy0), (vx0, vy1), (dx0, dy1)], fill=(9, 10, 15, 255))
        d.polygon([(dx1, dy0), (vx1, vy0), (vx1, vy1), (dx1, dy1)], fill=(7, 8, 12, 255))
        d.polygon([(dx0, dy1), (vx0, vy1), (vx1, vy1), (dx1, dy1)], fill=(12, 13, 19, 255))
        d.rectangle((vx0, vy0, vx1, vy1), fill=(5, 6, 9, 255))
    shapes(img, walls, alpha=hl, blur=3)
    add_layer(img, lambda d: (d.rectangle((wx - 16, wy - 26, wx + 16, wy + 26), fill=(120, 140, 210)),), 0.42 * hl, blur=3)   # small moonlit window
    add_layer(img, lambda d: (d.line((wx, wy - 26, wx, wy + 26), fill=(0, 0, 0), width=3), d.line((wx - 16, wy, wx + 16, wy), fill=(0, 0, 0), width=3)), 0.0)
    img[int(wy - 2):int(wy + 2), int(wx - 16):int(wx + 16)] *= 0.4; img[int(wy - 26):int(wy + 26), int(wx - 1):int(wx + 2)] *= 0.4   # mullions
    glow(img, wx, wy, 60, (110, 130, 210), 0.18 * hl)
    add_layer(img, lambda d: d.polygon([(wx - 16, vy1), (wx + 16, vy1), (wx + 70, dy1), (wx - 90, dy1)], fill=(70, 85, 140)), 0.10 * hl, blur=14)  # moon on the floor
    # door frame catching phone light from below; the leaf swung inward on the right
    shapes(img, lambda d: (d.rectangle((dx0 - 26, dy0 - 30, dx0, dy1), fill=(22, 22, 28, 255)), d.rectangle((dx1, dy0 - 30, dx1 + 26, dy1), fill=(22, 22, 28, 255)),
                           d.rectangle((dx0 - 26, dy0 - 30, dx1 + 26, dy0), fill=(22, 22, 28, 255))))
    lw = int((dx1 - dx0) * (1 - do))
    shapes(img, lambda d: d.polygon([(dx1, dy0), (dx1 + 150 * do, dy0 - 40 * do), (dx1 + 150 * do, dy1 + 60 * do), (dx1, dy1)], fill=(16, 16, 21, 255)))
    if lw > 0: img[dy0:dy1, dx1 - lw:dx1] = (0.07, 0.075, 0.10)
    add_layer(img, lambda d: (d.line((dx0 - 2, dy0, dx0 - 2, dy1), fill=(120, 135, 190), width=3), d.line((dx1 + 2, dy0, dx1 + 2, dy1), fill=(120, 135, 190), width=3)), 0.35, blur=2)
    ph = P.get("phone", 1.0) * (0.92 + 0.08 * math.sin(t * 5.1) * math.sin(t * 2.3))
    glow(img, CW * 0.5, CH + 60, 520, (110, 130, 210), 0.42 * ph, sy=0.55)          # phone glow from your lap up the wall
    # foreground: blanket over your knees, top edge lit by the phone (depth)
    br = math.sin(t * 1.4) * 5
    shapes(img, lambda d: d.polygon([(0, 1420 + br), (260, 1370 + br), (560, 1400 + br), (CW, 1360 + br), (CW, CH), (0, CH)], fill=(12, 13, 20, 255)), blur=6)
    add_layer(img, lambda d: d.line([(0, 1420 + br), (260, 1370 + br), (560, 1400 + br), (CW, 1360 + br)], fill=(110, 130, 200), width=8), 0.35 * ph, blur=6)
    particles(img, t, "dust", 35, (0, 300, CW, 1350), seed=32, col=(150, 170, 230), s=0.3)
    fog(img, t, 0.03)
    lift = P.get("lift", 0.0)                                                          # 2026-12-12 eyes: the door view read as a black screen on a phone
    if lift:                                                                           # -> lift exposure: brighter moon, phone glow, gamma
        glow(img, wx, wy, 110, (110, 130, 210), 0.28 * lift * hl)
        add_layer(img, lambda d: d.polygon([(wx - 16, vy1), (wx + 16, vy1), (wx + 70, dy1), (wx - 90, dy1)], fill=(80, 95, 150)), 0.16 * lift * hl, blur=14)
        glow(img, CW * 0.5, CH + 60, 620, (110, 130, 210), 0.25 * lift * ph, sy=0.55)
        img = np.clip(img, 0, 1) ** (1 - 0.22 * lift)
    if pan:                                                                            # the whip-turn: slide in from the left wall + smear
        img = np.roll(img, -pan, axis=1); img[:, CW - pan:] = img[:, CW - pan - 1:CW - pan]
        k = int(9 + 60 * (1 - tk)) | 1
        img = cv2.blur(img, (k, 1))
    return img

def sc_mantel(P, t):
    """Only Dad Knows #3 (2026-12-15): the fireplace at night, Dad's stockings on the mantel, embers low.
    s5 0..1 = a fifth stocking on the far right; wig 0..1 = something inside the fifth stocking pushes and twitches;
    count 0..5 = stockings light up one by one as they are counted; emb 0..1 embers; tag 0..1 = gold stitched names on the
    cuffs of your stocking (2nd) and the fifth one glow; hall 0..1 = dark hallway doorway at the left with a tall shape; hall_eyes."""
    img = room((22, 14, 14), (7, 5, 6), (10, 8, 8))
    emb = P.get("emb", 1.0)
    flick = 0.82 + 0.18 * math.sin(t * 11) * math.sin(t * 4.3 + 1)
    # hallway doorway at the left
    hk = P.get("hall", 1.0)
    shapes(img, lambda d: d.rectangle((20, 300, 150, FLOORY), fill=(3, 3, 5, 255)), alpha=hk)
    if P.get("hall_eyes", 0) > 0:   # something standing in the dark hallway, eyes far too high
        eyes(img, 85, 470, 34, P["hall_eyes"] * hk)
    # brick chimney breast and fireplace
    def chimney(d):
        d.rectangle((190, 0, 710, FLOORY), fill=(40, 20, 18, 255))
        for row, yy in enumerate(range(0, FLOORY, 46)):
            off = 0 if row % 2 else 46
            d.line((190, yy, 710, yy), fill=(22, 11, 10, 255), width=4)
            for xx in range(190 + off, 710, 92):
                d.line((xx, yy, xx, yy + 46), fill=(22, 11, 10, 255), width=4)
        d.rectangle((150, 610, 750, 662), fill=(34, 22, 16, 255))          # mantel shelf
        d.rectangle((150, 655, 750, 668), fill=(18, 11, 8, 255))
        d.rectangle((260, 820, 640, FLOORY), fill=(14, 9, 8, 255))          # firebox surround
        d.rounded_rectangle((290, 860, 610, FLOORY), 30, fill=(4, 3, 3, 255))   # opening
        d.rectangle((230, FLOORY - 10, 670, FLOORY + 30), fill=(30, 22, 18, 255))  # hearth stone
    shapes(img, chimney, blur=0.8)
    # embers and their light
    def embers(d):
        for i in range(9):
            x = 330 + i * 30 + 6 * math.sin(i * 2.1); y = FLOORY - 40 - 10 * math.sin(i * 1.3)
            d.ellipse((x - 26, y - 12, x + 26, y + 12), fill=(255, 90 + 10 * (i % 3), 30))
    add_layer(img, embers, 0.9 * emb * flick, blur=6)
    glow(img, 450, FLOORY - 60, 120, (255, 110, 40), 0.9 * emb * flick)
    glow(img, 450, FLOORY - 200, 380, (255, 120, 60), 0.35 * emb * flick)
    # garland lights along the shelf
    cols = [(255, 70, 50), (255, 200, 80), (80, 190, 255), (120, 255, 130)]
    for i in range(14):
        x = 170 + i * 43; y = 600 + 10 * math.sin(i * 0.9)
        k = 0.6 + 0.4 * math.sin(t * 2.1 + i * 1.7)
        glow(img, x, y, 5, cols[i % 4], 1.4 * k); glow(img, x, y, 28, cols[i % 4], 0.12 * k)
    # stockings
    xs = [205, 315, 425, 535, 650]
    reds = [(120, 18, 22), (20, 70, 36), (120, 18, 22), (20, 70, 36), (70, 8, 12)]
    s5 = P.get("s5", 0.0); wig = P.get("wig", 0.0); cnt = P.get("count", 0.0); tag = P.get("tag", 0.0)
    def stocking(d, x, col, sway=0.0, bulge=0.0):
        y = 672
        fx = 14 * sway
        d.line((x, 662, x, 676), fill=(150, 130, 90, 255), width=4)
        leg = [(x - 34, y), (x + 34, y), (x + 34 + fx * 0.4, y + 165), (x + 86 + fx, y + 186), (x + 90 + fx, y + 222), (x + 44 + fx, y + 246),
               (x - 18 + fx * 0.6, y + 240), (x - 34 + fx * 0.3, y + 205)]
        d.polygon(leg, fill=col + (255,))
        if bulge > 0:
            bx = x + 10 + fx * 0.7 + 10 * math.sin(t * 7); by = y + 130 + 30 * math.sin(t * 3.1)
            d.ellipse((bx - 30 * bulge, by - 40 * bulge, bx + 30 * bulge, by + 40 * bulge), fill=tuple(min(255, c + 30) for c in col) + (255,))
        d.rounded_rectangle((x - 40, y - 8, x + 40, y + 48), 10, fill=(215, 205, 190, 255))     # cuff
        d.polygon([(x + 34 + fx * 0.4, y + 190), (x + 86 + fx, y + 186), (x + 90 + fx, y + 222), (x + 62 + fx, y + 234)], fill=(215, 205, 190, 255))  # toe
    def stockings(d):
        for i in range(4):
            stocking(d, xs[i], reds[i])
    shapes(img, stockings, blur=0.8)
    if s5 > 0:
        sw = wig * math.sin(t * 9.0) * (0.6 + 0.4 * math.sin(t * 2.3))
        shapes(img, lambda d: stocking(d, xs[4], reds[4], sway=sw, bulge=wig), alpha=s5, blur=0.8)
    # fire rim light on the stockings
    for i in range(5):
        a = 1.0 if i < 4 else s5
        if a <= 0: continue
        glow(img, xs[i] + 10, 860, 60, (255, 130, 60), 0.10 * emb * a)
    # counted: each stocking lights in turn
    for i in range(5):
        k = min(1.0, max(0.0, cnt - i))
        if i == 4: k *= s5
        if k > 0:
            glow(img, xs[i] + 10, 800, 70, (255, 230, 180), 0.45 * k)
    # stitched names on your cuff (2nd) and the fifth cuff
    if tag > 0:
        for i, a in ((1, 1.0), (4, s5)):
            if a <= 0: continue
            x = xs[i]
            shapes(img, lambda d, x=x: d.line([(x - 28, 694), (x - 18, 680), (x - 10, 698), (x - 2, 682), (x + 6, 700), (x + 14, 684), (x + 22, 698), (x + 30, 688)],
                                             fill=(150, 20, 24, 255), width=5), alpha=tag * a, blur=0.6)
            glow(img, x, 690, 46, (255, 190, 110), 0.18 * tag * a)
    particles(img, t, "dust", n=40, box=(150, 300, 750, FLOORY), seed=3, col=(255, 170, 110), s=0.35)
    return img


def eio_(x):
    x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)

# ------------------------------------------------------------------ fogged bedroom window (Reel 37 Window Heart, 2026-12-16)
FW = (380, 250, 860, 1110)                                                            # window glass box x0, y0, x1, y1

def _heart_pts(cx, cy, s, n=120):
    """Heart outline traced like a finger would: from the top dip down the left lobe to the point, then up the right lobe."""
    pts = []
    for i in range(n + 1):
        a = math.pi * i / n                                                           # left half: 0 -> pi
        x = -16 * math.sin(a) ** 3; y = -(13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))
        pts.append((cx + x * s, cy + y * s))
    for i in range(n + 1):
        a = math.pi - math.pi * i / n                                                 # right half back up: pi -> 0
        x = 16 * math.sin(a) ** 3; y = -(13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))
        pts.append((cx + x * s, cy + y * s))
    return pts

def _heart_part(pts, p):
    p = min(1.0, max(0.0, p)); k = max(1, int(round(p * (len(pts) - 1))))
    return pts[:k + 1]

@lru_cache(maxsize=1)
def _fw_static():
    """Static layers: the room wall, your doorway with Mom's lit doorway across the hall, the outside view, the fog texture."""
    img = room((14, 16, 28), (6, 7, 12))
    x0, y0, x1, y1 = FW
    # outside: deep blue night, a neighbour's roofline, bare branches, the top of a streetlight two floors down (orange sodium)
    sky = canvas((10, 16, 36), (26, 30, 52))[y0:y1, x0:x1]
    img[y0:y1, x0:x1] = sky
    win = img[y0:y1, x0:x1].copy(); tmp = img.copy()
    glow(tmp, 520, 1160, 260, (255, 150, 60), 0.55)                                  # streetlight below the sill: the one source,
    glow(tmp, 520, 1160, 90, (255, 190, 110), 0.5)                                   # seen only THROUGH the glass
    img[y0:y1, x0:x1] = tmp[y0:y1, x0:x1]
    def outside(d):
        d.polygon([(x0, 900), (560, 820), (720, 880), (x1, 850), (x1, y1), (x0, y1)], fill=(8, 9, 16, 255))      # roofline across the street
        d.rectangle((760, 760, 790, 860), fill=(8, 9, 16, 255))                                                    # chimney
        rng = np.random.default_rng(11)
        for k in range(7):                                                            # bare branches from the right edge
            bx, by = x1 + 10, y0 + 80 + k * 70
            for j in range(5):
                nx, ny = bx - rng.uniform(40, 90), by + rng.uniform(-40, 30)
                d.line((bx, by, nx, ny), fill=(5, 6, 12, 255), width=max(1, 7 - j - k // 3)); bx, by = nx, ny
    shapes(img, outside, blur=1.0)
    add_layer(img, lambda d: d.rectangle((600, 900, 640, 925), fill=(255, 190, 110)), 0.5, blur=2)               # a lit window across the street
    # the fog texture on the glass (cached): soft blotches + fine bead noise
    rng = np.random.default_rng(5); h, w = y1 - y0, x1 - x0
    n = sum(cv2.resize(rng.random((max(2, h // s), max(2, w // s)), dtype=np.float32), (w, h), interpolation=cv2.INTER_CUBIC) / (i + 1)
            for i, s in enumerate((180, 60, 14, 3)))
    n = (n - n.min()) / (n.max() - n.min())
    # your doorway (left) open onto the dark hall; across the hall Mom's door ajar, her nightlight warm, Mom asleep in bed
    dx0, dx1, dy0, dy1 = 60, 320, 520, FLOORY
    img[dy0:dy1, dx0:dx1] = canvas((5, 5, 8), (3, 3, 5))[dy0:dy1, dx0:dx1]
    mx0, mx1, my0, my1 = 120, 270, 640, 1120                                          # Mom's doorway, farther away (smaller)
    tmp = img.copy(); tmp[my0:my1, mx0:mx1] = canvas((96, 62, 40), (52, 34, 24))[my0:my1, mx0:mx1]
    glow(tmp, 140, 1070, 90, (255, 170, 90), 0.7)                                     # her nightlight, kept inside her doorway
    def mom(d):
        d.rectangle((mx0, 960, mx1, my1), fill=(14, 10, 9, 255))                     # bed (Mom herself is drawn live: _fw_mom)
        d.ellipse((118, 890, 226, 966), fill=(200, 186, 176, 255))                    # big pale pillow
    shapes(tmp, mom)
    img[my0:my1, mx0:mx1] = tmp[my0:my1, mx0:mx1]
    shapes(img, lambda d: (d.rectangle((dx0 - 22, dy0 - 26, dx0, dy1), fill=(20, 20, 26, 255)), d.rectangle((dx1, dy0 - 26, dx1 + 22, dy1), fill=(20, 20, 26, 255)),
                           d.rectangle((dx0 - 22, dy0 - 26, dx1 + 22, dy0), fill=(20, 20, 26, 255))))
    return img, n.astype(np.float32)

FW_MOM = (120, 270, 640, 1120)

def _fw_mom(img, P, t):
    """Mom asleep in her doorway, drawn live so she reads at phone size: dark hair fanned on the pillow, her face in profile lit warm
    by the nightlight, a closed-eye line, a shoulder under the blanket that rises and falls slowly (about 12 breaths a minute)."""
    a = P.get("mom", 1.0)
    if a <= 0.01: return
    mx0, mx1, my0, my1 = FW_MOM
    b = 3.5 * (0.5 + 0.5 * math.sin(t * 2 * math.pi / 5.0))                         # slow sleeping breath
    tmp = img.copy()
    def her(d):
        d.ellipse((124, 876, 214, 954), fill=(34, 22, 18, 255))                       # hair spread on the pillow
        d.ellipse((160, 894, 212, 948), fill=(214, 158, 120, 255))                    # face in profile, nightlit
        d.ellipse((204, 914, 220, 930), fill=(214, 158, 120, 255))                    # nose tip
        d.rounded_rectangle((200, 932 - b, mx1 + 40, 990), 26, fill=(104, 66, 74, 255))   # blanket over her, lying along the bed
        d.ellipse((198, 912 - b, 256, 968 - b), fill=(110, 70, 78, 255))             # shoulder hump (breathes)
    shapes(tmp, her, alpha=a, blur=0.8)
    add_layer(tmp, lambda d: (d.arc((176, 906, 200, 920), 20, 160, fill=(40, 22, 18), width=4),       # closed eye
                              d.arc((188, 930, 204, 938), 20, 160, fill=(120, 60, 50), width=3)), a, blur=0.6)   # mouth, relaxed
    add_layer(tmp, lambda d: (d.arc((124, 876, 214, 954), 140, 260, fill=(255, 190, 120), width=4),
                              d.arc((198, 912 - b, 256, 968 - b), 190, 300, fill=(255, 185, 115), width=4),
                              d.line((236, 934 - b, mx1, 934 - b), fill=(255, 180, 110), width=3),
                              d.line((216, 990, mx1, 990), fill=(70, 44, 50), width=3)), 0.65 * a, blur=1)   # nightlight rims
    img[my0:my1, mx0:mx1] = tmp[my0:my1, mx0:mx1]

def sc_fogwindow(P, t):
    """Your bedroom at 2 AM from bed: a fogged-up window (right) lit from two floors below by an orange streetlight, your doorway
    (left) open across the hall to Mom's room where she sleeps by her nightlight. Hearts traced in the condensation clear the fog.
    Params: heart 0..1 (Mom's heart, traced from OUTSIDE: the cleared stroke shows the night, a pale blurred fingertip behind the glass
    leads it), finger 0..1, tap 0..1 (fingertip pressed flat on the glass), mine 0..1 (a small heart you drew from inside, warm),
    heart2 0..1 (the second heart, traced on the INSIDE next to your pillow: crisp, wet, dripping), hand2 0..1 (long pale fingers on
    the inside of the glass), drip 0..1, mom 0..1 (Mom visible asleep; 0 = empty bed), steam 0..1 (breath fog on the glass)."""
    st, fogn = _fw_static()
    img = st.copy(); x0, y0, x1, y1 = FW; h, w = y1 - y0, x1 - x0
    _fw_mom(img, P, t)                                                                # Mom asleep (mom=0 -> empty, made bed)
    particles(img, t, "snow", 40, (x0, y0, x1, y1), seed=21, col=(255, 210, 170), s=0.45)   # snow outside catching the sodium light
    # --- condensation: the clear mask from every traced stroke, then fog drawn everywhere else
    clear = Image.new("L", (w, h), 0); dc = ImageDraw.Draw(clear)
    H1 = _heart_pts(600 - x0, 560 - y0, 8.2); H2 = _heart_pts(690 - x0, 975 - y0, 4.2); HM = _heart_pts(470 - x0, 900 - y0, 3.2)
    hp = P.get("heart", 0.0); p2 = P.get("heart2", 0.0); pm = P.get("mine", 0.0)
    for pts, p, wd in ((H1, hp, 24), (H2, p2, 15), (HM, pm, 12)):
        if p > 0.01: dc.line(_heart_part(pts, p), fill=255, width=wd, joint="curve")
    dr = P.get("drip", 0.0)
    if dr > 0:                                                                        # water running down from the wet strokes
        for (px, py), ln in ((H1[118], 120), (H1[40], 70), (H1[200], 90), (H2[118], 110), (H2[70], 60), (H2[170], 80)):
            dc.line((px, py, px + 2, py + ln * dr), fill=230, width=5)
    cl = cv2.GaussianBlur(np.asarray(clear, np.float32) / 255, (0, 0), 2.2)
    sl = np.exp(-(((np.mgrid[0:h, 0:w][1] - (520 - x0)) / 260.0) ** 2 + ((np.mgrid[0:h, 0:w][0] - (1180 - y0)) / 520.0) ** 2))   # streetlight on the fog
    fa = (0.55 + 0.35 * fogn) * (1 - 0.94 * cl) * (1 + 0.25 * P.get("steam", 0.0))
    fcol = np.array((0.30, 0.33, 0.42), np.float32) + sl[..., None] * np.array((0.40, 0.22, 0.08), np.float32)
    reg = img[y0:y1, x0:x1]
    img[y0:y1, x0:x1] = reg * (1 - fa[..., None] * 0.85) + fcol * fa[..., None] * 0.85
    edge = np.clip(cv2.GaussianBlur(cl, (0, 0), 3.5) - cl, 0, 1)                       # a bright wet rim around each stroke
    img[y0:y1, x0:x1] += edge[..., None] * np.array((1.4, 1.05, 0.8), np.float32) * (0.6 + sl[..., None])
    # --- Mom's finger: OUTSIDE the glass, soft (seen through the cleared stroke), leading the stroke head
    fg = P.get("finger", 0.0)
    if fg > 0 and hp > 0.01:
        hx, hy = _heart_part(H1, hp)[-1]; hx += x0; hy += y0
        tp = P.get("tap", 0.0)
        shapes(img, lambda d: (d.ellipse((hx - 16 - 6 * tp, hy - 20 - 4 * tp, hx + 16 + 6 * tp, hy + 18 + 4 * tp), fill=(150, 140, 150, 255)),
                               d.polygon([(hx - 15, hy + 5), (hx + 15, hy + 5), (hx + 34, hy + 190), (hx - 2, hy + 200)], fill=(110, 100, 112, 255))),
               alpha=0.65 * fg, blur=5)
    # --- frame, mullion, sill; your pillow + blanket in the foreground (depth), lit warm from below by the street
    shapes(img, lambda d: (d.rectangle((x0 - 20, y0 - 20, x1 + 20, y1 + 20), outline=(12, 11, 14, 255), width=26),
                           d.rectangle((x0, (y0 + y1) / 2 + 160 - 7, x1, (y0 + y1) / 2 + 160 + 7), fill=(12, 11, 14, 255)),
                           d.rectangle((x0 - 40, y1 + 10, x1 + 40, y1 + 46), fill=(16, 15, 18, 255))))
    add_layer(img, lambda d: d.line((x0 - 40, y1 + 12, x1 + 40, y1 + 12), fill=(255, 160, 80), width=4), 0.35, blur=2)
    # --- the second hand: INSIDE the room, pressed flat on the glass beside the second heart: long spread fingers, fog wiped
    #     away around them (a hand print), the hand itself a dark grey silhouette rim-lit orange from the street
    h2 = P.get("hand2", 0.0)
    if h2 > 0:
        hx, hy = 815, 1010 + (1 - eio_(h2)) * 140                                   # palm centre (slides up into place)
        F = [(-66, -185, 0.80), (-26, -250, 1.0), (16, -244, 0.97), (56, -195, 0.82), (-84, -46, 0.55)]   # 4 fingers + thumb
        def hand(d, col, wd=20):
            d.ellipse((hx - 62, hy - 55, hx + 58, hy + 70), fill=col)
            for ox, oy, _ in F:
                d.line((hx + ox * 0.45, hy - 20, hx + ox, hy + oy), fill=col, width=wd, joint="curve")
                d.ellipse((hx + ox - wd / 2, hy + oy - wd / 2, hx + ox + wd / 2, hy + oy + wd / 2), fill=col)
            d.polygon([(hx - 40, hy + 40), (hx + 50, hy + 40), (hx + 80, CH), (hx - 30, CH)], fill=col)      # wrist down past the sill
        mk = Image.new("L", (w, h), 0); dm = ImageDraw.Draw(mk)
        def hand_l(d):
            d.ellipse((hx - x0 - 72, hy - y0 - 65, hx - x0 + 68, hy - y0 + 80), fill=255)
            for ox, oy, _ in F: d.line((hx - x0 + ox * 0.45, hy - y0 - 20, hx - x0 + ox, hy - y0 + oy), fill=255, width=40)
        hand_l(dm)
        hm = cv2.GaussianBlur(np.asarray(mk, np.float32) / 255, (0, 0), 4) * h2
        bg = st[y0:y1, x0:x1]
        img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - hm[..., None]) + bg * hm[..., None]      # print: clear glass round the hand
        shapes(img, lambda d: hand(d, (58, 58, 68, 255)), alpha=h2, blur=1.0)
        add_layer(img, lambda d: hand(d, (255, 140, 70), 26), 0.05 * h2, blur=6)    # warm street spill on the hand
        add_layer(img, lambda d: [d.line((hx + ox * 0.45 - 9, hy - 20, hx + ox - 9, hy + oy), fill=(255, 170, 100), width=2) for ox, oy, _ in F], 0.3 * h2, blur=1.5)
    br = math.sin(t * 1.3) * 4
    shapes(img, lambda d: (d.ellipse((520, 1150 + br, 900, 1330 + br), fill=(14, 14, 20, 255)),
                           d.polygon([(0, 1380 + br), (300, 1330 + br), (620, 1350 + br), (CW, 1300 + br), (CW, CH), (0, CH)], fill=(11, 11, 17, 255))), blur=5)
    add_layer(img, lambda d: d.arc((520, 1150 + br, 900, 1330 + br), 190, 340, fill=(255, 150, 80), width=6), 0.28, blur=4)
    shaft(img, x0, x1, y1, 20, 420, col=(255, 150, 80), s=0.05)
    particles(img, t, "dust", 25, (380, 300, CW, 1300), seed=37, col=(255, 200, 160), s=0.25)
    fog(img, t, 0.025)
    return img


# ------------------------------------------------------------------ hearth (Christmas Eve living room, Santa's note)
@lru_cache(maxsize=1)
def _hh_static():
    """Static layers: warm-dark living-room wall, brick fireplace + mantel, the couch (Mom drawn live), a frosted window top right."""
    img = room((26, 18, 18), (9, 7, 9), (12, 9, 9))
    # frosted window, top right: cold blue night + falling snow is drawn live (a cool counter-tone, not a second key)
    window(img, 640, 250, 840, 560, 0.0, moon=0.35, snow=False)
    def hearth(d):
        d.rectangle((70, 690, 500, 735), fill=(40, 26, 20, 255))                    # mantel shelf
        d.rectangle((105, 735, 465, FLOORY), fill=(46, 22, 18, 255))                 # brick surround
        d.rectangle((170, 880, 400, FLOORY), fill=(6, 4, 4, 255))                    # firebox mouth
        d.rectangle((60, FLOORY - 10, 510, FLOORY + 20), fill=(30, 22, 20, 255))     # hearthstone
    shapes(img, hearth, blur=0.8)
    def bricks(d):                                                                     # mortar lines, faint
        for r, y in enumerate(range(745, FLOORY, 34)):
            d.line((105, y, 170, y), fill=(70, 40, 32), width=2); d.line((400, y, 465, y), fill=(70, 40, 32), width=2)
            if y < 880: d.line((170, y, 400, y), fill=(70, 40, 32), width=2)
    add_layer(img, bricks, 0.25, blur=0.8)
    # mantel things: a clock + a small framed photo (silhouettes)
    shapes(img, lambda d: (d.rounded_rectangle((300, 620, 360, 690), 10, fill=(20, 14, 12, 255)), d.rectangle((120, 630, 180, 690), fill=(18, 13, 12, 255))))
    # couch, right side: back, seat, left armrest (Mom's head rests on it)
    def couch(d):
        d.rounded_rectangle((540, 930, CW + 40, 1090), 40, fill=(34, 26, 34, 255))   # back cushions
        d.rounded_rectangle((520, 1060, CW + 40, 1250), 26, fill=(28, 21, 28, 255))  # seat + front
        d.rounded_rectangle((500, 990, 590, 1250), 34, fill=(36, 27, 36, 255))       # left arm
    shapes(img, couch, blur=1.0)
    return img

def _hh_fire(P, t):
    """Ember brightness with a slow uneven flicker (the room's only warm key)."""
    e = P.get("embers", 1.0)
    return e * (0.82 + 0.10 * math.sin(t * 7.1) + 0.06 * math.sin(t * 13.7 + 1) + 0.04 * math.sin(t * 23.3 + 2))

def _hh_mom(img, P, t, fk):
    a = P.get("mom", 1.0)
    if a <= 0.01: return
    b = 3.0 * (0.5 + 0.5 * math.sin(t * 2 * math.pi / 5.0)); ey = P.get("momeyes", 0.0)
    def her(d):
        d.ellipse((500, 930, 612, 1012), fill=(36, 22, 18, 255))                       # hair spilling over the armrest
        d.ellipse((548, 944, 628, 1024), fill=(206, 150, 114, 255))                   # face, turned to the fire
        d.ellipse((524, 1000, 560, 1024), fill=(206, 150, 114, 255))                  # chin
        d.rounded_rectangle((600, 990 - b, CW + 30, 1100), 34, fill=(120, 40, 44, 255))    # red plaid blanket over her
        d.ellipse((600, 970 - b, 700, 1050 - b), fill=(126, 44, 48, 255))             # shoulder (breathes)
        d.ellipse((610, 1040, 670, 1080), fill=(206, 150, 114, 255))                  # her hand on the blanket edge
        d.polygon([(790, 935), (842, 850), (868, 938)], fill=(170, 24, 30, 255))       # Santa hat on the couch back
        d.ellipse((830, 836, 858, 864), fill=(230, 226, 220, 255)); d.rectangle((784, 926, 872, 942), fill=(230, 226, 220, 255))
    shapes(img, her, alpha=a, blur=0.8)
    add_layer(img, lambda d: [d.line((xx, 1000 - b, xx - 10, 1096), fill=(255, 150, 120), width=3) for xx in range(650, CW, 46)], 0.12 * a, blur=0.8)
    if ey < 0.5:
        add_layer(img, lambda d: (d.arc((560, 966, 588, 980), 20, 160, fill=(50, 26, 20), width=5),
                                  d.arc((548, 996, 568, 1006), 20, 160, fill=(120, 60, 50), width=3)), a, blur=0.6)   # closed eye + mouth
    else:
        eyes(img, 586, 974, 46, (ey - 0.5) * 2 * a, col=(255, 240, 220))
    add_layer(img, lambda d: (d.arc((548, 944, 628, 1024), 120, 250, fill=(255, 170, 100), width=5),
                              d.arc((600, 970 - b, 700, 1050 - b), 150, 260, fill=(255, 160, 90), width=4)), 0.7 * a * fk, blur=1.2)

def _hh_note(img, P, t, x0, y0, x1, y1, fs, paper=(214, 196, 160)):
    """The note card: cream paper, handwriting revealed letter by letter (note 0..1), a tiny reindeer doodle signature (sign 0..1).
    Returns the (x, y) of the writing head so the pen can follow it."""
    lines = P.get("lines", ["Dear Santa,", "Thank you for", "staying up."])
    shapes(img, lambda d: d.polygon([(x0, y0 + 8), (x1, y0), (x1 + 6, y1), (x0 + 4, y1 + 8)], fill=paper + (255,)), blur=0.8)
    try: f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf", fs)
    except Exception: f = ImageFont.load_default()
    total = sum(len(l) for l in lines); k = int(round(P.get("note", 1.0) * total)); head = (x0 + 20, y0 + 20)
    lay = Image.new("RGBA", (CW, CH), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); used = 0
    for i, l in enumerate(lines):
        if used >= k: break
        part = l[:max(0, k - used)]; used += len(l)
        tx, ty = x0 + (x1 - x0) * 0.08, y0 + (y1 - y0) * 0.10 + i * fs * 1.35
        d.text((tx, ty), part, font=f, fill=(40, 30, 60, 255)); head = (tx + f.getlength(part), ty + fs * 0.8)
    a = np.asarray(lay, np.float32) / 255; m = a[..., 3:4]
    img[:] = img * (1 - m) + a[..., :3] * m
    sg = P.get("sign", 0.0)
    if sg > 0:                                                                        # Mom's tiny reindeer: head, antlers, nose
        rx, ry = x1 - (x1 - x0) * 0.22, y1 - (y1 - y0) * 0.2; r = fs * 0.45
        shapes(img, lambda d: (d.ellipse((rx - r, ry - r * 0.8, rx + r, ry + r), outline=(40, 30, 60, 255), width=max(2, fs // 14)),
                               d.line((rx - r * 0.5, ry - r * 0.7, rx - r * 1.1, ry - r * 1.8), fill=(40, 30, 60, 255), width=max(2, fs // 14)),
                               d.line((rx + r * 0.5, ry - r * 0.7, rx + r * 1.1, ry - r * 1.8), fill=(40, 30, 60, 255), width=max(2, fs // 14)),
                               d.ellipse((rx - r * 0.25, ry + r * 0.35, rx + r * 0.25, ry + r * 0.85), fill=(190, 30, 30, 255))), alpha=sg)
    return head

def _hh_pen(img, P, t, hx, hy, sc):
    """The pen writing on its own (pen 0..1), or held by long grey fingers (hand 0..1). Wiggles while it writes."""
    pn = P.get("pen", 0.0); hd = P.get("hand", 0.0)
    if pn <= 0.01 and hd <= 0.01: return
    w = P.get("writing", 1.0); jx = math.sin(t * 31) * 4 * sc * w; jy = math.sin(t * 23 + 1) * 3 * sc * w
    px, py = hx + jx, hy + jy
    a = max(pn, hd); bw = max(7, int(12 * sc))                                       # room view (sc 0.45) was a 4 px hairline
    ex, ey = px + 70 * sc, py - 150 * sc
    shapes(img, lambda d: d.line((px + 6, py + 10, ex + 16, ey + 18), fill=(8, 6, 6, 255), width=bw), alpha=0.35 * a, blur=4)   # cast shadow on the card
    add_layer(img, lambda d: d.line((px, py, ex, ey), fill=(255, 170, 100), width=bw + 6), 0.30 * a, blur=3)                    # ember rim = separates from dark room
    shapes(img, lambda d: (d.line((px, py, ex, ey), fill=(18, 18, 22, 255), width=bw),
                           d.polygon([(px - 3 * sc, py + 2 * sc), (px + 6 * sc, py - 14 * sc), (px - 6 * sc, py - 12 * sc)], fill=(200, 190, 150, 255))),
           alpha=a, blur=0.6)
    gl = 0.55 + 0.45 * abs(math.sin(t * 17)) * w                                      # ink-tip glint flickers while it writes
    add_layer(img, lambda d: d.ellipse((px - 9, py - 9, px + 9, py + 9), fill=(255, 230, 170)), 0.55 * a * gl, blur=5)
    if hd > 0.01:                                                                     # long pale-grey fingers wrapped round it
        def fingers(d, col, wd):
            for k, (ox, oy, ln) in enumerate(((20, -60, 170), (34, -78, 210), (48, -94, 230), (60, -108, 200))):
                d.line((px + ox * sc, py + oy * sc, px + (ox + ln * 0.75) * sc, py + (oy - ln * 0.9) * sc), fill=col, width=int(wd * sc), joint="curve")
            d.line((px + 10 * sc, py - 40 * sc, px + 120 * sc, py + 10 * sc), fill=col, width=int(wd * sc))   # thumb
        shapes(img, lambda d: fingers(d, (70, 70, 80, 255), 24), alpha=hd, blur=1.0)
        add_layer(img, lambda d: fingers(d, (255, 150, 80), 4), 0.25 * hd, blur=2)

def _hh_thing(img, P, t, fk, fg):
    """A tall thin thing folded up inside the firebox mouth (x 170-400, y 880-1240): knees jammed up past its shoulders, head bent
    sideways under the lintel, long arms wrapped round its shins with the fingers hooked over the brick edges. unfold 0..1 = it
    leans out: the head drops forward out of the mouth and one arm reaches across the hearthstone toward the coffee table.
    Built from _pt_tube swept discs (one continuous outline); lit only by the embers at its feet = an orange rim on the LOWER edges
    (halo drawn first, dark body over it, shifted down so the rim reads as uplight). Breathes slowly; fingers flex."""
    u = P.get("unfold", 0.0); e = u * u * (3 - 2 * u); br = 3 * math.sin(t * 1.2); fl = 4 * math.sin(t * 2.3)
    hip = (285, 1170)
    sh = (285 + 10 * e, 960 + 40 * e + br)                                                  # shoulders
    hx, hy = 285 + 95 * e, 935 + 200 * e + br * 1.5; hr = 34 + 10 * e                      # head: peering between its knees -> out
    torso = _pt_tube([(hip, (300, 1100), (305, 1010), sh, 40, 30)], 40)
    neck = _pt_tube([(sh, (sh[0] + 10, sh[1] - 20), (hx + 10, hy + 20), (hx, hy), 18, 12)], 24)
    legs = _pt_tube([((250, 1180), (215, 1080), (200, 980), (215, 905), 22, 16), ((215, 905), (205, 1000), (195, 1120), (190, 1228), 16, 13),
                     ((320, 1180), (355, 1080), (370, 980), (355, 905), 22, 16), ((355, 905), (375, 1000), (385, 1120), (388, 1228), 16, 13)], 30)
    reach = (300 + 270 * e, 1110 + 160 * e + fl)                                           # right hand: brick edge -> across the hearth
    arms = _pt_tube([((sh[0] - 30, sh[1] + 10), (210, 1010), (190, 1060), (176, 1095 + fl), 14, 9),
                     ((sh[0] + 30, sh[1] + 10), (380 + 60 * e, 1010 + 60 * e), (395 + 120 * e, 1060 + 150 * e), reach, 14, 9)], 40)
    fingers = []
    for k in range(4):                                                                       # long hooked fingers, both hands
        a0 = 3.5 + 0.18 * k; fingers += _pt_tube([((176, 1095 + fl), (176 - 30 * math.cos(a0), 1095 + fl + 26 * k - 30), (166, 1100 + 14 * k), (170 - 8, 1112 + 16 * k), 5, 3)], 12)
        rx, ry = reach; fingers += _pt_tube([((rx, ry), (rx + 30 + 10 * k, ry - 6 + 8 * k), (rx + 48 + 12 * k, ry + 4 + 10 * k), (rx + 54 + 12 * k, ry + 20 + 9 * k), 5, 3)], 12)
    discs = torso + neck + legs + arms + fingers
    def sil(d, c, g, dy=0):
        for x, y, r in discs:
            r = r + g; d.ellipse((x - r, y - r + dy, x + r, y + r + dy), fill=c)
        d.ellipse((hx - hr - g, hy - hr * 1.25 - g + dy, hx + hr + g, hy + hr * 1.1 + g + dy), fill=c)   # long head
    add_layer(img, lambda d: sil(d, (255, 120, 45), 4, 5), 0.55 * fg * fk, blur=3)        # ember rim, biased downward
    shapes(img, lambda d: sil(d, (7, 5, 5, 255), 0), alpha=fg, blur=1.2)
    eyes(img, hx, hy + 6, hr, P.get("feyes", 0.0) * fg)

def sc_hearth(P, t):
    """Christmas Eve living room at 2-3 AM. view="room": the dying fire (the one warm source) under a mantel of stockings, Mom asleep on
    the couch under a plaid blanket (Santa hat on the arm), and in the foreground the coffee table: cookie plate, milk, Santa's note
    with a pen. view="note": close-up of the note card being written + the bitten cookie at the bottom edge.
    Params: embers 0..1, mom 0..1, momeyes 0..1, note 0..1 (handwriting revealed), lines [..], sign 0..1, pen 0..1, hand 0..1,
    writing 0..1 (pen wiggle), bite 0..1 (a bite with too many small teeth marks), figure 0..1 + feyes 0..1 (a tall thin thing
    folded up inside the firebox), stockings 0..1 (sway), snow 0..1."""
    view = P.get("view", "room"); fk = _hh_fire(P, t)
    if view == "note":
        img = canvas((30, 20, 16), (12, 8, 8))
        shapes(img, lambda d: d.rectangle((0, 980, CW, CH), fill=(40, 26, 18, 255)))                       # table top
        glow(img, 120, 1500, 700, (255, 140, 60), 0.35 * fk)                                               # fire spill from the left
        hx, hy = _hh_note(img, P, t, 110, 560, 800, 1060, 66, paper=(132, 116, 92))
        glow(img, 120, 900, 500, (255, 140, 60), 0.12 * fk)
        bt = P.get("bite", 0.0)                                                                            # plate + cookie, bottom edge
        shapes(img, lambda d: (d.ellipse((160, 1240, 760, 1560), fill=(118, 116, 120, 255)), d.ellipse((260, 1290, 660, 1500), fill=(120, 78, 42, 255))), blur=1)
        if bt > 0.01:
            cx, cy, R = 600, 1330, 110 * bt
            shapes(img, lambda d: d.ellipse((cx - R, cy - R * 0.8, cx + R, cy + R * 0.8), fill=(118, 116, 120, 255)), blur=0.6)
            for i in range(14):                                                                            # too many tiny teeth marks
                a = math.pi * (0.55 + i / 13 * 0.95)
                shapes(img, lambda d, a=a: d.polygon([(cx + math.cos(a) * R, cy + math.sin(a) * R * 0.8),
                                                      (cx + math.cos(a + 0.06) * R * 1.12, cy + math.sin(a + 0.06) * R * 0.9),
                                                      (cx + math.cos(a + 0.12) * R, cy + math.sin(a + 0.12) * R * 0.8)], fill=(118, 116, 120, 255)), alpha=bt)
        _hh_pen(img, P, t, hx, hy, 1.6)
        particles(img, t, "dust", 20, (0, 0, CW, CH), seed=61, col=(255, 190, 140), s=0.25)
        fog(img, t, 0.02)
        return img
    img = _hh_static().copy()
    glow(img, 285, 1180, 120, (255, 120, 40), 0.9 * fk); glow(img, 285, 1100, 420, (255, 120, 50), 0.38 * fk, sy=0.8)   # the fire
    add_layer(img, lambda d: [d.ellipse((190 + i * 24, 1196 + (i % 3) * 6, 214 + i * 24, 1226 + (i % 3) * 6), fill=(255, 90 + (i * 37) % 80, 20)) for i in range(9)], 0.9 * fk, blur=3)
    if P.get("snow", 1.0) > 0: particles(img, t, "snow", 22, (640, 250, 840, 560), seed=71, col=(220, 230, 255), s=0.5)
    # stockings on the mantel, lit from below by the embers, swaying a hair
    sw = P.get("stockings", 0.2)
    for i, (sx, col) in enumerate(((150, (150, 28, 32)), (270, (30, 90, 50)), (390, (150, 28, 32)))):
        o = math.sin(t * 1.1 + i) * 6 * sw
        shapes(img, lambda d, sx=sx, col=col, o=o: (d.rectangle((sx - 30 + o, 735, sx + 30 + o, 860), fill=col + (255,)),
                                                    d.ellipse((sx - 40 + o, 830, sx + 52 + o, 900), fill=col + (255,)),
                                                    d.rectangle((sx - 34 + o, 730, sx + 34 + o, 760), fill=(220, 214, 205, 255))), blur=1.0)
        add_layer(img, lambda d, sx=sx, o=o: d.arc((sx - 40 + o, 830, sx + 52 + o, 900), 20, 160, fill=(255, 150, 70), width=5), 0.5 * fk, blur=2)
    # the thing folded inside the firebox (2026-12-17: one continuous ember-rimmed silhouette, replaces the block + stick legs)
    fg = P.get("figure", 0.0)
    if fg > 0.01: _hh_thing(img, P, t, fk, fg)
    _hh_mom(img, P, t, fk)
    glow(img, 600, 1040, 220, (255, 130, 60), 0.10 * fk)                                     # fire spill on the couch
    # foreground coffee table (closest layer, big, warm-lit rim)
    shapes(img, lambda d: (d.ellipse((40, 1330, 860, 1470), fill=(30, 20, 16, 255)), d.rectangle((90, 1400, 810, CH), fill=(18, 12, 10, 255))), blur=1.2)
    add_layer(img, lambda d: d.arc((40, 1330, 860, 1470), 180, 300, fill=(255, 140, 60), width=6), 0.45 * fk, blur=3)
    shapes(img, lambda d: (d.ellipse((110, 1340, 360, 1400), fill=(196, 196, 202, 255)), d.ellipse((150, 1348, 320, 1390), fill=(150, 104, 60, 255))), blur=0.8)
    bt = P.get("bite", 0.0)
    if bt > 0.01: shapes(img, lambda d: d.ellipse((270 - 40 * bt, 1340, 330 + 30 * bt, 1376), fill=(196, 196, 202, 255)), blur=0.8)
    shapes(img, lambda d: (d.rounded_rectangle((390, 1250, 450, 1385), 8, fill=(226, 226, 230, 255)),), blur=0.8)          # milk
    glow(img, 420, 1300, 40, (255, 220, 190), 0.2 * fk)
    hx, hy = _hh_note(img, P, t, 500, 1320, 720, 1400, 17)
    _hh_pen(img, P, t, hx, hy, 0.45)
    particles(img, t, "dust", 18, (60, 700, 520, 1240), seed=59, col=(255, 160, 80), s=0.35)   # sparks drifting up the chimney mouth
    fog(img, t, 0.02, col=(140, 110, 100))
    return img

# ------------------------------------------------------------------ stairwell (Reel 39 Stair Count, 2026-12-16)
SW_N = 13
def _sw_z(i): return 1.0 + 0.30 * i                       # depth of tread edge i (0 = your top step, 13 = the floor below)
def _sw_y(i): return 440 + 1230 / _sw_z(i)
def _sw_hw(i): return 600 / _sw_z(i)
SW_CX = 470
_SW_ST = None
def _sw_static():
    """Looking DOWN your own staircase from your bedroom doorway at night. 13 treads recede to the living room, where the TV is the
    one light: cold blue, flickering up the stairwell, rimming every tread nose and baluster. Static part cached."""
    global _SW_ST
    if _SW_ST is not None: return _SW_ST
    img = canvas((5, 6, 10), (8, 8, 12))
    yb = _sw_y(SW_N)
    def room(d):                                           # the living room at the bottom: floor, far wall, couch
        d.rectangle((0, 0, CW, yb), fill=(9, 10, 16, 255))
        d.rectangle((0, yb - 40, CW, yb + 4), fill=(13, 14, 20, 255))
    shapes(img, room)
    def treads(d):
        for i in range(SW_N):
            ya, yb_ = _sw_y(i), _sw_y(i + 1); ha, hb = _sw_hw(i), _sw_hw(i + 1)
            c = 14 + i
            d.polygon([(SW_CX - ha, ya), (SW_CX + ha, ya), (SW_CX + hb, yb_), (SW_CX - hb, yb_)], fill=(c, c - 1, c + 3, 255))
            d.rectangle((SW_CX - ha, ya - 10 / _sw_z(i), SW_CX + ha, ya), fill=(c + 6, c + 5, c + 9, 255))   # the nose
        # carpet runner down the middle
        for i in range(SW_N):
            ya, yb_ = _sw_y(i), _sw_y(i + 1); ha, hb = _sw_hw(i) * 0.55, _sw_hw(i + 1) * 0.55
            d.polygon([(SW_CX - ha, ya), (SW_CX + ha, ya), (SW_CX + hb, yb_), (SW_CX - hb, yb_)], fill=(28, 14, 18, 255))
        # left wall (with two family photo frames) and right wall beyond the banister
        d.polygon([(0, 0), (SW_CX - _sw_hw(SW_N), 0), (SW_CX - _sw_hw(SW_N), yb), (SW_CX - _sw_hw(0), _sw_y(0)), (0, CH)], fill=(11, 12, 18, 255))
        for k, i in enumerate((3, 7)):
            z = _sw_z(i); x = SW_CX - _sw_hw(i) - 10; y = _sw_y(i) - 420 / z; w, h = 120 / z, 150 / z
            d.polygon([(x - w, y - h), (x - 4, y - h * 0.8), (x - 4, y + h * 0.8), (x - w, y + h)], fill=(30, 24, 20, 255))
            d.polygon([(x - w + 10 / z, y - h + 14 / z), (x - 12 / z, y - h * 0.8 + 12 / z), (x - 12 / z, y + h * 0.8 - 12 / z), (x - w + 10 / z, y + h - 14 / z)], fill=(18, 20, 28, 255))
    shapes(img, treads)
    _SW_ST = img
    return img

def _sw_couch(img, P, t, tv):
    """Dad asleep on the couch at the bottom of the stairs, face lit blue by the TV, chest rising (dad 0..1; 0 = empty couch)."""
    yb = _sw_y(SW_N); cx = 545
    shapes(img, lambda d: (d.rounded_rectangle((cx - 230, yb - 175, cx + 230, yb - 40), 30, fill=(12, 12, 18, 255)),
                           d.rounded_rectangle((cx - 250, yb - 95, cx + 250, yb + 10), 26, fill=(16, 16, 23, 255)),
                           d.rounded_rectangle((cx + 205, yb - 140, cx + 268, yb + 10), 22, fill=(11, 11, 16, 255))))
    dd = P.get("dad", 1.0)
    if dd > 0.01:
        br = 4 * math.sin(t * 1.6)                                                     # breathing
        hx, hy = cx + 175, yb - 118
        def dad(d):
            d.rounded_rectangle((cx - 220, yb - 112 - br, cx + 140, yb - 30), 34, fill=(34, 42, 66, 255))      # blanket
            for x in range(int(cx - 200), int(cx + 130), 30): d.line((x, yb - 100 - br, x + 8, yb - 36), fill=(44, 54, 84, 255), width=3)
            d.rounded_rectangle((hx - 60, hy - 6, hx + 70, hy + 52), 24, fill=(46, 50, 66, 255))                  # pillow on the armrest
            d.ellipse((hx - 34, hy - 30, hx + 34, hy + 32), fill=(62, 66, 84, 255))                         # face (TV-lit)
            d.chord((hx - 36, hy - 36, hx + 36, hy + 20), 180, 360, fill=(14, 12, 14, 255))                  # hair
            d.line((hx - 18, hy + 4, hx - 2, hy + 4), fill=(20, 20, 28, 255), width=4)                       # closed eye
            d.arc((hx - 30, hy + 8, hx - 6, hy + 24), 60, 170, fill=(30, 30, 40, 255), width=3)               # open, snoring mouth
            d.ellipse((cx - 250, yb - 70, cx - 170, yb - 40), fill=(40, 46, 70, 255))                         # socks at the far end
        shapes(img, dad, alpha=dd, blur=1.0)
        add_layer(img, lambda d: d.arc((hx - 36, hy - 32, hx + 36, hy + 34), 200, 330, fill=(120, 170, 255), width=4), 0.6 * tv * dd, blur=2)
        glow(img, hx, hy, 70, (90, 130, 230), 0.18 * tv * dd)

def sc_stairwell(P, t):
    """POV from your bedroom doorway, looking DOWN the stairs. TV light from the living room is the one source (blue, flickering).
    Params: dad 0..1 (Dad asleep on the couch at the bottom), tv 0..1, climb 0..1 (a tall thin thing climbing on all fours,
    0 = bottom step, 1 = the top step right below you), fig 0..1 (its visibility), eyes 0..1, grin 0..1, fingers 0..1 (long grey
    fingers curling over the top tread at the bottom of the frame: step fourteen is your floor), door 0..1 (your door edge in the
    left foreground, 1 = mostly shut, you peeking through the crack)."""
    img = _sw_static().copy()
    tv = P.get("tv", 1.0) * (0.85 + 0.15 * math.sin(t * 7.3) * math.sin(t * 2.9 + 1))
    yb = _sw_y(SW_N)
    glow(img, 160, yb - 60, 320, (70, 110, 230), 0.55 * tv, sy=0.7)                  # the TV (just off the bottom-left)
    shapes(img, lambda d: d.rectangle((60, yb - 170, 230, yb - 60), fill=(150, 190, 255, 255)), alpha=0.55 * tv, blur=6)
    _sw_couch(img, P, t, tv)
    # TV light climbing the stairwell: rim on each tread nose, brighter near the bottom
    add_layer(img, lambda d: [d.line((SW_CX - _sw_hw(i), _sw_y(i) - 10 / _sw_z(i), SW_CX + _sw_hw(i), _sw_y(i) - 10 / _sw_z(i)), fill=(110, 150, 255),
                                     width=max(2, int(5 / _sw_z(i) * 2))) for i in range(1, SW_N)], 0.22 * tv, blur=1.5)
    glow(img, SW_CX, yb, 380, (60, 90, 200), 0.22 * tv, sy=0.5)
    # the thing on the stairs (climbing toward you)
    fg = P.get("fig", 0.0)
    if fg > 0.01:
        c = P.get("climb", 0.5); i = (1 - c) * (SW_N - 1) + 0.9
        z = _sw_z(i); S = 760 / z; hx = SW_CX + 20 / z + math.sin(t * 2.2) * 4 / z; hy = _sw_y(i) - 0.05 * S
        reach = math.sin(t * 4.0)                                                     # alternating arm reach, spider-slow
        hr = 0.085 * S
        def crawler(d, col, grow=0):
            g = grow
            d.polygon([(hx - 0.13 * S - g, hy - 0.10 * S), (hx + 0.13 * S + g, hy - 0.10 * S), (hx + 0.09 * S + g, hy - 0.95 * S),
                       (hx - 0.09 * S - g, hy - 0.95 * S)], fill=col)                                     # back, trailing down the stairs
            d.ellipse((hx - 0.17 * S - g, hy - 0.30 * S - g, hx + 0.17 * S + g, hy - 0.02 * S + g), fill=col)   # hunched shoulders
            for sd in (-1, 1):                                                        # arms: elbow high and out, hand on a nearer tread
                k = 0.5 + 0.5 * reach * sd
                sx, sy = hx + sd * 0.14 * S, hy - 0.18 * S
                ex, ey = hx + sd * 0.42 * S, hy - 0.36 * S
                wx, wy = hx + sd * (0.30 + 0.06 * k) * S, hy + (0.18 + 0.22 * k) * S
                d.line((sx, sy, ex, ey, wx, wy), fill=col, width=max(3, int(0.045 * S + g)), joint="curve")
                for f in range(4):
                    a = math.radians(70 + sd * (f * 14 - 21) + (0 if sd > 0 else 40))
                    d.line((wx, wy, wx + math.cos(a) * 0.12 * S * sd, wy + math.sin(a) * 0.12 * S), fill=col, width=max(2, int(0.016 * S + g)))
                kx, ky = hx + sd * 0.30 * S, hy - 1.05 * S                            # hind legs folded high, knees up
                d.line((hx + sd * 0.07 * S, hy - 0.90 * S, kx, ky - 0.15 * S, hx + sd * 0.22 * S, hy - 0.62 * S), fill=col, width=max(3, int(0.04 * S + g)), joint="curve")
            d.ellipse((hx - hr - g, hy - hr * 1.1 - g, hx + hr + g, hy + hr * 1.1 + g), fill=col)
        add_layer(img, lambda d: crawler(d, (100, 140, 255), grow=3), 0.30 * fg * tv, blur=3)          # cold TV rim
        shapes(img, lambda d: crawler(d, (3, 3, 6, 255)), alpha=fg, blur=0.8)
        eyes(img, hx, hy, hr, P.get("eyes", 0.0) * fg, grin=P.get("grin", 0.0))
    # banister on the right: balusters receding, rail, rimmed blue
    def rail(d, col, wd):
        pts = []
        for i in range(0, SW_N + 1):
            z = _sw_z(i); x = SW_CX + _sw_hw(i) - 8 / z; y = _sw_y(i)
            d.line((x, y, x + 20 / z, y - 330 / z), fill=col, width=max(2, int(wd / z)))
            pts.append((x + 20 / z, y - 330 / z))
        d.line(pts, fill=col, width=max(3, int(wd * 1.6)))
    shapes(img, lambda d: rail(d, (6, 5, 7, 255), 22), blur=1.2)
    add_layer(img, lambda d: rail(d, (100, 140, 255), 3), 0.16 * tv, blur=2)
    # step fourteen: long grey fingers curling over YOUR top step, right at the bottom of the frame
    fi = P.get("fingers", 0.0)
    if fi > 0.01:
        y0 = _sw_y(1) + 40
        pk = P.get("peek", 0.0)
        if pk > 0.01:                                                                 # the top of its head rising over your step
            hy0 = y0 + 150 - 150 * pk
            shapes(img, lambda d: d.ellipse((470 - 150, hy0 - 120, 470 + 150, hy0 + 160), fill=(4, 4, 7, 255)), blur=1.5)
            add_layer(img, lambda d: d.arc((470 - 152, hy0 - 122, 470 + 152, hy0 + 162), 200, 340, fill=(120, 160, 255), width=5), 0.4 * pk * tv, blur=2)
            eyes(img, 470, hy0 + 10, 150, pk)
        # two hands gripping the nose of your top step: backs of the hands rise into the dark behind the edge, knuckles along the
        # edge, fingers hook over it TOWARD the camera (down on screen), 3 tapered phalanges, knuckle creases, yellowed nails at the tips
        ye = y0 + 14
        HANDS = [(250, -1), (690, 1)]
        def fjoints(hx, side, j):
            off = (-78, -26, 26, 78)[j]; Lr = (0.78, 1.0, 0.96, 0.80)[j if side > 0 else 3 - j]
            L = 140 * Lr * fi; x = hx + off; spread = off * 0.12
            return [(x - spread * 0.5, ye - 95), (x, ye), (x + spread, ye + L * 0.45), (x + spread * 1.5, ye + L * 0.80), (x + spread * 1.6, ye + L)]
        def hands(d, col, wd, knuck):
            for hx, side in HANDS:
                for j in range(4):
                    J = fjoints(hx, side, j)
                    for a2 in range(4):
                        ww = int(wd * (1.15, 1.0, 0.86, 0.72)[a2])
                        d.line((J[a2], J[a2 + 1]), fill=col, width=ww)
                        if knuck and a2 in (1, 2):
                            r = ww * 0.60; jx, jy = J[a2 + (a2 == 2)]
                            d.ellipse((jx - r, jy - r * 0.8, jx + r, jy + r * 0.8), fill=col)
                    r = wd * 0.36; tx, ty = J[4]
                    d.ellipse((tx - r, ty - r, tx + r, ty + r * 1.1), fill=col)
        def creases(d, col):
            for hx, side in HANDS:
                for j in range(4):
                    J = fjoints(hx, side, j)
                    for q in (1, 2, 3):
                        jx, jy = J[q]
                        for o in (-5, 5):
                            d.arc((jx - 13, jy + o - 4, jx + 13, jy + o + 4), 20, 160, fill=col, width=3)
        def nails(d, col):
            for hx, side in HANDS:
                for j in range(4):
                    J = fjoints(hx, side, j); tx, ty = J[4]; px, py = J[3]
                    mx, my = tx * 0.55 + px * 0.45, ty * 0.55 + py * 0.45
                    d.ellipse((mx - 10, my - 12, mx + 10, my + 14), fill=col)
        al = min(1, fi * 1.5)
        def backs(d, col, h, w0, w1):   # back of each hand: tapers from the knuckle row to a thin wrist reaching up into the dark
            for hx, side in HANDS:
                d.polygon([(hx - w0, ye + 6), (hx + w0, ye + 6), (hx + w1 + 30 * side, ye - h), (hx - w1 + 30 * side, ye - h)], fill=col)
        shapes(img, lambda d: backs(d, (10, 10, 14, 255), 200, 112, 48), alpha=al, blur=3.0)
        shapes(img, lambda d: backs(d, (30, 31, 38, 255), 110, 104, 70), alpha=al, blur=6.0)   # only the knuckle end catches light
        shapes(img, lambda d: hands(d, (6, 6, 9, 255), 50, True), alpha=al, blur=2.5)        # dark outline / contact shadow
        shapes(img, lambda d: hands(d, (54, 55, 64, 255), 38, True), alpha=al, blur=1.2)     # grey skin
        shapes(img, lambda d: creases(d, (20, 20, 27, 255)), alpha=al, blur=0.8)
        shapes(img, lambda d: nails(d, (128, 122, 108, 255)), alpha=al, blur=0.8)
        add_layer(img, lambda d: [d.line((J[1], J[2], J[3], J[4]), fill=(120, 160, 255), width=4) for hx, side in HANDS
                                  for J in [fjoints(hx, side, j) for j in range(4)]], 0.40 * fi * tv, blur=2)   # TV rim along the fingers
    # your door edge in the left foreground (you are peeking through the crack): out-of-focus, warm nightlight from your room
    do = P.get("door", 0.0)
    if do > 0.01:
        xe = 40 + 230 * do
        shapes(img, lambda d: d.rectangle((0, 0, xe, CH), fill=(12, 10, 10, 255)), blur=9)
        add_layer(img, lambda d: d.line((xe, 0, xe, CH), fill=(255, 170, 100), width=6), 0.25 * do, blur=6)
    particles(img, t, "dust", 40, (150, 300, 800, 1400), seed=39, col=(150, 180, 255), s=0.35 * tv)
    fog(img, t, 0.04, (90, 110, 180))
    return img


# ------------------------------------------------------------------ advent calendar (Reel 40 Door Seventeen, 2026-12-16)
AD_X0, AD_X1, AD_Y0, AD_Y1 = 170, 730, 440, 1120          # cardboard house body on your wall
AD_GABLE = 190                                            # roof peak y
AD_COLS, AD_ROWS = 4, 6
AD_D24 = (385, 262, 515, 425)                             # the big arched door 24 in the gable
AD_NL = (650, 1300)                                       # plug-in nightlight under the calendar: the one warm source

def _ad_cell(n):
    """Door n (1..23) rect in canvas coords; slot 24 of the grid is a painted wreath."""
    i = n - 1; c, r = i % AD_COLS, i // AD_COLS
    cw = (AD_X1 - AD_X0 - 40) / AD_COLS; rh = (AD_Y1 - AD_Y0 - 40) / AD_ROWS
    x0 = AD_X0 + 20 + c * cw + 12; y0 = AD_Y0 + 20 + r * rh + 12
    return x0, y0, x0 + cw - 24, y0 + rh - 24

def _ad_font(sz):
    try: return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", sz)
    except Exception: return ImageFont.load_default()

@lru_cache(maxsize=1)
def _ad_static():
    img = canvas((14, 16, 30), (6, 6, 12))
    # wallpaper: faint vertical stripes
    add_layer(img, lambda d: [d.line((x, 0, x, CH), fill=(30, 30, 52), width=10) for x in range(20, CW, 64)], 0.25, blur=3)
    # nightlight glow washing UP the wall (warm, falls off with height)
    glow(img, AD_NL[0], AD_NL[1], 520, (255, 150, 70), 0.30, sy=1.3)
    glow(img, AD_NL[0], AD_NL[1], 160, (255, 170, 90), 0.55)
    # calendar shadow on the wall (offset up-left, away from the light below-right)
    shapes(img, lambda d: d.polygon([(AD_X0 - 26, AD_Y0 - 20), (AD_X1 - 26, AD_Y0 - 20), (AD_X1 - 26, AD_Y1 - 30), (AD_X0 - 26, AD_Y1 - 30)], fill=(0, 0, 0, 255)), 0.55, blur=18)
    shapes(img, lambda d: d.polygon([(AD_X0 - 40, AD_Y0 - 20), (AD_X1 - 10, AD_Y0 - 20), ((AD_X0 + AD_X1) / 2 - 26, AD_GABLE - 30)], fill=(0, 0, 0, 255)), 0.5, blur=18)
    # the cardboard house: deep red body, green gable, snow on the eaves
    def house(d):
        d.rectangle((AD_X0, AD_Y0, AD_X1, AD_Y1), fill=(120, 26, 30, 255))
        d.polygon([(AD_X0 - 22, AD_Y0 + 6), (AD_X1 + 22, AD_Y0 + 6), ((AD_X0 + AD_X1) / 2, AD_GABLE)], fill=(26, 70, 46, 255))
        d.polygon([(AD_X0 - 26, AD_Y0 + 8), (AD_X1 + 26, AD_Y0 + 8), (AD_X1 + 14, AD_Y0 - 10), (AD_X0 - 14, AD_Y0 - 10)], fill=(220, 222, 230, 255))
    shapes(img, house, blur=0.8)
    # light gradient on the card: brighter toward the nightlight (bottom right)
    yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)
    lit = np.clip(1.25 - np.hypot(xx - AD_NL[0], yy - AD_NL[1]) / 1100, 0.25, 1.0)
    m = np.zeros((CH, CW), np.float32); m[AD_GABLE:AD_Y1, AD_X0 - 30:AD_X1 + 30] = 1
    img *= (1 - m[..., None]) + (m * lit)[..., None]
    # gold stars printed on the card
    rng = np.random.default_rng(40)
    for _ in range(26):
        x = rng.uniform(AD_X0 + 10, AD_X1 - 10); y = rng.uniform(AD_GABLE + 120, AD_Y1 - 10)
        glow(img, x, y, 2.5, (255, 210, 120), 0.7)
    # painted wreath in slot 24
    x0, y0, x1, y1 = _ad_cell(24); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    shapes(img, lambda d: (d.ellipse((cx - 34, cy - 34, cx + 34, cy + 34), outline=(40, 110, 60, 255), width=14),
                           d.ellipse((cx - 8, cy + 22, cx + 8, cy + 38), fill=(200, 40, 40, 255))), blur=0.8)
    # nightlight itself (a little moon plug) + outlet
    shapes(img, lambda d: (d.rounded_rectangle((AD_NL[0] - 34, AD_NL[1] - 50, AD_NL[0] + 34, AD_NL[1] + 50), 10, fill=(40, 36, 34, 255)),
                           d.ellipse((AD_NL[0] - 26, AD_NL[1] - 30, AD_NL[0] + 26, AD_NL[1] + 22), fill=(255, 214, 150, 255))), blur=1)
    # floor line + skirting
    shapes(img, lambda d: d.rectangle((0, 1420, CW, CH), fill=(10, 8, 9, 255)), blur=2)
    add_layer(img, lambda d: d.line((0, 1420, CW, 1420), fill=(255, 160, 90), width=4), 0.18, blur=3)
    return img

def _ad_door(img, n, op, t, bite=0.0, eye=0.0, wide=False):
    """One little door. op 0 = shut (number showing), 1 = swung open on its left hinge (dark compartment showing)."""
    x0, y0, x1, y1 = AD_D24 if wide else _ad_cell(n)
    w, h = x1 - x0, y1 - y0
    fnt = _ad_font(int(h * (0.42 if wide else 0.55)))
    arch = (lambda d, box, col: (d.rectangle((box[0], box[1] + (box[2] - box[0]) / 2, box[2], box[3]), fill=col),
                                 d.ellipse((box[0], box[1], box[2], box[1] + (box[2] - box[0])), fill=col))) if wide else \
           (lambda d, box, col: d.rectangle(box, fill=col))
    if op > 0.02:
        # compartment: dark recess, a little cardboard tray
        shapes(img, lambda d: arch(d, (x0, y0, x1, y1), (14, 6, 8, 255)), blur=0.6)
        add_layer(img, lambda d: d.rectangle((x0 + 4, y1 - 10, x1 - 4, y1 - 4), fill=(120, 70, 40)), 0.5, blur=1)
        if n == 17 and not wide:   # door 17 is WRONG: a faint cold light leaks out of its compartment so the eye finds it in wide shots
            ccx, ccy = (x0 + x1) / 2, (y0 + y1) / 2
            glow(img, ccx, ccy, w * 0.75, (110, 160, 255), 0.30 * op, sy=1.1)
            add_layer(img, lambda d: d.rectangle((x0 + 2, y0 + 2, x1 - 2, y1 - 2), outline=(150, 190, 255), width=3), 0.45 * op, blur=2.5)
        if bite > 0.01:   # tooth-bitten hole through the BACK of the compartment, ragged edge, crumbs
            cx, cy, r = (x0 + x1) / 2, (y0 + y1) / 2 + 4, min(w, h) * 0.42 * bite
            pts = [(cx + math.cos(a) * r * (0.82 + 0.18 * ((k % 2) * 1.0)), cy + math.sin(a) * r * (0.82 + 0.18 * ((k % 2) * 1.0)))
                   for k, a in enumerate(np.linspace(0, 2 * math.pi, 22, endpoint=False))]
            shapes(img, lambda d: d.polygon(pts, fill=(0, 0, 0, 255)), blur=0.5)
            add_layer(img, lambda d: d.line(pts + [pts[0]], fill=(200, 150, 100), width=3), 0.7 * bite, blur=0.6)
            for k in range(7):
                glow(img, x0 + 10 + k * w / 8, y1 - 12, 2.2, (190, 130, 80), 0.8 * bite)
            if eye > 0.01:   # two small eyes peering out of the bitten hole (something is in the wall behind the calendar)
                for sx in (-1, 1):
                    glow(img, cx + sx * r * 0.32, cy - r * 0.05, r * 0.09, (255, 245, 220), 2.6 * eye)
                    glow(img, cx + sx * r * 0.32, cy - r * 0.05, r * 0.35, (255, 220, 170), 0.25 * eye)
        if eye > 0.01 and wide:    # an eye filling the big compartment, looking down-left (at the chair)
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2 + 18
            shapes(img, lambda d: d.ellipse((cx - 50, cy - 30, cx + 50, cy + 30), fill=(215, 205, 180, 255)), alpha=eye, blur=1.2)
            shapes(img, lambda d: d.ellipse((cx - 36, cy - 16, cx - 4, cy + 18), fill=(20, 14, 10, 255)), alpha=eye, blur=0.8)
            glow(img, cx - 26, cy - 6, 3, (255, 255, 240), 1.2 * eye)
            add_layer(img, lambda d: d.arc((cx - 54, cy - 40, cx + 54, cy + 32), 200, 340, fill=(90, 40, 40), width=5), 0.7 * eye, blur=1)
        # the door flap, swung toward us on its left hinge (foreshortened, lit side catching the nightlight)
        fw = w * math.cos(op * math.pi * 0.47); sk = h * 0.10 * op
        poly = [(x0, y0), (x0 - fw * 0.0 - (w - fw) * 0.35, y0 - sk), (x0 - (w - fw) * 0.35 - 0 + 0, y1 + sk), (x0, y1)]
        flap_x = x0 - (w * 0.38) * math.sin(op * math.pi * 0.5)
        poly = [(x0, y0), (flap_x, y0 - sk), (flap_x, y1 + sk), (x0, y1)]
        shapes(img, lambda d: d.polygon(poly, fill=(150, 36, 38, 255)), blur=0.6)
        add_layer(img, lambda d: d.line((flap_x, y0 - sk, flap_x, y1 + sk), fill=(255, 170, 110), width=3), 0.5, blur=1)
    if op < 0.98:
        a = 1 - op
        def face(d):
            arch(d, (x0, y0, x1, y1), (176, 44, 44, 255))
        shapes(img, face, alpha=a, blur=0.6)
        add_layer(img, lambda d: (d.rectangle((x0, y0, x1, y1), outline=(255, 210, 140), width=3) if not wide else
                                  d.ellipse((x0, y0, x1, y0 + w), outline=(255, 210, 140), width=3)), 0.35 * a, blur=0.8)
        def num(d):
            s = str(n); tw = d.textlength(s, font=fnt)
            d.text(((x0 + x1) / 2 - tw / 2, (y0 + y1) / 2 - fnt.size * 0.62 + (18 if wide else 0)), s, font=fnt, fill=(255, 236, 200, 255))
        shapes(img, num, alpha=a, blur=0.4)

def _ad_mom(img, P, t):
    """Mom asleep in the armchair beside your bed (lower-left foreground): head tipped onto her shoulder, open book on her lap,
    face in profile lit warm by the nightlight, breathing."""
    a = P.get("mom", 1.0)
    if a <= 0.01: return
    b = 4 * (0.5 + 0.5 * math.sin(t * 2 * math.pi / 5.0))
    def chair(d):
        d.rounded_rectangle((-60, 1180, 330, 1700), 60, fill=(36, 22, 24, 255))             # chair back
        d.rounded_rectangle((250, 1360, 380, 1700), 40, fill=(30, 18, 20, 255))             # arm
    shapes(img, chair, alpha=a, blur=2)
    def her(d):
        d.rounded_rectangle((40, 1330 - b, 300, 1700), 70, fill=(70, 56, 92, 255))          # cardigan, shoulders (breathe)
        d.ellipse((150, 1205, 262, 1325), fill=(44, 28, 22, 255))                          # hair
        d.ellipse((188, 1232, 268, 1322), fill=(222, 166, 126, 255))                       # face, tipped toward the light
        d.ellipse((258, 1268, 276, 1286), fill=(222, 166, 126, 255))                       # nose
        d.polygon([(250, 1500), (390, 1470), (400, 1520), (262, 1550)], fill=(170, 160, 140, 255))   # open book on her lap
    shapes(img, her, alpha=a, blur=1.0)
    add_layer(img, lambda d: (d.arc((212, 1262, 240, 1278), 20, 160, fill=(50, 26, 20), width=4),        # closed eye
                              d.line((230, 1304, 246, 1302), fill=(130, 60, 50), width=3)), a, blur=0.6)
    add_layer(img, lambda d: (d.arc((188, 1232, 268, 1322), 280, 60, fill=(255, 190, 120), width=4),
                              d.arc((40, 1330 - b, 300, 1500), 280, 350, fill=(255, 180, 110), width=4)), 0.6 * a, blur=1.2)

def sc_advent(P, t):
    """Your bedroom wall at 3 AM: a cardboard advent calendar (a red house, 23 numbered doors + the big arched 24 in the gable) lit
    from below by your moon nightlight, Mom asleep in the armchair by your bed (lower-left).
    Params: opened 0..23 (doors 1..N already open; 16 = mornings so far), d17 0..1 (door 17 swinging open by itself), bite 0..1 (the
    hole bitten through door 17's compartment from inside), upto 17..23 (doors 18..upto clicking open, fractional = mid-swing),
    d24 0..1 (the big door), eye 0..1 (an eye in door 24), fingers 0..1 (long grey fingers curling out over door 24's sill),
    mom 0..1, shake (calendar trembles)."""
    q = lambda v: round(float(v) * 25) / 25                                            # 0.04 steps: swings stay smooth at 30 fps
    img = _ad_doors(int(P.get("opened", 16)), q(P.get("d17", 0.0)), q(P.get("bite", 0.0)), q(P.get("peer", 0.0)), q(P.get("upto", 17.0)),
                    q(P.get("d24", 0.0)), q(P.get("eye", 0.0)), q(P.get("fingers", 0.0))).copy()
    _ad_mom(img, P, t)
    particles(img, t, "dust", 40, (100, 200, 800, 1400), seed=40, col=(255, 200, 150), s=0.35)
    fog(img, t, 0.035, (120, 90, 80))
    sh = P.get("shake", 0.0)
    if sh > 0.01:
        dx = int(math.sin(t * 61) * 4 * sh); img[:] = np.roll(img, dx, axis=1)
    return img

@lru_cache(maxsize=64)
def _ad_doors(opened, d17, bite, peer, upto, d24, eye, fi):
    """The calendar with every door in a given state, cached (23 doors x 4 full-canvas layers per frame made the first render ~45 min)."""
    P = dict(d17=d17, bite=bite, peer=peer, d24=d24, eye=eye, fingers=fi); t = 0.0
    img = _ad_static().copy()
    for n in range(1, 24):
        if n <= opened: op = 1.0
        elif n == 17: op = P.get("d17", 0.0)
        elif n <= int(upto): op = 1.0
        elif n == int(upto) + 1: op = upto - int(upto)
        else: op = 0.0
        _ad_door(img, n, op, t, bite=P.get("bite", 0.0) if n == 17 else 0.0, eye=P.get("peer", 0.0) if n == 17 else 0.0)
    _ad_door(img, 24, P.get("d24", 0.0), t, eye=P.get("eye", 0.0), wide=True)
    fi = P.get("fingers", 0.0)
    if fi > 0.01:   # four long grey fingers hooking over the sill of door 24, pointing down toward the chair
        x0, y0, x1, y1 = AD_D24
        def fingers(d, col, wd):
            for k in range(4):
                bx = x0 + 22 + k * 28; L = (70, 92, 88, 64)[k] * fi
                d.line(((bx, y1 - 18), (bx - 6, y1 + 6), (bx - 14 - k * 4, y1 + L * 0.6), (bx - 22 - k * 5, y1 + L)), fill=col, width=wd, joint="curve")
        shapes(img, lambda d: fingers(d, (8, 8, 10, 255), 22), alpha=min(1, fi * 1.5), blur=2)
        shapes(img, lambda d: fingers(d, (78, 78, 86, 255), 14), alpha=min(1, fi * 1.5), blur=1)
        for k in range(4):
            bx = x0 + 22 + k * 28; L = (70, 92, 88, 64)[k] * fi
            glow(img, bx - 22 - k * 5, y1 + L, 4, (170, 160, 140), 0.8 * fi)
    return img


# ------------------------------------------------------------------ backseat (night drive home, POV from the back seat)
WIPER_T = 3.4          # wiper period in GLOBAL seconds (sound.py's "car" bed thunks on the same clock)
BS_VP = (450, 520)     # vanishing point of the road through the windshield
BS_WS = [(120, 330), (780, 330), (850, 770), (50, 770)]   # windshield quad

@lru_cache(maxsize=1)
def _bs_static():
    """Static layers: the night road through the windshield (snowbanks, pines, sky), its mask, and the dark cabin around it."""
    out = canvas((10, 14, 30), (22, 28, 46))
    vx, vy = BS_VP
    def land(d):
        d.polygon([(0, vy), (CW, vy), (CW, CH), (0, CH)], fill=(30, 34, 46, 255))                       # snowfield
        d.polygon([(vx - 6, vy), (vx + 6, vy), (CW * 0.86, 790), (CW * 0.14, 790)], fill=(48, 50, 62, 255))   # road (packed snow)
        rng = np.random.default_rng(11)
        for side in (-1, 1):                                                                       # pines shrinking to the VP
            for i in range(16):
                f = (i / 15) ** 1.6; x = vx + side * (40 + f * 520) + rng.uniform(-10, 10); h = 30 + f * 330; by = vy + 6 + f * 150
                d.polygon([(x, by - h), (x - h * 0.28, by), (x + h * 0.28, by)], fill=(6, 9, 16, 255))
    shapes(out, land, blur=0.8)
    glow(out, vx, 770, 330, (200, 215, 255), 0.30, sy=0.55)                                         # headlight pool on the snow
    glow(out, vx, 640, 150, (200, 215, 255), 0.25, sy=0.6)
    add_layer(out, lambda d: [d.line((vx + s * 8, vy + 2, vx + s * 330, 790), fill=(170, 180, 210), width=5) for s in (-1, 1)], 0.35, blur=2)  # snowbank edges
    m = Image.new("L", (CW, CH), 0); ImageDraw.Draw(m).polygon(BS_WS, fill=255)
    mask = cv2.GaussianBlur(np.asarray(m, np.float32) / 255, (0, 0), 1.5)[..., None]
    cab = canvas((7, 8, 13), (3, 3, 6))
    def cabin(d):
        d.polygon([(0, 0), (CW, 0), (CW, 300), (0, 300)], fill=(10, 10, 15, 255))                    # headliner
        d.polygon([(0, 300), (120, 330), (50, 770), (0, 780)], fill=(12, 12, 17, 255))                 # left A-pillar
        d.polygon([(CW, 300), (780, 330), (850, 770), (CW, 780)], fill=(12, 12, 17, 255))              # right A-pillar
        d.rectangle((0, 760, CW, 900), fill=(9, 9, 13, 255))                                          # dashboard
        d.polygon([(0, 790), (CW, 790), (CW, 830), (0, 830)], fill=(14, 13, 17, 255))
    shapes(cab, cabin)
    return out, mask, cab

def _bs_road(img, t, speed=1.0):
    """Moving parts outside: lane dashes rushing toward us, snow streaking out of the dark from the vanishing point."""
    vx, vy = BS_VP
    def dashes(d):
        for i in range(7):
            p = ((t * 0.55 * speed + i / 7) % 1.0) ** 2.2; y = vy + 6 + p * 280; w = 2 + p * 16; l = 6 + p * 70
            d.polygon([(vx - w / 2, y), (vx + w / 2, y), (vx + w * 0.7, y + l), (vx - w * 0.7, y + l)], fill=(210, 190, 120))
    add_layer(img, dashes, 0.7, blur=0.8)
    rng = np.random.default_rng(5)
    ang = rng.uniform(0, 2 * math.pi, 90); off = rng.uniform(0, 1, 90); sp = rng.uniform(0.6, 1.3, 90)
    def flakes(d):
        for a, o, s in zip(ang, off, sp):
            p = (t * 0.7 * s * speed + o) % 1.0; r0 = 20 + p ** 3 * 640; r1 = r0 * (1 + 0.10 + p * 0.25)
            x0, y0 = vx + math.cos(a) * r0, vy + math.sin(a) * r0 * 0.75; x1, y1 = vx + math.cos(a) * r1, vy + math.sin(a) * r1 * 0.75
            d.line((x0, y0, x1, y1), fill=(235, 240, 255), width=max(1, int(1 + p * 4)))
    add_layer(img, flakes, 0.75, blur=0.7)

def _bs_wipers(img, t):
    w = (t % WIPER_T) / WIPER_T
    a = math.sin(min(1.0, w / 0.32) * math.pi) if w < 0.32 else 0.0                      # one up-and-back sweep per period
    def wip(d):
        for px, L in ((250, 300), (560, 300)):
            th = math.radians(178 - a * 95)
            d.line((px, 772, px + math.cos(th) * L, 772 - math.sin(th) * L), fill=(5, 5, 8, 255), width=9)
    shapes(img, wip, blur=0.6)

def _bs_driver(img, P, t, dash):
    """The driver from behind: it = 0 -> Mom (hair, normal height, warm hand); it = 1 -> the thing (head too high against the roof,
    long neck, long grey fingers draped over the wheel). turn 0..1: its head turns back to you (eyes + grin on the silhouette)."""
    it = P.get("it", 1.0); tall = P.get("tall", it); turn = P.get("turn", 0.0)
    hx, hy = 245, 640 - 95 * tall; hr = 72
    def body(d, col):
        d.polygon([(hx - 24 + 6 * tall, hy + 40), (hx + 24 - 6 * tall, hy + 40), (hx + 34, 760), (hx - 34, 760)], fill=col)    # neck
        d.ellipse((hx - hr * (1 - 0.15 * tall), hy - hr * (1.12 + 0.2 * tall), hx + hr * (1 - 0.15 * tall), hy + hr), fill=col)   # head
        if it < 0.5:                                                                     # Mom's hair: shoulder-length, a clip
            d.polygon([(hx - hr * 1.05, hy - 10), (hx + hr * 1.05, hy - 10), (hx + hr * 1.2, hy + 120), (hx - hr * 1.2, hy + 120)], fill=col)
    shapes(img, lambda d: body(d, (5, 5, 8, 255)), blur=1.0)
    add_layer(img, lambda d: d.arc((hx - hr, hy - hr * 1.2, hx + hr, hy + hr), 200, 340, fill=(190, 200, 235), width=4), 0.45, blur=2)   # snow-light rim
    if turn > 0.01:
        eyes(img, hx, hy + 6, hr, turn, col=(235, 240, 225), grin=turn * it)
    # steering wheel (its right side shows past the headrest) + the hand gripping it at two o'clock, rim-lit amber from the cluster
    WB = (170, 752, 480, 930)
    shapes(img, lambda d: d.arc(WB, 185, 355, fill=(10, 10, 13, 255), width=18))
    add_layer(img, lambda d: d.arc(WB, 290, 352, fill=(255, 160, 80), width=4), 0.6 * dash, blur=1.2)
    gx, gy = 452, 784                                                                      # where the hand grips the rim
    if it < 0.5:
        shapes(img, lambda d: d.ellipse((gx - 22, gy - 16, gx + 22, gy + 18), fill=(150, 104, 80, 255)), blur=0.8)
    else:
        hd = P.get("hand", 1.0)
        # back of the hand lies along the rim; four long fingers fan over the front of the rim and hang down, each 3 jointed
        # tapering segments curling in at the tip; the thumb hooks round on our side. Nails pale yellow.
        F = []
        for k in range(4):                                                                 # parallel, slightly fanned, all curling the same way
            L = 40 + 7 * (1.5 - abs(k - 1.5)); a = math.radians(90 + (k - 1.5) * 12); x, y = gx - 36 + k * 25, gy + 4; pts = [(x, y)]
            for seg, bend in ((1.0, 0), (0.85, 14), (0.7, 26)):
                a += math.radians(bend); x += math.cos(a) * L * seg; y += math.sin(a) * L * seg; pts.append((x, y))
            F.append(pts)
        def hand(d, col, w0):
            d.polygon([(gx - 44, gy - 30), (gx + 40, gy - 36), (gx + 48, gy + 6), (gx - 40, gy + 12)], fill=col)          # back of the hand
            d.polygon([(gx - 44, gy - 30), (gx - 30, gy - 2), (gx - 120, gy - 30), (gx - 130, gy - 58)], fill=col)      # wrist back toward the driver
            for pts in F:
                for j_ in range(3):
                    w = max(3, int(w0 * (1 - 0.22 * j_))); d.line((pts[j_], pts[j_ + 1]), fill=col, width=w)
                    x_, y_ = pts[j_ + 1]; d.ellipse((x_ - w * 0.6, y_ - w * 0.6, x_ + w * 0.6, y_ + w * 0.6), fill=col)      # knuckle
            d.line(((gx + 40, gy - 6), (gx + 58, gy + 18), (gx + 50, gy + 40)), fill=col, width=int(w0 * 0.9))               # thumb
        # it must READ at phone size in frame 1: the snow-light from the windshield falls on it from above (cold, opposite the warm
        # dash), so the grey skin is pale against the black rim, with a cold top rim + the amber underglow from the cluster.
        glow(img, gx - 10, gy + 40, 80, (170, 185, 230), 0.10 * hd, sy=0.7)                    # cold pool the hand sits in
        add_layer(img, lambda d: hand(d, (255, 160, 80), 19), 0.22 * dash * hd, blur=3)              # amber rim around the silhouette
        shapes(img, lambda d: hand(d, (112, 116, 130, 255), 11), alpha=hd, blur=0.6)
        add_layer(img, lambda d: hand(d, (200, 210, 240), 3), 0.16 * hd, blur=1.2)                    # cold highlight down the bones
        add_layer(img, lambda d: [d.ellipse((p_[-1][0] - 4, p_[-1][1] - 4, p_[-1][0] + 4, p_[-1][1] + 5), fill=(190, 175, 110)) for p_ in F], 0.6 * hd, blur=0.5)

def _bs_mirror(img, P, t, dash):
    """Rear-view mirror: the driver's eyes find yours. it 0 = Mom's warm eyes; 1 = grey skin, the same eyes too pale.
    blink 0..1 closes the lids (2 quick blinks = Mom's sign), eyes 0..1 how lit the reflection is."""
    x0, y0, x1, y1 = 270, 345, 630, 445; it = P.get("it", 1.0); e = P.get("meyes", 1.0); bl = P.get("blink", 0.0)
    if "blinks" in P:                                                                      # Mom's sign: two quick blinks over the shot
        q = P["blinks"]; bl = max(bl, math.exp(-((q - 0.35) / 0.07) ** 2), math.exp(-((q - 0.62) / 0.07) ** 2))
    shapes(img, lambda d: (d.rectangle((440, 300, 460, 350), fill=(14, 14, 18, 255)), d.rounded_rectangle((x0 - 10, y0 - 10, x1 + 10, y1 + 10), 26, fill=(16, 16, 20, 255))))
    sk = np.array((150, 108, 84), np.float32) * (1 - it) + np.array((96, 100, 108), np.float32) * it
    mi = Image.new("RGBA", (CW, CH), (0, 0, 0, 0)); d = ImageDraw.Draw(mi)
    d.rounded_rectangle((x0, y0, x1, y1), 20, fill=(12, 12, 18, 255))
    if e > 0:
        d.rectangle((x0 + 8, y0 + 18, x1 - 8, y1 - 8), fill=tuple(int(c * (0.35 + 0.65 * e)) for c in sk) + (255,))      # band of face
        d.rectangle((x0 + 8, y0, x1 - 8, y0 + 26), fill=(30, 22, 20, 255) if it < 0.5 else (40, 42, 48, 255))           # hairline / brow
        for s in (-1, 1):
            ex, ey = (x0 + x1) / 2 + s * 78, y0 + 58
            d.ellipse((ex - 38, ey - 20 * (1 - bl) - 2, ex + 38, ey + 20 * (1 - bl) + 2), fill=(232, 226, 214, 255))     # whites
            if bl < 0.8:
                ir = (12, 10, 10) if it > 0.5 else (70, 46, 30)
                d.ellipse((ex - 14, ey - 14 * (1 - bl), ex + 14, ey + 14 * (1 - bl)), fill=ir + (255,))
            d.line((ex - 44, ey - 22 * (1 - bl) - 6, ex + 44, ey - 22 * (1 - bl) - 6), fill=(20, 16, 16, 255), width=8)  # lid / brow line
    a = np.asarray(mi, np.float32) / 255; m = a[..., 3:4]; img[:] = img * (1 - m) + a[..., :3] * m
    glow(img, 520, 360, 60, (200, 210, 255), 0.10)                                       # glass sheen
    add_layer(img, lambda d: d.rounded_rectangle((x0, y0, x1, y1), 20, outline=(120, 130, 170), width=3), 0.5, blur=1)
    if e > 0 and it > 0.5:                                                                  # its eyes catch the dash light: a cold pinprick
        for s in (-1, 1): glow(img, (x0 + x1) / 2 + s * 78 + 5, y0 + 52, 4, (255, 255, 255), 1.2 * e * (1 - bl))

def _bs_mom(img, P, t, dash):
    """Mom asleep in the passenger seat, head against her window, face turned toward the middle (lit amber from the dash).
    mom 0..1 visible, momeyes 0..1 eyes open, look 0..1 her eyes slide to the driver."""
    a = P.get("mom", 1.0)
    if a <= 0.01: return
    b = 2.5 * (0.5 + 0.5 * math.sin(t * 2 * math.pi / 4.6)); ey = P.get("momeyes", 0.0); lk = P.get("look", 0.0)
    hx, hy = 700, 640
    def her(d):
        d.ellipse((hx - 30, hy - 100, hx + 110, hy + 70), fill=(36, 22, 18, 255))           # hair against the window
        d.ellipse((hx - 66, hy - 70, hx + 34, hy + 50), fill=(196, 140, 106, 255))          # face (3/4, turned to the middle)
        d.ellipse((hx - 60, hy + 20, hx - 10, hy + 62), fill=(196, 140, 106, 255))          # chin
        d.polygon([(hx - 62, hy - 8), (hx - 80, hy + 18), (hx - 58, hy + 22)], fill=(196, 140, 106, 255))   # nose
        d.polygon([(hx - 10, hy + 40), (hx + 70, hy + 30), (hx + 110, 830), (hx - 60, 830)], fill=(70, 80, 110, 255))   # coat collar
        d.polygon([(hx + 30, hy - 60), (hx + 110, hy - 90), (hx + 120, hy + 80), (hx + 50, hy + 40)], fill=(30, 18, 15, 255))  # hair fall
        d.chord((hx - 72, hy - 92, hx + 44, hy + 10), 180, 360, fill=(40, 25, 20, 255))                 # hair over the top of her head
        d.polygon([(hx - 70, hy - 40), (hx - 40, hy - 52), (hx - 58, hy - 6)], fill=(40, 25, 20, 255))          # loose strand at the temple
    shapes(img, her, alpha=a, blur=0.8)
    if ey < 0.5:
        add_layer(img, lambda d: (d.arc((hx - 48, hy - 22, hx - 14, hy - 6), 20, 160, fill=(50, 26, 20), width=5),
                                  d.arc((hx - 52, hy + 26, hx - 28, hy + 36), 20, 160, fill=(110, 60, 50), width=3)), a, blur=0.6)
    else:
        k = (ey - 0.5) * 2 * a
        shapes(img, lambda d: d.ellipse((hx - 50, hy - 28, hx - 12, hy - 6), fill=(236, 230, 220, 255)), alpha=k)
        shapes(img, lambda d: d.ellipse((hx - 44 - 6 * lk, hy - 24, hx - 30 - 6 * lk, hy - 10), fill=(40, 26, 18, 255)), alpha=k)
    add_layer(img, lambda d: d.arc((hx - 66, hy - 70, hx + 34, hy + 50), 100, 220, fill=(255, 170, 90), width=5), 0.6 * a * dash, blur=1.5)
    add_layer(img, lambda d: d.line((hx + 30, 800 - b, hx + 100, 790 - b), fill=(160, 180, 230), width=3), 0.2 * a, blur=1)   # breathing collar edge

def sc_backseat(P, t):
    """Night drive home, POV from the back seat behind the driver: windshield on the snowy highway (headlight pool, lane dashes and
    snow rushing at us, wipers on WIPER_T), the dashboard glow the one warm key, the rear-view mirror at the top with the driver's eyes,
    Mom asleep against the passenger window, the driver seen from behind (it 0 = Mom, 1 = the thing), your seatbelt + knees in front.
    Params: it, tall, turn, hand, meyes, blink, mom, momeyes, look, dash (dashboard glow), speed, sign 0..1 (a green exit sign passing)."""
    out, mask, cab = _bs_static()
    o = out.copy(); _bs_road(o, t, P.get("speed", 1.0))
    sg = P.get("sign", 0.0)
    if sg > 0:                                                                            # a green road sign sliding past on the right
        sx = 560 + sg * 260; sy = 470 - sg * 60; s = 0.5 + sg * 0.9
        shapes(o, lambda d: (d.rectangle((sx, sy, sx + 120 * s, sy + 54 * s), fill=(20, 90, 50, 255)),
                             d.rectangle((sx + 50 * s, sy + 54 * s, sx + 56 * s, sy + 140 * s), fill=(20, 22, 26, 255))), blur=0.6)
        add_layer(o, lambda d: d.rectangle((sx + 4, sy + 4, sx + 120 * s - 4, sy + 54 * s - 4), outline=(220, 240, 220), width=2), 0.6, blur=0.5)
    img = cab * (1 - mask) + o * mask
    dash = P.get("dash", 1.0) * (0.92 + 0.08 * math.sin(t * 1.7))
    _bs_wipers(img, t)
    glow(img, 250, 815, 70, (255, 150, 60), 0.75 * dash, sy=0.45)                           # instrument cluster
    glow(img, 470, 830, 40, (90, 200, 190), 0.45 * dash, sy=0.6)                            # centre screen
    glow(img, 450, 820, 380, (255, 140, 70), 0.08 * dash, sy=0.6)
    _bs_mirror(img, P, t, dash)
    _bs_driver(img, P, t, dash)
    # front seat backs (both), headrests; Mom leans against the window above the right seat
    def seats(d):
        d.rounded_rectangle((70, 860, 400, 1420), 50, fill=(13, 13, 18, 255)); d.rounded_rectangle((160, 700, 330, 830), 34, fill=(15, 15, 20, 255))
        d.rounded_rectangle((510, 860, 840, 1420), 50, fill=(13, 13, 18, 255))
        d.rectangle((215, 828, 230, 870), fill=(20, 20, 24, 255)); d.rectangle((262, 828, 277, 870), fill=(20, 20, 24, 255))
    _bs_mom(img, P, t, dash)
    shapes(img, seats, blur=0.8)
    add_layer(img, lambda d: (d.arc((70, 860, 400, 1100), 200, 340, fill=(255, 150, 70), width=4), d.arc((510, 860, 840, 1100), 200, 340, fill=(255, 150, 70), width=4)), 0.25 * dash, blur=2)
    # you: seatbelt across, knees under a blanket at the bottom (depth), the side-window snow light on the left
    br = math.sin(t * 1.4) * 3
    shapes(img, lambda d: (d.polygon([(600, 1180), (650, 1180), (260, CH), (200, CH)], fill=(22, 22, 28, 255)),
                           d.ellipse((60, 1420 + br, 460, 1700 + br), fill=(26, 22, 30, 255)), d.ellipse((440, 1430 + br, 860, 1720 + br), fill=(24, 20, 28, 255))), blur=3)
    add_layer(img, lambda d: d.arc((60, 1420 + br, 460, 1700 + br), 200, 330, fill=(170, 180, 230), width=5), 0.25, blur=3)
    glow(img, 0, 900, 160, (150, 170, 230), 0.12, sy=2.0)
    fog(img, t, 0.02)
    return img



# ------------------------------------------------------------------ musicbox (Grandma's music box on your dresser, 2:20 AM)
MB_BOX = (560, 880, 760, 962)     # front face of the music box (x0, y0, x1, y1)
MB_KEY = (782, 918)               # the brass key on its right side
MB_NL = (848, 1150)               # warm plug-in nightlight low on the wall by the dresser
MB_GMA = (200, 1240)              # rocking-chair runner contact point (Grandma, lower left)

@lru_cache(maxsize=1)
def _mb_static():
    """Bedroom wall, moonlit window (upper left) with its cold shaft falling across to the dresser, the dresser with drawers, the
    music box body, the nightlight, the floor. Cached: only Grandma, the dancer, the key, the lid mirror and the hand move."""
    img = room((16, 20, 36), (7, 8, 15), (11, 10, 13))
    add_layer(img, lambda d: [d.line((x, 0, x, FLOORY), fill=(32, 34, 58), width=8) for x in range(24, CW, 58)], 0.18, blur=3)   # wallpaper
    window(img, 70, 250, 330, 640, 0.0, moon=1.0, snow=False)
    shaft(img, 70, 330, 640, 480, 900, col=(120, 150, 230), s=0.10)
    glow(img, MB_NL[0], MB_NL[1], 420, (255, 150, 70), 0.24, sy=1.2)                       # nightlight wash up the wall
    # dresser: top slab, body, three drawers with brass knobs, legs; shadow on the wall behind it (offset away from the moon)
    shapes(img, lambda d: d.polygon([(470, 940), (900, 940), (900, 1250), (470, 1250)], fill=(0, 0, 0, 255)), 0.45, blur=20)
    def dresser(d):
        d.rectangle((430, 990, 870, 1262), fill=(30, 20, 16, 255))
        d.polygon([(410, 962), (890, 962), (880, 992), (420, 992)], fill=(46, 31, 24, 255))         # top slab front edge
        d.polygon([(420, 952), (880, 952), (890, 962), (410, 962)], fill=(60, 42, 32, 255))         # top surface sliver
        for k in range(3):
            y0 = 1006 + k * 82; d.rectangle((448, y0, 852, y0 + 70), fill=(36, 24, 19, 255), outline=(22, 15, 12, 255), width=4)
        d.rectangle((440, 1262, 462, 1290), fill=(20, 14, 12, 255)); d.rectangle((838, 1262, 860, 1290), fill=(20, 14, 12, 255))
    shapes(img, dresser, blur=0.8)
    for k in range(3):
        for x in (560, 740): glow(img, x, 1041 + k * 82, 5, (255, 200, 120), 0.9)
    add_layer(img, lambda d: d.line((410, 962, 890, 962), fill=(200, 210, 250), width=3), 0.35, blur=1.5)   # moon on the slab edge
    # the box body: walnut with a brass keyhole plate and inlaid border
    x0, y0, x1, y1 = MB_BOX
    def box(d):
        d.polygon([(x0 + 18, y0 - 22), (x1 + 18, y0 - 22), (x1, y0), (x0, y0)], fill=(70, 40, 26, 255))      # top rim (inside dark below)
        d.polygon([(x0 + 30, y0 - 16), (x1 + 8, y0 - 16), (x1 - 6, y0 - 3), (x0 + 12, y0 - 3)], fill=(20, 12, 12, 255))  # open well
        d.rectangle((x0, y0, x1, y1), fill=(84, 46, 28, 255))
        d.polygon([(x1, y0), (x1 + 18, y0 - 22), (x1 + 18, y1 - 20), (x1, y1)], fill=(54, 30, 20, 255))       # right side
        d.rectangle((x0 + 10, y0 + 10, x1 - 10, y1 - 10), outline=(150, 110, 60, 255), width=3)
        d.ellipse(((x0 + x1) / 2 - 10, y0 + 30, (x0 + x1) / 2 + 10, y0 + 52), fill=(170, 130, 70, 255))
    shapes(img, box, blur=0.7)
    glow(img, (x0 + x1) / 2, y1 + 6, 140, (0, 0, 0), 0.0)
    # nightlight plug
    shapes(img, lambda d: (d.rounded_rectangle((MB_NL[0] - 24, MB_NL[1] - 36, MB_NL[0] + 24, MB_NL[1] + 36), 8, fill=(44, 38, 34, 255)),
                           d.ellipse((MB_NL[0] - 17, MB_NL[1] - 22, MB_NL[0] + 17, MB_NL[1] + 14), fill=(255, 210, 140, 255))), blur=1)
    glow(img, MB_NL[0], MB_NL[1] - 4, 60, (255, 170, 90), 0.5)
    return img

def _mb_lid(img, P, t):
    """Open lid standing up behind the box, a little oval mirror inside it. mirror 0..1: two pale eyes in the glass, behind the dancer."""
    x0, y0, x1, y1 = MB_BOX; mi = P.get("mirror", 0.0)
    lx0, lx1, ly0, ly1 = x0 + 22, x1 + 16, y0 - 160, y0 - 22
    shapes(img, lambda d: d.polygon([(lx0, ly1), (lx1, ly1), (lx1 - 6, ly0), (lx0 + 6, ly0)], fill=(76, 42, 26, 255)), blur=0.7)
    cx, cy, rx, ry = (lx0 + lx1) / 2, (ly0 + ly1) / 2 - 4, 66, 50
    shapes(img, lambda d: d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=(40, 46, 66, 255)), blur=0.6)
    glow(img, cx + 24, cy - 18, 26, (210, 220, 255), 0.35)                                  # the moon caught in the glass
    add_layer(img, lambda d: d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), outline=(190, 150, 80), width=4), 0.7, blur=0.8)
    if mi > 0.01:   # in the mirror: a long grey face right behind where the dancer stands (nothing is there in the room)
        shapes(img, lambda d: d.ellipse((cx - 34, cy - 46, cx + 30, cy + 54), fill=(92, 96, 106, 255)), alpha=0.85 * mi, blur=2)
        for s in (-1, 1):
            glow(img, cx - 2 + s * 13, cy - 8, 3.2, (255, 255, 245), 2.0 * mi); glow(img, cx - 2 + s * 13, cy - 8, 12, (230, 235, 255), 0.25 * mi)

def _mb_dancer(img, P, t):
    """The little ballerina on her spindle in the box. ang = rotation (radians); face 0..1 turns her to face the chair (left)."""
    x0, y0, x1, y1 = MB_BOX; cx, fy = (x0 + x1) / 2 + 8, y0 - 12; h = 86
    ang = P.get("_ang", 0.0); c = math.cos(ang); s_ = math.sin(ang)
    w = 0.35 + 0.65 * abs(c)                                                                   # foreshortening as she turns
    def her(d, col):
        d.line((cx, fy, cx, fy - h * 0.42), fill=col, width=4)                                  # leg + spindle
        d.ellipse((cx - 30 * w, fy - h * 0.52, cx + 30 * w, fy - h * 0.36), fill=col)          # tutu
        d.polygon([(cx - 6 * w, fy - h * 0.46), (cx + 6 * w, fy - h * 0.46), (cx + 5 * w, fy - h * 0.78), (cx - 5 * w, fy - h * 0.78)], fill=col)
        d.line((cx - 4 * w, fy - h * 0.76, cx - 20 * w, fy - h * 1.0, cx - 4 * w, fy - h * 1.06), fill=col, width=3)   # arms in a ring
        d.line((cx + 4 * w, fy - h * 0.76, cx + 20 * w, fy - h * 1.0, cx + 4 * w, fy - h * 1.06), fill=col, width=3)
        d.ellipse((cx - 8, fy - h * 0.94, cx + 8, fy - h * 0.78), fill=col)                    # head
    shapes(img, lambda d: her(d, (226, 200, 196, 255)), blur=0.6)
    add_layer(img, lambda d: d.ellipse((cx - 30 * w, fy - h * 0.52, cx + 30 * w, fy - h * 0.36), outline=(255, 255, 255), width=2), 0.25, blur=0.8)
    # face direction: a dark dot for her painted eyes slides with sin(ang); visible only when facing us-ish
    if c > -0.2:
        ex = cx + s_ * 5
        add_layer(img, lambda d: d.ellipse((ex - 2, fy - h * 0.88, ex + 2, fy - h * 0.85), fill=(60, 20, 30)), -0.6)
    glow(img, cx, fy - h * 0.5, 40, (200, 210, 255), 0.10)

def _mb_key(img, P, t):
    """Brass butterfly key on the box's right side; turn = how many turns it has made (fractional = mid-turn)."""
    kx, ky = MB_KEY; a = P.get("turn", 0.0) * 2 * math.pi
    sx = math.cos(a)                                                                         # the wings rotate in the side plane
    def key(d, col):
        d.rectangle((kx - 10, ky - 4, kx + 8, ky + 4), fill=col)                               # stem out of the box side
        for s in (-1, 1):
            wy = ky + s * 22 * sx; d.ellipse((kx + 2, min(ky, wy) - 9, kx + 26, max(ky, wy) + 9), fill=col)
    shapes(img, lambda d: key(d, (176, 132, 62, 255)), blur=0.6)
    glow(img, kx + 14, ky - 10 * sx, 8, (255, 220, 150), 0.6)

def _mb_hand(img, P, t):
    """A long grey arm out of the dark gap between the dresser and the wall (right edge, above the slab): a thin forearm bending at
    the elbow, a big bony hand whose long jointed fingers pinch the key. hand 0..1 reach, peek 0..1 two eyes in the gap."""
    hd = P.get("hand", 0.0); pk = P.get("peek", 0.0)
    if pk > 0.01:
        for s in (-1, 1): glow(img, 876 + s * 11, 560, 3.0, (255, 252, 235), 1.6 * pk); glow(img, 876 + s * 11, 560, 12, (230, 235, 255), 0.2 * pk)
    if hd <= 0.01: return
    kx, ky = MB_KEY; a = P.get("turn", 0.0) * 2 * math.pi; wob = math.sin(a) * 7
    gx, gy = kx + 46 + (1 - hd) * 120, ky - 34 + wob                                       # wrist / back of the hand
    F = []
    for k in range(4):                                                                       # four long fingers fanning down-left onto the key
        L = (30, 36, 34, 26)[k]; an = math.radians(118 + k * 14); x, y = gx - 20 + k * 4, gy - 10 + k * 8; pts = [(x, y)]
        for seg, bend in ((1.0, 0), (0.9, 24), (0.75, 30)):
            an += math.radians(bend); x += math.cos(an) * L * seg; y += math.sin(an) * L * seg; pts.append((x, y))
        F.append(pts)
    def arm(d, col, w0):
        d.line(((CW + 40, 640), (874, 700), (858, 790), (gx + 18, gy - 4)), fill=col, width=w0, joint="curve")     # upper arm, elbow, forearm
        d.polygon([(gx + 22, gy - 20), (gx - 24, gy - 16), (gx - 22, gy + 30), (gx + 16, gy + 16)], fill=col)          # back of the hand
        for pts in F:
            for j_ in range(3):
                w = max(3, int(w0 * (0.85 - 0.15 * j_))); d.line((pts[j_], pts[j_ + 1]), fill=col, width=w)
                x_, y_ = pts[j_ + 1]; d.ellipse((x_ - w * 0.6, y_ - w * 0.6, x_ + w * 0.6, y_ + w * 0.6), fill=col)   # knuckles
        d.line(((gx - 10, gy + 24), (gx - 30, gy + 46), (gx - 48, gy + 50)), fill=col, width=int(w0 * 0.55))     # thumb under the key
    glow(img, gx - 20, gy + 20, 90, (170, 185, 230), 0.10 * hd)                            # it sits in the moon shaft
    add_layer(img, lambda d: arm(d, (255, 160, 80), 22), 0.14 * hd, blur=3)                # warm rim from the nightlight below
    shapes(img, lambda d: arm(d, (8, 8, 11, 255), 20), alpha=min(1, hd * 1.4), blur=2)
    shapes(img, lambda d: arm(d, (128, 132, 146, 255), 13), alpha=min(1, hd * 1.4), blur=0.7)
    add_layer(img, lambda d: arm(d, (210, 220, 250), 3), 0.20 * hd, blur=1.0)              # cold highlight down the bones
    add_layer(img, lambda d: [d.ellipse((p_[-1][0] - 4, p_[-1][1] - 4, p_[-1][0] + 4, p_[-1][1] + 4), fill=(190, 175, 110)) for p_ in F], 0.55 * hd, blur=0.5)

def _mb_gma(img, P, t):
    """Grandma asleep in her rocking chair by your bed (lower left), shawl and grey bun, knitting in her lap, rim-lit by the window.
    rock 0..1 sway amount, gmaeyes 0..1 (lids), lips 0..1 (lips moving: she's whispering), gma 0..1 visible."""
    a = P.get("gma", 1.0)
    if a <= 0.01: return
    rk = P.get("rock", 0.25) * math.sin(t * 2 * math.pi / 3.1); ang = rk * 0.06
    px, py = MB_GMA; ca, sa = math.cos(ang), math.sin(ang)
    R = lambda x, y: (px + (x - px) * ca - (y - py) * sa, py + (x - px) * sa + (y - py) * ca)
    def chair(d, col):
        d.arc((40, 1170, 380, 1290), 10, 170, fill=col, width=12)                              # runner (stays on the floor)
        for p in ([(90, 1250), (104, 1250), (124, 900), (108, 900)], [(300, 1250), (314, 1250), (300, 1110), (286, 1110)],
                  [(86, 1100), (330, 1100), (330, 1124), (86, 1124)], [(100, 880), (150, 860), (156, 1100), (110, 1100)]):
            d.polygon([R(*q) for q in p], fill=col)
    def her(d, col, skin, hair):
        b = 2.0 * math.sin(t * 2 * math.pi / 4.4)
        d.polygon([R(*q) for q in [(150, 935 - b), (180, 925 - b), (250, 940 - b), (282, 1000), (300, 1100), (330, 1180), (180, 1190), (124, 1100), (126, 990)]], fill=col)   # shawl/body, slumped
        d.line([R(250, 980), R(276, 1060), R(300, 1100)], fill=(54, 44, 64, 255), width=26, joint='curve')   # arm resting toward the lap
        d.polygon([R(*q) for q in [(170, 940 - b), (250, 945 - b), (230, 990), (186, 990)]], fill=(70, 50, 62, 255))   # shawl fold under the chin
        d.polygon([R(*q) for q in [(240, 1090), (360, 1100), (370, 1150), (250, 1160)]], fill=(60, 50, 70, 255))                     # lap blanket
        hx, hy = R(205, 890 - b)
        d.ellipse((hx - 40, hy - 46, hx + 40, hy + 44), fill=skin)                                # face, tipped forward asleep
        d.ellipse((hx - 46, hy - 62, hx + 30, hy - 8), fill=hair)                                 # grey hair
        d.ellipse((hx - 54, hy - 76, hx - 16, hy - 40), fill=hair)                                # bun
        d.polygon([(hx + 30, hy - 6), (hx + 48, hy + 10), (hx + 30, hy + 14)], fill=skin)         # nose (3/4 toward the box)
    shapes(img, lambda d: chair(d, (12, 9, 9, 255)), alpha=a, blur=0.8)
    shapes(img, lambda d: her(d, (44, 36, 54, 255), (128, 98, 88, 255), (150, 150, 162, 255)), alpha=a, blur=0.8)
    glow(img, R(205, 890)[0] + 30, R(205, 890)[1] + 10, 60, (255, 150, 80), 0.05 * a)                     # faint warm on her cheek
    hx, hy = R(205, 890)
    # knitting needles + yarn in the lap, catching the moon
    add_layer(img, lambda d: (d.line(R(250, 1110) + R(330, 1060), fill=(210, 215, 235), width=3), d.line(R(262, 1118) + R(338, 1080), fill=(210, 215, 235), width=3)), 0.5 * a, blur=0.8)
    add_layer(img, lambda d: d.line((hx - 4, hy - 4, hx + 30, hy - 6), fill=(230, 235, 255), width=2), 0.25 * a, blur=0.6)   # glasses glint
    ey = P.get("gmaeyes", 0.0); lp_ = P.get("lips", 0.0)
    if ey < 0.5:
        add_layer(img, lambda d: d.arc((hx - 2, hy - 8, hx + 22, hy + 6), 20, 160, fill=(60, 30, 26), width=4), a, blur=0.6)
    else:
        shapes(img, lambda d: d.ellipse((hx + 2, hy - 10, hx + 22, hy + 4), fill=(232, 226, 214, 255)), alpha=a)
        shapes(img, lambda d: d.ellipse((hx + 12, hy - 7, hx + 20, hy + 1), fill=(30, 20, 16, 255)), alpha=a)
    mo = 2 + 7 * lp_ * (0.5 + 0.5 * math.sin(t * 17))
    shapes(img, lambda d: d.ellipse((hx + 6, hy + 20, hx + 24, hy + 20 + mo), fill=(70, 30, 30, 255)), alpha=a, blur=0.5)
    add_layer(img, lambda d: d.arc((hx - 46, hy - 62, hx + 40, hy + 44), 190, 300, fill=(200, 215, 255), width=5), 0.55 * a, blur=1.5)   # moon rim
    add_layer(img, lambda d: d.line(R(130, 960) + R(120, 1100), fill=(200, 215, 255), width=4), 0.35 * a, blur=2)

def sc_musicbox(P, t):
    """Your bedroom at 2:20 AM, POV from your bed: Grandma asleep in the rocking chair (lower left, rim-lit by the moon window above
    her), the dresser across the room with Grandma's walnut music box open on top (lid mirror, little ballerina, brass key on its right
    side), a warm plug-in nightlight low by the dresser, your blanket edge in the foreground.
    Params: play 0..1 (the dancer spins: speed), face 0..1 (she stops turned toward the chair), turn (key turns made, float),
    hand 0..1 (a long grey arm out of the gap behind the dresser, on the key), mirror 0..1 (a face in the lid mirror), gma, gmaeyes,
    lips, rock, shake."""
    img = _mb_static().copy()
    _mb_lid(img, P, t)
    pl = P.get("play", 0.0); fc = P.get("face", 0.0)
    spin = (t * 2.6 * pl) % (2 * math.pi)
    P = dict(P); P["_ang"] = spin * (1 - fc) + (-math.pi / 2 + 0.25) * fc
    _mb_dancer(img, P, t)
    _mb_key(img, P, t)
    _mb_hand(img, P, t)
    _mb_gma(img, P, t)
    particles(img, t, "dust", 45, (120, 600, 760, 1150), seed=81, col=(200, 215, 255), s=0.35)      # dust in the moon shaft
    br = math.sin(t * 1.3) * 3                                                                     # your blanket, breathing (fg depth)
    shapes(img, lambda d: (d.ellipse((-120, 1440 + br, 520, 1820 + br), fill=(30, 26, 40, 255)), d.ellipse((380, 1470 + br, 1040, 1840 + br), fill=(26, 22, 36, 255))), blur=4)
    add_layer(img, lambda d: d.arc((-120, 1440 + br, 520, 1820 + br), 200, 320, fill=(170, 185, 240), width=5), 0.22, blur=3)
    fog(img, t, 0.03)
    sh = P.get("shake", 0.0)
    if sh > 0.01:
        dx = int(math.sin(t * 61) * 4 * sh); img[:] = np.roll(img, dx, axis=1)
    return img

# ---- 2026-12-16 23:30 UTC run: `toothpillow` scene (Reel 43 Paper Star)
TP_CUP = (150, 905, 212, 975)      # little clear cup on the nightstand (the tooth inside)
TP_EDGE = 1110                     # far edge of the mattress (eye level from the pillow)
TP_STAR = (190, 1400)              # where the paper star sits on the sheet, by the pillow

_TP_CACHE = {}
def _tp_static():
    """Bedroom from your pillow, lying on your side: moon window upper left, the door ajar on the far wall with the warm hall light
    Mom leaves on, the nightstand beyond the mattress edge (lamp off, Mom's yellow sticky note with a heart), the rumpled sheet."""
    if "s" in _TP_CACHE: return _TP_CACHE["s"]
    img = room((15, 19, 34), (6, 7, 14), (10, 10, 14))
    add_layer(img, lambda d: [d.line((x, 0, x, TP_EDGE), fill=(30, 33, 56), width=6) for x in range(20, CW, 52)], 0.16, blur=3)
    window(img, 70, 210, 320, 590, 0.0, moon=1.0, snow=False)
    door(img, 560, 330, 790, 1060, open_=0.22, light=(255, 186, 110), leak=1.0)
    glow(img, 640, 1050, 260, (255, 160, 80), 0.10, sy=0.4)                                  # hall light pooling on the floor
    # nightstand (only its top + upper body shows above the mattress edge), lamp off
    shapes(img, lambda d: (d.rectangle((40, 975, 380, TP_EDGE + 10), fill=(30, 21, 17, 255)),
                           d.polygon([(26, 958), (394, 958), (384, 978), (36, 978)], fill=(52, 36, 28, 255)),
                           d.rectangle((60, 992, 360, 1060), outline=(20, 14, 11, 255), width=4)), blur=0.8)
    glow(img, 210, 1026, 5, (255, 205, 130), 0.8)                                            # drawer knob
    add_layer(img, lambda d: d.line((26, 958, 394, 958), fill=(190, 205, 250), width=3), 0.35, blur=1.5)
    shapes(img, lambda d: (d.polygon([(300, 950), (350, 950), (336, 820), (314, 820)], fill=(24, 22, 26, 255)),
                           d.polygon([(270, 820), (380, 820), (360, 740), (290, 740)], fill=(48, 44, 52, 255))), blur=0.8)   # lamp (off)
    # Mom's sticky note propped against the lamp: yellow square, two scribble lines, a red heart
    shapes(img, lambda d: d.polygon([(232, 900), (296, 896), (300, 956), (236, 960)], fill=(196, 172, 70, 255)), blur=0.6)
    add_layer(img, lambda d: (d.line((244, 914, 284, 912), fill=(60, 50, 30), width=3), d.line((244, 928, 278, 926), fill=(60, 50, 30), width=3)), -0.5)
    shapes(img, lambda d: (d.ellipse((254, 932, 268, 946), fill=(190, 40, 50, 255)), d.ellipse((264, 932, 278, 946), fill=(190, 40, 50, 255)),
                           d.polygon([(255, 941), (277, 941), (266, 954)], fill=(190, 40, 50, 255))), blur=0.4)
    # the sheet: rumpled cool fabric from the far edge to us, folds catching the moon
    shapes(img, lambda d: d.polygon([(0, TP_EDGE), (CW, TP_EDGE - 6), (CW, CH), (0, CH)], fill=(34, 38, 56, 255)), blur=1.2)
    for k in range(7):
        y = TP_EDGE + 40 + k * 70
        add_layer(img, lambda d, y=y, k=k: d.arc((-200 + k * 40, y - 30, 700 + k * 30, y + 60), 195, 330, fill=(150, 165, 220), width=4), 0.10, blur=4)
        shapes(img, lambda d, y=y, k=k: d.arc((-180 + k * 40, y - 10, 720 + k * 30, y + 80), 200, 330, fill=(12, 12, 20, 255), width=6), alpha=0.35, blur=5)
    add_layer(img, lambda d: d.line((0, TP_EDGE, CW, TP_EDGE - 6), fill=(170, 185, 240), width=3), 0.30, blur=1.5)   # moon on the edge
    shaft(img, 70, 320, 590, 300, 760, col=(120, 150, 230), s=0.08)
    _TP_CACHE["s"] = img
    return img

def _tp_cup(img, P, t):
    """Clear plastic cup on the nightstand. tooth 0..1 (your little tooth inside), tip 0..1 (knocked over, rolled onto its side)."""
    x0, y0, x1, y1 = TP_CUP; tp = P.get("tip", 0.0); th = P.get("tooth", 1.0)
    if tp < 0.5:
        shapes(img, lambda d: d.polygon([(x0, y0), (x1, y0), (x1 - 8, y1), (x0 + 8, y1)], fill=(120, 140, 170, 255)), alpha=0.35, blur=0.6)
        add_layer(img, lambda d: (d.line((x0, y0, x0 + 8, y1), fill=(200, 215, 255), width=2), d.ellipse((x0, y0 - 6, x1, y0 + 6), outline=(200, 215, 255), width=2)), 0.45, blur=0.6)
        if th > 0.01:
            cx = (x0 + x1) / 2
            shapes(img, lambda d: (d.rounded_rectangle((cx - 11, y1 - 26, cx + 11, y1 - 8), 5, fill=(236, 232, 220, 255)),
                                   d.polygon([(cx - 10, y1 - 10), (cx - 4, y1 - 10), (cx - 6, y1 - 2)], fill=(236, 232, 220, 255)),
                                   d.polygon([(cx + 4, y1 - 10), (cx + 10, y1 - 10), (cx + 6, y1 - 2)], fill=(236, 232, 220, 255))), alpha=th, blur=0.5)
            glow(img, cx, y1 - 18, 14, (255, 255, 240), 0.35 * th)
    else:   # on its side, mouth toward us, empty
        shapes(img, lambda d: d.polygon([(x0 - 10, y1 - 34), (x1 + 20, y1 - 30), (x1 + 20, y1), (x0 - 4, y1 - 2)], fill=(120, 140, 170, 255)), alpha=0.35, blur=0.6)
        add_layer(img, lambda d: d.ellipse((x1 + 8, y1 - 34, x1 + 30, y1 + 2), outline=(200, 215, 255), width=2), 0.5, blur=0.6)

def _tp_star(img, P, t):
    """Mom's paper star on the sheet by the pillow. star 0..1 visible, heart 0..1 the red heart on one point, open 0..1 unfolded flat
    with a tooth lying in the middle (grey, long, not a child's)."""
    st = P.get("star", 0.0)
    if st <= 0.01: return
    cx, cy = TP_STAR; op = P.get("open", 0.0); hr = P.get("heart", 1.0)
    if op < 0.5:
        R1, R2 = 92, 38; pts = []
        for k in range(10):
            a = -math.pi / 2 + k * math.pi / 5; r = R1 if k % 2 == 0 else R2; pts.append((cx + r * math.cos(a), cy + r * 0.62 * math.sin(a)))
        shapes(img, lambda d: d.polygon([(x + 4, y + 10) for x, y in pts], fill=(0, 0, 0, 255)), alpha=0.5 * st, blur=6)
        shapes(img, lambda d: d.polygon(pts, fill=(214, 206, 180, 255)), alpha=st, blur=0.6)
        add_layer(img, lambda d: [d.line((cx, cy, pts[k][0], pts[k][1]), fill=(255, 255, 255), width=2) for k in range(0, 10, 2)], 0.18 * st, blur=0.8)
        if hr > 0.01:   # heart on the top point
            hx, hy = pts[0][0], pts[0][1] + 14
            shapes(img, lambda d: (d.ellipse((hx - 9, hy - 6, hx + 1, hy + 4), fill=(200, 36, 48, 255)), d.ellipse((hx - 1, hy - 6, hx + 9, hy + 4), fill=(200, 36, 48, 255)),
                                   d.polygon([(hx - 9, hy), (hx + 9, hy), (hx, hy + 10)], fill=(200, 36, 48, 255))), alpha=st * hr, blur=0.3)
    else:   # unfolded square with crease lines; a long grey adult tooth in the middle
        q = [(cx - 92, cy - 40), (cx + 86, cy - 46), (cx + 96, cy + 52), (cx - 86, cy + 58)]
        shapes(img, lambda d: d.polygon([(x + 5, y + 12) for x, y in q], fill=(0, 0, 0, 255)), alpha=0.5 * st, blur=8)
        shapes(img, lambda d: d.polygon(q, fill=(206, 198, 172, 255)), alpha=st, blur=0.6)
        add_layer(img, lambda d: (d.line(q[0] + q[2], fill=(0, 0, 0), width=2), d.line(q[1] + q[3], fill=(0, 0, 0), width=2)), -0.25 * st)
        hx, hy = cx - 62, cy - 30
        shapes(img, lambda d: (d.ellipse((hx - 9, hy - 6, hx + 1, hy + 4), fill=(200, 36, 48, 255)), d.ellipse((hx - 1, hy - 6, hx + 9, hy + 4), fill=(200, 36, 48, 255)),
                               d.polygon([(hx - 9, hy), (hx + 9, hy), (hx, hy + 10)], fill=(200, 36, 48, 255))), alpha=st, blur=0.3)
        shapes(img, lambda d: (d.rounded_rectangle((cx - 14, cy - 10, cx + 14, cy + 16), 6, fill=(150, 146, 128, 255)),
                               d.polygon([(cx - 12, cy + 12), (cx - 2, cy + 12), (cx - 8, cy + 44)], fill=(130, 126, 110, 255)),
                               d.polygon([(cx + 2, cy + 12), (cx + 12, cy + 12), (cx + 8, cy + 40)], fill=(130, 126, 110, 255))), alpha=st * min(1, (op - 0.5) * 2), blur=0.5)

def _tp_hand(img, P, t):
    """A long grey hand creeping up over the far mattress edge (from the gap by the nightstand) and along the sheet under the pillow.
    fingers 0..1 = how far it has crept; peek 0..1 = the top of a grey head and two eyes rising over the mattress edge."""
    pk = P.get("peek", 0.0); fg = P.get("fingers", 0.0)
    if pk > 0.01:
        hy = TP_EDGE + 70 - 120 * pk; hx = 640
        def head(d, col):
            d.ellipse((hx - 78, hy - 70, hx + 78, hy + 150), fill=col)
            for s_ in (-1, 1):                                                                   # long fingers hooked over the edge
                for k in range(4):
                    fx = hx + s_ * (110 + k * 30); d.line((fx, TP_EDGE + 30, fx + s_ * 6, TP_EDGE - 26, fx + s_ * 20, TP_EDGE - 6, fx + s_ * 24, TP_EDGE + 10), fill=col, width=15, joint="curve")
            d.rectangle((0, TP_EDGE - 2, CW, CH), fill=(0, 0, 0, 0))                           # clip: nothing below the mattress edge
        shapes(img, lambda d: head(d, (96, 100, 112, 255)), alpha=min(1, pk * 1.3), blur=1.2)
        add_layer(img, lambda d: (d.arc((hx - 78, hy - 70, hx + 78, hy + 150), 200, 330, fill=(200, 215, 255), width=4),
                                  d.rectangle((0, TP_EDGE - 2, CW, CH), fill=(0, 0, 0))), 0.4 * pk, blur=1.2)
        if hy + 20 < TP_EDGE - 8:
            for s_ in (-1, 1):
                glow(img, hx + s_ * 26, hy + 20, 5.0, (255, 252, 236), 2.0 * pk); glow(img, hx + s_ * 26, hy + 20, 18, (230, 235, 255), 0.25 * pk)
    if fg <= 0.01: return
    e = 1 - (1 - min(1, fg)) ** 3                                                             # eased creep
    gx, gy = 290 + 150 * e, TP_EDGE + 30 + 200 * e                                            # back of the hand moves toward the pillow
    F = []
    for k in range(4):
        L = (70, 82, 76, 60)[k]; an = math.radians(30 + k * 12 - 14 * e); x, y = gx + 18, gy - 16 + k * 13; pts = [(x, y)]
        for seg, bend in ((1.0, 0), (0.9, 16), (0.75, 22)):
            an += math.radians(bend); x += math.cos(an) * L * seg; y += math.sin(an) * L * seg; pts.append((x, y))
        F.append(pts)
    def arm(d, col, w0, poly=True):
        d.line(((250, TP_EDGE - 20), (262, TP_EDGE + 10), (gx - 30, gy - 6)), fill=col, width=w0 + 4, joint="curve")
        if poly: d.polygon([(gx - 40, gy - 32), (gx + 26, gy - 24), (gx + 30, gy + 44), (gx - 34, gy + 28)], fill=col)
        d.line(((gx - 10, gy + 30), (gx + 10, gy + 70), (gx + 46, gy + 84)), fill=col, width=int(w0 * 0.6), joint='curve')
        for pts in F:
            for j_ in range(3):
                w = max(3, int(w0 * (0.8 - 0.14 * j_))); d.line((pts[j_], pts[j_ + 1]), fill=col, width=w)
                x_, y_ = pts[j_ + 1]; d.ellipse((x_ - w * 0.6, y_ - w * 0.6, x_ + w * 0.6, y_ + w * 0.6), fill=col)
    shapes(img, lambda d: arm(d, (0, 0, 0, 255), 26), alpha=0.45 * e, blur=10)                # contact shadow on the sheet
    shapes(img, lambda d: arm(d, (8, 8, 11, 255), 26), alpha=min(1, fg * 1.5), blur=2)
    shapes(img, lambda d: arm(d, (126, 130, 144, 255), 18), alpha=min(1, fg * 1.5), blur=0.7)
    add_layer(img, lambda d: arm(d, (210, 220, 250), 3, poly=False), 0.22 * e, blur=1.0)
    add_layer(img, lambda d: arm(d, (255, 160, 80), 18), 0.06 * e, blur=3)                    # faint hall-light rim

def _tp_pillow(img, P, t):
    """Your pillow, huge in the right foreground (you're lying on it). lift 0..1 raises its near-left corner off the sheet, a black
    gap underneath (the fingers go in there)."""
    lf = P.get("lift", 0.0); br = math.sin(t * 1.4) * 3
    up = 70 * lf * (0.9 + 0.1 * math.sin(t * 9))
    shapes(img, lambda d: d.polygon([(540, 1290), (980, 1250), (980, 1640), (510, 1640)], fill=(0, 0, 0, 255)), alpha=0.6, blur=16)
    if lf > 0.01:
        shapes(img, lambda d: d.polygon([(518, 1330), (700, 1300), (740, 1420), (510, 1470)], fill=(2, 2, 5, 255)), alpha=min(1, lf * 2), blur=4)
        if P.get("fingers", 0) > 0.6:   # pale fingertips glinting inside the gap
            for k in range(3): glow(img, 560 + k * 26, 1390 + k * 6, 4, (210, 220, 250), 0.9 * lf)
    def pil(d, col):
        d.rounded_rectangle((530, 1240 - up + br, 1160, 1700), 120, fill=col)
        d.polygon([(530, 1340 - up + br), (600, 1255 - up + br), (720, 1250 + br), (720, 1700), (510, 1700)], fill=col)
    shapes(img, lambda d: pil(d, (58, 62, 84, 255)), blur=3)
    add_layer(img, lambda d: d.arc((530, 1240 - up + br, 1160, 1500), 190, 290, fill=(170, 185, 240), width=6), 0.30, blur=3)   # moon on the top seam
    add_layer(img, lambda d: d.line((600, 1260 - up + br, 1000, 1246 + br), fill=(255, 170, 90), width=4), 0.06, blur=4)
    shapes(img, lambda d: [d.arc((560 + k * 90, 1300 + br, 740 + k * 90, 1460 + br), 200, 300, fill=(30, 32, 48, 255), width=5) for k in range(4)], alpha=0.4, blur=4)

def sc_toothpillow(P, t):
    """Your bed at 3:10 AM, POV from your pillow (lying on your side): moon window upper left, door ajar with the warm hall light Mom
    leaves on, the nightstand beyond the mattress edge (tooth cup + Mom's sticky-note heart), your pillow huge in the right foreground.
    Params: tooth, tip (the cup), star/heart/open (the paper star on the sheet), fingers (grey hand creeping over the edge and under the
    pillow), lift (pillow corner rises), peek (a grey head + eyes over the mattress edge), shake."""
    img = _tp_static().copy()
    _tp_cup(img, P, t)
    _tp_star(img, P, t)
    _tp_hand(img, P, t)
    _tp_pillow(img, P, t)
    particles(img, t, "dust", 40, (80, 600, 760, 1100), seed=43, col=(200, 215, 255), s=0.35)
    fog(img, t, 0.03)
    sh = P.get("shake", 0.0)
    if sh > 0.01:
        dx = int(math.sin(t * 61) * 4 * sh); img[:] = np.roll(img, dx, axis=1)
    return img

# ---- 2026-12-17 00:30 UTC run: `solstice` scene (for the longest-night Part 1, Dec 20-21)
SL_WIN = (210, 250, 690, 800)      # the big kitchen window over the sink (yard, snow, no dawn)
SL_CLOCK = (628, 930, 872, 1010)   # stove clock panel (big green digits, phone-readable)

_SL_CACHE = {}
def _sl_static():
    """Kitchen at the end of the longest night, from your chair at the table: big window over the sink (black yard, snow, bare
    trees, no moon), counter + sink, the stove on the right with its clock panel, the table edge in the foreground."""
    if "s" in _SL_CACHE: return _SL_CACHE["s"]
    img = room((18, 20, 32), (7, 8, 14), (10, 9, 12))
    x0, y0, x1, y1 = SL_WIN
    img[y0:y1, x0:x1] = canvas((4, 6, 14), (12, 16, 30))[y0:y1, x0:x1]
    def yard(d):
        rng = np.random.default_rng(21)
        d.polygon([(x0, y1 - 150), (x0 + 200, y1 - 170), (x1, y1 - 140), (x1, y1), (x0, y1)], fill=(26, 30, 46, 255))   # snow field (dim: no moon, no dawn)
        for i in range(7):                                                                    # bare trees on the far fence line
            tx = x0 + 30 + i * 70 + rng.uniform(-20, 20); ty = y1 - 160; h = rng.uniform(170, 300)
            d.line((tx, ty, tx + rng.uniform(-8, 8), ty - h), fill=(6, 8, 14, 255), width=7)
            for k in range(5):
                by = ty - h * (0.35 + 0.12 * k); s_ = 1 if k % 2 else -1
                d.line((tx, by, tx + s_ * rng.uniform(30, 60), by - rng.uniform(30, 60)), fill=(6, 8, 14, 255), width=3)
        d.rectangle((x0, y1 - 172, x1, y1 - 166), fill=(14, 16, 24, 255))                     # fence rail
    shapes(img, yard, blur=0.8)
    add_layer(img, lambda d: d.line((x0, y1 - 150, x0 + 200, y1 - 170, x1, y1 - 140), fill=(120, 135, 180), width=3), 0.25, blur=2)
    def frame(d):
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        d.rectangle((x0 - 16, y0 - 16, x1 + 16, y1 + 16), outline=(12, 11, 14, 255), width=24)
        d.rectangle((mx - 7, y0, mx + 7, y1), fill=(12, 11, 14, 255)); d.rectangle((x0, my - 7, x1, my + 7), fill=(12, 11, 14, 255))
    shapes(img, frame)
    # frost creeping in from the pane corners
    add_layer(img, lambda d: [d.ellipse((cx - 90, cy - 90, cx + 90, cy + 90), fill=(150, 170, 220)) for cx, cy in ((x0, y0), (x1, y0), (x0, y1), (x1, y1))], 0.10, blur=30)
    # counter + sink under the window, the stove on the right
    shapes(img, lambda d: (d.rectangle((0, 840, 610, FLOORY), fill=(22, 20, 22, 255)), d.rectangle((-10, 824, 620, 848), fill=(44, 42, 46, 255)),
                           d.rectangle((300, 828, 600, 842), fill=(18, 18, 22, 255)),
                           d.line((450, 828, 450, 760, 500, 742), fill=(70, 72, 80, 255), width=9, joint="curve")), blur=0.8)
    for k in range(4): shapes(img, lambda d, k=k: d.rectangle((14 + k * 150, 880, 144 + k * 150, 1200), outline=(12, 11, 13, 255), width=4), blur=0.6)
    shapes(img, lambda d: (d.rectangle((620, 880, 890, FLOORY), fill=(30, 30, 34, 255)), d.rectangle((612, 862, 898, 884), fill=(52, 52, 58, 255)),
                           d.rectangle(SL_CLOCK, fill=(6, 8, 8, 255)), d.rectangle((650, 1050, 860, 1210), outline=(14, 14, 16, 255), width=6)), blur=0.8)
    for k in range(4): glow(img, 650 + k * 70, 1030, 6, (120, 125, 140), 0.5)                 # stove knobs
    # the table edge in the foreground (wood, warm side lit later by the candle)
    shapes(img, lambda d: d.polygon([(0, 1250), (CW, 1230), (CW, CH), (0, CH)], fill=(40, 26, 18, 255)), blur=1.0)
    add_layer(img, lambda d: [d.line((0, 1290 + k * 70, CW, 1270 + k * 72), fill=(70, 46, 30), width=3) for k in range(5)], 0.25, blur=2)
    _SL_CACHE["s"] = img
    return img

def _sl_clock(img, P, t):
    """Green stove-clock digits. clock = text (e.g. '9:40'), ampm shown small; blink 0..1 makes the colon blink."""
    txt = str(P.get("clock", "9:40")); x0, y0, x1, y1 = SL_CLOCK
    colon = (math.sin(t * math.pi) > 0) or P.get("blink", 0.0) < 0.5
    shown = txt if colon else txt.replace(":", " ")
    def digits(d, col):
        f = _ad_font(64); w = d.textlength(shown, font=f)
        d.text(((x0 + x1) / 2 - w / 2 - 14, y0 + 6), shown, font=f, fill=col)
        d.text((x1 - 46, y0 + 40), P.get("ampm", "AM"), font=_ad_font(22), fill=col)
    add_layer(img, lambda d: digits(d, (70, 255, 140)), 0.9, blur=0)
    add_layer(img, lambda d: digits(d, (70, 255, 140)), 0.6, blur=6)
    glow(img, (x0 + x1) / 2, (y0 + y1) / 2, 120, (60, 255, 130), 0.06)

def _sl_outside(img, P, t):
    """dawn 0..1 = a thin grey line of morning on the horizon (that should be there and isn't), eyes 0..1 = two pale eyes low in the
    yard, near 0..1 = the thing has crossed the yard and stands right at the glass (tall dark shape, eyes high), hand 0..1 = a long
    grey hand pressed flat on the lower-left pane, frost blooming around it."""
    x0, y0, x1, y1 = SL_WIN
    keep = img.copy()
    dw = P.get("dawn", 0.0)
    if dw > 0.01: add_layer(img, lambda d: d.rectangle((x0, y1 - 200, x1, y1 - 165), fill=(120, 110, 120)), 0.35 * dw, blur=18)
    ey = P.get("eyes", 0.0); nr = P.get("near", 0.0)
    if nr > 0.01:
        e = 1 - (1 - min(1, nr)) ** 3; cx = 450; top = y1 - 170 - 420 * e
        hw = 58 + 36 * e; sw = 150 + 130 * e; sy = top + 150 + 70 * e
        def body(d):
            d.ellipse((cx - hw, top, cx + hw, top + 2.5 * hw), fill=(2, 2, 6, 255))                   # long head
            d.chord((cx - sw, sy - 40, cx + sw, sy + 1.6 * sw), 180, 360, fill=(2, 2, 6, 255))    # hunched shoulders
            rt = sy + 0.8 * sw - 40                                                               # torso; early in the approach it is still below the sill
            if rt < y1 + 10: d.rectangle((cx - sw, rt, cx + sw, y1 + 10), fill=(2, 2, 6, 255))
            d.polygon([(cx - hw * 0.6, top + 2.2 * hw), (cx + hw * 0.6, top + 2.2 * hw), (cx + hw, sy + 10), (cx - hw, sy + 10)], fill=(2, 2, 6, 255))
        shapes(img, body, alpha=min(1, nr * 1.4), blur=1.5)
        add_layer(img, lambda d: (d.arc((cx - hw, top, cx + hw, top + 2.5 * hw), 200, 340, fill=(90, 100, 140), width=3),
                                  d.arc((cx - sw, sy - 40, cx + sw, sy + 1.6 * sw), 190, 350, fill=(90, 100, 140), width=3)), 0.25 * nr, blur=2)
        eyes(img, cx, top + 0.9 * hw, 1.5 * hw, min(1, nr * 1.3))
    elif ey > 0.01:
        eyes(img, 470, y1 - 175, 34, ey)
        glow(img, 470, y1 - 150, 30, (140, 150, 190), 0.08 * ey, sy=0.3)                          # faint shine on the snow under them
    particles(img, t, "snow", 40, (x0, y0, x1, y1), seed=61, col=(200, 210, 240), s=0.45)
    outside = np.ones((CH, CW, 1), np.float32); outside[y0:y1, x0:x1] = 0
    img[:] = img * (1 - outside) + keep * outside
    hd = P.get("hand", 0.0)
    if hd > 0.01:
        hx, hy = 330, 660; keep2 = img.copy()
        def hand(d, col):
            d.rounded_rectangle((hx - 52, hy - 40, hx + 52, hy + 60), 30, fill=col)                 # palm
            d.polygon([(hx - 40, hy + 50), (hx + 40, hy + 50), (hx + 30, hy + 130), (hx - 30, hy + 130)], fill=col)   # wrist
            for k, (L, a) in enumerate(((128, -104), (160, -94), (150, -84), (124, -74))):        # four long fingers, two knuckles each
                r = math.radians(a); bx = hx - 39 + k * 26; by = hy - 34; px, py = bx, by
                for j, (seg, bend, w) in enumerate(((0.42, 0, 21), (0.33, 4, 18), (0.25, 6, 15))):
                    r += math.radians(bend * (1 if k > 1 else -1)); nx, ny = px + math.cos(r) * L * seg, py + math.sin(r) * L * seg
                    d.line((px, py, nx, ny), fill=col, width=w); d.ellipse((nx - w / 2, ny - w / 2, nx + w / 2, ny + w / 2), fill=col); px, py = nx, ny
            d.line((hx - 48, hy + 10, hx - 92, hy - 30, hx - 108, hy - 70), fill=col, width=20, joint="curve")   # thumb
            d.ellipse((hx - 118, hy - 80, hx - 98, hy - 60), fill=col)
        add_layer(img, lambda d: hand(d, (170, 185, 225)), 0.22 * hd, blur=26)                   # frost blooming round it
        shapes(img, lambda d: hand(d, (150, 154, 168, 255)), alpha=min(1, hd * 1.4), blur=1.2)   # pale, pressed flat = lit
        add_layer(img, lambda d: hand(d, (220, 230, 255)), 0.12 * hd, blur=3)
        img[:] = img * (1 - outside) + keep2 * outside                                         # it's on the glass: clip to the panes

def _sl_mom(img, P, t, fk):
    """Mom asleep at the table, head on her folded arms by her mug. head 0..1 lifts her head; momeyes 0..1 opens her eyes."""
    a = P.get("mom", 1.0)
    if a <= 0.01: return
    b = 3.0 * (0.5 + 0.5 * math.sin(t * 2 * math.pi / 5.0)); hu = 60 * P.get("head", 0.0)
    def her(d):
        d.ellipse((-60, 1150 - b, 300, 1330), fill=(70, 60, 90, 255))                          # shoulders in a lilac sweater
        d.rounded_rectangle((0, 1236, 330, 1300), 30, fill=(78, 68, 100, 255))                  # folded arms on the table
        d.ellipse((176, 1190 - hu - b, 256, 1264 - hu - b), fill=(196, 142, 108, 255))         # cheek turned toward us
        d.ellipse((80, 1128 - hu - b, 232, 1250 - hu - b), fill=(40, 26, 20, 255))             # hair over most of her head
        d.polygon([(150, 1150 - hu - b), (232, 1170 - hu - b), (214, 1214 - hu - b)], fill=(40, 26, 20, 255))   # fringe over her brow
        d.rounded_rectangle((330, 1200, 392, 1270), 10, fill=(150, 40, 40, 255))               # her red mug
        d.arc((380, 1214, 412, 1250), 270, 90, fill=(150, 40, 40, 255), width=8)
    shapes(img, her, alpha=a, blur=0.8)
    ey = P.get("momeyes", 0.0)
    if ey < 0.5:
        shapes(img, lambda d: d.arc((214, 1218 - hu - b, 240, 1230 - hu - b), 20, 160, fill=(70, 36, 28, 255), width=4), alpha=a, blur=0.6)
    else:   # her eyes open: small dark pupils with a warm catchlight (a person, not a monster)
        k_ = (ey - 0.5) * 2 * a
        shapes(img, lambda d: (d.ellipse((216, 1214 - hu - b, 230, 1228 - hu - b), fill=(240, 236, 228, 255)), d.ellipse((220, 1217 - hu - b, 228, 1225 - hu - b), fill=(20, 12, 10, 255))), alpha=k_, blur=0.4)
        glow(img, 226, 1218 - hu - b, 1.6, (255, 230, 200), 1.2 * k_)
    add_layer(img, lambda d: (d.arc((176, 1190 - hu - b, 256, 1264 - hu - b), 330, 50, fill=(255, 170, 100), width=4),
                              d.line((392, 1204, 392, 1266), fill=(255, 180, 110), width=3)), 0.8 * a * fk, blur=1.2)

def sc_solstice(P, t):
    """Kitchen at the end of the longest night (Dec 21), from your chair: big window over the sink onto a black snowy yard, the stove
    clock in big green digits (clock='9:40', ampm), Mom asleep on her arms at the table with her mug, the one candle you keep lit until
    the sun comes back (the only warm light). Params: clock, ampm, blink, candle 0..1 (lit), blown 0..1, dawn, eyes, near, hand,
    mom, head, momeyes, shake."""
    img = _sl_static().copy()
    _sl_clock(img, P, t)
    _sl_outside(img, P, t)
    ck = P.get("candle", 1.0)
    fk = ck * (0.85 + 0.15 * math.sin(t * 17))
    if ck > 0.01: add_layer(img, lambda d: d.polygon([(0, 1250), (CW, 1230), (CW, CH), (0, CH)], fill=(255, 150, 70)), 0.07 * fk, blur=40)
    _sl_mom(img, P, t, fk)
    candle_flame(img, 520, 1300, 1.5, t, k=ck, blown=P.get("blown", 0.0))
    particles(img, t, "dust", 30, (200, 820, 900, 1240), seed=51, col=(255, 200, 150), s=0.25 * max(ck, 0.2))
    fog(img, t, 0.025)
    sh = P.get("shake", 0.0)
    if sh > 0.01:
        dx = int(math.sin(t * 61) * 4 * sh); img[:] = np.roll(img, dx, axis=1)
    return img

# ---- 2026-12-17 02:30 UTC run: `bunkbed` scene (Reel 44 Top Bunk)
BK_RAIL = 520                      # top of the top bunk's front rail (the underside of her bunk fills everything above)
BK_SLATS = [36, 92, 158, 236, 326, 428]   # slat centre lines (closer together toward the top: we look up at an angle)

_BK_CACHE = {}
def _bk_static():
    """Bottom bunk, POV lying on your back with your head propped: the underside of your sister's top bunk fills the top third
    (mattress ticking between pine slats, her glow-in-the-dark star stickers), the thick front rail, the bed posts and ladder on the
    right, and beyond the rail the bedroom: moon window left (the only real light), the door ajar on the hall nightlight, your
    blanket and knees in the foreground."""
    if "s" in _BK_CACHE: return _BK_CACHE["s"]
    img = room((16, 19, 34), (7, 8, 15), (10, 9, 12))
    window(img, 110, 650, 360, 1010, 0.0, moon=1.0, snow=False)
    shaft(img, 110, 360, 1010, 240, 720, col=(120, 150, 230), s=0.10)
    door(img, 470, 640, 650, 1240, open_=0.18, light=(255, 180, 105), leak=0.7)
    # her empty desk under the window side (chair pushed in, a lamp, nothing on it)
    shapes(img, lambda d: (d.rectangle((60, 1060, 400, 1084), fill=(40, 30, 24, 255)), d.rectangle((76, 1084, 96, FLOORY), fill=(26, 20, 16, 255)),
                           d.rectangle((364, 1084, 384, FLOORY), fill=(26, 20, 16, 255)),
                           d.rounded_rectangle((180, 1010, 290, 1180), 12, fill=(18, 16, 18, 255)),
                           d.line((330, 1060, 330, 990, 300, 975), fill=(30, 30, 34, 255), width=6),
                           d.polygon([(278, 960), (322, 960), (310, 990), (290, 990)], fill=(40, 40, 46, 255))), blur=0.8)
    add_layer(img, lambda d: d.line((60, 1060, 400, 1060), fill=(170, 190, 245), width=3), 0.30, blur=1.5)
    # underside of the top bunk: dark mattress ticking (faint stripes) over the whole top band
    img[:BK_RAIL] = canvas((22, 24, 34), (30, 32, 44))[:BK_RAIL]
    add_layer(img, lambda d: [d.line((x, 0, x + 40, BK_RAIL), fill=(60, 66, 90), width=4) for x in range(-40, CW, 34)], 0.10, blur=1.5)
    # bed posts + ladder (right), thick pine, moonlit on the left faces
    shapes(img, lambda d: (d.rectangle((0, 0, 46, CH), fill=(40, 28, 20, 255)), d.rectangle((852, 0, 900, CH), fill=(40, 28, 20, 255)),
                           d.rectangle((760, BK_RAIL, 782, CH), fill=(44, 31, 22, 255)),
                           [d.rectangle((782, y, 852, y + 18), fill=(44, 31, 22, 255)) for y in (700, 880, 1060, 1240)]), blur=0.8)
    add_layer(img, lambda d: (d.line((47, 0, 47, CH), fill=(170, 190, 245), width=3), d.line((761, BK_RAIL, 761, CH), fill=(170, 190, 245), width=2)), 0.22, blur=1.5)
    # your blanket in the foreground: quilt hump over your knees, folds catching the moon
    shapes(img, lambda d: (d.polygon([(0, 1330), (260, 1300), (520, 1210), (700, 1250), (900, 1300), (900, CH), (0, CH)], fill=(48, 40, 66, 255))), blur=2)
    for k in range(5):
        add_layer(img, lambda d, k=k: d.arc((120 + k * 70, 1230 + k * 40, 900 - k * 30, 1500 + k * 50), 200, 320, fill=(160, 170, 230), width=4), 0.10, blur=4)
    add_layer(img, lambda d: d.line((260, 1300, 520, 1210, 700, 1250), fill=(170, 185, 240), width=4), 0.28, blur=3)
    for k in range(3):
        shapes(img, lambda d, k=k: d.rectangle((0, 1380 + k * 70, CW, 1386 + k * 70), fill=(30, 24, 44, 255)), alpha=0.5, blur=3)   # quilt seams
    _BK_CACHE["s"] = img
    return img

def _bk_jolt(P):
    """Knock jolt 0..1 at the slat3/slat2 sfx hit times (shot start + 0.17 s, every 0.33 s)."""
    n = int(round(P.get("knock", 0))); tl = P.get("_tl", 0.0); j = 0.0
    for i in range(n):
        dt = tl - (0.17 + 0.33 * i)
        if dt >= 0: j = max(j, math.exp(-dt * 14))
    return j

def _bk_slats(img, P, t):
    """Pine slats under her mattress (drawn live so they can bow). sag 0..1 = something heavy lying up there: the slats bow down in a
    long body shape and the ticking bulges dark between them. knock = jolt on the slat over your face, dust drifting down."""
    sg = P.get("sag", 0.0); jt = _bk_jolt(P); br = 1.5 * math.sin(t * 2 * math.pi / 4.5) * sg   # it breathes
    def dy(x, k):
        w = 0.6 + 0.4 * k / 5
        return (34 * sg + br) * w * math.exp(-((x - 450) / 260) ** 2) + 9 * jt * math.exp(-((x - 430) / 180) ** 2) * (1 if k >= 3 else 0.4)
    if sg > 0.01:   # the bulge: darker ticking pressed down in a long shape between the slats
        def bulge(d):
            for k in range(len(BK_SLATS) - 1):
                ya, yb = BK_SLATS[k], BK_SLATS[k + 1]
                d.polygon([(x, ya + dy(x, k) + 10) for x in range(120, 800, 20)] + [(x, yb + dy(x, k + 1) - 10) for x in range(780, 100, -20)], fill=(8, 8, 12, 255))
        shapes(img, bulge, alpha=0.55 * sg, blur=10)
    # 2026-12-17 speed pass: all slats in ONE layer per pass (was 3 full-canvas PIL layers per slat + 2 per star = ~36 per frame)
    S = []
    for k, yc in enumerate(BK_SLATS):
        h = 14 + 4 * k
        S.append(([(x, yc - h / 2 + dy(x, k)) for x in range(0, CW + 30, 30)], [(x, yc + h / 2 + dy(x, k)) for x in range(CW, -30, -30)]))
    shapes(img, lambda d: [d.line([(x, y + 6) for x, y in b[::-1]], fill=(0, 0, 0, 255), width=6) for a_, b in S], alpha=0.4, blur=4)
    shapes(img, lambda d: [d.polygon(a_ + b, fill=(62, 44, 30, 255)) for a_, b in S], blur=0.8)
    add_layer(img, lambda d: [d.line(b[::-1], fill=(150, 170, 230), width=2) for a_, b in S], 0.18, blur=1)   # moonlit lower edges
    # her glow-in-the-dark stars stuck to the ticking: slow phosphor pulse (one layer, per-star brightness baked into the colour)
    rng = np.random.default_rng(44); ST = []
    for i in range(9):
        k = int(rng.integers(0, len(BK_SLATS) - 1)); x = rng.uniform(90, 820); y = (BK_SLATS[k] + BK_SLATS[k + 1]) / 2 + dy(x, k)
        r = 7 + 3 * rng.random(); a = 0.6 + 0.25 * math.sin(t * 0.9 + i * 1.7)
        ST.append(([(x + r * (1 if q % 2 == 0 else 0.45) * math.cos(-math.pi / 2 + q * math.pi / 5), y + r * (1 if q % 2 == 0 else 0.45) * math.sin(-math.pi / 2 + q * math.pi / 5)) for q in range(10)], a))
        glow(img, x, y, 12, (90, 255, 140), 0.10 * a)
    add_layer(img, lambda d: [d.polygon(p, fill=(int(120 * a), int(255 * a), int(150 * a))) for p, a in ST], 0.35, blur=0.6)
    if jt > 0.05 or sg > 0.3:
        particles(img, t, "dust", 40, (200, 380, 700, 1200), seed=int(t * 3) % 7 + 10, col=(200, 205, 230), s=0.45 * max(jt, 0.4 * sg))

def _bk_rail(img, P, t):
    """The thick front rail of her bunk + her felt pennant taped to it (GO OWLS, maroon)."""
    jt = _bk_jolt(P); o = 3 * jt
    shapes(img, lambda d: (d.rectangle((0, BK_RAIL + o, CW, BK_RAIL + 62 + o), fill=(58, 40, 28, 255)),
                           d.rectangle((0, BK_RAIL + 62 + o, CW, BK_RAIL + 70 + o), fill=(20, 14, 10, 255))), blur=0.8)
    add_layer(img, lambda d: d.line((0, BK_RAIL + 60 + o, CW, BK_RAIL + 60 + o), fill=(170, 190, 245), width=3), 0.3, blur=1.5)
    add_layer(img, lambda d: [d.line((x, BK_RAIL + 10 + o, x + 120, BK_RAIL + 14 + o), fill=(90, 66, 44), width=2) for x in range(30, CW, 170)], 0.25, blur=1)
    sw = 4 * math.sin(t * 1.1)
    pen = [(520, BK_RAIL + 6 + o), (520, BK_RAIL + 96 + o), (760, BK_RAIL + 58 + o + sw)]
    shapes(img, lambda d: d.polygon([(x + 6, y + 10) for x, y in pen], fill=(0, 0, 0, 255)), alpha=0.5, blur=6)
    shapes(img, lambda d: d.polygon(pen, fill=(120, 30, 40, 255)), blur=0.6)
    shapes(img, lambda d: d.text((538, BK_RAIL + 36 + o), "GO OWLS", font=_ad_font(26), fill=(230, 220, 200, 255)), blur=0.3)
    shapes(img, lambda d: [d.rectangle((x, BK_RAIL + 2 + o, x + 22, BK_RAIL + 16 + o), fill=(180, 176, 160, 255)) for x in (512, 700)], alpha=0.8, blur=0.4)   # tape

def _bk_arm(img, P, t, which):
    """An arm hanging down over the front rail. which='sis': her warm arm with a friendship bracelet (the memory);
    which='it': long, grey, too many joints, swaying. Amount 0..1 = how far it hangs down."""
    a = P.get("sis" if which == "sis" else "hand", 0.0)
    if a <= 0.01: return
    e = 1 - (1 - min(1, a)) ** 3; o = 3 * _bk_jolt(P)
    if which == "sis":
        x0, L, col, w0 = 610 if P.get("hand", 0) > 0.01 else 330, 250, (190, 136, 104, 255), 30
    else:
        x0, L, col, w0 = 330, 470, (128, 132, 146, 255), 24
    sway = math.radians(5 * math.sin(t * 1.3) if which == "it" else 2 * math.sin(t * 0.8))
    y0 = BK_RAIL + 30 + o
    segs = (0.45, 0.35, 0.2) if which == "it" else (0.55, 0.45)
    pts = [(x0, y0)]; ang = math.pi / 2 + sway; x, y = x0, y0
    for i, sgm in enumerate(segs):
        ang += math.radians((8, -12, 10)[i] if which == "it" else (4, -6)[i]); x += math.cos(ang) * L * e * sgm; y += math.sin(ang) * L * e * sgm; pts.append((x, y))
    def draw(d, c, w):
        d.line(pts, fill=c, width=w, joint="curve")
        for (px, py) in pts[1:-1]: d.ellipse((px - w * 0.62, py - w * 0.62, px + w * 0.62, py + w * 0.62), fill=c)   # knuckly joints
        hx, hy = pts[-1]
        d.ellipse((hx - w * 0.9, hy - w * 0.5, hx + w * 0.9, hy + w * 1.1), fill=c)
        n = 4; fl = (w * 3.2) if which == "it" else (w * 1.6)
        for f in range(n):
            fx = hx - w * 0.75 + f * w * 0.5
            d.line((fx, hy + w * 0.6, fx + (f - 1.5) * 3, hy + w * 0.6 + fl * 0.55, fx + (f - 1.5) * 6 + 4, hy + w * 0.6 + fl), fill=c, width=max(4, int(w * 0.36)), joint="curve")
        d.line((hx + w * 0.8, hy, hx + w * 1.3, hy + w * 1.0), fill=c, width=max(4, int(w * 0.4)))
    shapes(img, lambda d: draw(d, (0, 0, 0, 255), w0 + 10), alpha=0.35 * e, blur=12)
    shapes(img, lambda d: draw(d, col, w0), alpha=min(1, a * 1.5), blur=0.8)
    add_layer(img, lambda d: d.line(pts, fill=(200, 215, 255), width=3), 0.22 * e, blur=1.5)   # moon on the near edge
    if which == "sis":   # friendship bracelet at the wrist: little coloured beads
        bx, by = pts[-2][0] * 0.25 + pts[-1][0] * 0.75, pts[-2][1] * 0.25 + pts[-1][1] * 0.75 - 6
        for q, c in enumerate(((220, 80, 90), (240, 200, 80), (90, 170, 230), (150, 220, 120))):
            shapes(img, lambda d, q=q, c=c: d.ellipse((bx - 18 + q * 10, by - 5, bx - 10 + q * 10, by + 3), fill=c + (255,)), alpha=min(1, a * 1.5), blur=0.3)

def _bk_peek(img, P, t):
    """peek 0..1: a long grey head hangs upside down over the rail (chin up), two pale eyes, hair falling down."""
    pk = P.get("peek", 0.0)
    if pk <= 0.01: return
    e = 1 - (1 - min(1, pk)) ** 3; hx = 450; top = BK_RAIL + 40; bot = top + 240 * e
    def head(d, c):
        d.ellipse((hx - 82, top - 60, hx + 82, bot), fill=c)
        for k in range(9):   # hair hanging straight down
            x = hx - 76 + k * 19; d.line((x, bot - 30, x + math.sin(t * 1.2 + k) * 4, bot + 70 * e + (k % 3) * 18), fill=(6, 6, 8, 255), width=9)
    shapes(img, lambda d: head(d, (92, 96, 108, 255)), alpha=min(1, pk * 1.4), blur=1.2)
    add_layer(img, lambda d: d.arc((hx - 82, top - 60, hx + 82, bot), 120, 240, fill=(200, 215, 255), width=4), 0.35 * pk, blur=1.5)
    if bot - top > 120:
        eyes(img, hx, top + (bot - top) * 0.62, 120, min(1, pk * 1.2))   # upside down: eyes sit low

def sc_bunkbed(P, t):
    """Bottom bunk at 1:40 AM, looking up at your sister's empty top bunk. Params: knock (N hits synced to slat3/slat2), sag 0..1,
    hand 0..1 (grey arm hanging over the rail), sis 0..1 (her warm arm, the memory), peek 0..1, warm 0..1 (her reading lamp on up
    there: warm memory light spilling over the rail), shake."""
    img = _bk_static().copy()
    wm = P.get("warm", 0.0)
    if wm > 0.01:
        glow(img, 450, BK_RAIL - 10, 420, (255, 170, 90), 0.22 * wm, sy=0.5)
        add_layer(img, lambda d: d.rectangle((0, BK_RAIL + 70, CW, BK_RAIL + 200), fill=(255, 150, 70)), 0.05 * wm, blur=40)
    _bk_slats(img, P, t)
    _bk_arm(img, P, t, "it")
    _bk_peek(img, P, t)
    _bk_rail(img, P, t)
    _bk_arm(img, P, t, "sis")
    fog(img, t, 0.03)
    sh = P.get("shake", 0.0)
    if sh > 0.01:
        dx = int(math.sin(t * 61) * 4 * sh); img[:] = np.roll(img, dx, axis=1)
    return img


# ------------------------------------------------------------------ door gap at 1:50 AM (Reel 45 Door Gap, 2026-12-17 05:30 UTC)
DG = (250, 250, 650, 1180)                                                           # your closed bedroom door x0, y0, x1, y1 (bottom = floor line)
DG_ON = (0.15, 0.6, 1.05, 1.5)                                                       # flashlight "on" times (shot clock), each lit 0.2 s; = sfx flick2/flick4
DG_TAP = (0.2, 0.5, 1.3, 1.6)                                                        # fingertip taps (shot clock) = sfx floor_tap4

def _dg_lit(P, key):
    """0..1 brightness of a flashlight signal: N flashes at DG_ON, fast eased on/off, each ~0.2 s."""
    n = int(round(P.get(key, 0))); tl = P.get("_tl", 0.0); v = 0.0
    for t0 in DG_ON[:n]:
        dt = tl - t0
        if -0.02 <= dt <= 0.26: v = max(v, min(1.0, (dt + 0.02) / 0.04) * min(1.0, (0.26 - dt) / 0.06))
    return v

_DG_CACHE = {}
def _dg_static():
    """POV lying in bed, chin on the pillow, looking down the dark bedroom at your own closed door: moonlight from a window off to
    the left lays a slanted pale shaft across the wall and the left half of the door; the hall nightlight is a thin warm line under
    the door; floorboards run toward you; your brother's yellow sticky note at his height on the door ("AT GRANDMA'S - MAX")."""
    if "s" in _DG_CACHE: return _DG_CACHE["s"]
    x0, y0, x1, y1 = DG
    img = canvas((14, 17, 30), (8, 9, 16))
    img[y1:] = canvas((12, 11, 14), (4, 4, 6))[y1:]
    # floorboards converging to a vanishing point above the door (depth), moon catching the board seams
    vx, vy = 450, 640
    def boards(d):
        for k in range(-9, 10):
            xb = 450 + k * 150
            d.line((vx + (xb - vx) * 0.0 + k * 0, y1, xb * 1.0 + k * 40, CH), fill=(22, 20, 24), width=3)
    add_layer(img, lambda d: [d.line((450 + k * 44, y1, 450 + k * 190, CH), fill=(40, 44, 64), width=3) for k in range(-8, 9)], 0.35, blur=1.2)
    add_layer(img, lambda d: [d.line((0, y, CW, y), fill=(30, 32, 46), width=2) for y in (1215, 1270, 1350, 1460)], 0.25, blur=1.5)
    add_layer(img, lambda d: d.rectangle((0, y1 - 3, CW, y1 + 1), fill=(50, 56, 84)), 0.4)                 # baseboard edge
    shapes(img, lambda d: (d.rectangle((0, y1 - 40, x0 - 24, y1), fill=(20, 20, 28, 255)), d.rectangle((x1 + 24, y1 - 40, CW, y1), fill=(20, 20, 28, 255))), blur=0.8)
    # the door: painted panels, frame, brass knob
    w = x1 - x0
    shapes(img, lambda d: (d.rectangle((x0 - 28, y0 - 30, x1 + 28, y1), fill=(10, 10, 14, 255)),
                           d.rectangle((x0, y0, x1, y1 - 10), fill=(30, 30, 40, 255)),
                           d.rectangle((x0 + 40, y0 + 50, x1 - 40, y0 + 400), outline=(42, 42, 56, 255), width=7),
                           d.rectangle((x0 + 40, y0 + 460, x1 - 40, y1 - 70), outline=(42, 42, 56, 255), width=7)), blur=0.8)
    add_layer(img, lambda d: (d.line((x0 - 2, y0, x0 - 2, y1), fill=(130, 150, 210), width=3), d.line((x0 - 28, y0 - 30, x1 + 28, y0 - 30), fill=(130, 150, 210), width=2)), 0.25, blur=1.5)
    shapes(img, lambda d: d.ellipse((x1 - 70, 700, x1 - 40, 730), fill=(70, 58, 36, 255)), blur=0.6)
    glow(img, x1 - 58, 708, 6, (255, 225, 170), 0.8)
    # slanted moon shaft from the left window (the one motivated cool source), across the wall + the left of the door + the floor
    add_layer(img, lambda d: d.polygon([(0, 180), (330, 300), (420, 1180), (0, 1100)], fill=(110, 135, 210)), 0.11, blur=30)
    add_layer(img, lambda d: d.polygon([(0, 1180), (420, 1180), (300, CH), (0, CH)], fill=(110, 135, 210)), 0.07, blur=30)
    # window mullion shadow inside the shaft
    shapes(img, lambda d: (d.line((40, 520, 380, 600), fill=(0, 0, 0, 255), width=10), d.line((200, 240, 230, 1150), fill=(0, 0, 0, 255), width=10)), alpha=0.25, blur=8)
    # your brother's sticky note, at his height, a little crooked, his marker heart
    note = Image.new("RGBA", (300, 190), (0, 0, 0, 0)); nd = ImageDraw.Draw(note)
    nd.rectangle((0, 0, 299, 189), fill=(214, 196, 92, 255)); nd.rectangle((0, 0, 299, 22), fill=(196, 178, 80, 255))
    try:
        f1 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 31); f2 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 40)
    except Exception:
        f1 = f2 = ImageFont.load_default()
    nd.text((14, 44), "AT GRANDMA'S", font=f1, fill=(30, 26, 40, 255))
    nd.text((60, 104), "- MAX", font=f2, fill=(30, 26, 40, 255))
    nd.polygon([(240, 120), (252, 108), (264, 120), (252, 140)], fill=(180, 40, 50, 255)); nd.ellipse((238, 106, 254, 122), fill=(180, 40, 50, 255)); nd.ellipse((250, 106, 266, 122), fill=(180, 40, 50, 255))
    note = note.rotate(-4, expand=True, resample=Image.BICUBIC)
    lay = Image.new("RGBA", (CW, CH), (0, 0, 0, 0)); lay.alpha_composite(note, (300, 805))
    a = np.asarray(lay, np.float32) / 255; m = a[..., 3:4]
    img[:] = img * (1 - m) + a[..., :3] * m * 0.55                                     # dim: it's night, lit only by the moon
    add_layer(img, lambda d: d.rectangle((300, 1020, 606, 1030), fill=(0, 0, 0)), 0.0)
    _DG_CACHE["s"] = img
    return img

def _dg_fingers(img, P, t):
    """fingers 0..1: five long grey fingers slide under the door and across the boards toward you, three knuckles each, pale nails;
    taps (N, at DG_TAP) lift and drop the fingertips."""
    a = P.get("fingers", 0.0)
    if a <= 0.01: return
    e = 1 - (1 - min(1, a)) ** 3; tl = P.get("_tl", 0.0); n = int(round(P.get("tap", 0)))
    lift = 0.0
    for t0 in DG_TAP[:n]:
        dt = tl - t0
        if -0.12 <= dt < 0: lift = max(lift, 1 - (-dt / 0.12))                          # anticipation: rise
        elif 0 <= dt < 0.05: lift = max(lift, 1 - dt / 0.05)                           # snap down on the hit
    y1 = DG[3]
    fx = [360, 408, 456, 504, 550]; L = [300, 400, 440, 390, 280]
    fl = []
    for i, (x, l) in enumerate(zip(fx, L)):
        spread = (i - 2) * 0.16; ln = l * e * (1 + 0.05 * math.sin(t * 1.1 + i))
        pts = [(x, y1 - 2)]
        for s_, bend in ((0.4, 0.0), (0.33, 0.06), (0.27, -0.05)):
            px, py = pts[-1]; ang = math.pi / 2 - spread * 1.4 + bend + 0.03 * math.sin(t * 1.6 + i * 2)      # splay outward toward you
            pts.append((px + math.cos(ang) * ln * s_, py + math.sin(ang) * ln * s_))
        if lift > 0:
            px, py = pts[-1]; pts[-1] = (px, py - 26 * lift); px, py = pts[-2]; pts[-2] = (px, py - 10 * lift)
        fl.append(pts)
    def draw(d, c, k):
        for pts in fl:
            for j in range(3):
                w = int((19 + 8 * j) * k); d.line((pts[j], pts[j + 1]), fill=c, width=w)
                px, py = pts[j + 1]; r = w * 0.62; d.ellipse((px - r, py - r, px + r, py + r), fill=c)
    shapes(img, lambda d: draw(d, (0, 0, 0, 255), 1.9), alpha=0.45 * e, blur=10)          # contact shadow on the boards
    shapes(img, lambda d: draw(d, (104, 108, 122, 255), 1.0), alpha=min(1, a * 1.6), blur=0.8)
    add_layer(img, lambda d: [d.line(p, fill=(190, 205, 250), width=2) for p in fl], 0.25 * e, blur=1.2)   # moon on the top edges
    for pts in fl:                                                                      # pale nails
        px, py = pts[-1]; glow(img, px, py + 4, 6, (220, 215, 200), 0.35 * e, sy=0.7)

def sc_doorgap(P, t):
    """Your closed bedroom door at 1:50 AM, seen from your pillow. Params: blink N (flashlight flashes under the door, at DG_ON =
    sfx flick2/flick4), feet 0..1 (two shadows breaking the light), beam N (YOUR flashlight flashing back from the bed, same times),
    hold 0..1 (your hand + flashlight in the foreground), dark 0..1 (hall nightlight blocked), fingers 0..1, tap N, peek 0..1 (two
    eyes at floor level in the gap), shake."""
    img = _dg_static().copy(); x0, y0, x1, y1 = DG
    dk = P.get("dark", 0.0); nl = 0.32 * (1 - dk)
    lit = max(_dg_lit(P, "blink"), P.get("torch", 0.0) * (0.85 + 0.15 * math.sin(t * 9.0) * math.sin(t * 3.7))); ft = P.get("feet", 0.0); pk = P.get("peek", 0.0)
    # the gap under the door: warm nightlight line, white-blue when the flashlight hits it, light fanning across the boards
    add_layer(img, lambda d: d.rectangle((x0 + 6, y1 - 11, x1 - 6, y1), fill=(255, 180, 100)), nl)
    add_layer(img, lambda d: d.polygon([(x0, y1), (x1, y1), (x1 + 170, y1 + 200), (x0 - 170, y1 + 200)], fill=(255, 170, 95)), 0.10 * nl / 0.32 * (1 - dk), blur=18)
    if lit > 0.01:
        add_layer(img, lambda d: d.rectangle((x0 + 4, y1 - 12, x1 - 4, y1), fill=(235, 245, 255)), 1.6 * lit)
        add_layer(img, lambda d: d.polygon([(x0 + 20, y1), (x1 - 20, y1), (x1 + 330, CH), (x0 - 330, CH)], fill=(200, 215, 255)), 0.30 * lit, blur=24)
        glow(img, (x0 + x1) / 2, y1, 220, (210, 225, 255), 0.55 * lit, sy=0.18)
        particles(img, t, "dust", 30, (x0 - 100, y1 - 40, x1 + 100, y1 + 300), seed=45, col=(230, 235, 255), s=0.55 * lit)
    if ft > 0.01 and (lit > 0.01 or nl > 0.05):                                         # two feet standing right outside
        for cx in ((x0 + x1) / 2 - 80, (x0 + x1) / 2 + 70):
            shapes(img, lambda d, cx=cx: d.rectangle((cx - 40, y1 - 13, cx + 40, y1 + 1), fill=(0, 0, 0, 255)), alpha=ft)
            shapes(img, lambda d, cx=cx: d.polygon([(cx - 40, y1), (cx + 40, y1), (cx + 120 * (1 if cx > 450 else -0.4) + 60, CH), (cx - 120 + 60 * (1 if cx > 450 else -1), CH)], fill=(0, 0, 0, 255)),
                   alpha=0.55 * ft * max(lit, 0.4), blur=14)
    if pk > 0.01:                                                                       # two eyes pressed to the gap, lying on the hall floor
        shapes(img, lambda d: d.rectangle((400, y1 - 12, 560, y1), fill=(0, 0, 0, 255)), alpha=min(1, pk * 1.5))
        for ex in (448, 512):
            glow(img, ex, y1 - 6, 5, (255, 250, 235), 2.2 * pk, sy=0.6); glow(img, ex, y1 - 6, 22, (255, 250, 235), 0.22 * pk, sy=0.5)
    _dg_fingers(img, P, t)
    # YOUR flashlight: hand + torch in the bottom-right foreground, beam to the door when it flashes back
    hd = P.get("hold", 0.0); bl = _dg_lit(P, "beam")
    if bl > 0.01:
        add_layer(img, lambda d: d.polygon([(720, 1500), (790, 1530), (560, 1000), (330, 1020)], fill=(255, 235, 190)), 0.30 * bl, blur=26)
        glow(img, 450, 1010, 170, (255, 235, 190), 0.65 * bl, sy=0.7)                   # the spot on the door
        glow(img, 755, 1515, 40, (255, 245, 220), 1.4 * bl)
    if hd > 0.01 or bl > 0.01:
        k = max(hd, 1.0 if bl > 0.01 else 0.0)
        def hand(d):
            d.polygon([(700, 1470), (780, 1440), (900, 1560), (900, CH), (780, CH)], fill=(28, 30, 44, 255))      # sleeve
            d.polygon([(706, 1500), (744, 1474), (800, 1540), (760, 1570)], fill=(60, 62, 70, 255))              # torch body
            d.ellipse((700, 1488, 734, 1512), fill=(80, 84, 96, 255))
            d.ellipse((740, 1500, 860, 1600), fill=(150, 118, 100, 255))                                          # your fist
            d.line((748, 1530, 830, 1508), fill=(120, 92, 78, 255), width=6)
        shapes(img, hand, alpha=k, blur=1.0)
        add_layer(img, lambda d: d.arc((740, 1500, 860, 1600), 200, 300, fill=(150, 170, 230), width=3), 0.25 * k, blur=1.5)
    # foreground left: your nightstand + alarm clock, out of focus (depth), red digits = the time
    ck = P.get("clock", 0.0)
    if ck > 0.01:
        shapes(img, lambda d: (d.rectangle((60, 1350, 360, CH), fill=(16, 14, 18, 255)), d.rounded_rectangle((140, 1250, 350, 1350), 18, fill=(12, 12, 16, 255))), blur=7)
        try: cf = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 64)
        except Exception: cf = ImageFont.load_default()
        add_layer(img, lambda d: d.text((162, 1262), "1:50", font=cf, fill=(255, 50, 40)), 0.9 * ck, blur=1.6)
        glow(img, 245, 1300, 90, (255, 40, 30), 0.12 * ck, sy=0.6)
    br = math.sin(t * 1.3) * 4
    shapes(img, lambda d: d.polygon([(0, 1500 + br), (300, 1470 + br), (620, 1520 + br), (620, CH), (0, CH)], fill=(30, 30, 46, 255)), blur=12)
    add_layer(img, lambda d: d.line([(0, 1500 + br), (300, 1470 + br), (620, 1520 + br)], fill=(130, 150, 210), width=6), 0.22, blur=8)
    fog(img, t, 0.03)
    sh = P.get("shake", 0.0)
    if sh > 0.01:
        dx = int(math.sin(t * 61) * 4 * sh); img[:] = np.roll(img, dx, axis=1)
    return img



# ------------------------------------------------------------------ `plowtuck` (Reel 47 Three Pats, 2026-12-17 11:30 UTC run)
# POV lying on your back in bed, looking down the length of your blanket at your feet and the footboard; beyond it the dark bedroom:
# snowy street window on the right (street lamp = the one motivated cool source), the door ajar on the left onto the warm hall.
# Dad drives a snowplow on storm nights; before he leaves he tucks you in and pats your foot three times. Story light = his plow:
# an orange beacon that sweeps across the ceiling and walls whenever it passes, and two headlights + a blade spray crossing the window.
PT_WIN = (560, 360, 800, 800)                                                        # street window x0, y0, x1, y1
PT_FB = 980                                                                          # top edge of the footboard
PT_PAT = (0.25, 0.65, 1.05)                                                          # pat hit times (shot clock) = sfx pat3
_PT_CACHE = {}

def _pt_static():
    if "s" in _PT_CACHE: return _PT_CACHE["s"]
    x0, y0, x1, y1 = PT_WIN
    img = room((15, 18, 32), (7, 8, 14), (9, 9, 12))
    window(img, x0, y0, x1, y1, 0.0, moon=0.0, snow=True)
    glow(img, x0 + 60, y0 + 120, 26, (255, 210, 150), 1.1)                            # the street lamp across the road
    glow(img, x0 + 60, y0 + 120, 120, (200, 170, 140), 0.22)
    shaft(img, x0, x1, y1, 240, 760, col=(140, 160, 220), s=0.09)                      # its cold spill down onto the bed
    door(img, 90, 430, 300, 1000, open_=0.22, light=(255, 180, 105), leak=0.5)
    # dresser against the back wall between door and window, a photo frame on it
    shapes(img, lambda d: (d.rectangle((330, 760, 530, 1000), fill=(22, 18, 18, 255)), d.rectangle((345, 700, 420, 760), fill=(30, 28, 30, 255)),
                           [d.line((340, y, 520, y), fill=(12, 10, 10, 255), width=4) for y in (830, 910)]), blur=0.8)
    add_layer(img, lambda d: d.line((330, 760, 530, 760), fill=(180, 190, 235), width=2), 0.25, blur=1.2)
    # footboard: thick dark wood bar + two posts with round finials, street-lamp light on the top edge
    shapes(img, lambda d: (d.rectangle((70, PT_FB, 830, PT_FB + 70), fill=(36, 24, 18, 255)),
                           d.rectangle((60, PT_FB - 70, 120, PT_FB + 120), fill=(32, 22, 16, 255)), d.rectangle((780, PT_FB - 70, 840, PT_FB + 120), fill=(32, 22, 16, 255)),
                           d.ellipse((58, PT_FB - 112, 122, PT_FB - 56), fill=(32, 22, 16, 255)), d.ellipse((778, PT_FB - 112, 842, PT_FB - 56), fill=(32, 22, 16, 255))), blur=0.8)
    add_layer(img, lambda d: (d.line((70, PT_FB, 830, PT_FB), fill=(190, 185, 215), width=3), d.arc((778, PT_FB - 112, 842, PT_FB - 56), 200, 330, fill=(200, 190, 215), width=3)), 0.35, blur=1.2)
    _PT_CACHE["s"] = img
    return img

def _pt_blanket(img, P, t):
    """Your quilt running from the camera to your feet at the footboard. tight 0..1 = something pulls it taut: the edges draw in
    and long tension folds converge on the hand at your feet."""
    tg = P.get("tight", 0.0); br = 5 * math.sin(t * 1.25)                               # you breathing
    sq = 70 * tg
    body = [(0, CH), (0, 1330 + br), (150 + sq, 1150), (270 + sq, 1060), (360, 1035), (400, 1010), (450, 1000), (500, 1010), (540, 1035),
            (630 - sq, 1060), (750 - sq, 1150), (CW, 1330 + br), (CW, CH)]
    shapes(img, lambda d: d.polygon(body, fill=(52, 44, 72, 255)), blur=2)
    # your two feet under the quilt right before the footboard
    shapes(img, lambda d: (d.ellipse((350, 1000, 445, 1070), fill=(60, 52, 84, 255)), d.ellipse((455, 1000, 550, 1070), fill=(60, 52, 84, 255))), blur=3)
    add_layer(img, lambda d: (d.arc((350, 1000, 445, 1070), 190, 330, fill=(180, 185, 235), width=3), d.arc((455, 1000, 550, 1070), 190, 330, fill=(180, 185, 235), width=3)), 0.35, blur=2)
    for k in range(4):                                                                  # quilt seams catching the lamp
        y = 1130 + k * 120 + br * (k / 3)
        add_layer(img, lambda d, y=y, k=k: d.line((120 - k * 40 + sq * 0.5, y, 780 + k * 40 - sq * 0.5, y), fill=(160, 170, 225), width=3), 0.10, blur=3)
    add_layer(img, lambda d: d.line([(150 + sq, 1150), (270 + sq, 1060), (360, 1035)], fill=(180, 190, 240), width=4), 0.22, blur=3)
    if tg > 0.01:                                                                       # tension folds from the sides to the feet
        add_layer(img, lambda d: [d.line(((-40 + k * 190), CH, 430 + k * 12, 1050), fill=(170, 180, 235), width=3) for k in range(6)], 0.16 * tg, blur=3)
        shapes(img, lambda d: [d.line(((-40 + k * 190) + 10, CH, 436 + k * 12, 1052), fill=(10, 8, 18, 255), width=10) for k in range(6)], alpha=0.35 * tg, blur=6)

def _pt_pat(P):
    """0..1 lift of the patting hand: anticipation rise 0.14 s before each hit, snap down on the hit (= sfx pat3)."""
    n = int(round(P.get("pat", 0))); tl = P.get("_tl", 0.0); lift = 0.0
    for t0 in PT_PAT[:n]:
        dt = tl - t0
        if -0.16 <= dt < 0: lift = max(lift, math.sin(0.5 * math.pi * (dt + 0.16) / 0.16))   # rise, then snap down ON the hit
    return lift

def _pt_hand(img, P, t, x, y, sc, grey, a, flat=False):
    """A hand flat on the quilt at (x, y) (palm centre), fingers pointing toward you (down the frame), the forearm reaching back over
    the footboard. grey 0 = Dad's work glove (dark, orange reflective cuff), 1 = long grey fingers with an extra knuckle."""
    if a <= 0.01: return
    col = tuple(int(c0 + (c1 - c0) * grey) for c0, c1 in zip((30, 27, 28), (118, 120, 134)))
    L = (1.0 + 0.7 * grey) * sc; spread = 13 if flat else 9
    fin = []
    for i in range(4):
        ang = math.radians(90 - (i - 1.5) * spread); ln = (95 + 22 * (1.5 - abs(i - 1.5))) * L
        pts = [(x + (i - 1.5) * 26 * sc, y + 34 * sc)]
        segs = (0.36, 0.3, 0.2, 0.14) if grey > 0.5 else (0.45, 0.33, 0.22)
        for k, s_ in enumerate(segs):
            px, py = pts[-1]; aa = ang + (0.10 if k % 2 else -0.06) * grey + 0.04 * math.sin(t * 1.4 + i)
            pts.append((px + math.cos(aa) * ln * s_, py + math.sin(aa) * ln * s_))
        fin.append(pts)
    th = [(x - 52 * sc, y + 4 * sc)]                                                    # thumb, out to the left
    for s_, aa in ((0.5, 2.3), (0.5, 2.0)):
        px, py = th[-1]; th.append((px + math.cos(aa) * 70 * L * s_, py + math.sin(aa) * 70 * L * s_))
    ax, ay = x + 30 * sc, PT_FB - 40                                                    # the forearm goes back over the footboard
    def draw(d, c, k):
        # forearm: tapers from the elbow (over the footboard) to a narrow wrist, then the palm flares out to the knuckle row
        wx, wy = x + 4 * sc, y - 34 * sc                                                # wrist centre
        d.polygon([(wx - 24 * sc * k, wy), (wx + 26 * sc * k, wy), (ax + 30 * sc, ay), (ax - 30 * sc, ay)], fill=c)
        bones = (0.55 * grey) * sc                                                      # grey: a bonier, narrower palm with a pinched waist
        d.polygon([(wx - 26 * sc * k, wy), (wx + 28 * sc * k, wy),                       # wrist
                   (x + (50 - 6 * grey) * sc * k, y - 8 * sc), (x + 54 * sc * k, y + 30 * sc),   # outer edge, little-finger side
                   (x + 20 * sc * k, y + 40 * sc), (x - 20 * sc * k, y + 40 * sc),      # knuckle line (gently curved)
                   (x - 54 * sc * k, y + 30 * sc), (x - (48 - 8 * grey) * sc * k, y - 6 * sc)], fill=c)   # thumb side
        for i in range(4):                                                              # knuckle bumps where each finger starts
            kx, ky = x + (i - 1.5) * 26 * sc, y + 34 * sc; r = (15 - 3 * grey) * sc * k
            d.ellipse((kx - r, ky - r * 0.85, kx + r, ky + r * 0.85), fill=c)
        d.ellipse((x - 58 * sc * k, y - 18 * sc, x - 22 * sc * k, y + 22 * sc), fill=c)   # thenar pad under the thumb
        for pts in fin + [th]:
            n = len(pts) - 1
            for j in range(n):
                w = int((24 - 4 * j) * sc * (1 - 0.2 * grey) * k); d.line((pts[j], pts[j + 1]), fill=c, width=max(3, w))
                px, py = pts[j + 1]; r = max(1.5, w * 0.55); d.ellipse((px - r, py - r, px + r, py + r), fill=c)
    shapes(img, lambda d: draw(d, (0, 0, 0, 255), 1.35), alpha=0.45 * a, blur=10 * sc)                  # contact shadow on the quilt
    shapes(img, lambda d: draw(d, col + (255,), 1.0), alpha=a, blur=0.9)
    add_layer(img, lambda d: [d.line(p, fill=(200, 210, 250), width=max(2, int(3 * sc))) for p in fin + [th]], 0.20 * a, blur=1.2)   # lamp on the top edges
    if grey > 0.3:                                                                      # tendons on the back of the grey hand, wrist -> knuckles
        add_layer(img, lambda d: [d.line(((x + 4 * sc, y - 30 * sc), (x + (i - 1.5) * 24 * sc, y + 30 * sc)), fill=(215, 222, 240), width=max(2, int(3 * sc))) for i in range(4)], 0.16 * a * grey, blur=2.0)
    if grey < 0.5:                                                                      # the orange reflective stripe on Dad's cuff
        add_layer(img, lambda d: d.line((x - 30 * sc + (ax - x) * 0.4, y - 20 * sc + (ay - y) * 0.4, x + 36 * sc + (ax - x) * 0.4, y - 20 * sc + (ay - y) * 0.4), fill=(255, 150, 40), width=max(4, int(12 * sc))), 0.6 * a * (1 - grey), blur=1.5)
    else:
        for pts in fin:                                                                 # pale nails
            px, py = pts[-1]; glow(img, px, py + 3, 6 * sc, (225, 220, 205), 0.35 * a * grey, sy=0.7)

def _pt_beacon(img, P, t):
    """Orange rotating beacon light sweeping the room (plow passing): a soft band crossing the ceiling + walls ~1.3 Hz."""
    b = P.get("beacon", 0.0)
    if b <= 0.01: return
    ph = (t * 1.3) % 1.0; x = -300 + ph * 1500
    add_layer(img, lambda d: d.polygon([(x - 120, 0), (x + 120, 0), (x + 40, 1000), (x - 200, 1000)], fill=(255, 140, 40)), 0.16 * b, blur=40)
    glow(img, PT_WIN[0] + 120, PT_WIN[1] + 330, 140, (255, 140, 40), 0.25 * b * (0.5 + 0.5 * math.sin(ph * 2 * math.pi)))

def _pt_plow(img, P, t):
    """plow 0..1 = the truck crossing the window left -> right: cab + big angled blade, two headlights, the orange beacon on the cab
    roof, snow spraying off the blade. Clipped to the window glass."""
    p = P.get("plow", -1.0)
    if p < 0: return
    x0, y0, x1, y1 = PT_WIN; X = x0 - 160 + p * (x1 - x0 + 320); Y = y1 - 60
    keep = img.copy()
    shapes(img, lambda d: (d.rectangle((X - 230, Y - 70, X - 40, Y + 10), fill=(12, 12, 16, 255)),            # box/body
                           d.rectangle((X - 40, Y - 130, X + 50, Y + 10), fill=(16, 16, 20, 255)),            # cab
                           d.rectangle((X - 20, Y - 115, X + 40, Y - 70), fill=(60, 50, 40, 255)),            # lit cab window
                           d.polygon([(X + 60, Y - 40), (X + 140, Y + 5), (X + 140, Y + 30), (X + 55, Y + 12)], fill=(40, 40, 46, 255)),   # blade
                           d.ellipse((X - 200, Y - 5, X - 140, Y + 40), fill=(6, 6, 8, 255)), d.ellipse((X - 20, Y - 5, X + 40, Y + 40), fill=(6, 6, 8, 255))), blur=1.0)
    glow(img, X + 50, Y - 20, 16, (255, 250, 230), 2.0); glow(img, X + 50, Y - 20, 110, (255, 240, 210), 0.40, sy=0.45)
    on = 0.5 + 0.5 * math.sin(t * 2 * math.pi * 1.3)
    glow(img, X + 5, Y - 145, 14, (255, 160, 50), 2.6 * on + 0.4); glow(img, X + 5, Y - 145, 90, (255, 140, 40), 0.55 * on + 0.1)
    particles(img, t, "dust", 40, (X + 110, Y - 70, X + 260, Y + 30), seed=9, col=(235, 240, 255), s=0.9)
    inside = np.zeros((CH, CW, 1), np.float32); inside[y0:y1, x0:x1] = 1
    img[:] = img * inside + keep * (1 - inside)

def _pt_dad(img, P, t):
    """warm 0..1: the hall light up and Dad in the doorway in his plow jacket (two reflective stripes catching the light)."""
    w = P.get("warm", 0.0)
    if w <= 0.01: return
    add_layer(img, lambda d: d.polygon([(130, 440), (300, 430), (300, 1000), (130, 1000)], fill=(255, 175, 100)), 0.35 * w, blur=14)
    if P.get("dad", 0.0) > 0.01:
        a = P["dad"]; br = 3 * math.sin(t * 1.3)                                    # slow breathing in the shoulders
        # One continuous silhouette (swept discs, like _pt_thing) instead of person()'s stick polygons: padded plow
        # jacket wider than the hips, beanie, collar bunched at the neck, gloved left hand hanging, right hand resting
        # on the door frame, heavy boots. Warm hall light behind him = a thin amber rim on the whole outline.
        body = _pt_tube([((215, 590 + br), (212, 650), (214, 720), (215, 800), 52, 64)], 40)                         # padded torso
        sh = _pt_tube([((150, 618 + br), (190, 600 + br), (240, 600 + br), (280, 618 + br), 30, 30)], 30)           # shoulders
        arms = _pt_tube([((152, 625 + br), (140, 690), (138, 750), (146, 808), 22, 17),                            # left arm down
                         ((278, 625 + br), (306, 610), (304, 570), (296, 540), 21, 16)], 40)                       # right arm up to the frame
        legs = _pt_tube([((196, 790), (192, 860), (190, 930), (191, 985), 24, 18),
                         ((236, 790), (240, 860), (242, 930), (241, 985), 24, 18)], 30)
        def sil(d, c, g):
            for x, y, r in body + sh + arms + legs:
                r = r + g; d.ellipse((x - r, y - r, x + r, y + r), fill=c)
            d.ellipse((180 - g, 552 + br - g, 250 + g, 600 + br + g), fill=c)                                       # collar / bunched hood
            d.ellipse((182 - g, 500 + br - g, 248 + g, 572 + br + g), fill=c)                                       # head
            d.chord((178 - g, 490 + br - g, 252 + g, 548 + br + g), 180, 360, fill=c)                               # beanie dome
            d.ellipse((134 - g, 796 - g, 160 + g, 830 + g), fill=c)                                                 # glove
            d.ellipse((284 - g, 524 - g, 312 + g, 552 + g), fill=c)                                                 # glove on the frame
            for fx in (191, 241): d.rounded_rectangle((fx - 26 - g, 972 - g, fx + 30 + g, 1002 + g), 10, fill=c)   # boots
        add_layer(img, lambda d: sil(d, (255, 185, 110), 4), 0.42 * a, blur=3)
        shapes(img, lambda d: sil(d, (6, 6, 8, 255), 0), alpha=a, blur=1.0)
        stripes = lambda d: [d.line((163 + 4 * k, y, 267 - 4 * k, y + 2), fill=(255, 210, 120), width=7) for k, y in ((0, 700), (1, 758))]
        add_layer(img, stripes, 0.6 * a, blur=1.2)
        add_layer(img, lambda d: [d.line((x0, 700, x0 + 6, 760), fill=(255, 210, 120), width=6) for x0 in (138, 290)], 0.35 * a, blur=1.5)  # sleeve stripes

def _pt_tube(pts_w, n=60):
    """Sample a chain of cubic beziers [(p0, p1, p2, p3, w0, w1), ...] into (x, y, r) discs: a continuous tapering limb/body."""
    out = []
    for p0, p1, p2, p3, w0, w1 in pts_w:
        for i in range(n):
            u = i / (n - 1); v = 1 - u
            x = v ** 3 * p0[0] + 3 * v * v * u * p1[0] + 3 * v * u * u * p2[0] + u ** 3 * p3[0]
            y = v ** 3 * p0[1] + 3 * v * v * u * p1[1] + 3 * v * u * u * p2[1] + u ** 3 * p3[1]
            out.append((x, y, w0 + (w1 - w0) * (0.5 - 0.5 * math.cos(math.pi * u))))
    return out

def _pt_thing(img, P, t):
    """near 0..1: something very tall rises behind the footboard in front of the street window and bends forward over the bed.
    One continuous silhouette (swept discs along bezier spines, no separate stick parts): hips behind the footboard, a long
    curved back up to a high hump against the glass, a thin neck curving forward and down, the long head hanging over your feet
    with two pale eyes, and one long arm running down to the hand on the quilt. Backlit by the window: a cool rim on the whole
    outline (halo drawn first, dark body over it), so it reads at phone size even where it overlaps the dark wall."""
    nr = P.get("near", 0.0)
    if nr <= 0.01: return
    e = 1 - (1 - min(1, nr)) ** 3; sway = 6 * math.sin(t * 0.9); br = 4 * math.sin(t * 1.1)
    rise = (1 - e) * 650
    bx = 690 + sway; by = 300 + rise + br                                               # top of its hunched back
    hx = 520 + sway * 1.6; hy = 660 + rise * 0.9 + br * 1.5; hr = 58
    hump = (bx - 10, by + 20)
    back = _pt_tube([((bx + 20, PT_FB + 40), (bx + 50, by + 420), (bx + 55, by + 90), hump, 52, 74),                    # hips -> hump
                     (hump, (bx - 80, by + 0), (hx + 70, hy - 130), (hx + 18, hy - 45), 70, 20)])                     # hump -> neck, curving down
    arm = _pt_tube([((bx - 70, by + 110), (bx - 150, by + 330), (560, PT_FB - 200), (470, PT_FB - 20), 26, 15)], 50)  # shoulder -> wrist
    def silhouette(d, c, grow):
        for x, y, r in back + arm:
            r = r + grow; d.ellipse((x - r, y - r, x + r, y + r), fill=c)
        d.ellipse((bx - 115 - grow, by + 40 - grow, bx + 75 + grow, by + 150 + grow), fill=c)                         # bony shoulders
        d.ellipse((hx - hr - grow, hy - hr * 1.3 - grow, hx + hr + grow, hy + hr * 1.15 + grow), fill=c)            # long head
    ba = min(1, nr * 1.4)                                                               # halo never outshines the body (no ghost outline)
    add_layer(img, lambda d: silhouette(d, (190, 200, 240), 6), 0.45 * e * ba, blur=4)  # window backlight halo = rim
    shapes(img, lambda d: silhouette(d, (3, 3, 6, 255), 0), alpha=ba, blur=1.4)
    eyes(img, hx, hy + 10, hr, e * 0.95)

def _pt_clock(img, P):
    ck = P.get("clock", 0.0)
    if ck <= 0.01: return
    shapes(img, lambda d: (d.rectangle((90, 1330, 360, CH), fill=(16, 14, 18, 255)), d.rounded_rectangle((130, 1240, 330, 1330), 18, fill=(12, 12, 16, 255))), blur=7)   # inside the hook crop
    try: cf = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 62)
    except Exception: cf = ImageFont.load_default()
    add_layer(img, lambda d: d.text((146, 1250), P.get("time", "2:30"), font=cf, fill=(255, 50, 40)), 0.9 * ck, blur=1.6)
    glow(img, 230, 1285, 90, (255, 40, 30), 0.12 * ck, sy=0.6)

def sc_plowtuck(P, t):
    """Params: warm/dad (hall light + Dad in the doorway), beacon 0..1 (orange plow light sweeping the room), plow 0..1 (truck crossing
    the window, -1 = none), hand 0..1 + grey 0..1 (hand on the quilt at your feet), pat N (pats at PT_PAT = sfx pat3), tight 0..1,
    near 0..1 (the tall thing behind the footboard), creep 0..1 (the grey hand slides up the quilt toward you), clock 0..1 + time."""
    img = _pt_static().copy()
    _pt_plow(img, P, t)
    x0, y0, x1, y1 = PT_WIN
    particles(img, t, "snow", 40, (x0, y0, x1, y1), col=(230, 235, 255), s=0.6)
    _pt_dad(img, P, t)
    _pt_thing(img, P, t)
    _pt_blanket(img, P, t)
    a = P.get("hand", 0.0); cr = P.get("creep", 0.0); g = P.get("grey", 1.0)
    if a > 0.01:
        ec = 1 - (1 - min(1, cr)) ** 3
        hx = 450 - 20 * ec; hy = 985 + 330 * ec - 30 * _pt_pat(P); sc = 1.25 + 0.8 * ec
        _pt_hand(img, P, t, hx, hy, sc, g, a, flat=P.get("tight", 0) > 0.5)
    _pt_beacon(img, P, t)
    _pt_clock(img, P)
    fog(img, t, 0.03)
    sh = P.get("shake", 0.0)
    if sh > 0.01:
        dx = int(math.sin(t * 61) * 4 * sh); img[:] = np.roll(img, dx, axis=1)
    return img


# ------------------------------------------------------------------ shanty (2026-12-17, Reel 49 Flag's Up)
# Grandpa's ice-fishing shanty at night. One motivated warm source: the propane lantern hanging from the roof beam (flickers,
# throws a pool on the plywood and a wobbling reflection in the black water of the hole). Cold second source: the little frosted
# window (snow outside). Depth: tackle box + stool edge in the foreground, the hole + rod mid, Grandpa asleep on the cot behind.
SH_HOLE = (520, 1300, 190, 92)                                                         # ice hole centre x, y, rx, ry
SH_WIN = (600, 360, 790, 560)
SH_LANT = (300, 250)
SH_TAP = (0.30, 0.75)                                                                  # finger taps on the ice (shot clock) = sfx tap_ice
_SH_CACHE = {}

def _sh_flicker(t):
    return 0.88 + 0.06 * math.sin(t * 11.3) + 0.04 * math.sin(t * 23.7 + 1.3) + 0.02 * math.sin(t * 5.1)

def _sh_static():
    if "s" in _SH_CACHE: return _SH_CACHE["s"]
    img = canvas((26, 19, 15), (12, 9, 8))
    rng = np.random.default_rng(49)
    # plywood planks: vertical seams + faint grain, warmer near the lantern
    def planks(d):
        for x in range(0, CW + 1, 112):
            d.line((x, 120, x, 1080), fill=(9, 7, 6, 255), width=5)
        for i in range(70):
            x = rng.uniform(0, CW); y = rng.uniform(140, 1060); L = rng.uniform(60, 220)
            d.line((x, y, x + rng.uniform(-6, 6), y + L), fill=(34, 25, 19, 255), width=2)
    shapes(img, planks, alpha=0.8, blur=0.8)
    # roof: sloped ceiling boards + one beam the lantern hangs from
    shapes(img, lambda d: (d.polygon([(0, 0), (CW, 0), (CW, 90), (0, 150)], fill=(10, 8, 7, 255)),
                           d.rectangle((0, 150, CW, 186), fill=(20, 14, 11, 255))), blur=1.0)
    # window: night sky, frost in the corners, cross mullion
    x0, y0, x1, y1 = SH_WIN
    img[y0:y1, x0:x1] = canvas((16, 24, 52), (36, 50, 86))[y0:y1, x0:x1]
    glow(img, x1 - 48, y0 + 50, 14, (230, 235, 255), 1.2); glow(img, x1 - 48, y0 + 50, 70, (120, 150, 230), 0.25)
    shapes(img, lambda d: (d.polygon([(x0, y1), (x0 + 900 * 0, y1 - 0), (x1, y1), (x1, y1 - 40), (x0 + 60, y1 - 30), (x0, y1 - 70)], fill=(58, 72, 108, 255)),), blur=4)   # snow bank outside
    shapes(img, lambda d: (d.rectangle((x0 - 14, y0 - 14, x1 + 14, y1 + 14), outline=(14, 10, 8, 255), width=16),
                           d.rectangle(((x0 + x1) // 2 - 6, y0, (x0 + x1) // 2 + 6, y1), fill=(14, 10, 8, 255)),
                           d.rectangle((x0, (y0 + y1) // 2 - 6, x1, (y0 + y1) // 2 + 6), fill=(14, 10, 8, 255))), blur=0.8)
    fr = np.zeros((CH, CW), np.float32)
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    dist = np.minimum(np.minimum(xx - x0, x1 - xx), np.minimum(yy - y0, y1 - yy))
    nz = cv2.resize(rng.random((20, 20)).astype(np.float32), (x1 - x0, y1 - y0))
    fr[y0:y1, x0:x1] = np.clip(1 - dist / (26 + 30 * nz), 0, 1) ** 1.5
    img += fr[..., None] * np.array((150, 170, 210), np.float32) / 255 * 0.45
    # floor: plywood boards with a cut ice hole
    img[1060:] = canvas((24, 18, 14), (10, 8, 7))[1060:]
    shapes(img, lambda d: [d.line((0, y, CW, y), fill=(8, 6, 5, 255), width=4) for y in (1120, 1210, 1330, 1480)], alpha=0.8, blur=1.0)
    add_layer(img, lambda d: d.line((0, 1060, CW, 1060), fill=(90, 70, 50), width=3), 0.35, blur=1.5)
    # the cot along the left wall: canvas sling + crossed legs
    shapes(img, lambda d: (d.line((40, 1070, 120, 1000), fill=(14, 11, 9, 255), width=10), d.line((120, 1070, 40, 1000), fill=(14, 11, 9, 255), width=10),
                           d.line((360, 1070, 440, 1000), fill=(14, 11, 9, 255), width=10), d.line((440, 1070, 360, 1000), fill=(14, 11, 9, 255), width=10),
                           d.rounded_rectangle((20, 975, 470, 1010), 10, fill=(40, 46, 34, 255))), blur=1.0)
    # little stove in the back right corner (cold, one ember eye)
    shapes(img, lambda d: (d.rectangle((640, 880, 800, 1060), fill=(14, 13, 13, 255)), d.rectangle((700, 600, 724, 880), fill=(16, 15, 15, 255))), blur=1.0)
    glow(img, 720, 1000, 10, (255, 90, 30), 0.9); glow(img, 720, 1000, 50, (255, 80, 30), 0.15)
    # ice hole: thick pale rim, black water
    hx, hy, rx, ry = SH_HOLE
    shapes(img, lambda d: d.ellipse((hx - rx - 46, hy - ry - 30, hx + rx + 46, hy + ry + 34), fill=(70, 84, 104, 255)), blur=6)    # slush ring
    shapes(img, lambda d: d.ellipse((hx - rx - 22, hy - ry - 14, hx + rx + 22, hy + ry + 16), fill=(104, 116, 134, 255)), blur=3)  # ice rim
    shapes(img, lambda d: d.ellipse((hx - rx, hy - ry, hx + rx, hy + ry), fill=(4, 6, 9, 255)), blur=1.5)                          # water
    add_layer(img, lambda d: d.arc((hx - rx - 22, hy - ry - 14, hx + rx + 22, hy + ry + 16), 180, 360, fill=(255, 220, 170), width=4), 0.35, blur=2)
    _SH_CACHE["s"] = img
    return img

def _sh_gpa(img, P, t):
    """gpa 0..1: Grandpa asleep on his back on the cot, earflap cap, plaid blanket to his chin; snore = slow chest rise."""
    a = P.get("gpa", 0.0)
    if a <= 0.01: return
    br = 7 * (0.5 + 0.5 * math.sin(t * 1.4))
    body = _pt_tube([((150, 955), (230, 930 - br), (330, 935 - br * 0.6), (440, 960), 40, 30)], 40)
    def sil(d, c, g):
        for x, y, r in body:
            r = r + g; d.ellipse((x - r, y - r, x + r, y + r), fill=c)
        d.ellipse((60 - g, 915 - g, 136 + g, 985 + g), fill=c)                                     # head on the pillow
        d.chord((54 - g, 900 - g, 140 + g, 965 + g), 160, 380, fill=c)                             # cap
        d.polygon([(58, 945), (48, 985), (70, 990), (76, 950)], fill=c)                            # earflap
        d.ellipse((430 - g, 930 - g, 480 + g, 975 + g), fill=c)                                    # boots at the end
    lf = _sh_flicker(t)
    add_layer(img, lambda d: sil(d, (255, 170, 95), 4), 0.32 * a * lf, blur=3)
    shapes(img, lambda d: sil(d, (14, 10, 9, 255), 0), alpha=a, blur=1.0)
    shapes(img, lambda d: [d.line((150 + k * 46, 920 - br * 0.5, 160 + k * 46, 990), fill=(70, 26, 22, 255), width=12) for k in range(6)], alpha=0.55 * a, blur=2)   # plaid stripes
    shapes(img, lambda d: d.line((140, 950 - br * 0.6, 440, 958), fill=(70, 26, 22, 255), width=10), alpha=0.45 * a, blur=2)
    add_layer(img, lambda d: d.arc((60, 915, 136, 985), 200, 330, fill=(255, 200, 140), width=3), 0.3 * a * lf, blur=1.5)
    shapes(img, lambda d: (d.ellipse((92, 930, 140, 975), fill=(120, 84, 64, 255)), d.polygon([(132, 944), (150, 952), (134, 960)], fill=(130, 90, 70, 255)),
                           d.ellipse((96, 958, 150, 994), fill=(170, 164, 156, 255))), alpha=a, blur=1.2)                 # face, nose, white beard
    shapes(img, lambda d: d.line((110, 946, 126, 948), fill=(40, 26, 20, 255), width=3), alpha=a, blur=0.6)                # closed eye
    add_layer(img, lambda d: d.arc((92, 930, 140, 975), 250, 360, fill=(255, 200, 140), width=3), 0.35 * a * lf, blur=1.5)

def _sh_rod(img, P, t):
    """The little jig rod in its holder on the right edge of the hole, the bell on the tip. bell 0..1 = tip shaking + bell glint,
    tight 0..1 = the line goes taut and the tip bends down toward the water."""
    hx, hy, rx, ry = SH_HOLE
    b = P.get("bell", 0.0); tg = P.get("tight", 0.0)
    shk = b * (10 * math.sin(t * 38) + 5 * math.sin(t * 61))
    bx, by = hx + rx + 40, hy - 10                                                        # holder base on the ice
    tx, ty = hx + 60 - 40 * tg + shk, hy - 270 + 180 * tg + shk * 0.3                      # tip
    mx, my = (bx + tx) / 2 + 10, (by + ty) / 2 - 30 * (1 - tg)
    shapes(img, lambda d: (d.rectangle((bx - 14, by - 30, bx + 14, by + 20), fill=(30, 24, 20, 255)),
                           d.line([(bx, by - 20), (mx, my), (tx, ty)], fill=(20, 16, 14, 255), width=7, joint="curve")), blur=0.8)
    add_layer(img, lambda d: d.line([(bx, by - 20), (mx, my), (tx, ty)], fill=(255, 210, 150), width=2), 0.35, blur=1.0)
    wx = hx + 30 - 40 * tg; wy = hy - 8
    add_layer(img, lambda d: d.line((tx, ty, wx, wy), fill=(230, 230, 220), width=2), 0.35 + 0.35 * tg, blur=0.6)    # line into the water
    shapes(img, lambda d: d.ellipse((tx - 17, ty - 2, tx + 17, ty + 30), fill=(130, 104, 44, 255)), blur=0.6)          # bell
    glow(img, tx - 5, ty + 9, 9, (255, 230, 160), 0.5 + 1.6 * b * (0.5 + 0.5 * math.sin(t * 40)))
    if tg > 0.05:                                                                         # the line cuts a V in the water
        add_layer(img, lambda d: d.line((wx - 30, wy - 6, wx, wy, wx + 30, wy - 6), fill=(255, 220, 170), width=2), 0.3 * tg, blur=1.5)

def _sh_water(img, P, t):
    """Lantern reflection wobbling on the black water + slow ripple rings; eyes 0..1 = two pale eyes under the surface."""
    hx, hy, rx, ry = SH_HOLE
    lf = _sh_flicker(t); rp = P.get("ripple", 0.3) + 0.6 * P.get("bell", 0.0) + 0.6 * P.get("rise", 0.0)
    wob = 6 * math.sin(t * 2.1) * rp
    glow(img, hx - 60 + wob, hy - 30, 22, (255, 190, 110), 0.55 * lf, sy=0.4)
    for k in range(3):
        ph = ((t * 0.5 + k / 3) % 1.0)
        r = 30 + ph * (rx - 30)
        add_layer(img, lambda d, r=r: d.ellipse((hx - r, hy - r * ry / rx, hx + r, hy + r * ry / rx), outline=(255, 210, 160)), 0.10 * rp * (1 - ph), blur=1.5)
    ey = P.get("eyes", 0.0)
    if ey > 0.01:
        glow(img, hx - 34, hy + 18, 7, (200, 225, 235), 1.6 * ey); glow(img, hx + 30, hy + 18, 7, (200, 225, 235), 1.6 * ey)
        glow(img, hx, hy + 18, 70, (90, 130, 150), 0.18 * ey, sy=0.4)

def _sh_hand(img, P, t):
    """rise 0..1: a long grey arm comes up out of the water, bends over the ice rim and lays its long fingers flat on the floorboards
    toward you; taps at SH_TAP (tap N) = a small lift before each hit."""
    r = P.get("rise", 0.0)
    if r <= 0.01: return
    e = 1 - (1 - min(1, r)) ** 3
    hx, hy, rx, ry = SH_HOLE
    tl = P.get("_tl", 0.0); lift = 0.0
    for t0 in SH_TAP[:int(round(P.get("tap", 0)))]:
        dt = tl - t0
        if -0.18 <= dt < 0: lift = max(lift, math.sin(0.5 * math.pi * (dt + 0.18) / 0.18))
    sway = 4 * math.sin(t * 1.3)
    # it comes up out of the water and reaches TOWARD you over the near rim: a low arch (elbow barely lifted), the big hand laid
    # flat on the floorboards in front of the hole with long fingers fanned toward the camera
    # it comes up out of the water like a spider's leg: upper arm rises to a bony elbow out to the LEFT above the rim, the forearm
    # comes back down and the hand grips the near rim, long fingers fanned over the edge toward you
    ex, ey = hx - 30, hy + 4                                                               # where it leaves the water
    kx, ky = hx - 150 - 30 * e, hy - 40 - 150 * e + 10 * math.sin(t * 0.9)                  # elbow
    px, py = hx - 70 + sway, hy + ry + 6 - 26 * lift - (1 - e) * 140                       # palm on the near rim
    arm = _pt_tube([((ex, ey), (ex - 30, ey - 80 * e), (kx + 40, ky), (kx, ky), 26, 18),
                    ((kx, ky), (kx + 10, ky + 40), (px - 30, py - 90), (px, py - 22), 18, 20)], 40)
    fingers = []
    for i in range(4):
        ang = math.radians(132 - i * 26); L = (118 + 22 * (1.5 - abs(i - 1.5))) * (0.45 + 0.55 * e)
        pts = [(px + math.cos(ang) * 34, py + math.sin(ang) * 22)]
        for k, s_ in enumerate((0.34, 0.30, 0.22, 0.14)):
            x_, y_ = pts[-1]; aa = ang + 0.09 * k * (1 if i < 2 else -1) + 0.04 * math.sin(t * 1.6 + i)   # long fingers curl inward
            pts.append((x_ + math.cos(aa) * L * s_, y_ + math.sin(aa) * L * s_))
        fingers.append(pts)
    th = [(px + 40, py - 10)]
    for s_, aa in ((0.5, 0.2), (0.5, 0.7)):
        x_, y_ = th[-1]; th.append((x_ + math.cos(aa) * 100 * s_, y_ + math.sin(aa) * 100 * s_))
    fingers.append(th)
    def draw(d, c, g):
        for x, y, rr in arm:
            rr = rr + g; d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=c)
        d.ellipse((px - 44 - g, py - 34 - g, px + 44 + g, py + 28 + g), fill=c)                  # palm
        d.ellipse((kx - 22 - g, ky - 20 - g, kx + 22 + g, ky + 20 + g), fill=c)                  # bony elbow
        for pts in fingers:
            for j in range(len(pts) - 1):
                w = max(4, int(22 - 4 * j) + g); d.line((pts[j], pts[j + 1]), fill=c, width=w)
                x_, y_ = pts[j + 1]; rr = w * 0.55; d.ellipse((x_ - rr, y_ - rr, x_ + rr, y_ + rr), fill=c)
    shapes(img, lambda d: draw(d, (0, 0, 0, 255), 6), alpha=0.4 * e, blur=10)               # contact shadow
    add_layer(img, lambda d: draw(d, (255, 190, 120), 3), 0.30 * e * _sh_flicker(t), blur=3)   # lantern rim
    shapes(img, lambda d: draw(d, (82, 88, 98, 255), 0), alpha=min(1.0, r * 3), blur=0.9)
    # 2026-12-17 17:29: form shading so the arm stops reading as one flat grey cut-out. Lantern is above -> lit top, dark
    # underside (offset discs stay inside the silhouette: shift + radius < r), bony knuckles and a lit elbow point.
    def under(d):
        for x, y, rr in arm[::2]:
            q = rr * 0.6; d.ellipse((x - q, y + rr * 0.3 - q, x + q, y + rr * 0.3 + q), fill=(38, 40, 48, 255))
        d.ellipse((px - 34, py - 4, px + 34, py + 22), fill=(38, 40, 48, 255))
    shapes(img, under, alpha=0.55 * e, blur=4)
    def top(d):
        for x, y, rr in arm[::2]:
            q = rr * 0.42; d.ellipse((x - q, y - rr * 0.38 - q, x + q, y - rr * 0.38 + q), fill=(138, 144, 156, 255))
        d.ellipse((px - 30, py - 30, px + 22, py - 12), fill=(138, 144, 156, 255))
    shapes(img, top, alpha=0.32 * e, blur=4)
    def knuckles(d):
        for pts in fingers[:4]:
            for j in (1, 2):
                x_, y_ = pts[j]; rr = max(4, 11 - 3 * j); d.ellipse((x_ - rr, y_ - rr * 0.8, x_ + rr, y_ + rr * 0.8), fill=(150, 156, 168, 255))
        d.ellipse((kx - 12, ky - 16, kx + 8, ky - 2), fill=(170, 176, 186, 255))                 # elbow point catches the lantern
    shapes(img, knuckles, alpha=0.45 * e, blur=1.5)
    add_layer(img, lambda d: [d.line(p, fill=(220, 225, 240), width=2) for p in fingers], 0.18 * e, blur=1.0)
    for pts in fingers:
        x_, y_ = pts[-1]; glow(img, x_, y_ + 2, 5, (225, 220, 205), 0.4 * e, sy=0.7)
    particles(img, t, "dust", 14, (kx - 50, ky, kx + 50, ky + 120), seed=4, col=(200, 220, 235), s=0.5 * e)   # drips off the elbow

def _sh_fore(img, P, t):
    """Foreground depth: a tackle box bottom-left and the edge of your stool bottom-right, nearly black, a warm top edge."""
    shapes(img, lambda d: (d.rounded_rectangle((-20, 1440, 230, CH + 20), 14, fill=(8, 7, 6, 255)), d.rectangle((40, 1415, 170, 1440), fill=(8, 7, 6, 255)),
                           d.rounded_rectangle((730, 1480, CW + 40, CH + 20), 20, fill=(7, 6, 5, 255))), blur=4)
    add_layer(img, lambda d: (d.line((-20, 1440, 230, 1440), fill=(255, 190, 120), width=3), d.line((730, 1480, CW, 1480), fill=(255, 190, 120), width=3)), 0.25, blur=3)

def sc_shanty(P, t):
    """Grandpa's ice-fishing shanty. Params: gpa 0..1 (Grandpa asleep on the cot), bell 0..1 (bell on the rod tip jingling),
    tight 0..1 (line taut, tip bent to the water), eyes 0..1 (pale eyes under the water), rise 0..1 (grey arm out of the hole, hand
    flat on the floor), tap N (finger taps at SH_TAP = sfx tap_ice), lamp 0..1 (lantern brightness, default 1), ripple."""
    img = _sh_static().copy()
    lf = _sh_flicker(t) * P.get("lamp", 1.0)
    lx, ly = SH_LANT
    glow(img, lx, ly + 300, 420, (255, 160, 80), 0.20 * lf, sy=1.3)                          # warm pool on walls/floor
    glow(img, lx + 80, 1180, 360, (255, 150, 70), 0.12 * lf, sy=0.5)
    x0, y0, x1, y1 = SH_WIN
    particles(img, t, "snow", 30, (x0, y0, x1, y1), col=(230, 235, 255), s=0.6)
    _sh_gpa(img, P, t)
    _sh_water(img, P, t)
    _sh_rod(img, P, t)
    _sh_hand(img, P, t)
    # the lantern itself: wire, cap, glowing mantle, glass
    shapes(img, lambda d: (d.line((lx, 186, lx, ly - 40), fill=(20, 16, 14, 255), width=3), d.chord((lx - 34, ly - 52, lx + 34, ly - 10), 180, 360, fill=(26, 22, 18, 255)),
                           d.rectangle((lx - 22, ly + 40, lx + 22, ly + 62), fill=(26, 22, 18, 255))), blur=0.8)
    glow(img, lx, ly + 10, 16, (255, 230, 170), 2.2 * lf); glow(img, lx, ly + 10, 70, (255, 180, 100), 0.6 * lf)
    particles(img, t, "dust", 30, (lx - 220, ly + 40, lx + 260, ly + 600), seed=12, col=(255, 210, 160), s=0.35 * lf)
    _sh_fore(img, P, t)
    fog(img, t, 0.025, col=(150, 130, 120), speed=5)
    sh = P.get("shake", 0.0)
    if sh > 0.01:
        dx = int(math.sin(t * 61) * 4 * sh); img[:] = np.roll(img, dx, axis=1)
    return img


# ------------------------------------------------------------------ 50 Locked Up Tight (2026-12-17 19:30 UTC): Mom's lock-check ritual
# Living room at 1:40 AM seen from the far end of the couch: Mom asleep on the couch in the foreground (blanket, head on the
# armrest), one small table lamp on low (the key), the hall running back to the back door (moonlit window = cool rim), and the
# front door on the right wall with a brass knob + deadbolt. Something tall is checking her locks.
LU_FRONT = (742, 900)          # front-door knob (deadbolt thumb-turn sits 70 px above it)
LU_BACK = (488, 772)           # back-door knob at the end of the hall
LU_BWIN = (430, 628, 492, 712) # back-door window
LU_LAMP = (128, 820)
LU_RATTLE = (0.30, 0.62)       # the two rattles (shot clock) = sfx knob_rattle2
_LU_CACHE = {}

def _lu_static():
    if "s" in _LU_CACHE: return _LU_CACHE["s"]
    img = canvas((20, 20, 28), (10, 10, 14))
    # hall opening between two wall sections, floor + walls converging on the back door
    shapes(img, lambda d: (d.polygon([(300, 420), (620, 420), (520, 600), (410, 600)], fill=(12, 12, 17, 255)),                  # hall ceiling
                           d.polygon([(300, 420), (410, 600), (410, 920), (300, 1120)], fill=(17, 17, 23, 255)),                  # hall left wall
                           d.polygon([(620, 420), (520, 600), (520, 920), (620, 1120)], fill=(15, 15, 21, 255)),                  # hall right wall
                           d.polygon([(300, 1120), (410, 920), (520, 920), (620, 1120)], fill=(22, 19, 18, 255))), blur=1.0)      # hall floor
    shapes(img, lambda d: [d.line((300 + (410 - 300) * k / 6, 1120 - 200 * k / 6, 620 - 100 * k / 6, 1120 - 200 * k / 6), fill=(12, 10, 10, 255), width=2) for k in range(1, 6)], alpha=0.6, blur=0.8)
    # back door + its little window (moon outside)
    shapes(img, lambda d: (d.rectangle((418, 610, 512, 918), fill=(26, 25, 30, 255)), d.rectangle((418, 610, 512, 918), outline=(9, 9, 12, 255), width=5)), blur=0.8)
    x0, y0, x1, y1 = LU_BWIN
    img[y0:y1, x0:x1] = canvas((40, 58, 100), (70, 88, 130))[y0:y1, x0:x1]
    glow(img, x1 - 16, y0 + 18, 6, (230, 238, 255), 1.0)
    shapes(img, lambda d: (d.line(((x0 + x1) // 2, y0, (x0 + x1) // 2, y1), fill=(10, 10, 14, 255), width=4), d.line((x0, (y0 + y1) // 2, x1, (y0 + y1) // 2), fill=(10, 10, 14, 255), width=4)))
    add_layer(img, lambda d: d.polygon([(x0, y1 + 200), (x1, y1 + 200), (x1 + 40, 1060), (x0 - 50, 1080)], fill=(70, 90, 140)), 0.10, blur=18)   # moon spill on the hall floor
    # front door on the right wall, in perspective: three raised panels, a frame, brass hardware drawn live
    shapes(img, lambda d: (d.polygon([(660, 360), (880, 270), (880, 1260), (660, 1150)], fill=(30, 26, 26, 255)),
                           d.line([(660, 360), (880, 270), (880, 1260), (660, 1150), (660, 360)], fill=(9, 8, 9, 255), width=10)), blur=0.8)
    for (a, b) in ((400, 600), (640, 760), (880, 1100)):
        shapes(img, lambda d, a=a, b=b: d.polygon([(690, a + 10), (850, a - 50), (850, b - 50 + 40), (690, b + 30)], outline=(16, 14, 15, 255), width=5), alpha=0.8, blur=1.0)
    # left: side table + lamp base and shade (light drawn live), a picture frame on the wall
    shapes(img, lambda d: (d.rectangle((40, 900, 230, 930), fill=(16, 13, 12, 255)), d.rectangle((60, 930, 80, 1160), fill=(14, 11, 10, 255)),
                           d.rectangle((190, 930, 210, 1160), fill=(14, 11, 10, 255)), d.rectangle((118, 840, 138, 900), fill=(20, 17, 15, 255)),
                           d.rectangle((70, 540, 230, 700), outline=(12, 11, 12, 255), width=10)), blur=1.0)
    # floor + rug, then the couch across the foreground (dark back cushion, the armrest bottom-left)
    img[1160:] = canvas((22, 18, 17), (9, 8, 8))[1160:]
    shapes(img, lambda d: d.ellipse((120, 1180, 840, 1320), fill=(30, 20, 20, 255)), alpha=0.35, blur=6)
    shapes(img, lambda d: d.rounded_rectangle((-30, 1196, CW + 30, 1300), 34, fill=(22, 24, 34, 255)), blur=2)                      # couch back cushion
    shapes(img, lambda d: (d.rounded_rectangle((-40, 1300, CW + 40, CH + 40), 40, fill=(16, 18, 26, 255)),
                           d.rounded_rectangle((-40, 1250, 150, CH + 40), 50, fill=(19, 21, 30, 255))), blur=2)
    _LU_CACHE["s"] = img
    return img

def _lu_jit(P, key):
    """Knob rattle offset for this frame: two quick shakes at LU_RATTLE on the shot clock while P[key] is set."""
    if P.get(key, 0.0) <= 0.01: return 0.0, 0.0
    tl = P.get("_tl", 0.0); j = 0.0
    for t0 in LU_RATTLE:
        dt = tl - t0
        if 0 <= dt < 0.22: j = max(j, math.sin(math.pi * dt / 0.22))
    return j * math.sin(tl * 95) * 7 * P.get(key), j

def _lu_lamp(img, P, t):
    lx, ly = LU_LAMP; s = P.get("lamp", 1.0) * (0.96 + 0.04 * math.sin(t * 7.1))
    glow(img, lx, ly + 120, 330, (255, 170, 95), 0.16 * s, sy=1.4)                     # warm pool on wall/floor/couch
    glow(img, lx + 200, 1360, 380, (255, 150, 80), 0.10 * s, sy=0.5)
    shapes(img, lambda d: d.polygon([(lx - 60, ly + 20), (lx + 60, ly + 20), (lx + 40, ly - 50), (lx - 40, ly - 50)], fill=(120, 80, 50, 255)), blur=1.0)
    glow(img, lx, ly + 24, 40, (255, 200, 130), 0.9 * s, sy=0.35)                       # light spilling under the shade
    glow(img, lx, ly - 16, 50, (255, 170, 100), 0.35 * s)

def _lu_hardware(img, P, t):
    """Front-door knob + deadbolt (bolt 0..1 = thumb-turn rotates to locked) and the back-door knob, both rattle."""
    fx, fy = LU_FRONT; dx, j = _lu_jit(P, "rattle")
    bolt = P.get("bolt", 0.0); ang = math.radians(90 * (1 - 1 / (1 + math.exp(-10 * (bolt - 0.5)))))
    shapes(img, lambda d: (d.ellipse((fx - 30, fy - 104, fx + 30, fy - 44), fill=(60, 46, 26, 255)),
                           d.ellipse((fx - 26 + dx, fy - 24, fx + 26 + dx, fy + 24), fill=(96, 74, 38, 255))), blur=0.8)
    cx, cy = fx, fy - 74; L = 22
    shapes(img, lambda d: d.line((cx - L * math.sin(ang), cy - L * math.cos(ang), cx + L * math.sin(ang), cy + L * math.cos(ang)), fill=(140, 110, 60, 255), width=9), blur=0.6)
    glow(img, fx - 10 + dx, fy - 10, 8, (255, 210, 140), 0.5 + 1.2 * j)                 # lamp glint on the knob
    glow(img, cx - 8, cy - 10, 6, (255, 210, 140), 0.4)
    bx, by = LU_BACK; bdx, bj = _lu_jit(P, "rattle_back")
    shapes(img, lambda d: d.ellipse((bx - 9 + bdx, by - 9, bx + 9 + bdx, by + 9), fill=(70, 62, 50, 255)), blur=0.5)
    glow(img, bx + bdx, by - 2, 4, (190, 205, 255), 0.4 + 1.0 * bj)

def _lu_mom(img, P, t):
    """mom 0..1: Mom asleep on the couch, head on the armrest pillow at the RIGHT end (right under the front door, so frame 1 can
    hold her face and the hand on the deadbolt together), blanket to her shoulder, slow breathing."""
    a = P.get("mom", 0.0)
    if a <= 0.01: return
    br = 6 * (0.5 + 0.5 * math.sin(t * 1.3))
    X = lambda x: CW - x
    body = _pt_tube([((X(230), 1320), (X(380), 1290 - br), (X(600), 1300 - br * 0.5), (X(840), 1340), 58, 40)], 40)
    def sil(d, c, g):
        for x, y, r in body:
            r = r + g; d.ellipse((x - r, y - r, x + r, y + r), fill=c)
        d.ellipse((X(216) - g, 1226 - g, X(96) + g, 1344 + g), fill=c)               # head
        d.ellipse((X(160) - g, 1210 - g, X(50) + g, 1360 + g), fill=c)               # hair spread on the pillow
    add_layer(img, lambda d: sil(d, (255, 170, 100), 4), 0.28 * a, blur=4)           # lamp rim
    shapes(img, lambda d: sil(d, (24, 18, 20, 255), 0), alpha=a, blur=1.0)
    shapes(img, lambda d: [d.line((X(300 + k * 90), 1268 - br * 0.6, X(330 + k * 90), 1360), fill=(64, 40, 52, 255), width=14) for k in range(6)], alpha=0.5 * a, blur=3)   # knit blanket ribs
    shapes(img, lambda d: (d.ellipse((X(214), 1240, X(126), 1334), fill=(150, 108, 88, 255)), d.ellipse((X(142), 1214, X(50), 1356), fill=(40, 26, 22, 255)),
                           d.chord((X(214), 1224, X(112), 1300), 180, 360, fill=(40, 26, 22, 255))), alpha=a, blur=1.2)   # face, hair, fringe
    shapes(img, lambda d: (d.arc((X(186), 1276, X(158), 1290), 0, 180, fill=(50, 30, 26, 255), width=3), d.line((X(186), 1311, X(166), 1312), fill=(90, 50, 44, 255), width=3),
                           d.polygon([(X(206), 1288), (X(220), 1298), (X(206), 1302)], fill=(140, 98, 80, 255))), alpha=a, blur=0.6)   # closed eye, closed mouth, nose
    add_layer(img, lambda d: d.arc((X(214), 1240, X(126), 1334), 200, 320, fill=(255, 200, 140), width=3), 0.35 * a, blur=1.5)
    shapes(img, lambda d: d.ellipse((X(250), 1240, X(190), 1290), fill=(150, 108, 88, 255)), alpha=0.9 * a, blur=1.2)  # her hand by her face

def _lu_hallfig(img, P, t):
    """hallfig 0..1: a tall thin shape standing at the back door, blocking the moonlit window (only its outline reads)."""
    a = P.get("hallfig", 0.0)
    if a <= 0.01: return
    sw = 3 * math.sin(t * 0.8)
    def sil(d, c):
        d.polygon([(446 + sw, 900), (452 + sw, 700), (440 + sw, 640), (462 + sw, 600), (486 + sw, 640), (474 + sw, 700), (480 + sw, 900)], fill=c)
        d.ellipse((448 + sw, 572, 478 + sw, 612), fill=c)
        d.line((474 + sw, 660, 492, 720, 488, 770), fill=c, width=6)
    add_layer(img, lambda d: sil(d, (120, 140, 200)), 0.25 * a, blur=4)
    shapes(img, lambda d: sil(d, (5, 5, 8, 255)), alpha=a, blur=1.0)

def _lu_thing(img, P, t):
    """hand 0..1: long grey fingers come out of the dark at the right edge and hold the deadbolt (no body yet).
    figure 0..1: the whole thing at the front door, hunched under the ceiling, long arm down to the bolt;
    look 0..1: its head turns from the door to the couch; eyes 0..1."""
    h = P.get("hand", 0.0); f = P.get("figure", 0.0)
    if h <= 0.01 and f <= 0.01: return
    fx, fy = LU_FRONT; cx, cy = fx, fy - 74
    look = P.get("look", 0.0); br = 4 * math.sin(t * 1.1)
    hx, hy = cx + 10, cy + 6                                                           # palm on the thumb-turn
    if f > 0.01:
        e = 1 - (1 - min(1, f)) ** 3
        body = _pt_tube([((792, 1250), (796, 1120), (800, 1060), (808, 990), 14, 20),                 # near leg
                         ((852, 1250), (848, 1120), (840, 1060), (826, 990), 14, 20),                 # far leg
                         ((816, 990), (814, 840), (810, 640), (806 - 8 * look, 480 + br), 24, 46),     # torso, chest wider than hips
                         ((850, 486 + br), (890, 560), (888, 650), (hx + 40, hy - 16), 15, 11),        # far arm bent back down to the bolt
                         ((760, 488 + br), (748, 640), (744, 820), (736, 960), 15, 10)], 40)           # near arm hanging past its knee
        hdx, hdy = 790 - 110 * look, 330 + br + 34 * look
        def sil(d, c, g):
            for x, y, r in body:
                r = r + g; d.ellipse((x - r, y - r, x + r, y + r), fill=c)
            d.line((756, 482 + br, 852, 482 + br), fill=c, width=44 + 2 * g)                  # bony shoulders under the ceiling
            d.line((800, 470 + br, hdx, hdy + 34), fill=c, width=26 + 2 * g)                   # long neck bent forward
            d.ellipse((hdx - 38 - g, hdy - 50 - g, hdx + 38 + g, hdy + 50 + g), fill=c)
            for k in range(3):                                                                 # long fingers on the hanging hand
                d.line((736, 960, 722 + 12 * k, 1040 + 6 * k), fill=c, width=6 + g)
        add_layer(img, lambda d: sil(d, (255, 170, 100), 4), 0.22 * e, blur=4)          # lamp rim (warm, from the left)
        shapes(img, lambda d: sil(d, (60, 64, 74, 255), 0), alpha=e, blur=1.0)
        def shade(d):                                                                    # shadow side away from the lamp (inside the silhouette)
            for x, y, r in body[::2]:
                q = r * 0.55; d.ellipse((x + r * 0.3 - q, y - q, x + r * 0.3 + q, y + q), fill=(34, 36, 44, 255))
            d.ellipse((hdx - 6, hdy - 40, hdx + 30, hdy + 42), fill=(34, 36, 44, 255))
        shapes(img, shade, alpha=0.5 * e, blur=9)
        shapes(img, lambda d: (d.ellipse((hdx - 30, hdy - 44, hdx + 4, hdy - 10), fill=(140, 146, 156, 255)), d.ellipse((770, 468, 800, 492), fill=(140, 146, 156, 255))), alpha=0.35 * e, blur=5)   # lit brow + shoulder point
        ey = P.get("eyes", 0.0)
        if ey > 0.01:
            for ox in (-16, 14):
                glow(img, hdx + ox - 10 * look, hdy - 6, 6, (235, 240, 225), 1.8 * ey)
            glow(img, hdx - 4, hdy, 60, (180, 200, 190), 0.10 * ey)
    a = max(h, f)
    if a > 0.01:                                                                         # the hand itself (both cases)
        e = 1 - (1 - min(1, a)) ** 3
        arm = _pt_tube([((900, hy - 60 - 30 * (1 - e)), (860, hy - 40), (hx + 70, hy - 18), (hx + 26, hy), 16, 13)], 30) if f <= 0.01 else []
        fing = []
        for i in range(4):
            aa = math.radians(150 + i * 18); L = 70 + 14 * (1.5 - abs(i - 1.5))
            p0 = (hx + 6, hy - 4 + i * 6); p1 = (p0[0] + math.cos(aa) * L * 0.55, p0[1] + math.sin(aa) * L * 0.55)
            p2 = (p1[0] + math.cos(aa + 0.5) * L * 0.45, p1[1] + math.sin(aa + 0.5) * L * 0.45)
            fing.append([p0, p1, p2])
        def draw(d, c, g):
            for x, y, r in arm:
                r = r + g; d.ellipse((x - r, y - r, x + r, y + r), fill=c)
            d.ellipse((hx - 6 - g, hy - 24 - g, hx + 40 + g, hy + 24 + g), fill=c)
            for pts in fing:
                d.line(pts, fill=c, width=9 + g, joint="curve")
                x_, y_ = pts[-1]; d.ellipse((x_ - 5, y_ - 5, x_ + 5, y_ + 5), fill=c)
        add_layer(img, lambda d: draw(d, (255, 180, 110), 3), 0.30 * e, blur=3)
        shapes(img, lambda d: draw(d, (84, 88, 98, 255), 0), alpha=e, blur=0.8)
        shapes(img, lambda d: [d.ellipse((p[1][0] - 5, p[1][1] - 4, p[1][0] + 5, p[1][1] + 4), fill=(150, 156, 168, 255)) for p in fing], alpha=0.5 * e, blur=1.0)   # knuckles

def sc_lockup(P, t):
    """Mom's lock-check ritual. Params: mom 0..1 (asleep on the couch), rattle 0..1 (front knob shakes twice at LU_RATTLE =
    sfx knob_rattle2), rattle_back 0..1 (back-door knob), bolt 0..1 (deadbolt turns to locked = sfx lock), hallfig 0..1 (a shape
    against the back-door window), hand 0..1 (grey fingers on the deadbolt from the dark), figure 0..1 (the whole thing at the
    front door), look 0..1 (its head turns to the couch), eyes 0..1, lamp 0..1."""
    img = _lu_static().copy()
    _lu_lamp(img, P, t)
    add_layer(img, lambda d: d.arc((-30, 1196, 700, 1260), 190, 300, fill=(255, 180, 110), width=3), 0.25, blur=2)       # lamp on the couch-back edge
    _lu_hallfig(img, P, t)
    _lu_hardware(img, P, t)
    _lu_thing(img, P, t)
    _lu_mom(img, P, t)
    particles(img, t, "dust", 26, (40, 700, 520, 1200), seed=50, col=(255, 200, 150), s=0.3)
    fog(img, t, 0.02, col=(120, 130, 170), speed=4)
    return img


# ------------------------------------------------------------------ 51 Hearing Aids (2026-12-17 21:40 UTC): sleepover at Grandma's
# Grandma's guest room at 3:12 AM seen from the pillow: flowered wallpaper, a cuckoo clock (the 3:12 proof), lace-curtained window
# with the moon (cool rim) over an old radiator, a little framed photo on the shared wall (it jolts when Grandma knocks back), and
# the nightstand right next to your face: a mushroom night-light (the warm key) and a glass with Grandma's two beige hearing aids.
# Between the bed edge and the nightstand there's a dark slot down to the floor: that's where the hand comes up.
GR_CUP = (614, 862, 744, 1012)  # glass on the nightstand (x0, y0, x1, y1)
GR_LIGHT = (812, 960)           # night-light bulb
GR_CLOCK = (300, 400)           # cuckoo clock face centre (r 74), hands at 3:12
GR_SLOT = (528, 600)            # dark gap between bed edge and nightstand (x range)
GR_KNOCK = 0.30                 # shot-clock time of the single knock (sfx knock_wall / knock_under)
_GR_CACHE = {}

def _gr_static():
    if "s" in _GR_CACHE: return _GR_CACHE["s"]
    img = canvas((26, 20, 24), (14, 11, 13))
    # wallpaper: faded rose stripes + small flower sprigs in a half-drop repeat
    shapes(img, lambda d: [d.rectangle((x, 0, x + 18, 1060), fill=(34, 26, 30, 255)) for x in range(0, CW, 72)], alpha=0.55, blur=2)
    def sprigs(d):
        for row, y in enumerate(range(40, 1060, 96)):
            for x in range(36 + (36 if row % 2 else 0), CW, 72):
                d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=(58, 36, 44, 255))
                for a in (0, 2.1, 4.2):
                    d.ellipse((x + 11 * math.cos(a) - 3, y + 11 * math.sin(a) - 3, x + 11 * math.cos(a) + 3, y + 11 * math.sin(a) + 3), fill=(40, 46, 34, 255))
    shapes(img, sprigs, alpha=0.6, blur=1.2)
    # window with lace curtains (moon drawn live), radiator under it
    shapes(img, lambda d: d.rectangle((40, 640, 250, 980), fill=(30, 40, 66, 255)), blur=0.8)
    shapes(img, lambda d: (d.rectangle((40, 640, 250, 980), outline=(18, 14, 14, 255), width=12), d.line((145, 640, 145, 980), fill=(18, 14, 14, 255), width=6),
                           d.line((40, 810, 250, 810), fill=(18, 14, 14, 255), width=6)), blur=0.8)
    def lace(d):
        for k in range(14):
            x = 30 + k * 6; d.line((x, 620, x + 10 * math.sin(k), 1000), fill=(150, 156, 176, 255), width=2)
            x = 260 - k * 6; d.line((x, 620, x - 10 * math.sin(k), 1000), fill=(150, 156, 176, 255), width=2)
        for y in range(650, 1000, 26):
            d.arc((24, y, 110, y + 22), 0, 180, fill=(150, 156, 176, 255), width=1); d.arc((180, y, 266, y + 22), 0, 180, fill=(150, 156, 176, 255), width=1)
    shapes(img, lace, alpha=0.22, blur=1.0)
    shapes(img, lambda d: [d.rounded_rectangle((44 + k * 24, 1010, 62 + k * 24, 1150), 8, fill=(30, 28, 30, 255)) for k in range(9)], blur=1.0)   # radiator fins
    add_layer(img, lambda d: [d.line((50 + k * 24, 1016, 50 + k * 24, 1144), fill=(70, 90, 140), width=2) for k in range(9)], 0.25, blur=1.5)   # moon on fin edges
    # cuckoo clock: carved house body + roof + pendulum chains (face and hands drawn live)
    cx, cy = GR_CLOCK
    shapes(img, lambda d: (d.polygon([(cx - 120, cy - 70), (cx, cy - 190), (cx + 120, cy - 70)], fill=(30, 20, 16, 255)),
                           d.rectangle((cx - 100, cy - 80, cx + 100, cy + 110), fill=(42, 28, 20, 255)),
                           d.rectangle((cx - 22, cy - 150, cx + 22, cy - 104), fill=(16, 10, 8, 255)),                       # the little cuckoo door
                           d.line((cx - 40, cy + 110, cx - 40, cy + 300), fill=(60, 50, 30, 255), width=3),
                           d.line((cx + 40, cy + 110, cx + 40, cy + 260), fill=(60, 50, 30, 255), width=3)), blur=1.0)
    shapes(img, lambda d: (d.polygon([(cx - 52, cy + 300), (cx - 28, cy + 300), (cx - 30, cy + 360), (cx - 50, cy + 360)], fill=(70, 54, 30, 255)),
                           d.polygon([(cx + 28, cy + 260), (cx + 52, cy + 260), (cx + 50, cy + 320), (cx + 30, cy + 320)], fill=(70, 54, 30, 255))), blur=1.0)   # pine-cone weights
    # nightstand (top edge + front + drawer knob), the slot between it and the bed
    shapes(img, lambda d: (d.rectangle((596, 1012, CW + 20, 1040), fill=(48, 32, 24, 255)), d.rectangle((604, 1040, CW + 20, 1600), fill=(30, 20, 15, 255)),
                           d.rectangle((630, 1090, CW + 20, 1250), outline=(20, 13, 10, 255), width=6), d.ellipse((754, 1158, 778, 1182), fill=(80, 60, 34, 255))), blur=1.0)
    img[1012:, GR_SLOT[0]:GR_SLOT[1] + 6] *= 0.25                                                                    # dark slot down to the floor
    # the bed: pillow edge + quilt across the bottom-left, its edge running down beside the slot
    shapes(img, lambda d: (d.rounded_rectangle((-60, 1180, 560, 1700), 40, fill=(36, 28, 34, 255)),
                           d.rounded_rectangle((-60, 1080, 380, 1240), 60, fill=(34, 30, 38, 255))), blur=2)              # quilt, pillow
    def patches(d):
        for i, y in enumerate(range(1220, 1640, 70)):
            for j, x in enumerate(range(-40, 560, 70)):
                c = ((64, 36, 42, 255), (40, 46, 60, 255), (60, 52, 34, 255))[(i + j) % 3]
                d.rectangle((x + 4, y + 4, x + 66, y + 66), fill=c)
    shapes(img, patches, alpha=0.32, blur=2.5)
    add_layer(img, lambda d: d.arc((-60, 1080, 380, 1240), 290, 360, fill=(255, 170, 100), width=3), 0.3, blur=2)   # night-light on the pillow edge
    shapes(img, lambda d: [d.line((x, 1200, x, 1600), fill=(20, 16, 18, 255), width=3) for x in range(-40, 560, 70)], alpha=0.4, blur=1.5)   # quilt seams
    _GR_CACHE["s"] = img
    return img

def _gr_jolt(P, key, amp):
    """One short jolt at GR_KNOCK on the shot clock while P[key] is set (frame on the shared wall / floor under the bed)."""
    if P.get(key, 0.0) <= 0.01: return 0.0, 0.0
    dt = P.get("_tl", 0.0) - GR_KNOCK
    if 0 <= dt < 0.35:
        j = math.exp(-dt * 14) * (1 if dt > 0.01 else dt / 0.01)
        return math.sin(dt * 70) * amp * j * P.get(key), j
    return 0.0, 0.0

def _gr_live(img, P, t):
    lv = P.get("lamp", 1.0) * (0.97 + 0.03 * math.sin(t * 5.3))
    # moon through the lace (cool rim) and the night-light pool (warm key on the cup, the nightstand top, the slot edge, the quilt)
    glow(img, 196, 700, 26, (220, 230, 255), 0.9); glow(img, 150, 800, 160, (90, 110, 170), 0.20, sy=1.4)
    lx, ly = GR_LIGHT
    glow(img, lx, ly, 260, (255, 170, 90), 0.22 * lv, sy=0.9); glow(img, lx - 260, ly + 260, 300, (255, 150, 80), 0.08 * lv, sy=0.6)
    shapes(img, lambda d: (d.chord((lx - 44, ly - 40, lx + 44, ly + 30), 180, 360, fill=(200, 120, 70, 255)), d.rectangle((lx - 12, ly - 6, lx + 12, ly + 52), fill=(60, 44, 34, 255))), blur=1.0)
    glow(img, lx, ly - 14, 22, (255, 214, 150), 1.1 * lv); glow(img, lx, ly - 10, 60, (255, 170, 100), 0.4 * lv)
    # cuckoo clock face + hands at 3:12 + swinging pendulum (eased: sine)
    cx, cy = GR_CLOCK
    shapes(img, lambda d: d.ellipse((cx - 74, cy - 74, cx + 74, cy + 74), fill=(150, 136, 110, 255)), blur=0.8)
    glow(img, cx - 20, cy - 24, 60, (120, 130, 170), 0.10)
    def ticks(d):
        for k in range(12):
            a = math.radians(k * 30); r0 = 60 if k % 3 else 50
            d.line((cx + r0 * math.sin(a), cy - r0 * math.cos(a), cx + 68 * math.sin(a), cy - 68 * math.cos(a)), fill=(30, 22, 18, 255), width=4 if k % 3 == 0 else 2)
    shapes(img, ticks, blur=0.5)
    ha = math.radians((3 + 12 / 60) * 30); ma = math.radians(12 * 6)
    shapes(img, lambda d: (d.line((cx, cy, cx + 38 * math.sin(ha), cy - 38 * math.cos(ha)), fill=(16, 10, 8, 255), width=8),
                           d.line((cx, cy, cx + 60 * math.sin(ma), cy - 60 * math.cos(ma)), fill=(16, 10, 8, 255), width=5),
                           d.ellipse((cx - 7, cy - 7, cx + 7, cy + 7), fill=(16, 10, 8, 255))), blur=0.6)
    sw = math.sin(t * 2 * math.pi / 1.6) * 0.22
    px, py = cx + math.sin(sw) * 190, cy + 110 + math.cos(sw) * 190
    shapes(img, lambda d: (d.line((cx, cy + 110, px, py), fill=(60, 48, 28, 255), width=4), d.ellipse((px - 22, py - 22, px + 22, py + 22), fill=(86, 66, 34, 255))), blur=0.8)
    glow(img, px - 6, py - 8, 6, (180, 190, 230), 0.4)
    # the framed photo on the shared wall: jolts when Grandma knocks back
    jx, jk = _gr_jolt(P, "knock", 5)
    fx0, fy0 = 470 + jx, 700
    shapes(img, lambda d: (d.rectangle((fx0, fy0, fx0 + 96, fy0 + 120), fill=(48, 36, 24, 255)), d.rectangle((fx0 + 12, fy0 + 12, fx0 + 84, fy0 + 108), fill=(70, 66, 70, 255)),
                           d.ellipse((fx0 + 34, fy0 + 30, fx0 + 62, fy0 + 60), fill=(46, 42, 46, 255)), d.chord((fx0 + 24, fy0 + 58, fx0 + 72, fy0 + 120), 180, 360, fill=(46, 42, 46, 255))), blur=0.8)
    if jk > 0.01: particles(img, t, "dust", 10, (fx0 - 10, fy0 + 110, fx0 + 110, fy0 + 180), seed=61, col=(255, 210, 160), s=0.6 * jk)

def _gr_cup(img, P, t, lift=(0, 0)):
    """The glass + Grandma's two beige hearing aids. aids 0..1 visible in the glass; take 0..1 = the one the hand holds rises out."""
    x0, y0, x1, y1 = GR_CUP; tk = P.get("take", 0.0)
    shapes(img, lambda d: d.polygon([(x0, y0), (x1, y0), (x1 - 8, y1), (x0 + 8, y1)], fill=(60, 64, 70, 255)), alpha=0.35, blur=1.0)
    def aid(d, x, y, rot, c):
        pts = [(x + 34 * math.cos(rot + a) * (1 if k % 2 else 0.6), y + 22 * math.sin(rot + a)) for k, a in enumerate([i * math.pi / 6 for i in range(12)])]
        d.ellipse((x - 38, y - 24, x + 38, y + 24), fill=c)                        # the shell (behind the ear)
        d.ellipse((x - 30, y - 20, x + 6, y - 4), fill=tuple(min(255, v + 30) for v in c[:3]) + (255,))   # lit top of the shell
        d.line((x + 26, y - 16, x + 44, y - 56, x + 18, y - 78), fill=(210, 218, 228, 255), width=6)   # clear tube hook
        d.ellipse((x + 12, y - 86, x + 28, y - 70), fill=(90, 70, 60, 255))           # ear dome
    a = P.get("aids", 1.0)
    if a > 0.01:
        shapes(img, lambda d: aid(d, x0 + 46, y1 - 34, 0.2, (190, 150, 120, 255)), alpha=a * (1 - tk), blur=0.8)
        shapes(img, lambda d: aid(d, x0 + 84, y1 - 58, -0.5, (176, 138, 110, 255)), alpha=a, blur=0.8)
        if tk > 0.01:
            hx, hy = lift
            shapes(img, lambda d: aid(d, hx, hy + 30, 0.6, (190, 150, 120, 255)), alpha=a * tk, blur=0.8)
    # glass walls in front (rim highlight from the night-light, a fake refraction band)
    add_layer(img, lambda d: (d.line((x1 - 6, y0 + 4, x1 - 12, y1 - 4), fill=(255, 210, 150), width=4), d.line((x0, y0, x1, y0), fill=(255, 220, 170), width=2),
                              d.line((x0 + 14, y0 + 10, x0 + 18, y1 - 10), fill=(180, 190, 210), width=2)), 0.45, blur=1.2)
    glow(img, x1 - 10, y0 + 20, 8, (255, 225, 180), 0.8)

def _gr_hand(img, P, t):
    """reach 0..1: a long grey arm comes up out of the dark slot along the nightstand edge; the fingertips stop at the glass rim.
    take 0..1: the fingers dip in and lift one hearing aid up and back toward the slot. eyes 0..1: two pale eyes low in the slot.
    under 0..1: the floor under the slot jolts at GR_KNOCK (the knock came from down there)."""
    ey = P.get("eyes", 0.0)
    if ey > 0.01:
        for ox in (-12, 14):
            glow(img, 574 + ox, 1505, 7, (230, 236, 220), 2.6 * ey)
        glow(img, 576, 1505, 50, (170, 190, 180), 0.08 * ey)
    ux, uj = _gr_jolt(P, "under", 4)
    if uj > 0.01:
        particles(img, t, "dust", 12, (GR_SLOT[0] - 20, 1500, GR_SLOT[1] + 30, 1600), seed=62, col=(255, 200, 150), s=0.5 * uj)
        img[1480:, GR_SLOT[0] - 10:GR_SLOT[1] + 40] += 0.03 * uj
    r = P.get("reach", 0.0); tk = P.get("take", 0.0)
    if r <= 0.01: return (0, 0)
    e = 1 - (1 - min(1, r)) ** 3; br = 3 * math.sin(t * 1.4)
    x0, y0, x1, y1 = GR_CUP
    tipx, tipy = x0 + 30 + 10 * tk, y0 - 40 + (1 - e) * 600 - 70 * tk + br                       # wrist position
    wx, wy = tipx - 40, tipy + 30
    arm = _pt_tube([((566, 1620), (560, 1400), (552, max(wy + 160, 1150)), (wx, wy), 30, 17)], 50)
    fing = []
    for i in range(4):
        aa = math.radians(-20 + i * 16 + 30 * tk); L = 104 + 20 * (1.5 - abs(i - 1.5))
        p0 = (wx + 14, wy - 4 - i * 5); p1 = (p0[0] + math.cos(aa) * L * 0.5, p0[1] + math.sin(aa) * L * 0.5 - 10)
        p2 = (p1[0] + math.cos(aa + 0.9 + 0.5 * tk) * L * 0.5, p1[1] + math.sin(aa + 0.9 + 0.5 * tk) * L * 0.5)
        fing.append([p0, p1, p2])
    def draw(d, c, g):
        for x, y, rr in arm:
            rr = rr + g; d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=c)
        d.ellipse((wx - 16 - g, wy - 28 - g, wx + 44 + g, wy + 26 + g), fill=c)
        for pts in fing:
            d.line(pts, fill=c, width=12 + g, joint="curve")
            x_, y_ = pts[-1]; d.ellipse((x_ - 5, y_ - 5, x_ + 5, y_ + 5), fill=c)
    add_layer(img, lambda d: draw(d, (255, 176, 104), 3), 0.32 * e, blur=3)                    # night-light rim on the right side
    shapes(img, lambda d: draw(d, (84, 88, 98, 255), 0), alpha=e, blur=0.8)
    def shade(d):                                                                              # far side (away from the light) darker
        for x, y, rr in arm[::2]:
            q = rr * 0.55; d.ellipse((x - rr * 0.35 - q, y - q, x - rr * 0.35 + q, y + q), fill=(36, 38, 46, 255))
    shapes(img, shade, alpha=0.5 * e, blur=5)
    shapes(img, lambda d: [d.ellipse((p[1][0] - 5, p[1][1] - 4, p[1][0] + 5, p[1][1] + 4), fill=(150, 156, 168, 255)) for p in fing], alpha=0.5 * e, blur=1.0)   # knuckles
    for pts in fing:
        x_, y_ = pts[-1]; glow(img, x_, y_, 4, (240, 220, 200), 0.35 * e)
    return fing[1][-1]

def sc_guestroom(P, t):
    """Grandma's guest room at 3:12 AM from the pillow. Params: aids 0..1 (hearing aids in the glass, default 1), knock 0..1 (the photo on
    the shared wall jolts at GR_KNOCK = sfx knock_wall), under 0..1 (the floor in the slot jolts = sfx knock_under), reach 0..1 (grey arm
    up out of the slot to the glass), take 0..1 (lifts one hearing aid out), eyes 0..1 (pale eyes low in the slot), lamp 0..1."""
    img = _gr_static().copy()
    _gr_live(img, P, t)
    shapes(img, lambda d: d.rectangle((596, 1012, CW + 20, 1022), fill=(90, 62, 40, 255)), alpha=0.6, blur=2)   # lit front lip of the nightstand top
    tipc = _gr_hand(img, P, t) if P.get("take", 0.0) <= 0.01 else None
    if tipc is None and P.get("take", 0.0) > 0.01:
        tipc = _gr_hand(img, P, t)
    _gr_cup(img, P, t, lift=tipc or (0, 0))
    particles(img, t, "dust", 24, (560, 700, CW, 1100), seed=60, col=(255, 200, 150), s=0.3)
    fog(img, t, 0.02, col=(120, 120, 160), speed=4)
    return img



# ------------------------------------------------------------------ 52 Snow Angels (2026-12-18 01:50 UTC): Dad's first-snow ritual
# The back yard at night through a frosted sliding glass door, seen from behind Dad's recliner (he's asleep in it, cocoa on the
# armrest). Outside: one floodlight on the eave (the key for the yard: cool-white cone on the snow), a picket fence, pines, falling
# snow. Two snow angels (Dad's big one + your little one) with footprints from the door; a THIRD tall thin angel by the fence with
# no footprints; later a FOURTH right outside the glass with something grey still lying in it, arms sweeping. Inside: a low warm
# table lamp (rim on Dad's face), bunched vertical blinds at the left edge of the door (the vote: shut the blinds).
AY_GLASS = (70, 180, 830, 1240)   # glass rect (x0, y0, x1, y1)
AY_FLOOD = (782, 232)             # floodlight on the eave
AY_A1 = (300, 960, 1.15)          # Dad's angel (cx, cy, scale)
AY_A2 = (540, 995, 0.70)          # your angel
AY_A3 = (610, 792, 0.95)          # the third (tall, by the fence)
AY_A4 = (440, 1150, 1.65)         # the fourth (right outside the glass)
AY_DAD = (232, 1262)              # Dad's head centre
_AY_CACHE = {}

def _ay_angel_polys(cx, cy, s, sx=1.0, sy=1.0, wing=0.0):
    """Snow-angel imprint polygons in perspective (looking down ~35 deg). wing = extra sweep angle (radians) of the wing fans."""
    P_ = lambda u, v: (cx + u * s * sx, cy + v * s * sy * 0.58)
    out = []
    for side in (-1, 1):
        fan = [P_(side * 14, -58)]
        for k in range(9):
            a = math.radians(-80 + k * 14) - wing
            fan.append(P_(side * (14 + 82 * math.cos(a)), -58 + 70 * math.sin(a)))
        fan.append(P_(side * 18, -14))
        out.append(fan)
    out.append([P_(-20, -62), P_(20, -62), P_(26, -22), P_(64, 78), P_(30, 92), P_(-30, 92), P_(-64, 78), P_(-26, -22)])   # body + skirt
    hx, hy = P_(0, -86); r = 20 * s * sx; ry = 20 * s * sy * 0.58
    return out, (hx - r, hy - ry, hx + r, hy + ry)

def _ay_angel(img, cx, cy, s, a, sx=1.0, sy=1.0, wing=0.0):
    if a <= 0.01: return
    polys, head = _ay_angel_polys(cx, cy, s, sx, sy, wing)
    def draw(d, c, dx=0, dy=0):
        for p in polys: d.polygon([(x + dx, y + dy) for x, y in p], fill=c)
        d.ellipse((head[0] + dx, head[1] + dy, head[2] + dx, head[3] + dy), fill=c)
    shapes(img, lambda d: draw(d, (34, 44, 76, 255)), alpha=0.75 * a, blur=4)                    # the hollow (in shadow)
    add_layer(img, lambda d: draw(d, (90, 100, 130), 0, 5), 0.10 * a, blur=6)                    # lit far wall of the hollow
    shapes(img, lambda d: draw(d, (40, 52, 86, 255), 0, -3), alpha=0.55 * a, blur=2.5)          # crisp inner edge

def _ay_static():
    if "s" in _AY_CACHE: return _AY_CACHE["s"]
    img = canvas((8, 10, 20), (12, 10, 12))
    gx0, gy0, gx1, gy1 = AY_GLASS
    out = canvas((6, 10, 26), (64, 74, 104))[gy0:gy1, gx0:gx1]                                  # sky -> snow gradient
    img[gy0:gy1, gx0:gx1] = out
    def land(d):
        rng = np.random.default_rng(52)
        for i in range(16):                                                                     # pines behind the fence
            x = rng.uniform(gx0 - 40, gx1 + 40); h = rng.uniform(220, 420)
            d.polygon([(x, 660 - h), (x - h * 0.26, 680), (x + h * 0.26, 680)], fill=(5, 8, 16, 255))
        d.rectangle((gx0, 680, gx1, gy1), fill=(70, 80, 110, 255))                              # snow
    shapes(img, land, blur=1.2)
    img[680:gy1, gx0:gx1] *= np.linspace(0.75, 1.1, gy1 - 680, dtype=np.float32)[:, None, None]
    def fence(d):
        d.rectangle((gx0, 698, gx1, 708), fill=(26, 26, 34, 255)); d.rectangle((gx0, 734, gx1, 742), fill=(26, 26, 34, 255))
        for x in range(gx0 + 10, gx1, 34):
            d.polygon([(x, 760), (x, 684), (x + 6, 674), (x + 12, 684), (x + 12, 760)], fill=(30, 30, 40, 255))
    shapes(img, fence, blur=1.0)
    shapes(img, lambda d: [d.rectangle((x, 674, x + 12, 680), fill=(200, 210, 235, 255)) for x in range(gx0 + 10, gx1, 34)], alpha=0.55, blur=1.2)   # snow caps on the pickets
    shapes(img, lambda d: d.rectangle((gx0, 756, gx1, 772), fill=(80, 90, 120, 255)), alpha=0.8, blur=4)   # drift along the fence foot
    # footprints from the door to Dad's angel and to yours (none to the third)
    def prints(d, x0, y0, x1, y1, n):
        for i in range(n):
            u = (i + 0.5) / n; x = x0 + (x1 - x0) * u + (9 if i % 2 else -9); y = y0 + (y1 - y0) * u
            w = 7 + 7 * u; h = 3 + 3 * u
            d.ellipse((x - w, y - h, x + w, y + h), fill=(30, 38, 66, 255))
    shapes(img, lambda d: (prints(d, 300, 1030, 420, 1236, 9), prints(d, 540, 1040, 470, 1236, 7)), alpha=0.7, blur=1.4)
    # frost creeping in from the glass corners (fixed noise)
    rng = np.random.default_rng(53)
    fr = np.zeros((CH, CW), np.float32)
    for (cx, cy) in ((gx0, gy0), (gx1, gy0), (gx0, gy1), (gx1, gy1), (450, gy1)):
        for _ in range(140):
            r = abs(rng.normal(0, 120)); a = rng.uniform(0, 2 * math.pi)
            x = int(cx + math.cos(a) * r); y = int(cy + math.sin(a) * r * 0.8)
            cv2.circle(fr, (x, y), int(rng.uniform(3, 14)), float(rng.uniform(0.3, 1.0)), -1)
    fr = cv2.GaussianBlur(fr, (0, 0), 5); m = np.zeros_like(fr); m[gy0:gy1, gx0:gx1] = 1
    img += (np.clip(fr, 0, 1) * m)[..., None] * np.array((0.20, 0.24, 0.30), np.float32)
    # door frame + slider mullion + floor track, bunched blinds at the left edge
    def frame(d):
        d.rectangle((gx0 - 30, gy0 - 30, gx1 + 30, gy0), fill=(20, 16, 16, 255)); d.rectangle((gx0 - 30, gy1, gx1 + 30, gy1 + 26), fill=(20, 16, 16, 255))
        d.rectangle((gx0 - 30, gy0 - 30, gx0, gy1 + 26), fill=(20, 16, 16, 255)); d.rectangle((gx1, gy0 - 30, gx1 + 30, gy1 + 26), fill=(20, 16, 16, 255))
        d.rectangle((440, gy0, 462, gy1), fill=(24, 20, 20, 255)); d.rectangle((430, 660, 436, 760), fill=(60, 56, 50, 255))   # mullion + handle
        d.rectangle((0, gy1 + 26, CW, CH), fill=(14, 11, 12, 255))
    shapes(img, frame, blur=1.0)
    shapes(img, lambda d: [d.rectangle((18 + k * 13, 140, 30 + k * 13, 1260), fill=(30 + 4 * (k % 2), 28, 30, 255)) for k in range(6)], blur=1.2)   # blinds stack
    add_layer(img, lambda d: [d.line((30 + k * 13, 150, 30 + k * 13, 1250), fill=(255, 170, 110), width=1) for k in range(6)], 0.10, blur=1.0)
    _AY_CACHE["s"] = img
    return img

def _ay_flood(img, P, t):
    fx, fy = AY_FLOOD; lv = P.get("flood", 1.0) * (0.98 + 0.02 * math.sin(t * 7))
    glow(img, fx, fy, 16, (240, 245, 255), 1.6 * lv); glow(img, fx, fy, 70, (170, 190, 240), 0.35 * lv)
    glow(img, 520, 980, 330, (150, 170, 220), 0.20 * lv, sy=0.55)                               # the pool on the snow
    add_layer(img, lambda d: d.polygon([(fx - 8, fy), (fx + 8, fy), (760, 1240), (200, 1240)], fill=(70, 80, 110)), 0.10 * lv, blur=40)   # cone through the falling snow

def _ay_lying(img, P, t):
    """lying 0..1: something grey lying on its back in the fourth angel, arms sweeping the wings (sweep 0..1), eyes 0..1, sit 0..1 (head
    and shoulders lift toward the glass)."""
    a = P.get("lying", 0.0)
    if a <= 0.01: return
    cx, cy, s = AY_A4; st = P.get("sit", 0.0); st = st * st * (3 - 2 * st)
    hx, hy = cx, cy - 50 * s * 0.58 - 40 * st; hr = 22 + 10 * st
    body = _pt_tube([((cx, hy + 18), (cx + 2, hy + 40), (cx - 2, cy + 10), (cx, cy + 62), 34 + 4 * st, 26)], 30)
    sw = P.get("sweep", 0.0) * math.sin(t * 2 * math.pi / 1.4)
    arms = []
    for side in (-1, 1):
        ang = math.radians(-35 + 30 * sw) if side > 0 else math.radians(-145 - 30 * sw)
        sx_, sy_ = cx + side * 26, hy + 40
        sx_, sy_ = cx + side * 30, hy + 30
        ex, ey = sx_ + side * abs(math.cos(ang)) * 150, sy_ + math.sin(ang) * 60 + 30
        arms.append(_pt_tube([((sx_, sy_), (sx_ + side * 50, sy_ + 4), (ex - side * 40, ey + 4), (ex, ey), 11, 6)], 24))
    def sil(d, c, g):
        for tube in [body] + arms:
            for x, y, r in tube:
                r = r + g; d.ellipse((x - r, y - r, x + r, y + r), fill=c)
        d.ellipse((hx - hr - g, hy - hr * 1.2 - g, hx + hr + g, hy + hr * 1.1 + g), fill=c)
        for tube in arms:
            x_, y_, _r = tube[-1]; side = 1 if x_ > cx else -1
            for f in range(4):
                fa = math.radians(-40 + f * 22)
                d.line((x_, y_, x_ + side * math.cos(fa) * 34, y_ + math.sin(fa) * 26), fill=c, width=5 + g)
    add_layer(img, lambda d: sil(d, (170, 190, 240), 3), 0.30 * a, blur=3)                      # floodlight rim
    shapes(img, lambda d: sil(d, (78, 84, 98, 255), 0), alpha=a, blur=1.0)
    shapes(img, lambda d: [d.ellipse((x - r * 0.5 - 4, y - r * 0.5, x - 4 + r * 0.5, y + r * 0.5), fill=(40, 42, 52, 255)) for x, y, r in body[::3]], alpha=0.5 * a, blur=4)
    ek = P.get("eyes", 0.0)
    if ek > 0.01:
        for ox in (-9, 9): glow(img, hx + ox, hy - 2, 4, (235, 240, 225), 2.6 * ek * a)

def _ay_dad(img, P, t):
    """Dad asleep in his recliner, bottom-left, head tipped on the chair wing, lamp rim on the right side of his face; slow snore."""
    br = 3 * math.sin(t * 2 * math.pi / 3.2)
    hx, hy = AY_DAD[0] - 18, AY_DAD[1] + br                                                     # tipped toward the chair wing
    lv = P.get("lamp", 1.0)
    glow(img, 820, 1420, 150, (255, 160, 80), 0.30 * lv); glow(img, 820, 1380, 26, (255, 210, 150), 0.9 * lv)
    shapes(img, lambda d: (d.chord((770, 1330, 870, 1410), 180, 360, fill=(170, 110, 60, 255)), d.rectangle((812, 1400, 828, 1470), fill=(40, 30, 24, 255))), alpha=lv, blur=1.2)
    def chair(d, c, g):
        d.rounded_rectangle((-60 - g, 1150 - g, 380 + g, 1700), 90, fill=c)                       # chair back
        d.rounded_rectangle((300 - g, 1380 - g, 470 + g, 1700), 40, fill=c)                       # armrest
    add_layer(img, lambda d: chair(d, (255, 160, 90), 3), 0.18 * lv, blur=4)
    shapes(img, lambda d: chair(d, (34, 24, 22, 255), 0), blur=1.2)
    shapes(img, lambda d: [d.line((x, 1170, x - 10, 1600), fill=(24, 17, 16, 255), width=4) for x in range(-20, 380, 46)], alpha=0.5, blur=2)   # tufting
    def dad(d, c, g):
        d.ellipse((hx - 66 - g, hy - 70 - g, hx + 66 + g, hy + 74 + g), fill=c)                   # head
        d.chord((hx - 150 - g, hy + 60 - g, hx + 170 + g, hy + 330 + g), 180, 360, fill=c)       # shoulders
    add_layer(img, lambda d: dad(d, (255, 180, 110), 3), 0.40 * lv, blur=3)
    shapes(img, lambda d: dad(d, (28, 22, 22, 255), 0), blur=1.0)
    shapes(img, lambda d: [d.arc((hx - 60 + k * 4, hy - 66 + k * 6, hx + 60 - k * 4, hy + 60), 200, 340, fill=(44, 34, 30, 255), width=3) for k in range(6)], alpha=0.7, blur=1.5)   # hair texture
    shapes(img, lambda d: d.ellipse((hx + 56, hy - 4, hx + 74, hy + 30), fill=(130, 90, 70, 255)), alpha=0.85, blur=1.5)   # ear, lamp side
    add_layer(img, lambda d: d.arc((hx - 66, hy - 70, hx + 66, hy + 74), 300, 60, fill=(255, 190, 120), width=4), 0.45 * lv, blur=2)   # warm rim on the lamp side
    shapes(img, lambda d: d.chord((hx - 150, hy + 150, hx + 170, hy + 400), 180, 360, fill=(70, 34, 34, 255)), alpha=0.6, blur=3)   # plaid blanket
    shapes(img, lambda d: [d.line((hx - 140 + k * 40, hy + 170, hx - 140 + k * 40, hy + 300), fill=(40, 20, 22, 255), width=5) for k in range(8)], alpha=0.35, blur=2)
    # the cocoa mug on the armrest with a thread of steam
    shapes(img, lambda d: (d.rounded_rectangle((350, 1330, 410, 1392), 8, fill=(150, 40, 40, 255)), d.arc((398, 1342, 428, 1376), 270, 90, fill=(150, 40, 40, 255), width=6)), blur=1.0)
    add_layer(img, lambda d: d.line((402, 1334, 408, 1350), fill=(255, 200, 150), width=3), 0.4 * lv, blur=1.5)
    for k in range(5):
        u = ((t * 0.35 + k / 5) % 1.0)
        glow(img, 380 + 10 * math.sin(t * 1.3 + k * 2) * u, 1320 - u * 90, 6 + 6 * u, (190, 180, 170), 0.10 * (1 - u))

def sc_angelyard(P, t):
    """Back yard through the sliding glass door, behind Dad's recliner. Params: third 0..1 (tall angel by the fence, no prints),
    fourth 0..1 (angel right outside the glass), lying 0..1 / sweep 0..1 / sit 0..1 / eyes 0..1 (the grey thing in it),
    stir 0..1 (the snow by the glass trembles: fourth angel being made), flood 0..1, lamp 0..1."""
    img = _ay_static().copy()
    gx0, gy0, gx1, gy1 = AY_GLASS
    _ay_flood(img, P, t)
    _ay_angel(img, *AY_A1, 1.0)
    _ay_angel(img, *AY_A2, 1.0)
    _ay_angel(img, AY_A3[0], AY_A3[1], AY_A3[2], P.get("third", 0.0), sx=0.72, sy=1.55)
    sw = P.get("sweep", 0.0) * math.sin(t * 2 * math.pi / 1.4) * 0.35
    _ay_angel(img, *AY_A4, P.get("fourth", 0.0), wing=sw)
    stv = P.get("stir", 0.0)
    if stv > 0.01:
        particles(img, t * 3, "dust", 30, (300, 1080, 600, 1236), seed=54, col=(220, 230, 255), s=0.7 * stv)
    _ay_lying(img, P, t)
    img[gy1:] = _ay_static()[gy1:]                                                              # nothing outside crosses the door frame
    particles(img, t, "snow", 90, (gx0 + 10, gy0 + 10, gx1 - 10, gy1 - 10), seed=55, col=(230, 236, 255), s=0.55)
    glow(img, 790, 1170, 40, (255, 170, 100), 0.10 * P.get("lamp", 1.0))                       # lamp reflection on the glass
    _ay_dad(img, P, t)
    particles(img, t, "dust", 18, (300, 1260, 880, 1560), seed=56, col=(255, 200, 150), s=0.25)
    fog(img, t, 0.02, col=(110, 120, 160), speed=4)
    return img



# ------------------------------------------------------------------ 53 Three Squeezes (2026-12-18 04:50 UTC): twin-sister hand ritual
# Your room from your pillow, lying on your side, looking across the arm's-length gap to your twin's bed. One motivated key: a
# crescent-moon night-light on the nightstand between the beds (warm amber), cool snow-light from the window over her headboard.
# Her bed is made flat and empty (she's at Grandma's), plush rabbit on her pillow. Your own arm hangs off your bed into the gap.
# Params: reach 0..1 (a long grey arm slides out from under HER bed across the rug to your hand), grip 0..1 (its fingers close over
# yours), sq 0..1 (squeeze pulses: three, then holding), eyes 0..1 (pale eyes in the dark under her bed), lump 0..1 (her flat quilt
# rises in a slow breath), lamp 0..1 (night-light level), pull 0..1 (your hand is tugged toward her bed).
TB_LIGHT = (418, 716)        # night-light (crescent moon) centre
TB_HAND = (372, 1236)        # your hand (knuckles) hanging into the gap
TB_UNDER = (520, 1150, CW, 1238)   # the dark slot under her bed
_TB_CACHE = {}

def _tb_static():
    if "s" in _TB_CACHE: return _TB_CACHE["s"]
    img = canvas((10, 12, 24), (16, 12, 14))
    def room(d):
        for x in range(0, CW, 46): d.rectangle((x, 0, x + 22, 1000), fill=(16, 18, 30, 255))     # wallpaper stripes
        d.rectangle((0, 1000, CW, CH), fill=(18, 14, 16, 255))                                    # floor
    shapes(img, room, alpha=0.6, blur=1.5)
    # window over her headboard: snowy night, cold moonlight, curtains
    wx0, wy0, wx1, wy1 = 560, 250, 820, 600
    img[wy0:wy1, wx0:wx1] = canvas((12, 20, 44), (60, 70, 100))[wy0:wy1, wx0:wx1]
    shapes(img, lambda d: [d.polygon([(x, 600), (x - 30, 520 + (x % 50)), (x + 34, 600)], fill=(6, 10, 20, 255)) for x in range(560, 840, 40)], blur=1.2)   # roofline/pines
    shapes(img, lambda d: (d.rectangle((wx0 - 14, wy0 - 14, wx1 + 14, wy0), fill=(24, 22, 26, 255)), d.rectangle((wx0 - 14, wy1, wx1 + 14, wy1 + 18), fill=(24, 22, 26, 255)),
                           d.rectangle((688, wy0, 694, wy1), fill=(24, 22, 26, 255)), d.rectangle((wx0, 420, wx1, 426), fill=(24, 22, 26, 255))), blur=1.0)
    shapes(img, lambda d: (d.polygon([(500, 220), (590, 220), (570, 660), (490, 680)], fill=(40, 26, 40, 255)), d.polygon([(790, 220), (900, 220), (900, 680), (810, 660)], fill=(40, 26, 40, 255))), blur=2)
    shapes(img, lambda d: [d.line((520 + k * 16, 230, 510 + k * 14, 670), fill=(30, 18, 30, 255), width=3) for k in range(4)], alpha=0.6, blur=2)
    # her headboard + mattress (right), made flat
    def bed(d):
        d.rounded_rectangle((500, 640, CW + 40, 930), 40, fill=(34, 24, 22, 255))                 # headboard
        d.polygon([(470, 930), (CW + 40, 900), (CW + 40, 1030), (470, 1020)], fill=(66, 70, 96, 255))   # quilt top (perspective)
        d.polygon([(470, 1020), (CW + 40, 1030), (CW + 40, 1146), (474, 1130)], fill=(44, 46, 66, 255))  # quilt side drop
        d.polygon([(474, 1130), (CW + 40, 1146), (CW + 40, 1160), (476, 1148)], fill=(30, 30, 44, 255))  # skirt hem
    shapes(img, bed, blur=1.2)
    shapes(img, lambda d: [d.line((470 + k * 70, 930 - k * 4, 470 + k * 70, 1130 + k * 2), fill=(52, 56, 80, 255), width=4) for k in range(7)], alpha=0.5, blur=2)   # quilt stitching
    shapes(img, lambda d: (d.rounded_rectangle((600, 860, 860, 950), 40, fill=(120, 120, 140, 255))), blur=2)   # her pillow
    def rabbit(d):
        d.ellipse((690, 820, 760, 900), fill=(150, 132, 140, 255)); d.ellipse((700, 760, 722, 836), fill=(150, 132, 140, 255)); d.ellipse((730, 762, 752, 838), fill=(150, 132, 140, 255))
        d.ellipse((700, 880, 770, 950), fill=(140, 122, 130, 255))
    shapes(img, rabbit, blur=1.2)
    shapes(img, lambda d: (d.ellipse((710, 852, 718, 860), fill=(20, 16, 20, 255)), d.ellipse((734, 852, 742, 860), fill=(20, 16, 20, 255))), blur=0.6)
    # dark slot under her bed
    ux0, uy0, ux1, uy1 = TB_UNDER
    shapes(img, lambda d: d.polygon([(476, 1148), (CW + 40, 1160), (CW + 40, uy1 + 6), (470, uy1)], fill=(3, 3, 6, 255)), blur=2)
    shapes(img, lambda d: [d.rectangle((x, 1150, x + 14, 1250), fill=(26, 20, 18, 255)) for x in (486, 880)], blur=1.0)   # bed legs
    # nightstand between the beds
    def stand(d):
        d.rectangle((330, 760, 506, 1010), fill=(40, 28, 22, 255)); d.rectangle((320, 748, 516, 766), fill=(56, 40, 30, 255))
        d.rectangle((346, 800, 490, 880), outline=(28, 20, 16, 255), width=4); d.ellipse((410, 834, 426, 850), fill=(120, 90, 50, 255))
        d.rectangle((358, 678, 396, 748), fill=(30, 24, 22, 255)); d.rectangle((362, 684, 392, 726), fill=(70, 60, 70, 255))  # little photo frame
    shapes(img, stand, blur=1.0)
    shapes(img, lambda d: (d.ellipse((364, 694, 374, 704), fill=(140, 120, 120, 255)), d.ellipse((380, 694, 390, 704), fill=(140, 120, 120, 255))), alpha=0.7, blur=0.8)  # two same faces
    # rug in the gap (perspective oval) with a fringe
    shapes(img, lambda d: d.ellipse((120, 1150, 640, 1420), fill=(60, 30, 34, 255)), alpha=0.8, blur=2)
    shapes(img, lambda d: [d.ellipse((140 + k * 22, 1170 + k * 11, 620 - k * 22, 1400 - k * 11), outline=(80, 44, 46, 255), width=3) for k in range(0, 8, 2)], alpha=0.5, blur=1.5)
    # YOUR bed, foreground left: the quilt edge you're lying on
    def mine(d):
        d.polygon([(-40, 1000), (250, 1060), (300, 1600), (-40, 1600)], fill=(30, 22, 30, 255))
        d.polygon([(-40, 1000), (250, 1060), (262, 1120), (-40, 1070)], fill=(46, 34, 44, 255))   # top of your quilt
    shapes(img, mine, blur=2.5)
    _TB_CACHE["s"] = img
    return img

def _tb_light(img, P, t):
    lv = P.get("lamp", 1.0) * (0.97 + 0.03 * math.sin(t * 5.3) * math.sin(t * 1.7))
    x, y = TB_LIGHT
    shapes(img, lambda d: (d.ellipse((x - 30, y - 30, x + 30, y + 30), fill=(255, 196, 110, 255)), d.ellipse((x - 16, y - 40, x + 40, y + 22), fill=(40, 28, 22, 255))), alpha=lv, blur=1.2)   # crescent
    glow(img, x - 8, y, 18, (255, 200, 120), 1.2 * lv); glow(img, x, y + 60, 160, (255, 150, 70), 0.30 * lv)
    glow(img, 380, 1250, 260, (255, 140, 70), 0.10 * lv, sy=0.5)                                   # pool on the rug
    add_layer(img, lambda d: d.line((474, 1022, 470, 1132), fill=(255, 170, 100), width=5), 0.25 * lv, blur=3)   # rim on her quilt corner
    add_layer(img, lambda d: d.line((250, 1060, 300, 1600), fill=(255, 160, 90), width=6), 0.22 * lv, blur=4)    # rim on your quilt edge
    glow(img, 690, 420, 150, (140, 160, 220), 0.12)                                                # window glow

def _tb_sit(img, P, t):
    """Part 2 (2026-12-18 12:40 UTC): something sits up under her quilt. sit 0..1 = eased rise from the flat bed to a draped
    figure far taller than a kid (its covered head clears the headboard and cuts into the window light), leaning toward you.
    Quilt colour + stitching folds, cold window rim on the head/shoulder, warm night-light rim on the near edge."""
    s = P.get("sit", 0.0)
    if s <= 0.01: return
    e = 1 - (1 - min(1.0, s)) ** 3                                       # ease-out rise with a tiny settle
    e += 0.03 * math.sin(min(1.0, s) * math.pi) * (1 - min(1.0, s))
    br = 0.5 + 0.5 * math.sin(t * 2 * math.pi / 3.2)
    lean = -46 * e - 6 * math.sin(t * 0.6)                               # toward your bed (left)
    top = 1000 - 470 * e - 6 * br                                       # covered head top (y)
    hx = 700 + lean                                                     # head centre x
    def outline(d, c, gg=0):
        # smooth bell: covered head -> sloped shoulders -> quilt pooling on the bed (sampled curve, no straight cut-out edges)
        pts = []
        for i in range(25):
            u = i / 24; y = top + 150 + (1040 - top - 150) * u
            w = 52 + 110 * math.sin(min(1, u * 1.6) * math.pi / 2) ** 1.4 + 60 * u ** 2
            pts.append((hx - w * 1.05 - gg + (lean * 0.6) * (1 - u), y))
        pts += [(2 * hx - x + 2 * (lean * 0.6) * (1 - y_ / 1040), y_) for x, y_ in reversed(pts)]
        d.polygon(pts, fill=c)
        d.ellipse((hx - 74 - gg, top - gg, hx + 74 + gg, top + 172 + gg), fill=c)
    lay = Image.new("L", (CW, CH), 0); outline(ImageDraw.Draw(lay), 255)
    m = cv2.GaussianBlur(np.asarray(lay, np.float32) / 255, (0, 0), 2.5)[..., None] * min(1.0, 2.5 * s)
    # shading: quilt colour lit from the window above-right, falling into shadow toward the bed and the near (left) side
    if "g" not in _TB_CACHE: _TB_CACHE["g"] = np.mgrid[0:CH, 0:CW].astype(np.float32)
    yy, xx = _TB_CACHE["g"]
    shade = np.clip(1.05 - (yy - top) / 900.0 - np.clip(hx - xx, 0, None) / 420.0, 0.35, 1.0)[..., None]
    col = np.array([58, 62, 90], np.float32) / 255.0 * shade
    img[:] = img * (1 - m) + col * m
    # hanging folds (quilt stitching lines falling from the head), darker in the creases
    shapes(img, lambda d: [d.line((hx - 40 + k * 20, top + 150, hx - 150 + k * 75, 1036), fill=(30, 32, 50, 255), width=6) for k in range(5)], alpha=0.55 * e, blur=4)
    # rims: cold window light along the head/right shoulder, warm night-light along the near (left) edge
    add_layer(img, lambda d: d.arc((hx - 74, top, hx + 74, top + 172), 210, 340, fill=(160, 176, 230), width=5), 0.5 * e, blur=3)
    add_layer(img, lambda d: d.arc((hx - 74, top, hx + 74, top + 172), 150, 200, fill=(255, 170, 100), width=4), 0.3 * e, blur=3)
    # contact shadow where it meets the bed
    shapes(img, lambda d: d.ellipse((hx - 230, 1020, hx + 250, 1060), fill=(10, 10, 18, 255)), alpha=0.35 * e, blur=10)
    # a slow breath lifts the shoulders
    glow(img, hx, top + 90, 60, (120, 130, 180), 0.05 * e * br)

def _tb_lump(img, P, t):
    _tb_sit(img, P, t)
    lp = P.get("lump", 0.0)
    if lp <= 0.01: return
    b = lp * (0.6 + 0.4 * math.sin(t * 2 * math.pi / 3.0))
    top = 990 - 70 * b
    shapes(img, lambda d: d.chord((540, top, 880, 2 * 1010 - top), 180, 360, fill=(70, 74, 100, 255)), alpha=min(1, lp), blur=10)   # a long shape under her flat quilt
    add_layer(img, lambda d: d.arc((540, top, 880, 2 * 1010 - top), 200, 320, fill=(150, 160, 210), width=4), 0.30 * lp, blur=4)   # window light on the ridge

def _tb_arms(img, P, t):
    """Your arm (always) + the grey arm from under her bed (reach/grip/sq/pull)."""
    r = P.get("reach", 0.0); g = P.get("grip", 0.0); sqp = P.get("sq", 0.0); pl = P.get("pull", 0.0)
    pl = pl * pl * (3 - 2 * pl)
    # squeeze pulse: three quick squeezes over the first ~1.6 s of a shot, then a steady hold
    pulse = 0.0
    if sqp > 0.01:
        ph = (t * 1.9) % 1.0
        pulse = sqp * max(0.0, math.sin(ph * math.pi)) ** 3
    hx, hy = TB_HAND[0] + 70 * pl + 2 * math.sin(t * 0.8), TB_HAND[1] + 6 * pl
    # your arm: from your quilt edge down into the gap (warm skin, lit by the night-light)
    mine = _pt_tube([((150, 1090), (220, 1110), (300, 1160), (hx - 20, hy - 30), 30, 22)], 40)
    def my(d, c, gg):
        for x, y, rr in mine:
            rr += gg; d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=c)
        d.rounded_rectangle((hx - 34 - gg, hy - 34 - gg, hx + 22 + gg, hy + 16 + gg), 16, fill=c)   # palm
        for i in range(4):
            x0 = hx - 30 + i * 13; d.rounded_rectangle((x0 - gg, hy + 6 - gg, x0 + 11 + gg, hy + 46 + 4 * (i % 3) + gg), 5, fill=c)   # fingers hang down
    add_layer(img, lambda d: my(d, (255, 170, 100), 3), 0.30, blur=3)
    shapes(img, lambda d: my(d, (150, 104, 84, 255), 0), blur=1.0)
    sleeve = mine[:22]                                                                             # flannel pajama sleeve over the upper arm
    shapes(img, lambda d: [d.ellipse((x - rr - 6, y - rr - 6, x + rr + 6, y + rr + 6), fill=(46, 58, 96, 255)) for x, y, rr in sleeve], blur=1.2)
    shapes(img, lambda d: [d.line((x - rr, y - rr - 4, x + rr, y + rr + 4), fill=(28, 34, 60, 255), width=4) for x, y, rr in sleeve[::4]], alpha=0.7, blur=1.2)   # plaid
    sx_, sy_, sr_ = sleeve[-1]
    shapes(img, lambda d: d.ellipse((sx_ - sr_ - 6, sy_ - sr_ - 8, sx_ + sr_ + 8, sy_ + sr_ + 8), fill=(58, 72, 116, 255)), blur=1.5)   # cuff
    add_layer(img, lambda d: d.arc((sx_ - sr_ - 6, sy_ - sr_ - 8, sx_ + sr_ + 8, sy_ + sr_ + 8), 270, 30, fill=(255, 170, 100), width=3), 0.3, blur=2)
    shapes(img, lambda d: [d.ellipse((x - rr * 0.6, y, x + rr * 0.6, y + rr), fill=(90, 60, 52, 255)) for x, y, rr in mine[::3]], alpha=0.5, blur=4)   # underside shade
    ey = P.get("eyes", 0.0)
    def eyes_():
        if ey > 0.01:
            for ox in (-13, 13): glow(img, 722 + ox, 1176, 6, (230, 236, 220), 2.8 * ey)
            glow(img, 722, 1176, 46, (170, 190, 180), 0.07 * ey)
    if r <= 0.01:
        eyes_(); return
    e = 1 - (1 - min(1, r)) ** 3
    # wrist travels from under the bed to your hand
    sx, sy = 560, 1212
    wx = sx + (hx + 30 - sx) * e; wy = sy + (hy + 30 - sy) * e + 8 * math.sin(e * math.pi)
    arm = _pt_tube([((800, 1206), (680, 1208), (580, 1236), (wx + 40, wy + 4), 28, 15)], 60)   # out of the dark, from under the eyes
    # only the part of the arm that is out from under the bed shows over the slot edge (it emerges from the dark)
    cl = 1 - pulse * 0.25
    fing = []
    for i in range(4):
        base = (wx - 6, wy - 10 + i * 9)
        L = 92 + 14 * (1.5 - abs(i - 1.5))
        wrap = g * (0.9 + 0.35 * pulse)
        a0 = math.radians(195 - 8 * i)
        p1 = (base[0] + math.cos(a0) * L * 0.55, base[1] + math.sin(a0) * L * 0.55 - 6)
        a1 = a0 + wrap * 1.5
        p2 = (p1[0] + math.cos(a1) * L * 0.5 * cl, p1[1] + math.sin(a1) * L * 0.5 * cl)
        fing.append([base, p1, p2])
    def draw(d, c, gg):
        for x, y, rr in arm:
            if x < 470 or y > 1170:
                rr += gg; d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=c)
        d.ellipse((wx - 30 - gg, wy - 26 - gg, wx + 24 + gg, wy + 24 + gg), fill=c)
        for pts in fing:
            d.line(pts, fill=c, width=11 + gg, joint="curve")
            x_, y_ = pts[-1]; d.ellipse((x_ - 6, y_ - 6, x_ + 6, y_ + 6), fill=c)
    add_layer(img, lambda d: draw(d, (255, 176, 104), 3), 0.34 * e, blur=3)                         # night-light rim
    shapes(img, lambda d: draw(d, (86, 90, 100, 255), 0), alpha=min(1.0, 3 * e), blur=0.8)
    shapes(img, lambda d: [d.ellipse((x - rr * 0.6, y, x + rr * 0.6, y + rr * 0.9), fill=(34, 36, 44, 255)) for x, y, rr in arm[::2] if y > 1170], alpha=0.5 * e, blur=4)
    shapes(img, lambda d: [d.ellipse((p[1][0] - 5, p[1][1] - 4, p[1][0] + 5, p[1][1] + 4), fill=(150, 156, 168, 255)) for p in fing], alpha=0.5 * e, blur=1.0)   # knuckles
    # the arm's root sinks back into the dark under her bed (no visible end): darken it toward the far wall of the slot
    x0_ = 590; ramp = np.clip((np.arange(x0_, CW, dtype=np.float32) - x0_) / 170.0, 0, 1) ** 1.5
    yy = np.arange(1150, 1240, dtype=np.float32); vy = np.clip((1238 - yy) / 14.0, 0, 1)            # soft bottom edge at the slot lip
    img[1150:1240, x0_:] *= (1 - 0.96 * vy[:, None, None] * ramp[None, :, None])
    eyes_()
    if pulse > 0.05:                                                                               # your fingers press white under the grip
        glow(img, hx - 8, hy + 20, 26, (255, 220, 200), 0.18 * pulse)

def sc_twinbeds(P, t):
    """Your room from your pillow, across the gap to your twin's empty bed. Params: reach, grip, sq, pull, eyes, lump, lamp."""
    img = _tb_static().copy()
    particles(img, t, "snow", 40, (560, 250, 820, 600), seed=70, col=(220, 228, 255), s=0.5)
    img[:250] = _tb_static()[:250]
    _tb_light(img, P, t)
    _tb_lump(img, P, t)
    _tb_arms(img, P, t)
    particles(img, t, "dust", 26, (200, 650, 700, 1300), seed=71, col=(255, 200, 150), s=0.28)
    fog(img, t, 0.02, col=(110, 120, 160), speed=4)
    return img

# 54 Three Zips (2026-12-18 10:40 UTC): inside a dome tent in the snowy back yard, from your sleeping bag. Lantern hung from the
# apex = the one motivated warm source; moonlight outside only shows through the zipper slit and as a shadow on the fabric.
TZ_LANT = (450, 250)          # lantern centre (hangs from the apex loop)
TZ_ZIP_X = 452                # the door zipper runs down the middle of the door panel
TZ_ZIP_Y0, TZ_ZIP_Y1 = 470, 1210
TZ_DAD = (215, 1318)          # Dad's beanie/head in his sleeping bag, lower left
_TZ_CACHE = {}

def _tz_static():
    if "s" in _TZ_CACHE: return _TZ_CACHE["s"]
    img = canvas((40, 24, 14), (22, 14, 10))
    def walls(d):
        d.polygon([(450, 40), (-200, 1330), (CW + 200, 1330)], fill=(92, 58, 30, 255))                 # door panel (orange nylon)
        d.polygon([(450, 40), (-200, 1330), (-200, 0)], fill=(62, 40, 24, 255))                         # left wall, darker
        d.polygon([(450, 40), (CW + 200, 1330), (CW + 200, 0)], fill=(70, 44, 26, 255))                 # right wall
        d.rectangle((0, 1290, CW, CH), fill=(30, 26, 30, 255))                                          # groundsheet
    shapes(img, walls, blur=2)
    # pole sleeves + seams (they converge at the apex: depth)
    shapes(img, lambda d: [d.line((450, 40, x, 1330), fill=(46, 30, 18, 255), width=w) for x, w in ((-200, 16), (CW + 200, 16), (60, 6), (840, 6))], alpha=0.8, blur=2)
    # the door: a D-shaped panel with a darker zip track + the vertical zipper down the middle
    shapes(img, lambda d: d.chord((180, 420, 724, 1980), 180, 360, outline=(54, 34, 20, 255), width=10), blur=1.5)
    shapes(img, lambda d: d.line((TZ_ZIP_X, TZ_ZIP_Y0, TZ_ZIP_X, TZ_ZIP_Y1), fill=(30, 22, 18, 255), width=10), blur=0.8)
    shapes(img, lambda d: [d.line((TZ_ZIP_X - 5, y, TZ_ZIP_X + 5, y), fill=(70, 62, 56, 255), width=2) for y in range(TZ_ZIP_Y0, TZ_ZIP_Y1, 9)], alpha=0.7, blur=0.5)   # teeth
    # fabric wrinkles (ripstop texture)
    rng = np.random.default_rng(54)
    shapes(img, lambda d: [d.line((x, y, x + rng.uniform(-40, 40), y + rng.uniform(60, 140)), fill=(110, 72, 40, 255), width=3) for x, y in zip(rng.uniform(40, 860, 34), rng.uniform(300, 1200, 34))], alpha=0.35, blur=4)
    shapes(img, lambda d: [d.line((0, y, CW, y), fill=(0, 0, 0, 255), width=1) for y in range(0, 1300, 6)], alpha=0.06)     # ripstop grid
    shapes(img, lambda d: [d.line((x, 0, x, 1300), fill=(0, 0, 0, 255), width=1) for x in range(0, CW, 6)], alpha=0.06)
    # gear on the groundsheet: boots, a thermos
    shapes(img, lambda d: (d.rounded_rectangle((640, 1220, 720, 1300), 18, fill=(20, 16, 14, 255)), d.rounded_rectangle((720, 1232, 800, 1304), 18, fill=(22, 18, 16, 255)),
                           d.rounded_rectangle((560, 1150, 600, 1290), 10, fill=(44, 70, 66, 255))), blur=1.2)
    _TZ_CACHE["s"] = img
    return img

def _tz_slit(img, P, t):
    """The zipper slit: open 0..1 runs from the top of the zip down. Night outside (snow, moon blue), eyes, fingers on the flap."""
    op = P.get("open", 0.0); tug = P.get("tug", 0.0)
    # three short tugs: the pull jerks down ~14 px three times per 1.5 s, then rests
    jerk = 0.0
    if tug > 0.01:
        ph = (t % 1.6) / 1.6
        k = int(ph * 3 / 0.75) if ph < 0.75 else -1
        if k >= 0: jerk = tug * 14 * math.sin(((ph * 3 / 0.75) % 1) * math.pi) ** 2
    e = op * op * (3 - 2 * op)
    yb = TZ_ZIP_Y0 + (TZ_ZIP_Y1 - TZ_ZIP_Y0) * e
    if e > 0.01:
        h = yb - TZ_ZIP_Y0
        def slit(d):
            pts = []
            for i in range(21):
                u = i / 20; y = TZ_ZIP_Y0 + h * u
                w = 70 * e * math.sin(math.pi * min(1, u * 1.1)) ** 0.7 * (1 + 0.06 * math.sin(t * 1.3 + u * 5))
                pts.append((TZ_ZIP_X - w, y))
            pts += [(2 * TZ_ZIP_X - x, y) for x, y in reversed(pts)]
            d.polygon(pts, fill=255)
        lay = Image.new("L", (CW, CH), 0); slit(ImageDraw.Draw(lay))
        m = cv2.GaussianBlur(np.asarray(lay, np.float32) / 255, (0, 0), 2)[..., None]
        night = canvas((8, 12, 28), (20, 26, 44))
        particles(night, t, "snow", 50, (300, TZ_ZIP_Y0, 600, int(yb) + 10), seed=55, col=(210, 220, 255), s=0.6)
        glow(night, TZ_ZIP_X + 30, TZ_ZIP_Y0 + 80, 120, (120, 150, 220), 0.25)
        ey = P.get("eyes", 0.0)
        if ey > 0.01:
            for ox in (-14, 14): glow(night, TZ_ZIP_X + ox, 712, 6, (230, 238, 222), 3.0 * ey)
        img[:] = img * (1 - m) + night * m
        # flap edges catch the lantern (rim light) + curl
        add_layer(img, lambda d: [d.line((TZ_ZIP_X - 70 * e * math.sin(math.pi * min(1, (i / 20) * 1.1)) ** 0.7 * s_, TZ_ZIP_Y0 + h * i / 20,
                                          TZ_ZIP_X - 70 * e * math.sin(math.pi * min(1, ((i + 1) / 20) * 1.1)) ** 0.7 * s_, TZ_ZIP_Y0 + h * (i + 1) / 20), fill=(255, 170, 90), width=4)
                                  for i in range(20) for s_ in (1, -1)], 0.35, blur=2)
    # zipper pull: a little metal tab at the bottom of the open part (glints in the lantern)
    py = yb + jerk
    shapes(img, lambda d: (d.rounded_rectangle((TZ_ZIP_X - 9, py - 4, TZ_ZIP_X + 9, py + 16), 4, fill=(150, 146, 140, 255)),
                           d.rounded_rectangle((TZ_ZIP_X - 6, py + 14, TZ_ZIP_X + 6, py + 44), 4, fill=(120, 116, 112, 255))), blur=0.6)
    glow(img, TZ_ZIP_X - 3, py + 4, 5, (255, 220, 170), 0.9 + 0.4 * math.sin(t * 7))
    # fingers: long grey fingers come through the slit and curl round the left flap
    f = P.get("fingers", 0.0)
    if f > 0.01 and e > 0.05:
        fe = 1 - (1 - min(1, f)) ** 3
        u_ = (780 - TZ_ZIP_Y0) / max(1, yb - TZ_ZIP_Y0)
        wf = 70 * e * math.sin(math.pi * min(1, u_ * 1.1)) ** 0.7            # flap half-width where the hand comes through
        edge = TZ_ZIP_X - wf
        tubes = []
        for i in range(4):
            y0 = 742 + i * 30 + 4 * math.sin(t * 0.9 + i)
            L = (230 + 50 * (1.5 - abs(i - 1.5))) * fe                         # middle fingers longest, all far too long
            reach = edge - 18 - (L - 90) * 0.45
            p0 = (TZ_ZIP_X + 22, y0 + 6); p1 = (TZ_ZIP_X - 10, y0 - 8); p2 = (reach + 20, y0 - 14 + i * 2)
            p3 = (reach, y0 + 12)
            curl = (reach + 10 + 14 * fe, y0 + 34 + 10 * fe)                    # tips hook back round the flap
            tubes.append(_pt_tube([(p0, p1, p2, p3, 12, 9), (p3, (p3[0] - 8, p3[1] + 12), (curl[0] - 10, curl[1]), curl, 9, 5)], 24))
        def fing(d, c, gg):
            d.ellipse((TZ_ZIP_X - 6 - gg, 728 - gg, TZ_ZIP_X + 40 + gg, 870 + gg), fill=c)        # the back of the hand, in the slit
            for tb in tubes:
                for x, y, rr in tb:
                    rr += gg; d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=c)
        add_layer(img, lambda d: fing(d, (255, 176, 104), 3), 0.30 * fe, blur=3)
        shapes(img, lambda d: fing(d, (92, 96, 106, 255), 0), alpha=min(1, 3 * fe), blur=0.8)
        shapes(img, lambda d: [d.ellipse((x - 4, y - 3, x + 4, y + 3), fill=(150, 156, 170, 255)) for tb in tubes for x, y, rr in (tb[14], tb[30])], alpha=0.55 * fe, blur=0.8)   # knuckles
        shapes(img, lambda d: [d.ellipse((x - rr * 0.7, y, x + rr * 0.7, y + rr), fill=(40, 42, 50, 255)) for tb in tubes for x, y, rr in tb[::3]], alpha=0.45 * fe, blur=2.5)   # underside shade
    return yb

def _tz_shadow(img, P, t):
    """Moonlight throws a tall thin figure's shadow onto the right wall from outside: taller than the tent."""
    s = P.get("shadow", 0.0)
    if s <= 0.01: return
    e = s * s * (3 - 2 * s); sw = 6 * math.sin(t * 0.7)
    def fig(d):
        d.ellipse((640 + sw, 120, 720 + sw, 240), fill=255)                                # head (cut off by the apex = taller than the tent)
        d.polygon([(660 + sw, 230), (700 + sw, 230), (730, 700), (760, 1300), (610, 1300), (640, 700)], fill=255)   # long body
        d.line((650 + sw, 300, 560, 760, 540, 980), fill=255, width=22, joint="curve")    # long arm reaching toward the door
    lay = Image.new("L", (CW, CH), 0); fig(ImageDraw.Draw(lay))
    m = cv2.GaussianBlur(np.asarray(lay, np.float32) / 255, (0, 0), 9)[..., None]
    img *= 1 - 0.74 * e * m   # 2026-12-19: 0.62 -> 0.74, the shadow read faint at phone size in P3

def _tz_dad(img, P, t):
    """Dad asleep in his sleeping bag (lower left): beanie, beard line, the bag rising with slow snores. Your bag edge lower right."""
    br = 0.5 + 0.5 * math.sin(t * 2 * math.pi / 3.4)
    x, y = TZ_DAD
    def bag(d):
        d.chord((-160, y - 40 - 16 * br, 520, y + 420), 180, 360, fill=(36, 54, 40, 255))                 # bag (green), rises
        d.rectangle((-160, y + 180, 520, CH), fill=(36, 54, 40, 255))
    shapes(img, bag, blur=2)
    shapes(img, lambda d: [d.arc((-160 + k * 30, y - 30 - 16 * br + k * 8, 520 - k * 30, y + 420), 200, 330, fill=(26, 40, 30, 255), width=4) for k in range(1, 6)], alpha=0.6, blur=2)   # quilting
    shapes(img, lambda d: (d.ellipse((x - 80, y - 78, x + 80, y + 70), fill=(150, 108, 84, 255)),                  # face (turned up, eyes shut)
                           d.chord((x - 88, y - 120, x + 88, y + 30), 180, 360, fill=(140, 30, 30, 255)),           # red beanie
                           d.rectangle((x - 90, y - 50, x + 90, y - 28), fill=(170, 40, 40, 255)),
                           d.chord((x - 70, y - 10, x + 70, y + 90), 0, 180, fill=(70, 46, 34, 255))), blur=1.2)    # beard
    de = P.get("dadeyes", 0.0); de = de * de * (3 - 2 * de)
    if de < 0.99:
        shapes(img, lambda d: [d.arc((x + ox - 18, y - 22, x + ox + 18, y - 2), 20, 160, fill=(50, 30, 24, 255), width=4) for ox in (-30, 30)], alpha=1 - de, blur=0.8)   # shut eyes
    if de > 0.01:   # Part 2: the eyes open, wide and pale as the snow, pinprick pupils fixed on you (lower right)
        shapes(img, lambda d: [d.ellipse((x + ox - 17, y - 28 + 6 * (1 - de), x + ox + 17, y - 28 + 6 * (1 - de) + 16 * de), fill=(226, 232, 236, 255)) for ox in (-30, 30)], alpha=de, blur=0.8)
        shapes(img, lambda d: [d.ellipse((x + ox + 5, y - 22, x + ox + 9, y - 18), fill=(10, 8, 8, 255)) for ox in (-30, 30)], alpha=de, blur=0.5)
        for ox in (-30, 30): glow(img, x + ox, y - 20, 14, (220, 235, 255), 0.9 * de)
    aw = P.get("dadawake", 0.0); aw = aw * aw * (3 - 2 * aw)
    if aw > 0.01 and de < 0.01:   # Part 4: the REAL Dad awake - normal eyes (white + brown iris) that look at you (+1) or at the wall (-1)
        lk = P.get("dadlook", 1.0); lk = lk if not isinstance(lk, (int, float)) else max(-1.0, min(1.0, lk))
        shapes(img, lambda d: [d.arc((x + ox - 18, y - 22, x + ox + 18, y - 2), 20, 160, fill=(150, 108, 84, 255), width=6) for ox in (-30, 30)], alpha=aw, blur=0.8)  # hide shut lids
        shapes(img, lambda d: [d.ellipse((x + ox - 15, y - 26, x + ox + 15, y - 10), fill=(214, 206, 196, 255)) for ox in (-30, 30)], alpha=aw, blur=0.8)
        shapes(img, lambda d: [d.ellipse((x + ox - 6 + 8 * lk, y - 25 - 3 * (lk < 0), x + ox + 6 + 8 * lk, y - 11 - 3 * (lk < 0)), fill=(60, 36, 22, 255)) for ox in (-30, 30)], alpha=aw, blur=0.6)
        shapes(img, lambda d: [d.line((x + ox - 18, y - 30 - 4 * (lk < 0), x + ox + 16, y - 33), fill=(60, 36, 26, 255), width=5) for ox in (-30, 30)], alpha=aw, blur=0.8)  # worried brows
    sh = P.get("shh", 0.0); sh = sh * sh * (3 - 2 * sh)
    if sh > 0.01:   # finger to his lips: a gloved hand rises from the bag edge (ease-in-out), index finger up across the mouth
        hy = y + 260 - 210 * sh
        shapes(img, lambda d: (d.rounded_rectangle((x - 34, hy, x + 34, hy + 120), 22, fill=(70, 60, 54, 255)),
                               d.rounded_rectangle((x - 9, hy - 70, x + 9, hy + 10), 9, fill=(78, 66, 58, 255))), alpha=min(1, sh * 5), blur=1.2)
        glow(img, x + 30, hy - 30, 30, (255, 170, 90), 0.18 * sh)   # lantern rim on the finger
    snore = 1 - P.get("still", 0.0)   # still=1: the snoring has stopped (mouth shut, no breath)
    shapes(img, lambda d: d.ellipse((x - 12, y + 26, x + 12, y + 30 + 8 * br * snore), fill=(40, 22, 18, 255)), blur=1)   # open snoring mouth
    if br > 0.7 and snore > 0.5:   # breath vapour in the cold
        glow(img, x + 40, y - 10 - 40 * (br - 0.7) * 3, 26, (220, 220, 230), 0.10)
    add_layer(img, lambda d: d.arc((x - 80, y - 120, x + 80, y + 70), 300, 60, fill=(255, 180, 110), width=4), 0.35, blur=3)   # lantern rim
    _tz_bagzip(img, P, t)
    shapes(img, lambda d: d.polygon([(620, CH), (CW + 20, 1380), (CW + 20, CH)], fill=(46, 40, 70, 255)), blur=3)   # your bag edge (foreground)

TZ_SEAM = ((500, 1430), (70, 1500))   # Dad's bag zipper seam, from his shoulder (right) down toward his feet (left)

def _tz_bagzip(img, P, t):
    """Part 2: Dad's sleeping bag unzips FROM THE INSIDE (bag 0..1 = seam opens right->left, a black gap with a zipper pull that
    glints) and long grey fingers push out of the gap and spread over the bag (bagfingers 0..1, ease-out)."""
    b = P.get("bag", 0.0)
    if b <= 0.01: return
    e = b * b * (3 - 2 * b)
    (x0, y0), (x1, y1) = TZ_SEAM
    xe = x0 + (x1 - x0) * e; ye = y0 + (y1 - y0) * e
    def gap(d):
        up, lo = [], []
        for i in range(17):
            u = i / 16; px = x0 + (xe - x0) * u; py = y0 + (ye - y0) * u
            w = (6 + 38 * math.sin(math.pi * u) ** 0.8 * (1 + 0.08 * math.sin(t * 1.4 + u * 6))) * min(1, e * 2.5)
            up.append((px, py - w)); lo.append((px, py + w * 0.6))
        d.polygon(up + lo[::-1], fill=(6, 4, 6, 255))
    shapes(img, gap, blur=1.5)
    add_layer(img, lambda d: d.line((x0, y0 - 6, xe, ye - 6), fill=(255, 176, 104), width=3), 0.35, blur=2)   # lantern catches the upper lip of the seam
    shapes(img, lambda d: (d.rounded_rectangle((xe - 8, ye - 10, xe + 8, ye + 8), 4, fill=(150, 146, 140, 255)),
                           d.rounded_rectangle((xe - 5, ye + 6, xe + 5, ye + 32), 4, fill=(120, 116, 112, 255))), blur=0.6)   # the pull
    glow(img, xe - 2, ye - 2, 5, (255, 220, 170), 0.8 + 0.4 * math.sin(t * 7))
    f = P.get("bagfingers", 0.0)
    if f <= 0.01: return
    fe = 1 - (1 - min(1, f)) ** 3
    cx = x0 + (x1 - x0) * 0.32; cy = y0 + (y1 - y0) * 0.32           # the hand comes out a third of the way along the seam
    tubes = []
    for i in range(4):
        ang = math.radians(-168 + i * 22) ; L = (250 + 70 * (1.5 - abs(i - 1.5))) * fe
        wob = 3 * math.sin(t * 1.1 + i * 1.7)
        p0 = (cx + (i - 1.5) * 16, cy)
        p3 = (p0[0] + L * math.cos(ang) + wob, p0[1] + L * math.sin(ang) * 0.55 + 40 * fe)
        p1 = (p0[0] + (p3[0] - p0[0]) * 0.3, p0[1] - 40 * fe); p2 = (p0[0] + (p3[0] - p0[0]) * 0.7, p3[1] - 30 * fe)
        tip = (p3[0] - 10 * math.cos(ang), p3[1] + 16 * fe)            # tips curl down onto the bag
        tubes.append(_pt_tube([(p0, p1, p2, p3, 14, 9), (p3, (p3[0], p3[1] + 6), (tip[0], tip[1] - 4), tip, 9, 5)], 22))
    def fing(d, c, gg):
        for tb in tubes:
            for x, y, rr in tb:
                rr += gg; d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=c)
    add_layer(img, lambda d: fing(d, (255, 176, 104), 3), 0.28 * fe, blur=3)                     # lantern rim on the fingers
    shapes(img, lambda d: fing(d, (128, 132, 146, 255), 0), alpha=min(1, 3 * fe), blur=0.8)
    shapes(img, lambda d: [d.ellipse((x - 4, y - 3, x + 4, y + 3), fill=(150, 156, 170, 255)) for tb in tubes for x, y, rr in (tb[11], tb[26])], alpha=0.55 * fe, blur=0.8)   # knuckles
    shapes(img, lambda d: [d.ellipse((x - rr * 0.7, y, x + rr * 0.7, y + rr), fill=(40, 42, 50, 255)) for tb in tubes for x, y, rr in tb], alpha=0.22 * fe, blur=4)

def sc_tent(P, t):
    """Inside a dome tent in the snowy back yard, from your sleeping bag. Params: open, tug, eyes, fingers, shadow, lamp, sway."""
    img = _tz_static().copy()
    sway = P.get("sway", 1.0)
    lx = TZ_LANT[0] + 10 * sway * math.sin(t * 1.2); ly = TZ_LANT[1]
    lv = P.get("lamp", 1.0) * (0.96 + 0.04 * math.sin(t * 6.1) * math.sin(t * 2.3))
    # lantern light: warm pool on the door panel that moves with the sway (light lands on the fabric, not the air)
    glow(img, lx, ly + 260, 380, (255, 150, 70), 0.34 * lv)
    glow(img, lx, ly + 700, 520, (255, 130, 60), 0.12 * lv, sy=0.7)
    _tz_shadow(img, P, t)
    _tz_slit(img, P, t)
    # the lantern itself: loop, wire bail, glass globe, flame
    shapes(img, lambda d: (d.line((450, 40, lx, ly - 60), fill=(30, 24, 20, 255), width=3), d.arc((lx - 30, ly - 80, lx + 30, ly - 20), 180, 360, fill=(40, 34, 30, 255), width=4),
                           d.rectangle((lx - 32, ly - 48, lx + 32, ly - 36), fill=(46, 40, 34, 255)), d.rectangle((lx - 32, ly + 40, lx + 32, ly + 54), fill=(46, 40, 34, 255))), blur=0.8)
    shapes(img, lambda d: d.ellipse((lx - 28, ly - 40, lx + 28, ly + 44), fill=(255, 200, 120, 255)), alpha=0.55 * lv, blur=2)
    glow(img, lx, ly + 4, 12, (255, 236, 180), 1.6 * lv); glow(img, lx, ly, 60, (255, 170, 80), 0.5 * lv)
    _tz_dad(img, P, t)
    particles(img, t, "dust", 30, (100, 300, 800, 1200), seed=56, col=(255, 200, 150), s=0.25)   # dust/frost motes in the lamp
    fog(img, t, 0.015, col=(120, 110, 140), speed=3)
    # vignette into the tent corners
    if "v" not in _TZ_CACHE:
        yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)
        _TZ_CACHE["v"] = np.clip(1 - (((xx - 450) / 700) ** 2 + ((yy - 760) / 1000) ** 2), 0.35, 1)[..., None]
    img *= _TZ_CACHE["v"]
    return img


# 55 One More Log (2026-12-18 11:40 UTC): Grandpa's log cabin at night, from the couch you sleep on by the woodstove. The one
# motivated source is the fire behind the stove's door (warm, flickering on an irregular clock); the only cool light is the
# snowy window up right. Grandpa's rocking chair sits empty on the left with his red cap on it (he's in Florida). The thing kneels
# on the right of the stove: even kneeling its head is level with the stovepipe collar; one long grey arm holds a log IN the flames.
WS_STOVE = (300, 820, 600, 1190)     # stove body box
WS_DOOR = (338, 900, 562, 1100)      # firebox door (hinged on the left edge)
WS_FIRE = (450, 1010)                # fire centre inside the box
_WS_CACHE = {}

def _ws_flick(t):
    """Irregular fire clock (three incommensurate sines) in ~0.75..1.15."""
    return 0.95 + 0.08 * math.sin(t * 7.3) + 0.06 * math.sin(t * 13.1 + 1.7) + 0.05 * math.sin(t * 2.9 + 0.4)

def _ws_static():
    if "s" in _WS_CACHE: return _WS_CACHE["s"]
    img = canvas((26, 16, 10), (16, 10, 8))
    rng = np.random.default_rng(55)
    # log wall: stacked round logs with dark chinking between them (texture + horizontal lines that read as a cabin)
    def logs(d):
        for i, y in enumerate(range(0, 1180, 74)):
            c = 58 + int(rng.integers(-8, 8)); d.rounded_rectangle((-40, y + 6, CW + 40, y + 70), 30, fill=(c, int(c * 0.66), int(c * 0.42), 255))
            for k in range(3):   # knots
                kx = rng.uniform(0, CW); d.ellipse((kx - 10, y + 30, kx + 10, y + 44), fill=(c - 18, int((c - 18) * 0.66), int((c - 18) * 0.42), 255))
    shapes(img, logs, blur=2)
    shapes(img, lambda d: [d.line((-40, y + 38, CW + 40, y + 38), fill=(80, 54, 34, 255), width=3) for y in range(0, 1180, 74)], alpha=0.35, blur=3)   # log highlights
    # window up right: snow + moon blue, cross frame
    win = (640, 250, 850, 520)
    shapes(img, lambda d: d.rectangle(win, fill=(26, 36, 62, 255)), blur=1)
    glow(img, 760, 330, 90, (110, 140, 210), 0.30)
    shapes(img, lambda d: d.polygon([(640, 470), (700, 440), (780, 455), (850, 430), (850, 520), (640, 520)], fill=(150, 165, 200, 255)), alpha=0.7, blur=2)   # drift on the sill outside
    shapes(img, lambda d: (d.rectangle((win[0] - 14, win[1] - 14, win[2] + 14, win[3] + 14), outline=(40, 26, 16, 255), width=16),
                           d.line((745, 250, 745, 520), fill=(40, 26, 16, 255), width=10), d.line((640, 385, 850, 385), fill=(40, 26, 16, 255), width=10)), blur=1)
    # floor: wide planks receding
    shapes(img, lambda d: d.rectangle((0, 1180, CW, CH), fill=(44, 28, 18, 255)), blur=1)
    shapes(img, lambda d: [d.line((450 + (x - 450) * 0.35, 1180, x, CH), fill=(26, 16, 10, 255), width=3) for x in range(-600, 1600, 150)], alpha=0.7, blur=1.5)
    # hearth pad (stone) under the stove
    shapes(img, lambda d: d.polygon([(230, 1170), (670, 1170), (720, 1260), (180, 1260)], fill=(56, 52, 50, 255)), blur=1.5)
    # stovepipe up to the ceiling, collar ring
    shapes(img, lambda d: (d.rectangle((420, 0, 480, 830), fill=(20, 18, 18, 255)), d.rectangle((410, 700, 490, 724), fill=(30, 28, 28, 255))), blur=1)
    # stove body: cast iron box, top plate, legs
    x0, y0, x1, y1 = WS_STOVE
    shapes(img, lambda d: (d.rounded_rectangle((x0, y0, x1, y1), 14, fill=(22, 20, 20, 255)), d.rectangle((x0 - 18, y0 - 22, x1 + 18, y0 + 6), fill=(28, 26, 26, 255)),
                           d.rectangle((x0 + 14, y1 - 4, x0 + 44, y1 + 50), fill=(18, 16, 16, 255)), d.rectangle((x1 - 44, y1 - 4, x1 - 14, y1 + 50), fill=(18, 16, 16, 255))), blur=1)
    # wood box with split logs, right of the hearth
    shapes(img, lambda d: d.rectangle((640, 1090, 800, 1230), fill=(48, 30, 18, 255)), blur=1.2)
    shapes(img, lambda d: [d.ellipse((650 + i * 36, 1060 + (i % 2) * 14, 700 + i * 36, 1110 + (i % 2) * 14), fill=(110, 80, 50, 255)) for i in range(4)], blur=1.2)
    shapes(img, lambda d: [d.ellipse((664 + i * 36, 1074 + (i % 2) * 14, 686 + i * 36, 1096 + (i % 2) * 14), outline=(80, 56, 34, 255), width=3) for i in range(4)], blur=0.8)   # rings
    # Grandpa's empty rocking chair (left) with his red cap on the seat
    def chair(d):
        c = (34, 22, 14, 255)
        d.line((60, 760, 90, 1120), fill=c, width=14); d.line((200, 760, 210, 1120), fill=c, width=14)       # back posts
        for y in range(800, 980, 45): d.line((70, y, 205, y), fill=c, width=8)                               # slats
        d.rectangle((60, 1000, 250, 1030), fill=c)                                                           # seat
        d.line((240, 1030, 240, 1150), fill=c, width=12); d.line((80, 1030, 90, 1150), fill=c, width=12)     # legs
        d.arc((10, 1060, 300, 1200), 20, 160, fill=c, width=12)                                              # rocker
    shapes(img, chair, blur=1.2)
    shapes(img, lambda d: (d.chord((120, 960, 200, 1020), 180, 360, fill=(150, 34, 30, 255)), d.rectangle((110, 1000, 230, 1010), fill=(130, 30, 26, 255))), blur=1)   # red cap
    _WS_CACHE["s"] = img
    return img

def _ws_door_fire(img, P, t):
    """Firebox: flames + embers behind the door; the door swings open on its left hinge (door 0..1)."""
    dv = P.get("door", 0.0); fv = P.get("fire", 1.0) * _ws_flick(t)
    x0, y0, x1, y1 = WS_DOOR
    # firebox interior
    shapes(img, lambda d: d.rectangle(WS_DOOR, fill=(36, 12, 6, 255)), blur=1)
    fx, fy = WS_FIRE
    glow(img, fx, fy + 40, 90, (255, 120, 40), 0.9 * fv, sy=0.6)
    for i in range(6):   # tongues of flame: each its own phase, rising and thinning
        ph = (t * (1.1 + 0.17 * i) + i * 0.37) % 1
        cx = x0 + 34 + i * 32 + 8 * math.sin(t * 3 + i); h = (60 + 30 * math.sin(t * 2.3 + i * 1.3)) * fv
        glow(img, cx, fy + 50 - h * (0.4 + 0.6 * ph), 16 * (1 - 0.5 * ph), (255, 170, 70), 1.2 * (1 - ph) * fv, sy=1.8)
    glow(img, fx, fy + 70, 60, (255, 210, 120), 0.6 * fv, sy=0.4)          # white-hot ember bed
    # the door: open = the leaf narrows toward the hinge (perspective swing) and darkens; closed = glass window with fire behind
    e = dv * dv * (3 - 2 * dv)
    w = (x1 - x0) * (1 - 0.86 * e)
    def leaf(d):
        d.polygon([(x0, y0), (x0 + w, y0 - 26 * e), (x0 + w, y1 + 26 * e), (x0, y1)], fill=(24, 22, 22, 255))
    shapes(img, leaf, blur=0.8)
    if e < 0.95:   # glass in the leaf shows the fire dimly
        gx0, gx1 = x0 + w * 0.15, x0 + w * 0.85
        shapes(img, lambda d: d.polygon([(gx0, y0 + 30), (gx1, y0 + 30 - 20 * e), (gx1, y1 - 30 + 20 * e), (gx0, y1 - 30)], fill=(150, 60, 20, 255)), alpha=0.45 * (1 - e) * min(1, fv), blur=3)
    shapes(img, lambda d: d.ellipse((x0 + w - 22, (y0 + y1) / 2 - 8, x0 + w - 6, (y0 + y1) / 2 + 8), fill=(120, 110, 100, 255)), blur=0.6)   # handle
    # firelight on the room (the key): warm pool on the floor + hearth, spill on the wall; bigger when the door is open
    k = (0.55 + 0.6 * e) * fv
    glow(img, fx, 1230, 360, (255, 120, 50), 0.30 * k, sy=0.35)
    glow(img, fx, 980, 420, (255, 110, 40), 0.12 * k)
    add_layer(img, lambda d: (d.line((WS_STOVE[0] - 18, WS_STOVE[1] - 20, WS_STOVE[2] + 18, WS_STOVE[1] - 20), fill=(255, 140, 60), width=3),
                              d.line((WS_STOVE[2], WS_STOVE[1], WS_STOVE[2], WS_STOVE[3]), fill=(255, 120, 50), width=3)), 0.25 * k, blur=2)   # rim on the iron
    return k

def _ws_thing(img, P, t, k):
    """It kneels right of the stove, back half to us: one continuous silhouette (bezier discs), fire rim on its edge, a long arm
    bent into the firebox holding a log in the flames (arm 0..1), head turning toward the couch (turn 0..1 -> eyes)."""
    th = P.get("thing", 0.0)
    if th <= 0.01: return
    e = 1 - (1 - min(1, th)) ** 3; br = 5 * math.sin(t * 1.3); arm = P.get("arm", 0.0); turn = P.get("turn", 0.0)
    ea = arm * arm * (3 - 2 * arm)
    hip = (735, 1130); sh = (705 + br * 0.3, 640 + br); head = (650 - 40 * turn, 520 + br)
    # long curved back with a hump at the shoulder blades (taller than the stovepipe collar even kneeling)
    body = _pt_tube([(hip, (800, 960), (790, 720), sh, 50, 40), (sh, (690, 600), (670, 560), head, 34, 28)], 40)
    # arm: shoulder -> elbow (out right, then folds) -> hand inside the firebox
    hand = (520 + 60 * (1 - ea), 990 + 30 * (1 - ea))
    elbow = (640, 860)
    armt = _pt_tube([(sh, (640, 700), (650, 800), elbow, 22, 18), (elbow, (610, 930), (580, 990), hand, 18, 14)], 40)
    # kneeling: thigh forward-down to the knee on the hearth, shin folded back under to the heel (bony, too long)
    knee = _pt_tube([(hip, (700, 1170), (660, 1200), (630, 1212), 44, 24), ((630, 1212), (680, 1236), (760, 1232), (830, 1220), 22, 14)], 24)
    def fig(d, c, g):
        for tb in (body, armt, knee):
            for x, y, r in tb: d.ellipse((x - r - g, y - r - g, x + r + g, y + r + g), fill=c)
        d.ellipse((head[0] - 44 - g, head[1] - 62 - g, head[0] + 44 + g, head[1] + 62 + g), fill=c)   # long head
        for i in range(4):   # long fingers wrapped round the log
            fx0, fy0 = hand; d.line((fx0, fy0, fx0 - 40 - 6 * i, fy0 + 10 + 12 * i), fill=c, width=8 + 2 * g)
    # its firelight SHADOW on the log wall (2026-12-18 15:40 UTC): the fire is low and close, so the shadow towers up the wall
    # behind it toward the ceiling, ~1.55x its size, its edge breathing with the flame clock (the classic "the shadow is bigger than the thing" beat).
    ws = P.get("wshadow", 1.0) * e
    if ws > 0.01:
        lay = Image.new("L", (CW, CH), 0); fig(ImageDraw.Draw(lay), 255, 0)
        fx, fy = 690, WS_FIRE[1] + 40                                              # projection centre: low, just left of its hip
        s = 1.55 * (0.98 + 0.04 * (_ws_flick(t) - 0.95) / 0.1)                    # flicker -> the shadow swells and shrinks
        M = np.float32([[s, 0, fx * (1 - s)], [0, s, fy * (1 - s)]])
        m = cv2.warpAffine(np.asarray(lay, np.float32) / 255, M, (CW, CH))
        m = cv2.GaussianBlur(m, (0, 0), 9)
        wall = np.zeros((CH, CW), np.float32); wall[:1180] = 1
        wall[:, :500] = 0.0                                                        # only on the wall right of the stovepipe
        wall[236:534, 626:864] = 0.25                                              # the window glass mostly keeps its moonlight
        wall = cv2.GaussianBlur(wall, (0, 0), 25)
        img *= (1 - 0.72 * ws * min(1.0, k) * m * wall)[..., None]
    add_layer(img, lambda d: fig(d, (255, 140, 60), 4), 0.45 * e * min(1.2, k), blur=4)                     # fire rim (halo first)
    shapes(img, lambda d: fig(d, (14, 12, 14, 255), 0), alpha=min(1, 2.5 * e), blur=1)                      # dark body
    shapes(img, lambda d: [d.ellipse((x - r * 0.45, y - r * 0.45 - 4, x + r * 0.45, y + r * 0.45 - 4), fill=(74, 76, 86, 255)) for x, y, r in armt[40:80]], alpha=0.6 * e, blur=3)   # grey forearm lit by the fire (continuous)
    # the log in its hand, sitting IN the flames (not burning the hand = the impossible thing), flames licking up round it
    if P.get("log", 1.0) > 0.5:
        lx, ly = hand[0] - 40, hand[1] + 20
        shapes(img, lambda d: (d.rounded_rectangle((lx - 70, ly - 18, lx + 40, ly + 18), 16, fill=(70, 46, 28, 255)), d.ellipse((lx + 24, ly - 18, lx + 56, ly + 18), fill=(130, 96, 60, 255))), alpha=e, blur=1)
        for i in range(3):
            glow(img, lx - 40 + i * 30, ly - 30 - 14 * math.sin(t * 5 + i), 12, (255, 180, 80), 0.9 * e * _ws_flick(t + i), sy=1.8)
    if turn > 0.05:   # eyes: pale, on the near side of the long head, open as it turns
        for ox in (-16, 14):
            glow(img, head[0] + ox - 20 * turn, head[1] - 10, 6, (240, 236, 210), 2.6 * turn * e)

def sc_woodstove(P, t):
    """Grandpa's cabin at night, from the couch by the woodstove. Params: door, fire, thing, arm, log, turn, cap."""
    img = _ws_static().copy()
    k = _ws_door_fire(img, P, t)
    _ws_thing(img, P, t, k)
    particles(img, t, "dust", 40, (250, 600, 750, 1150), seed=57, col=(255, 170, 90), s=0.35)    # sparks/embers in the warm air
    particles(img, t, "snow", 24, (640, 250, 850, 520), seed=58, col=(210, 220, 255), s=0.5)
    fog(img, t, 0.02, col=(150, 100, 70), speed=4)                                               # wood smoke haze
    # foreground: couch arm + your quilt edge bottom left (depth layer, firelight rim)
    shapes(img, lambda d: (d.rounded_rectangle((-80, 1330, 330, CH + 60), 60, fill=(40, 26, 30, 255)), d.polygon([(-20, 1420), (520, 1500), (560, CH), (-20, CH)], fill=(60, 34, 30, 255))), blur=3)
    add_layer(img, lambda d: d.arc((-80, 1330, 330, 1700), 200, 320, fill=(255, 140, 60), width=5), 0.3 * k, blur=3)
    if "v" not in _WS_CACHE:
        yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)
        _WS_CACHE["v"] = np.clip(1 - (((xx - 470) / 760) ** 2 + ((yy - 980) / 1050) ** 2), 0.3, 1)[..., None]
    img *= _WS_CACHE["v"]
    return img


# 56 Password (2026-12-18 13:40 UTC): inside the Christmas-break blanket fort in the living room, from your pillow. The one
# motivated source is the string of warm fairy lights pinned along the top of the fort (they sag between the chair backs); the
# only cool light is the baby monitor's green LEDs (your sister is upstairs with the flu). The far wall is a plaid blanket. Things
# outside the fort show only as RELIEF in that blanket: two knuckle dents (tap) and a face pushing in from outside (press), far
# too long to be hers, lit from above by the fairy lights so the fabric over the brow/nose/cheeks catches the light.
FT_TAP = (0.30, 0.62)         # shot-clock tap times (= sfx fort_tap)
FT_FACE = (470, 800)          # centre of the face pressing in (forehead ~540, chin ~1070: far too long; low enough to clear the hook card)
FT_WALL = (60, 230, 840, 1240)  # far blanket wall box
_FT_CACHE = {}

def _ft_bulbs():
    """Fairy-light bulb positions: a sagging catenary across the top edge + one down each side post."""
    if "b" in _FT_CACHE: return _FT_CACHE["b"]
    pts = []
    for i in range(23):
        u = i / 22; x = 40 + 820 * u; y = 210 + 70 * math.sin(math.pi * ((u * 2) % 1)) + 6 * math.sin(i * 1.7)   # two swags
        pts.append((x, y))
    for i in range(7):
        pts.append((40 + 6 * math.sin(i), 260 + i * 140)); pts.append((860 - 6 * math.sin(i), 260 + i * 140))
    cols = [(255, 190, 110), (255, 120, 90), (255, 210, 140), (140, 220, 150), (255, 170, 80)]
    out = [(x, y, cols[i % len(cols)], math.hypot(x - FT_FACE[0], (y - 210) * 1.5)) for i, (x, y) in enumerate(pts)]
    _FT_CACHE["b"] = out
    return out

def _ft_static():
    if "s" in _FT_CACHE: return _FT_CACHE["s"]
    img = canvas((20, 12, 12), (14, 9, 10))
    x0, y0, x1, y1 = FT_WALL
    # far wall: plaid blanket (red/green/cream) that sags between two chair backs; the pattern bends with the drape
    lay = np.zeros((CH, CW, 3), np.float32)
    yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)
    sag = 40 * np.sin(np.pi * np.clip((xx - x0) / (x1 - x0), 0, 1))
    v = (yy - sag)
    base = np.array([0.36, 0.10, 0.09], np.float32)
    stripe_h = ((np.floor(v / 46) % 4) == 1)[..., None]; stripe_v = ((np.floor(xx / 52) % 4) == 2)[..., None]
    thin_h = ((v % 92) < 5)[..., None]; thin_v = ((xx % 104) < 5)[..., None]
    lay[:] = base
    lay = np.where(stripe_h, lay * 0.55 + np.array([0.06, 0.16, 0.09], np.float32) * 0.45, lay)
    lay = np.where(stripe_v, lay * 0.6 + np.array([0.06, 0.16, 0.09], np.float32) * 0.4, lay)
    lay = np.where(thin_h | thin_v, lay * 0.6 + np.array([0.55, 0.48, 0.36], np.float32) * 0.4, lay)
    # drape folds: soft vertical light/dark bands that converge toward the pin points at the top
    folds = 0.82 + 0.18 * np.sin((xx - 450) / (90 + 0.05 * yy) * 3.1 + 0.6 * np.sin(yy / 300))
    lay *= folds[..., None]
    m = ((yy > y0 + sag * 0.0) & (yy < y1) & (xx > x0) & (xx < x1)).astype(np.float32)
    m = cv2.GaussianBlur(m, (0, 0), 3)[..., None]
    img[:] = img * (1 - m) + lay * m
    # wool texture (fine noise)
    rng = np.random.default_rng(56)
    tex = cv2.GaussianBlur(rng.standard_normal((CH, CW)).astype(np.float32), (0, 0), 0.8)
    img *= (1 + 0.06 * tex)[..., None]
    # chair backs holding the blanket up (left/right top corners) + the side sheets
    shapes(img, lambda d: (d.rectangle((0, 140, 70, 1250), fill=(30, 20, 16, 255)), d.rectangle((830, 140, CW, 1250), fill=(30, 20, 16, 255)),
                           d.rounded_rectangle((20, 120, 110, 170), 12, fill=(44, 30, 22, 255)), d.rounded_rectangle((790, 120, 880, 170), 12, fill=(44, 30, 22, 255))), blur=1.5)
    shapes(img, lambda d: (d.polygon([(0, 0), (60, 220), (60, 1250), (0, 1400)], fill=(70, 66, 86, 255)), d.polygon([(CW, 0), (840, 220), (840, 1250), (CW, 1400)], fill=(66, 70, 82, 255))), blur=2)   # side sheets
    # clothespins on the top edge
    shapes(img, lambda d: [d.rectangle((x - 6, 196, x + 6, 236), fill=(150, 120, 80, 255)) for x in (200, 450, 700)], blur=0.8)
    # floor: couch cushions + your sister's EMPTY sleeping bag (left) with her stuffed reindeer on the pillow; baby monitor (right)
    shapes(img, lambda d: d.rectangle((0, 1240, CW, CH), fill=(40, 30, 34, 255)), blur=1)
    shapes(img, lambda d: (d.rounded_rectangle((30, 1210, 420, 1330), 40, fill=(96, 64, 120, 255)),                       # her sleeping bag (purple), flat
                           d.rounded_rectangle((60, 1150, 260, 1230), 34, fill=(170, 160, 150, 255))), blur=1.5)        # her pillow
    shapes(img, lambda d: [d.arc((40 + k * 40, 1222, 410 - k * 20, 1330), 190, 350, fill=(70, 46, 92, 255), width=3) for k in range(4)], alpha=0.6, blur=1.5)
    def deer(d):   # stuffed reindeer sitting on her pillow: body, head, felt antlers, red nose
        c = (120, 82, 52, 255)
        d.ellipse((120, 1090, 210, 1180), fill=c); d.ellipse((140, 1040, 196, 1096), fill=c)
        for sx in (-1, 1):
            bx = 168 + sx * 14
            d.line((bx, 1046, bx + sx * 18, 1010), fill=(90, 60, 40, 255), width=6); d.line((bx + sx * 10, 1026, bx + sx * 28, 1022), fill=(90, 60, 40, 255), width=5)
        d.ellipse((160, 1074, 176, 1088), fill=(210, 40, 40, 255))
    shapes(img, deer, blur=1)
    shapes(img, lambda d: (d.rounded_rectangle((660, 1150, 760, 1250), 18, fill=(214, 210, 200, 255)), d.rectangle((676, 1168, 744, 1200), fill=(40, 46, 44, 255)),   # baby monitor
                           d.line((742, 1150, 760, 1090), fill=(200, 196, 186, 255), width=6)), blur=1)
    _FT_CACHE["s"] = img
    return img

def _ft_height(P, t):
    """Height field of the blanket relief (0 = flat). Face pressing in + knuckle dents + long fingers spread on the fabric."""
    pr = P.get("press", 0.0); tap = P.get("tap", 0.0); fing = P.get("fingers", 0.0)
    if pr <= 0.01 and tap <= 0.01 and fing <= 0.01: return None
    key = (round(pr, 2), round(fing, 2), round(P.get("mouth", 0.0), 2))
    H = np.zeros((CH // 2, CW // 2), np.float32)
    yy, xx = np.mgrid[0:CH // 2, 0:CW // 2].astype(np.float32) * 2
    def blob(cx, cy, rx, ry, a): return a * np.exp(-(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2))
    if pr > 0.01:
        e = pr * pr * (3 - 2 * pr); br = 3 * math.sin(t * 1.1)
        fx, fy = FT_FACE[0], FT_FACE[1] + br
        H += blob(fx, fy - 40, 130, 290, 1.0 * e)                       # long skull (forehead to chin ~560 px)
        H += blob(fx, fy - 150, 120, 40, 0.35 * e)                      # brow ridge
        H -= blob(fx - 50, fy - 105, 30, 24, 0.9 * e) + blob(fx + 50, fy - 105, 30, 24, 0.9 * e)   # eye sockets
        H += blob(fx, fy - 20, 22, 80, 0.55 * e)                        # long nose
        H += blob(fx - 70, fy + 30, 40, 50, 0.25 * e) + blob(fx + 70, fy + 30, 40, 50, 0.25 * e)     # cheekbones
        mo = P.get("mouth", 0.0)
        H -= blob(fx, fy + 150, 46, 30 + 50 * mo, (0.6 + 0.6 * mo) * e)  # mouth (opens = deeper, taller)
        H += blob(fx, fy + 250, 70, 40, 0.3 * e)                         # chin, way down
        H += blob(fx, fy - 40, 300, 420, 0.25 * e)                       # the stretched cloth around the whole face
    if tap > 0.01:
        tl = P.get("_tl", 0.0)
        for i, t0 in enumerate(FT_TAP):
            dt = tl - t0
            if -0.02 < dt < 0.35:
                a = tap * (math.exp(-max(0, dt) * 14) if dt >= 0 else 0)
                H += blob(560, 960, 26, 22, 0.9 * a) + blob(596, 950, 22, 20, 0.6 * a)   # two knuckles
    if fing > 0.01:
        e = 1 - (1 - min(1, fing)) ** 3
        F = np.zeros_like(H)   # fingers as ONE soft ridge each (max, not sum: summed blobs stacked into steep black strokes)
        for i in range(4):   # four long fingers spread flat on the blanket, left of the face
            ang = math.radians(-140 + i * 20); L = (230 + 40 * (1.5 - abs(i - 1.5))) * e
            px, py = 250, 1080
            for k in range(18):
                u = k / 17; w = 24 - 7 * u                                   # tapering toward the tip
                a = 0.30 * e * (1 + 0.25 * math.exp(-((u - 0.45) / 0.08) ** 2)) * (1 - 0.45 * u ** 3)   # knuckle bump; fingertip eases into the cloth (no dark tip blot)
                F = np.maximum(F, blob(px + math.cos(ang) * L * u, py + math.sin(ang) * L * u, w, w, a))
        F = np.maximum(F, blob(265, 1090, 60, 64, 0.42 * e))              # palm (low left, fingers fan up-left: clear of the face)
        H += F
    H = cv2.GaussianBlur(H, (0, 0), 3)
    return cv2.resize(H, (CW, CH), interpolation=cv2.INTER_LINEAR)

def _ft_relief(img, H, lit):
    """Shade the blanket by the height field: light from the fairy lights above (surfaces facing up brighten), a soft
    contact darkening where the cloth stretches, and a warm sheen on the crests."""
    gy, gx = np.gradient(H)
    shade = (-gy * 75 - gx * 14)
    crest = np.clip(H - 0.3, 0, None)
    lap = cv2.Laplacian(H, cv2.CV_32F, ksize=5)
    x0, y0, x1, y1 = FT_WALL
    m = np.zeros((CH, CW, 1), np.float32); m[y0:y1, x0:x1] = 1
    k = 0.4 + 0.6 * lit
    sh = np.clip(shade, -0.88, 2.0)[..., None] * k
    img *= 1 + m * np.minimum(sh, 0)                                         # faces turned down: into shadow
    img += m * np.maximum(sh, 0) * np.array([0.16, 0.12, 0.09], np.float32)    # faces turned up catch the bulbs (neutral-warm, no orange blow-out)
    img += m * (crest[..., None] * np.array([0.10, 0.08, 0.07], np.float32) * k)
    img *= 1 - m * (np.clip(-H, 0, None) * 0.9)[..., None]                 # sockets/mouth sink into shadow
    img *= 1 - m * np.clip(lap * 1.5, 0, 0.35)[..., None]

def sc_fort(P, t):
    """Christmas-break blanket fort, from your pillow. Params: lights 1..0 (bulbs go dark from the face outward), tap (two knuckle
    dents at FT_TAP = sfx fort_tap), press 0..1 (face pushing in from outside), mouth 0..1, fingers 0..1, mon 0..1 (monitor LEDs
    pulse = your sister coughing upstairs), shadow 0..1 (its silhouette on the blanket from a light behind it)."""
    img = _ft_static().copy()
    bulbs = _ft_bulbs(); lv = P.get("lights", 1.0)
    maxd = max(b[3] for b in bulbs)
    on = [(x, y, c, (1.0 if d / maxd > (1 - lv) else 0.0) * (0.85 + 0.15 * math.sin(t * 2.3 + x))) for x, y, c, d in bulbs]
    lit = sum(b[3] for b in on) / len(on)
    # fairy-light key: warm pools on the blanket under each lit bulb (light lands on the fabric) + an overall warm wash
    for x, y, c, a in on:
        if a > 0: glow(img, x, y + 60, 90, c, 0.10 * a, sy=1.6)
    glow(img, 450, 700, 520, (255, 160, 90), 0.10 * lit, sy=1.2)
    sh = P.get("shadow", 0.0)
    if sh > 0.01:   # its silhouette on the blanket: a TV/hall light behind it throws it onto the fabric (taller than the fort)
        lay = Image.new("L", (CW, CH), 0); d = ImageDraw.Draw(lay)
        d.ellipse((FT_FACE[0] - 110, FT_FACE[1] - 330, FT_FACE[0] + 110, FT_FACE[1] + 300), fill=255)
        d.polygon([(FT_FACE[0] - 160, FT_FACE[1] + 260), (FT_FACE[0] + 160, FT_FACE[1] + 260), (FT_FACE[0] + 240, 1260), (FT_FACE[0] - 240, 1260)], fill=255)
        mm = cv2.GaussianBlur(np.asarray(lay, np.float32) / 255, (0, 0), 14)[..., None]
        img *= 1 - 0.45 * sh * mm
    H = _ft_height(P, t)
    if H is not None: _ft_relief(img, H, lit)
    # the string + bulbs themselves
    shapes(img, lambda d: d.line([(x, y) for x, y, c, dd in bulbs[:23]], fill=(20, 26, 18, 255), width=3), blur=0.6)
    shapes(img, lambda d: [d.ellipse((x - 5, y - 2, x + 5, y + 12), fill=(60, 50, 40, 255)) for x, y, c, a in on], blur=0.5)   # one layer (was 37)
    for x, y, c, a in on:
        if a > 0: glow(img, x, y + 5, 5, c, 1.6 * a); glow(img, x, y + 5, 18, c, 0.35 * a)
    # baby monitor LEDs: a row of green sound lights that jump when your sister coughs upstairs
    mon = P.get("mon", 0.3); tl = P.get("_tl", 0.0)
    cough = max(0.0, math.sin(tl * 5.5)) ** 4 if mon > 0.5 else 0.15
    for i in range(5):
        a = 1.0 if (i + 0.5) / 5 < 0.25 + 0.75 * cough * mon else 0.15
        glow(img, 684 + i * 13, 1215, 3, (90, 255, 120), 1.4 * a)
    glow(img, 710, 1215, 60, (60, 200, 90), 0.08 * (0.4 + cough) * mon)
    particles(img, t, "dust", 34, (100, 300, 800, 1150), seed=59, col=(255, 200, 150), s=0.22)   # lint motes in the bulb light
    # foreground: your own sleeping bag + quilt edge (depth), warm rim from the bulbs
    shapes(img, lambda d: (d.polygon([(-20, 1430), (380, 1390), (900, 1460), (920, CH), (-20, CH)], fill=(34, 52, 76, 255)),
                           d.rounded_rectangle((560, 1380, 960, 1540), 60, fill=(92, 88, 86, 255))), blur=5)   # your bag + your pillow (dim, soft: foreground)
    add_layer(img, lambda d: d.line([(-20, 1430), (380, 1390), (900, 1460)], fill=(255, 170, 100), width=5), 0.25 * lit, blur=3)
    if "v" not in _FT_CACHE:
        yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)
        _FT_CACHE["v"] = np.clip(1 - (((xx - 450) / 720) ** 2 + ((yy - 800) / 1000) ** 2), 0.3, 1)[..., None]
    img *= _FT_CACHE["v"] * (0.55 + 0.45 * lit)
    return img



# 57 Night Train (2026-12-18 22:50 UTC): a sleeper compartment on an overnight Christmas train, seen from the top bunk. The ONE
# motivated key = the warm corridor lamp behind the frosted glass of the compartment door (centre); everything in the room is lit
# by what comes through that glass. Cool spill from the black window on the right wall (snow streaking past). Dad asleep on the
# bottom bunk lower left (his shoes on the floor), your top-bunk rail soft across the bottom-right foreground. The whole room rocks
# on the rails (eased sway + a small bump at every rail joint, same 1.1 s clock as the `train` ambience clack).
TR_DOOR = (350, 300, 730, 1250)       # door leaf
TR_GLASS = (410, 380, 670, 880)       # frosted glass panel in the door
TR_HANDLE = (690, 930)                # lever handle pivot
TR_DAD = (250, 1235)                  # Dad's head on the bottom-bunk pillow
TR_JOINT = 1.1                        # seconds between rail joints (shared with sound.py `train`)
TR_TAP = (0.10, 0.38, 1.05)           # knuckle tap starts in each TR_TAP_CYCLE, SHOT clock (= sfx knock_glass, contact at +0.11 s)
TR_TAP_CYCLE = 2.0
_TR_CACHE = {}

def _tr_static():
    if "s" in _TR_CACHE: return _TR_CACHE["s"]
    img = canvas((30, 20, 14), (16, 11, 8))
    rng = np.random.default_rng(57)
    # wood-veneer wall panels: vertical grain stripes, panel seams
    def veneer(d):
        for x in range(0, CW, 3):
            c = 46 + int(10 * math.sin(x * 0.05) + rng.integers(-5, 5)); d.line((x, 0, x, FLOORY), fill=(c, int(c * 0.68), int(c * 0.45), 255), width=3)
    shapes(img, veneer, alpha=0.9, blur=1.5)
    shapes(img, lambda d: [d.line((x, 0, x, FLOORY), fill=(18, 12, 8, 255), width=4) for x in (120, 300, 780)], alpha=0.8, blur=1)
    # right wall in perspective (the window wall) = darker trapezoid
    shapes(img, lambda d: d.polygon([(780, 0), (CW, 0), (CW, CH), (780, FLOORY + 40)], fill=(28, 19, 13, 255)), blur=1.5)
    # window: black night, frame, little ledge
    shapes(img, lambda d: d.polygon([(800, 360), (CW, 300), (CW, 960), (800, 900)], fill=(8, 10, 22, 255)), blur=1)
    shapes(img, lambda d: d.polygon([(788, 350), (CW, 288), (CW, 300), (800, 360)], fill=(60, 50, 44, 255)), blur=1)
    shapes(img, lambda d: d.polygon([(788, 900), (CW, 960), (CW, 990), (788, 920)], fill=(60, 50, 44, 255)), blur=1)
    # floor: dark carpet, floor line
    shapes(img, lambda d: d.rectangle((0, FLOORY, CW, CH), fill=(20, 14, 16, 255)), blur=1)
    shapes(img, lambda d: [d.line((450 + (x - 450) * 0.4, FLOORY, x, CH), fill=(12, 8, 10, 255), width=2) for x in range(-500, 1500, 110)], alpha=0.5, blur=2)
    # door leaf + frame (the glass is drawn per frame)
    x0, y0, x1, y1 = TR_DOOR
    shapes(img, lambda d: (d.rectangle((x0 - 22, y0 - 22, x1 + 22, y1), fill=(22, 15, 10, 255)), d.rectangle(TR_DOOR, fill=(54, 36, 24, 255))), blur=1)
    shapes(img, lambda d: d.rectangle((x0 + 40, 950, x1 - 40, y1 - 50), outline=(34, 22, 14, 255), width=6), blur=1.2)   # lower panel
    shapes(img, lambda d: d.rectangle((TR_GLASS[0] - 10, TR_GLASS[1] - 10, TR_GLASS[2] + 10, TR_GLASS[3] + 10), fill=(70, 60, 50, 255)), blur=0.8)   # brass frame
    # the bottom bunk (lower left): frame, mattress, Dad's grey blanket; his shoes on the floor by the door
    shapes(img, lambda d: (d.rectangle((-20, 1180, 330, 1420), fill=(30, 22, 18, 255)), d.rectangle((-20, 1150, 330, 1200), fill=(52, 50, 58, 255))), blur=1.5)
    shapes(img, lambda d: (d.rounded_rectangle((400, 1300, 470, 1340), 14, fill=(12, 10, 10, 255)), d.rounded_rectangle((480, 1314, 550, 1354), 14, fill=(14, 11, 10, 255))), blur=1)
    _TR_CACHE["s"] = img
    return img

def _tr_glass(img, P, t, lv):
    """Frosted glass: the corridor lamp glows through it (warm, blurred noise = frost), with the shadow pressed on it."""
    gx0, gy0, gx1, gy1 = TR_GLASS
    if "frost" not in _TR_CACHE:
        rng = np.random.default_rng(571)
        n = cv2.GaussianBlur(rng.random((gy1 - gy0, gx1 - gx0)).astype(np.float32), (0, 0), 1.6)
        n = (n - n.min()) / (n.max() - n.min())
        yy, xx = np.mgrid[0:gy1 - gy0, 0:gx1 - gx0].astype(np.float32)
        lamp = np.exp(-(((xx - (gx1 - gx0) * 0.5) / 260) ** 2 + ((yy - 60) / 420) ** 2))   # the lamp hangs high in the corridor
        _TR_CACHE["frost"] = (0.55 + 0.45 * lamp) * (0.86 + 0.14 * n)
    base = _TR_CACHE["frost"][..., None] * np.array((1.0, 0.70, 0.40), np.float32) * 0.78 * lv
    # the shadow on the glass: blurred silhouette mask. shadow 0.3 = a normal person; 1 = fills the glass, head cut off above it
    sv = P.get("shadow", 0.0)
    if sv > 0.01:
        e = min(1, sv); g = max(0.0, (e - 0.3) / 0.7); g = g * g * (3 - 2 * g)
        lay = Image.new("L", (gx1 - gx0, gy1 - gy0), 0); d = ImageDraw.Draw(lay)
        w = gx1 - gx0; cx = w * 0.5 + 8 * math.sin(t * 0.6) * g - 34 * P.get("fingers", 0.0)   # steps left so the pressed hand has lit frost
        # it gets TALLER, not wider: the head rises out of the top of the glass on a long neck, the shoulders stay narrower than
        # the glass so lit frost stays visible on both sides (the shape reads at phone size instead of turning the glass black)
        hr = 44 + 4 * g; hy = 170 - 270 * g
        neck = 30 + 70 * g; shy = hy + hr + neck; sw = 108 - 30 * g
        d.ellipse((cx - hr * 0.82, hy - hr, cx + hr * 0.82, hy + hr), fill=255)
        d.rectangle((cx - 15 - 3 * (1 - g), hy + hr * 0.6, cx + 15 + 3 * (1 - g), shy + 10), fill=255)          # neck (long when tall)
        # sloped shoulders (a long drop from the neck, not a box) and a torso that narrows to the waist; when tall the
        # shoulders droop further so the figure reads thin and wrong instead of a block
        sd = 34 + 40 * g; tw = sw - 26 - 18 * g
        pts = [(cx - 18, shy - 6), (cx + 18, shy - 6)]
        for k in range(1, 7):   # a smooth curve neck -> shoulder point (eased, so no corner)
            u = k / 6; e2 = 1 - (1 - u) ** 2
            pts.append((cx + 18 + (sw - 18) * u, shy - 6 + sd * e2))
        pts += [(cx + sw - 4, shy + sd + 40), (cx + tw, shy + sd + 150), (cx + tw - 6, 520), (cx - tw + 6, 520), (cx - tw, shy + sd + 150), (cx - sw + 4, shy + sd + 40)]
        for k in range(6, 0, -1):
            u = k / 6; e2 = 1 - (1 - u) ** 2
            pts.append((cx - 18 - (sw - 18) * u, shy - 6 + sd * e2))
        d.polygon(pts, fill=255)
        if g > 0.05:   # one long arm hangs far too low, apart from the body (a sliver of lit frost between them)
            ax = cx - sw - 6; d.line((cx - sw + 6, shy + sd + 10, ax, 520), fill=255, width=int(16 + 4 * g))
        # fingers: a long hand pressed FLAT on the glass, high on the right (sharp, it's touching the frost)
        fg = P.get("fingers", 0.0)
        if fg > 0.01:
            hx, hy2 = cx + sw + 52, max(130, shy + 90); spread = (0.75 + 0.25 * fg)
            d.line((cx + sw - 14, shy + sd + 40, hx, hy2 + 60), fill=int(255 * fg), width=18)           # forearm up to the palm
            d.ellipse((hx - 26, hy2 + 14, hx + 26, hy2 + 70), fill=int(255 * fg))                         # palm
            for k, ang in enumerate((-50, -22, 0, 22, 62)):
                L = (118 if 0 < k < 4 else 74) * spread * (0.6 + 0.4 * fg)
                a = math.radians(ang - 90)
                bx, by = hx + 22 * math.cos(a), hy2 + 40 + 22 * math.sin(a)
                ex, ey = bx + L * math.cos(a), by + L * math.sin(a)
                d.line((bx, by, ex, ey), fill=int(255 * fg), width=11)
                d.ellipse((ex - 6, ey - 6, ex + 6, ey + 6), fill=int(255 * fg))                            # pressed fingertip
        # the knuckle: a fist raised beside the head (in the lit frost) that taps the ritual rhythm tap tap... tap (2 s cycle)
        kn = P.get("knuckle", 0.0)
        if kn > 0.01:
            ph = P.get("_tl", t) % TR_TAP_CYCLE; tap = 0.0                     # shot clock, so sfx knock_glass lands on each tap
            for at in TR_TAP:
                u = (ph - at) / 0.22
                if 0 <= u <= 1: tap = max(tap, math.sin(math.pi * u) ** 2)
            fx = cx + sw - 6 - 4 * tap; fy = max(70, shy - 60)
            fr = 30 * (1 + 0.22 * tap)
            d.line((cx + sw - 20, shy + 60, fx, fy + 10), fill=int(255 * kn), width=24)
            d.ellipse((fx - fr, fy - fr * 0.85, fx + fr, fy + fr * 0.85), fill=int(255 * kn))
        m = np.asarray(lay, np.float32) / 255
        m = cv2.GaussianBlur(m, (0, 0), 9 - 4 * g)[..., None]             # sharper as it presses against the glass
        base *= 1 - (0.62 + 0.30 * g) * m * min(1, e * 2.5)
    img[gy0:gy1, gx0:gx1] = base
    # light through the glass lands in the room: a warm trapezoid on the floor + a soft spill on the bunk and the shoes
    dark = 1 - 0.5 * max(0.0, (sv - 0.3) / 0.7)
    add_layer(img, lambda d: d.polygon([(gx0, FLOORY + 10), (gx1, FLOORY + 10), (gx1 + 120, CH), (gx0 - 160, CH)], fill=(255, 160, 80)), 0.10 * lv * dark, blur=30)
    glow(img, (gx0 + gx1) / 2, (gy0 + gy1) / 2, 300, (255, 150, 70), 0.10 * lv * dark)
    add_layer(img, lambda d: d.rectangle((gx0 - 10, gy0 - 10, gx1 + 10, gy1 + 10), outline=(255, 200, 130), width=3), 0.35 * lv * dark, blur=2)   # brass catches it

def _tr_handle(img, P, t):
    """Lever handle: rest horizontal; handle 0..1 turns it down with a hesitation (stops at 40% for a beat, then goes)."""
    h = P.get("handle", 0.0)
    u = h / 0.4 if h < 0.4 else (1.0 if h < 0.6 else 1 + (h - 0.6) / 0.4)   # 0..1 first stage, hold, then 1..2
    a = math.radians(-38 * min(u, 1) - 30 * max(0.0, u - 1))   # negative = the lever end dips down
    x, y = TR_HANDLE; L = 90
    ex, ey = x - L * math.cos(a), y - L * math.sin(a)
    shapes(img, lambda d: (d.ellipse((x - 16, y - 16, x + 16, y + 16), fill=(90, 78, 60, 255)), d.line((x, y, ex, ey), fill=(150, 130, 96, 255), width=14)), blur=0.8)
    add_layer(img, lambda d: d.line((x, y - 6, ex, ey - 6), fill=(255, 210, 140), width=3), 0.45, blur=1.5)

def _tr_window(img, t):
    """Snow streaks racing past the black window (left to right = train moving), a far lamp passing now and then."""
    rng = np.random.default_rng(572)
    for i in range(26):
        sp = rng.uniform(500, 900); y = rng.uniform(320, 940); x = 800 + ((rng.uniform(0, 300) + t * sp) % 300) - 50
        L = sp * 0.05
        add_layer(img, lambda d, x=x, y=y, L=L: d.line((x - L, y, x, y + 2), fill=(180, 195, 240), width=2), 0.35, blur=0.8)
    ph = (t % 7.0) / 7.0
    if ph < 0.25: glow(img, 800 + ph * 4 * 140, 600, 40, (255, 200, 140), 0.5 * math.sin(math.pi * ph * 4))   # a crossing lamp flicks by
    glow(img, 860, 620, 260, (90, 120, 200), 0.10)                         # cool spill from the snow light

def _tr_dad(img, P, t):
    """Dad asleep on the bottom bunk: head on the pillow turned up, eyes shut, slow snore breathing under a grey blanket.
    dad=0 -> the bunk is empty (blanket folded back)."""
    dv = P.get("dad", 1.0); x, y = TR_DAD
    br = 0.5 + 0.5 * math.sin(t * 2 * math.pi / 3.6)
    shapes(img, lambda d: d.ellipse((x - 110, y - 70, x + 90, y + 20), fill=(150, 146, 150, 255)), blur=2)   # pillow
    if dv < 0.5:
        shapes(img, lambda d: d.polygon([(-20, 1260), (330, 1250), (330, 1420), (-20, 1420)], fill=(70, 72, 82, 255)), blur=2)
        return
    shapes(img, lambda d: d.chord((-80, 1210 - 18 * br, 360, 1560), 180, 360, fill=(70, 72, 82, 255)), blur=2)   # blanket rises
    shapes(img, lambda d: d.rectangle((-80, 1380, 360, 1450), fill=(70, 72, 82, 255)), blur=2)
    shapes(img, lambda d: [d.arc((-80 + k * 40, 1220 - 18 * br + k * 10, 360 - k * 40, 1560), 200, 330, fill=(54, 56, 64, 255), width=3) for k in range(1, 4)], alpha=0.6, blur=2)
    shapes(img, lambda d: (d.ellipse((x - 62, y - 70, x + 62, y + 50), fill=(158, 116, 92, 255)),
                           d.chord((x - 66, y - 82, x + 66, y + 10), 180, 360, fill=(52, 38, 30, 255)),                # hair
                           d.chord((x - 50, y + 4, x + 50, y + 64), 0, 180, fill=(80, 56, 42, 255))), blur=1.2)        # stubble/beard
    shapes(img, lambda d: [d.arc((x + ox - 15, y - 22, x + ox + 15, y - 4), 20, 160, fill=(50, 30, 24, 255), width=4) for ox in (-24, 24)], blur=0.8)   # shut eyes
    shapes(img, lambda d: d.ellipse((x - 10, y + 18, x + 10, y + 22 + 7 * br), fill=(40, 22, 18, 255)), blur=1)        # snoring mouth
    add_layer(img, lambda d: d.arc((x - 62, y - 70, x + 62, y + 50), 280, 40, fill=(255, 170, 100), width=4), 0.30, blur=3)   # door-light rim

def sc_train(P, t):
    """Sleeper compartment on a night train, from the top bunk. Params: shadow (0.3 normal .. 1 too tall), knuckle (taps),
    dad (1 asleep below / 0 empty bunk), handle (0..1 turns with a hesitation), lamp."""
    img = _tr_static().copy()
    lv = P.get("lamp", 1.0) * (0.97 + 0.03 * math.sin(t * 5.3) * math.sin(t * 1.7))
    _tr_window(img, t)
    _tr_glass(img, P, t, lv)
    _tr_handle(img, P, t)
    _tr_dad(img, P, t)
    particles(img, t, "dust", 26, (TR_GLASS[0] - 60, TR_GLASS[1], TR_GLASS[2] + 60, FLOORY), seed=573, col=(255, 200, 150), s=0.22)
    # your top-bunk rail + blanket, soft in the foreground (bottom right)
    shapes(img, lambda d: (d.polygon([(560, CH), (CW + 40, 1440), (CW + 40, CH)], fill=(44, 34, 60, 255)), d.line((520, CH - 30, CW + 40, 1400), fill=(26, 22, 20, 255), width=26)), blur=5)
    fog(img, t, 0.012, col=(140, 110, 90), speed=3)
    if "v" not in _TR_CACHE:
        yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)
        _TR_CACHE["v"] = np.clip(1 - (((xx - 520) / 760) ** 2 + ((yy - 760) / 1050) ** 2), 0.32, 1)[..., None]
    img *= _TR_CACHE["v"]
    # the rails: eased sway + a small bump at each joint (anticipation-free, settles with a damped wobble)
    ph = (t % TR_JOINT) / TR_JOINT
    bump = 5 * math.exp(-ph * 9) * math.cos(ph * 30)
    dx = 6 * math.sin(t * 2 * math.pi * 0.23); dy = bump
    M = np.float32([[1, 0, dx], [0, 1, dy]])
    img = cv2.warpAffine(img, M, (CW, CH), borderMode=cv2.BORDER_REFLECT)
    return img

# 58 Hairbrush (2026-12-19 10:50 UTC): from your pillow, lying on your side facing Mom, who fell asleep on top of your covers
# mid-ritual with her wooden brush still in her hand on the pillow between you. One motivated source = the bedside lamp behind her
# (warm, right); the window behind her (upper left) is the cool fill and, at the reveal, a dark mirror that shows what is leaning
# over YOUR shoulder. Foreground depth = your own hair, out of focus down the left edge, which gets brushed back by nobody.
HB_LAMP = (770, 560)          # lamp shade centre on the nightstand behind Mom
HB_MOM = (600, 840)           # Mom's face on her pillow
HB_BRUSH = (330, 1000)        # brush head in her sleeping hand
HB_WIN = (40, 120, 380, 560)  # window frame (x0, y0, x1, y1)
_HB_CACHE = {}

def _hb_static():
    if "s" in _HB_CACHE: return _HB_CACHE["s"]
    img = canvas((26, 28, 40), (18, 16, 22))
    # wallpaper: faint vertical stripes + tiny sprigs (texture), darker toward the floor
    shapes(img, lambda d: [d.line((x, 0, x, 900), fill=(40, 42, 58, 255), width=10) for x in range(0, CW, 44)], alpha=0.5, blur=2)
    rng = np.random.default_rng(58)
    shapes(img, lambda d: [d.ellipse((x - 4, y - 6, x + 4, y + 6), fill=(54, 52, 70, 255)) for x, y in zip(rng.uniform(0, CW, 70), rng.uniform(0, 880, 70))], alpha=0.45, blur=1)
    # window (upper left): night sky, snowy roofs, frame + cross bar
    x0, y0, x1, y1 = HB_WIN
    shapes(img, lambda d: d.rectangle((x0, y0, x1, y1), fill=(14, 20, 40, 255)))
    shapes(img, lambda d: d.polygon([(x0, y1 - 90), (x0 + 120, y1 - 150), (x0 + 220, y1 - 100), (x1, y1 - 170), (x1, y1), (x0, y1)], fill=(52, 60, 84, 255)), blur=2)   # snowy roofline
    shapes(img, lambda d: (d.rectangle((x0 - 14, y0 - 14, x1 + 14, y1 + 14), outline=(60, 50, 44, 255), width=16), d.line(((x0 + x1) // 2, y0, (x0 + x1) // 2, y1), fill=(60, 50, 44, 255), width=10),
                           d.line((x0, (y0 + y1) // 2, x1, (y0 + y1) // 2), fill=(60, 50, 44, 255), width=10)), blur=1.2)
    glow(img, x0 + 250, y0 + 90, 40, (200, 215, 255), 0.6)   # moon
    # headboard rail behind the pillows (wood) + nightstand + lamp base and shade (right)
    shapes(img, lambda d: d.rounded_rectangle((-40, 640, CW + 40, 720), 20, fill=(70, 46, 30, 255)), blur=1.5)
    shapes(img, lambda d: d.line((-40, 650, CW + 40, 650), fill=(120, 84, 56, 255), width=4), alpha=0.6, blur=1.5)
    shapes(img, lambda d: (d.rectangle((690, 640, CW + 20, 760), fill=(50, 34, 24, 255)), d.rectangle((755, 560, 785, 640), fill=(90, 80, 70, 255)),
                           d.polygon([(700, 470), (840, 470), (870, 590), (670, 590)], fill=(200, 160, 110, 255))), blur=1.2)
    # Mom's pillow (big, mid-ground), the quilt (patchwork) over her shoulder
    shapes(img, lambda d: d.rounded_rectangle((300, 700, CW + 80, 1010), 90, fill=(176, 170, 176, 255)), blur=2)
    def quilt(d):
        d.polygon([(380, 1000), (CW + 40, 930), (CW + 40, CH), (180, CH)], fill=(84, 52, 60, 255))
        for i, (qx, qy) in enumerate([(x, y) for y in range(960, CH, 110) for x in range(160, CW + 40, 120)]):
            if (i * 7) % 3 == 0: d.rectangle((qx, qy, qx + 118, qy + 108), fill=(58, 60, 80, 255))
            elif (i * 5) % 4 == 0: d.rectangle((qx, qy, qx + 118, qy + 108), fill=(92, 72, 50, 255))
    shapes(img, quilt, alpha=0.95, blur=2.5)
    img[930:] *= np.linspace(0.75, 0.35, CH - 930, dtype=np.float32)[:, None, None]   # quilt falls into shadow away from the lamp
    shapes(img, lambda d: [d.line((x, 940, x - 160, CH), fill=(30, 20, 24, 255), width=3) for x in range(260, CW + 40, 120)], alpha=0.35, blur=2)   # stitching
    _HB_CACHE["s"] = img
    return img

def _hb_mom(img, P, t):
    """Mom asleep facing you: hair fanned on the pillow, eyes shut, slow breath lifting the quilt, her hand with the brush."""
    br = 0.5 + 0.5 * math.sin(t * 2 * math.pi / 3.8) * (1 - P.get("still", 0.0))
    x, y = HB_MOM
    shapes(img, lambda d: d.ellipse((x - 190, y - 150 - 4 * br, x + 210, y + 110), fill=(52, 32, 24, 255)), blur=3)            # hair fanned out
    shapes(img, lambda d: [d.arc((x - 170 + k * 18, y - 140 + k * 6, x + 190 - k * 10, y + 100), 190, 340, fill=(80, 52, 38, 255), width=3) for k in range(6)], alpha=0.5, blur=1.5)
    shapes(img, lambda d: d.ellipse((x - 92, y - 104, x + 92, y + 108), fill=(170, 124, 100, 255)), blur=1.5)                   # face, lit from the right
    shapes(img, lambda d: d.chord((x - 100, y - 130, x + 100, y + 10), 180, 360, fill=(52, 32, 24, 255)), blur=1.5)             # fringe
    eo = P.get("eyes", 0.0); eo = eo * eo * (3 - 2 * eo)            # Part 2: eyes open (eased), gaze -1 = toward the window (left), smile 0..1
    gz = P.get("gaze", 0.0); sm = P.get("smile", 0.0)
    if eo < 0.15:
        shapes(img, lambda d: [d.arc((x + ox - 22, y - 14, x + ox + 22, y + 10), 20, 160, fill=(70, 40, 30, 255), width=4) for ox in (-36, 36)], blur=0.8)   # shut eyes
    else:
        hh = 13 * eo
        shapes(img, lambda d: [d.ellipse((x + ox - 20, y - 2 - hh, x + ox + 20, y - 2 + hh), fill=(226, 214, 196, 255)) for ox in (-36, 36)], blur=0.8)   # whites
        shapes(img, lambda d: [d.ellipse((x + ox + 9 * gz - 8, y - 2 - min(hh, 8), x + ox + 9 * gz + 8, y - 2 + min(hh, 8)), fill=(34, 22, 16, 255)) for ox in (-36, 36)], blur=0.6)   # irises
        shapes(img, lambda d: [d.arc((x + ox - 22, y - 4 - hh, x + ox + 22, y + hh), 200, 340, fill=(60, 36, 26, 255), width=4) for ox in (-36, 36)], blur=0.8)   # upper lids
        for ox in (-36, 36): glow(img, x + ox + 9 * gz + 3, y - 5, 3, (255, 230, 200), 1.2 * eo)    # lamp catchlights: she's awake
    shapes(img, lambda d: [d.line((x + ox - 18, y - 30 - 6 * eo, x + ox + 18, y - 34 - 6 * eo), fill=(60, 36, 26, 255), width=4) for ox in (-36, 36)], alpha=0.8, blur=0.8)
    shapes(img, lambda d: d.arc((x - 22 - 8 * sm, y + 46 - 6 * sm, x + 22 + 8 * sm, y + 62 + 3 * br + 6 * sm), 10, 170, fill=(110, 56, 50, 255), width=4), blur=0.8)    # mouth (smile widens it)
    shapes(img, lambda d: d.ellipse((x - 92, y - 104, x - 10, y + 108), fill=(0, 0, 0, 255)), alpha=0.28, blur=18)            # shadow side (lamp is right)
    add_layer(img, lambda d: d.arc((x - 92, y - 104, x + 92, y + 108), 290, 70, fill=(255, 190, 120), width=5), 0.45, blur=3)  # lamp rim
    # quilt over her shoulder rises with the breath
    shapes(img, lambda d: d.chord((x - 150, y + 70 - 18 * br, x + 380, y + 330), 180, 360, fill=(96, 60, 68, 255)), blur=2.5)
    # her hand on the pillow between you, the wooden paddle brush in it (bristles toward you)
    bx, by = HB_BRUSH
    lf = P.get("lift", 0.0)                                            # Part 2: she lifts the brush and taps it twice on the headboard
    if lf > 0.01:
        ph = t % 1.1; tap = max(0.0, 1 - abs(ph - 0.25) / 0.12) + max(0.0, 1 - abs(ph - 0.55) / 0.12)   # two quick dips per 1.1 s
        bx, by = int(bx - 130 * lf), int(by - 80 * lf + 26 * lf * tap)   # up and left, clear of her face
    shapes(img, lambda d: (d.line((bx + 60, by + 10, bx + 220, by - 30), fill=(120, 76, 44, 255), width=26),                   # handle
                           d.ellipse((bx - 80, by - 60, bx + 80, by + 60), fill=(110, 70, 40, 255))), blur=1.2)                  # paddle head
    shapes(img, lambda d: [d.ellipse((bx + i * 16 - 5, by + j * 16 - 5, bx + i * 16 + 5, by + j * 16 + 5), fill=(30, 22, 18, 255)) for i in range(-4, 5) for j in range(-3, 4) if (i / 4.6) ** 2 + (j / 3.4) ** 2 < 1], alpha=0.85, blur=0.6)   # bristle pins
    shapes(img, lambda d: (d.rounded_rectangle((bx + 160, by - 66, bx + 250, by - 6), 26, fill=(166, 120, 96, 255)), d.ellipse((bx + 230, by - 90, bx + 330, by - 20), fill=(150, 108, 86, 255))), blur=1.5)   # her loose fist round the handle + wrist
    shapes(img, lambda d: [d.arc((bx + 160 + k * 22, by - 30, bx + 184 + k * 22, by - 4), 0, 180, fill=(120, 84, 66, 255), width=3) for k in range(4)], alpha=0.8, blur=0.8)   # curled fingers
    add_layer(img, lambda d: d.arc((bx - 80, by - 60, bx + 80, by + 60), 280, 60, fill=(255, 190, 120), width=4), 0.4, blur=2)

def _hb_window(img, P, t):
    """refl 0..1: the dark glass turns into a mirror of the room behind YOU: a long pale face leaning over your shoulder,
    taller than the bed, its hand in your hair. Ease-in, slight drift."""
    r = P.get("refl", 0.0)
    if r <= 0.01: return
    e = r * r * (3 - 2 * r); x0, y0, x1, y1 = HB_WIN; sw = 3 * math.sin(t * 0.8)
    cx, cy = (x0 + x1) // 2 + 30 + sw, y0 + 190
    def face(d, c):
        d.ellipse((cx - 52, cy - 120, cx + 52, cy + 120), fill=c)               # long face
        d.polygon([(cx - 40, cy + 100), (cx + 40, cy + 100), (cx + 120, y1), (cx - 110, y1)], fill=c)   # stooped shoulders
    lay = Image.new("L", (CW, CH), 0); face(ImageDraw.Draw(lay), 255)
    m = cv2.GaussianBlur(np.asarray(lay, np.float32) / 255, (0, 0), 4)[..., None]
    win = np.zeros_like(img); win[y0:y1, x0:x1] = 1
    m = m * win * e
    img[:] = img * (1 - 0.8 * m) + np.array((150, 156, 168), np.float32) / 255 * 0.8 * m
    for ox in (-20, 20): glow(img, cx + ox, cy - 20, 7, (240, 244, 230), 2.6 * e)
    shapes(img, lambda d: d.arc((cx - 26, cy + 30, cx + 26, cy + 66), 20, 160, fill=(30, 30, 36, 255), width=4), alpha=0.9 * e, blur=1)   # a thin smile

def _hb_hair(img, P, t):
    """Your hair, out of focus down the left edge (foreground). stroke 0..1 = an unseen brush drags it back toward the top-left in
    three long slow strokes per cycle (period 2.6 s: 3 x 0.75 s strokes, then the two taps), matching sound 'brush'. fingers 0..1 =
    long grey fingers comb through it from the top-left (behind you)."""
    s = P.get("stroke", 0.0); fg = P.get("fingers", 0.0)
    ph = t % 2.6; k = -1; u = 0.0
    if ph < 2.25: k = int(ph / 0.75); u = (ph - 0.75 * k) / 0.75
    pull = s * (math.sin(math.pi * min(1, u / 0.75)) ** 2 if k >= 0 and u < 0.75 else 0.0)
    strands = []
    for i in range(14):          # your hair spills across YOUR pillow, bottom-left foreground, toward Mom; the brush drags it back left
        by_ = 1080 + i * 30; reach = 380 + 60 * math.sin(i * 1.9) - 170 * pull
        p0 = (-80, by_ - 60); p3 = (reach, by_ + 120 + 30 * math.sin(i * 2.7))
        p1 = (60, by_ - 80 - 40 * pull); p2 = (reach - 140, by_ + 40 - 30 * pull)
        strands.append((p0, p1, p2, p3))
    shapes(img, lambda d: d.chord((-300, 1020, 520, 1900), 180, 360, fill=(50, 48, 60, 255)), alpha=0.95, blur=10)   # your pillow edge, soft, in shadow
    shapes(img, lambda d: d.ellipse((-260, 1060, 200 - 120 * pull, 1560), fill=(24, 16, 14, 255)), alpha=0.9, blur=14)   # the mass of your hair under the strands
    shapes(img, lambda d: draw_front(d, strands, (22, 14, 12, 255), 16), alpha=0.95, blur=4)          # dark, soft (foreground = out of focus)
    add_layer(img, lambda d: draw_front(d, strands, (255, 170, 100), 4), 0.22 + 0.30 * pull, blur=3)  # lamp sheen moves on the strands as they're pulled
    if fg > 0.01:
        fe = 1 - (1 - min(1, fg)) ** 3; tubes = []
        for i in range(4):
            y0_ = 1060 + i * 34; L = (300 + 60 * (1.5 - abs(i - 1.5))) * fe; comb = 50 * pull
            p0 = (-90, y0_ + 40); p3 = (-90 + L - comb, y0_ + 90 + i * 6)
            p1 = (-90 + 0.35 * L, y0_ - 10); p2 = (-90 + 0.7 * L - comb, y0_ + 50)
            tubes.append(_pt_tube([(p0, p1, p2, p3, 17, 8)], 40))
        def fing(d, c, gg):
            for tb in tubes:
                for x, y, rr in tb:
                    rr += gg; d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=c)
        add_layer(img, lambda d: fing(d, (255, 176, 104), 4), 0.22 * fe, blur=4)
        shapes(img, lambda d: fing(d, (168, 172, 186, 255), 0), alpha=min(1, 3 * fe), blur=1.5)
        shapes(img, lambda d: [d.ellipse((x - 6, y - 4, x + 6, y + 4), fill=(150, 156, 170, 255)) for tb in tubes for x, y, rr in (tb[14], tb[28])], alpha=0.5 * fe, blur=1.5)
        front = [st for n_, st in enumerate(strands) if n_ % 3 == 1]          # a few strands pass over the fingers (they're IN your hair)
        shapes(img, lambda d: draw_front(d, front), alpha=0.85 * fe, blur=3)

def draw_front(d, strands, c=(22, 14, 12, 255), w=10):
    for p0, p1, p2, p3 in strands:
        pts = [((1 - u) ** 3 * p0[0] + 3 * (1 - u) ** 2 * u * p1[0] + 3 * (1 - u) * u * u * p2[0] + u ** 3 * p3[0],
                (1 - u) ** 3 * p0[1] + 3 * (1 - u) ** 2 * u * p1[1] + 3 * (1 - u) * u * u * p2[1] + u ** 3 * p3[1]) for u in [j / 25 for j in range(26)]]
        d.line(pts, fill=c, width=w, joint="curve")

def sc_hairbrush(P, t):
    """From your pillow, facing Mom asleep with the brush in her hand. Params: stroke, fingers, refl, still, lamp,
    Part 2: eyes 0..1 (Mom awake), gaze -1..1 (her look; -1 = the window), smile 0..1, lift 0..1 (brush raised, double tap)."""
    img = _hb_static().copy()
    x0, y0, x1, y1 = HB_WIN
    sn = img.copy(); particles(sn, t, "snow", 30, (x0, y0, x1, y1), seed=58, col=(210, 220, 255), s=0.5)
    img[y0:y1, x0:x1] = sn[y0:y1, x0:x1]
    _hb_window(img, P, t)
    lv = P.get("lamp", 1.0) * (0.97 + 0.03 * math.sin(t * 5.3) * math.sin(t * 1.7))
    glow(img, HB_LAMP[0], HB_LAMP[1] - 30, 60, (255, 210, 150), 0.9 * lv)
    glow(img, HB_LAMP[0] - 60, HB_LAMP[1] + 220, 420, (255, 160, 80), 0.26 * lv)     # warm pool over Mom + pillow
    _hb_mom(img, P, t)
    glow(img, HB_MOM[0] + 120, HB_MOM[1] - 20, 160, (255, 170, 100), 0.10 * lv)
    particles(img, t, "dust", 26, (420, 380, 880, 1000), seed=59, col=(255, 205, 150), s=0.26)
    _hb_hair(img, P, t)
    fog(img, t, 0.018, col=(110, 110, 150), speed=3)
    if "v" not in _HB_CACHE:
        yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)
        _HB_CACHE["v"] = np.clip(1 - (((xx - 560) / 760) ** 2 + ((yy - 860) / 980) ** 2), 0.3, 1)[..., None]
    img *= _HB_CACHE["v"]
    return img

# ------------------------------------------------------------------ radiator (2026-12-19, Reel 59 "Radiator")
# Old apartment living room at night, seen from the couch under a blanket. ONE motivated source: the sodium streetlight through
# the window above the radiator (orange key from the upper left, cold snow-blue fill in the glass). Mid-ground: the cream cast-iron
# radiator under the window, its riser pipe running floor-to-ceiling up the left wall (that pipe carries the taps). Right: Mom asleep
# in her armchair, arm hanging over the armrest, the tapping spoon loose in her fingers. Foreground depth: your blanket edge, soft.
RD_WIN = (130, 170, 560, 700)    # window (x0, y0, x1, y1)
RD_RAD = (150, 840, 560, 1170)   # radiator body
RD_PIPE_X = 92                   # riser pipe centre x
RD_MOM = (720, 800)              # Mom's face (head tilted on the wing)
RD_SPOON = (612, 1135)           # spoon bowl in her hanging hand
_RD_CACHE = {}

def _rd_static():
    if "s" in _RD_CACHE: return _RD_CACHE["s"]
    img = canvas((30, 36, 34), (22, 20, 20))
    rng = np.random.default_rng(59)
    # plaster wall: blotchy old paint + hairline cracks (texture)
    shapes(img, lambda d: [d.ellipse((x - r, y - r, x + r, y + r), fill=(44, 50, 46, 255)) for x, y, r in zip(rng.uniform(0, CW, 40), rng.uniform(0, 1180, 40), rng.uniform(30, 110, 40))], alpha=0.35, blur=25)
    def cracks(d):
        for _ in range(7):
            x, y = rng.uniform(0, CW), rng.uniform(80, 1100); pts = [(x, y)]
            for _k in range(6): x += rng.uniform(-30, 30); y += rng.uniform(10, 40); pts.append((x, y))
            d.line(pts, fill=(18, 20, 20, 255), width=2)
    shapes(img, cracks, alpha=0.5, blur=0.8)
    # window: streetlit snow outside, a lamp post glow, frost creeping up the lower panes
    x0, y0, x1, y1 = RD_WIN
    shapes(img, lambda d: d.rectangle((x0, y0, x1, y1), fill=(16, 18, 34, 255)))
    glow(img, x0 + 330, y0 + 150, 170, (255, 150, 60), 0.55)                     # sodium streetlight outside
    glow(img, x0 + 330, y0 + 150, 26, (255, 210, 140), 1.2)
    shapes(img, lambda d: d.polygon([(x0, y1 - 110), (x0 + 160, y1 - 160), (x1, y1 - 120), (x1, y1), (x0, y1)], fill=(70, 62, 66, 255)), blur=3)   # snowy street
    yy = np.linspace(0, 1, y1 - y0, dtype=np.float32)[:, None, None]
    img[y0:y1, x0:x1] += np.clip((yy - 0.62) * 1.4, 0, 1) * np.array((0.20, 0.24, 0.30), np.float32)   # frost on the lower panes
    shapes(img, lambda d: (d.rectangle((x0 - 16, y0 - 16, x1 + 16, y1 + 16), outline=(64, 58, 50, 255), width=18), d.line(((x0 + x1) // 2, y0, (x0 + x1) // 2, y1), fill=(64, 58, 50, 255), width=10),
                           d.line((x0, (y0 + y1) // 2 - 40, x1, (y0 + y1) // 2 - 40), fill=(64, 58, 50, 255), width=10), d.rectangle((x0 - 40, y1 + 16, x1 + 40, y1 + 40), fill=(80, 72, 62, 255))), blur=1.2)   # frame + sill
    # floorboards
    shapes(img, lambda d: d.rectangle((0, 1180, CW, CH), fill=(44, 30, 22, 255)))
    shapes(img, lambda d: [d.line((0, y, CW, y + 30), fill=(26, 18, 14, 255), width=3) for y in range(1200, CH, 70)], alpha=0.7, blur=1.5)
    shapes(img, lambda d: d.rectangle((0, 1170, CW, 1190), fill=(60, 48, 40, 255)), blur=1)   # skirting board
    # riser pipe up the left wall (floor to ceiling) with two brackets
    px = RD_PIPE_X
    shapes(img, lambda d: (d.rectangle((px - 16, 0, px + 16, 1185), fill=(150, 140, 120, 255)), d.rectangle((px - 24, 300, px + 24, 324), fill=(90, 84, 72, 255)), d.rectangle((px - 24, 760, px + 24, 784), fill=(90, 84, 72, 255))), blur=1.2)
    shapes(img, lambda d: d.rectangle((px - 16, 0, px - 4, 1185), fill=(0, 0, 0, 255)), alpha=0.35, blur=4)
    # feed pipe from the riser into the radiator (low left)
    shapes(img, lambda d: d.rectangle((px, 1110, RD_RAD[0] + 10, 1136), fill=(140, 130, 112, 255)), blur=1.2)
    # the dark gap behind/under the radiator
    rx0, ry0, rx1, ry1 = RD_RAD
    shapes(img, lambda d: d.rectangle((rx0 - 10, ry0 - 20, rx1 + 10, ry1 + 30), fill=(6, 6, 8, 255)), alpha=0.8, blur=14)
    # armchair (right): wing back, seat, armrest toward us
    shapes(img, lambda d: (d.rounded_rectangle((600, 620, CW + 60, 1280), 80, fill=(70, 40, 38, 255)), d.rounded_rectangle((580, 1060, CW + 40, 1300), 50, fill=(84, 48, 44, 255))), blur=2)
    shapes(img, lambda d: [d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(40, 22, 20, 255)) for x in range(640, CW, 52) for y in range(680, 1040, 60)], alpha=0.6, blur=1)   # buttons
    _RD_CACHE["s"] = img
    return img

def _rd_radiator(img, P, t, shake):
    rx0, ry0, rx1, ry1 = RD_RAD; n = 9; w = (rx1 - rx0) / n
    def body(d):
        for i in range(n):
            cx = rx0 + w * (i + 0.5) + shake
            d.rounded_rectangle((cx - w * 0.42, ry0, cx + w * 0.42, ry1), int(w * 0.4), fill=(176, 164, 136, 255))
        d.rectangle((rx0 + shake, ry0 + 40, rx1 + shake, ry0 + 62), fill=(150, 138, 112, 255))
        d.rectangle((rx0 + shake, ry1 - 60, rx1 + shake, ry1 - 40), fill=(150, 138, 112, 255))
        for fx in (rx0 + 20, rx1 - 30): d.rectangle((fx + shake, ry1, fx + 12 + shake, ry1 + 26), fill=(110, 100, 84, 255))   # feet
    shapes(img, body, blur=1.5)
    shapes(img, lambda d: [d.line((rx0 + w * (i + 0.5) - w * 0.3 + shake, ry0 + 20, rx0 + w * (i + 0.5) - w * 0.3 + shake, ry1 - 20), fill=(60, 50, 40, 255), width=5) for i in range(n)], alpha=0.5, blur=3)   # column shadows
    rng = np.random.default_rng(591)
    shapes(img, lambda d: [d.ellipse((x - r, y - r * 0.7, x + r, y + r * 0.7), fill=(70, 56, 44, 255)) for x, y, r in zip(rng.uniform(rx0, rx1, 26), rng.uniform(ry0, ry1, 26), rng.uniform(3, 9, 26))], alpha=0.7, blur=0.8)   # chipped paint
    add_layer(img, lambda d: [d.line((rx0 + w * (i + 0.5) + w * 0.2 + shake, ry0 + 14, rx0 + w * (i + 0.5) + w * 0.2 + shake, ry1 - 14), fill=(255, 160, 80), width=4) for i in range(n)], 0.30, blur=3)   # streetlight sheen
    # valve on the right with a little steam
    shapes(img, lambda d: (d.rectangle((rx1 - 4 + shake, ry0 + 30, rx1 + 34 + shake, ry0 + 54), fill=(120, 110, 90, 255)), d.ellipse((rx1 + 22 + shake, ry0 + 4, rx1 + 52 + shake, ry0 + 34), fill=(150, 60, 40, 255))), blur=1)
    st = P.get("steam", 0.6)
    for k in range(5):
        ph = (t * 0.35 + k / 5) % 1
        glow(img, rx1 + 40 + 30 * math.sin(t * 0.9 + k) * ph, ry0 - 10 - 260 * ph, 18 + 40 * ph, (200, 190, 180), 0.10 * st * math.sin(math.pi * ph))

def _rd_mom(img, P, t):
    """Mom asleep in the armchair, head tilted on the wing, slow breath; arm over the armrest, spoon loose in her fingers."""
    br = 0.5 + 0.5 * math.sin(t * 2 * math.pi / 4.0) * (1 - P.get("still", 0.0))
    x, y = RD_MOM
    shapes(img, lambda d: d.polygon([(640, 900 - 10 * br), (CW + 40, 880 - 10 * br), (CW + 40, 1180), (630, 1170)], fill=(70, 72, 96, 255)), blur=2.5)   # cardigan, rises with breath
    shapes(img, lambda d: d.ellipse((x - 100, y - 120, x + 110, y + 90), fill=(48, 30, 24, 255)), blur=3)        # hair
    shapes(img, lambda d: d.ellipse((x - 74, y - 86, x + 70, y + 94), fill=(160, 118, 96, 255)), blur=1.5)       # face (tilted)
    shapes(img, lambda d: d.polygon([(x - 80, y - 40), (x - 60, y - 96), (x, y - 112), (x + 66, y - 92), (x + 76, y - 36), (x + 40, y - 58), (x + 6, y - 44), (x - 34, y - 60)], fill=(48, 30, 24, 255)), blur=2)   # fringe
    shapes(img, lambda d: [d.arc((x + ox - 18, y - 8, x + ox + 18, y + 12), 20, 160, fill=(70, 40, 30, 255), width=4) for ox in (-30, 28)], blur=0.8)   # shut eyes
    shapes(img, lambda d: d.ellipse((x - 10, y + 44, x + 12, y + 56 + 4 * br), fill=(80, 40, 36, 255)), blur=1)  # mouth slightly open
    shapes(img, lambda d: d.ellipse((x - 74, y - 86, x, y + 94), fill=(0, 0, 0, 255)), alpha=0.30, blur=16)      # shadow side
    add_layer(img, lambda d: d.arc((x - 74, y - 86, x + 70, y + 94), 160, 260, fill=(255, 150, 70), width=5), 0.45, blur=3)   # streetlight rim (window is left)
    # arm over the armrest, hand hanging, spoon loose (bowl down, toward the radiator)
    sx, sy = RD_SPOON; sw = 3 * math.sin(t * 2 * math.pi / 4.0)
    shapes(img, lambda d: (d.line((708, 950, 652, 1078), fill=(52, 54, 76, 255), width=48), d.ellipse((684, 926, 732, 974), fill=(52, 54, 76, 255)), d.ellipse((628, 1054, 676, 1102), fill=(52, 54, 76, 255))), blur=2.5)   # sleeve (darker than the body)
    shapes(img, lambda d: d.ellipse((620, 1060, 680, 1110), fill=(156, 114, 92, 255)), blur=1.5)                  # hand
    shapes(img, lambda d: d.line((640, 1090, sx + sw, sy - 10), fill=(190, 190, 196, 255), width=7), blur=0.8)    # spoon handle
    shapes(img, lambda d: d.ellipse((sx - 14 + sw, sy - 18, sx + 14 + sw, sy + 18), fill=(200, 200, 206, 255)), blur=0.8)
    add_layer(img, lambda d: d.ellipse((sx - 6 + sw, sy - 10, sx + 4 + sw, sy), fill=(255, 190, 120)), 0.6, blur=2)

def _rd_taps(t, tl):
    """Two taps per cycle, synced to sound 'pipetap*': hits at shot-local 0.02 s and 0.32 s, then every 2.4 s. Returns 0..1."""
    if tl is None: return 0.0
    ph = (tl - 0.02) % 2.4
    return max(math.exp(-ph / 0.09) if ph >= 0 else 0, math.exp(-(ph - 0.30) / 0.09) if ph >= 0.30 else 0)

def _rd_thing(img, P, t, shake):
    """fingers 0..1: long grey fingers curl over the top of the radiator from the wall side; face 0..1: a flat pale face pressed
    to the floor in the gap under the radiator, eyes open (eased in)."""
    rx0, ry0, rx1, ry1 = RD_RAD; fg = P.get("fingers", 0.0); fc = P.get("face", 0.0)
    if fg > 0.01:
        e = 1 - (1 - min(1, fg)) ** 3
        def fing(d, c, g):
            for i, cx in enumerate((246, 298, 352, 404)):
                L = (120 + 22 * (1.5 - abs(i - 1.5))) * e; cx += shake; top = ry0 - 22
                pts = [(cx - 6, top - 10), (cx + 2, top + 0.25 * L), (cx - 3, top + 0.55 * L), (cx + 4, top + L)]   # three bony segments down the column face
                d.line(pts, fill=c, width=13 + g, joint="curve")
                for jx, jy in pts[1:3]: d.ellipse((jx - 9 - g / 2, jy - 7, jx + 9 + g / 2, jy + 7), fill=c)        # knuckles
                d.polygon([(pts[-1][0] - 6, pts[-1][1] - 4), (pts[-1][0] + 6, pts[-1][1] - 4), (pts[-1][0] + 1, pts[-1][1] + 16)], fill=c)   # long nail
        add_layer(img, lambda d: fing(d, (255, 150, 70), 6), 0.14 * e, blur=5)
        shapes(img, lambda d: fing(d, (118, 122, 132, 255), 0), alpha=min(1, 2.5 * e), blur=1.2)
        shapes(img, lambda d: [d.line((cx + shake - 6, ry0 - 22 + k * 30, cx + shake + 6, ry0 - 20 + k * 30), fill=(60, 62, 70, 255), width=2) for cx in (246, 298, 352, 404) for k in (1, 2)], alpha=0.8 * e, blur=0.6)   # creases
    if fc > 0.01:
        e = fc * fc * (3 - 2 * fc); cx, cy = 330 + shake, ry1 + 22
        shapes(img, lambda d: d.ellipse((cx - 130, cy - 20, cx + 130, cy + 22), fill=(112, 116, 126, 255)), alpha=0.75 * e, blur=4)   # a long face lying flat, half in shadow
        shapes(img, lambda d: d.ellipse((cx + 20, cy - 22, cx + 140, cy + 24), fill=(0, 0, 0, 255)), alpha=0.45 * e, blur=10)
        shapes(img, lambda d: [d.ellipse((cx + ox - 18, cy - 10, cx + ox + 18, cy + 6), fill=(14, 12, 16, 255)) for ox in (-46, 34)], alpha=0.95 * e, blur=1.5)   # deep eye sockets
        for ox in (-46, 34): glow(img, cx + ox + 2, cy - 2, 4, (235, 238, 220), 2.4 * e)                                    # pinpoint eyes
        shapes(img, lambda d: d.arc((cx - 70, cy - 2, cx + 60, cy + 18), 15, 165, fill=(22, 20, 24, 255), width=3), alpha=0.9 * e, blur=1)   # too-wide thin smile

def sc_radiator(P, t):
    """Params: tap (0..1 show the taps on the pipe), src (0 basement/floor .. 1 radiator: where the tap ring appears on the riser),
    fingers, face, still (Mom's breath stops), steam, lamp. Uses shot-local _tl so taps land on the 'pipetap*' sound frames."""
    img = _rd_static().copy()
    x0, y0, x1, y1 = RD_WIN
    sn = img.copy(); particles(sn, t, "snow", 34, (x0, y0, x1, y1), seed=591, col=(255, 220, 190), s=0.5)
    img[y0:y1, x0:x1] = sn[y0:y1, x0:x1]
    hit = _rd_taps(t, P.get("_tl")) * P.get("tap", 0.0)
    src = P.get("src", 0.0)
    shake = 2.5 * hit * src * math.sin(t * 90)
    lv = P.get("lamp", 1.0) * (0.97 + 0.03 * math.sin(t * 4.1) * math.sin(t * 1.3))
    glow(img, x0 + 200, y1 + 160, 420, (255, 140, 60), 0.30 * lv)            # streetlight pool on the radiator + floor
    add_layer(img, lambda d: d.polygon([(x0, y0), (x1, y0), (x1 + 260, CH), (x0 - 40, CH)], fill=(255, 140, 60)), 0.05 * lv, blur=40)   # light shaft
    _rd_radiator(img, P, t, shake)
    if hit > 0.02:   # the tap travels: a bright ring + dust shaken off the riser at the tap height
        ty = 1180 - 340 * src; px = RD_PIPE_X + 1.5 * hit * math.sin(t * 80)
        rr = 26 + 30 * (1 - hit)   # the ring expands as it fades = reads as a "ping" travelling out of the pipe at phone size
        add_layer(img, lambda d: d.ellipse((px - rr, ty - rr * 0.3, px + rr, ty + rr * 0.3), outline=(255, 210, 150), width=5), 1.1 * hit, blur=2)
        add_layer(img, lambda d: d.ellipse((px - rr * 1.8, ty - rr * 0.55, px + rr * 1.8, ty + rr * 0.55), outline=(255, 180, 110), width=3), 0.5 * hit, blur=3)
        glow(img, px, ty, 46, (255, 190, 120), 0.7 * hit)
        for k in range(6): glow(img, px + (k - 2.5) * 8, ty + 20 + 120 * (1 - hit) + 12 * k, 2.5, (220, 200, 170), 0.8 * hit)
    _rd_thing(img, P, t, shake)
    _rd_mom(img, P, t)
    particles(img, t, "dust", 30, (120, 300, 640, 1150), seed=592, col=(255, 190, 130), s=0.25)
    # foreground: your blanket edge (soft, out of focus) along the bottom
    shapes(img, lambda d: d.chord((-200, 1420, CW + 200, 2100), 180, 360, fill=(60, 54, 70, 255)), alpha=0.95, blur=12)
    shapes(img, lambda d: [d.line((x, 1440, x + 40, CH), fill=(40, 36, 48, 255), width=6) for x in range(0, CW, 90)], alpha=0.5, blur=6)
    fog(img, t, 0.016, col=(130, 110, 100), speed=3)
    if "v" not in _RD_CACHE:
        yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)
        _RD_CACHE["v"] = np.clip(1 - (((xx - 430) / 760) ** 2 + ((yy - 900) / 980) ** 2), 0.3, 1)[..., None]
    img *= _RD_CACHE["v"]
    return img


# ------------------------------------------------------------------ rocker (2026-12-19, Reel 60 "Rocking Chair")
# Your bedroom at Grandma's house, seen from the bed (quilt edge soft in the foreground). ONE motivated source: a little amber
# plug-in night-light low on the right wall. It uplights the rocking chair from behind/right and throws Grandma's shadow big and
# high on the back wall above you (the shadow rocks with the chair; at the reveal it shows a second, taller shape behind her).
# Faint cool fill from the curtained window (left) so her sleeping face reads. Grandma in profile facing the bed, asleep, knitting
# in her lap, slippers hanging an inch off the floor. The whole chair + Grandma (+ the thing's hands on the crest rail) rotate about
# the runner contact; extremes land at shot-local 0.05 / 1.05 s (+2 s ...) = the 'rock2' creaks.
RK_PIV = (470, 1345)      # runner contact (rotation pivot)
RK_NL = (830, 1170)       # the night-light
RK_HEAD = (505, 700)      # Grandma's head centre (unrotated)
RK_CREST = (650, 560)     # middle of the chair's crest rail
RK_K = 1.5                # shadow projection scale (from the night-light onto the back wall)
_RK_CACHE = {}

def _rk_static():
    if "s" in _RK_CACHE: return _RK_CACHE["s"]
    img = canvas((34, 30, 34), (24, 20, 22))
    rng = np.random.default_rng(60)
    # old wallpaper: faint vertical stripes + tiny flower dots (texture)
    shapes(img, lambda d: [d.rectangle((x, 0, x + 14, 1260), fill=(44, 38, 42, 255)) for x in range(0, CW, 56)], alpha=0.5, blur=2)
    shapes(img, lambda d: [d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(58, 46, 50, 255)) for x in range(28, CW, 56) for y in range(40, 1260, 70)], alpha=0.55, blur=1.2)
    shapes(img, lambda d: [d.ellipse((x - r, y - r, x + r, y + r), fill=(20, 18, 20, 255)) for x, y, r in zip(rng.uniform(0, CW, 24), rng.uniform(0, 1250, 24), rng.uniform(40, 120, 24))], alpha=0.25, blur=30)   # damp blotches
    # curtained window, upper left: faint cold moon fill only
    shapes(img, lambda d: d.rectangle((40, 150, 250, 560), fill=(22, 30, 52, 255)))
    glow(img, 150, 300, 90, (120, 150, 220), 0.35)
    shapes(img, lambda d: (d.polygon([(20, 130), (120, 130), (90, 600), (10, 600)], fill=(70, 44, 50, 255)), d.polygon([(170, 130), (275, 130), (285, 600), (205, 600)], fill=(70, 44, 50, 255))), blur=3)   # curtains
    shapes(img, lambda d: [d.line((x, 140, x - 6, 600), fill=(44, 26, 30, 255), width=5) for x in (40, 70, 100, 190, 225, 255)], alpha=0.6, blur=3)
    # floor + skirting
    shapes(img, lambda d: d.rectangle((0, 1260, CW, CH), fill=(46, 32, 24, 255)))
    shapes(img, lambda d: [d.line((0, y, CW, y + 18), fill=(28, 20, 15, 255), width=3) for y in range(1290, CH, 60)], alpha=0.7, blur=1.5)
    shapes(img, lambda d: d.rectangle((0, 1250, CW, 1268), fill=(62, 50, 42, 255)), blur=1)
    # rag rug under the chair
    shapes(img, lambda d: d.ellipse((240, 1310, 760, 1420), fill=(76, 44, 40, 255)), alpha=0.8, blur=3)
    shapes(img, lambda d: [d.ellipse((240 + k * 22, 1310 + k * 4, 760 - k * 22, 1420 - k * 4), outline=(96, 60, 46, 255), width=3) for k in range(1, 6)], alpha=0.5, blur=1.5)
    # yarn ball on the rug
    shapes(img, lambda d: d.ellipse((248, 1340, 300, 1388), fill=(140, 40, 44, 255)), blur=1.2)
    # the night-light: a small amber dome in an outlet, low on the right wall
    x, y = RK_NL
    shapes(img, lambda d: (d.rounded_rectangle((x - 24, y - 34, x + 24, y + 34), 6, fill=(150, 140, 120, 255)), d.ellipse((x - 18, y - 22, x + 18, y + 14), fill=(255, 190, 110, 255))), blur=1)
    _RK_CACHE["s"] = img
    return img

def _rk_rot(pts, th):
    px, py = RK_PIV; c, s_ = math.cos(th), math.sin(th)
    return [(px + (x - px) * c - (y - py) * s_, py + (x - px) * s_ + (y - py) * c) for x, y in pts]

def _rk_proj(pts):
    lx, ly = RK_NL
    return [(lx + (x - lx) * RK_K, ly + (y - ly) * RK_K) for x, y in pts]

def _rk_parts(P, t):
    """Primitive list (kind, pts, width_or_None, colour) for chair + Grandma + the thing, unrotated. kind: 'poly' | 'line' | 'ell'."""
    br = 0.5 + 0.5 * math.sin(t * 2 * math.pi / 4.4) * (1 - P.get("still", 0.0))
    wood = (78, 50, 34, 255); dark = (40, 26, 20, 255)
    hands = P.get("hands", 0.0); face = P.get("face", 0.0)
    out = []
    # the thing BEHIND the chair (drawn first; chair occludes it): long arms from the dark to the crest rail, a face rising over it
    if face > 0.01:   # a long pale face rising over the crest rail right behind her head, neck + shoulders lost behind the chair back
        e = face * face * (3 - 2 * face); hy = 640 - 196 * e   # 15:29: higher, neck gap over the hands (was 150)
        out.append(("poly", [(652, hy + 70), (710, hy + 70), (744, 900), (736, 1330), (668, 1330), (650, 900)], None, (24, 24, 30, 255), "thing"))   # long thin body, lost in the dark
        out.append(("ell", (680, hy, 52, 84), None, (112, 116, 126, 255), "thing"))
        out.append(("ell", (660, hy - 6, 13, 11), None, (12, 10, 14, 255), "eyeL"))
        out.append(("ell", (702, hy - 6, 13, 11), None, (12, 10, 14, 255), "eyeR"))
    if hands > 0.01:
        # 2026-12-19 15:29: HANDS THAT READ AS HANDS. The first version hung 4 equal thin straight fingers 60-80 px down the rail
        # = a comb / tentacles under the face at phone size. Now each hand = a grey back-of-hand cap on top of the rail, 4 knuckled
        # fingers of DIFFERENT lengths that hook over the rail toward us (thick to the knuckle, thinner to the tip, dark nail),
        # and a thumb wrapped round the post side. The fingers grow over the rail with an ease-out (they "take hold").
        e = 1 - (1 - min(1, hands)) ** 3; skin = (118, 122, 132, 255); nail = (60, 60, 68, 255)
        for hx0, side in ((626, -1), (690, 1)):
            out.append(("line", [(hx0 + 18 * side + 10, 840), (hx0 + 6 * side, 590)], 18, (40, 42, 50, 255), "thing_back"))   # wrist, behind
            out.append(("poly", [(hx0 - 30, 552), (hx0 - 22, 528), (hx0 + 26, 524), (hx0 + 34, 548)], None, skin, "hand"))       # back of hand on the rail
            for j, lf in enumerate((0.78, 1.0, 0.94, 0.7)):
                fx = hx0 - 24 + j * 16; L = 54 * lf * e
                out.append(("line", [(fx + 2, 532), (fx - 2, 552), (fx - 5, 552 + 0.55 * L)], 13, skin, "hand"))                 # knuckle + first joint
                out.append(("line", [(fx - 5, 552 + 0.5 * L), (fx - 2, 552 + L)], 9, skin, "hand"))                               # tip, curling back in
                if e > 0.5: out.append(("ell", (fx - 2, 552 + L - 2, 4, 4), None, nail, "hand"))                                   # nail
            tx = hx0 + 34 * side
            out.append(("line", [(tx, 540), (tx + 8 * side, 560), (tx + 6 * side, 560 + 30 * e)], 11, skin, "hand"))              # thumb round the post
    # rockers, legs, seat, arm, back posts, crest rail
    out.append(("line", [(290, 1318), (360, 1338), (470, 1345), (580, 1338), (660, 1316)], 16, wood, "chair"))
    for x in (370, 585): out.append(("line", [(x, 1336), (x - 6, 1086)], 16, wood, "chair"))
    out.append(("poly", [(330, 1060), (610, 1074), (606, 1100), (330, 1088)], None, wood, "chair"))
    out.append(("line", [(372, 1070), (368, 905)], 12, wood, "chair"))
    out.append(("line", [(340, 900), (590, 884)], 16, wood, "chair"))
    for ox in (0, 30): out.append(("line", [(584 + ox, 1090), (612 + ox, 820), (640 + ox, 560)], 15, dark if ox else wood, "chair"))
    out.append(("line", [(608, 572), (RK_CREST[0], RK_CREST[1] - 14), (700, 572)], 26, wood, "chair"))
    for k in range(3): out.append(("line", [(598 + k * 10, 1080), (626 + k * 10, 590)], 6, dark, "chair"))   # spindles
    # Grandma: slippers hanging off the floor, legs, cardigan torso (breath), arm, knitting, head tilted forward asleep, bun
    out.append(("line", [(530, 1070), (390, 1056), (384, 1250)], 50, (60, 54, 66, 255), "gma"))   # 15:29: shins shorter, feet visibly off the rug
    out.append(("poly", [(332, 1246), (394, 1238), (402, 1270), (328, 1274)], None, (120, 92, 100, 255), "gma"))   # slipper, hanging ~40 px over the rug
    out.append(("poly", [(500, 1078), (606, 1066), (618 - 4 * br, 780), (556, 748 - 6 * br), (486, 800)], None, (92, 74, 88, 255), "gma"))   # cardigan
    out.append(("line", [(548, 790), (500, 940), (440, 1000)], 34, (86, 70, 84, 255), "gma"))                                      # arm
    out.append(("ell", (440, 1004, 22, 18), None, (170, 132, 112, 255), "gma"))                                                       # hand
    out.append(("poly", [(400, 1010), (482, 994), (492, 1040), (404, 1052)], None, (150, 46, 50, 255), "gma"))                    # knitting
    out.append(("line", [(404, 1040), (360, 1150), (290, 1300), (274, 1350)], 3, (150, 46, 50, 255), "yarn"))                 # yarn down to the ball
    out.append(("line", [(392, 990), (500, 1050)], 4, (200, 200, 206, 255), "gma")); out.append(("line", [(398, 1050), (494, 986)], 4, (200, 200, 206, 255), "gma"))
    hx, hy = RK_HEAD
    out.append(("ell", (hx, hy, 60, 66), None, (166, 126, 108, 255), "head"))
    out.append(("poly", [(hx - 56, hy - 4), (hx - 74, hy + 22), (hx - 54, hy + 26)], None, (166, 126, 108, 255), "head"))   # nose
    out.append(("ell", (hx - 30, hy + 52, 26, 18), None, (160, 120, 102, 255), "head"))                                  # chin, dropped on her chest
    out.append(("ell", (hx + 38, hy - 34, 46, 44), None, (150, 150, 156, 255), "gma"))   # grey hair (back/top)
    out.append(("poly", [(hx - 52, hy - 30), (hx - 30, hy - 62), (hx + 10, hy - 72), (hx + 50, hy - 60), (hx + 30, hy - 30), (hx - 10, hy - 42)], None, (150, 150, 156, 255), "gma"))   # grey hair over the crown + fringe
    out.append(("ell", (hx + 70, hy - 50, 26, 24), None, (170, 170, 176, 255), "gma"))   # bun
    return out

def _rk_draw(img, parts, th, shadow=False, keep=None):
    def tr(pts): return _rk_proj(_rk_rot(pts, th)) if shadow else _rk_rot(pts, th)
    def draw(d):
        for kind, geo, w, col, tag in parts:
            if keep and tag not in keep: continue
            c = (0, 0, 0, 255) if shadow else col
            if kind == "poly": d.polygon(tr(geo), fill=c)
            elif kind == "line": d.line(tr(geo), fill=c, width=int(w * (RK_K if shadow else 1)), joint="curve")
            else:
                x, y, rx, ry = geo; (cx, cy), = tr([(x, y)]); k = RK_K if shadow else 1
                d.ellipse((cx - rx * k, cy - ry * k, cx + rx * k, cy + ry * k), fill=c)
    return draw

def sc_rocker(P, t):
    """Params: rock (0..1 chair rocking amplitude; extremes at shot-local 0.05 / 1.05 s = 'rock2' creaks), hands (0..1 grey hands
    reach out of the dark onto the crest rail), face (0..1 a long pale face rises over the crest rail behind her head), still (her
    breath stops), lamp (night-light level), glasses (0..1 glint)."""
    img = _rk_static().copy()
    tl = P.get("_tl"); tl = t if tl is None else tl
    th = math.radians(5.0) * P.get("rock", 0.0) * math.cos(2 * math.pi * (tl - 0.05) / 2.0)
    lv = P.get("lamp", 1.0) * (0.96 + 0.04 * math.sin(t * 3.3) * math.sin(t * 0.7))
    parts = _rk_parts(P, t)
    # the night-light's warm uplight on the wall + floor
    nx, ny = RK_NL
    glow(img, nx - 40, ny - 60, 300, (255, 150, 70), 0.42 * lv); glow(img, nx, ny, 40, (255, 200, 130), 1.3 * lv); glow(img, nx - 120, 1300, 260, (255, 140, 60), 0.25 * lv, sy=0.35)
    # the big shadow on the back wall (rocks with the chair; shows the thing too)
    shapes(img, _rk_draw(img, [p for p in parts if p[4] not in ("eyeL", "eyeR")], th, shadow=True), alpha=0.62, blur=9)
    # the thing + chair + Grandma (real)
    shapes(img, _rk_draw(img, [p for p in parts if p[4] == "thing_back" or (p[4] in ("thing", "eyeL", "eyeR") and p[0] != "line")], th), blur=1.5)   # body/face/wrists behind
    shapes(img, _rk_draw(img, [p for p in parts if p[4] in ("chair", "gma", "head", "yarn")], th), blur=1.4)
    shapes(img, _rk_draw(img, [p for p in parts if p[4] == "hand"], th), blur=1.2)                                         # hands hooked over the rail (in front)
    (hx, hy), = _rk_rot([RK_HEAD], th)
    # sleeping face details: closed eye, glasses slipped down, open mouth (cool fill from the window on the face side)
    shapes(img, lambda d: (d.arc((hx - 42, hy - 18, hx - 14, hy + 4), 20, 160, fill=(70, 40, 32, 255), width=4), d.ellipse((hx - 58, hy + 30, hx - 44, hy + 44 + 3 * (0.5 + 0.5 * math.sin(t * 1.43))), fill=(70, 36, 32, 255))), blur=0.8)
    shapes(img, lambda d: d.ellipse((hx - 60, hy - 6, hx - 22, hy + 22), outline=(200, 200, 210, 255), width=3), blur=0.6)
    glow(img, hx - 50, hy + 2, 5, (220, 230, 255), 0.6 * P.get("glasses", 1.0))
    glow(img, hx - 40, hy, 90, (110, 140, 210), 0.10)
    shapes(img, lambda d: d.ellipse((hx - 10, hy - 66, hx + 60, hy + 66), fill=(0, 0, 0, 255)), alpha=0.28, blur=16)
    # warm rim from the night-light on the right edges of chair, cardigan, hair
    rim = _rk_rot([(632, 600), (618, 790), (606, 1066)], th)
    add_layer(img, lambda d: d.line(rim, fill=(255, 150, 70), width=6, joint="curve"), 0.55 * lv, blur=3)
    (bx, by), = _rk_rot([(RK_HEAD[0] + 70, RK_HEAD[1] - 50)], th)
    add_layer(img, lambda d: d.arc((bx - 26, by - 24, bx + 26, by + 24), -80, 60, fill=(255, 160, 80), width=5), 0.6 * lv, blur=2)
    if P.get("face", 0) > 0.01:   # pinpoint eyes in the face behind her (the only cold light near the chair)
        e = P["face"]; hyf = 640 - 196 * e * e * (3 - 2 * e)
        for ex in (660, 702):
            (gx, gy), = _rk_rot([(ex, hyf - 6)], th); glow(img, gx, gy, 4, (235, 240, 220), 2.4 * e)
        (sx, sy), = _rk_rot([(681, hyf + 42)], th)
        shapes(img, lambda d: d.arc((sx - 34, sy - 16, sx + 34, sy + 12), 15, 165, fill=(22, 20, 24, 255), width=3), alpha=0.9 * e, blur=1)
    # slipper gap: a sliver of night-light under her feet (she's not pushing)
    (fx, fy), = _rk_rot([(364, 1282)], th)
    add_layer(img, lambda d: d.line((fx - 36, fy + 14, fx + 36, fy + 14), fill=(255, 150, 70), width=6), 0.55 * lv, blur=3)   # 15:29 brighter sliver = readable gap
    particles(img, t, "dust", 26, (420, 700, 880, 1300), seed=601, col=(255, 190, 130), s=0.25)
    # foreground: your quilt edge (soft, out of focus)
    shapes(img, lambda d: d.chord((-300, 1440, CW + 120, 2200), 180, 360, fill=(70, 60, 80, 255)), alpha=0.95, blur=12)
    shapes(img, lambda d: [d.rectangle((x, 1470, x + 60, CH), outline=(50, 44, 60, 255), width=5) for x in range(0, CW, 120)], alpha=0.45, blur=6)
    fog(img, t, 0.014, col=(130, 110, 100), speed=3)
    if "v" not in _RK_CACHE:
        yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)
        _RK_CACHE["v"] = np.clip(1 - (((xx - 520) / 760) ** 2 + ((yy - 860) / 980) ** 2), 0.3, 1)[..., None]
    img *= _RK_CACHE["v"]
    return img


# ------------------------------------------------------------------ pocketwatch (2026-12-19, Reel 61 "Pocket Watch")
# Grandpa's den at night, seen from the couch where you sleep over (your pillow soft and huge in the foreground). ONE motivated
# source: the dying fire, low left: orange uplight that flickers, a warm rim on Grandpa's left side and on the brass watch. Grandpa
# asleep in his wingback armchair (right), his arm hanging over the armrest, the pocket watch dangling on its chain, STOPPED at
# ten past twelve. Ticks: shot-local 0.05 s + k*0.5 s = sound 'watchtick*' / 'nailtick' frames.
PW_FIRE = (150, 1150)
PW_HAND = (505, 1065)     # the hanging hand (chain pivot)
PW_CHAIN = 150            # chain length
PW_TAP = (230, 1400)      # where the fingernail taps, under the pillow corner
_PW_CACHE = {}

def _pw_hit(tl):
    if tl is None: return 0.0
    ph = (tl - 0.05) % 0.5
    return math.exp(-ph / 0.06)

def _pw_static():
    if "s" in _PW_CACHE: return _PW_CACHE["s"]
    img = canvas((30, 22, 20), (20, 14, 12))
    rng = np.random.default_rng(61)
    # wood panelling: vertical boards with grain + a chair rail
    shapes(img, lambda d: [d.rectangle((x, 0, x + 3, 1240), fill=(14, 10, 9, 255)) for x in range(0, CW, 75)], alpha=0.8, blur=1)
    shapes(img, lambda d: [d.line((x + rng.uniform(10, 60), 0, x + rng.uniform(10, 60), 1240), fill=(40, 28, 22, 255), width=2) for x in range(0, CW, 75) for _ in range(3)], alpha=0.4, blur=2)
    shapes(img, lambda d: d.rectangle((0, 760, CW, 780), fill=(46, 32, 24, 255)), blur=1)
    # framed photo upper right (a fishing trip: two little figures + a lake, unreadable on purpose)
    shapes(img, lambda d: (d.rectangle((600, 180, 800, 340), fill=(70, 52, 30, 255)), d.rectangle((616, 196, 784, 324), fill=(40, 46, 50, 255))), blur=1)
    shapes(img, lambda d: (d.rectangle((616, 280, 784, 324), fill=(30, 38, 46, 255)), d.ellipse((660, 236, 680, 256), fill=(20, 20, 22, 255)), d.rectangle((662, 252, 678, 290), fill=(20, 20, 22, 255)), d.ellipse((700, 248, 714, 262), fill=(20, 20, 22, 255)), d.rectangle((701, 260, 713, 290), fill=(20, 20, 22, 255))), blur=1.2)
    # stone fireplace low left + mantel
    shapes(img, lambda d: d.rectangle((0, 900, 330, 1250), fill=(52, 46, 42, 255)))
    shapes(img, lambda d: [d.rounded_rectangle((x, y, x + rng.uniform(50, 80), y + rng.uniform(30, 44)), 8, outline=(30, 26, 24, 255), width=3) for y in range(905, 1240, 42) for x in range(int(rng.uniform(-30, 0)), 330, 72)], alpha=0.8, blur=1.5)
    shapes(img, lambda d: d.rectangle((0, 880, 360, 910), fill=(66, 44, 30, 255)), blur=1)
    shapes(img, lambda d: d.rectangle((40, 1010, 270, 1250), fill=(10, 7, 6, 255)), blur=2)   # firebox
    # floor + braided rug
    shapes(img, lambda d: d.rectangle((0, 1250, CW, CH), fill=(40, 26, 18, 255)))
    shapes(img, lambda d: [d.line((0, y, CW, y + 10), fill=(26, 16, 11, 255), width=3) for y in range(1270, CH, 55)], alpha=0.6, blur=1.5)
    shapes(img, lambda d: d.ellipse((300, 1250, 980, 1400), fill=(70, 40, 34, 255)), alpha=0.8, blur=3)
    shapes(img, lambda d: [d.ellipse((300 + k * 26, 1250 + k * 5, 980 - k * 26, 1400 - k * 5), outline=(92, 58, 40, 255), width=3) for k in range(1, 6)], alpha=0.45, blur=1.5)
    # the wingback armchair (oxblood leather), right
    ch = (78, 26, 24, 255); chd = (46, 14, 14, 255)
    shapes(img, lambda d: (d.rounded_rectangle((520, 560, 860, 1120), 60, fill=ch), d.polygon([(500, 640), (560, 600), (560, 960), (500, 990)], fill=chd), d.polygon([(860, 600), (900, 640), (900, 1000), (860, 990)], fill=chd)), blur=2)
    shapes(img, lambda d: [d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(30, 10, 10, 255)) for x in range(560, 840, 46) for y in (620, 690)], alpha=0.8, blur=1.5)   # buttons
    shapes(img, lambda d: (d.rounded_rectangle((470, 960, 600, 1080), 30, fill=ch), d.rounded_rectangle((500, 1060, 880, 1170), 20, fill=chd)), blur=2)   # armrest + seat front
    shapes(img, lambda d: [d.rectangle((x, 1160, x + 22, 1260), fill=(30, 18, 12, 255)) for x in (520, 840)], blur=1.5)
    _PW_CACHE["s"] = img
    return img

def _pw_taper(d, pts, w0, w1, fill):
    """A tapered limb: polyline pts drawn segment by segment from width w0 to w1 with round joints (bony fingers)."""
    n = len(pts) - 1
    for i in range(n):
        w = w0 + (w1 - w0) * i / max(1, n - 1) if n > 1 else w0
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        d.line((x0, y0, x1, y1), fill=fill, width=max(2, int(w)))
        r = w / 2; d.ellipse((x1 - r, y1 - r, x1 + r, y1 + r), fill=fill)
    r = w0 / 2; d.ellipse((pts[0][0] - r, pts[0][1] - r, pts[0][0] + r, pts[0][1] + r), fill=fill)

def _pw_finger(x0, y0, ang, ln, curl, k=6):
    """Points of a finger from (x0,y0) heading ang (radians, 0 = down), length ln, curling by curl radians along its length."""
    pts = [(x0, y0)]; a = ang; seg = ln / k
    for i in range(k):
        a += curl / k; x0 += seg * math.sin(a); y0 += seg * math.cos(a); pts.append((x0, y0))
    return pts

def _pw_grandpa(img, P, t):
    br = 0.5 + 0.5 * math.sin(t * 2 * math.pi / 4.6) * (1 - P.get("still", 0.0))
    sw = P.get("swap", 0.0); se = sw * sw * (3 - 2 * sw)
    # torso: red-and-black flannel, breathing
    shapes(img, lambda d: d.polygon([(590, 1060), (830, 1060), (842 + 4 * br, 820), (720, 770 - 5 * br), (600, 810)], fill=(110, 30, 28, 255)), blur=2)
    shapes(img, lambda d: [d.line((x, 790, x - 8, 1060), fill=(30, 10, 10, 255), width=8) for x in range(620, 840, 36)], alpha=0.55, blur=1.5)
    shapes(img, lambda d: [d.line((600, y, 840, y - 6), fill=(30, 10, 10, 255), width=6) for y in range(830, 1060, 40)], alpha=0.45, blur=1.5)
    # legs to the floor
    shapes(img, lambda d: (d.line((640, 1080, 560, 1120, 560, 1250), fill=(44, 42, 50, 255), width=56), d.line((760, 1080, 690, 1130, 700, 1250), fill=(40, 38, 46, 255), width=56)), blur=2)
    shapes(img, lambda d: [d.ellipse((x - 40, 1236, x + 36, 1264), fill=(36, 24, 18, 255)) for x in (552, 700)], blur=1.5)
    # head tipped toward his left shoulder, mouth open, glasses pushed up, white beard
    hx, hy = 700, 720
    shapes(img, lambda d: d.ellipse((hx - 58, hy - 70, hx + 58, hy + 66), fill=(160, 118, 98, 255)), blur=1.5)
    shapes(img, lambda d: d.chord((hx - 60, hy - 10, hx + 60, hy + 96), 0, 180, fill=(196, 194, 196, 255)), blur=2)          # beard
    shapes(img, lambda d: d.ellipse((hx - 14, hy + 26, hx + 12, hy + 44 + 3 * br), fill=(30, 18, 18, 255)), blur=1.2)        # open mouth (snoring)
    shapes(img, lambda d: d.chord((hx - 60, hy - 80, hx + 60, hy - 10), 180, 360, fill=(190, 190, 194, 255)), blur=2)         # white hair
    shapes(img, lambda d: [d.arc((hx + ox - 22, hy - 4, hx + ox, hy + 8), 0, 180, fill=(40, 24, 20, 255), width=4) for ox in (-14, 34)], blur=1)   # closed eyes
    shapes(img, lambda d: [d.ellipse((hx + ox - 20, hy - 54, hx + ox + 20, hy - 34), outline=(220, 200, 150, 255), width=4) for ox in (-24, 24)], blur=0.8)   # glasses on the forehead
    add_layer(img, lambda d: d.arc((hx - 62, hy - 74, hx + 62, hy + 70), 110, 230, fill=(255, 130, 50), width=6), 0.5, blur=4)   # fire rim (fire is left)
    # his REAL hands (appear at the 'swap' reveal): folded on his belly
    if se > 0.01:
        # 2026-12-20 00:29: the stills showed a beige blob, so the twist ("the hand on the watch isn't his") didn't read. Now two
        # flannel forearms come in from his sides and end in clearly folded hands: dark outline, interlaced finger bands with
        # knuckle bumps, two thumbs resting on top, and a warm fire rim on the left edge.
        def _folded(d):
            sk, sh, ol_ = (170, 126, 104, 255), (128, 92, 76, 255), (26, 16, 16, 255)
            d.line((610, 900, 668, 950), fill=(92, 26, 24, 255), width=40)                  # left flannel forearm
            d.line((820, 905, 772, 954), fill=(84, 24, 22, 255), width=40)                  # right flannel forearm
            d.rounded_rectangle((652, 922, 790, 996), 30, fill=ol_)                         # outline pass
            d.rounded_rectangle((658, 928, 784, 990), 26, fill=sk)                          # the clasped hands
            for k in range(4):                                                              # interlaced finger bands
                y = 940 + k * 12
                d.line((672, y, 770, y + 2), fill=sh, width=3)
                for x in (684 + 24 * k % 48, 732 + 24 * k % 48):                            # knuckle bumps, alternating
                    d.ellipse((x - 7, y - 6, x + 7, y + 4), fill=(186, 140, 116, 255))
            d.line((690, 930, 722, 920), fill=ol_, width=16); d.line((690, 930, 722, 920), fill=sk, width=10)   # thumbs on top
            d.line((752, 930, 724, 921), fill=ol_, width=16); d.line((752, 930, 724, 921), fill=sk, width=10)
        shapes(img, _folded, alpha=se, blur=1.2)
        add_layer(img, lambda d: d.arc((652, 922, 790, 996), 120, 240, fill=(255, 140, 60), width=5), 0.45 * se, blur=3)
    # the arm over the armrest
    shapes(img, lambda d: d.line((640, 840, 560, 960, 515, 1040), fill=(100, 28, 26, 255), width=46, joint="curve"), blur=2)
    hx2, hy2 = PW_HAND
    skin = tuple(int(a + (b - a) * se) for a, b in zip((162, 120, 100), (116, 120, 130))) + (255,)
    shade = tuple(int(c * 0.78) for c in skin[:3]) + (255,)
    nailc = tuple(int(a + (b - a) * se) for a, b in zip((196, 150, 130), (44, 42, 50))) + (255,)
    # 2026-12-19 18:29: rebuilt as a real hand (stills showed a 'jellyfish' of 4 vertical strands): a palm that narrows to the
    # wrist, tapered fingers that curl around the chain bow, a thumb pinching it; at the swap the palm thins, the fingers grow
    # long and bony (two visible knuckle bends) and the nails go dark.
    pw = 26 - 6 * se; ph = 24 + 14 * se
    # 2026-12-19 20:29: at phone size the swapped hand read as a small squiggle (stills 6-8). Now: a dark OUTLINE pass under the
    # whole hand (separates grey from the dark trousers), a grey WRIST that stretches out of the flannel cuff (the arm is too long),
    # and fingers that hook back UP around the chain bow like a claw instead of dangling.
    ol = (14, 12, 16, 255)
    def palm(d, c=skin, g=0):
        if se > 0.05:   # stretched wrist between the cuff and the palm
            d.polygon([(hx2 - 12 - g, hy2 - 34 - g), (hx2 + 12 + g, hy2 - 34 - g), (hx2 + 10 + g, hy2 - 6), (hx2 - 10 - g, hy2 - 6)], fill=c)
        d.polygon([(hx2 - pw - g, hy2 - 18 - g), (hx2 + pw - 2 + g, hy2 - 20 - g), (hx2 + pw + 2 + g, hy2 + ph + g), (hx2 - pw - 2 - g, hy2 + ph + 4 + g)], fill=c)
        d.ellipse((hx2 - pw - 4 - g, hy2 - 30 - g, hx2 + pw + 2 + g, hy2 - 6 + g), fill=c)                # wrist into the cuff
    if se > 0.05:
        shapes(img, lambda d: palm(d, ol, 4), alpha=0.85 * se, blur=1.5)
    shapes(img, palm, blur=1.2)
    if se > 0.2:   # tendons on the back of the hand
        shapes(img, lambda d: [d.line((hx2 - 14 + 9 * i, hy2 - 14, hx2 - 18 + 11 * i, hy2 + ph), fill=shade, width=3) for i in range(4)], alpha=se, blur=0.8)
    L = 34 + 66 * se; tips = []
    def fings(d, c=skin, g=0, rec=True):
        for i in range(4):
            x0 = hx2 - 19 + 12.5 * i; ln = L * (0.86, 1.0, 0.96, 0.78)[i]
            pts = _pw_finger(x0, hy2 + ph - 2, -0.05 * (1 - se) + (0.04 + 0.22 * se) * (i - 1.5), ln, 1.7 - 1.0 * se + 0.25 * se * (1.5 - i))   # splays into a long fan when swapped
            _pw_taper(d, pts, 13 - 1 * se + g, 7 - 1 * se + g, c)
            if rec: tips.append(pts[-1])
        th = _pw_finger(hx2 + pw, hy2 + 4, 0.9, 30 + 22 * se, -1.6)                                      # thumb pinching the bow
        _pw_taper(d, th, 12 - 2 * se + g, 8 + g, c)
        if rec: tips.append(th[-1])
    if se > 0.05:
        shapes(img, lambda d: fings(d, ol, 5, False), alpha=0.85 * se, blur=1.5)
    shapes(img, fings, blur=1.0)
    shapes(img, lambda d: [d.ellipse((x - 4 - 2 * se, y - 4 - 2 * se, x + 4 + 2 * se, y + 4 + 2 * se), fill=nailc) for x, y in tips], alpha=0.4 + 0.6 * se, blur=0.6)   # nails
    if se > 0.3:   # knuckle bumps catching the firelight
        add_layer(img, lambda d: [d.ellipse((hx2 - 25 + 12.5 * i, hy2 + ph - 6, hx2 - 15 + 12.5 * i, hy2 + ph + 4), fill=(170, 176, 190)) for i in range(4)], 0.5 * se, blur=1.5)

def _pw_watch(img, P, t):
    hx, hy = PW_HAND; run = P.get("run", 0.0)
    a = 0.10 * P.get("swing", 1.0) * math.sin(t * 2 * math.pi / 2.2)
    wx, wy = hx - 8 + PW_CHAIN * math.sin(a), hy + 26 + PW_CHAIN * math.cos(a)
    shapes(img, lambda d: d.line([(hx - 8 + k / 12 * (wx - hx + 8) + 3 * math.sin(k * 1.7), hy + 26 + k / 12 * (wy - hy - 26)) for k in range(13)], fill=(200, 160, 80, 255), width=3, joint="curve"), blur=0.6)   # chain
    R = 50
    shapes(img, lambda d: (d.ellipse((wx - 9, wy - R - 16, wx + 9, wy - R + 2), outline=(210, 170, 90, 255), width=4), d.rectangle((wx - 6, wy - R - 6, wx + 6, wy - R + 4), fill=(200, 160, 80, 255))), blur=0.6)   # bow + crown
    shapes(img, lambda d: d.ellipse((wx - R, wy - R, wx + R, wy + R), fill=(190, 150, 70, 255)), blur=0.8)
    shapes(img, lambda d: d.ellipse((wx - R + 8, wy - R + 8, wx + R - 8, wy + R - 8), fill=(226, 218, 196, 255)), blur=0.6)
    shapes(img, lambda d: [d.line((wx + (R - 14) * math.sin(k * math.pi / 6), wy - (R - 14) * math.cos(k * math.pi / 6), wx + (R - 20) * math.sin(k * math.pi / 6), wy - (R - 20) * math.cos(k * math.pi / 6)), fill=(30, 26, 24, 255), width=3) for k in range(12)], blur=0.5)
    m = (10 + run * t * 0.2) / 60 * 2 * math.pi; h = (0 + 10 / 60) / 12 * 2 * math.pi
    sec = (math.floor(t * 2) / 2 * run) * 2 * math.pi / 60 * 6 if run else 0.0     # jumps on every tick when running
    shapes(img, lambda d: (d.line((wx, wy, wx + 20 * math.sin(h), wy - 20 * math.cos(h)), fill=(20, 18, 18, 255), width=5),
                           d.line((wx, wy, wx + 32 * math.sin(m), wy - 32 * math.cos(m)), fill=(20, 18, 18, 255), width=4),
                           d.line((wx, wy, wx + 34 * math.sin(sec), wy - 34 * math.cos(sec)), fill=(150, 30, 30, 255), width=2)), blur=0.4)
    add_layer(img, lambda d: d.arc((wx - R, wy - R, wx + R, wy + R), 120, 250, fill=(255, 170, 80), width=5), 0.7, blur=2)   # firelight on the brass
    glow(img, wx - 24, wy - 20, 14, (255, 240, 210), 0.35)                                                                    # glass glint
    return wx, wy

def _pw_hand_under(img, P, t, hit):
    """Under the folded-back pillow corner: a long grey hand lying palm down on the couch seat, its index finger lifting and
    tapping its dark nail on each tick (hit), in the watch's rhythm. Eased in with lift."""
    lift = P.get("lift", 0.0); e = min(1, max(0, (lift - 0.3) / 0.7)); e = e * e * (3 - 2 * e)
    if e <= 0: return
    tx, ty = PW_TAP; up = 22 * (1 - hit); g = (116, 120, 130, 255); nail = (52, 50, 58, 255)
    shapes(img, lambda d: d.ellipse((tx - 260, ty + 60, tx + 120, ty + 170), fill=(0, 0, 0, 255)), alpha=0.5 * e, blur=16)   # its shadow
    def hand(d):
        d.line((-60, ty + 160, tx - 130, ty + 96), fill=g, width=58)                                     # forearm from under the couch back
        d.polygon([(tx - 150, ty + 60), (tx - 30, ty + 22), (tx + 4, ty + 128), (tx - 140, ty + 136)], fill=g)   # narrow, bony back of the hand
        d.ellipse((tx - 172, ty + 56, tx - 110, ty + 140), fill=g)                                      # wrist
        for k, (ln, cu) in enumerate(((176, -0.2), (196, -0.28), (166, -0.36))):                         # three long fingers, splayed flat
            pts = _pw_finger(tx - 14, ty + 56 + k * 34, math.pi / 2 + 0.02 - 0.16 * k, ln, cu)
            _pw_taper(d, pts, 30, 17, g)
            mx, my = pts[3]; d.ellipse((mx - 13, my - 12, mx + 13, my + 12), fill=(100, 104, 114, 255))   # middle knuckle
            ex, ey = pts[-1]; d.ellipse((ex - 6, ey - 11, ex + 16, ey + 11), fill=nail)                     # long dark nail
        pts = _pw_finger(tx - 30, ty + 30, math.pi / 2 - 0.25 - 0.004 * up, 190, 0.35 + 0.012 * up)     # index finger lifting
        pts = [(x, y - up * (i / 6) ** 1.2) for i, (x, y) in enumerate(pts)]
        _pw_taper(d, pts, 30, 16, g)
        mx, my = pts[3]; d.ellipse((mx - 13, my - 12, mx + 13, my + 12), fill=(100, 104, 114, 255))
        ex, ey = pts[-1]; d.ellipse((ex - 6, ey - 11, ex + 16, ey + 11), fill=nail)
        for k in range(3):                                                                                 # tendons
            d.line((tx - 130, ty + 80 + 12 * k, tx - 20, ty + 50 + 28 * k), fill=(100, 104, 114, 255), width=4)
    shapes(img, hand, alpha=e, blur=1.2)
    add_layer(img, lambda d: d.ellipse((tx + 140, ty + 26, tx + 210, ty + 46), fill=(255, 160, 80)), 0.8 * hit * e, blur=5)   # the tap catches the firelight

def _pw_pillow(img, P, t, hit):
    lift = P.get("lift", 0.0); le = lift * lift * (3 - 2 * lift); tk = P.get("tick", 0.0) * hit
    tx, ty = PW_TAP
    # the pillow itself, bobbing a hair on each tick. lift: you fold the near-left corner back: the pillow is cut at a fold line
    # that slides right, the underside flap stands up at the fold, and the couch seat (the dark gap + the hand) shows left of it.
    off = -3 * tk; xf = 430 * le
    if le > 0.01:
        shapes(img, lambda d: d.polygon([(-40, 1360), (xf + 10, 1356), (xf + 10, CH), (-40, CH)], fill=(34, 30, 40, 255)), blur=6)    # couch seat under it
        shapes(img, lambda d: [d.line((x, 1360, x - 20, CH), fill=(24, 20, 30, 255), width=5) for x in range(0, int(xf), 40)], alpha=0.6, blur=3)
        _pw_hand_under(img, P, t, hit)
    body = [(xf, 1372 + off), (520, 1350 + off), (660, 1430 + off), (640, 1720), (xf, 1720)] if le > 0.01 else [(-40, 1380 + off), (520, 1350 + off), (660, 1430 + off), (640, 1720), (-40, 1720)]
    def _soft(poly, n=10):   # round the corners: chaikin smoothing so it reads as a soft pillow, not a box
        for _ in range(3):
            q = []
            for i in range(len(poly)):
                (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % len(poly)]
                q += [(0.75 * x0 + 0.25 * x1, 0.75 * y0 + 0.25 * y1), (0.25 * x0 + 0.75 * x1, 0.25 * y0 + 0.75 * y1)]
            poly = q
        return poly
    sb = _soft(body)
    shapes(img, lambda d: d.polygon(sb, fill=(150, 140, 128, 255)), blur=8)
    # pillow 'ticking' fabric: faint blue-grey stripes running across it (masked to the pillow) + a piping seam on its top edge
    stripe = canvas((0, 0, 0), (0, 0, 0)); shapes(stripe, lambda d: d.polygon(sb, fill=(255, 255, 255, 255)), blur=6)
    m = stripe[..., :1] / max(1e-6, stripe.max())
    lay = canvas((0, 0, 0), (0, 0, 0))
    shapes(lay, lambda d: [d.line((x, 1300, x + 120, CH), fill=(255, 255, 255, 255), width=10) for x in range(-200, 720, 46)], blur=5)
    img[:] = img * (1 - 0.16 * m * (lay[..., :1] / max(1e-6, lay.max())))
    top = [p for p in sb if p[1] < 1450 and p[0] < 650]
    if len(top) > 2: shapes(img, lambda d: d.line(sorted(top), fill=(176, 166, 152, 255), width=7, joint="curve"), alpha=0.8, blur=3)
    shapes(img, lambda d: d.ellipse((120 + xf, 1440 + off, 420 + xf * 0.4, 1560 + off), fill=(110, 100, 92, 255)), alpha=0.7 * (1 - le), blur=22)   # your head's dent
    add_layer(img, lambda d: d.polygon(body[:3], fill=(255, 140, 60)), 0.05, blur=30)
    if le > 0.01:   # the folded flap: underside of the pillow standing up at the fold, catching firelight on its edge
        flap = [(xf, 1372), (xf, 1720), (xf + 70 * le, 1660), (xf + 100 * le, 1330)]
        shapes(img, lambda d: d.polygon(flap, fill=(118, 108, 100, 255)), blur=7)
        add_layer(img, lambda d: d.line((xf, 1372, xf + 100 * le, 1330), fill=(255, 150, 70), width=6), 0.35 * le, blur=4)
    if tk > 0.03 and le < 0.5:   # what the ticking looks like: tiny lint motes jump off the pillow + a faint ripple
        for k in range(5): glow(img, tx + (k - 2) * 26, ty - 40 - 50 * (1 - hit) - 8 * k, 2.2, (255, 210, 170), 0.9 * tk)
        add_layer(img, lambda d: d.ellipse((tx - 60 - 40 * (1 - hit), ty - 30, tx + 60 + 40 * (1 - hit), ty + 10), outline=(255, 190, 130), width=3), 0.5 * tk, blur=3)
    # blanket, bottom right
    shapes(img, lambda d: d.chord((380, 1500, 1200, 2100), 180, 300, fill=(46, 54, 70, 255)), alpha=0.95, blur=12)

def sc_pocketwatch(P, t):
    """Params: run (watch running: second hand jumps on ticks), swing, tick (ticking under the pillow, 0..1), lift (pillow corner
    lifts: a grey hand taps its nail in the watch's rhythm), swap (the hand holding the watch turns grey + long; Grandpa's real
    hands fade in folded on his belly), still (breath stops), lamp (fire). Uses shot-local _tl for the tick frames."""
    img = _pw_static().copy()
    lv = P.get("lamp", 1.0) * (0.92 + 0.05 * math.sin(t * 7.3) * math.sin(t * 2.1) + 0.03 * math.sin(t * 13.7))
    fx, fy = PW_FIRE
    shapes(img, lambda d: [d.ellipse((fx - 90 + 30 * k, fy + 50, fx - 40 + 30 * k, fy + 90), fill=(255, 110, 40, 255)) for k in range(6)], alpha=0.8 * lv, blur=6)   # ember bed
    glow(img, fx, fy + 70, 90, (255, 120, 40), 0.9 * lv, sy=0.4)
    glow(img, fx + 120, fy, 520, (255, 110, 40), 0.22 * lv)                    # firelight on the room
    add_layer(img, lambda d: d.polygon([(260, 1000), (330, 1000), (900, 700), (900, 1400)], fill=(255, 120, 50)), 0.04 * lv, blur=40)
    hit = _pw_hit(P.get("_tl"))
    _pw_grandpa(img, P, t)
    _pw_watch(img, P, t)
    particles(img, t, "dust", 26, (240, 700, 700, 1250), seed=611, col=(255, 170, 110), s=0.25)
    for k in range(4):   # a few sparks rising off the embers
        ph = (t * 0.6 + k * 0.27) % 1; glow(img, fx - 40 + 30 * k + 10 * math.sin(t * 3 + k), fy + 40 - 140 * ph, 2.5, (255, 170, 80), 0.9 * (1 - ph) * lv)
    _pw_pillow(img, P, t, hit)
    fog(img, t, 0.014, col=(130, 100, 80), speed=3)
    if "v" not in _PW_CACHE:
        yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)
        _PW_CACHE["v"] = np.clip(1 - (((xx - 480) / 760) ** 2 + ((yy - 1000) / 1000) ** 2), 0.3, 1)[..., None]
    img *= _PW_CACHE["v"]
    return img

# 62 Palm Circles (2026-12-19 21:50 UTC, Hairbrush spin-off): an overnight flight home for Christmas, seen from YOUR seat. Mom is
# asleep in the window seat, head against the wall, hands folded in her lap (visibly not touching you). One motivated source = her
# reading light, left on (warm cone from the overhead panel onto her lap and your open hand). Your hand lies palm-up on the blanket
# in the foreground (big, readable at phone size); a grey fingertip comes up out of the dark gap between the seats and draws Mom's
# ritual on it: three circles, then a squeeze (PS_CYCLE 2.6 s, matching sfx `trace`). The reveal is DIRECT (not a mirror like
# Hairbrush): the whole long grey arm rises out of the gap and its fingers close around yours. Life: wing strobe in the window,
# a flight-map plane crawling on the seatback screen, dust in the cone, a slow turbulence sway with damped bumps.
PS_PALM = (610, 1250)       # centre of your palm
PS_GAP = (455, 1600)        # where the arm comes up out of the dark between the seats (bottom)
PS_MOM = (300, 700)         # Mom's face
PS_LAMP = (430, 150)        # reading light in the overhead panel
PS_WIN = (70, 330, 250, 640)
PS_CYCLE = 2.6
_PS_CACHE = {}

def _ps_rot(pts, cx, cy, a):
    ca, sa = math.cos(a), math.sin(a)
    return [(cx + (x - cx) * ca - (y - cy) * sa, cy + (x - cx) * sa + (y - cy) * ca) for x, y in pts]

def _ps_static():
    if "s" in _PS_CACHE: return _PS_CACHE["s"]
    img = canvas((20, 22, 30), (12, 12, 16))
    # cabin sidewall (left): curved plastic panels, lighter near the window, seams
    shapes(img, lambda d: d.polygon([(-20, 120), (330, 170), (360, 1200), (-20, 1300)], fill=(58, 58, 64, 255)), blur=6)
    shapes(img, lambda d: [d.line((x, 160 + x * 0.1, x + 20, 1240), fill=(44, 44, 50, 255), width=4) for x in (20, 300)], alpha=0.6, blur=3)
    # oval window: night sky, a few stars, cloud tops far below lit by the moon
    x0, y0, x1, y1 = PS_WIN
    shapes(img, lambda d: d.rounded_rectangle((x0 - 26, y0 - 26, x1 + 26, y1 + 26), 100, fill=(76, 76, 82, 255)), blur=3)   # bezel
    shapes(img, lambda d: d.rounded_rectangle((x0, y0, x1, y1), 86, fill=(10, 14, 30, 255)), blur=1.5)
    shapes(img, lambda d: d.polygon([(x0, y1 - 110), (x0 + 60, y1 - 130), (x0 + 130, y1 - 112), (x1, y1 - 138), (x1, y1), (x0, y1)], fill=(52, 60, 86, 255)), blur=6)   # cloud tops
    rng = np.random.default_rng(62)
    shapes(img, lambda d: [d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(200, 210, 240, 255)) for x, y in zip(rng.uniform(x0 + 30, x1 - 30, 9), rng.uniform(y0 + 40, y1 - 160, 9))], alpha=0.7, blur=0.6)
    shapes(img, lambda d: d.rectangle((x0 + 4, y0 - 20, x1 - 4, y0 + 40), fill=(90, 90, 96, 255)), blur=2)   # window shade pulled a little down
    # overhead bins + passenger service panel with the reading lights
    shapes(img, lambda d: (d.polygon([(-20, -20), (CW + 20, -20), (CW + 20, 140), (-20, 210)], fill=(40, 40, 46, 255)),
                           d.line((-20, 200, CW + 20, 132), fill=(70, 70, 76, 255), width=6)), blur=2)
    shapes(img, lambda d: [d.ellipse((x - 18, 150 - x * 0.07 - 10, x + 18, 150 - x * 0.07 + 10), fill=(30, 30, 34, 255)) for x in (330, 520, 600)], blur=1)
    # seat in front (upper right): seat back with the screen and a folded tray; your seat's headrest edge far right
    shapes(img, lambda d: d.rounded_rectangle((500, 250, CW + 60, 980), 60, fill=(30, 36, 60, 255)), blur=2)
    shapes(img, lambda d: [d.line((520, y, CW + 40, y - 6), fill=(24, 28, 48, 255), width=3) for y in range(300, 960, 26)], alpha=0.5, blur=1.5)   # fabric weave
    shapes(img, lambda d: d.rounded_rectangle((580, 380, 830, 560), 12, fill=(8, 10, 14, 255)), blur=1)   # screen glass
    shapes(img, lambda d: d.rounded_rectangle((570, 700, 850, 780), 10, fill=(48, 50, 58, 255)), blur=1.5)   # stowed tray
    # Mom's seat (window seat): headrest + seat back behind her
    shapes(img, lambda d: d.rounded_rectangle((140, 480, 470, 1260), 70, fill=(32, 38, 64, 255)), blur=3)
    shapes(img, lambda d: d.rounded_rectangle((170, 470, 440, 590), 30, fill=(200, 200, 206, 255)), blur=2)   # white headrest cover
    # the dark gap between the seats + the armrest (from the cone down to the floor)
    shapes(img, lambda d: d.polygon([(420, 1100), (500, 1100), (520, CH + 20), (380, CH + 20)], fill=(4, 4, 6, 255)), blur=6)
    shapes(img, lambda d: d.line((400, 1120, 560, 1110), fill=(60, 60, 66, 255), width=30), blur=2)   # armrest top
    # your blanket (foreground, lower right): airline fleece with a stitched edge
    shapes(img, lambda d: d.polygon([(470, 1150), (CW + 40, 1080), (CW + 40, CH), (500, CH)], fill=(62, 40, 46, 255)), blur=3)
    shapes(img, lambda d: [d.arc((480 + k * 60, 1120 + k * 10, CW + 200, 1900), 180, 260, fill=(44, 28, 32, 255), width=4) for k in range(4)], alpha=0.5, blur=3)
    img[1200:] *= np.linspace(1.0, 0.45, CH - 1200, dtype=np.float32)[:, None, None]
    _PS_CACHE["s"] = img
    return img

def _ps_window(img, t):
    """Wing strobe: two quick white blinks every 1.4 s + a steady red nav glow at the edge."""
    x0, y0, x1, y1 = PS_WIN
    ph = t % 1.4; b = math.exp(-((ph - 0.05) / 0.03) ** 2) + 0.7 * math.exp(-((ph - 0.22) / 0.03) ** 2)
    glow(img, x1 - 40, y1 - 170, 26, (240, 246, 255), 1.6 * b)
    glow(img, x1 - 40, y1 - 170, 120, (190, 205, 255), 0.18 * b)
    glow(img, x0 + 34, y1 - 150, 10, (255, 60, 50), 0.6)

def _ps_screen(img, t):
    """Flight map on the seatback screen: a dashed route and a tiny plane crawling along it (blue-grey, dim)."""
    sx0, sy0, sx1, sy1 = 590, 390, 820, 550
    add_layer(img, lambda d: d.rectangle((sx0, sy0, sx1, sy1), fill=(30, 50, 80)), 0.35)
    add_layer(img, lambda d: [d.line((sx0 + 20 + k * 18, 500 - k * 7, sx0 + 30 + k * 18, 500 - k * 7 - 4), fill=(120, 170, 220), width=3) for k in range(11)], 0.5, blur=0.6)
    u = 0.35 + 0.05 * math.sin(t * 0.2)
    px, py = sx0 + 20 + u * 198, 500 - u * 77
    add_layer(img, lambda d: d.polygon([(px + 10, py - 4), (px - 8, py - 10), (px - 4, py), (px - 8, py + 8)], fill=(240, 240, 255)), 0.8, blur=0.6)
    glow(img, (sx0 + sx1) / 2, (sy0 + sy1) / 2, 160, (70, 110, 170), 0.10)

def _ps_mom(img, P, t):
    """Mom asleep in the window seat: head tipped against the wall, mouth a little open, scarf, a blanket, hands folded in her lap."""
    br = 0.5 + 0.5 * math.sin(t * 2 * math.pi / 4.0) * (1 - P.get("still", 0.0))
    x, y = PS_MOM
    shapes(img, lambda d: d.polygon([(150, 1300), (170, 900), (230, 830 - 6 * br), (420, 840 - 6 * br), (470, 960), (470, 1300)], fill=(70, 54, 60, 255)), blur=2.5)   # sweater
    shapes(img, lambda d: d.chord((150, 880 - 10 * br, 480, 1300), 180, 360, fill=(94, 96, 120, 255)), blur=3)        # her blanket rises
    shapes(img, lambda d: d.polygon([(230, 800), (390, 800), (400, 880), (220, 880)], fill=(150, 60, 50, 255)), blur=2)   # scarf
    shapes(img, lambda d: (d.ellipse((x - 112, y - 130, x + 96, y + 104), fill=(46, 30, 24, 255)),), blur=3)            # hair
    face = _ps_rot([(x - 72 + 144 * (0.5 + 0.5 * math.cos(a)), y - 94 + 188 * (0.5 + 0.5 * math.sin(a))) for a in [k / 24 * 2 * math.pi for k in range(24)]], x, y, -0.32)
    shapes(img, lambda d: d.polygon(face, fill=(168, 124, 102, 255)), blur=1.5)
    shapes(img, lambda d: d.polygon(_ps_rot([(x - 80, y - 110), (x + 80, y - 110), (x + 78, y - 50), (x + 20, y - 70), (x - 60, y - 40), (x - 84, y - 40)], x, y, -0.32), fill=(46, 30, 24, 255)), blur=1.5)   # fringe
    for ox in (-30, 30):
        ex, ey = _ps_rot([(x + ox, y - 6)], x, y, -0.32)[0]
        shapes(img, lambda d, ex=ex, ey=ey: d.arc((ex - 18, ey - 10, ex + 18, ey + 8), 20, 160, fill=(70, 40, 30, 255), width=4), blur=0.8)   # shut eyes
    mx, my = _ps_rot([(x + 4, y + 54)], x, y, -0.32)[0]
    shapes(img, lambda d: d.ellipse((mx - 10, my - 5, mx + 10, my + 6 + 4 * br), fill=(60, 26, 22, 255)), blur=1)        # mouth slightly open
    add_layer(img, lambda d: d.arc((x - 72, y - 94, x + 72, y + 94), 300, 60, fill=(255, 190, 120), width=5), 0.45, blur=3)   # reading-light rim
    # her hands folded on the blanket in her lap, lit by the cone: clearly NOT on you
    hx, hy = 330, 1080
    shapes(img, lambda d: (d.ellipse((hx - 80, hy - 34, hx + 30, hy + 34), fill=(172, 128, 104, 255)), d.ellipse((hx - 20, hy - 40, hx + 84, hy + 30), fill=(160, 118, 96, 255))), blur=1.4)
    shapes(img, lambda d: [d.arc((hx - 10 + k * 18, hy - 30, hx + 14 + k * 18, hy + 2), 180, 360, fill=(120, 84, 66, 255), width=3) for k in range(4)], alpha=0.8, blur=0.8)   # interlaced fingers
    shapes(img, lambda d: d.ellipse((hx + 30, hy - 30, hx + 46, hy - 18), fill=(230, 200, 120, 255)), blur=0.6)   # wedding ring catches the light

def _ps_you(img, P, t):
    """Your open hand on the blanket, palm up, fingers toward the upper left. Drawn big: it's the stage for the ritual."""
    cx, cy = PS_PALM; a = -0.55
    skin = (164, 120, 98, 255); crease = (112, 76, 60, 255)
    tr = P.get("trace", 0.0); ph = P.get("_tl", t) % PS_CYCLE
    sq = 0.0
    if ph > 2.0: u = (ph - 2.0) / 0.5; sq = math.sin(math.pi * min(1, u)) ** 2
    sq *= max(tr, P.get("grip", 0.0))
    # sleeve + wrist from the lower right
    shapes(img, lambda d: d.polygon([(cx + 120, cy + 70), (cx + 60, cy + 140), (CW + 40, CH - 60), (CW + 40, cy + 120)], fill=(80, 90, 110, 255)), blur=2.5)
    palm = _ps_rot([(cx - 95, cy - 70), (cx + 80, cy - 80), (cx + 110, cy + 60), (cx + 40, cy + 110), (cx - 90, cy + 90), (cx - 120, cy + 10)], cx, cy, a)
    shapes(img, lambda d: d.polygon(palm, fill=skin), blur=2)
    fing = []
    for i, (ln, off) in enumerate(((150, -78), (175, -26), (165, 26), (125, 72))):
        base = (cx + off, cy - 70); bend = 0.10 + 0.35 * sq          # a squeeze curls your fingers a little
        pts = _pw_finger(base[0], base[1], math.pi - 0.05 * (i - 1.5), ln, -bend * (1 if i < 2 else 0.8))
        fing.append(_ps_rot(pts, cx, cy, a))
    shapes(img, lambda d: [_pw_taper(d, f, 46, 36, skin) for f in fing], blur=1.6)
    th = _ps_rot(_pw_finger(cx + 100, cy + 10, math.pi * 0.62, 120, 0.3), cx, cy, a)
    shapes(img, lambda d: _pw_taper(d, th, 50, 38, skin), blur=1.6)
    shapes(img, lambda d: [d.line(_ps_rot([(cx - 80, cy - 20 + k * 34), (cx - 10, cy - 30 + k * 30), (cx + 80, cy - 10 + k * 26)], cx, cy, a), fill=crease, width=3, joint="curve") for k in range(3)], alpha=0.7, blur=1)   # palm lines
    add_layer(img, lambda d: d.polygon(palm, fill=(255, 200, 140)), 0.035, blur=20)   # the reading light pools on your palm

def _ps_thing(img, P, t):
    """trace 0..1: one long grey fingertip pokes up from the gap and draws three circles on your palm, then presses (squeeze).
    arm 0..1: the whole arm rises out of the gap (eased, overshoot+settle); grip 0..1: its long fingers close over your hand."""
    tr = P.get("trace", 0.0); ar = P.get("arm", 0.0); gp = P.get("grip", 0.0)
    if max(tr, ar, gp) < 0.01: return
    cx, cy = PS_PALM; ph = P.get("_tl", t) % PS_CYCLE
    k = int(ph / 0.6) if ph < 1.8 else -1
    if k >= 0:
        u = (ph - 0.6 * k) / 0.6; ang = 2 * math.pi * (u * u * (3 - 2 * u)); rr = 34
        tip = (cx - 10 + rr * math.cos(ang), cy + 6 + rr * math.sin(ang))
    else:
        u = min(1, (ph - 1.8) / 0.25); tip = (cx - 10 + 34 * (1 - u), cy + 6 + 8 * math.sin(math.pi * u))
    ae = ar if ar < 1 else 1.0
    ae = ae * ae * (3 - 2 * ae); ae += 0.06 * math.sin(math.pi * min(1, ar)) * (1 - ar)
    grey = (118, 122, 138, 255); ol = (10, 10, 14, 255)
    # the hidden part: a single long finger from the gap (only its last joints are lit)
    gx, gy = PS_GAP
    wx = gx + (cx - 135 - gx) * ae; wy = gy + (cy + 50 - gy) * ae      # wrist climbs out of the dark when the arm rises
    if ar < 0.05:
        pts = [(gx - 10, cy + 260), (gx + 20, cy + 120), (tip[0] - 120, tip[1] + 40), (tip[0] - 50, tip[1] + 10), tip]
        shapes(img, lambda d: _pw_taper(d, pts, 40, 28, ol), alpha=0.9 * tr, blur=1.5)
        shapes(img, lambda d: _pw_taper(d, pts, 30, 19, grey), alpha=tr, blur=1.0)
        shapes(img, lambda d: [d.line((x - 12, y - 3, x + 12, y + 3), fill=(84, 86, 100, 255), width=4) for x, y in pts[1:4]], alpha=tr, blur=0.8)   # knuckle creases
        shapes(img, lambda d: d.ellipse((tip[0] - 6, tip[1] - 5, tip[0] + 6, tip[1] + 5), fill=(50, 48, 58, 255)), alpha=tr, blur=0.6)   # dark nail
        add_layer(img, lambda d: d.line([(tip[0] - 120, tip[1] + 40), (tip[0] - 50, tip[1] + 10), tip], fill=(255, 200, 140), width=3), 0.35 * tr, blur=1.5)
        return
    # the arm: far too long, bent at a wrong second elbow, coming straight up out of the gap
    arm = [(gx + 10, CH + 40), (gx - 30 + 10 * math.sin(t * 0.7), gy - 260 * ae), (wx - 40, wy + 120), (wx, wy)]
    shapes(img, lambda d: _pw_taper(d, arm, 70, 46, ol), alpha=0.9, blur=2)
    shapes(img, lambda d: _pw_taper(d, arm, 58, 36, grey), blur=1.5)
    shapes(img, lambda d: [d.line((x - 14, y, x + 14, y - 4), fill=(110, 112, 126, 255), width=4) for x, y in arm[1:3]], alpha=0.8, blur=1)   # knobby elbows
    # its hand: long fingers drape over your palm and curl round the far edge (grip), tips dark
    ge = gp * gp * (3 - 2 * gp)
    tips = []
    def hand(d, c, g=0, rec=False):
        d.ellipse((wx - 40 - g, wy - 34 - g, wx + 50 + g, wy + 40 + g), fill=c)
        for i in range(4):
            x0 = wx + 30; y0 = wy - 30 + 20 * i
            pts = _pw_finger(x0, y0, 2.45 - 0.16 * i, 190 + 40 * (1.5 - abs(i - 1.5)), -0.3 - 1.3 * ge, k=7)   # across your palm, curling round its far edge
            _pw_taper(d, pts, 24 + g, 14 + g, c)
            if rec: tips.append(pts[-1])
    shapes(img, lambda d: hand(d, ol, 5), alpha=0.85, blur=1.5)
    shapes(img, lambda d: hand(d, grey, 0, True), blur=1.0)
    shapes(img, lambda d: [d.ellipse((x - 7, y - 6, x + 7, y + 6), fill=(40, 38, 46, 255)) for x, y in tips], blur=0.6)
    add_layer(img, lambda d: [d.line((wx + 30, wy - 30 + 20 * i, x, y), fill=(255, 200, 140), width=3) for i, (x, y) in enumerate(tips)], 0.25, blur=2)

def _ps_wing(img, P, t):
    """wing 0..1 (Palm Circles P2): a long grey face pressed to the OUTSIDE of the window glass. Barely there in the dark, it
    jumps out on each wing-strobe double blink (same 1.4 s clock as _ps_window), so the reveal pulses with the light."""
    w = P.get("wing", 0.0)
    if w < 0.01: return
    x0, y0, x1, y1 = PS_WIN
    ph = t % 1.4; b = math.exp(-((ph - 0.05) / 0.05) ** 2) + 0.7 * math.exp(-((ph - 0.22) / 0.05) ** 2)
    a = w * (0.45 + 0.55 * min(1.0, b))
    cx, cy = (x0 + x1) / 2 - 8, (y0 + y1) / 2 - 40      # high in the glass so both eyes clear Mom's headrest
    if "wm" not in _PS_CACHE:   # only the glass shows it: window oval minus Mom's headrest (which is inside the cabin, in front)
        m = Image.new("L", (CW, CH), 0); dm = ImageDraw.Draw(m)
        dm.rounded_rectangle((x0 + 2, y0 + 2, x1 - 2, y1 - 2), 84, fill=255); dm.rounded_rectangle((170, 470, 440, 590), 30, fill=0)
        _PS_CACHE["wm"] = (np.asarray(m.filter(ImageFilter.GaussianBlur(2)), np.float32) / 255.0)[..., None]
    base = img.copy()
    shapes(img, lambda d: d.ellipse((cx - 66, cy - 150, cx + 66, cy + 150), fill=(150, 154, 168, 255)), alpha=a, blur=4)   # long face
    shapes(img, lambda d: d.ellipse((cx - 50, cy - 120, cx + 50, cy + 80), fill=(178, 182, 196, 255)), alpha=a * 0.6, blur=10)   # pressed flat (paler)
    for ox in (-26, 26):
        shapes(img, lambda d, ox=ox: d.ellipse((cx + ox - 19, cy - 52, cx + ox + 19, cy - 2), fill=(12, 12, 16, 255)), alpha=a, blur=2)   # eye hollows
        glow(img, cx + ox, cy - 24, 5, (230, 236, 255), 1.2 * a)                                                                        # pinpoint eyes
    shapes(img, lambda d: d.line((cx - 30, cy + 74, cx + 30, cy + 80), fill=(30, 28, 34, 255), width=6), alpha=a, blur=1.5)           # slit mouth
    shapes(img, lambda d: [d.ellipse((cx + ox - 26, cy + 120, cx + ox + 26, cy + 148), fill=(120, 124, 136, 255)) for ox in (-40, 40)], alpha=a * 0.8, blur=5)   # breath fog / chin on the glass
    img[:] = base + (img - base) * _PS_CACHE["wm"]
    add_layer(img, lambda d: d.rounded_rectangle((x0, y0, x1, y1), 86, outline=(200, 210, 240), width=6), 0.25 * a * min(1.0, b), blur=4)   # glass rim catches the strobe

def sc_planeseat(P, t):
    """Overnight flight, from your seat. Params: trace (fingertip circles), arm, grip, still (Mom stops breathing), lamp."""
    img = _ps_static().copy()
    lv = P.get("lamp", 1.0) * (0.98 + 0.02 * math.sin(t * 3.1))
    _ps_window(img, t)
    _ps_wing(img, P, t)
    _ps_screen(img, t)
    # the reading-light cone: from the panel down over Mom's lap and your palm (the ONE source)
    lx, ly = PS_LAMP
    add_layer(img, lambda d: d.polygon([(lx - 20, ly), (lx + 20, ly), (PS_PALM[0] + 240, PS_PALM[1] + 140), (120, 1180)], fill=(255, 196, 130)), 0.10 * lv, blur=40)
    glow(img, lx, ly, 26, (255, 230, 180), 1.4 * lv)
    _ps_mom(img, P, t)
    _ps_you(img, P, t)
    _ps_thing(img, P, t)
    glow(img, (PS_PALM[0] + 330) / 2, (PS_PALM[1] + 1080) / 2, 360, (255, 180, 110), 0.06 * lv)
    particles(img, t, "dust", 30, (140, ly, 760, PS_PALM[1]), seed=621, col=(255, 210, 160), s=0.22)
    fog(img, t, 0.010, col=(120, 110, 110), speed=3)
    if "v" not in _PS_CACHE:
        yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)
        _PS_CACHE["v"] = np.clip(1 - (((xx - 470) / 760) ** 2 + ((yy - 980) / 1100) ** 2), 0.30, 1)[..., None]
    img *= _PS_CACHE["v"]
    # turbulence: a slow sway + a damped bump every 5.3 s (settles, never constant speed)
    ph = t % 5.3; bump = 7 * math.exp(-ph * 3) * math.sin(ph * 14)
    M = np.float32([[1, 0, 3 * math.sin(t * 0.9)], [0, 1, bump]])
    return cv2.warpAffine(img, M, (CW, CH), borderMode=cv2.BORDER_REFLECT)

SCENES = {"bedroom": sc_bedroom, "hall": sc_hall, "frontdoor": sc_frontdoor, "peephole": sc_peephole, "stairs": sc_stairs,
          "kitchen": sc_kitchen, "living": sc_living, "snowyard": sc_snowyard, "face": sc_face, "eye": sc_eye, "phone": sc_phone,
          "black": sc_black, "monitor": sc_monitor, "book": sc_book, "mirror": sc_mirror, "driveway": sc_driveway,

          "giftcloset": sc_giftcloset, "stairview": sc_stairview, "porch": sc_porch, "polar": sc_polar, "underbed": sc_underbed, "desert": sc_desert, "walkie": sc_walkie, "sky": sc_sky, "videocall": sc_videocall, "gamer": sc_gamer, "roof": sc_roof, "candle": sc_candle, "pond": sc_pond, "photos": sc_photos, "tree": sc_tree, "landline": sc_landline, "bedroomdoor": sc_bedroomdoor, "fogwindow": sc_fogwindow, "hearth": sc_hearth, "stairwell": sc_stairwell, "advent": sc_advent, "backseat": sc_backseat, "musicbox": sc_musicbox, "toothpillow": sc_toothpillow, "solstice": sc_solstice, "bunkbed": sc_bunkbed, "doorgap": sc_doorgap, "mantel": sc_mantel, "plowtuck": sc_plowtuck, "shanty": sc_shanty, "lockup": sc_lockup, "guestroom": sc_guestroom, "angelyard": sc_angelyard, "twinbeds": sc_twinbeds, "tent": sc_tent, "woodstove": sc_woodstove, "fort": sc_fort, "train": sc_train, "hairbrush": sc_hairbrush, "radiator": sc_radiator, "rocker": sc_rocker, "pocketwatch": sc_pocketwatch, "planeseat": sc_planeseat}


# ------------------------------------------------------------------ bedtimebook (2026-12-23, Reel 63 "The Last Line")
# Your bedroom on Christmas Eve, seen from your pillow. ONE motivated source: a little tabletop Christmas tree on the nightstand
# (warm multicolour bulbs, slow twinkle, one bulb dead) side-lighting Dad, asleep in the green armchair by your bed, the poem book
# open face-down on his chest, rising and falling with his breath, both hands resting on it. Cold moonlight only on the frosted
# window (snow drifting past). Foreground: your quilt, and on the right the dark gap between the mattress and the floor = under the
# bed. Params: words (0..1 the poem's lines drift up out of the under-bed dark, glowing), line (0 = "not a creature was stirring",
# 1 = "to all a good night"), finger (0..1 a long grey finger rises over the quilt edge: dip, overshoot, settle), tap (shot-local
# second of the nose tap: the tip lunges at the lens; sfx 'nosetap' lands at shot start + 0.45 s -> use tap=0.47), still (Dad's
# breath stops), lamp (tree level), book (0..1 the book slides a little: 'he's really asleep' proof stays on his chest).
BB_TREE = (250, 760)      # tree tip
BB_HEAD = (640, 700)
BB_GAP = (700, 1390)      # mouth of the under-bed dark
_BB_CACHE = {}

def _bb_static():
    if "s" in _BB_CACHE: return _BB_CACHE["s"]
    img = canvas((20, 28, 52), (12, 16, 30))
    rng = np.random.default_rng(63)
    # star wallpaper (tiny five-dot stars, faint)
    def stars(d):
        for _ in range(70):
            x, y = rng.uniform(0, CW), rng.uniform(0, 1120); r = rng.uniform(3, 6)
            d.polygon([(x + r * math.cos(a), y + r * math.sin(a)) for a in [math.pi / 2 + k * 4 * math.pi / 5 for k in range(5)]], fill=(60, 70, 110, 255))
    shapes(img, stars, alpha=0.55, blur=1.2)
    # skirting + floor (wood, boards toward the window)
    shapes(img, lambda d: d.rectangle((0, 1120, CW, 1150), fill=(34, 30, 40, 255)), blur=1)
    shapes(img, lambda d: d.rectangle((0, 1150, CW, CH), fill=(30, 22, 20, 255)))
    shapes(img, lambda d: [d.line((x, 1150, x * 1.6 - 270, CH), fill=(18, 13, 12, 255), width=3) for x in range(-200, CW + 300, 90)], alpha=0.6, blur=1.5)
    # frosted window upper left (moon + snowy trees come from window())
    window(img, 60, 230, 330, 640, 0.0, moon=0.8)
    shapes(img, lambda d: (d.rectangle((52, 222, 338, 648), outline=(40, 44, 60, 255), width=12), d.line((195, 230, 195, 640), fill=(40, 44, 60, 255), width=8), d.line((60, 435, 330, 435), fill=(40, 44, 60, 255), width=8)), blur=1)
    for cx, cy in ((60, 230), (330, 230), (60, 640), (330, 640)):   # frost creeping from the corners
        glow(img, cx, cy, 70, (190, 210, 255), 0.22)
    # nightstand (left of the chair) with a stack of books
    shapes(img, lambda d: (d.rectangle((150, 900, 360, 1130), fill=(52, 36, 28, 255)), d.rectangle((140, 885, 370, 905), fill=(66, 46, 34, 255)), d.line((170, 1010, 340, 1010), fill=(30, 20, 16, 255), width=4), d.ellipse((247, 1035, 263, 1051), fill=(120, 96, 60, 255))), blur=1.5)
    # the green armchair (velvet, rounded back, wings)
    ch = (40, 66, 52, 255); chd = (24, 40, 32, 255)
    shapes(img, lambda d: (d.rounded_rectangle((440, 540, 830, 1120), 90, fill=ch), d.polygon([(420, 640), (470, 610), (470, 980), (420, 1000)], fill=chd), d.polygon([(830, 610), (880, 650), (880, 1010), (830, 990)], fill=chd)), blur=2)
    shapes(img, lambda d: [d.arc((450 + k * 2, 550 + k * 2, 820 - k * 2, 900), 200, 340, fill=(30, 52, 40, 255), width=3) for k in range(0, 40, 9)], alpha=0.6, blur=2)   # velvet sheen lines
    shapes(img, lambda d: (d.rounded_rectangle((400, 950, 520, 1070), 34, fill=ch), d.rounded_rectangle((790, 950, 900, 1070), 34, fill=ch), d.rounded_rectangle((440, 1060, 860, 1160), 24, fill=chd)), blur=2)
    shapes(img, lambda d: [d.rectangle((x, 1150, x + 20, 1240), fill=(24, 16, 12, 255)) for x in (470, 820)], blur=1.5)
    _BB_CACHE["s"] = img
    return img

def _bb_tree(img, P, t, lv):
    tx, ty = BB_TREE
    shapes(img, lambda d: (d.rectangle((tx - 14, 870, tx + 14, 890), fill=(80, 40, 30, 255)), d.polygon([(tx, ty), (tx - 80, 875), (tx + 80, 875)], fill=(18, 44, 26, 255))), blur=1.5)
    shapes(img, lambda d: [d.line((tx - 18 - k * 14, ty + 30 + k * 26, tx + 18 + k * 14, ty + 24 + k * 26), fill=(10, 28, 16, 255), width=4) for k in range(5)], alpha=0.7, blur=1.5)
    cols = [(255, 70, 50), (255, 200, 80), (80, 190, 255), (120, 255, 130)]
    pts = [(tx + (-1) ** i * (8 + i * 6.5) * (1 if i % 2 else 0.6), ty + 18 + i * 9.5) for i in range(11)]
    shapes(img, lambda d: d.line(pts, fill=(12, 12, 10, 255), width=2), blur=0.8)
    for i, (x, y) in enumerate(pts):
        if i == 6: continue   # the dead bulb
        k = lv * (0.6 + 0.4 * (0.5 + 0.5 * math.sin(t * 1.9 + i * 2.3)) ** 2)   # eased twinkle, never on/off
        glow(img, x, y, 6, cols[i % 4], 1.7 * k); glow(img, x, y, 36, cols[i % 4], 0.22 * k)
    glow(img, tx, ty - 4, 8, (255, 220, 140), 1.4 * lv)   # star on top
    # the tree is the room's light: warm pool on the wall, the nightstand top and Dad's near side
    glow(img, tx + 40, 820, 330, (255, 160, 90), 0.30 * lv); glow(img, tx, 890, 160, (255, 190, 120), 0.35 * lv, sy=0.25)

def _bb_dad(img, P, t, lv):
    br = 0.5 + 0.5 * math.sin(t * 2 * math.pi / 4.6) * (1 - P.get("still", 0.0))
    hx, hy = BB_HEAD
    # legs (plaid pajama bottoms) + slippers
    shapes(img, lambda d: (d.line((560, 1070, 500, 1120, 500, 1250), fill=(36, 50, 74, 255), width=58), d.line((690, 1070, 640, 1130, 650, 1250), fill=(32, 46, 70, 255), width=58)), blur=2)
    shapes(img, lambda d: [d.ellipse((x - 42, 1236, x + 38, 1266), fill=(70, 26, 26, 255)) for x in (494, 650)], blur=1.5)
    # torso: plaid pajama shirt, breathing
    shapes(img, lambda d: d.polygon([(520, 1080), (770, 1080), (790 + 4 * br, 820), (650, 770 - 6 * br), (530, 820)], fill=(46, 62, 92, 255)), blur=2)
    shapes(img, lambda d: [d.line((x, 800, x - 6, 1080), fill=(110, 40, 40, 255), width=5) for x in range(545, 785, 40)], alpha=0.55, blur=1.2)
    shapes(img, lambda d: [d.line((525, y, 790, y - 5), fill=(110, 40, 40, 255), width=4) for y in range(840, 1080, 44)], alpha=0.45, blur=1.2)
    # rounded shoulders + neck so the torso stops reading as a box
    shapes(img, lambda d: (d.ellipse((500, 770, 600, 880), fill=(46, 62, 92, 255)), d.ellipse((720, 770, 820, 880), fill=(46, 62, 92, 255)), d.rectangle((616, 740, 664, 800), fill=(150, 108, 88, 255))), blur=2)
    shapes(img, lambda d: d.polygon([(560, 790), (650, 800), (740, 790), (650, 860)], fill=(200, 196, 190, 255)), alpha=0.5, blur=2)   # undershirt V
    # head tipped back + toward the tree, mouth open, stubble, glasses pushed up on the forehead
    shapes(img, lambda d: d.ellipse((hx - 56, hy - 68, hx + 56, hy + 64), fill=(168, 124, 100, 255)), blur=1.5)
    shapes(img, lambda d: d.chord((hx - 62, hy - 84, hx + 60, hy - 6), 180, 360, fill=(60, 40, 30, 255)), blur=1.5)        # brown hair
    shapes(img, lambda d: d.chord((hx - 50, hy + 4, hx + 50, hy + 64), 0, 180, fill=(110, 80, 66, 255)), alpha=0.6, blur=3)   # stubble shade
    shapes(img, lambda d: (d.arc((hx - 36, hy - 12, hx - 10, hy + 6), 20, 160, fill=(60, 36, 28, 255), width=4), d.arc((hx + 8, hy - 12, hx + 34, hy + 6), 20, 160, fill=(60, 36, 28, 255), width=4)), blur=0.8)
    shapes(img, lambda d: d.ellipse((hx - 12, hy + 26, hx + 12, hy + 42 + 4 * br), fill=(40, 20, 20, 255)), blur=1.2)
    shapes(img, lambda d: (d.ellipse((hx - 42, hy - 54, hx - 6, hy - 30), outline=(190, 190, 200, 255), width=3), d.ellipse((hx + 6, hy - 54, hx + 42, hy - 30), outline=(190, 190, 200, 255), width=3), d.line((hx - 6, hy - 44, hx + 6, hy - 44), fill=(190, 190, 200, 255), width=3)), blur=0.6)
    glow(img, hx - 30, hy - 46, 5, (255, 230, 200), 0.8 * lv * (0.6 + 0.4 * math.sin(t * 1.9)))   # bulb glint in his glasses
    # the book: open, face-down on his chest like a little roof, rides the breath; both hands on it
    by = 900 - 8 * br + 14 * P.get("book", 0.0)
    shapes(img, lambda d: (d.polygon([(530, by + 50), (650, by - 50), (770, by + 50), (758, by + 64), (650, by - 30), (542, by + 64)], fill=(130, 28, 30, 255)), d.line((650, by - 50, 650, by - 30), fill=(60, 10, 12, 255), width=4)), blur=1.2)
    add_layer(img, lambda d: d.line((540, by + 50, 650, by - 46), fill=(255, 200, 110), width=4), 0.55 * lv, blur=1)        # gold edge catching the tree
    shapes(img, lambda d: (d.line((540, by + 60, 760, by + 60), fill=(230, 220, 196, 255), width=6)), blur=0.8)               # page edges
    # arms: plaid sleeves from the shoulders, elbows out on the armrests, forearms in to the hands on the book
    sl = (40, 54, 82, 255)
    shapes(img, lambda d: (d.line((540, 830, 492, 960, 560, by + 30), fill=sl, width=52, joint="curve"), d.line((780, 830, 822, 960, 740, by + 30), fill=sl, width=52, joint="curve")), blur=2)
    shapes(img, lambda d: [d.line((x0, y0, x1, y1), fill=(110, 40, 40, 255), width=4) for x0, y0, x1, y1 in ((470, 930, 520, 920), (480, 980, 528, 976), (800, 920, 848, 930), (796, 976, 842, 984))], alpha=0.5, blur=1.2)
    glow(img, 500, 930, 90, (255, 150, 80), 0.22 * lv, sy=1.4)   # tree light on his near sleeve (soft, not a line: the 06:29 line read as a wire)
    for x0 in (575, 725):   # hands resting on the cover
        shapes(img, lambda d, x0=x0: (d.rounded_rectangle((x0 - 26, by + 10, x0 + 26, by + 40), 12, fill=(168, 124, 100, 255)), *[d.line((x0 - 18 + j * 12, by + 34, x0 - 20 + j * 12, by + 52), fill=(160, 116, 92, 255), width=8) for j in range(4)]), blur=1)
    # warm rim on his tree side (left), cool fill is the window's job
    add_layer(img, lambda d: d.arc((hx - 58, hy - 70, hx + 58, hy + 66), 120, 250, fill=(255, 160, 90), width=6), 0.6 * lv, blur=3)
    shapes(img, lambda d: d.ellipse((hx + 10, hy - 66, hx + 70, hy + 66), fill=(0, 0, 0, 255)), alpha=0.25, blur=14)

def _bb_words(img, P, t):
    w = P.get("words", 0.0)
    if w <= 0.01: return
    txt = ["...not a creature", "was stirring..."] if P.get("line", 0) < 0.5 else ["...and to all", "a good night."]
    f = _ad_font(46)
    gx, gy = BB_GAP
    ph = (t * 0.13) % 1.0                                       # the two lines drift up together as one block, then fade
    for i, s in enumerate(txt):
        # 06:29 render 1: drifting 300 px up put the lines into film2's caption band (CAP_Y) and the say text -> a short 120 px drift
        # (scene y 1180..1408) that, with the story's wide cams (zoom <= 1.45, cy 0.52-0.56), always lands below the captions
        y = gy - 90 - ph * 120 + i * 62; x = gx - 300 + 22 * i + 16 * math.sin(t * 0.8 + i)
        a = w * min(1, math.sin(math.pi * ph) * 1.6)
        add_layer(img, lambda d, s=s, x=x, y=y: d.text((x, y), s, font=f, fill=(255, 216, 150)), 0.95 * a, blur=0.6)
        add_layer(img, lambda d, s=s, x=x, y=y: d.text((x, y), s, font=f, fill=(255, 170, 90)), 0.5 * a, blur=8)
    glow(img, gx, gy + 40, 160, (255, 160, 80), 0.18 * w, sy=0.4)   # the voice's warm breath at the mouth of the dark

def _bb_finger(img, P, t):
    """A grey hand comes up out of the under-bed dark, grips the quilt edge (three short fingers hooked over it) and one long
    index finger unfolds toward the lens. finger 0..1: anticipation dip, overshoot, settle. tap: the fingertip lunges at you."""
    fi = P.get("finger", 0.0)
    if fi <= 0.01: return
    tl = P.get("_tl"); tl = t if tl is None else tl
    e = max(0.0, fi - 0.10 * math.sin(math.pi * min(1, fi / 0.25)) * (fi < 0.25))
    e = e * 1.08 if fi < 0.9 else 1.08 - 0.08 * (fi - 0.9) / 0.1
    tp = P.get("tap"); lunge = 0.0
    if tp is not None:
        dt = tl - tp
        if -0.3 < dt < 0: lunge = -0.25 * math.sin(math.pi * (dt + 0.3) / 0.3)
        elif 0 <= dt < 0.7: lunge = math.exp(-dt / 0.14)
    skin = (124, 128, 126, 255); dk = (62, 64, 66, 255); nail = (78, 76, 80, 255)
    hx, hy = 690, 1400 + 240 * (1 - min(1, e * 1.6))            # the hand rises to the quilt edge first
    sc = 1.0 + 0.55 * max(0, lunge)
    def hand(d):
        d.line((hx + 60, CH + 40, hx + 20, hy + 40), fill=dk, width=70)                                 # wrist out of the dark
        d.ellipse((hx - 62, hy - 36, hx + 70, hy + 54), fill=skin)                                     # back of the hand
        for j, (dx, L) in enumerate(((-50, 52), (-20, 64), (14, 58))):                                 # three fingers hooked over the edge
            d.line((hx + dx, hy - 10, hx + dx - 8, hy - 10 - 0.45 * L, hx + dx - 20, hy - 10 - 0.2 * L), fill=skin, width=24, joint="curve")   # up and over, hooking back down toward us
            d.ellipse((hx + dx - 30, hy - 10 - 0.26 * L, hx + dx - 12, hy - 10 - 0.08 * L), fill=nail)
    shapes(img, hand, blur=1.6)
    if e > 0.35:   # the long index finger unfolds toward you
        u = min(1, (e - 0.35) / 0.65)
        # it points AT you, so it is foreshortened: short, thick, aimed up-left at the middle of the frame, tip swelling as it nears
        ang = math.radians(222 - 10 * u); ln = (90 + 230 * u) * (1 + 0.25 * max(0, lunge))
        pts = _pw_finger(hx + 30, hy - 30, ang, ln, math.radians(-30) * (1 - u) + math.radians(6), k=7)
        if lunge > 0: pts = [(x - 70 * lunge * i / 7, y - 50 * lunge * i / 7) for i, (x, y) in enumerate(pts)]
        shapes(img, lambda d: _pw_taper(d, pts, 46 * sc, (34 + 10 * u) * sc, skin), blur=1.5 + 4 * max(0, lunge))   # out of focus when it's at the lens
        for k in (2, 4):
            x, y = pts[k]; shapes(img, lambda d, x=x, y=y: d.arc((x - 18 * sc, y - 8, x + 18 * sc, y + 8), 200, 340, fill=dk, width=3), blur=1)
        tx, ty = pts[-1]
        shapes(img, lambda d: d.ellipse((tx - 15 * sc, ty - 13 * sc, tx + 13 * sc, ty + 15 * sc), fill=nail), blur=1 + 4 * max(0, lunge))
        add_layer(img, lambda d: d.line(pts, fill=(255, 160, 90), width=4), 0.3, blur=3)              # tree rim along the top
        if lunge > 0.05:
            r = 60 + 260 * (1 - lunge)
            add_layer(img, lambda d: d.ellipse((tx - r, ty - r, tx + r, ty + r), outline=(255, 235, 220), width=6), 0.35 * lunge, blur=6)
    add_layer(img, lambda d: d.arc((hx - 62, hy - 36, hx + 70, hy + 54), 190, 300, fill=(255, 160, 90), width=5), 0.35, blur=3)

def sc_bedtimebook(P, t):
    img = _bb_static().copy()
    lv = P.get("lamp", 1.0) * (0.95 + 0.05 * math.sin(t * 2.1) * math.sin(t * 0.6))
    # snow drifting past the window (only cold thing that moves)
    particles(img, t, "snow", 40, (64, 234, 326, 636), seed=631, col=(220, 230, 255), s=0.6)
    _bb_tree(img, P, t, lv)
    _bb_dad(img, P, t, lv)
    particles(img, t, "dust", 30, (140, 640, 560, 1100), seed=632, col=(255, 200, 140), s=0.25)
    # foreground: your quilt (patchwork, soft) and the dark gap under the bed on the right
    shapes(img, lambda d: d.polygon([(560, CH), (640, 1380), (CW, 1330), (CW, CH)], fill=(2, 2, 4, 255)), blur=6)
    shapes(img, lambda d: d.chord((-420, 1370, 760, 2300), 180, 360, fill=(84, 52, 60, 255)), blur=10)
    shapes(img, lambda d: [d.rectangle((x, 1440, x + 70, CH), outline=(58, 34, 42, 255), width=5) for x in range(-20, 700, 140)], alpha=0.5, blur=6)
    add_layer(img, lambda d: d.arc((-420, 1370, 760, 2300), 230, 320, fill=(255, 150, 90), width=8), 0.35 * lv, blur=6)   # tree light on the quilt crest
    _bb_words(img, P, t)
    _bb_finger(img, P, t)
    fog(img, t, 0.012, col=(120, 110, 130), speed=3)
    if "v" not in _BB_CACHE:
        yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)
        _BB_CACHE["v"] = np.clip(1 - (((xx - 480) / 780) ** 2 + ((yy - 880) / 1000) ** 2), 0.3, 1)[..., None]
    img *= _BB_CACHE["v"]
    return img

SCENES["bedtimebook"] = sc_bedtimebook

def render(scene, P, t):
    img = SCENES[scene](P, t)
    if scene not in ("black",):
        bloom(img, P.get("bloom", 0.55))
    return np.clip(grade(img), 0, 1)


# ------------------------------------------------------------------ airbed (2026-12-23 07:29 run, Reel 64 "Spider Fingers")
# Christmas morning, 5:58 AM, seen from your pillow at the edge of your bed. ONE motivated source: a little amber plug-in nightlight
# low on the far wall, raking across the floorboards and side-lighting Grandma, asleep on an air mattress on your floor (staying for
# Christmas): pink sleep mask, curlers, mouth open, a granny-square blanket, BOTH hands folded on her chest (the proof). Cold pre-dawn
# blue only in the window (snow). Presents stacked by the door. Foreground: your quilt and your own arm lying along the bed edge
# (wrist far, shoulder at the lens). Params: walk (0..1 two grey fingers walk up your arm, wrist -> elbow -> shoulder/neck, alternating
# eased steps; the hand's long grey wrist trails back over the bed edge), knuck (0..1 the fingers stretch and grow extra knuckles),
# still (Grandma's breath stops), lamp (nightlight level), lift (0..1 the walking stops, both fingers raised = "it noticed").
AB_NL = (690, 800)       # nightlight (right of her, so it rakes across her instead of blowing out her hands)
AB_STEP = 0.4            # one finger step (lift, swing, plant) = one sfx fingerwalk pat
AB_HEAD = (232, 975)     # Grandma's head on her pillow
AB_ARM = [(196, 1296), (500, 1402), (930, 1640)]   # your wrist -> elbow -> shoulder (off frame)
_AB_CACHE = {}

def _ab_static():
    if "s" in _AB_CACHE: return _AB_CACHE["s"]
    img = canvas((22, 22, 34), (14, 12, 18))
    rng = np.random.default_rng(64)
    # wallpaper: faint vertical stripes + tiny holly sprigs
    shapes(img, lambda d: [d.line((x, 0, x, 820), fill=(34, 30, 44, 255), width=10) for x in range(0, CW, 48)], alpha=0.5, blur=2)
    def holly(d):
        for _ in range(40):
            x, y = rng.uniform(0, CW), rng.uniform(40, 780)
            d.ellipse((x - 5, y - 3, x + 5, y + 3), fill=(36, 54, 44, 255)); d.ellipse((x + 2, y - 2, x + 8, y + 4), fill=(70, 30, 34, 255))
    shapes(img, holly, alpha=0.6, blur=1.2)
    # window (pre-dawn blue) upper right, frame + mullions
    window(img, 570, 150, 820, 520, 0.0, moon=0.15)
    shapes(img, lambda d: (d.rectangle((562, 142, 828, 528), outline=(38, 40, 56, 255), width=12), d.line((695, 150, 695, 520), fill=(38, 40, 56, 255), width=8),
                           d.line((570, 335, 820, 335), fill=(38, 40, 56, 255), width=8), d.rectangle((548, 524, 842, 540), fill=(44, 44, 58, 255))), blur=1)
    glow(img, 695, 335, 230, (90, 120, 200), 0.18)
    # door on the left, closed, brass knob
    shapes(img, lambda d: (d.rectangle((50, 250, 300, 822), fill=(40, 32, 34, 255)), d.rectangle((50, 250, 300, 822), outline=(28, 22, 24, 255), width=10),
                           d.rectangle((86, 300, 264, 520), outline=(32, 26, 28, 255), width=6), d.rectangle((86, 570, 264, 790), outline=(32, 26, 28, 255), width=6),
                           d.ellipse((262, 540, 284, 562), fill=(120, 96, 50, 255))), blur=1.5)
    # skirting + floorboards in perspective toward the far wall
    shapes(img, lambda d: d.rectangle((0, 808, CW, 830), fill=(36, 30, 34, 255)), blur=1)
    shapes(img, lambda d: d.rectangle((0, 830, CW, CH), fill=(34, 24, 20, 255)))
    shapes(img, lambda d: [d.line((450 + (x - 450) * 0.55, 830, x, CH), fill=(20, 14, 12, 255), width=3) for x in range(-600, CW + 700, 95)], alpha=0.6, blur=1.5)
    # presents stacked by the door (Christmas morning), ribbons
    for (x0, y0, x1, y1, c, r) in ((70, 742, 190, 836, (120, 30, 34), (220, 190, 90)), (176, 770, 268, 840, (30, 80, 60), (230, 220, 210)), (104, 690, 170, 744, (40, 60, 120), (220, 190, 90))):
        shapes(img, lambda d, x0=x0, y0=y0, x1=x1, y1=y1, c=c, r=r: (d.rectangle((x0, y0, x1, y1), fill=c + (255,)), d.line(((x0 + x1) // 2, y0, (x0 + x1) // 2, y1), fill=r + (255,), width=6),
                                                                       d.line((x0, (y0 + y1) // 2, x1, (y0 + y1) // 2), fill=r + (255,), width=6)), blur=1.2)
    # the air mattress: pale grey-blue vinyl, puffy rim, quilting ridges
    shapes(img, lambda d: d.rounded_rectangle((90, 905, 830, 1190), 60, fill=(70, 84, 104, 255)), blur=3)
    shapes(img, lambda d: [d.line((120, y, 800, y), fill=(56, 68, 88, 255), width=5) for y in range(960, 1180, 44)], alpha=0.6, blur=3)
    shapes(img, lambda d: d.rounded_rectangle((90, 1150, 830, 1215), 30, fill=(44, 54, 70, 255)), blur=3)   # side wall of the mattress
    _AB_CACHE["s"] = img
    return img

def _ab_grandma(img, P, t, lv):
    br = 0.5 + 0.5 * math.sin(t * 2 * math.pi / 4.2) * (1 - P.get("still", 0.0))
    hx, hy = AB_HEAD
    # pillow
    shapes(img, lambda d: d.rounded_rectangle((120, 920, 350, 1040), 40, fill=(190, 186, 176, 255)), blur=2.5)
    # body under the granny-square blanket (rises with the breath)
    top = 990 - 10 * br
    shapes(img, lambda d: d.polygon([(300, top), (520, top - 20 - 6 * br), (790, 1010), (800, 1150), (300, 1160)], fill=(92, 40, 46, 255)), blur=2.5)
    cols = [(150, 110, 50), (60, 100, 80), (130, 50, 60), (180, 160, 130)]
    def squares(d):
        for i, x in enumerate(range(320, 790, 58)):
            for j, y in enumerate(range(int(top) + 30, 1150, 58)):
                c = cols[(i + j) % 4]
                d.rectangle((x, y, x + 46, y + 46), outline=c + (255,), width=5); d.rectangle((x + 16, y + 16, x + 30, y + 30), fill=c + (255,))
    shapes(img, squares, alpha=0.5, blur=1.5)
    # Part 2: head shake (eased, slow 1.1 s swing) - everything on the head moves with hx
    sh = eio_(min(1.0, P.get("shake", 0.0)))
    if sh > 0: hx = hx + 14 * sh * math.sin(t * 2 * math.pi / 1.1)
    msk = eio_(min(1.0, P.get("mask", 0.0)))
    # head: grey curlers, face toward us, pink sleep mask, mouth open
    shapes(img, lambda d: d.ellipse((hx - 58, hy - 62, hx + 58, hy + 62), fill=(176, 136, 116, 255)), blur=1.5)
    shapes(img, lambda d: [d.rounded_rectangle((hx - 64 + k * 30, hy - 84 + abs(k - 2) * 8, hx - 36 + k * 30, hy - 50 + abs(k - 2) * 8), 10, fill=(170, 170, 180, 255)) for k in range(5)], blur=1)
    if msk > 0.05:   # Part 2: her eyes are open under the lifted mask, wide, pupils turned to YOU (down-right, toward the lens)
        ea = min(1.0, msk * 1.6)   # shapes() (alpha-over), not add_layer (additive light can't draw dark pupils)
        shapes(img, lambda d: [d.ellipse((hx + k * 24 - 15, hy - 20, hx + k * 24 + 15, hy - 2), fill=(214, 204, 190, 255)) for k in (-1, 1)], alpha=0.95 * ea, blur=0.8)
        shapes(img, lambda d: [d.ellipse((hx + k * 24 - 5, hy - 19, hx + k * 24 + 13, hy - 1), fill=(60, 44, 36, 255)) for k in (-1, 1)], alpha=ea, blur=0.5)   # iris
        shapes(img, lambda d: [d.ellipse((hx + k * 24 + 0, hy - 14, hx + k * 24 + 8, hy - 6), fill=(8, 6, 6, 255)) for k in (-1, 1)], alpha=ea, blur=0.4)      # pupil
        shapes(img, lambda d: [d.arc((hx + k * 24 - 17, hy - 26, hx + k * 24 + 17, hy - 2), 200, 340, fill=(96, 60, 52, 255), width=3) for k in (-1, 1)], alpha=0.8 * ea, blur=0.6)
    my = -40 * msk   # the mask slides up onto her curlers
    shapes(img, lambda d: (d.rounded_rectangle((hx - 56, hy - 26 + my, hx + 56, hy + 6 + my), 14, fill=(210, 110, 140, 255)), d.line((hx - 56, hy - 10 + my, hx - 70, hy - 20 + my), fill=(210, 110, 140, 255), width=6)), blur=1.2)
    mo = P.get("mouth", 0.0)   # mouthing words: lips open/close on a 0.32 s syllable clock (silent), else the sleep-open mouth
    if mo > 0: mh = 4 + 14 * mo * abs(math.sin(t * math.pi / 0.32))
    else: mh = 16 + 5 * br
    if msk > 0.5 and mo <= 0: mh = 6   # awake and holding her breath: mouth pressed small
    shapes(img, lambda d: d.ellipse((hx - 14, hy + 22, hx + 14, hy + 22 + mh), fill=(50, 22, 24, 255)), blur=1.2)
    # her hands: BOTH folded on her chest, on top of the blanket = the proof (big, lit, readable at phone size)
    hy2 = top + 8
    # lilac nightgown sleeves come in from her sides, the two hands lie one over the other, fingers across (folded, readable)
    shapes(img, lambda d: (d.line((330, hy2 + 60, 372, hy2 + 8), fill=(120, 104, 140, 255), width=34), d.line((470, hy2 + 64, 428, hy2 + 10), fill=(120, 104, 140, 255), width=34)), blur=2)
    shapes(img, lambda d: (d.ellipse((350, hy2 - 22, 420, hy2 + 22), fill=(176, 134, 112, 255)), d.ellipse((384, hy2 - 16, 452, hy2 + 26), fill=(186, 144, 122, 255))), blur=1)
    shapes(img, lambda d: [d.line((392, hy2 - 8 + j * 9, 446, hy2 - 10 + j * 9), fill=(150, 108, 90, 255), width=2) for j in range(4)], alpha=0.8, blur=0.6)   # finger lines
    shapes(img, lambda d: d.ellipse((392, hy2 + 8, 404, hy2 + 18), fill=(220, 200, 120, 255)), blur=0.5)   # her wedding ring glint
    # nightlight side-light on her face + hands, cool window rim on the far side
    glow(img, hx + 70, hy, 120, (255, 170, 90), 0.14 * lv); glow(img, 410, hy2, 90, (255, 180, 110), 0.12 * lv)
    add_layer(img, lambda d: d.arc((hx - 60, hy - 64, hx + 60, hy + 64), 300, 60, fill=(255, 170, 100), width=6), 0.5 * lv, blur=3)

def _ab_under(img, P, t):
    """Part 2: two pale eyes in the black gap under YOUR bed (left), blinking once, and a too-wide grin when gap>0.6."""
    g = min(1.0, P.get("gap", 0.0))
    if g <= 0.02: return
    ex, ey = 150 + 6 * math.sin(t * 0.7), 1232
    blink = 1.0 - (1.0 if (t % 3.7) < 0.12 else 0.0)
    a = eio_(g)
    add_layer(img, lambda d: [d.ellipse((ex + k * 58 - 13, ey - 7 * blink, ex + k * 58 + 13, ey + 7 * blink), fill=(226, 230, 214)) for k in (0, 1)], 0.95 * a, blur=1.2)
    shapes(img, lambda d: [d.ellipse((ex + k * 58 - 3, ey - 5 * blink, ex + k * 58 + 5, ey + 5 * blink), fill=(10, 8, 8, 255)) for k in (0, 1)], alpha=a, blur=0.6)
    glow(img, ex + 29, ey, 70, (160, 170, 150), 0.10 * a)
    if g > 0.6:
        k2 = (g - 0.6) / 0.4
        add_layer(img, lambda d: d.arc((ex - 30, ey - 6, ex + 88, ey + 40), 20, 160, fill=(200, 200, 186), width=4), 0.8 * k2, blur=1)

def _ab_grip(img, P, t, qd):
    """Part 2: long grey fingers hooked over YOUR bed edge (left, from the gap), gripping the quilt as it slides."""
    gr = eio_(min(1.0, P.get("grip", 0.0)))
    if gr <= 0.02: return
    skin = (128, 132, 130, 255); nail = (84, 80, 86, 255)
    for k in range(4):
        bx = 250 + k * 38; by = 1258 - k * 2 + qd
        L = (40 + 60 * gr) * (1.0 if k in (1, 2) else 0.82)
        pts = [(bx - 10, by + 40), (bx - 4, by - 6), (bx + 8, by - L * 0.55), (bx + 22, by - L * 0.35 + 8)]
        shapes(img, lambda d, pts=pts: d.line(pts, fill=skin, width=15, joint="curve"), blur=1.4)
        shapes(img, lambda d, pts=pts: d.ellipse((pts[-1][0] - 7, pts[-1][1] - 6, pts[-1][0] + 7, pts[-1][1] + 6), fill=nail), blur=1)
    add_layer(img, lambda d: d.line((230, 1250 + qd, 400, 1240 + qd), fill=(255, 170, 100), width=4), 0.3 * gr, blur=3)   # nightlight rim on the knuckles

def _ab_arm(img, P, t, lv):
    """Your own arm lying along the bed edge: pale hand at the far (wrist) end, red snowflake pajama sleeve toward the lens."""
    (wx, wy), (ex, ey), (sx, sy) = AB_ARM
    skin = (196, 150, 128, 255)
    shapes(img, lambda d: (d.line((wx, wy, ex, ey), fill=skin, width=58), d.ellipse((wx - 70, wy - 34, wx + 20, wy + 30), fill=skin),
                           *[d.line((wx - 50, wy - 20 + j * 13, wx - 104, wy - 30 + j * 15), fill=skin, width=13) for j in range(4)]), blur=1.5)
    sl = (130, 30, 36, 255)
    shapes(img, lambda d: (d.line((wx + 150, wy + 52, ex, ey, sx, sy), fill=sl, width=96, joint="curve"), d.ellipse((wx + 120, wy + 4, wx + 200, wy + 100), fill=sl)), blur=2)
    def flakes(d):
        for k in range(9):
            u = k / 8; x = wx + 170 + (sx - wx - 170) * u; y = wy + 60 + (sy - wy - 60) * u + 14 * math.sin(k * 2.1)
            for a in range(3):
                an = a * math.pi / 3; r = 9 + 8 * u
                d.line((x - r * math.cos(an), y - r * math.sin(an), x + r * math.cos(an), y + r * math.sin(an)), fill=(230, 226, 220, 255), width=3)
    shapes(img, flakes, alpha=0.7, blur=1)
    add_layer(img, lambda d: d.line((wx - 60, wy - 30, ex, ey - 28), fill=(255, 170, 100), width=6), 0.35 * lv, blur=4)   # nightlight rim along the top of your arm

def _ab_point(u):
    (x0, y0), (x1, y1), (x2, y2) = AB_ARM
    if u < 0.45:
        k = u / 0.45; return x0 + 40 + (x1 - x0 - 40) * k, y0 - 26 + (y1 - y0) * k
    k = (u - 0.45) / 0.55; k = min(1.0, k * 0.82)
    return x1 + (x2 - x1) * k, y1 - 26 + (y2 - y1) * k - 30 * k

def _ab_fingers(img, P, t):
    wk = P.get("walk", 0.0)
    if wk <= 0.005: return
    kn = eio_(P.get("knuck", 0.0)); lift = eio_(P.get("lift", 0.0))
    # stepping: progress comes in eased steps (each step = one finger lifts, swings, plants) so it never moves at constant speed
    # steps are timed on the shot clock (AB_STEP s each) so sfx 'fingerwalk' pats land on every plant; the planted point surges
    # forward in an eased lurch each step around the (linearly interpolated) walk value instead of gliding at constant speed
    tl = P.get("_tl"); tl = t if tl is None else tl
    base = int(tl // AB_STEP); fr = (tl % AB_STEP) / AB_STEP
    ease = fr * fr * (3 - 2 * fr)
    u = max(0.0, min(1.0, wk - 0.035 * (1 - ease) * (1 - lift)))
    px, py = _ab_point(u)
    sc = 1.0 + 1.1 * u ** 1.6                                  # nearer the lens = bigger
    blur = 1.4 + 5 * max(0, u - 0.8) / 0.2
    skin = (128, 132, 130, 255); dk = (66, 68, 70, 255); nail = (84, 80, 86, 255)
    # back of the hand hovers just past the planted tips, the long grey wrist trails back over the bed edge into the dark
    hx, hy = px - 30 * sc, py - 92 * sc
    ox, oy = 40, 1236                                          # where it came up over the edge (near your wrist)
    shapes(img, lambda d: d.line((ox, oy + 40, (ox + hx) / 2 - 20, (oy + hy) / 2 - 40, hx, hy), fill=dk, width=int(40 * sc ** 0.6), joint="curve"), blur=blur)
    shapes(img, lambda d: d.ellipse((hx - 36 * sc, hy - 24 * sc, hx + 40 * sc, hy + 26 * sc), fill=skin), blur=blur)
    for i in range(2):                                         # index + middle finger, alternate steps
        mine = (base + i) % 2 == 0
        up = (math.sin(math.pi * fr) if mine else 0.0) * (1 - lift) + lift
        L = (140 + 120 * kn) * sc
        kx, ky = hx - 22 * sc + 40 * sc * i, hy + 20 * sc
        tx = px - 26 * sc + 38 * sc * i + (14 * sc if mine else 0) * (1 - fr)
        ty = py - 4 - up * 46 * sc
        mx, my = (kx + tx) / 2 - (26 + 40 * kn) * sc * (1 if i == 0 else -0.6), min(ky, ty) - (40 + 70 * kn) * sc   # knuckle arch high above
        pts = [(kx, ky), (mx, my), (tx, ty)]
        shapes(img, lambda d, pts=pts: d.line(pts, fill=skin, width=int(15 * sc), joint="curve"), blur=blur)
        nk = 1 + int(round(5 * kn))                               # extra knuckles: dark creases along the finger
        for j in range(1, nk + 1):
            q = j / (nk + 1); seg = pts[0] if q < 0.5 else pts[1]
            a2 = q * 2 if q < 0.5 else (q - 0.5) * 2; nxt = pts[1] if q < 0.5 else pts[2]
            cx, cy = seg[0] + (nxt[0] - seg[0]) * a2, seg[1] + (nxt[1] - seg[1]) * a2
            shapes(img, lambda d, cx=cx, cy=cy: d.arc((cx - 9 * sc, cy - 5 * sc, cx + 9 * sc, cy + 5 * sc), 200, 340, fill=dk, width=max(2, int(3 * sc))), blur=blur)
        shapes(img, lambda d, tx=tx, ty=ty: d.ellipse((tx - 8 * sc, ty - 7 * sc, tx + 8 * sc, ty + 7 * sc), fill=nail), blur=blur)
        if not mine and lift < 0.5:                             # the planted tip dents your sleeve a little
            add_layer(img, lambda d, tx=tx, ty=ty: d.ellipse((tx - 20 * sc, ty + 4, tx + 20 * sc, ty + 14 * sc), fill=(0, 0, 0)), 0.25, blur=4)
    add_layer(img, lambda d: d.arc((hx - 46 * sc, hy - 30 * sc, hx + 50 * sc, hy + 34 * sc), 190, 300, fill=(255, 170, 100), width=5), 0.35, blur=3)

def sc_airbed(P, t):
    img = _ab_static().copy()
    lv = P.get("lamp", 1.0) * (0.96 + 0.04 * math.sin(t * 1.3) * math.sin(t * 0.37))
    particles(img, t, "snow", 34, (576, 158, 814, 514), seed=641, col=(200, 215, 255), s=0.5)
    # the nightlight: small amber dome in a wall socket = the room's one warm light, raking across the boards
    nx, ny = AB_NL
    shapes(img, lambda d: (d.rounded_rectangle((nx - 22, ny - 30, nx + 22, ny + 16), 8, fill=(200, 196, 186, 255)), d.chord((nx - 20, ny - 42, nx + 20, ny - 2), 180, 360, fill=(255, 190, 110, 255))), blur=1)
    glow(img, nx, ny - 20, 12, (255, 210, 140), 1.2 * lv); glow(img, nx, ny, 260, (255, 150, 70), 0.22 * lv)
    glow(img, nx - 120, 900, 420, (255, 140, 70), 0.14 * lv, sy=0.35)   # pool on the floor
    _ab_grandma(img, P, t, lv)
    particles(img, t, "dust", 26, (200, 640, 640, 1000), seed=642, col=(255, 200, 140), s=0.22)
    # foreground: your bed. the edge runs across the frame, quilt beyond it toward the lens, a black gap under the edge at the left
    shapes(img, lambda d: d.polygon([(0, 1200), (CW, 1150), (CW, 1236), (0, 1290)], fill=(4, 3, 6, 255)), blur=5)            # the dark under your bed
    _ab_under(img, P, t)
    pl = eio_(min(1.0, P.get("pull", 0.0)))
    tl = P.get("_tl"); tl = t if tl is None else tl
    jerk = pl * 10 * max(0.0, math.sin(tl * 2 * math.pi / 0.9)) ** 6     # small tugs on top of the slide (never a constant glide)
    qx, qd = -70 * pl - jerk, 18 * pl + 0.4 * jerk                          # quilt slides left toward the gap, its left edge sags over it
    shapes(img, lambda d: d.polygon([(0, 1262 + qd), (CW, 1206), (CW, CH), (0, CH)], fill=(70, 58, 80, 255)), blur=6)              # quilt top
    shapes(img, lambda d: [d.line((x + qx, 1262 - x * 0.06, x + 260 + qx, CH), fill=(52, 42, 60, 255), width=5) for x in range(-200, CW + 150, 150)], alpha=0.5, blur=6)
    _ab_grip(img, P, t, qd)
    add_layer(img, lambda d: d.line((0, 1262, CW, 1206), fill=(255, 160, 90), width=6), 0.3 * lv, blur=5)                 # nightlight on the quilt edge
    _ab_arm(img, P, t, lv)
    _ab_fingers(img, P, t)
    fog(img, t, 0.010, col=(120, 110, 130), speed=3)
    if "v" not in _AB_CACHE:
        yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)
        _AB_CACHE["v"] = np.clip(1 - (((xx - 430) / 760) ** 2 + ((yy - 1000) / 980) ** 2), 0.3, 1)[..., None]
    img *= _AB_CACHE["v"]
    return img

SCENES["airbed"] = sc_airbed


# ------------------------------------------------------------------ tuckbed (2026-12-23 09:29 run, Reel 65 "Snug as a Bug")
# Your bed after a nightmare, seen from your pillow down the length of the quilt toward your feet. ONE motivated source: a star
# projector on the nightstand (right) throwing a slow-turning field of cyan stars over the walls, the ceiling and the quilt
# (= the effect alive in the air; it also gives the scene its own look: cool teal, not the amber lamps of the last Reels).
# Mom is sleeping in your bed behind you: her arm (oatmeal cardigan) lies across your chest in the foreground, wedding ring, and
# her OTHER hand holds your shoulder at the lower right = "both of Mom's hands are on me" (big, lit, readable at phone size).
# Far end: your two feet make bumps under the quilt in front of a wooden footboard; a dark doorway behind it on the left.
# Params: tuck (0..1 long grey fingers come over the footboard corners and push the quilt in; the quilt pulls tight around your
# feet), pat (1 = a flat grey hand pats your feet three times on the SHOT CLOCK, TB_PAT s apart from +TB_PAT; sfx 'pat3' lands on
# each), face (0..1 a flat pale face rises over the middle of the footboard, eased with overshoot), grip (0..1 Mom's fingers curl
# tight on your chest), still (her breath stops), lamp (projector level).
TB_PAT = 0.5
TB_PROJ = (800, 1010)                    # star projector dome
TB_FEET = [(372, 905), (512, 905)]       # your feet under the quilt (left, right)
TB_FB = (150, 760, 760, 862)            # footboard x0, y0, x1, y1
_TB_CACHE = {}

def _tb_static():
    if "s" in _TB_CACHE: return _TB_CACHE["s"]
    img = canvas((14, 22, 30), (10, 12, 18))
    # far wall: faint painted planets/rocket border (a kid's room), very low contrast
    shapes(img, lambda d: [d.ellipse((x - 18, 470 - 18, x + 18, 470 + 18), outline=(30, 40, 52, 255), width=4) for x in range(40, CW, 140)], alpha=0.6, blur=1.5)
    shapes(img, lambda d: d.line((0, 520, CW, 520), fill=(26, 34, 44, 255), width=8), blur=1)
    # doorway on the left behind the footboard: open, black hallway
    shapes(img, lambda d: (d.rectangle((40, 230, 250, 800), fill=(4, 4, 7, 255)), d.rectangle((28, 220, 262, 800), outline=(34, 40, 50, 255), width=14)), blur=1.5)
    # window right, night, thin curtains
    window(img, 560, 200, 800, 470, 0.0, moon=0.12)
    shapes(img, lambda d: (d.rectangle((552, 192, 808, 478), outline=(30, 36, 48, 255), width=12), d.line((680, 200, 680, 470), fill=(30, 36, 48, 255), width=8),
                           d.polygon([(530, 180), (600, 180), (580, 520), (520, 520)], fill=(36, 52, 66, 255)),
                           d.polygon([(760, 180), (830, 180), (840, 520), (780, 520)], fill=(36, 52, 66, 255))), blur=2)
    # floor strip visible between door and footboard
    shapes(img, lambda d: d.rectangle((0, 790, CW, 830), fill=(20, 18, 22, 255)), blur=1)
    _TB_CACHE["s"] = img
    return img

def _tb_stars(img, t, lv, box, n, seed, s):
    """Projected stars: a field turning slowly around the projector (eased wobble so it never moves at a flat rate)."""
    rng = np.random.default_rng(seed); x0, y0, x1, y1 = box
    px, py = TB_PROJ
    ang0 = 0.05 * t + 0.03 * math.sin(t * 0.4)
    rs = rng.uniform(250, 1500, n); th = rng.uniform(0, 2 * math.pi, n); sz = rng.uniform(1.5, 4.0, n)
    for i in range(n):
        a = th[i] + ang0
        x = px + rs[i] * math.cos(a); y = py + rs[i] * math.sin(a) * 0.8
        if x0 <= x <= x1 and y0 <= y <= y1:
            tw = 0.7 + 0.3 * math.sin(t * 1.7 + i * 1.3)
            glow(img, x, y, sz[i], (120, 230, 255), s * tw * lv)

def _tb_quilt(img, P, t, lv):
    tk = eio_(P.get("tuck", 0.0))
    (lx, ly), (rx, ry) = TB_FEET
    # quilt surface from the footboard to the lens (perspective: wide near, narrow far), navy with pale moons
    pinch = 40 * tk                                        # tight tuck pulls the far edges in around your feet
    far_l, far_r = 150 + pinch, 760 - pinch
    shapes(img, lambda d: d.polygon([(far_l, 870), (far_r, 870), (CW + 220, CH), (-220, CH)], fill=(34, 46, 76, 255)), blur=3)
    # your legs: two long ridges converging to the feet
    for (fx, fy), nx in ((TB_FEET[0], 330), (TB_FEET[1], 600)):
        shapes(img, lambda d, fx=fx, fy=fy, nx=nx: d.polygon([(fx - 46 + 14 * tk, fy + 10), (fx + 46 - 14 * tk, fy + 10), (nx + 120, 1330), (nx - 120, 1330)], fill=(44, 58, 92, 255)), blur=10)
        # sharper shadow fold along each ridge's inner side when tucked tight
        add_layer(img, lambda d, fx=fx, fy=fy, nx=nx: d.line((fx, fy + 20, nx, 1320), fill=(0, 0, 0)), -0.08 - 0.10 * tk, blur=8)
    # feet bumps (toes up); tighter + higher when tucked
    for fx, fy in TB_FEET:
        h = 52 + 14 * tk; w = 58 - 10 * tk
        shapes(img, lambda d, fx=fx, fy=fy, h=h, w=w: d.ellipse((fx - w, fy - h, fx + w, fy + h * 0.6), fill=(52, 68, 104, 255)), blur=3)
        add_layer(img, lambda d, fx=fx, fy=fy, h=h, w=w: d.arc((fx - w, fy - h, fx + w, fy + h * 0.6), 200, 330, fill=(110, 220, 255)), 0.20 * lv, blur=3)
    # quilt pattern: little pale moons, squeezed toward the far end
    rng = np.random.default_rng(651)
    def moons(d):
        for _ in range(70):
            u, v = rng.uniform(0, 1), rng.uniform(0, 1) ** 1.6
            y = 900 + v * 700; half = 300 + v * 600; x = 455 + (u - 0.5) * 2 * half
            r = 5 + 10 * v
            d.ellipse((x - r, y - r, x + r, y + r), fill=(150, 160, 190, 255)); d.ellipse((x - r + r * 0.5, y - r, x + r + r * 0.5, y + r), fill=(34, 46, 76, 255))
    shapes(img, moons, alpha=0.30, blur=1.2)
    # tension creases running from the corners to the feet when tucked
    if tk > 0.02:
        add_layer(img, lambda d: [d.line((far_l + 10, 878, lx - 30, ly + 30), fill=(0, 0, 0), width=6), d.line((far_r - 10, 878, rx + 30, ry + 30), fill=(0, 0, 0), width=6),
                                  d.line((far_l + 30, 900, lx - 40, ly + 120), fill=(0, 0, 0), width=4), d.line((far_r - 30, 900, rx + 40, ry + 120), fill=(0, 0, 0), width=4)], -0.35 * tk, blur=4)
        add_layer(img, lambda d: [d.line((far_l + 14, 872, lx - 34, ly + 24), fill=(110, 220, 255), width=3), d.line((far_r - 14, 872, rx + 34, ry + 24), fill=(110, 220, 255), width=3)], 0.25 * tk * lv, blur=2)

def _tb_footboard(img, lv):
    x0, y0, x1, y1 = TB_FB
    shapes(img, lambda d: (d.rectangle((x0, y0, x1, y1), fill=(46, 32, 28, 255)), d.rectangle((x0 - 16, y0 - 20, x0 + 14, y1 + 20), fill=(40, 28, 24, 255)),
                           d.rectangle((x1 - 14, y0 - 20, x1 + 16, y1 + 20), fill=(40, 28, 24, 255)),
                           d.ellipse((x0 - 22, y0 - 40, x0 + 20, y0 - 4), fill=(44, 30, 26, 255)), d.ellipse((x1 - 20, y0 - 40, x1 + 22, y0 - 4), fill=(44, 30, 26, 255)),
                           *[d.line((x, y0 + 14, x, y1 - 8), fill=(36, 24, 22, 255), width=5) for x in range(x0 + 60, x1 - 30, 70)]), blur=1.2)
    add_layer(img, lambda d: d.line((x0, y0 + 2, x1, y0 + 2), fill=(110, 220, 255), width=4), 0.30 * lv, blur=2)   # projector rim on the top rail

def _tb_hand(img, x, y, sc, ang, spread, kn=0.0, blur=1.2, col=(124, 130, 132), wrist=None):
    """A long grey hand seen from above, fingers pointing along ang (radians); wrist = list of points the forearm trails back
    through (default: straight back), drawn as a tapering grey limb, not a stick."""
    skin = col + (255,); dk = (84, 88, 92, 255)
    ca, sa = math.cos(ang), math.sin(ang)
    pts = wrist if wrist else [(x - ca * 330 * sc, y - sa * 330 * sc)]
    chain = list(pts) + [(x - ca * 30 * sc, y - sa * 30 * sc)]
    for i in range(len(chain) - 1):
        w0 = int((30 + 8 * i) * sc); 
        shapes(img, lambda d, a=chain[i], b=chain[i + 1], w0=w0: (d.line((a, b), fill=dk, width=w0), d.ellipse((b[0] - w0 / 2, b[1] - w0 / 2, b[0] + w0 / 2, b[1] + w0 / 2), fill=dk)), blur=blur)
    shapes(img, lambda d: d.ellipse((x - 48 * sc, y - 40 * sc, x + 48 * sc, y + 40 * sc), fill=skin), blur=blur)
    for k in range(4):
        off = (k - 1.5) * (22 + 10 * spread) * sc
        bx, by = x + ca * 30 * sc - sa * off, y + sa * 30 * sc + ca * off
        L = (150 + 60 * kn) * sc * (0.85 if k in (0, 3) else 1.0)
        a2 = ang + (k - 1.5) * 0.08 * spread
        tx, ty = bx + math.cos(a2) * L, by + math.sin(a2) * L
        shapes(img, lambda d, bx=bx, by=by, tx=tx, ty=ty: d.line((bx, by, tx, ty), fill=skin, width=max(3, int(17 * sc))), blur=blur)
        for j in range(1, 3 + int(3 * kn)):
            q = j / (3 + int(3 * kn)); cx, cy = bx + (tx - bx) * q, by + (ty - by) * q
            shapes(img, lambda d, cx=cx, cy=cy: d.ellipse((cx - 5 * sc, cy - 3 * sc, cx + 5 * sc, cy + 3 * sc), fill=dk), alpha=0.8, blur=blur)
        shapes(img, lambda d, tx=tx, ty=ty: d.ellipse((tx - 9 * sc, ty - 9 * sc, tx + 9 * sc, ty + 9 * sc), fill=skin), blur=blur)
        shapes(img, lambda d, tx=tx, ty=ty: d.ellipse((tx - 6 * sc, ty - 5 * sc, tx + 6 * sc, ty + 5 * sc), fill=(80, 78, 86, 255)), blur=blur)

def _tb_tuckers(img, P, t, lv):
    tk = P.get("tuck", 0.0)
    if tk <= 0.01: return
    e = eio_(min(1.0, tk * 1.4))
    # two hands come over the footboard corners (anticipation: rise, then press down and in), knuckles first
    push = math.sin(min(1.0, tk) * math.pi * 0.5) ** 2
    for side in (-1, 1):
        # anticipation: rise up past the mattress edge, then press down and in toward your feet (settle)
        cx = 455 + side * (300 - 70 * push)
        cy = 900 - 40 * e + 30 * push
        ang = (0.12 if side < 0 else math.pi - 0.12) + side * 0.15 * push
        wr = [(455 + side * 560, 1120), (455 + side * 430, 980)]      # forearm comes up out of the dark beside the bed
        _tb_hand(img, cx, cy, 0.6 + 0.1 * e, ang, 0.4, kn=0.6 * tk, blur=1.6, wrist=wr)
        add_layer(img, lambda d, cx=cx, cy=cy: d.arc((cx - 40, cy - 34, cx + 40, cy + 34), 200, 320, fill=(110, 220, 255)), 0.35 * lv * e, blur=2)

def _tb_patter(img, P, t, lv):
    if P.get("pat", 0.0) <= 0.01: return
    tl = P.get("_tl"); tl = t if tl is None else tl
    k = int(tl // TB_PAT); fr = (tl % TB_PAT) / TB_PAT
    # 3 pats landing at +TB_PAT, +2*TB_PAT, +3*TB_PAT (end of each cycle); between pats the palm lifts with an eased arc, overshoot on contact
    if k >= 3: lift = 0.25
    else:
        lift = math.sin(math.pi * fr) ** 0.8
    fx = (TB_FEET[0][0] + TB_FEET[1][0]) / 2; fy = TB_FEET[0][1] - 70
    y = fy - 120 * lift
    sq = 1.0 if lift > 0.15 else 1.08                     # palm flattens a little on contact
    _tb_hand(img, fx, y, 0.7 * sq, math.pi / 2, 0.8, blur=1.8, wrist=[(fx + 30, TB_FB[1] - 10), (fx + 10, y - 80)])   # arm reaches over the rail
    if lift < 0.15 and k < 3:
        add_layer(img, lambda d: d.ellipse((fx - 120, fy + 20, fx + 120, fy + 70), fill=(0, 0, 0)), -0.25, blur=8)   # the quilt dents

def _tb_face(img, P, t, lv):
    fc = P.get("face", 0.0)
    if fc <= 0.01: return
    e = eio_(fc); ov = math.sin(min(1.0, fc) * math.pi) * 0.08    # slight overshoot past rest, then settle
    cx = 455; top = TB_FB[1]
    cy = top + 120 - 210 * (e + ov)
    shapes(img, lambda d: d.ellipse((cx - 92, cy - 120, cx + 92, cy + 120), fill=(196, 198, 196, 255)), blur=1.5)
    shapes(img, lambda d: (d.ellipse((cx - 56, cy - 40, cx - 18, cy + 6), fill=(4, 4, 6, 255)), d.ellipse((cx + 18, cy - 40, cx + 56, cy + 6), fill=(4, 4, 6, 255)),
                           d.arc((cx - 58, cy + 10, cx + 58, cy + 84), 15, 165, fill=(20, 16, 18, 255), width=6)), blur=1)
    glow(img, cx - 37, cy - 18, 3, (140, 230, 255), 0.6); glow(img, cx + 37, cy - 18, 3, (140, 230, 255), 0.6)
    add_layer(img, lambda d: d.arc((cx - 92, cy - 120, cx + 92, cy + 120), 300, 60, fill=(110, 220, 255)), 0.45 * lv, blur=3)
    # it is below the footboard top: redraw the rail over its chin
    x0, y0, x1, y1 = TB_FB
    shapes(img, lambda d: d.rectangle((x0, y0, x1, y1), fill=(46, 32, 28, 255)), blur=1.2)
    add_layer(img, lambda d: d.line((x0, y0 + 2, x1, y0 + 2), fill=(110, 220, 255), width=4), 0.30 * lv, blur=2)
    # its long fingers hook over the rail either side of the face
    shapes(img, lambda d: [d.line((cx + s * (60 + 18 * j), y0 - 26, cx + s * (60 + 18 * j), y0 + 30), fill=(124, 130, 132, 255), width=12) for s in (-1, 1) for j in range(4)], alpha=min(1, e * 1.5), blur=1.2)

def _tb_mom(img, P, t, lv):
    br = 0.5 + 0.5 * math.sin(t * 2 * math.pi / 4.0) * (1 - P.get("still", 0.0))
    gp = eio_(P.get("grip", 0.0))
    dy = -6 * br
    # her hair spilling in at the lower left (she's lying behind your head)
    shapes(img, lambda d: d.pieslice((-260, 1330, 260, 1900), 270, 360, fill=(46, 30, 24, 255)), blur=4)
    shapes(img, lambda d: [d.arc((-200 + k * 26, 1380 + k * 8, 200 + k * 20, 1800), 280, 350, fill=(70, 46, 34, 255), width=4) for k in range(6)], alpha=0.6, blur=2)
    # her arm across your chest: oatmeal cable-knit cardigan from the left edge to a wrist at center
    sl = (150, 134, 110, 255)
    shapes(img, lambda d: d.line((-40, 1520 + dy, 260, 1440 + dy, 470, 1400 + dy), fill=sl, width=120, joint="curve"), blur=3)
    shapes(img, lambda d: [d.arc((x - 30, 1400 + dy + (x % 3) * 6, x + 30, 1470 + dy), 200, 340, fill=(124, 110, 90, 255), width=5) for x in range(40, 440, 40)], alpha=0.7, blur=1.5)
    add_layer(img, lambda d: d.line((0, 1468 + dy, 260, 1388 + dy, 470, 1350 + dy), fill=(110, 220, 255), width=6), 0.32 * lv, blur=4)   # projector rim on the sleeve top
    # her hand: warm skin, fingers spread across your pajama top, ring glint; grip curls them in
    hx, hy = 560, 1390 + dy
    skin = (200, 150, 124, 255)
    shapes(img, lambda d: d.ellipse((hx - 80, hy - 48, hx + 70, hy + 52), fill=skin), blur=1.5)
    for k in range(4):
        a = -0.35 + k * 0.24; L = 112 - 30 * gp - (14 if k in (0, 3) else 0)
        bx, by = hx + 50, hy - 30 + k * 22
        mx, my = bx + math.cos(a) * L * 0.55, by + math.sin(a) * L * 0.55 - 10 * gp
        tx, ty = bx + math.cos(a + 0.9 * gp) * L, by + math.sin(a + 0.9 * gp) * L
        shapes(img, lambda d, bx=bx, by=by, mx=mx, my=my, tx=tx, ty=ty: (d.line((bx, by, mx, my, tx, ty), fill=skin, width=26, joint="curve"),
                                                                       d.ellipse((tx - 13, ty - 13, tx + 13, ty + 13), fill=skin), d.ellipse((mx - 13, my - 13, mx + 13, my + 13), fill=skin)), blur=1.3)
        shapes(img, lambda d, tx=tx, ty=ty, a=a: d.ellipse((tx - 7 + 4 * math.cos(a), ty - 6, tx + 7 + 4 * math.cos(a), ty + 6), fill=(226, 186, 170, 255)), blur=0.8)   # nail
        if gp > 0.2:   # knuckles go pale under the pressure
            glow(img, mx, my, 9, (255, 235, 220), 0.25 * gp)
    shapes(img, lambda d: d.line((hx - 70, hy + 30, hx - 10, hy + 54), fill=skin, width=30), blur=1.3)   # thumb
    shapes(img, lambda d: d.ellipse((hx + 66, hy + 4, hx + 84, hy + 20), fill=(230, 200, 110, 255)), blur=0.6)   # ring
    glow(img, hx + 76, hy + 10, 6, (255, 240, 180), 0.6)
    add_layer(img, lambda d: d.arc((hx - 80, hy - 50, hx + 72, hy + 54), 250, 340, fill=(120, 225, 255)), 0.45 * lv, blur=3)
    # her OTHER hand on your shoulder, lower right corner
    ox, oy = 790, 1520 + dy
    shapes(img, lambda d: d.ellipse((ox - 70, oy - 40, ox + 90, oy + 60), fill=skin), blur=1.5)
    shapes(img, lambda d: [(d.line((ox - 40 + k * 30, oy - 20, ox - 70 + k * 28, oy - 110 + 20 * gp), fill=skin, width=24),
                            d.ellipse((ox - 82 + k * 28, oy - 122 + 20 * gp, ox - 58 + k * 28, oy - 98 + 20 * gp), fill=skin)) for k in range(4)], blur=1.3)
    add_layer(img, lambda d: d.arc((ox - 80, oy - 120, ox + 80, oy + 40), 200, 300, fill=(120, 225, 255)), 0.35 * lv, blur=3)

def sc_tuckbed(P, t):
    img = _tb_static().copy()
    lv = P.get("lamp", 1.0) * (0.95 + 0.05 * math.sin(t * 0.9) * math.sin(t * 0.23))
    # the projector's cyan wash on the walls + its stars (one source, alive in the air)
    glow(img, TB_PROJ[0] - 120, 600, 520, (40, 140, 170), 0.16 * lv, sy=1.3)
    _tb_stars(img, t, lv, (0, 0, CW, 860), 120, 652, 0.9)
    _tb_footboard(img, lv)
    if P.get("face", 0.0) > 0.01: _tb_face(img, P, t, lv)
    _tb_quilt(img, P, t, lv)
    _tb_stars(img, t, lv, (0, 870, CW, CH), 60, 653, 0.6)       # stars sliding over the quilt too
    _tb_tuckers(img, P, t, lv)
    _tb_patter(img, P, t, lv)
    # projector on the nightstand at the right edge: dark dome, cyan pinholes
    px, py = TB_PROJ
    shapes(img, lambda d: (d.rectangle((px - 90, py + 30, CW + 20, py + 220), fill=(26, 22, 26, 255)), d.chord((px - 50, py - 50, px + 50, py + 50), 180, 360, fill=(30, 40, 56, 255)),
                           d.rectangle((px - 54, py, px + 54, py + 34), fill=(36, 44, 58, 255))), blur=1.2)
    for k in range(9):
        glow(img, px - 36 + k * 9, py - 18 - 12 * math.sin(k * 0.7), 2.2, (150, 240, 255), 1.0 * lv)
    glow(img, px, py - 10, 70, (60, 190, 230), 0.35 * lv)
    _tb_mom(img, P, t, lv)
    particles(img, t, "dust", 30, (100, 500, 800, 1300), seed=654, col=(140, 230, 255), s=0.2)
    fog(img, t, 0.010, col=(90, 130, 150), speed=3)
    if "v" not in _TB_CACHE:
        yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)
        _TB_CACHE["v"] = np.clip(1 - (((xx - 470) / 760) ** 2 + ((yy - 1000) / 1000) ** 2), 0.3, 1)[..., None]
    img *= _TB_CACHE["v"]
    return img

SCENES["tuckbed"] = sc_tuckbed


# ------------------------------------------------------------------ hullbunk (2026-12-23 11:29 run, Reel 66 "Hull Knock")
# Grandpa's small fishing boat at anchor, night. You lie in the V-berth in the bow, looking aft. ONE motivated source: the full
# moon through a round brass PORTHOLE in the hull on the left. The boat sits low, so the porthole is HALF UNDER WATER: moonlit sky
# in the top half, dark green water with bubbles in the bottom half, the waterline sloshing with the boat's rock. The moonlight
# bounces off the water into rippling CAUSTICS on the curved hull planks and the low ceiling (= the effect alive in the air; a new
# look: cold silver-green, no lamp). Through the open companionway hatch (centre top) you see Grandpa asleep in his chair at the
# wheel, cap down, chin on his chest, breathing; the only other light is the tiny red compass lamp by the wheel (practical).
# Foreground: your plaid wool blanket and your own fist resting by the hull (the ritual: two knocks = all's well).
# Params: rock (sway amount, default 1), knock (1 = two knocks on the SHOT CLOCK at HB_KNOCK; the planks flex, droplets shake off
# the ribs; sfx 'hull_knock' lands on each), hand (0..1 a grey hand rises out of the dark water up to the glass; knuck 1 = its
# knuckles rap the glass on HB_KNOCK too, ripple rings + bubbles burst), face (0..1 a pale face under the waterline, eyes open),
# fist (0..1 your fist lifts toward the hull), tilt (0..1 the boat lists toward the porthole, eased), still (Grandpa's breath
# stops), lamp (moon level).
HB_KNOCK = (0.30, 0.62)                  # contact times (s, shot clock) of the two knocks
HB_PORT = (215, 830, 172)                # porthole centre x, y, radius
HB_HATCH = (360, 150, 760, 700)          # companionway opening x0, y0, x1, y1
_HB_CACHE = {}

def _hb_static():
    if "s" in _HB_CACHE: return _HB_CACHE["s"]
    img = canvas((12, 16, 18), (8, 10, 12))
    # curved hull planks on the left converging to the bow behind the camera; ceiling planks at the top
    def planks(d):
        for k in range(9):
            y = 80 + k * 150
            d.line((0, y, 300, y + 40 + k * 6, 360, y + 70 + k * 8), fill=(30, 30, 28, 255), width=10, joint="curve")
        for k in range(6):
            x = 360 + k * 110
            d.line((x, 0, x + 30 - k * 8, 150), fill=(28, 26, 24, 255), width=9)
        for x in (80, 250):                                     # two heavy ribs
            d.line((x, 0, x + 50, 700, x + 30, 1250), fill=(22, 20, 18, 255), width=36, joint="curve")
    shapes(img, planks, alpha=0.9, blur=2)
    # right: cabin side with a shelf, coiled rope, an oilskin hanging
    shapes(img, lambda d: (d.polygon([(760, 150), (CW, 90), (CW, 1150), (760, 1050)], fill=(20, 20, 20, 255)),
                           d.rectangle((770, 520, CW, 540), fill=(40, 34, 28, 255)),
                           d.ellipse((790, 440, 880, 520), outline=(70, 60, 44, 255), width=10), d.ellipse((806, 456, 864, 506), outline=(60, 52, 38, 255), width=8),
                           d.polygon([(800, 600), (870, 600), (888, 900), (786, 900)], fill=(52, 50, 20, 255))), blur=2)
    # the companionway hatch: steps up into the wheelhouse
    x0, y0, x1, y1 = HB_HATCH
    whl = canvas((10, 14, 22), (6, 6, 8))[y0:y1, x0:x1]
    img[y0:y1, x0:x1] = whl
    # wheelhouse windows: night sky + far harbour lights
    shapes(img, lambda d: (d.rectangle((x0 + 20, y0 + 30, x1 - 20, y0 + 170), fill=(22, 32, 50, 255)),
                           *[d.rectangle((x0 + 20 + k * 92, y0 + 30, x0 + 30 + k * 92, y0 + 170), fill=(8, 8, 10, 255)) for k in range(5)]), blur=1)
    for k, (hx, hy, c) in enumerate(((x0 + 70, y0 + 150, (255, 200, 120)), (x0 + 150, y0 + 156, (255, 210, 140)), (x0 + 300, y0 + 152, (140, 255, 160)))):
        glow(img, hx, hy, 3, c, 0.8)
    # steps
    shapes(img, lambda d: [d.rectangle((x0 + 40, y1 - 90 - k * 110, x1 - 40, y1 - 70 - k * 110), fill=(46, 38, 30, 255)) for k in range(3)], blur=1.5)
    shapes(img, lambda d: d.rectangle((x0 - 18, y0 - 18, x1 + 18, y1), outline=(36, 30, 24, 255), width=20), blur=1.5)
    # V-berth cushion edge + your pillow (lower half)
    shapes(img, lambda d: d.polygon([(0, 1060), (CW, 1120), (CW, CH), (0, CH)], fill=(30, 34, 30, 255)), blur=4)
    _HB_CACHE["s"] = img
    return img

def _hb_caustics(img, t, lv, cx, cy):
    """Moonlight bounced off the sloshing water: rippling bright cells on the planks/ceiling around the porthole."""
    w, h = 225, 400
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    a = (np.sin(xx * 0.16 + t * 1.2 + np.sin(yy * 0.11 + t * 0.7) * 1.6) * np.sin(yy * 0.14 - t * 0.9 + np.sin(xx * 0.10 - t * 0.5) * 1.6))
    c = np.clip(np.abs(a) - 0.55, 0, None) * 2.2
    c = cv2.GaussianBlur(cv2.resize(c, (CW, CH), interpolation=cv2.INTER_LINEAR), (0, 0), 3)
    Y, X = np.mgrid[0:CH, 0:CW].astype(np.float32)
    m = np.exp(-(((X - cx - 160) / 420) ** 2 + ((Y - cy + 380) / 520) ** 2))      # above and right of the porthole
    img += (c * m)[..., None] * (np.array((150, 220, 200), np.float32) / 255 * 0.16 * lv)

def _hb_grandpa(img, P, t, lv):
    x0, y0, x1, y1 = HB_HATCH
    br = 0.5 + 0.5 * math.sin(t * 2 * math.pi / 4.4) * (1 - P.get("still", 0.0))
    gx, gy = x0 + 250, y0 + 300
    # compass lamp: tiny red practical by the wheel
    glow(img, gx - 120, gy - 40, 5, (255, 60, 40), 1.0); glow(img, gx - 120, gy - 40, 70, (200, 30, 20), 0.30)
    # the wheel (spoked) left of him
    shapes(img, lambda d: (d.ellipse((gx - 200, gy - 110, gx - 60, gy + 30), outline=(50, 40, 32, 255), width=10),
                           *[d.line((gx - 130, gy - 40, gx - 130 + 90 * math.cos(k * math.pi / 4), gy - 40 + 90 * math.sin(k * math.pi / 4)), fill=(50, 40, 32, 255), width=6) for k in range(8)]), blur=1.2)
    # chair + Grandpa slumped, side-on: cap, chin on chest, arms folded on his belly; breath lifts the shoulders
    dy = -5 * br
    shapes(img, lambda d: (d.rectangle((gx - 40, gy + 40, gx + 110, gy + 250), fill=(26, 20, 16, 255)),
                           d.rounded_rectangle((gx - 30, gy - 30 + dy, gx + 90, gy + 170), 40, fill=(56, 40, 30, 255)),          # flannel torso
                           d.ellipse((gx - 8, gy - 110 + dy, gx + 74, gy - 22 + dy), fill=(150, 112, 96, 255)),                  # head, tipped forward
                           d.chord((gx - 16, gy - 130 + dy, gx + 80, gy - 50 + dy), 180, 360, fill=(30, 46, 40, 255)),         # cap
                           d.polygon([(gx - 20, gy - 74 + dy), (gx - 60, gy - 62 + dy), (gx - 14, gy - 58 + dy)], fill=(30, 46, 40, 255)),   # brim
                           d.ellipse((gx + 10, gy - 40 + dy, gx + 64, gy + 0 + dy), fill=(200, 200, 196, 255)),                 # grey beard on chest
                           d.line((gx - 20, gy + 70 + dy, gx + 80, gy + 64 + dy), fill=(150, 112, 96, 255), width=26),
                           d.arc((gx + 8, gy - 78 + dy, gx + 30, gy - 64 + dy), 20, 160, fill=(40, 26, 22, 255), width=3),
                           d.arc((gx + 42, gy - 78 + dy, gx + 64, gy - 64 + dy), 20, 160, fill=(40, 26, 22, 255), width=3)), blur=1.3)  # folded hands + shut eyes
    add_layer(img, lambda d: d.arc((gx - 8, gy - 110 + dy, gx + 74, gy - 22 + dy), 150, 250, fill=(255, 70, 50)), 0.45, blur=3)   # red rim from the compass
    add_layer(img, lambda d: d.arc((gx - 30, gy - 30 + dy, gx + 90, gy + 170), 160, 230, fill=(255, 70, 50)), 0.25, blur=4)

def _hb_porthole(img, P, t, lv, rockv):
    px, py, r = HB_PORT
    tl = P.get("_tl"); tl = t if tl is None else tl
    # glass interior: sky above the waterline, green-black water below; waterline sloshes with the rock
    wl = py + 8 + 14 * rockv + 6 * math.sin(t * 2.3)
    Y, X = np.mgrid[py - r:py + r, px - r:px + r].astype(np.float32)
    inside = ((X - px) ** 2 + (Y - py) ** 2) <= (r - 18) ** 2
    wave = wl + 5 * np.sin((X - px) * 0.05 + t * 2.0)
    sky = np.stack([np.full_like(X, 0.10), np.full_like(X, 0.14), np.full_like(X, 0.24)], -1)
    d = np.clip((Y - wave) / (r * 1.2), 0, 1)
    sea = np.stack([0.04 + 0.03 * (1 - d), 0.10 + 0.08 * (1 - d), 0.09 + 0.06 * (1 - d)], -1)
    under = (Y > wave)[..., None]
    patch = np.where(under, sea, sky)
    reg = img[py - r:py + r, px - r:px + r]
    reg[inside] = patch[inside]
    # moon in the sky half + its broken streak on the surface
    glow(img, px + 50, py - 80, 16, (235, 240, 255), 1.2 * lv); glow(img, px + 50, py - 80, 60, (120, 150, 200), 0.35 * lv)
    for k in range(5):
        glow(img, px + 50 + 10 * math.sin(t * 3 + k), wl + 4 + k * 3, 20 - k * 3, (200, 230, 230), 0.25 * lv, sy=0.2)
    # the grey hand under the water, rising to the glass; knuckles rap on HB_KNOCK
    hd = eio_(P.get("hand", 0.0))
    if hd > 0.01:
        rap = 0.0
        if P.get("knuck", 0.0) > 0:
            for c in HB_KNOCK:
                rap = max(rap, math.exp(-((tl - c) / 0.07) ** 2))
            pre = max(math.exp(-((tl - c + 0.12) / 0.06) ** 2) for c in HB_KNOCK)
        else: pre = 0.0
        hx, hy = px + 6 + 62 * eio_(P.get("face", 0.0)), py + r * 0.54 + (1 - hd) * 170 - 18 * pre + 10 * rap
        sc = 1.05 + 0.10 * rap
        def hand(dd):
            # a long grey fist seen front-on through the glass: four finger rolls stacked across, a thumb folded over,
            # a thin wrist running down into the dark water (reads as a FIST at phone size, not a face)
            col, kn, dk = (104, 128, 120, 255), (126, 150, 140, 255), (60, 78, 72, 255)
            dd.rectangle((hx - 22 * sc, hy + 40 * sc, hx + 22 * sc, hy + 240), fill=(70, 92, 86, 255))
            dd.rounded_rectangle((hx - 56 * sc, hy - 46 * sc, hx + 56 * sc, hy + 50 * sc), 26 * sc, fill=col)
            for k in range(4):
                ky = hy - 42 * sc + k * 22 * sc
                dd.rounded_rectangle((hx - 60 * sc, ky, hx + 40 * sc, ky + 20 * sc), 10 * sc, fill=kn)
                dd.line((hx - 50 * sc, ky + 20 * sc, hx + 34 * sc, ky + 20 * sc), fill=dk, width=max(2, int(3 * sc)))
                dd.ellipse((hx - 66 * sc, ky + 2 * sc, hx - 50 * sc, ky + 18 * sc), fill=(150, 170, 160, 255))   # knuckle tips facing the glass
            dd.rounded_rectangle((hx - 10 * sc, hy + 8 * sc, hx + 64 * sc, hy + 34 * sc), 12 * sc, fill=kn)       # thumb across
        lay = img.copy(); shapes(lay, hand, blur=2.2)
        m = inside[..., None] & under
        reg2 = img[py - r:py + r, px - r:px + r]; lreg = lay[py - r:py + r, px - r:px + r]
        a_ = min(1.0, hd * 1.3)
        reg2[:] = np.where(m, reg2 * (1 - a_) + lreg * a_, reg2)
        if rap > 0.05:                                                                                     # ripple rings + bubbles burst
            add_layer(img, lambda d: [d.ellipse((hx - rr, hy - 24 - rr * 0.4, hx + rr, hy - 24 + rr * 0.4), outline=(160, 230, 210), width=3) for rr in (30 + 60 * (1 - rap), 70 + 80 * (1 - rap))], 0.35 * rap, blur=2)
    fc = eio_(P.get("face", 0.0))
    if fc > 0.01:
        fx, fy = px - 50, py + r * 0.62 - 30 * fc
        lay = img.copy()
        shapes(lay, lambda d: (d.ellipse((fx - 56, fy - 70, fx + 56, fy + 70), fill=(150, 168, 160, 255)),
                               d.ellipse((fx - 38, fy - 30, fx - 8, fy + 4), fill=(4, 6, 6, 255)), d.ellipse((fx + 8, fy - 30, fx + 38, fy + 4), fill=(4, 6, 6, 255)),
                               d.ellipse((fx - 12, fy + 22, fx + 12, fy + 50), fill=(8, 12, 12, 255))), blur=2.5)
        m = inside[..., None] & under
        reg3 = img[py - r:py + r, px - r:px + r]; lreg = lay[py - r:py + r, px - r:px + r]
        reg3[:] = np.where(m, reg3 * (1 - fc) + lreg * fc, reg3)
        glow(img, fx - 22, fy - 12, 2.5, (200, 255, 230), 0.7 * fc); glow(img, fx + 22, fy - 12, 2.5, (200, 255, 230), 0.7 * fc)
    particles(img, t, "snow", 10, (px - r + 30, int(wl) + 10, px + r - 30, py + r - 20), seed=661, col=(150, 210, 200), s=0.25)   # (rising) bubbles drift
    # brass rim + bolts + glass sheen
    shapes(img, lambda d: (d.ellipse((px - r, py - r, px + r, py + r), outline=(110, 84, 46, 255), width=22),
                           *[d.ellipse((px + (r - 8) * math.cos(k * math.pi / 4) - 6, py + (r - 8) * math.sin(k * math.pi / 4) - 6,
                                        px + (r - 8) * math.cos(k * math.pi / 4) + 6, py + (r - 8) * math.sin(k * math.pi / 4) + 6), fill=(70, 54, 30, 255)) for k in range(8)]), blur=1.2)
    add_layer(img, lambda d: d.arc((px - r + 10, py - r + 10, px + r - 10, py + r - 10), 200, 290, fill=(220, 230, 255)), 0.30 * lv, blur=3)
    add_layer(img, lambda d: d.line((px - 60, py - 90, px - 10, py - 120), fill=(220, 230, 255), width=6), 0.12 * lv, blur=3)   # glass sheen

def _hb_fore(img, P, t, lv):
    tl = P.get("_tl"); tl = t if tl is None else tl
    kn = P.get("knock", 0.0)
    flex = 0.0
    if kn > 0:
        for c in HB_KNOCK: flex = max(flex, math.exp(-((tl - c) / 0.06) ** 2))
    # moonlight shaft from the porthole across the berth
    px, py, r = HB_PORT
    add_layer(img, lambda d: d.polygon([(px - r * 0.6, py - r * 0.2), (px + r * 0.7, py - r * 0.5), (CW, 1300), (360, CH)], fill=(110, 150, 150)), 0.08 * lv, blur=40)
    # plaid wool blanket over you (from the lens toward the bow)
    shapes(img, lambda d: d.polygon([(0, 1180), (CW, 1260), (CW, CH), (0, CH)], fill=(70, 30, 28, 255)), blur=5)
    shapes(img, lambda d: [*[d.line((x, 1180 + x * 0.09, x + 200, CH), fill=(40, 52, 40, 255), width=14) for x in range(-200, CW, 120)],
                           *[d.line((0, y, CW, y + 80), fill=(40, 52, 40, 255), width=12) for y in range(1230, CH, 110)]], alpha=0.55, blur=3)
    add_layer(img, lambda d: d.line((0, 1180, CW, 1260), fill=(160, 210, 200), width=6), 0.25 * lv, blur=5)
    # your fist by the hull (left), lifting toward the planks with anticipation
    fs = eio_(P.get("fist", 0.0)); jolt = 8 * flex
    fx, fy = 150 + 30 * fs, 1230 - 110 * fs - jolt
    skin = (176, 132, 110, 255)
    shapes(img, lambda d: (d.line((fx + 200, CH + 40, fx + 120, fy + 90, fx + 20, fy + 30), fill=(54, 60, 92, 255), width=120, joint="curve"),   # pajama sleeve
                           d.rounded_rectangle((fx - 60, fy - 40, fx + 60, fy + 50), 30, fill=skin),
                           *[d.ellipse((fx - 64, fy - 44 + k * 22, fx - 34, fy - 18 + k * 22), fill=(190, 146, 124, 255)) for k in range(4)]), blur=1.5)
    add_layer(img, lambda d: d.arc((fx - 62, fy - 42, fx + 62, fy + 52), 180, 260, fill=(170, 230, 220)), 0.4 * lv, blur=3)
    if flex > 0.05:   # the planks flex: droplets shake loose off the ribs, dust lifts
        rng = np.random.default_rng(int(tl * 10) + 7)
        for _ in range(10):
            x, y = rng.uniform(40, 340), rng.uniform(300, 1100)
            glow(img, x, y + 30 * (1 - flex), 2.5, (190, 240, 230), 0.8 * flex)

def sc_hullbunk(P, t):
    img = _hb_static().copy()
    lv = P.get("lamp", 1.0) * (0.95 + 0.05 * math.sin(t * 0.7) * math.sin(t * 0.21))
    rockv = math.sin(t * 2 * math.pi / 5.0) * P.get("rock", 1.0)
    _hb_caustics(img, t, lv, HB_PORT[0], HB_PORT[1])
    _hb_grandpa(img, P, t, lv)
    _hb_porthole(img, P, t, lv, rockv)
    glow(img, HB_PORT[0], HB_PORT[1], 260, (90, 140, 140), 0.12 * lv)
    _hb_fore(img, P, t, lv)
    particles(img, t, "dust", 26, (60, 300, 760, 1200), seed=662, col=(170, 230, 220), s=0.2)
    fog(img, t, 0.012, col=(90, 120, 120), speed=3)
    if "v" not in _HB_CACHE:
        yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)
        _HB_CACHE["v"] = np.clip(1 - (((xx - 420) / 760) ** 2 + ((yy - 850) / 1000) ** 2), 0.3, 1)[..., None]
    img *= _HB_CACHE["v"]
    # the boat rocks at anchor: slow eased roll; tilt = it lists toward the porthole
    ang = 0.8 * rockv + 4.0 * eio_(P.get("tilt", 0.0))
    if abs(ang) > 0.05:
        M = cv2.getRotationMatrix2D((CW / 2, CH * 0.55), ang, 1.04)
        img = cv2.warpAffine(img, M, (CW, CH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return img

SCENES["hullbunk"] = sc_hullbunk

# ------------------------------------------------------------------ treehouse (2026-12-23 12:29 run, Reel 67 "Treehouse Bell")
# A backyard treehouse on a winter night, seen from the back wall toward the open doorway. ONE motivated source: your little
# brother's flashlight (cold white cone, he holds it in both hands on the right). Through the doorway: bare branches swaying, a
# dark winter sky, far below the house roof with snow, one warm kitchen window (practical) and the DRIVEWAY with a car-shaped DRY
# PATCH in the snow (= Mom's car is gone, visible proof). The ritual: Mom yanks the pulley rope from the yard twice, the brass bell
# on the rope rings twice, and the basket comes up with cocoa. The rope runs over a pulley beam above the doorway and down past the
# sill. Params: ring (1 = two rings on the SHOT CLOCK at TH_RING: rope jerks down, bell swings and settles), basket (0..1 basket
# height; 1 = just above the sill, 0 = gone below), taut (0..1 rope pulled tight, sway stops), climb (0..1 two long grey hands
# climb the rope up over the sill line, hand over hand; drawn only OUTSIDE above the sill), face (0..1 a pale head rises over the
# sill left of the rope, black eyes), aim (0..1 Leo's beam swings from the floor to the sill/rope), grab (0..1 Leo's hand grabs
# your sleeve, FG), pull (0..1 Leo's arm reaches out and yanks the rope = he rings back), still (Leo stops breathing), lamp.
TH_RING = (0.30, 0.95)
TH_DOOR = (230, 230, 640, 1010)
TH_ROPE = 500
TH_SILL = 1010
_TH_CACHE = {}

def _th_static():
    if "s" in _TH_CACHE: return _TH_CACHE["s"]
    img = canvas((16, 14, 16), (10, 9, 10))
    # back wall: rough vertical boards with gaps; slanted roof boards on top
    def boards(d):
        for k in range(12):
            x = k * 80 - 10
            d.rectangle((x, 0, x + 74, CH), fill=(40 + (k * 7) % 9, 32 + (k * 5) % 7, 30, 255))
            d.line((x + 76, 0, x + 76, CH), fill=(8, 7, 8, 255), width=5)
            for j in range(3):
                kx, ky = x + 20 + (k * 37 + j * 53) % 40, 200 + (k * 211 + j * 397) % 1100
                d.ellipse((kx, ky, kx + 12, ky + 18), outline=(18, 14, 12, 255), width=3)          # knots
        d.polygon([(0, 0), (CW, 0), (CW, 120), (0, 200)], fill=(22, 18, 18, 255))
        for k in range(5):
            d.line((0, 40 * k + 30, CW, 25 * k + 10), fill=(12, 10, 10, 255), width=4)
    shapes(img, boards, blur=1.5)
    # the doorway view (outside), rebuilt per frame for sway; here only the frame
    x0, y0, x1, y1 = TH_DOOR
    img[y0:y1, x0:x1] = 0
    # floor: planks converging to the doorway
    shapes(img, lambda d: (d.polygon([(0, 1110), (CW, 1110), (CW, CH), (0, CH)], fill=(38, 30, 26, 255)),
                           d.polygon([(x0 - 30, y1), (x1 + 30, y1), (CW, 1110), (0, 1110)], fill=(34, 27, 24, 255)),
                           *[d.line((x0 + (x1 - x0) * k / 6, y1, -400 + (CW + 800) * k / 6, CH), fill=(16, 12, 11, 255), width=5) for k in range(7)]), blur=1.5)
    _TH_CACHE["s"] = img
    return img

def _th_outside(img, P, t, lv):
    x0, y0, x1, y1 = TH_DOOR
    w, h = x1 - x0, y1 - y0
    out = canvas((8, 12, 30), (20, 28, 46))[:h + y0, :w + x0].copy()
    out = np.zeros((CH, CW, 3), np.float32); out[:] = canvas((8, 12, 30), (22, 30, 50))
    rng = np.random.default_rng(671)
    for _ in range(40):                                                                  # faint stars
        sx, sy = rng.uniform(x0, x1), rng.uniform(y0, y0 + 420)
        glow(out, sx, sy, 1.2, (200, 210, 255), 0.5 * (0.6 + 0.4 * math.sin(t * 1.7 + sx)))
    # far below: the house roof with snow + one warm kitchen window + the driveway with a car-shaped dry patch
    def house(d):
        d.polygon([(x0 + 90, 880), (x0 + 260, 790), (x0 + 430, 880), (x0 + 430, y1), (x0 + 90, y1)], fill=(14, 14, 20, 255))
        d.polygon([(x0 + 90, 880), (x0 + 260, 790), (x0 + 430, 880), (x0 + 410, 892), (x0 + 260, 808), (x0 + 110, 892)], fill=(150, 160, 180, 255))   # snow on the roof
        d.polygon([(x0 - 10, y1), (x0 - 10, 895), (x0 + 160, 895), (x0 + 250, y1)], fill=(130, 138, 156, 255))     # snowy driveway
        for dx_ in (0, 70):                                                                                     # empty driveway: two fresh tyre tracks leaving
            d.line((x0 + 60 + dx_, y1, x0 + 50 + dx_ * 0.8, 950, x0 + 20 + dx_ * 0.6, 896), fill=(60, 64, 78, 255), width=12, joint="curve")
    shapes(out, house, blur=1.2)
    # 2026-12-25 11:29 (Part 2): car (0..1) = Mom's car pulls back into the driveway: a dark sedan slides up the
    # tyre tracks with two warm headlight cones sweeping the snow, settles with a small overshoot.
    car = P.get("car", 0.0)
    if car > 0.001:
        e = eio_(min(1.0, car)); ov = 6 * math.sin(min(1.0, car) * math.pi) * (1 - e)
        cx_, cy_ = x0 + 70 + 30 * (1 - e), y1 + 60 - 120 * e + ov
        shapes(out, lambda d: (d.rounded_rectangle((cx_ - 70, cy_ - 34, cx_ + 90, cy_ + 30), 14, fill=(18, 20, 28, 255)),
                               d.rounded_rectangle((cx_ - 40, cy_ - 62, cx_ + 60, cy_ - 26), 10, fill=(24, 26, 36, 255)),
                               d.rectangle((cx_ - 70, cy_ - 36, cx_ + 90, cy_ - 30), fill=(150, 160, 180, 255))), blur=1.2)   # snow on the roof line
        for hx_ in (cx_ - 52, cx_ + 72):
            glow(out, hx_, cy_ - 4, 6, (255, 236, 190), 1.0)
            add_layer(out, lambda d, hx_=hx_: d.polygon([(hx_, cy_ - 4), (hx_ + 60, cy_ - 140), (hx_ + 150, cy_ - 120)], fill=(255, 220, 160)), 0.22, blur=16)
    glow(out, x0 + 330, 930, 22, (255, 170, 80), 0.55, sy=0.8)
    shapes(out, lambda d: d.rectangle((x0 + 310, 912, x0 + 352, 950), fill=(255, 190, 110, 255)), alpha=0.9, blur=1)
    shapes(out, lambda d: d.line((x0 + 331, 912, x0 + 331, 950), fill=(40, 30, 20, 255), width=3), blur=0.5)
    # bare branches in the wind (MG), snow flurries
    sway = math.sin(t * 0.9) * 0.6 + math.sin(t * 2.1 + 1) * 0.25
    def branches(d):
        for (bx, by, ln, ang, wd) in ((x0 - 40, 360, 330, -0.25, 16), (x1 + 30, 300, 300, 3.5, 14), (x0 - 20, 640, 260, 0.15, 12)):
            a = ang + sway * 0.05
            ex, ey = bx + ln * math.cos(a), by + ln * math.sin(a)
            d.line((bx, by, ex, ey), fill=(6, 6, 8, 255), width=wd)
            for k in range(4):
                f = 0.35 + 0.17 * k; tx, ty = bx + (ex - bx) * f, by + (ey - by) * f
                a2 = a + (0.7 if k % 2 else -0.7) + sway * 0.08
                d.line((tx, ty, tx + 90 * math.cos(a2), ty + 90 * math.sin(a2)), fill=(6, 6, 8, 255), width=max(3, wd // 3))
    shapes(out, branches, blur=1.0)
    particles(out, t, "snow", 22, (x0, y0, x1, y1), seed=672, col=(210, 220, 240), s=0.35)
    # the rope + bell + basket + hands (outside layer, clipped above the sill)
    _th_rope(out, P, t, lv)
    m = np.zeros((CH, CW, 1), np.float32); m[y0:y1, x0:x1] = 1
    img[:] = img * (1 - m) + out * m

def _th_ringv(P, tl):
    """Bell swing angle + rope jerk from the two rings (shot clock)."""
    if P.get("ring", 0) <= 0 and P.get("pull", 0) < 0.95: return 0.0, 0.0
    times = TH_RING
    ang, jerk = 0.0, 0.0
    for c in times:
        if tl >= c - 0.1:
            dt = tl - c
            if dt < 0: jerk = max(jerk, (dt + 0.1) / 0.1 * 0.3)                                  # anticipation: a small lift
            else:
                ang += 26 * math.sin(dt * 14) * math.exp(-dt * 3.2)
                jerk = max(jerk, math.exp(-(dt / 0.08) ** 2))
    return ang, jerk

def _th_rope(out, P, t, lv):
    tl = P.get("_tl"); tl = t if tl is None else tl
    taut = eio_(P.get("taut", 0.0))
    ang, jerk = _th_ringv(P, tl)
    sw = (1 - taut) * (10 * math.sin(t * 1.1) + 4 * math.sin(t * 2.7))
    vib = taut * 2.5 * math.sin(t * 40)
    def rx(y):                                                                                 # rope x at height y (slack curve)
        f = (y - 200) / (TH_SILL + 200 - 200)
        return TH_ROPE + sw * math.sin(math.pi * min(1, max(0, f))) + vib
    pts = [(rx(y), y + 16 * jerk * (y - 200) / 1000) for y in range(200, TH_SILL + 220, 30)]
    # pulley beam + wheel above the doorway
    shapes(out, lambda d: (d.rectangle((TH_ROPE - 160, 186, TH_ROPE + 60, 214), fill=(26, 20, 16, 255)),
                           d.ellipse((TH_ROPE - 22, 186, TH_ROPE + 22, 230), outline=(70, 70, 74, 255), width=8)), blur=1)
    shapes(out, lambda d: d.line(pts, fill=(118, 104, 80, 255), width=9, joint="curve"), blur=0.8)
    # basket on the rope (wicker), hangs below the bell
    bk = P.get("basket", 0.0)
    if bk > 0.001:
        by = TH_SILL - 130 * bk + 150 * (1 - bk) + 10 * jerk
        bx = rx(by) - 4
        def basket(d):
            d.line((bx, by - 70, bx - 46, by - 6), fill=(118, 104, 80, 255), width=4); d.line((bx, by - 70, bx + 46, by - 6), fill=(118, 104, 80, 255), width=4)
            d.polygon([(bx - 52, by - 8), (bx + 52, by - 8), (bx + 40, by + 56), (bx - 40, by + 56)], fill=(96, 70, 40, 255))
            for k in range(4): d.line((bx - 50 + k * 2, by + 6 + k * 14, bx + 50 - k * 2, by + 6 + k * 14), fill=(60, 42, 24, 255), width=3)
            d.rounded_rectangle((bx - 18, by - 34, bx + 14, by - 6), 6, fill=(150, 40, 40, 255))      # Mom's red thermos
        shapes(out, basket, blur=1.0)
    # the brass bell tied on the rope, swings on each ring
    bby = 380 + 16 * jerk * 0.18
    bbx = rx(bby)
    a = math.radians(ang)
    def bell(d):
        L = 90
        cx, cy = bbx + L * math.sin(a), bby + L * math.cos(a)
        d.line((bbx, bby, cx, cy - 20), fill=(80, 70, 50, 255), width=4)
        poly = []
        for k in range(13):
            th = math.pi * k / 12
            r_ = 58 + 10 * math.sin(th * 2)
            px_, py_ = -r_ * math.cos(th), -r_ * 1.0 * math.sin(th) + 34
            poly.append((cx + px_ * math.cos(a) - py_ * math.sin(a), cy + px_ * math.sin(a) + py_ * math.cos(a)))
        d.polygon(poly, fill=(160, 120, 50, 255))
        d.ellipse((cx - 13 + 24 * math.sin(a * 1.6), cy + 30, cx + 13 + 24 * math.sin(a * 1.6), cy + 56), fill=(90, 66, 30, 255))
        d.line((cx - 52, cy + 30, cx + 52, cy + 30), fill=(200, 160, 80, 255), width=5)  # clapper lags
    shapes(out, bell, blur=0.9)
    add_layer(out, lambda d: d.ellipse((bbx - 50 + 90 * math.sin(a), bby + 40, bbx - 10 + 90 * math.sin(a), bby + 90), fill=(255, 230, 170)), 0.35 * lv, blur=6)
    # the climbing hands: long grey fingers wrapped round the rope, hand over hand
    cl = P.get("climb", 0.0)
    if cl > 0.001:
        base = TH_SILL + 180 - 470 * eio_(cl) - 40 * (P.get("fast", 0.0) * (0.5 + 0.5 * math.sin(t * 9)))
        for k, off in enumerate((0, 170)):
            hy = base + off + 14 * math.sin(t * 3.2 + k * math.pi) * (1 if cl < 0.999 or P.get("fast", 0) else 0.3)
            hx = rx(hy)
            side = -1 if k == 0 else 1
            def hand(d, hx=hx, hy=hy, side=side):
                g, gd = (104, 112, 114, 255), (62, 68, 72, 255)
                S = 1.6
                d.line((hx + side * 40, hy + 50, hx + side * 90, hy + 330), fill=(80, 86, 90, 255), width=50)          # thin forearm down into the dark
                d.ellipse((hx + side * 6 - 46, hy - 16, hx + side * 6 + 46, hy + 82), fill=g)                              # palm behind the rope
                for j in range(4):                                                                                          # four long fingers across the rope
                    fy = hy - 10 + j * 24
                    d.line((hx + side * 32, fy, hx - side * 48, fy - 6, hx - side * 92, fy + 16), fill=g, width=17, joint="curve")
                    d.ellipse((hx - side * 92 - 9, fy + 6, hx - side * 92 + 9, fy + 26), fill=(170, 176, 172, 255))            # pale nail tips
                    d.line((hx - side * 48, fy - 12, hx - side * 48, fy + 4), fill=gd, width=3)                                # knuckle crease
            shapes(out, hand, blur=1.3)
    # the face rising over the sill, left of the rope
    fc = eio_(P.get("face", 0.0))
    if fc > 0.01:
        fx, fy = TH_ROPE - 120, TH_SILL + 70 - 150 * fc
        shapes(out, lambda d: (d.ellipse((fx - 64, fy - 80, fx + 64, fy + 90), fill=(150, 156, 158, 255)),
                               d.ellipse((fx - 44, fy - 30, fx - 10, fy + 6), fill=(4, 4, 6, 255)), d.ellipse((fx + 10, fy - 30, fx + 44, fy + 6), fill=(4, 4, 6, 255))), blur=1.8)
        glow(out, fx - 26, fy - 16, 2.5, (230, 240, 255), 0.8 * fc); glow(out, fx + 28, fy - 16, 2.5, (230, 240, 255), 0.8 * fc)

def _th_leo(img, P, t, lv):
    """Little brother on the right, knees up, flashlight in both hands; wide eyes; breath vapour in the cold."""
    st = P.get("still", 0.0)
    br = math.sin(t * 2 * math.pi / 2.6) * (1 - st)
    gx, gy = 760, 880
    pl = eio_(P.get("pull", 0.0))
    def body(d):
        d.ellipse((gx - 110, gy + 80 + br * 3, gx + 150, gy + 460), fill=(92, 28, 30, 255))                 # red hoodie
        d.ellipse((gx - 140, gy + 330, gx + 30, gy + 520), fill=(40, 44, 70, 255))                           # knees (jeans)
        d.ellipse((gx - 62, gy - 70 + br * 2, gx + 62, gy + 70 + br * 2), fill=(176, 134, 112, 255))          # head
        d.chord((gx - 70, gy - 84 + br * 2, gx + 70, gy + 40 + br * 2), 180, 360, fill=(92, 28, 30, 255))     # hood up
        d.ellipse((gx - 36, gy - 8, gx - 10, gy + 20), fill=(240, 240, 236, 255)); d.ellipse((gx + 10, gy - 8, gx + 36, gy + 20), fill=(240, 240, 236, 255))
        lk = 6 * eio_(P.get("aim", 0.0)) + 8 * pl
        d.ellipse((gx - 30 - lk, gy - 2, gx - 18 - lk, gy + 12), fill=(10, 8, 8, 255)); d.ellipse((gx + 16 - lk, gy - 2, gx + 28 - lk, gy + 12), fill=(10, 8, 8, 255))
        d.ellipse((gx - 10, gy + 34, gx + 6, gy + 50), fill=(50, 20, 20, 255))                               # mouth open a little
    shapes(img, body, blur=1.3)
    # flashlight in his hands
    fx, fy = 676, 1060
    shapes(img, lambda d: (d.rounded_rectangle((fx - 10, fy - 18, fx + 70, fy + 18), 8, fill=(40, 40, 44, 255)),
                           d.ellipse((fx - 40, fy - 22, fx + 0, fy + 22), fill=(150, 112, 96, 255)), d.ellipse((fx + 40, fy - 20, fx + 80, fy + 24), fill=(150, 112, 96, 255))), blur=1)
    # his arm reaching for the rope (rings back)
    if pl > 0.01:
        tl = P.get("_tl"); tl = t if tl is None else tl
        _, jerk = _th_ringv(P, tl)
        hx, hy = gx - 60 + (TH_ROPE + 10 - gx + 60) * pl, 640 + 20 * jerk
        shapes(img, lambda d: (d.line((gx + 40, gy + 150, (gx + hx) / 2 + 20, hy + 60, hx + 20, hy), fill=(92, 28, 30, 255), width=48, joint="curve"),
                               d.ellipse((hx - 6, hy - 26, hx + 40, hy + 26), fill=(176, 134, 112, 255))), blur=1.2)
    # breath vapour
    for k in range(3):
        ph = (t * 0.4 + k / 3) % 1
        glow(img, gx - 30 - 60 * ph, gy + 40 - 40 * ph, 14 + 26 * ph, (180, 190, 210), 0.06 * (1 - ph) * (1 - st) * lv)
    add_layer(img, lambda d: d.arc((gx - 62, gy - 70, gx + 62, gy + 70), 120, 240, fill=(200, 215, 255)), 0.3 * lv, blur=4)   # rim from the beam

def _th_beam(img, P, t, lv):
    a = eio_(P.get("aim", 0.0))
    sx, sy = 636, 1060
    tx = 470 + (TH_ROPE - 30 - 470) * a + 6 * math.sin(t * 2.3) * (1 - P.get("still", 0.0))
    ty = 1380 + (TH_SILL - 200 - 1380) * a + 5 * math.sin(t * 3.1)
    dx, dy = tx - sx, ty - sy; L = math.hypot(dx, dy); nx, ny = -dy / L, dx / L
    spread = 0.30 * L
    add_layer(img, lambda d: d.polygon([(sx, sy), (tx + nx * spread, ty + ny * spread), (tx - nx * spread, ty - ny * spread)], fill=(150, 170, 200)), 0.16 * lv, blur=26)
    glow(img, tx, ty, 120, (190, 205, 255), 0.20 * lv, sy=0.8)
    glow(img, tx, ty, 40, (255, 255, 255), 0.05 * lv, sy=0.8)
    glow(img, sx, sy, 12, (255, 255, 240), 1.1 * lv)
    particles(img, t, "dust", 16, (int(min(sx, tx)), int(min(sy, ty)) - 60, int(max(sx, tx)), int(max(sy, ty)) + 60), seed=673, col=(220, 230, 255), s=0.25 * lv)

def _th_fore(img, P, t, lv):
    # your arm/sleeve on the floor (bottom-left) and Leo's small hand grabbing it
    shapes(img, lambda d: (d.line((180, CH + 60, 300, 1480, 440, 1390), fill=(30, 40, 70, 255), width=120, joint="curve"),
                           d.ellipse((410, 1340, 510, 1430), fill=(170, 128, 106, 255))), blur=2)
    g = eio_(P.get("grab", 0.0))
    if g > 0.01:
        hx, hy = 560 - 150 * g, 1330 + 90 * g
        shapes(img, lambda d: (d.line((700, 1220, 640, 1330, hx + 40, hy), fill=(92, 28, 30, 255), width=52, joint="curve"),
                               d.ellipse((hx - 34, hy - 30, hx + 40, hy + 34), fill=(176, 134, 112, 255)),
                               *[d.line((hx - 20 + k * 14, hy - 26, hx - 26 + k * 14, hy - 52 + 30 * g), fill=(176, 134, 112, 255), width=12) for k in range(4)]), blur=1.5)
    # 2026-12-25 11:29 (Part 2): ghand (0..1) = a long GREY hand creeping in from behind you (bottom-left edge) and closing
    # on your sleeve while Leo is visibly across the room with the flashlight. Fingers anticipate (spread), then close.
    gh = eio_(P.get("ghand", 0.0))
    if gh > 0.01:
        # big and readable at phone size: wrist from the bottom-left corner, palm lands on your forearm (~330,1440),
        # four long fingers spread first (anticipation) then curl over the sleeve; pale nails catch the beam spill.
        hx, hy = -60 + 420 * gh, 1780 - 420 * gh
        cl_ = 0.55 * max(0.0, (gh - 0.55) / 0.45)    # curls only half way: long fingers stay readable
        g, gd = (112, 120, 122, 255), (66, 72, 76, 255)
        def gh_draw(d):
            d.line((-220, CH + 80, hx - 150, hy + 170, hx - 40, hy + 40), fill=(78, 84, 88, 255), width=96, joint="curve")    # long thin forearm
            d.ellipse((hx - 100, hy - 70, hx + 100, hy + 80), fill=g)                                                          # palm
            for k in range(4):
                bx_, by_ = hx - 60 + k * 42, hy - 50
                tx_ = bx_ + 110 + k * 14 - 60 * cl_
                ty_ = by_ - 230 + 170 * cl_ + k * 10
                mx_, my_ = (bx_ + tx_) / 2 + 30, min(by_, ty_) - 30 + 40 * cl_
                d.line((bx_, by_, mx_, my_, tx_, ty_), fill=g, width=30, joint="curve")
                d.ellipse((tx_ - 16, ty_ - 16, tx_ + 16, ty_ + 16), fill=(180, 186, 182, 255))                              # nail tip
                d.line((mx_ - 10, my_ - 4, mx_ + 10, my_ + 4), fill=gd, width=4)                                            # knuckle crease
            d.line((hx + 80, hy + 10, hx + 160, hy - 50), fill=g, width=28)                                                 # thumb
        shapes(img, gh_draw, blur=1.4)
        add_layer(img, lambda d: d.arc((hx - 100, hy - 70, hx + 100, hy + 80), 200, 320, fill=(200, 215, 255)), 0.35 * lv, blur=5)   # beam rim
    # empty cocoa mug + comic on the floor (FG depth, catches the beam spill)
    shapes(img, lambda d: (d.rounded_rectangle((90, 1440, 170, 1530), 10, fill=(200, 196, 186, 255)), d.arc((150, 1460, 200, 1510), 270, 90, fill=(200, 196, 186, 255), width=10),
                           d.polygon([(600, 1500), (800, 1470), (830, 1560), (620, 1590)], fill=(170, 60, 50, 255))), blur=2.5)

def sc_treehouse(P, t):
    img = _th_static().copy()
    lv = P.get("lamp", 1.0) * (0.96 + 0.04 * math.sin(t * 5.3) * math.sin(t * 1.3))    # cheap flashlight: tiny unsteady output
    _th_outside(img, P, t, lv)
    # door frame (FG of the outside), moonlight spill on the sill
    x0, y0, x1, y1 = TH_DOOR
    shapes(img, lambda d: (d.rectangle((x0 - 28, y0 - 30, x0, y1), fill=(40, 30, 24, 255)), d.rectangle((x1, y0 - 30, x1 + 28, y1), fill=(40, 30, 24, 255)),
                           d.rectangle((x0 - 28, y0 - 30, x1 + 28, y0), fill=(40, 30, 24, 255)), d.rectangle((x0 - 40, y1 - 6, x1 + 40, y1 + 16), fill=(52, 40, 30, 255))), blur=1.2)
    add_layer(img, lambda d: d.polygon([(x0, y1 + 10), (x1, y1 + 10), (x1 + 160, 1300), (x0 - 160, 1300)], fill=(60, 80, 130)), 0.10, blur=30)
    # fingers hooked on the sill INSIDE (after the face rises)
    fc = eio_(P.get("face", 0.0))
    if fc > 0.3:
        k_ = (fc - 0.3) / 0.7
        shapes(img, lambda d: [d.line((TH_ROPE - 200 + j * 26, y1 + 2, TH_ROPE - 206 + j * 26, y1 + 8 + 36 * k_), fill=(150, 156, 158, 255), width=11) for j in range(4)], blur=1.2)
    _th_leo(img, P, t, lv)
    _th_beam(img, P, t, lv)
    _th_fore(img, P, t, lv)
    fog(img, t, 0.014, col=(90, 100, 130), speed=4)
    if "v" not in _TH_CACHE:
        yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)
        _TH_CACHE["v"] = np.clip(1 - (((xx - 470) / 720) ** 2 + ((yy - 860) / 980) ** 2), 0.25, 1)[..., None]
    img *= _TH_CACHE["v"]
    return img

SCENES["treehouse"] = sc_treehouse

# ------------------------------------------------------------------ skylight (2026-12-23 15:29 run, Reel 68 "Skylight")
# An attic bedroom on a snowy night, seen from the foot of the bed. ONE motivated source: the moon, coming through the SKYLIGHT in
# the sloped ceiling. While snow covers the glass the whole room is a dim blue glow; every patch that gets cleared lets a hard cold
# shaft down onto the bed, so the room literally lights up as the thing wipes. Dad sits in the armchair on the right (he is IN
# frame = visible proof he is not the one on the roof); you are under the quilt bottom-left, looking up. Dad's ritual: every snow
# night he climbs out, brushes the skylight clear and taps the glass twice (goodnight). Params: brush (0..1 a broom sweeps the snow
# off left->right, ragged edge), clear (0..1 radius of a wiped CIRCLE in the middle of the glass), wipe (0..1 a long grey hand
# pressed on the glass, circling = wiping), glove (0..1 Dad's dark glove knuckles at the glass edge; taps on SK_TAP), dent (taps
# on snow-covered glass: two finger dents appear + the snow shivers on SK_TAP), face (0..1 a pale face pressed into the circle),
# dadlook (0..1 Dad's head tips up toward the glass), still (Dad stops breathing), lamp.
SK_TAP = (0.02, 0.34)
SK_QUAD = [(300, 250), (620, 250), (700, 650), (220, 650)]
SK_BOX = (220, 250, 700, 650)
SK_C = (455, 440)
_SK_CACHE = {}

def _sk_static():
    if "s" in _SK_CACHE: return _SK_CACHE
    img = canvas((22, 22, 30), (14, 14, 20))
    def room(d):
        # sloped ceiling (planks running toward the ridge) above, a low knee wall below, floor at the bottom
        d.polygon([(0, 0), (CW, 0), (CW, 780), (0, 860)], fill=(34, 33, 42, 255))
        for k in range(10):
            y = 80 * k + 20
            d.line((0, y + 40, CW, y - 30), fill=(20, 19, 26, 255), width=4)
        for x in (90, 820):                                                                  # two rafters
            d.polygon([(x - 26, 0), (x + 26, 0), (x + 30 + (x - 450) * 0.25, 830), (x - 30 + (x - 450) * 0.25, 830)], fill=(28, 24, 26, 255))
        d.polygon([(0, 860), (CW, 780), (CW, 1260), (0, 1260)], fill=(26, 30, 46, 255))       # knee wall, dark blue paper
        for k in range(26):                                                                  # tiny star print on the wallpaper
            sx, sy = (k * 137) % CW, 900 + (k * 263) % 330
            d.regular_polygon((sx, sy, 7), 5, fill=(52, 58, 84, 255))
        d.line((0, 860, CW, 780), fill=(16, 14, 18, 255), width=10)
        d.polygon([(0, 1260), (CW, 1260), (CW, CH), (0, CH)], fill=(30, 24, 22, 255))         # floor
        for k in range(8): d.line((0, 1290 + k * 42, CW, 1280 + k * 44), fill=(18, 14, 13, 255), width=3)
        # the skylight frame (deep wooden well in the slope)
        q = SK_QUAD
        d.polygon([(q[0][0] - 40, q[0][1] - 34), (q[1][0] + 40, q[1][1] - 34), (q[2][0] + 50, q[2][1] + 46), (q[3][0] - 50, q[3][1] + 46)], fill=(44, 36, 32, 255))
        d.polygon([(q[0][0] - 14, q[0][1] - 12), (q[1][0] + 14, q[1][1] - 12), (q[2][0] + 18, q[2][1] + 16), (q[3][0] - 18, q[3][1] + 16)], fill=(26, 21, 20, 255))
        # pull-down blind rolled up at the bottom edge of the well + its cord
        d.rounded_rectangle((q[3][0] - 30, q[3][1] + 20, q[2][0] + 30, q[2][1] + 44), 10, fill=(170, 160, 140, 255))
        d.line((SK_C[0], q[2][1] + 44, SK_C[0] + 6, q[2][1] + 170), fill=(170, 160, 140, 255), width=4)
        d.ellipse((SK_C[0] - 4, q[2][1] + 164, SK_C[0] + 16, q[2][1] + 184), fill=(170, 160, 140, 255))
    shapes(img, room, blur=1.4)
    # glass mask
    m = Image.new("L", (CW, CH), 0); ImageDraw.Draw(m).polygon(SK_QUAD, fill=255)
    M = cv2.GaussianBlur(np.asarray(m, np.float32) / 255, (0, 0), 1.0)
    x0, y0, x1, y1 = SK_BOX
    gm = M[y0:y1, x0:x1][..., None]
    w, h = x1 - x0, y1 - y0
    # sky behind the glass: deep navy, stars, the moon just off the top-right corner (glow)
    sky = np.zeros((h, w, 3), np.float32); sky[:] = np.linspace(0, 1, h, dtype=np.float32)[:, None, None] * (np.array((18, 26, 52), np.float32) / 255 - np.array((6, 9, 24), np.float32) / 255) + np.array((6, 9, 24), np.float32) / 255
    big = np.zeros((CH, CW, 3), np.float32); big[y0:y1, x0:x1] = sky
    rng = np.random.default_rng(681)
    for _ in range(55): glow(big, rng.uniform(x0, x1), rng.uniform(y0, y1), rng.uniform(0.8, 1.6), (210, 220, 255), rng.uniform(0.3, 0.8))
    glow(big, 640, 270, 120, (150, 170, 230), 0.55); glow(big, 650, 262, 34, (235, 240, 255), 1.2)
    sky = big[y0:y1, x0:x1].copy()
    # snow lying on the glass, seen from below: soft blue-white, lumpy, brightest where the moon is
    n = sum(cv2.resize(rng.random((max(2, h // s), max(2, w // s)), dtype=np.float32), (w, h), interpolation=cv2.INTER_CUBIC) / (i + 1) for i, s in enumerate((90, 36, 12, 5)))
    n = (n - n.min()) / (n.max() - n.min())
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    moonish = np.exp(-(((xx + x0 - 640) / 380) ** 2 + ((yy + y0 - 270) / 380) ** 2))
    snow = (np.array((70, 84, 118), np.float32) / 255)[None, None] * (0.55 + 0.45 * n[..., None]) * (0.7 + 0.6 * moonish[..., None])
    _SK_CACHE.update(s=img, gm=gm, sky=sky, snow=snow, noise=n, xx=xx, yy=yy)
    yv, xv = np.mgrid[0:CH, 0:CW].astype(np.float32)
    _SK_CACHE["v"] = np.clip(1 - (((xv - 450) / 760) ** 2 + ((yv - 820) / 1000) ** 2), 0.22, 1)[..., None]
    return _SK_CACHE

def _sk_taps(P, tl):
    """Press amount 0..1 from the two taps on the shot clock (anticipation lift, quick press, settle)."""
    v = 0.0
    for c in SK_TAP:
        dt = tl - c
        if -0.08 < dt < 0: v = max(v, -0.3 * (dt + 0.08) / 0.08)
        elif 0 <= dt < 0.22: v = max(v, math.exp(-(dt / 0.06) ** 2))
    return v

def _sk_glass(img, P, t, C):
    x0, y0, x1, y1 = SK_BOX
    tl = P.get("_tl"); tl = t if tl is None else tl
    xx, yy, n = C["xx"], C["yy"], C["noise"]
    clear = np.zeros(xx.shape, np.float32)
    br = eio_(P.get("brush", 0.0))
    if br > 0.001:                                                                            # broom swept area, ragged edge
        bx = -40 + (x1 - x0 + 80) * br
        clear = np.maximum(clear, np.clip((bx - xx + 30 * (n - 0.5)) / 14, 0, 1)) * (0.92 + 0.08 * (yy > 20))
    cr = eio_(P.get("clear", 0.0))
    if cr > 0.001:                                                                            # wiped circle, smeared rim
        R = 40 + 150 * cr
        d = np.hypot(xx + x0 - SK_C[0], (yy + y0 - SK_C[1]) * 1.12)
        clear = np.maximum(clear, np.clip((R - d + 40 * (n - 0.5)) / 18, 0, 1))
    snow = C["snow"]
    dent = P.get("dent", 0.0)
    if dent > 0.001:                                                                          # taps from outside dent the snow
        pr = _sk_taps(P, tl)
        snow = snow * (1 + 0.10 * pr)
        for k, (dx, dy) in enumerate(((-30, 40), (34, 28))):
            if tl > SK_TAP[k] - 0.02 or dent >= 1.5:
                dd = np.exp(-(((xx + x0 - SK_C[0] - dx) / 16) ** 2 + ((yy + y0 - SK_C[1] - dy) / 22) ** 2))
                snow = snow * (1 - 0.55 * dd[..., None])
    sky = C["sky"].copy()
    if 0.001 < br < 0.999:                                                                    # Dad's broom head at the sweep edge
        bx = -40 + (x1 - x0 + 80) * br
        bb = np.clip(1 - np.abs(xx - bx - 10) / 16, 0, 1) * (yy > 30)
        bh = np.clip(1 - np.abs(xx - bx - 40 - 0.25 * (yy - 200)) / 9, 0, 1) * (yy < 210)
        dark = np.maximum(bb * (0.8 + 0.2 * np.sin(yy * 0.9)), bh)[..., None]
        sky = sky * (1 - dark) + np.array((0.07, 0.05, 0.04), np.float32) * dark
        snow = snow * (1 - dark) + np.array((0.07, 0.05, 0.04), np.float32) * dark
    glass = snow * (1 - clear[..., None]) + sky * clear[..., None]
    reg = img[y0:y1, x0:x1]
    reg[:] = reg * (1 - C["gm"]) + glass * C["gm"]
    # falling snow seen through the cleared glass + a faint reflection streak on the pane
    lay = np.zeros_like(img)
    particles(lay, t, "snow", 18, SK_BOX, seed=682, col=(220, 228, 250), s=0.5)
    img[y0:y1, x0:x1] += lay[y0:y1, x0:x1] * (clear[..., None] * C["gm"])
    frac = float(clear.mean())
    return frac, clear

def _sk_hand(img, P, t, C):
    w = P.get("wipe", 0.0)
    if w <= 0.001: return
    cr = eio_(P.get("clear", 0.0)); R = 40 + 150 * cr
    ang = t * 3.0 if P.get("still", 0.0) < 0.5 or P.get("face", 0) < 0.5 else 1.3
    hx = SK_C[0] + (R - 30) * 0.8 * math.cos(ang); hy = SK_C[1] + (R - 30) * 0.7 * math.sin(ang)
    lay = img.copy()
    def hand(d):
        g, gd = (128, 134, 138, 255), (84, 90, 96, 255)
        d.line((hx + 10, hy - 40, hx + 70, 120), fill=(70, 76, 82, 255), width=70)                   # forearm going up the roof
        d.ellipse((hx - 62, hy - 56, hx + 62, hy + 66), fill=g)                                   # palm pressed flat on the glass
        for j, a in enumerate((-0.6, -0.2, 0.2, 0.6)):                                            # four long bony fingers, gaps between
            L = 150 - 18 * abs(j - 1.5)
            ex, ey = hx + L * math.sin(a), hy + 50 + L * math.cos(a)
            d.line((hx + 40 * math.sin(a), hy + 36, ex, ey), fill=(20, 22, 28, 255), width=24)
            d.line((hx + 40 * math.sin(a), hy + 36, ex, ey), fill=g, width=17)
            mx, my = (hx + 40 * math.sin(a) + ex) / 2, (hy + 36 + ey) / 2
            d.line((mx - 9, my, mx + 9, my), fill=gd, width=3)                                    # knuckle crease
            d.ellipse((ex - 11, ey - 11, ex + 11, ey + 11), fill=(184, 190, 190, 255))           # pale pressed pads
        d.line((hx + 56, hy + 6, hx + 104, hy - 30), fill=g, width=26)                            # thumb
        d.ellipse((hx - 30, hy - 20, hx + 30, hy + 36), fill=(150, 156, 160, 255))               # palm flattened on the pane
    shapes(lay, hand, blur=1.4)
    x0, y0, x1, y1 = SK_BOX
    m = np.zeros((CH, CW, 1), np.float32); m[y0:y1, x0:x1] = C["gm"]
    a = min(1.0, w)
    img[:] = img * (1 - m * a) + lay * (m * a)

def _sk_face(img, P, t, C):
    fc = eio_(P.get("face", 0.0))
    if fc <= 0.01: return
    fx, fy = SK_C[0] - 10, SK_C[1] + 10
    lay = img.copy()
    s = 0.8 + 0.2 * fc
    shapes(lay, lambda d: (d.ellipse((fx - 82 * s, fy - 104 * s, fx + 82 * s, fy + 112 * s), fill=(96, 102, 108, 255)),
                           d.ellipse((fx - 70 * s, fy - 92 * s, fx + 70 * s, fy + 100 * s), fill=(146, 152, 156, 255)),
                           d.ellipse((fx - 54 * s, fy - 40 * s, fx - 10 * s, fy + 10 * s), fill=(4, 4, 6, 255)),
                           d.ellipse((fx + 10 * s, fy - 40 * s, fx + 54 * s, fy + 10 * s), fill=(4, 4, 6, 255)),
                           d.ellipse((fx - 12 * s, fy + 20 * s, fx + 12 * s, fy + 40 * s), fill=(168, 172, 174, 255)),    # nose flattened on the glass
                           d.ellipse((fx - 22 * s, fy + 56 * s, fx + 22 * s, fy + 86 * s), fill=(20, 18, 22, 255))), blur=2.2)   # mouth hanging open
    glow(lay, fx - 30 * s, fy - 14 * s, 2.6, (230, 240, 255), 0.9 * fc); glow(lay, fx + 32 * s, fy - 14 * s, 2.6, (230, 240, 255), 0.9 * fc)
    x0, y0, x1, y1 = SK_BOX
    m = np.zeros((CH, CW, 1), np.float32); m[y0:y1, x0:x1] = C["gm"]
    img[:] = img * (1 - m * fc) + lay * (m * fc)

def _sk_glove(img, P, t):
    g = P.get("glove", 0.0)
    if g <= 0.001: return
    tl = P.get("_tl"); tl = t if tl is None else tl
    pr = _sk_taps(P, tl)
    gx, gy = SK_C[0] + 20, 590 - 16 * pr
    shapes(img, lambda d: (d.line((gx + 20, gy - 40, gx + 80, 270), fill=(18, 16, 18, 255), width=60),
                           d.rounded_rectangle((gx - 46, gy - 40, gx + 46, gy + 26), 22, fill=(22, 20, 24, 255)),
                           *[d.ellipse((gx - 44 + k * 24, gy + 4 + 6 * pr, gx - 22 + k * 24, gy + 30 + 6 * pr), fill=(34, 30, 34, 255)) for k in range(4)]),
           alpha=min(1, g), blur=1.2)

def _sk_people(img, P, t, lv):
    st = P.get("still", 0.0)
    br = math.sin(t * 2 * math.pi / 3.2) * (1 - st)
    lk = eio_(P.get("dadlook", 0.0))
    # Dad in the armchair on the right: flannel shirt, beard, a mug on the armrest, a book on his lap
    hx, hy = 700 - 14 * lk, 930 - 26 * lk + br * 2
    def dad(d):
        d.rounded_rectangle((540, 960, 880, 1440), 60, fill=(30, 46, 40, 255))                       # armchair
        d.rounded_rectangle((520, 1120, 600, 1420), 30, fill=(34, 52, 44, 255))                       # left armrest
        d.ellipse((585, 1000 + br * 3, 815, 1300), fill=(96, 40, 36, 255))                             # flannel torso
        for k in range(5): d.line((600 + k * 44, 1010, 600 + k * 44, 1290), fill=(70, 28, 26, 255), width=6)
        d.polygon([(600, 1260), (820, 1260), (760, 1440), (560, 1440)], fill=(40, 42, 56, 255))        # legs
        d.polygon([(610, 1220), (720, 1200), (730, 1250), (620, 1270)], fill=(140, 120, 90, 255))       # book on his lap
        d.ellipse((hx - 66, hy - 80, hx + 66, hy + 80), fill=(150, 114, 92, 255))                       # head
        d.chord((hx - 70, hy - 88, hx + 70, hy + 10), 180, 360, fill=(46, 34, 28, 255))                 # hair
        d.chord((hx - 64, hy + 4, hx + 64, hy + 96), 0, 180, fill=(58, 42, 34, 255))                    # beard
        ey = hy - 12 - 10 * lk
        d.ellipse((hx - 40, ey, hx - 14, ey + 16), fill=(226, 226, 222, 255)); d.ellipse((hx + 12, ey, hx + 38, ey + 16), fill=(226, 226, 222, 255))
        d.ellipse((hx - 32, ey + 1 - 4 * lk, hx - 22, ey + 13 - 4 * lk), fill=(10, 8, 8, 255)); d.ellipse((hx + 20, ey + 1 - 4 * lk, hx + 30, ey + 13 - 4 * lk), fill=(10, 8, 8, 255))
        d.rounded_rectangle((540, 1080, 590, 1140), 8, fill=(190, 186, 176, 255))                       # mug on the armrest
    shapes(img, dad, blur=1.4)
    for k in range(3):                                                                                  # steam off his mug
        ph = (t * 0.35 + k / 3) % 1
        glow(img, 565 + 10 * math.sin(t + k), 1070 - 70 * ph, 10 + 14 * ph, (170, 180, 200), 0.05 * (1 - ph) * lv)
    # you under the quilt, bottom-left, eyes up at the skylight
    def you(d):
        d.ellipse((20, 1330, 860, 1760), fill=(54, 64, 104, 255))                                        # quilt
        for k in range(5): d.line((60 + k * 170, 1350, 20 + k * 170, 1700), fill=(40, 46, 80, 255), width=6)
        d.rounded_rectangle((60, 1260, 340, 1380), 40, fill=(190, 192, 200, 255))                         # pillow
        d.ellipse((140, 1220, 280, 1370), fill=(170, 130, 108, 255))                                      # your face
        d.chord((130, 1200, 290, 1320), 180, 360, fill=(40, 28, 22, 255))
        d.ellipse((168, 1270, 196, 1290), fill=(236, 236, 232, 255)); d.ellipse((222, 1270, 250, 1290), fill=(236, 236, 232, 255))
        d.ellipse((178, 1268, 190, 1280), fill=(10, 8, 8, 255)); d.ellipse((232, 1268, 244, 1280), fill=(10, 8, 8, 255))
        d.line((240, 1395, 330, 1360), fill=(54, 64, 104, 255), width=40)                                 # quilt pulled up
    shapes(img, you, blur=1.4)

def sc_skylight(P, t):
    C = _sk_static()
    img = C["s"].copy()
    frac, clear = _sk_glass(img, P, t, C)
    _sk_hand(img, P, t, C)
    _sk_face(img, P, t, C)
    _sk_glove(img, P, t)
    lamp = P.get("lamp", 1.0)
    lit = 0.30 + 0.70 * min(1.0, frac * 2.2)                                                         # the room lights up as glass clears
    lv = lamp * lit
    _sk_people(img, P, t, lv)
    # the moon shaft from the cleared glass down onto the bed + dust in it; dim diffuse blue from the snow otherwise
    x0, y0, x1, y1 = SK_BOX
    add_layer(img, lambda d: d.polygon([(x0 + 40, y1), (x1 - 40, y1), (x1 + 120, 1500), (x0 - 160, 1500)], fill=(120, 140, 200)), 0.16 * lv * min(1, frac * 2.5), blur=34)
    glow(img, 330, 1330, 260, (110, 130, 190), 0.16 * lv, sy=0.6)
    glow(img, 460, 450, 300, (90, 110, 170), 0.10 * lamp, sy=0.8)
    particles(img, t, "dust", 20, (x0 - 100, y1, x1 + 100, 1450), seed=683, col=(210, 220, 255), s=0.22 * lv * min(1, frac * 2.5))
    # rim light from the moon on Dad's head + your face
    add_layer(img, lambda d: d.arc((634 - 14 * P.get("dadlook", 0), 850, 766, 1010), 200, 330, fill=(200, 215, 255)), 0.45 * lv, blur=4)
    fog(img, t, 0.012, col=(90, 100, 140), speed=3)
    img *= C["v"]
    img *= 0.55 + 0.45 * lit
    return img

SCENES["skylight"] = sc_skylight

# ------------------------------------------------------------------ chairlift (2026-12-23 16:29 run, Reel 69 "Last Chair")
# A night-skiing chairlift stopped halfway up, seen from in front of the chair. ONE motivated source: the sodium floodlight on the
# lift tower to the right (warm orange cone full of falling snow; everything else is blue night + snow glow). Depth: FG snowy spruce
# tops far below the dangling skis, MG the chair (you left, Dad right), BG the slope climbing to the upper right with the next towers'
# lamps in the haze. Dad's ritual: last chair of the night he pulls the safety bar down and taps your knee twice (safe). Tonight both
# his mittens stay on the bar (IN frame = proof) and something taps your knee from below.
# Params: bar (0..1 safety bar lowered), dadtap (0..1 Dad's right mitten over on your knee; taps on CL_TAP), stop (1 = the lift just
# stopped: damped pendulum sway from the shot start), arm (0..1 a long grey arm rising out of the trees to your knee; taps on CL_TAP
# when tap=1), grab (0..1 its fingers wrapped around your left ski instead), dadlook (0..1 Dad's head turns down to you), still
# (Dad stops breathing), kick (0..1 your ski jerks), lamp.
CL_TAP = (0.02, 0.34)
CL_PIV = (450, 30)
CL_KNEE = (292, 965)
CL_SKI = (196, 1250)
_CL_CACHE = {}

def _cl_static():
    if "s" in _CL_CACHE: return _CL_CACHE
    img = canvas((8, 10, 24), (18, 22, 40))
    rng = np.random.default_rng(691)
    for _ in range(40): glow(img, rng.uniform(0, CW), rng.uniform(0, 520), rng.uniform(0.7, 1.4), (200, 210, 255), rng.uniform(0.2, 0.6))
    def bg(d):
        d.polygon([(0, 1250), (CW, 420), (CW, CH), (0, CH)], fill=(30, 36, 54, 255))                     # the slope, snow in starlight
        for k in range(26):                                                                               # tree line along the run edge
            x = (k * 61) % CW; y = 1250 - (x / CW) * 830 - 30 - (k * 37) % 70
            d.polygon([(x, y - 70), (x - 22, y + 10), (x + 22, y + 10)], fill=(16, 20, 30, 255))
        for k in range(3):                                                                                # far lift towers up the slope
            x = 560 + k * 140; y = 1250 - (x / CW) * 830 - 210 + k * 10
            d.line((x, y, x, y + 230 - k * 40), fill=(22, 24, 34, 255), width=8 - 2 * k)
            d.line((x - 30 + 6 * k, y, x + 30 - 6 * k, y), fill=(22, 24, 34, 255), width=6 - k)
        # the near tower on the right with the floodlight
        d.polygon([(800, 120), (836, 120), (870, CH), (780, CH)], fill=(14, 14, 20, 255))
        d.line((760, 150, 900, 150), fill=(18, 18, 24, 255), width=16)
        d.rounded_rectangle((770, 168, 822, 206), 8, fill=(40, 34, 30, 255))
    shapes(img, bg, blur=1.6)
    for k in range(3):
        x = 560 + k * 140; y = 1250 - (x / CW) * 830 - 214 + k * 10
        glow(img, x, y, 5 - k, (255, 180, 100), 0.9); glow(img, x, y, 30 - 6 * k, (255, 160, 80), 0.12)
    _CL_CACHE["s"] = img
    yv, xv = np.mgrid[0:CH, 0:CW].astype(np.float32)
    _CL_CACHE["v"] = np.clip(1 - (((xv - 470) / 820) ** 2 + ((yv - 760) / 1050) ** 2), 0.25, 1)[..., None]
    return _CL_CACHE

def _cl_taps(tl):
    v = 0.0
    for c in CL_TAP:
        dt = tl - c
        if -0.08 < dt < 0: v = max(v, -0.3 * (dt + 0.08) / 0.08)
        elif 0 <= dt < 0.22: v = max(v, math.exp(-(dt / 0.06) ** 2))
    return v

def _cl_angle(P, t, tl):
    a = 0.5 * math.sin(t * 1.1)                                                                           # idle sway in the wind
    if P.get("stop", 0.0) > 0.5:                                                                          # lift just stopped: pendulum
        a += 5.5 * math.exp(-tl * 0.55) * math.sin(tl * 2.6 + 0.15)
    return a

def _cl_chair(P, t, tl):
    """The chair group (hanger, seat, riders, bar, skis, the arm) drawn upright on its own RGBA layer; rotated later about CL_PIV."""
    lay = Image.new("RGBA", (CW, CH), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    st = P.get("still", 0.0); br = math.sin(t * 2 * math.pi / 3.0) * (1 - st)
    bar = eio_(P.get("bar", 1.0)); lk = eio_(P.get("dadlook", 0.0))
    steel, steel_d = (70, 74, 84, 255), (34, 36, 44, 255)
    d.line((450, 30, 450, 560), fill=steel_d, width=18); d.line((446, 30, 446, 560), fill=steel, width=6)  # hanger
    d.ellipse((428, 14, 472, 52), fill=steel)                                                             # grip on the cable
    d.line((450, 560, 450, 610), fill=steel_d, width=18); d.line((140, 600, 760, 600), fill=steel_d, width=16)
    d.rounded_rectangle((150, 610, 750, 820), 22, fill=(38, 44, 66, 255))                                 # seat back
    for k in range(4): d.line((170, 650 + k * 44, 730, 650 + k * 44), fill=(28, 32, 50, 255), width=5)
    # you (left): blue jacket, white beanie with a pompom, goggles up on the forehead
    yh = (300, 640)
    d.rounded_rectangle((200, 700 + br * 1.5, 400, 930), 50, fill=(40, 92, 150, 255))
    d.ellipse((yh[0] - 62, yh[1] - 70, yh[0] + 62, yh[1] + 74), fill=(176, 134, 110, 255))
    d.chord((yh[0] - 68, yh[1] - 104, yh[0] + 68, yh[1] + 10), 180, 360, fill=(220, 222, 228, 255))
    d.ellipse((yh[0] - 20, yh[1] - 132, yh[0] + 20, yh[1] - 92), fill=(220, 222, 228, 255))
    d.rounded_rectangle((yh[0] - 58, yh[1] - 46, yh[0] + 58, yh[1] - 14), 14, fill=(30, 30, 40, 255))
    d.rounded_rectangle((yh[0] - 50, yh[1] - 42, yh[0] + 50, yh[1] - 18), 10, fill=(200, 120, 60, 255))  # goggle lens
    ey = yh[1] + 6
    d.ellipse((yh[0] - 38, ey, yh[0] - 12, ey + 18), fill=(232, 232, 228, 255)); d.ellipse((yh[0] + 12, ey, yh[0] + 38, ey + 18), fill=(232, 232, 228, 255))
    look = 6 * (1 if P.get("arm", 0) > 0.3 or P.get("grab", 0) > 0.3 else 0)
    d.ellipse((yh[0] - 30, ey + 3 + look, yh[0] - 18, ey + 15 + look), fill=(10, 8, 8, 255)); d.ellipse((yh[0] + 20, ey + 3 + look, yh[0] + 32, ey + 15 + look), fill=(10, 8, 8, 255))
    # Dad (right): red jacket, dark beanie, beard
    hx, hy = 600 - 18 * lk, 615 + 10 * lk + br * 2
    d.rounded_rectangle((470, 690 + br * 2, 740, 940), 60, fill=(150, 40, 36, 255))
    d.line((605, 700, 605, 930), fill=(110, 28, 26, 255), width=6)                                        # zip
    d.ellipse((hx - 70, hy - 82, hx + 70, hy + 84), fill=(160, 120, 96, 255))
    d.chord((hx - 76, hy - 110, hx + 76, hy + 6), 180, 360, fill=(30, 32, 40, 255))
    d.chord((hx - 66, hy + 6, hx + 66, hy + 100), 0, 180, fill=(70, 50, 38, 255))
    ey = hy - 4
    d.ellipse((hx - 44, ey, hx - 16, ey + 18), fill=(230, 230, 226, 255)); d.ellipse((hx + 14, ey, hx + 42, ey + 18), fill=(230, 230, 226, 255))
    dx, dy = -8 * lk, 5 * lk
    d.ellipse((hx - 36 + dx, ey + 3 + dy, hx - 24 + dx, ey + 15 + dy), fill=(10, 8, 8, 255)); d.ellipse((hx + 22 + dx, ey + 3 + dy, hx + 34 + dx, ey + 15 + dy), fill=(10, 8, 8, 255))
    # legs: thighs toward us, shins hanging, boots
    for kx, col in ((255, (30, 40, 70, 255)), (345, (30, 40, 70, 255)), (560, (34, 34, 42, 255)), (660, (34, 34, 42, 255))):
        d.rounded_rectangle((kx - 40, 900, kx + 40, 1000), 30, fill=col)
        d.rounded_rectangle((kx - 32, 980, kx + 32, 1110), 20, fill=col)
        d.rounded_rectangle((kx - 38, 1090, kx + 38, 1160), 14, fill=(46, 46, 56, 255))
    # skis hanging from the boots, tips toward us and down; your left ski jerks when kicked / grabbed
    kick = P.get("kick", 0.0) * math.sin(t * 22) * 10
    for j, (kx, col) in enumerate(((255, (220, 200, 60, 255)), (345, (220, 200, 60, 255)), (560, (60, 140, 180, 255)), (660, (60, 140, 180, 255)))):
        off = kick if j == 0 else 0
        d.polygon([(kx - 20 + off, 1150), (kx + 20 + off, 1150), (kx + 26 + off * 1.5, 1420), (kx - 26 + off * 1.5, 1420)], fill=col)
        d.ellipse((kx - 26 + off * 1.5, 1400, kx + 26 + off * 1.5, 1440), fill=col)
    # the safety bar: hinged at the hanger, swings from over our heads down to our laps
    by = 470 + 420 * bar
    d.line((160, by, 740, by), fill=steel_d, width=20); d.line((160, by - 4, 740, by - 4), fill=steel, width=6)
    d.line((450, 600, 450, by), fill=steel_d, width=14)
    if bar > 0.85:                                                                                        # footrest under the boots
        d.line((450, by, 450, 1120), fill=steel_d, width=12); d.line((190, 1120, 710, 1120), fill=steel_d, width=12)
    # mittens: both of Dad's on the bar (proof), unless he is doing the ritual tap on your knee
    dt = eio_(P.get("dadtap", 0.0)); pr = _cl_taps(tl) if dt > 0.5 else 0.0
    mit = (200, 60, 50, 255)
    d.rounded_rectangle((520, by - 34, 584, by + 22), 20, fill=mit)
    mx = 680 + (CL_KNEE[0] + 40 - 680) * dt; my = (by - 6) + (CL_KNEE[1] - 20 - (by - 6)) * dt - 18 * pr
    if dt > 0.05: d.line((700, 800, mx + 20, my), fill=(150, 40, 36, 255), width=46)
    d.rounded_rectangle((mx - 34, my - 28, mx + 34, my + 28), 20, fill=mit)
    d.rounded_rectangle((200, by - 30, 256, by + 20), 18, fill=(40, 92, 150, 255))                         # your glove on the bar
    # the arm out of the trees
    a = eio_(P.get("arm", 0.0)); g = eio_(P.get("grab", 0.0))
    if a > 0.01 or g > 0.01:
        tap = _cl_taps(tl) if P.get("tap", 0.0) > 0.5 else 0.0
        tx, ty = (CL_KNEE[0] - 30, CL_KNEE[1] + 30 - 22 * tap) if g < 0.5 else CL_SKI
        base = (150, 1700)
        hx2 = base[0] + (tx - base[0]) * max(a, g); hy2 = base[1] + (ty - base[1]) * max(a, g)
        ex, ey = (base[0] + hx2) / 2 - 90, (base[1] + hy2) / 2 + 20                                     # elbow bent outward
        grey, dark = (150, 156, 160, 255), (20, 22, 28, 255)
        for w, c in ((60, dark), (48, grey)):
            d.line((base[0], base[1], ex, ey), fill=c, width=w); d.line((ex, ey, hx2, hy2), fill=c, width=w - 6)
        d.ellipse((ex - 30, ey - 30, ex + 30, ey + 30), fill=grey)
        d.ellipse((hx2 - 56, hy2 - 50, hx2 + 56, hy2 + 54), fill=dark)
        d.ellipse((hx2 - 50, hy2 - 44, hx2 + 50, hy2 + 48), fill=grey)                                    # palm
        for j, ang in enumerate((-0.9, -0.45, 0.0, 0.45)):                                                 # long bony fingers, curled over
            L = 140 - 14 * abs(j - 1.5)
            if g > 0.5: fx, fy = hx2 + 118, hy2 - 42 + j * 30 + 10                                     # across the ski = gripping it                     # wrapped around the ski
            else: fx, fy = hx2 + L * math.sin(ang + 0.3), hy2 - L * math.cos(ang + 0.3)
            sx_, sy_ = (hx2 + 30, hy2 - 40 + j * 26) if g > 0.5 else (hx2, hy2 - 10)                     # gripping: knuckles in a row
            d.line((sx_, sy_, fx, fy), fill=dark, width=30); d.line((sx_, sy_, fx, fy), fill=grey, width=22)
            mx_, my_ = (sx_ + fx) / 2, (sy_ + fy) / 2
            d.line((mx_ - 8, my_ - 3, mx_ + 8, my_ + 3), fill=(96, 102, 108, 255), width=3)
            d.ellipse((fx - 13, fy - 13, fx + 13, fy + 13), fill=(190, 196, 196, 255))
        th = (hx2 + 10, hy2 + 36, hx2 + 96, hy2 + 70) if g > 0.5 else (hx2 - 40, hy2 + 4, hx2 - 90, hy2 - 50)
        d.line(th, fill=dark, width=32); d.line(th, fill=grey, width=24)                               # thumb
    return lay

def sc_chairlift(P, t):
    C = _cl_static()
    img = C["s"].copy()
    tl = P.get("_tl"); tl = t if tl is None else tl
    lamp = P.get("lamp", 1.0)
    # the cable running up the slope through the grip, sagging slightly; the floodlight cone (behind the chair)
    shapes(img, lambda d: d.line((0, 92, CW, -32), fill=(20, 20, 28, 255), width=7), blur=1.0)
    add_layer(img, lambda d: d.polygon([(780, 200), (815, 200), (560, 1600), (-200, 1600)], fill=(255, 150, 70)), 0.07 * lamp, blur=40)
    glow(img, 796, 196, 10, (255, 200, 130), 1.4 * lamp); glow(img, 796, 196, 70, (255, 150, 70), 0.30 * lamp)
    particles(img, t, "snow", 34, (0, 160, CW, 1500), seed=692, col=(255, 210, 160), s=0.35 * lamp)    # snow lit in the cone
    # the chair, swaying about its grip
    lay = np.asarray(_cl_chair(P, t, tl), np.float32) / 255
    ang = _cl_angle(P, t, tl)
    M = cv2.getRotationMatrix2D(CL_PIV, ang, 1.0)
    lay = cv2.warpAffine(lay, M, (CW, CH), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
    lay = cv2.GaussianBlur(lay, (0, 0), 1.3)
    m = lay[..., 3:4]
    # lighting on the chair: cool night fill + warm floodlight from the right
    xr = np.linspace(0, 1, CW, dtype=np.float32)[None, :, None]
    light = (0.42 + 0.30 * xr) * lamp
    warm = np.array((1.10, 0.92, 0.78), np.float32)
    img[:] = img * (1 - m) + lay[..., :3] * light * warm * m
    # warm rim down the right edges (Dad's shoulder + head) from the floodlight
    add_layer(img, lambda d: d.arc((560, 520, 700, 720), 280, 40, fill=(255, 160, 80)), 0.35 * lamp, blur=5)
    # FG: snowy spruce tops far below, dark, slightly out of focus
    def trees(d):
        for k, x in enumerate((-20, 170, 400, 610, 800, 960)):
            y = 1400 + (k * 53) % 90
            for tier in range(4):                                                                         # layered spruce boughs
                ty = y + tier * 70; w_ = 60 + tier * 45
                d.polygon([(x, ty), (x - w_, ty + 120), (x + w_, ty + 120)], fill=(8, 10, 16, 255))
                d.polygon([(x, ty), (x - w_ * 0.7, ty + 50), (x + w_ * 0.7, ty + 50)], fill=(56, 64, 90, 255))
    shapes(img, trees, blur=3.0)
    particles(img, t, "snow", 26, (0, 0, CW, CH), seed=693, col=(210, 220, 250), s=0.28)                  # snow in the night air
    fog(img, t, 0.035, col=(90, 100, 140), speed=6)
    img *= C["v"]
    return img

SCENES["chairlift"] = sc_chairlift


# ------------------------------------------------------------------ pullout (2026-12-23 18:29 run, Reel 70 "Scoot Over")
# Grandma's basement, 1:12 AM, a pull-out couch. Camera low behind you, just over the couch's back cushions (big, dark, blurred at
# the bottom edge = foreground). You lie on your side facing AWAY from us (your striped flannel back fills the lower middle); your
# sister Maya sits up against the far arm, lit ONLY by her phone (cool white from below = the one motivated source), BOTH thumbs on
# the screen (the proof, readable at phone size). Knotty-pine paneling, one high basement window (faint snow blue). Params:
#   word (text written on your back; "|" = new line), write (0..1 how much of it the grey finger has traced; strokes ease in and
#   out one at a time, letters stay as pressed grooves in the flannel), fing (0..1 a long grey finger rising out of the crack
#   between the couch cushions to your back; the tip rides the current stroke), mwrite (0..1 Maya's own finger writes "NIGHT":
#   phone face-down on her lap, her arm reaches across), look (0..1 Maya looks up from the phone at your back, eyes catch the
#   light), still (your breathing stops), lamp (phone level), type (Maya's thumbs tap).
PO_HEAD = (560, 640)       # Maya's head
PO_PHONE = (560, 810)      # her phone, held at her chest in both hands
PO_CRACK = (478, 1430)     # the crack between the two couch-back cushions (foreground)
PO_TXT = (214, 1086)       # top-left of the first written line on your back
PO_LET = (66, 84, 80, 104) # letter w, h, advance, line height
_PO_CACHE = {}
_PO_GLYPH = {
    "S": [[(0.9, 0.12), (0.5, 0.0), (0.12, 0.14), (0.16, 0.4), (0.5, 0.5), (0.86, 0.6), (0.88, 0.86), (0.5, 1.0), (0.1, 0.88)]],
    "C": [[(0.9, 0.15), (0.5, 0.0), (0.1, 0.25), (0.1, 0.75), (0.5, 1.0), (0.9, 0.85)]],
    "O": [[(0.5 + 0.45 * math.sin(a * math.pi / 7), 0.5 - 0.5 * math.cos(a * math.pi / 7)) for a in range(15)]],
    "T": [[(0.0, 0.0), (1.0, 0.0)], [(0.5, 0.0), (0.5, 1.0)]],
    "N": [[(0.0, 1.0), (0.0, 0.0), (1.0, 1.0), (1.0, 0.0)]],
    "I": [[(0.5, 0.0), (0.5, 1.0)]],
    "G": [[(0.9, 0.15), (0.5, 0.0), (0.1, 0.25), (0.1, 0.75), (0.5, 1.0), (0.9, 0.8), (0.9, 0.55), (0.55, 0.55)]],
    "H": [[(0.0, 0.0), (0.0, 1.0)], [(1.0, 0.0), (1.0, 1.0)], [(0.0, 0.5), (1.0, 0.5)]],
    "V": [[(0.0, 0.0), (0.5, 1.0), (1.0, 0.0)]],
    "E": [[(1.0, 0.0), (0.0, 0.0), (0.0, 1.0), (1.0, 1.0)], [(0.0, 0.5), (0.8, 0.5)]],
    "R": [[(0.0, 1.0), (0.0, 0.0), (0.75, 0.04), (0.92, 0.26), (0.75, 0.48), (0.0, 0.5)], [(0.4, 0.5), (1.0, 1.0)]],
}

def _po_strokes(word, x0, y0):
    """Strokes (lists of screen points) for `word` written on your back, following the curve of your shoulders."""
    W, H, ADV, LH = PO_LET
    out = []
    for li, line in enumerate(word.split("|")):
        lx = x0 + 18 * li
        for ci, ch in enumerate(line):
            for st in _PO_GLYPH.get(ch, []):
                pts = []
                for (u, v) in st:
                    x = lx + ci * ADV + u * W
                    y = y0 + li * LH + v * H + 0.00022 * (x - 430) ** 2   # the back curves away at both shoulders
                    pts.append((x, y))
                out.append(pts)
    return out

def _po_partial(strokes, prog):
    """Return (drawn strokes, pen point) for progress 0..1: one stroke at a time, each eased (anticipation-free smoothstep)."""
    n = len(strokes)
    if n == 0 or prog <= 0: return [], None
    f = min(prog, 1.0) * n; k = min(int(f), n - 1); fr = f - k if prog < 1 else 1.0
    fr = fr * fr * (3 - 2 * fr)
    done = [s for s in strokes[:k]]
    s = strokes[k]
    L = [0.0]
    for a, b in zip(s, s[1:]): L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    tgt = L[-1] * fr; cur = [s[0]]; pen = s[0]
    for i in range(1, len(s)):
        if L[i] <= tgt: cur.append(s[i]); pen = s[i]
        else:
            seg = L[i] - L[i - 1]; q = (tgt - L[i - 1]) / seg if seg else 0
            pen = (s[i - 1][0] + (s[i][0] - s[i - 1][0]) * q, s[i - 1][1] + (s[i][1] - s[i - 1][1]) * q); cur.append(pen); break
    done.append(cur)
    return done, pen

def _po_static():
    if "s" in _PO_CACHE: return _PO_CACHE["s"]
    img = canvas((20, 16, 14), (10, 8, 8))
    rng = np.random.default_rng(70)
    # knotty-pine paneling: vertical boards, dark seams, a few knots
    def boards(d):
        for x in range(-20, CW, 74):
            c = int(34 + rng.uniform(-5, 5)); d.rectangle((x, 0, x + 72, 900), fill=(c + 8, c, c - 8, 255)); d.line((x, 0, x, 900), fill=(14, 10, 8, 255), width=4)
            for _ in range(2):
                ky = rng.uniform(60, 860); d.ellipse((x + 22, ky, x + 44, ky + 14), fill=(22, 16, 12, 255))
    shapes(img, boards, alpha=0.9, blur=2.5)
    # high basement window, upper right: faint snow-blue, snow banked against the glass
    window(img, 600, 150, 820, 300, 0.0, moon=0.12)
    shapes(img, lambda d: (d.rectangle((592, 142, 828, 308), outline=(30, 26, 26, 255), width=12), d.polygon([(600, 300), (650, 262), (720, 276), (820, 250), (820, 300)], fill=(150, 160, 190, 255))), blur=1.5)
    glow(img, 710, 225, 170, (80, 100, 160), 0.10)
    # a framed photo on the paneling (Grandma's wall), barely there
    shapes(img, lambda d: (d.rectangle((150, 260, 290, 420), fill=(44, 36, 30, 255)), d.rectangle((166, 276, 274, 404), fill=(26, 24, 26, 255))), alpha=0.8, blur=2)
    # the couch: far arm (right) Maya leans on, the pull-out frame, thin mattress + quilt toward us
    shapes(img, lambda d: d.rounded_rectangle((690, 600, 880, 990), 50, fill=(54, 40, 34, 255)), blur=3)                    # far arm, rust tweed
    shapes(img, lambda d: d.polygon([(60, 880), (860, 860), (900, 1500), (0, 1520)], fill=(70, 66, 74, 255)), blur=4)       # mattress / sheet
    shapes(img, lambda d: d.line((40, 900, 880, 878), fill=(40, 38, 46, 255), width=10), blur=2)                              # mattress edge
    shapes(img, lambda d: [d.line((x, 880, x * 1.12 - 50, 1500), fill=(58, 54, 62, 255), width=4) for x in range(80, 900, 110)], alpha=0.5, blur=4)
    _PO_CACHE["s"] = img
    return img

def _po_maya(img, P, t, lv):
    hx, hy = PO_HEAD; px, py = PO_PHONE
    look = eio_(P.get("look", 0.0)); mw = P.get("mwrite", 0.0)
    br = 0.5 + 0.5 * math.sin(t * 2 * math.pi / 3.6)
    # pillow behind her + quilt over her legs running toward you
    shapes(img, lambda d: d.rounded_rectangle((470, 560, 700, 760), 50, fill=(84, 80, 78, 255)), blur=3)
    shapes(img, lambda d: d.polygon([(420, 900), (820, 880), (860, 1040), (380, 1060)], fill=(60, 74, 96, 255)), blur=3)
    # body: mustard hoodie, sitting up
    shapes(img, lambda d: d.polygon([(470, 700 - 3 * br), (650, 700 - 3 * br), (690, 900), (440, 910)], fill=(110, 84, 34, 255)), blur=2.5)
    # head (turns toward your back as she looks up: shifts left/down), dark hair + ponytail
    hx2 = hx - 26 * look; hy2 = hy + 12 * look
    shapes(img, lambda d: d.ellipse((hx2 - 56, hy2 - 70, hx2 + 56, hy2 + 66), fill=(150, 112, 92, 255)), blur=1.5)
    shapes(img, lambda d: (d.chord((hx2 - 62, hy2 - 80, hx2 + 62, hy2 + 40), 180, 360, fill=(30, 20, 18, 255)),
                           d.polygon([(hx2 + 40, hy2 - 50), (hx2 + 96, hy2 + 10), (hx2 + 70, hy2 + 90), (hx2 + 50, hy2 + 10)], fill=(30, 20, 18, 255))), blur=1.5)
    # eyes: down at the phone, or up at your back (whites catch the screen light)
    if look < 0.5:
        shapes(img, lambda d: [d.arc((hx2 + dx - 14, hy2 - 4, hx2 + dx + 14, hy2 + 12), 20, 160, fill=(40, 26, 24, 255), width=4) for dx in (-22, 22)], blur=0.8)
    else:
        shapes(img, lambda d: [d.ellipse((hx2 + dx - 11, hy2 - 8, hx2 + dx + 11, hy2 + 8), fill=(220, 226, 236, 255)) for dx in (-24, 20)], blur=0.6)
        shapes(img, lambda d: [d.ellipse((hx2 + dx - 5, hy2 - 3, hx2 + dx + 5, hy2 + 7), fill=(20, 16, 16, 255)) for dx in (-30, 14)], blur=0.5)
    shapes(img, lambda d: d.line((hx2 - 14, hy2 + 34, hx2 + 14, hy2 + 34), fill=(70, 36, 36, 255), width=4), blur=0.8)
    sl = (110, 84, 34, 255); skin = (156, 118, 98, 255)
    if mw > 0.001:
        # the ritual: phone face-down on her lap (its glow a thin rim on the quilt); her arm is drawn over your back in _po_mwrite
        shapes(img, lambda d: d.rounded_rectangle((520, 880, 600, 912), 8, fill=(20, 20, 24, 255)), blur=1)
        glow(img, 560, 912, 70, (160, 190, 255), 0.35 * lv, sy=0.3)
        glow(img, hx2, hy2, 120, (160, 190, 255), 0.10 * lv)
        return
    # the phone: both hands, BOTH thumbs on the screen (the proof); screen = the one light
    ty = P.get("type", 0.0); tp = [abs(math.sin(t * 7.0 + k)) * 6 * ty for k in (0, 1.7)]
    shapes(img, lambda d: (d.line((470, 760, px - 46, py + 26), fill=sl, width=40), d.line((650, 760, px + 46, py + 26), fill=sl, width=40)), blur=2)
    shapes(img, lambda d: d.rounded_rectangle((px - 44, py - 70, px + 44, py + 70), 12, fill=(16, 16, 20, 255)), blur=0.8)
    shapes(img, lambda d: d.rounded_rectangle((px - 38, py - 62, px + 38, py + 62), 9, fill=(120, 140, 175, 255)), blur=0.6)
    shapes(img, lambda d: [d.rectangle((px - 30, py - 50 + 14 * j, px + 30 - 18 * (j % 3), py - 44 + 14 * j), fill=(70, 86, 120, 255)) for j in range(6)], alpha=0.7, blur=0.5)
    # her hands around the phone sides + the two thumbs pressing in from the bottom corners
    shapes(img, lambda d: (d.ellipse((px - 66, py - 10, px - 28, py + 56), fill=skin), d.ellipse((px + 28, py - 10, px + 66, py + 56), fill=skin),
                           d.line((px - 44, py + 36, px - 14, py + 2 - tp[0]), fill=skin, width=22), d.line((px + 44, py + 36, px + 14, py + 2 - tp[1]), fill=skin, width=22)), blur=1)
    shapes(img, lambda d: (d.line((px - 44, py + 38, px - 14, py + 4 - tp[0]), fill=(90, 60, 50, 255), width=3), d.line((px + 44, py + 38, px + 14, py + 4 - tp[1]), fill=(90, 60, 50, 255), width=3)), alpha=0.6, blur=0.8)
    shapes(img, lambda d: (d.ellipse((px - 22, py - 2 - tp[0], px - 6, py + 12 - tp[0]), fill=(190, 160, 150, 255)), d.ellipse((px + 6, py - 2 - tp[1], px + 22, py + 12 - tp[1]), fill=(190, 160, 150, 255))), blur=0.6)
    # the screen lights her face from below + her hands, spills a little forward onto your shoulder
    glow(img, px, py - 30, 30, (200, 225, 255), 0.30 * lv)
    glow(img, px, py - 90, 150, (140, 175, 255), 0.20 * lv, sy=1.2)
    glow(img, hx2, hy2 + 30, 90, (150, 185, 255), 0.22 * lv)
    add_layer(img, lambda d: d.arc((hx2 - 56, hy2 - 66, hx2 + 56, hy2 + 66), 20, 160, fill=(150, 185, 255), width=6), 0.5 * lv, blur=3)

def _po_mwrite(img, P, t, lv):
    """Maya's own finger writing NIGHT on your back (the ritual): her mustard sleeve reaches down from her side over your shoulder."""
    mw = P.get("mwrite", 0.0)
    if mw <= 0.001: return
    strokes = _po_strokes("NIGHT", PO_TXT[0] + 40, PO_TXT[1] + 10)
    dn, pen = _po_partial(strokes, min(1.0, mw))
    _po_grooves(img, dn, 0.9)
    if pen is None: return
    ex, ey = pen; sl = (110, 84, 34, 255); skin = (156, 118, 98, 255)
    shapes(img, lambda d: (d.line((480, 780, (480 + ex) / 2 + 40, (780 + ey) / 2 - 80, ex + 30, ey - 50), fill=sl, width=46, joint="curve"),
                           d.ellipse((ex + 4, ey - 68, ex + 56, ey - 22), fill=skin), d.line((ex + 18, ey - 30, ex + 2, ey - 4), fill=skin, width=16)), blur=1.6)
    add_layer(img, lambda d: d.line((480, 780, (480 + ex) / 2 + 40, (780 + ey) / 2 - 80), fill=(130, 160, 230), width=5), 0.25 * lv, blur=3)

def _po_grooves(img, strokes, a=1.0):
    """Letters pressed into the flannel: a dark groove with a faint cool rim on its lower edge (lit from Maya's phone)."""
    if not strokes: return
    shapes(img, lambda d: [d.line([(x, y) for x, y in s], fill=(18, 20, 24, 255), width=8, joint="curve") for s in strokes if len(s) > 1], alpha=0.75 * a, blur=1.6)
    add_layer(img, lambda d: [d.line([(x + 1, y + 5) for x, y in s], fill=(120, 150, 210), width=3) for s in strokes if len(s) > 1], 0.35 * a, blur=1.5)

def _po_me(img, P, t, lv):
    """You, on your side facing away from us: the back of your head, your striped flannel back, quilt at your hip."""
    br = 0.5 + 0.5 * math.sin(t * 2 * math.pi / 3.8) * (1 - P.get("still", 0.0))
    sh = 6 * br
    # hair (back of your head) on the pillow edge, upper left of your back
    shapes(img, lambda d: d.ellipse((250, 890 - sh, 430, 1050 - sh), fill=(44, 30, 24, 255)), blur=2)
    shapes(img, lambda d: [d.arc((262 + k * 12, 896 - sh, 420 - k * 10, 1046 - sh), 200, 330, fill=(64, 46, 36, 255), width=3) for k in range(5)], alpha=0.7, blur=1)
    # the back: a broad rounded shape, teal/grey flannel with vertical stripes following the curve
    back = [(150, 1040 - sh), (300, 1000 - sh), (560, 1010 - sh), (730, 1080 - sh), (780, 1260), (760, 1440), (120, 1460), (100, 1240)]
    shapes(img, lambda d: d.polygon(back, fill=(54, 76, 82, 255)), blur=3)
    def stripes(d):
        for x in range(150, 780, 34):
            d.line((x, 1030 - sh + 0.00028 * (x - 430) ** 2 * 100 / 100, x + (x - 440) * 0.1, 1450), fill=(40, 58, 64, 255), width=6)
        for y in range(1060, 1450, 46):
            d.line((110, y - sh * (1460 - y) / 460, 780, y - sh * (1460 - y) / 460), fill=(66, 90, 96, 255), width=2)
    shapes(img, stripes, alpha=0.55, blur=1.8)
    # phone light on the top edge of your shoulder + the far side of your head (rim, cool)
    add_layer(img, lambda d: d.line((300, 1000 - sh, 560, 1010 - sh, 730, 1080 - sh), fill=(130, 165, 235), width=7, joint="curve"), 0.30 * lv, blur=5)
    add_layer(img, lambda d: d.arc((250, 890 - sh, 430, 1050 - sh), 280, 20, fill=(130, 165, 235), width=5), 0.30 * lv, blur=3)
    # quilt over your hip, lower right
    shapes(img, lambda d: d.polygon([(470, 1330), (900, 1250), (900, 1520), (420, 1520)], fill=(70, 48, 56, 255)), blur=4)
    shapes(img, lambda d: [d.line((520 + k * 70, 1310 - k * 12, 560 + k * 70, 1520), fill=(56, 38, 46, 255), width=5) for k in range(6)], alpha=0.5, blur=3)
    return sh

def _po_finger(img, P, t, pen):
    fg = eio_(P.get("fing", 0.0))
    if fg <= 0.01: return
    cx, cy = PO_CRACK
    # where the tip is: rising out of the crack toward the writing point (or the first letter if nothing is written yet)
    tgt = pen if pen is not None else (PO_TXT[0] + 10, PO_TXT[1] + 20)
    tx = cx + (tgt[0] - cx) * fg; ty = cy + (tgt[1] - cy) * fg
    jit = 2.0 * math.sin(t * 13) * fg                     # a faint living tremor while it writes
    tx += jit; ty += jit * 0.5
    grey = (92, 98, 104, 255); dk = (30, 32, 36, 255)
    mx, my = (cx + tx) / 2 + 40, (cy + ty) / 2 + 20     # one long bend: too long to be a hand's finger
    shapes(img, lambda d: d.line((cx, cy + 30, mx, my, tx, ty), fill=dk, width=52, joint="curve"), blur=2)
    shapes(img, lambda d: d.line((cx, cy + 30, mx, my, tx, ty), fill=grey, width=40, joint="curve"), blur=1.4)
    shapes(img, lambda d: d.line((cx, cy + 30, mx, my, tx, ty), fill=dk, width=4, joint="curve"), alpha=0.5, blur=1.2)   # shadowed underside
    for q in (0.25, 0.45, 0.62, 0.8):                   # too many knuckle creases
        kx = cx + (mx - cx) * q * 2 if q < 0.5 else mx + (tx - mx) * (q - 0.5) * 2
        ky = cy + 30 + (my - cy - 30) * q * 2 if q < 0.5 else my + (ty - my) * (q - 0.5) * 2
        shapes(img, lambda d, kx=kx, ky=ky: d.arc((kx - 12, ky - 6, kx + 12, ky + 6), 200, 340, fill=dk, width=3), blur=0.8)
    shapes(img, lambda d: d.ellipse((tx - 11, ty - 9, tx + 11, ty + 9), fill=(92, 88, 94, 255)), blur=0.8)    # the grey nail
    add_layer(img, lambda d: d.line((mx - 10, my, tx - 8, ty), fill=(120, 150, 220), width=4), 0.18, blur=3)          # phone-light rim
    # the dent where it presses the flannel
    add_layer(img, lambda d: d.ellipse((tx - 26, ty + 4, tx + 26, ty + 20), fill=(0, 0, 0)), 0.0, blur=1)
    shapes(img, lambda d: d.ellipse((tx - 24, ty + 2, tx + 24, ty + 18), fill=(10, 12, 14, 255)), alpha=0.35, blur=5)

def sc_pullout(P, t):
    img = _po_static().copy()
    lv = P.get("lamp", 1.0) * (0.97 + 0.03 * math.sin(t * 0.9))
    particles(img, t, "snow", 22, (606, 156, 814, 294), seed=701, col=(190, 205, 240), s=0.4)
    _po_maya(img, P, t, lv)
    particles(img, t, "dust", 30, (380, 560, 760, 1000), seed=702, col=(170, 200, 255), s=0.25)   # dust in the screen light
    _po_me(img, P, t, lv)
    word = P.get("word", "SCOOT|OVER")
    strokes = _po_strokes(word, *PO_TXT)
    dn, pen = _po_partial(strokes, P.get("write", 0.0))
    _po_grooves(img, dn)
    _po_mwrite(img, P, t, lv)
    # foreground: the couch's back cushions, huge and dark at the lens, a black crack between them
    # the finger is drawn BEFORE the cushions so it comes up out of the black crack between them (no visible hand)
    _po_finger(img, P, t, pen)
    shapes(img, lambda d: (d.rounded_rectangle((-60, 1440, 462, 1760), 80, fill=(36, 26, 24, 255)), d.rounded_rectangle((494, 1420, 980, 1760), 80, fill=(40, 30, 26, 255))), blur=7)
    shapes(img, lambda d: d.polygon([(462, 1470), (494, 1460), (490, CH), (466, CH)], fill=(2, 2, 3, 255)), alpha=0.85, blur=4)
    fog(img, t, 0.008, col=(110, 120, 150), speed=2)
    if "v" not in _PO_CACHE:
        yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)
        _PO_CACHE["v"] = np.clip(1 - (((xx - 500) / 760) ** 2 + ((yy - 980) / 1000) ** 2), 0.28, 1)[..., None]
    img *= _PO_CACHE["v"]
    return img

SCENES["pullout"] = sc_pullout

# ------------------------------------------------------------------ xmasbed (2026-12-23 19:29 run, Reel 71 "Santa Can't Come")
# Christmas Eve, Grandma's guest room, 11:58 PM. Camera low at the pillows, close. You lie on your side FACING us, eyes squeezed shut
# (left-centre, big); Mom sleeps on the far pillow (right, a little higher = further away), BOTH hands folded under her cheek = the
# proof, readable at phone size. The ONE motivated source: a string of old big-bulb Christmas lights wound along the top rail of the
# wooden headboard (warm, multicolour, a slow uneven twinkle) - it lights the tops of both faces and, later, the thing from below.
# Params:
#   reach (0..1 a long grey arm comes down over the headboard to your face), tap (1 = its two fingertips tap your eyelids, twice per
#   ~1.2 s while reach is 1), face (0..1 a grey face rising behind the headboard rail and peeking over it, lit from below by the bulbs, eyes open),
#   mtap (0..1 the ritual: Mom's own hand reaches across and taps your eyelids), whisper (Mom's lips move, eyes still shut),
#   squeeze (your eyes screw tighter), still (your breathing stops), lamp (lights level), drop (0..1 one bulb by the thing goes out).
XB_ME = (330, 905)        # your face centre
XB_MOM = (655, 760)       # Mom's face centre
XB_RAIL = 470             # headboard top rail y
_XB_CACHE = {}
_XB_BULBS = [(60 + 64 * k, XB_RAIL + 10 + 16 * math.sin(k * 0.9) ** 2, [(255, 70, 50), (60, 200, 90), (255, 190, 60), (70, 120, 255), (240, 90, 200)][k % 5])
             for k in range(13)]

def _xb_static():
    if "s" in _XB_CACHE: return _XB_CACHE["s"]
    img = canvas((20, 16, 20), (8, 6, 8))
    rng = np.random.default_rng(71)
    # faded rose wallpaper behind the headboard (barely there), a small dark window upper left with snow ticking past
    shapes(img, lambda d: [d.ellipse((x, y, x + 22, y + 22), outline=(40, 30, 36, 255), width=3) for x in range(-10, CW, 90) for y in range(20, 460, 110)], alpha=0.6, blur=2)
    window(img, 70, 120, 250, 330, 0.0, moon=0.08)
    shapes(img, lambda d: d.rectangle((62, 112, 258, 338), outline=(34, 28, 30, 255), width=12), blur=1.5)
    # headboard: dark walnut, a top rail + spindles (the bulbs sit on the rail)
    shapes(img, lambda d: (d.rectangle((0, XB_RAIL - 26, CW, XB_RAIL + 22), fill=(52, 34, 24, 255)),
                           [d.rectangle((x, XB_RAIL + 20, x + 26, 640), fill=(44, 28, 20, 255)) for x in range(30, CW, 110)]), blur=2)
    shapes(img, lambda d: d.line((0, XB_RAIL - 22, CW, XB_RAIL - 22), fill=(80, 56, 40, 255), width=4), alpha=0.7, blur=1.5)
    # pillows: Mom's (far, right, higher) and yours (near, left, bigger)
    shapes(img, lambda d: d.rounded_rectangle((470, 610, 880, 860), 70, fill=(150, 140, 150, 255)), blur=4)
    shapes(img, lambda d: d.rounded_rectangle((20, 700, 600, 1060), 90, fill=(170, 160, 168, 255)), blur=4)
    shapes(img, lambda d: [d.arc((40 + k * 60, 720, 300 + k * 60, 1040), 200, 260, fill=(140, 130, 140, 255), width=4) for k in range(4)], alpha=0.5, blur=3)
    # the patchwork quilt pulled up to your chins, running to the bottom of the frame
    def quilt(d):
        cols = [(110, 40, 44), (50, 74, 60), (120, 96, 60), (60, 58, 90), (96, 50, 70)]
        for i, y in enumerate(range(1000, CH + 120, 120)):
            for j, x in enumerate(range(-40, CW + 120, 120)):
                c = cols[(i * 2 + j) % 5]; dy = 0.00018 * (x - 300) ** 2
                d.polygon([(x, y + dy), (x + 120, y + dy + 6), (x + 124, y + 126 + dy), (x + 2, y + 120 + dy)], fill=c + (255,))
    shapes(img, quilt, alpha=0.95, blur=3)
    shapes(img, lambda d: [d.line((x, 990, x + 40, CH), fill=(30, 20, 22, 255), width=5) for x in range(-40, CW + 120, 120)], alpha=0.5, blur=2.5)
    _XB_CACHE["s"] = img
    return img

def _xb_lights(img, t, lv, drop):
    """The string of bulbs on the rail: each twinkles on its own slow cycle; returns the warm mean level for the faces."""
    shapes(img, lambda d: d.line([(x, y - 6) for x, y, _ in _XB_BULBS], fill=(16, 30, 18, 255), width=4, joint="curve"), blur=1)
    tot = 0.0
    for k, (x, y, c) in enumerate(_XB_BULBS):
        f = 0.82 + 0.18 * math.sin(t * (0.7 + 0.13 * k) + k * 1.7)
        if k == 6: f *= (1 - eio_(drop))                       # the bulb nearest the thing dies
        f *= lv; tot += f
        shapes(img, lambda d, x=x, y=y, c=c, f=f: d.ellipse((x - 9, y - 4, x + 9, y + 20), fill=tuple(int(v * (0.25 + 0.75 * f)) for v in c) + (255,)), blur=0.7)
        glow(img, x, y + 8, 46, c, 0.42 * f)
        glow(img, x, y + 60, 150, c, 0.07 * f, sy=1.4)
    return tot / len(_XB_BULBS)

def _xb_closed_eye(d, x, y, w, tight, col):
    # a closed lid = one soft downward arc; tighter = more creases at the outer corner
    d.arc((x - w, y - 8 - 4 * tight, x + w, y + 10), 20, 160, fill=col, width=4)
    for k in range(int(round(2 * tight))):
        d.line((x + w * (0.9 + 0.12 * k), y - 2 + 6 * k, x + w * (1.25 + 0.12 * k), y - 6 + 8 * k), fill=col, width=2)

def _xb_mom(img, P, t, lv, warm):
    hx, hy = XB_MOM
    br = 0.5 + 0.5 * math.sin(t * 2 * math.pi / 4.4)
    skin = (150, 118, 104, 255); hair = (58, 36, 26, 255)
    shapes(img, lambda d: d.ellipse((hx - 96, hy - 100 - 2 * br, hx + 90, hy + 40), fill=hair), blur=2.5)      # hair on the pillow
    # the quilt pulled up to her shoulders (her side of the bed), hem across
    shapes(img, lambda d: d.polygon([(hx - 200, hy + 96), (CW, hy + 70), (CW, 1100), (hx - 240, 1100)], fill=(64, 70, 96, 255)), blur=3)
    shapes(img, lambda d: d.line((hx - 200, hy + 96, CW, hy + 70), fill=(110, 110, 140, 255), width=5), alpha=0.6, blur=2)
    shapes(img, lambda d: d.ellipse((hx - 66, hy - 76, hx + 62, hy + 70), fill=skin), blur=1.5)
    shapes(img, lambda d: d.chord((hx - 74, hy - 92, hx + 70, hy + 10), 180, 360, fill=hair), blur=1.5)
    shapes(img, lambda d: (_xb_closed_eye(d, hx - 26, hy - 6, 15, 0, (60, 34, 30, 255)), _xb_closed_eye(d, hx + 22, hy - 6, 15, 0, (60, 34, 30, 255))), blur=0.7)
    wh = P.get("whisper", 0.0); m = abs(math.sin(t * 9.0)) * wh
    shapes(img, lambda d: d.ellipse((hx - 14, hy + 34 - 2 * m, hx + 14, hy + 40 + 7 * m), fill=(84, 40, 40, 255)), blur=0.8)
    # BOTH hands folded together under her cheek (the proof): two pale ovals + finger lines, lit by the bulbs
    mt = eio_(P.get("mtap", 0.0))
    if mt < 0.02:
        shapes(img, lambda d: (d.ellipse((hx - 120, hy + 20, hx - 20, hy + 96), fill=(168, 132, 118, 255)), d.ellipse((hx - 108, hy + 44, hx + 4, hy + 118), fill=(160, 126, 112, 255))), blur=1)
        shapes(img, lambda d: [d.line((hx - 100 + 18 * k, hy + 50, hx - 92 + 18 * k, hy + 108), fill=(110, 80, 70, 255), width=3) for k in range(4)], alpha=0.7, blur=0.8)
        glow(img, hx - 60, hy + 60, 70, (255, 200, 150), 0.16 * warm)
    glow(img, hx, hy - 60, 110, (255, 180, 120), 0.18 * warm)
    add_layer(img, lambda d: d.arc((hx - 96, hy - 100, hx + 90, hy + 40), 200, 340, fill=(255, 170, 120), width=6), 0.35 * warm, blur=3)

def _xb_me(img, P, t, lv, warm):
    hx, hy = XB_ME
    still = P.get("still", 0.0); br = (0.5 + 0.5 * math.sin(t * 2 * math.pi / 3.4)) * (1 - still)
    sq = max(P.get("squeeze", 0.0), 0.0)
    skin = (176, 138, 118, 255); hair = (70, 44, 30, 255)
    yb = hy - 4 * br
    shapes(img, lambda d: d.ellipse((hx - 140, yb - 158, hx + 134, yb + 50), fill=hair), blur=2.5)
    shapes(img, lambda d: d.ellipse((hx - 118, yb - 128, hx + 112, yb + 128), fill=skin), blur=1.6)
    shapes(img, lambda d: d.chord((hx - 128, yb - 150, hx + 122, yb + 0), 180, 360, fill=hair), blur=1.6)
    shapes(img, lambda d: d.chord((hx - 118, yb - 120, hx + 112, yb + 10), 180, 360, fill=hair), blur=2.2)   # a soft fringe
    shapes(img, lambda d: [d.arc((hx - 150 + 26 * k, yb - 160, hx + 60 + 24 * k, yb - 10), 200, 300, fill=(92, 60, 42, 255), width=3) for k in range(5)], alpha=0.5, blur=1.2)
    ec = (70, 40, 34, 255)
    shapes(img, lambda d: (_xb_closed_eye(d, hx - 46, yb + 6, 26, sq, ec), _xb_closed_eye(d, hx + 44, yb + 6, 26, sq, ec)), blur=0.8)
    shapes(img, lambda d: (d.arc((hx - 76, yb - 30 - 6 * sq, hx - 16, yb - 6), 200, 340, fill=ec, width=4), d.arc((hx + 14, yb - 30 - 6 * sq, hx + 74, yb - 6), 200, 340, fill=ec, width=4)), alpha=0.8, blur=0.8)
    shapes(img, lambda d: d.line((hx - 18, yb + 74, hx + 18, yb + 74 - 2 * sq), fill=(110, 56, 54, 255), width=5), blur=0.8)   # pressed lips
    shapes(img, lambda d: d.ellipse((hx - 8, yb + 30, hx + 8, yb + 48), fill=(150, 108, 92, 255)), alpha=0.6, blur=2)
    glow(img, hx, yb - 90, 150, (255, 180, 120), 0.20 * warm)
    add_layer(img, lambda d: d.arc((hx - 140, yb - 158, hx + 134, yb + 50), 200, 340, fill=(255, 170, 110), width=8), 0.45 * warm, blur=4)
    # the quilt pulled up under your chin: a folded-over hem of the top patch row (covers the shoulders)
    shapes(img, lambda d: d.polygon([(0, yb + 112), (CW, yb + 60), (CW, yb + 190), (0, yb + 230)], fill=(118, 44, 48, 255)), blur=3)
    shapes(img, lambda d: d.line((0, yb + 114, CW, yb + 62), fill=(160, 90, 80, 255), width=5), alpha=0.6, blur=2)
    shapes(img, lambda d: [d.line((x, yb + 112 - x * 0.058, x + 4, yb + 230 - x * 0.044), fill=(84, 30, 34, 255), width=3) for x in range(60, CW, 120)], alpha=0.6, blur=1.5)
    return yb

def _xb_mtap(img, P, t, yb, warm):
    """The ritual: Mom's hand reaches across the pillows and taps your eyelids twice with two fingertips."""
    mt = eio_(P.get("mtap", 0.0))
    if mt < 0.02: return
    hx, hy = XB_MOM; ex, ey = XB_ME[0], yb + 6
    ph = (t % 1.2) / 1.2; dip = (math.exp(-((ph - 0.25) / 0.05) ** 2) + math.exp(-((ph - 0.55) / 0.05) ** 2)) * 10 * (mt > 0.98)
    tx = hx - 40 + (ex + 10 - (hx - 40)) * mt; ty = hy + 60 + (ey - 34 - (hy + 60)) * mt + dip
    shapes(img, lambda d: d.line((hx + 40, hy + 110, (hx + tx) / 2 + 20, ty - 30, tx + 60, ty - 10), fill=(96, 100, 120, 255), width=58, joint="curve"), blur=2)
    shapes(img, lambda d: (d.ellipse((tx + 20, ty - 46, tx + 100, ty + 14), fill=(168, 132, 118, 255)),
                           d.line((tx + 34, ty - 8, tx - 20, ty + 22), fill=(168, 132, 118, 255), width=16), d.line((tx + 44, ty + 2, tx + 60, ty + 26), fill=(168, 132, 118, 255), width=16)), blur=1)
    glow(img, tx + 50, ty - 20, 60, (255, 190, 140), 0.14 * warm)

def _xb_reach(img, P, t, yb, warm):
    """The grey arm: down over the headboard rail between the bulbs, too long, bending once; two fingertips settle on your lids."""
    r = eio_(P.get("reach", 0.0))
    if r < 0.02: return
    ex, ey = XB_ME[0], yb + 4
    tap = P.get("tap", 0.0)
    ph = (t % 1.2) / 1.2; lift = (1 - math.exp(-((ph - 0.25) / 0.06) ** 2) - math.exp(-((ph - 0.55) / 0.06) ** 2)) * 14 * tap
    sx, sy = 250, XB_RAIL - 150                 # behind the headboard, left of where the face rises
    ex2, ey2 = 300, XB_RAIL - 6                  # the elbow hooked over the rail
    tx = ex2 + (ex - ex2) * r; ty = ey2 + (ey - 48 - lift - ey2) * r
    jit = 1.6 * math.sin(t * 11) * r
    mx, my = ex2, ey2
    grey = (96, 100, 106, 255); dk = (28, 30, 34, 255)
    wx, wy = tx + 6, ty - 118                     # wrist = top of the palm
    shapes(img, lambda d: d.line((sx, sy, mx, my, wx, wy), fill=dk, width=74, joint="curve"), blur=2)
    shapes(img, lambda d: d.line((sx, sy, mx, my, wx, wy), fill=grey, width=60, joint="curve"), blur=1.4)
    shapes(img, lambda d: d.ellipse((mx - 40, my - 34, mx + 40, my + 30), fill=grey), blur=1.4)                 # the elbow on the rail
    shapes(img, lambda d: d.arc((mx - 30, my - 20, mx + 30, my + 20), 30, 150, fill=dk, width=4), alpha=0.7, blur=1)
    # the hand, palm-down over your brow: a long grey palm, two fingers curled under it, the thumb out to the side, and two long
    # fingers (index + middle) reaching down onto your closed lids - drawn dark outline first, then grey, then nails
    palm = [(tx - 58, ty - 120), (tx + 66, ty - 114), (tx + 62, ty - 30), (tx - 52, ty - 34)]
    shapes(img, lambda d: d.ellipse((tx - 66, ty - 128, tx + 74, ty - 22), fill=dk), blur=2.5)
    shapes(img, lambda d: d.ellipse((tx - 60, ty - 122, tx + 68, ty - 28), fill=grey), blur=2.5)     # soft, rounded = flesh, not metal
    shapes(img, lambda d: d.ellipse((tx - 30, ty - 104, tx + 40, ty - 60), fill=(112, 116, 122, 255)), alpha=0.6, blur=10)   # bulb light on the back of the hand
    shapes(img, lambda d: d.line((tx + 60, ty - 90, tx + 120, ty - 60, tx + 128, ty - 20), fill=dk, width=30, joint="curve"), blur=1.4)    # thumb
    shapes(img, lambda d: d.line((tx + 60, ty - 90, tx + 120, ty - 60, tx + 128, ty - 20), fill=grey, width=22, joint="curve"), blur=1)
    shapes(img, lambda d: [d.ellipse((tx - 8 + 30 * k, ty - 46, tx + 24 + 30 * k, ty - 14), fill=(84, 88, 94, 255)) for k in range(2)], blur=1)   # curled knuckles
    shapes(img, lambda d: [d.arc((tx - 50 + 24 * k, ty - 80, tx - 26 + 24 * k, ty - 66), 200, 340, fill=dk, width=3) for k in range(4)], alpha=0.6, blur=0.8)
    for (fx, fy, bx) in ((-46 + jit, 46, -34), (44 + jit, 48, 30)):
        pts = (tx + bx, ty - 36, tx + fx - 4 * (bx < 0), ty + fy - 30, tx + fx, ty + fy)
        shapes(img, lambda d, pts=pts: d.line(pts, fill=dk, width=32, joint="curve"), blur=1.4)
        shapes(img, lambda d, pts=pts: d.line(pts, fill=grey, width=24, joint="curve"), blur=1)
        shapes(img, lambda d, pts=pts: d.arc((pts[2] - 12, pts[3] - 6, pts[2] + 12, pts[3] + 6), 200, 340, fill=dk, width=3), blur=0.6)  # a crease
        shapes(img, lambda d, fx=fx, fy=fy: d.ellipse((tx + fx - 11, ty + fy - 12, tx + fx + 11, ty + fy + 6), fill=(122, 116, 122, 255)), blur=0.6)  # nail
    for q in (0.75,):                             # one crease = a wrist, not robot segments
        kx = sx + (mx - sx) * q * 1.6 if q < 0.6 else mx + (wx - mx) * (q - 0.6) * 2.5
        ky = sy + (my - sy) * q * 1.6 if q < 0.6 else my + (wy - my) * (q - 0.6) * 2.5
        shapes(img, lambda d, kx=kx, ky=ky: d.arc((kx - 16, ky - 6, kx + 16, ky + 6), 200, 340, fill=dk, width=3), blur=0.8)
    add_layer(img, lambda d: d.line((sx, sy, mx, my), fill=(255, 150, 110), width=6), 0.20 * warm, blur=3)   # bulb light along its top

def _xb_face(img, P, t, warm):
    """A grey face rising behind the headboard rail, peeking over it: only the top half shows above the bulbs (the rail hides the
    rest), lit from below by them, eyes wide open, pupils down on you. Too long a skull, no hair parting = not a person."""
    f = eio_(P.get("face", 0.0))
    if f < 0.02: return
    cx = 470; ey = XB_RAIL + 60 - 130 * f          # eye line (ends ~70 px above the rail)
    grey = (104, 106, 112, 255); dk = (20, 20, 24, 255)
    shapes(img, lambda d: d.ellipse((cx - 84, ey - 190, cx + 84, ey + 120), fill=grey), blur=1.6)
    shapes(img, lambda d: d.ellipse((cx - 70, ey - 40, cx + 70, ey + 40), fill=(70, 72, 80, 255)), alpha=0.7, blur=8)   # sunken sockets
    shapes(img, lambda d: [d.line((cx - 70 + 14 * k, ey - 170 + 6 * abs(k - 5), cx - 80 + 16 * k, ey - 40 + 10 * abs(k - 5)), fill=(30, 28, 30, 255), width=4) for k in range(11)], alpha=0.8, blur=1.2)   # lank strands
    shapes(img, lambda d: [d.ellipse((cx + dx - 22, ey - 16, cx + dx + 22, ey + 16), fill=(226, 226, 220, 255)) for dx in (-38, 38)], blur=0.6)
    shapes(img, lambda d: [d.ellipse((cx + dx - 6, ey + 2, cx + dx + 6, ey + 14), fill=dk) for dx in (-38, 38)], blur=0.4)
    shapes(img, lambda d: [d.arc((cx + dx - 26, ey - 28, cx + dx + 26, ey + 4), 200, 340, fill=dk, width=4) for dx in (-38, 38)], blur=0.8)
    glow(img, cx, ey + 40, 120, (255, 170, 110), 0.24 * warm)
    add_layer(img, lambda d: d.arc((cx - 84, ey - 190, cx + 84, ey + 120), 20, 160, fill=(255, 160, 110), width=8), 0.4 * warm, blur=3)

def sc_xmasbed(P, t):
    img = _xb_static().copy()
    lv = P.get("lamp", 1.0)
    particles(img, t, "snow", 18, (76, 126, 244, 324), seed=711, col=(180, 190, 230), s=0.35)
    _xb_face(img, P, t, 1.0)                     # behind the rail + bulbs
    if P.get("face", 0) >= 0.02:                 # the rail + spindles again, in front of it
        shapes(img, lambda d: (d.rectangle((0, XB_RAIL - 26, CW, XB_RAIL + 22), fill=(52, 34, 24, 255)),
                               d.rectangle((362, XB_RAIL + 20, 600, 600), fill=(14, 10, 10, 255)),
                               [d.rectangle((x, XB_RAIL + 20, x + 26, 640), fill=(44, 28, 20, 255)) for x in range(30, CW, 110)]), blur=2)
    warm = _xb_lights(img, t, lv, P.get("drop", 0.0))
    particles(img, t, "dust", 26, (60, 480, 860, 900), seed=712, col=(255, 200, 150), s=0.22)
    _xb_mom(img, P, t, lv, warm)
    yb = _xb_me(img, P, t, lv, warm)
    _xb_mtap(img, P, t, yb, warm)
    _xb_reach(img, P, t, yb, warm)
    # foreground: the near quilt fold, big and soft at the lens
    shapes(img, lambda d: d.ellipse((-200, 1360, 1100, 1900), fill=(70, 28, 32, 255)), blur=9)
    fog(img, t, 0.006, col=(150, 120, 110), speed=2)
    if "v" not in _XB_CACHE:
        yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)
        _XB_CACHE["v"] = np.clip(1 - (((xx - 450) / 780) ** 2 + ((yy - 820) / 950) ** 2), 0.25, 1)[..., None]
    img *= _XB_CACHE["v"]
    return img

SCENES["xmasbed"] = sc_xmasbed

# ------------------------------------------------------------------ cousinrow (2026-12-23 22:29 run, Reel 72 "Head Count")
# Christmas Eve, Grandpa's living room, 1:20 AM. Camera on the carpet at the end of a ROW of sleeping bags: four cousins' heads run
# from you (bottom left, big, eyes shut) diagonally up toward the tree (upper right). Between the third cousin and you lies a FIFTH
# bag nobody brought (dark, hood cinched, a few grey strands showing). Grandpa sleeps in his recliner at the back left, BOTH hands
# folded on his belly (the proof). ONE motivated source: the tree's small warm-white lights (a few coloured), from the upper right.
# Params:
#   count (0..5: a long grey arm out from under the tree skirt taps one forehead per whole number, landing at .5: 0.5 = far cousin,
#          1.5, 2.5 = the next two, 3.5 = the extra bag, 4.5 = YOU; sound count_tapN uses the same eased timing), reach (0..1 arm out),
#   tapt (1 = time-based tapping on the current head, 1.1 s cycle, for held shots), gtap (0..1 the ritual: Grandpa's warm hand in a
#   cardigan sleeve comes down from above and taps your forehead), face (0..1 the extra bag's hood turns: a grey face looks at you),
#   whisper (Grandpa's lips move, eyes shut), squeeze (your eyes screw tighter), still (your breathing stops), lamp, drop (0..1 half
#   the tree lights go out).
#   Part 2 (2026-12-25 05:29 run): eyes (0..1 YOUR eyes open, looking up the row), empty (0..1 the fifth bag hangs open, empty),
#   emma (0..1 cousin 3 is grey, eyes open on you), esmile (0..1 her thin smile), mouth (1 = her lips shape your name).
CR_HEADS = [(655, 790, 30), (575, 885, 38), (482, 995, 48), (372, 1125, 60), (225, 1320, 112)]   # x, y, r: far cousin .. YOU
CR_GP = (175, 455)          # Grandpa's face centre (recliner, back left)
CR_TREE = (730, 110, 690)   # tree cx, top y, base y
_CR_CACHE = {}

def _cr_static():
    if "s" in _CR_CACHE: return _CR_CACHE["s"]
    img = canvas((18, 16, 22), (10, 8, 10))
    rng = np.random.default_rng(72)
    cx, ty, by = CR_TREE
    # wall + a dark window at the back with snow, the carpet plane from y ~640
    window(img, 380, 150, 560, 400, 0.0, moon=0.06)
    shapes(img, lambda d: d.rectangle((372, 142, 568, 408), outline=(30, 26, 28, 255), width=10), blur=1.5)
    shapes(img, lambda d: d.polygon([(0, 640), (CW, 600), (CW, CH), (0, CH)], fill=(40, 30, 30, 255)), blur=3)
    shapes(img, lambda d: [d.line((0, 640 + 60 * k + 3 * k * k, CW, 600 + 62 * k + 3 * k * k), fill=(34, 25, 26, 255), width=2) for k in range(18)], alpha=0.5, blur=1.5)
    # the tree (upper right, partly out of frame): tiers of dark needles
    def tree(d):
        for i in range(6):
            y0 = ty + i * (by - ty) / 6.4; y1 = y0 + (by - ty) / 3.6; hw = 60 + 290 * (y1 - ty) / (by - ty)
            pts = [(cx, y0)] + [(cx + hw - 2 * hw * j / 8 + rng.uniform(-10, 10), y1 + (14 if j % 2 == 0 else -6)) for j in range(9)]
            g = 18 + 2 * i; d.polygon(pts, fill=(int(g * 0.45), g, int(g * 0.6), 255))
    shapes(img, tree, blur=1.2)
    shapes(img, lambda d: [d.line((x, y, x + rng.uniform(-14, 14), y + rng.uniform(6, 16)), fill=(20, 40, 26, 255), width=2)
                           for x, y in [(cx + rng.uniform(-300, 300), rng.uniform(ty + 60, by)) for _ in range(1600)]
                           if abs(x - cx) < 60 + 290 * (y - ty) / (by - ty)], alpha=0.8, blur=0.6)
    # tree skirt + presents (a dark gap in the middle: where the arm comes out)
    shapes(img, lambda d: d.ellipse((cx - 300, by - 20, cx + 300, by + 70), fill=(70, 18, 22, 255)), blur=2)
    gift_pile(img, [(470, 640, 600, 720), (600, 660, 660, 720), (800, 630, 900, 720), (740, 680, 820, 730)], lit=0.9)
    shapes(img, lambda d: d.ellipse((660, 668, 744, 724), fill=(6, 5, 6, 255)), blur=6)
    # Grandpa's recliner (back left): a big padded silhouette tipped back, footrest out
    def chair(d):
        d.rounded_rectangle((40, 360, 320, 720), 70, fill=(34, 26, 22, 255))
        d.rounded_rectangle((20, 560, 110, 760), 40, fill=(40, 30, 26, 255)); d.rounded_rectangle((260, 560, 350, 760), 40, fill=(40, 30, 26, 255))
        d.polygon([(110, 700), (330, 690), (380, 770), (150, 790)], fill=(38, 28, 24, 255))
    shapes(img, chair, blur=2)
    # tree-light pool on the carpet
    glow(img, cx - 60, by + 120, 320, (255, 190, 130), 0.16, sy=0.35)
    glow(img, cx, 420, 360, (255, 170, 110), 0.10)
    # light positions on the tree (stored)
    lights = []
    for k in range(64):
        u = k / 64; y = ty + 40 + u * (by - ty - 60); hw = (60 + 290 * (y - ty) / (by - ty)) * 0.85
        x = cx + hw * math.sin(k * 2.3)
        col = (255, 226, 170) if k % 5 else [(255, 80, 60), (90, 200, 120), (90, 140, 255)][(k // 5) % 3]
        lights.append((x, y, col))
    _CR_CACHE["s"] = (img, lights)
    return _CR_CACHE["s"]

def _cr_lights(img, t, lv, drop, lights):
    tot = 0.0
    for k, (x, y, c) in enumerate(lights):
        f = (0.78 + 0.22 * math.sin(t * (0.9 + 0.07 * (k % 9)) + k * 2.1)) * lv
        if k % 2 and drop > 0: f *= 1 - eio_(drop)                 # half the string dies on the reveal
        tot += f
        glow(img, x, y, 4, c, 1.5 * f); glow(img, x, y, 22, c, 0.10 * f)
    glow(img, CR_TREE[0], 400, 300, (255, 190, 130), 0.08 * lv)
    return tot / len(lights)

def _cr_closed_eye(d, x, y, w, tight, col, wd=3):
    d.arc((x - w, y - 6 - 3 * tight, x + w, y + 8), 20, 160, fill=col, width=wd)

def _cr_bags(img, P, t, warm, still):
    """The row: each cousin = a sleeping bag (diagonal, feet to the lower right) + a small head on a pillow, eyes shut, breathing."""
    cols = [(60, 80, 130), (120, 50, 50), (54, 96, 70), (34, 34, 38), (150, 70, 52)]
    for i, (hx, hy, r) in enumerate(CR_HEADS[:4]):
        br = math.sin(t * 2 * math.pi / (3.6 + 0.4 * i) + i) * (1 - still * (i == 3))
        c = cols[i]
        body = [(hx - 1.3 * r, hy + 0.6 * r), (hx + 1.6 * r, hy + 0.1 * r), (hx + 5.2 * r, hy + 2.6 * r), (hx + 2.4 * r, hy + 3.6 * r + 2 * br)]
        shapes(img, lambda d, body=body, c=c: d.polygon(body, fill=c + (255,)), blur=2.5)
        shapes(img, lambda d, body=body: d.line([body[0], body[3]], fill=(20, 16, 18, 255), width=max(2, int(r * 0.12))), alpha=0.6, blur=1.5)
        add_layer(img, lambda d, body=body: d.line([body[1], body[2]], fill=(255, 190, 130), width=max(2, int(r * 0.14))), 0.30 * warm, blur=2)
        shapes(img, lambda d, hx=hx, hy=hy, r=r: d.ellipse((hx - 1.5 * r, hy - 0.5 * r, hx + 0.6 * r, hy + 0.9 * r), fill=(130, 124, 132, 255)), blur=2)   # pillow
        if i == 2 and P.get("emma", 0.0) > 0.02:
            _cr_emma(img, P, t, warm, hx, hy, r, c)
        elif i < 3:
            skin = (168, 132, 112, 255); hair = [(60, 40, 28, 255), (120, 80, 40, 255), (40, 28, 22, 255)][i]
            shapes(img, lambda d, hx=hx, hy=hy, r=r, hair=hair: d.ellipse((hx - 1.1 * r, hy - 1.05 * r, hx + 1.0 * r, hy + 0.6 * r), fill=hair), blur=1.5)
            shapes(img, lambda d, hx=hx, hy=hy, r=r, skin=skin: d.ellipse((hx - 0.85 * r, hy - 0.8 * r, hx + 0.8 * r, hy + 0.85 * r), fill=skin), blur=1.2)
            shapes(img, lambda d, hx=hx, hy=hy, r=r, hair=hair: d.chord((hx - 0.95 * r, hy - 1.0 * r, hx + 0.9 * r, hy - 0.05 * r), 180, 360, fill=hair), blur=1.2)
            shapes(img, lambda d, hx=hx, hy=hy, r=r: (_cr_closed_eye(d, hx - 0.32 * r, hy + 0.08 * r, 0.2 * r, 0, (70, 40, 34, 255), 2),
                                                      _cr_closed_eye(d, hx + 0.3 * r, hy + 0.08 * r, 0.2 * r, 0, (70, 40, 34, 255), 2)), blur=0.6)
            add_layer(img, lambda d, hx=hx, hy=hy, r=r: d.arc((hx - 0.85 * r, hy - 0.8 * r, hx + 0.8 * r, hy + 0.85 * r), 280, 40, fill=(255, 190, 130), width=max(2, int(r * 0.12))), 0.45 * warm, blur=2)
            # the bag's top pulled to the chin
            shapes(img, lambda d, hx=hx, hy=hy, r=r, c=c: d.chord((hx - 1.3 * r, hy + 0.45 * r, hx + 1.7 * r, hy + 1.4 * r), 180, 360, fill=tuple(int(v * 1.15) for v in c) + (255,)), blur=1.5)
        else:
            if P.get("empty", 0.0) > 0.02:
                _cr_empty(img, P, t, warm, hx, hy, r, c)
            else:
                _cr_extra(img, P, t, warm, hx, hy, r, c)

def _cr_emma(img, P, t, warm, hx, hy, r, c):
    """Part 2 (2026-12-25 05:29 run): cousin Emma (row slot 3) has rolled over to face you. emma (0..1): her skin drains to grey, the
    face stretches longer, dark sockets come up and the eyes open wide with pin pupils, down-left on you; esmile (0..1) a thin wide
    smile; mouth (1 = lips shape your name on a 0.34 s syllable clock). Drawn at up to 1.3 r so it reads at phone size.
    Still round 1 lessons: centre hair strands read as cage bars; a hair chord over a round face clipped it into a grey box."""
    e = eio_(min(1.0, P.get("emma", 0.0)))
    R = r * (1.0 + 0.3 * e)
    sk = tuple(int(a + (b - a) * e) for a, b in zip((168, 132, 112), (124, 126, 130))) + (255,)
    hair = (40, 28, 22, 255); dk = (14, 14, 18, 255)
    L = 0.85 + 0.35 * e                                                     # face length (stretches)
    shapes(img, lambda d: d.ellipse((hx - 1.05 * R, hy - 1.1 * R, hx + 1.0 * R, hy + 0.5 * R), fill=hair), blur=1.5)           # hair mass behind
    shapes(img, lambda d: [d.line((hx + sx * R, hy - 0.6 * R, hx + sx * 1.05 * R, hy + (0.5 + 0.5 * e) * R), fill=hair, width=max(3, int(R * 0.14)))
                           for sx in (-0.95, -0.84, 0.82, 0.93)], alpha=0.9, blur=1)                                                  # lank sides
    shapes(img, lambda d: d.ellipse((hx - 0.72 * R, hy - 0.8 * R, hx + 0.7 * R, hy + L * R), fill=sk), blur=1.2)
    shapes(img, lambda d: d.chord((hx - 0.78 * R, hy - 0.95 * R, hx + 0.76 * R, hy - 0.45 * R), 180, 360, fill=hair), blur=1.2)   # thin fringe
    for dx in (-0.3, 0.27):
        ex, ey = hx + dx * R, hy + 0.02 * R
        shapes(img, lambda d, ex=ex, ey=ey: d.ellipse((ex - 0.26 * R, ey - 0.22 * R, ex + 0.26 * R, ey + 0.24 * R), fill=(70, 70, 78, 255)), alpha=0.8 * e, blur=2.5)   # sockets
        shapes(img, lambda d, ex=ex, ey=ey: d.ellipse((ex - 0.19 * R, ey - 0.17 * R * e, ex + 0.19 * R, ey + 0.17 * R * e), fill=(232, 232, 226, 255)), blur=0.5)
        if e > 0.4:
            shapes(img, lambda d, ex=ex, ey=ey: d.ellipse((ex - 0.12 * R, ey + 0.02 * R, ex - 0.03 * R, ey + 0.11 * R), fill=dk), blur=0.3)   # pin pupils down-left
    sm = eio_(P.get("esmile", 0.0)); m = abs(math.sin(t * math.pi / 0.34)) * P.get("mouth", 0.0)
    my = hy + (0.45 + 0.2 * e) * R
    if m > 0.05:
        shapes(img, lambda d: d.ellipse((hx - 0.14 * R, my - 0.03 * R * m, hx + 0.14 * R, my + 0.14 * R * m + 0.03 * R), fill=dk), blur=0.6)
    else:
        w = 0.22 + 0.22 * sm
        shapes(img, lambda d: d.arc((hx - w * R, my - 0.12 * R, hx + w * R, my + (0.06 + 0.16 * sm) * R), 12, 168, fill=dk, width=3), alpha=0.9, blur=0.7)
    add_layer(img, lambda d: d.arc((hx - 1.05 * R, hy - 1.1 * R, hx + 1.0 * R, hy + 0.5 * R), 280, 40, fill=(255, 190, 130), width=max(2, int(R * 0.12))), 0.45 * warm, blur=2)
    shapes(img, lambda d: d.chord((hx - 1.3 * r, hy + (L - 0.25) * R, hx + 1.7 * r, hy + (L + 0.75) * R), 180, 360, fill=tuple(int(v * 1.15) for v in c) + (255,)), blur=1.5)

def _cr_empty(img, P, t, warm, hx, hy, r, c):
    """Part 2: the fifth bag is EMPTY. empty (0..1): the hood falls open into a black mouth, the bag sags flat, the zip hangs open
    down its side (a pale jagged line)."""
    e = eio_(min(1.0, P.get("empty", 0.0)))
    shapes(img, lambda d: d.ellipse((hx - 1.25 * r, hy - (1.05 - 0.35 * e) * r, hx + 1.05 * r, hy + 0.95 * r), fill=tuple(int(v * 1.2) for v in c) + (255,)), blur=1.6)
    shapes(img, lambda d: d.ellipse((hx - (0.35 + 0.45 * e) * r, hy - (0.3 + 0.25 * e) * r, hx + (0.15 + 0.35 * e) * r, hy + (0.2 + 0.25 * e) * r), fill=(4, 4, 6, 255)), blur=2)
    zx = [(hx + 0.9 * r + 0.55 * r * k, hy + 0.35 * r + 0.5 * r * k + (0.08 * r if k % 2 else 0)) for k in range(7)]
    shapes(img, lambda d: d.line(zx, fill=(150, 150, 150, 255), width=3), alpha=0.8 * e, blur=0.6)
    shapes(img, lambda d: d.polygon([(hx + 0.9 * r, hy + 0.35 * r)] + zx[1:] + [(zx[-1][0] - 0.5 * r, zx[-1][1] + 0.3 * r)], fill=(6, 6, 8, 255)), alpha=0.75 * e, blur=2)

def _cr_extra(img, P, t, warm, hx, hy, r, c):
    """The fifth bag: hood cinched shut to a dark puckered hole, a few grey strands poking out; face (0..1) the hood turns toward
    you and opens: a long grey face, eyes wide, looking down-left at you, lit from the tree behind it (rim only)."""
    f = eio_(P.get("face", 0.0))
    shapes(img, lambda d: d.ellipse((hx - 1.25 * r, hy - 1.05 * r, hx + 1.05 * r, hy + 0.95 * r), fill=tuple(int(v * 1.2) for v in c) + (255,)), blur=1.6)
    shapes(img, lambda d: [d.line((hx - 1.1 * r + 0.25 * r * k, hy - 0.9 * r + 0.1 * r * (k % 2), hx - 0.2 * r + 0.1 * r * k, hy - 0.1 * r), fill=(20, 20, 24, 255), width=2) for k in range(6)], alpha=0.7, blur=1)   # cinch folds
    if f < 0.02:
        shapes(img, lambda d: d.ellipse((hx - 0.35 * r, hy - 0.3 * r, hx + 0.15 * r, hy + 0.2 * r), fill=(6, 6, 8, 255)), blur=2)          # the puckered hole
        shapes(img, lambda d: [d.line((hx - 0.15 * r, hy - 0.05 * r, hx - 0.6 * r + 0.18 * r * k, hy - 0.75 * r - 0.08 * r * k), fill=(140, 142, 146, 255), width=2) for k in range(5)], alpha=0.85, blur=0.6)   # grey strands
    else:
        fx, fy = hx - 0.25 * r, hy - 0.05 * r
        w = 0.62 * r * f; hgt = 0.95 * r * f
        grey = (112, 114, 118, 255); dk = (16, 16, 20, 255)
        shapes(img, lambda d: d.ellipse((fx - 0.8 * r, fy - 1.05 * r, fx + 0.8 * r, fy + 1.0 * r), fill=(8, 8, 10, 255)), blur=3)            # hood opened
        shapes(img, lambda d: d.ellipse((fx - w, fy - hgt, fx + w, fy + hgt * 1.1), fill=grey), blur=1.4)
        shapes(img, lambda d: [d.line((fx - w + 0.2 * w * k, fy - hgt, fx - w * 1.1 + 0.22 * w * k, fy + 0.2 * hgt), fill=(40, 40, 44, 255), width=3) for k in range(10)], alpha=0.75, blur=1)   # lank strands
        for dx in (-0.36, 0.30):
            ex, ey = fx + dx * w * 1.4, fy - 0.05 * hgt
            shapes(img, lambda d, ex=ex, ey=ey: d.ellipse((ex - 0.26 * w, ey - 0.2 * w, ex + 0.26 * w, ey + 0.2 * w), fill=(228, 228, 222, 255)), blur=0.5)
            shapes(img, lambda d, ex=ex, ey=ey: d.ellipse((ex - 0.2 * w, ey - 0.02 * w, ex - 0.04 * w, ey + 0.16 * w), fill=dk), blur=0.4)   # pupils down-left = on you
        shapes(img, lambda d: d.arc((fx - 0.4 * w, fy + 0.35 * hgt, fx + 0.4 * w, fy + 0.7 * hgt), 20, 160, fill=dk, width=3), alpha=0.8 * f, blur=0.8)   # a thin smile
        add_layer(img, lambda d: d.arc((fx - w, fy - hgt, fx + w, fy + hgt * 1.1), 280, 60, fill=(255, 180, 120), width=6), 0.5 * warm, blur=2.5)

def _cr_me(img, P, t, warm):
    hx, hy, r = CR_HEADS[4]
    still = P.get("still", 0.0); br = (0.5 + 0.5 * math.sin(t * 2 * math.pi / 3.4)) * (1 - still)
    sq = P.get("squeeze", 0.0); yb = hy - 4 * br
    skin = (176, 138, 118, 255); hair = (64, 40, 28, 255); ec = (70, 40, 34, 255)
    shapes(img, lambda d: d.ellipse((hx - 200, yb - 70, hx + 120, yb + 150), fill=(140, 132, 140, 255)), blur=4)       # pillow
    shapes(img, lambda d: d.ellipse((hx - 130, yb - 140, hx + 124, yb + 70), fill=hair), blur=2.5)
    shapes(img, lambda d: d.ellipse((hx - 104, yb - 110, hx + 104, yb + 116), fill=skin), blur=1.6)
    shapes(img, lambda d: d.chord((hx - 116, yb - 134, hx + 116, yb - 6), 180, 360, fill=hair), blur=1.6)
    op = eio_(P.get("eyes", 0.0))
    if op < 0.05:
        shapes(img, lambda d: (_cr_closed_eye(d, hx - 42, yb + 8, 24, sq, ec, 4), _cr_closed_eye(d, hx + 42, yb + 8, 24, sq, ec, 4)), blur=0.8)
    else:
        # Part 2: your eyes open, wide, pupils up-right toward the row (Emma / the empty bag)
        for ex in (hx - 42, hx + 42):
            shapes(img, lambda d, ex=ex: d.ellipse((ex - 24, yb + 8 - 15 * op, ex + 24, yb + 8 + 13 * op), fill=(226, 222, 214, 255)), blur=0.6)
            shapes(img, lambda d, ex=ex: d.ellipse((ex + 2, yb + 8 - 12 * op, ex + 20, yb + 8 + 6 * op), fill=(40, 26, 20, 255)), blur=0.5)
            shapes(img, lambda d, ex=ex: d.arc((ex - 25, yb + 8 - 16 * op, ex + 25, yb + 8 + 14 * op), 190, 350, fill=ec, width=4), blur=0.6)
    shapes(img, lambda d: (d.arc((hx - 72, yb - 26 - 6 * sq, hx - 14, yb - 4), 200, 340, fill=ec, width=4), d.arc((hx + 14, yb - 26 - 6 * sq, hx + 72, yb - 4), 200, 340, fill=ec, width=4)), alpha=0.8, blur=0.8)
    shapes(img, lambda d: d.line((hx - 16, yb + 70, hx + 16, yb + 70 - 2 * sq), fill=(110, 56, 54, 255), width=5), blur=0.8)
    shapes(img, lambda d: d.ellipse((hx - 8, yb + 28, hx + 8, yb + 44), fill=(150, 108, 92, 255)), alpha=0.6, blur=2)
    add_layer(img, lambda d: d.arc((hx - 104, yb - 110, hx + 104, yb + 116), 280, 30, fill=(255, 190, 130), width=8), 0.5 * warm, blur=4)
    glow(img, hx + 70, yb - 60, 120, (255, 190, 130), 0.12 * warm)
    # your plaid bag pulled up to your chin, running off the bottom right
    shapes(img, lambda d: d.polygon([(hx - 170, yb + 100), (hx + 200, yb + 40), (CW + 40, CH), (hx - 200, CH)], fill=(104, 46, 40, 255)), blur=3)
    shapes(img, lambda d: [d.line((hx - 170 + 70 * k, yb + 100 - 12 * k, hx - 120 + 140 * k, CH), fill=(70, 30, 28, 255), width=6) for k in range(8)], alpha=0.5, blur=2)
    shapes(img, lambda d: [d.line((hx - 190, yb + 180 + 90 * k, CW, yb + 120 + 110 * k), fill=(140, 80, 60, 255), width=4) for k in range(5)], alpha=0.35, blur=2)
    shapes(img, lambda d: d.line((hx - 170, yb + 102, hx + 200, yb + 42), fill=(160, 96, 80, 255), width=8), alpha=0.7, blur=2)
    return yb

def _cr_grandpa(img, P, t, warm):
    hx, hy = CR_GP
    br = 0.5 + 0.5 * math.sin(t * 2 * math.pi / 4.8)
    skin = (150, 118, 102, 255)
    shapes(img, lambda d: d.ellipse((hx - 60, hy - 64, hx + 56, hy + 60), fill=skin), blur=1.5)
    shapes(img, lambda d: d.chord((hx - 62, hy - 70, hx + 58, hy + 4), 180, 360, fill=(170, 170, 172, 255)), blur=1.5)     # white hair
    shapes(img, lambda d: d.arc((hx - 30, hy - 58, hx + 30, hy - 20), 200, 340, fill=(150, 150, 152, 255), width=3), alpha=0.6, blur=1)
    shapes(img, lambda d: (_cr_closed_eye(d, hx - 22, hy - 6, 13, 0, (60, 36, 30, 255)), _cr_closed_eye(d, hx + 20, hy - 6, 13, 0, (60, 36, 30, 255))), blur=0.7)
    shapes(img, lambda d: d.arc((hx - 34, hy + 8, hx + 34, hy + 40), 200, 340, fill=(200, 200, 200, 255), width=6), alpha=0.8, blur=1)   # moustache
    wh = P.get("whisper", 0.0); m = abs(math.sin(t * 9.0)) * wh
    shapes(img, lambda d: d.ellipse((hx - 12, hy + 32 - 2 * m, hx + 12, hy + 38 + 7 * m), fill=(84, 40, 40, 255)), blur=0.8)
    # cardigan body tipped back, belly up, BOTH hands folded on it (the proof)
    shapes(img, lambda d: d.polygon([(hx - 90, hy + 60), (hx + 90, hy + 50 + 3 * br), (hx + 150, 700), (hx - 70, 720)], fill=(70, 60, 48, 255)), blur=2.5)
    shapes(img, lambda d: d.line((hx + 4, hy + 64, hx + 40, 710), fill=(46, 38, 30, 255), width=5), alpha=0.7, blur=1.5)
    gt = eio_(P.get("gtap", 0.0))
    if gt < 0.02:
        bx, by = hx + 30, 600 - 3 * br
        shapes(img, lambda d: (d.ellipse((bx - 58, by - 26, bx + 34, by + 30), fill=(176, 140, 120, 255)), d.ellipse((bx - 30, by - 14, bx + 60, by + 40), fill=(168, 132, 112, 255))), blur=1)
        shapes(img, lambda d: [d.line((bx - 18 + 16 * k, by - 6, bx - 10 + 16 * k, by + 34), fill=(110, 80, 66, 255), width=3) for k in range(4)], alpha=0.7, blur=0.8)
        glow(img, bx, by, 60, (255, 200, 150), 0.14 * warm)
    add_layer(img, lambda d: d.arc((hx - 60, hy - 64, hx + 56, hy + 60), 290, 40, fill=(255, 180, 120), width=6), 0.4 * warm, blur=3)

def _cr_hover(i):
    hx, hy, r = CR_HEADS[max(0, min(4, i))]
    return hx + 0.1 * r, hy - 0.55 * r

def _cr_limb(img, p0, p1, p2, w0, w1, col, dk, n=26, blur=1.4):
    """A soft tapering limb along a quadratic curve p0 -> (p1 control) -> p2: dark outline pass then fill, width w0 -> w1."""
    pts = []
    for i in range(n + 1):
        u = i / n; a = (1 - u) ** 2; b = 2 * u * (1 - u); c = u * u
        pts.append((a * p0[0] + b * p1[0] + c * p2[0], a * p0[1] + b * p1[1] + c * p2[1], w0 + (w1 - w0) * u))
    def draw(d, col, extra):
        for (x0, y0, wa), (x1, y1, wb) in zip(pts, pts[1:]):
            wv = (wa + wb) / 2 + extra
            d.line((x0, y0, x1, y1), fill=col, width=int(wv)); d.ellipse((x1 - wv / 2, y1 - wv / 2, x1 + wv / 2, y1 + wv / 2), fill=col)
    shapes(img, lambda d: draw(d, dk, 10), blur=blur + 0.6)
    shapes(img, lambda d: draw(d, col, 0), blur=blur)
    return pts

def _cr_arm(img, P, t, warm):
    """The grey arm: out of the dark gap under the tree skirt, far too long, elbow lifted; one long finger taps one forehead per count."""
    rc = eio_(P.get("reach", 0.0))
    if rc < 0.02: return
    c = P.get("count", 0.0); j = int(min(4, max(0, math.floor(c)))); u = min(1.0, max(0.0, c - j)) if c < 5 else 1.0
    tx, ty = _cr_hover(j)
    if u < 0.35:
        px, py = _cr_hover(j - 1) if j > 0 else (700, 700)
        e = eio_(u / 0.35); tx, ty = px + (tx - px) * e, py + (ty - py) * e - 40 * math.sin(math.pi * e)
    r = CR_HEADS[j][2]
    dip = math.exp(-((u - 0.5) / 0.07) ** 2) * (0.25 * r + 6)
    if P.get("tapt", 0) > 0:
        ph = (t % 1.1) / 1.1; dip = max(dip, math.exp(-((ph - 0.3) / 0.06) ** 2) * (0.25 * r + 6))
    ty += dip - 28
    sx, sy = 700, 700
    tx, ty = sx + (tx - sx) * rc, sy + (ty - sy) * rc
    mx, my = (sx + tx) / 2 + 90, min(sy, ty) - 90 * rc          # control point: the arm arcs up and over the row
    jit = 1.5 * math.sin(t * 10)
    grey = (98, 100, 106, 255); dk = (26, 28, 32, 255)
    sc = 0.55 + 0.45 * (ty - 700) / 650                         # nearer = bigger
    w = int(34 * sc + 10)
    sc *= 1.45                                                  # hand big enough to read as a hand at phone size
    wx, wy = tx + 10 * sc, ty - 70 * sc
    lp = _cr_limb(img, (sx, sy), (mx, my), (wx, wy), 30, w * 1.35, grey, dk)
    xm, ym, _ = lp[len(lp) // 2]
    shapes(img, lambda d: [d.arc((xm - 16 + 9 * k, ym - 8 + 5 * k, xm + 14 + 9 * k, ym + 6 + 5 * k), 200, 340, fill=dk, width=2) for k in range(2)], alpha=0.6, blur=0.8)   # a joint crease
    shapes(img, lambda d: d.ellipse((wx - 40 * sc, wy - 36 * sc, wx + 44 * sc, wy + 30 * sc), fill=dk), blur=2)
    shapes(img, lambda d: d.ellipse((wx - 34 * sc, wy - 30 * sc, wx + 38 * sc, wy + 24 * sc), fill=grey), blur=2)        # back of the hand
    shapes(img, lambda d: [d.ellipse((wx - 30 * sc + 18 * sc * k, wy + 6 * sc, wx - 12 * sc + 18 * sc * k, wy + 28 * sc), fill=(82, 84, 90, 255)) for k in range(3)], blur=1)  # curled fingers
    pts = (wx - 4 * sc, wy + 10 * sc, tx - 8 * sc + jit, ty - 20 * sc, tx + jit, ty + 6)
    shapes(img, lambda d: d.line(pts, fill=dk, width=int(18 * sc + 6), joint="curve"), blur=1.2)
    shapes(img, lambda d: d.line(pts, fill=grey, width=int(12 * sc + 4), joint="curve"), blur=0.9)                      # the one long finger
    shapes(img, lambda d: d.ellipse((tx + jit - 7 * sc - 2, ty - 4, tx + jit + 7 * sc + 2, ty + 10), fill=(126, 120, 124, 255)), blur=0.6)   # nail
    add_layer(img, lambda d: d.line([(x, y - 0.4 * ww) for x, y, ww in lp[:18]], fill=(255, 170, 120), width=4), 0.22 * warm, blur=3)   # tree light along its top

def _cr_gtap(img, P, t, yb, warm):
    """The ritual: Grandpa's warm hand, cardigan sleeve, down from the top of frame; one fingertip taps your forehead."""
    g = eio_(P.get("gtap", 0.0))
    if g < 0.02: return
    hx, hy, r = CR_HEADS[4]
    ph = (t % 1.1) / 1.1; dip = math.exp(-((ph - 0.3) / 0.06) ** 2) * 14 * (g > 0.98)
    tx, ty = hx + 10, yb - 70 + dip
    sx, sy = CW + 60, yb - 330                    # from the right edge, close: Grandpa kneeling just out of frame
    tx, ty = sx + (tx - sx) * g, sy + (ty - sy) * g
    _cr_limb(img, (sx, sy), ((sx + tx) / 2 + 40, sy - 30), (tx + 60, ty - 80), 120, 80, (92, 78, 60, 255), (40, 32, 26, 255), blur=3)   # cardigan sleeve
    shapes(img, lambda d: [d.line((tx + 30 + 8 * k, ty - 120, tx + 70 + 8 * k, ty - 96), fill=(60, 50, 40, 255), width=4) for k in range(3)], alpha=0.6, blur=1)  # ribbed cuff
    shapes(img, lambda d: (d.ellipse((tx - 4, ty - 120, tx + 120, ty - 20), fill=(178, 142, 122, 255)),
                           [d.line((tx + 40 + 22 * k, ty - 40, tx + 46 + 22 * k, ty - 6), fill=(166, 130, 112, 255), width=20) for k in range(3)],
                           d.line((tx + 30, ty - 50, tx + 2, ty + 2), fill=(178, 142, 122, 255), width=24)), blur=1)
    shapes(img, lambda d: d.ellipse((tx - 6, ty - 8, tx + 12, ty + 6), fill=(200, 170, 150, 255)), alpha=0.7, blur=0.6)
    glow(img, tx + 40, ty - 50, 60, (255, 200, 150), 0.14 * warm)

def sc_cousinrow(P, t):
    base, lights = _cr_static()
    img = base.copy()
    lv = P.get("lamp", 1.0)
    particles(img, t, "snow", 16, (386, 156, 554, 394), seed=721, col=(180, 190, 230), s=0.35)
    warm = _cr_lights(img, t, lv, P.get("drop", 0.0), lights)
    particles(img, t, "dust", 30, (300, 200, 900, 900), seed=722, col=(255, 210, 160), s=0.22)
    _cr_grandpa(img, P, t, warm)
    _cr_bags(img, P, t, warm, P.get("still", 0.0))
    yb = _cr_me(img, P, t, warm)
    _cr_arm(img, P, t, warm)
    _cr_gtap(img, P, t, yb, warm)
    shapes(img, lambda d: d.ellipse((-260, 1420, 520, 1900), fill=(60, 26, 24, 255)), blur=10)      # FG: a bag fold at the lens
    fog(img, t, 0.006, col=(150, 120, 110), speed=2)
    if "v" not in _CR_CACHE:
        yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)
        _CR_CACHE["v"] = np.clip(1 - (((xx - 520) / 760) ** 2 + ((yy - 860) / 980) ** 2), 0.25, 1)[..., None]
    img *= _CR_CACHE["v"]
    return img

SCENES["cousinrow"] = sc_cousinrow

# ------------------------------------------------------------------ sledpath (2026-12-23 23:29 run, Reel 73 "Still On?")
# POV from a wooden toboggan being pulled home through the woods at night. Your legs + snow boots run up from the bottom edge to the
# sled's curled front, where a small oil lantern hangs (the ONE motivated source: warm, low, from in front of you). The tow rope runs
# from the curl up to Dad's waist; Dad walks away from us down the snowy path, his back to camera, carrying your sleeping little
# sister piggyback: her head on his shoulder, her legs at his hips, and BOTH his red mittens hooked under her knees (the proof).
# Pines close in on both sides; far down the path one warm window (home). Something behind you reaches along the sled.
# Params: mtap (0..1 the ritual: Dad's sleeve + red mitten from the top right tapping your right boot twice per 1.2 s cycle; hides the
#   far Dad), reach (0..1 a long grey arm from the bottom-left edge, behind you, along the sled to your left boot), tap (1 = it taps
#   twice per 1.2 s cycle, shot-local: taps at SL_TAP inside each cycle; sound boot_tapt uses the same clock), grab (0..1 a grey hand
#   curls over the left rail by your hip), face (0..1 half a grey face slides in at the left edge, one eye on your boots), whisper (Dad's
#   head turns a little toward us), stop (Dad stops walking), still (your breathing stops: no FG bob), lamp.
#   Part 2 (2026-12-24 23:29): seyes (0..1 the sister's eyes open, pupils down-left = past you, behind the sled), smile (her small
#   smile, needs seyes), wave (0..1 her arm rises over Dad's shoulder and waves on a 0.7 s cycle, white mitten).
#   Part 3 WAVE BACK (2026-12-25 09:29): mwave (0..1 your right blue mitten leaves the rail and waves, 0.9 s cycle), fsmile (0..1 the
#   grey face's mouth curls into a too-wide smile), hug (0..1 two grey arms come from behind you, round your waist, fingers laced).
#   Part 4 TELL DAD (2026-12-25 12:29): dturn (0..1 Dad finally turns round over his shoulder: lantern-lit face, eyes wide and looking
#   UP over you, mouth falling open, breath fog), rise (0..1 the grey face slides up from your left hip to above your head).
#   Part 5 PUSH HER OFF (2026-12-25 19:29): push (0..1 both your blue mittens leave the rails and shove out to the left, sleeves from
#   the bottom edge), grip (0..1 two grey hands come up from BEHIND the sled, below the bottom edge, and curl over both rails by your
#   hips; knuckles flex on a 0.9 s cycle and the snow sprays up at both bottom corners = something dragged behind), peek (0..1 the top
#   of a grey face rises over the bottom-right corner behind the right rail: brow + two pinprick eyes on you).
#   Part 7 KEEP QUIET (2026-12-26 08:29): mimic (0..1 the risen grey face turns into YOURS: skin warms to pink, a cheek flush, your blue
#   knit hat + pompom fade on, the black eye becomes a white eye with a brown iris).
#   Part 8 RUN TO HER (2026-12-26 15:29): the off=1 view now draws the porch (porch/gma/gwave) behind the sled; door (0..1 Grandma's
#   front door opens on warm hall light), plight (1..0 windows, porch bulb and door spill go dark), nodad (Dad + tow rope gone =
#   he went inside), rmimic (0..1 the rider's turned grey face becomes YOURS: skin, pink cheek, blue hat + pompom, white eyes).
SL_TAP = (0.30, 0.62)       # seconds inside each 1.2 s cycle
SL_STEP = 0.55              # Dad's footfall period (global t); sound amb "snowpath" crunches on the same grid
SL_VP = (470, 560)
_SL_CACHE = {}

def _sl_taps(tl):
    ph = tl % 1.2; v = 0.0
    for c in SL_TAP:
        dt = ph - c
        if -0.08 < dt < 0: v = max(v, -0.3 * (dt + 0.08) / 0.08)
        elif 0 <= dt < 0.22: v = max(v, math.exp(-(dt / 0.06) ** 2))
    return v

def _sl_static():
    if "s" in _SL_CACHE: return _SL_CACHE
    img = canvas((6, 8, 20), (30, 36, 58))
    rng = np.random.default_rng(731)
    for _ in range(50): glow(img, rng.uniform(0, CW), rng.uniform(0, 420), rng.uniform(0.6, 1.3), (200, 210, 255), rng.uniform(0.2, 0.55))
    vx, vy = SL_VP
    def ground(d):
        d.polygon([(0, vy + 10), (CW, vy + 10), (CW, CH), (0, CH)], fill=(44, 52, 78, 255))                  # snow under starlight
        d.polygon([(vx - 18, vy), (vx + 18, vy), (CW + 200, CH), (-200, CH)], fill=(56, 64, 92, 255))        # the trodden path
        for k in range(14):                                                                                   # sled-runner + boot ruts
            u = (k + 1) / 15; y = vy + (CH - vy) * u ** 1.6
            d.line((vx - 5 - 300 * u ** 1.6, y, vx - 4 - 290 * u ** 1.6, y + 8), fill=(40, 46, 70, 255), width=2)
    shapes(img, ground, blur=2.0)
    def trees(d, far):
        for side in (-1, 1):
            for k in range(9):
                u = (k + rng.uniform(0.0, 0.6)) / 9
                if (u < 0.45) != far: continue
                x = vx + side * (90 + 520 * u ** 1.3) + rng.uniform(-30, 30); yb = vy + 20 + 620 * u ** 1.6
                h = 260 + 1100 * u ** 1.2; w = 34 + 150 * u
                d.line((x, yb, x, yb - h * 0.25), fill=(8, 7, 10, 255), width=int(4 + 16 * u))
                for tier in range(7):
                    ty = yb - h * (0.12 + 0.125 * tier) + rng.uniform(-8, 8); ww = w * (1 - tier / 8) * rng.uniform(0.8, 1.15)
                    d.polygon([(x, ty - h * 0.16), (x - ww, ty + h * 0.035), (x - ww * 0.4, ty + h * 0.01), (x + ww * 0.3, ty + h * 0.03), (x + ww, ty + h * 0.02)], fill=(7, 9, 13, 255))
    shapes(img, lambda d: trees(d, True), blur=2.6)
    shapes(img, lambda d: trees(d, False), blur=1.2)
    glow(img, vx + 6, vy - 6, 4, (255, 190, 110), 0.9); glow(img, vx + 6, vy - 6, 22, (255, 160, 80), 0.18)  # home, far away
    _SL_CACHE["s"] = img
    yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)
    _SL_CACHE["v"] = np.clip(1 - (((xx - 460) / 780) ** 2 + ((yy - 900) / 1050) ** 2), 0.22, 1)[..., None]
    return _SL_CACHE

def _sl_dad(img, P, t, lamp):
    """Dad from behind, walking away, sister piggyback; both red mittens under her knees."""
    stop = P.get("stop", 0.0); ph = (t % SL_STEP) / SL_STEP
    bob = 0.0 if stop > 0.5 else -7 * abs(math.sin(math.pi * ph)); sway = 0.0 if stop > 0.5 else 5 * math.sin(math.pi * t / SL_STEP)
    cx, fy = 470 + sway, 930; wh = eio_(P.get("whisper", 0.0))
    step = 0.0 if stop > 0.5 else math.sin(math.pi * t / SL_STEP)
    coat, coat_d = (34, 52, 44, 255), (18, 26, 24, 255)
    def body(d):
        for s, k in ((-1, step), (1, -step)):                                                              # legs, alternating
            lx = cx + s * 34; lift = 14 * max(0, k)
            d.rounded_rectangle((lx - 30, 760 + bob, lx + 30, fy - lift), 18, fill=(20, 20, 28, 255))
            d.rounded_rectangle((lx - 36, fy - 34 - lift, lx + 36, fy - lift + 6), 14, fill=(30, 24, 20, 255))
        d.rounded_rectangle((cx - 112, 470 + bob, cx + 112, 790 + bob), 60, fill=coat)                      # parka
        d.line((cx - 112, 760 + bob, cx + 112, 760 + bob), fill=coat_d, width=10)
        d.ellipse((cx - 56, 352 + bob, cx + 56, 470 + bob), fill=(30, 28, 32, 255))                          # back of his head / hood
        d.chord((cx - 60, 340 + bob, cx + 60, 440 + bob), 180, 360, fill=(120, 40, 34, 255))                # dark red beanie
        if wh > 0.02:                                                                                       # turning: a sliver of cheek + ear
            d.chord((cx - 60, 380 + bob, cx - 20 + 10 * wh, 470 + bob), 90, 270, fill=(150, 112, 92, 255))
        # sister: puffy pink jacket on his back, head with a white pompom hat on his left shoulder, face sideways, eyes shut
        d.rounded_rectangle((cx - 86, 450 + bob, cx + 70, 700 + bob), 56, fill=(170, 80, 110, 255))
        sx, sy = cx - 70, 430 + bob
        d.ellipse((sx - 48, sy - 44, sx + 48, sy + 48), fill=(186, 140, 118, 255))
        d.chord((sx - 52, sy - 70, sx + 52, sy + 8), 180, 360, fill=(226, 226, 232, 255))
        d.ellipse((sx - 18, sy - 90, sx + 18, sy - 56), fill=(236, 236, 240, 255))
        se = eio_(P.get("seyes", 0.0))
        if se < 0.05:
            d.arc((sx - 30, sy + 4, sx - 8, sy + 16), 0, 180, fill=(60, 40, 36, 255), width=3)               # shut eye
        else:                                                                                               # Part 2: her eyes open, looking past you
            for ex in (sx - 26, sx + 6):
                eh = 3 + 9 * se
                d.ellipse((ex - 11, sy + 8 - eh, ex + 11, sy + 8 + eh), fill=(236, 230, 220, 255))
                d.ellipse((ex - 8, sy + 8 - eh * 0.4, ex + 2, sy + 8 + eh * 0.9), fill=(20, 16, 18, 255))     # pupils down-left: behind the sled
            if P.get("smile", 0.0) > 0.02:
                d.arc((sx - 26, sy + 18, sx + 6, sy + 36), 10, 170, fill=(90, 40, 40, 255), width=4)
        wv = eio_(P.get("wave", 0.0))
        if wv > 0.02:                                                                                       # her little arm up over Dad's shoulder, waving
            sw_ = 0.5 + 0.5 * math.sin(t * 2 * math.pi / 0.7)
            hx, hy = sx - 60 - 40 * wv - 26 * sw_, sy - 10 - 70 * wv
            d.line((sx - 30, sy + 60, hx, hy), fill=(170, 80, 110, 255), width=30)
            d.ellipse((hx - 24, hy - 26, hx + 24, hy + 22), fill=(236, 236, 240, 255))                        # white mitten
        # her legs at his hips (pink snow pants) and her small boots
        for s in (-1, 1):
            kx = cx + s * 128
            d.rounded_rectangle((kx - 44, 620 + bob, kx + 44, 700 + bob), 30, fill=(150, 66, 96, 255))
            d.rounded_rectangle((kx + s * 20 - 26, 680 + bob, kx + s * 20 + 26, 760 + bob), 16, fill=(70, 50, 120, 255))
        # his arms hooked under her knees: sleeves + BOTH red mittens (proof)
        for s in (-1, 1):
            d.line((cx + s * 100, 520 + bob, cx + s * 120, 690 + bob), fill=coat, width=50)
            d.rounded_rectangle((cx + s * 118 - 34, 672 + bob, cx + s * 118 + 34, 724 + bob), 20, fill=(210, 44, 40, 255))
        d.line((cx - 20, 776 + bob, cx + 20, 776 + bob), fill=(60, 50, 40, 255), width=8)                    # rope knot at his belt
        dt_ = eio_(P.get("dturn", 0.0))
        if dt_ > 0.02:                                                                                      # Part 4: Dad turns round over his right shoulder
            hx = cx + 40 * dt_; hy = 410 + bob
            d.ellipse((hx - 58, hy - 58, hx + 58, hy + 62), fill=(150, 112, 92, 255))                        # his face, lantern-lit from below
            d.chord((hx - 62, hy - 70, hx + 62, hy + 10), 180, 360, fill=(120, 40, 34, 255))                  # beanie
            d.rectangle((hx - 62, hy - 34, hx + 62, hy - 22), fill=(96, 30, 26, 255))                        # beanie cuff
            ew = 6 + 8 * dt_
            for ex in (hx - 24, hx + 22):                                                                   # wide eyes, looking UP over you
                d.ellipse((ex - 14, hy - 2 - ew, ex + 14, hy - 2 + ew), fill=(236, 230, 220, 255))
                d.ellipse((ex - 6, hy - 2 - ew, ex + 6, hy - 2 - ew + 10), fill=(20, 16, 18, 255))
            d.line((hx - 36, hy - 24 - 4 * dt_, hx - 12, hy - 28 - 6 * dt_), fill=(60, 40, 30, 255), width=5)  # brows up
            d.line((hx + 10, hy - 28 - 6 * dt_, hx + 34, hy - 24 - 4 * dt_), fill=(60, 40, 30, 255), width=5)
            d.ellipse((hx - 12, hy + 26, hx + 12, hy + 30 + 18 * dt_), fill=(50, 26, 26, 255))               # mouth falls open
            d.chord((hx - 60, hy + 30, hx + 60, hy + 70), 0, 180, fill=(70, 50, 40, 255))                    # stubble jaw shadow
    shapes(img, body, blur=1.6)
    if P.get("dturn", 0.0) > 0.5:                                                                           # his breath fogs in the cold
        add_layer(img, lambda d: d.ellipse((cx + 10, 420 + bob, cx + 110, 480 + bob), fill=(220, 225, 235)), 0.10 * (0.5 + 0.5 * math.sin(t * 2 * math.pi / 1.8)), blur=14)
    add_layer(img, lambda d: [d.line((cx + s * 120, 700 + bob, cx + s * 120, 724 + bob), fill=(255, 120, 90), width=10) for s in (-1, 1)], 0.25 * lamp, blur=5)
    add_layer(img, lambda d: d.rectangle((cx - 110, 780 + bob, cx + 110, fy), fill=(255, 150, 80)), 0.05 * lamp, blur=18)   # lantern on his legs
    return cx, 776 + bob

def _sl_me(img, P, t, lamp):
    st = P.get("still", 0.0); br = 4 * math.sin(t * 2 * math.pi / 2.6) * (1 - st)
    def sled(d):
        wood, wood_d = (120, 78, 44, 255), (58, 36, 22, 255)
        d.polygon([(40, CH), (330, 1150), (570, 1150), (860, CH)], fill=(96, 62, 36, 255))                   # deck
        for k in range(5): d.line((40 + 40 * k + 0, CH, 330 + 60 * k, 1150), fill=(80, 50, 30, 255), width=3)
        for x0, x1 in ((40, 330), (860, 570)):                                                              # side rails
            d.line((x0, CH, x1, 1150), fill=wood_d, width=34); d.line((x0, CH - 8, x1, 1144), fill=wood, width=18)
        d.chord((320, 1040, 580, 1200), 180, 360, fill=wood)                                                 # the curled front
        d.arc((320, 1040, 580, 1200), 180, 360, fill=wood_d, width=12)
    shapes(img, sled, blur=1.4)
    def legs(d):
        for (bx, by), (lx, ly), s_ in (((385, 1215 + br), (250, CH + 60), -1), ((535, 1215 + br), (650, CH + 60), 1)):
            d.line((lx, ly, bx, by + 70), fill=(14, 20, 40, 255), width=190)                                  # outline
            d.line((lx, ly, bx, by + 70), fill=(48, 66, 120, 255), width=176)                                 # snow pants (lit navy)
            d.line((lx - 40 * s_, ly, bx - 26 * s_, by + 80), fill=(70, 92, 150, 255), width=30)              # crease catching the lantern
            d.rounded_rectangle((bx - 74, by + 40, bx + 74, by + 110), 30, fill=(200, 184, 150, 255))         # fur cuff
            d.rounded_rectangle((bx - 64, by - 50, bx + 64, by + 70), 40, fill=(34, 24, 18, 255))             # rubber boot, top view
            d.ellipse((bx - 56, by - 62, bx + 56, by + 10), fill=(56, 40, 28, 255))                           # toe
            for k in range(3): d.line((bx - 24, by + 18 + 14 * k, bx + 24, by + 18 + 14 * k), fill=(150, 120, 90, 255), width=4)   # laces
        if P.get("push", 0.0) < 0.02: d.rounded_rectangle((60, 1400, 160, 1490), 34, fill=(40, 92, 150, 255))   # your mittens on the rails
        if P.get("mwave", 0.0) < 0.02 and P.get("push", 0.0) < 0.02: d.rounded_rectangle((740, 1400, 840, 1490), 34, fill=(40, 92, 150, 255))
    shapes(img, legs, blur=1.6)
    mw = eio_(P.get("mwave", 0.0))
    if mw > 0.02:                                                                                            # Part 3 WAVE BACK: your mitten up, a small wave
        sw_ = (0.5 + 0.5 * math.sin(t * 2 * math.pi / 0.9)) * mw
        hx, hy = 790 - 60 * mw - 40 * sw_, 1445 - 420 * mw
        def wav(d):
            d.line((CW + 60, CH - 40, hx + 30, hy + 60), fill=(14, 20, 40, 255), width=104)
            d.line((CW + 60, CH - 40, hx + 30, hy + 60), fill=(48, 66, 120, 255), width=90)                    # navy sleeve
            d.rounded_rectangle((hx - 56, hy - 70, hx + 56, hy + 60), 40, fill=(40, 92, 150, 255))             # YOUR blue mitten
            d.ellipse((hx - 82, hy - 10, hx - 34, hy + 40), fill=(40, 92, 150, 255))                           # thumb
        shapes(img, wav, blur=1.4)
    hg = eio_(P.get("hug", 0.0))
    if hg > 0.02:                                                                                            # Part 3 WAVE BACK: two grey arms round your waist
        grey, dk = (118, 122, 128, 255), (20, 22, 26, 255)
        def hug(d):
            for s_ in (-1, 1):
                ex = 450 + s_ * (620 - 560 * hg); ey = 1420 + 80 * (1 - hg)
                sx = 450 + s_ * 640
                d.line((sx, CH + 40, ex, ey), fill=dk, width=112); d.line((sx, CH + 40, ex, ey), fill=grey, width=96)
                for j in range(4):                                                                            # long fingers laced over your belly
                    fx1 = ex - s_ * (70 + 10 * j); fy1 = ey - 50 + 24 * j
                    d.line((ex, ey - 30 + 18 * j, fx1, fy1), fill=dk, width=22); d.line((ex, ey - 30 + 18 * j, fx1, fy1), fill=grey, width=14)
                    d.ellipse((fx1 - 8, fy1 - 8, fx1 + 8, fy1 + 8), fill=(172, 174, 174, 255))
        shapes(img, hug, blur=1.4)
        glow(img, 450, 1450, 160, (255, 150, 80), 0.10 * lamp)
    # the lantern hanging from the curl: the one light
    lx, ly = 450 + 6 * math.sin(t * 1.7), 1100
    shapes(img, lambda d: (d.line((450, 1050, lx, ly - 30), fill=(30, 26, 22, 255), width=4),
                           d.rounded_rectangle((lx - 30, ly - 42, lx + 30, ly + 34), 10, fill=(40, 34, 28, 255))), blur=1)
    fl = (0.88 + 0.12 * math.sin(t * 9.0) * math.sin(t * 3.7)) * lamp
    glow(img, lx, ly - 4, 17, (255, 210, 130), 1.4 * fl)
    glow(img, lx, ly + 60, 280, (255, 150, 70), 0.26 * fl, sy=0.7)
    glow(img, lx, ly + 260, 380, (255, 140, 70), 0.10 * fl, sy=0.6)
    return lx, ly, fl

def _sl_arm(img, P, t, tl, fl):
    a = eio_(P.get("reach", 0.0)); g = eio_(P.get("grab", 0.0)); fc = eio_(P.get("face", 0.0))
    grey, dk = (120, 124, 128, 255), (22, 24, 28, 255)
    if a > 0.02:
        tap = _sl_taps(tl) if P.get("tap", 0.0) > 0.5 else 0.0
        tx, ty = 352, 1150 - 26 * tap
        sx, sy = -60, 1700
        tx, ty = sx + (tx - sx) * a, sy + (ty - sy) * a
        _cr_limb(img, (sx, sy), (60 + 40 * a, 1300), (tx - 60, ty + 40), 70, 34, grey, dk, blur=1.6)
        def hand(d):
            d.ellipse((tx - 100, ty - 10, tx - 20, ty + 80), fill=grey)                                      # back of the hand
            for j in range(4):                                                                               # long fingers over the toe
                fx0, fy0 = tx - 40 + 10 * j, ty + 10 + 12 * j
                fx1, fy1 = tx + 20 + 18 * j, ty - 30 + 16 * j
                d.line((fx0, fy0, fx1, fy1), fill=dk, width=24); d.line((fx0, fy0, fx1, fy1), fill=grey, width=16)
                d.ellipse((fx1 - 9, fy1 - 9, fx1 + 9, fy1 + 9), fill=(170, 172, 172, 255))
        shapes(img, hand, blur=1.2)
        glow(img, tx, ty, 70, (255, 150, 80), 0.10 * fl)
    if g > 0.02:                                                                                             # a second hand on the left rail
        hx, hy = 170 - 200 * (1 - g), 1330
        def grip(d):
            d.line((-80, 1500, hx - 40, hy + 30), fill=dk, width=74); d.line((-80, 1500, hx - 40, hy + 30), fill=grey, width=60)
            d.ellipse((hx - 80, hy - 40, hx + 20, hy + 50), fill=grey)
            for j in range(4):
                d.line((hx - 20 + 6 * j, hy - 40 + 24 * j, hx + 60, hy - 10 + 24 * j), fill=dk, width=22)
                d.line((hx - 20 + 6 * j, hy - 40 + 24 * j, hx + 60, hy - 10 + 24 * j), fill=grey, width=14)
                d.ellipse((hx + 50, hy - 20 + 24 * j, hx + 70, hy + 24 * j), fill=(170, 172, 172, 255))
        shapes(img, grip, blur=1.4)
    if fc > 0.02:                                                                                            # half a grey face at the left edge
        rs = eio_(P.get("rise", 0.0))                                                                       # Part 4: it rises up over your head
        fx = -150 + 230 * fc + 140 * rs; fy = 1150 - 420 * rs
        mm = eio_(P.get("mimic", 0.0))                                                                       # Part 7: it becomes YOU
        mix = lambda a, b: tuple(int(a[k] + (b[k] - a[k]) * mm) for k in range(3)) + (255,)
        def face(d):
            d.polygon([(fx - 160, fy - 260), (fx + 70, fy - 250), (fx + 120, fy - 80), (fx + 96, fy + 150), (fx + 30, fy + 260), (fx - 160, fy + 260)], fill=mix((84, 88, 92), (206, 158, 132)))
            if mm > 0.02:
                d.ellipse((fx - 20, fy + 30, fx + 80, fy + 110), fill=mix((84, 88, 92), (226, 128, 120)))      # your cold pink cheek
                d.chord((fx - 190, fy - 420, fx + 150, fy - 120), 180, 360, fill=(40, 92, 150, int(255 * mm)))  # YOUR blue knit hat
                d.rectangle((fx - 190, fy - 290, fx + 150, fy - 220), fill=(30, 72, 124, int(255 * mm)))        # hat cuff
                for k in range(6): d.line((fx - 170 + 54 * k, fy - 290, fx - 170 + 54 * k, fy - 220), fill=(24, 58, 104, int(255 * mm)), width=6)
                d.ellipse((fx - 50, fy - 480, fx + 30, fy - 400), fill=(230, 230, 236, int(255 * mm)))          # pompom
            d.ellipse((fx - 6, fy - 110, fx + 100, fy - 4), fill=mix((20, 20, 24), (150, 110, 96)))            # socket
            d.ellipse((fx + 22, fy - 90, fx + 84, fy - 28), fill=mix((4, 4, 6), (236, 232, 226)))              # eye (white when it's you)
            if mm > 0.02: d.ellipse((fx + 40, fy - 76, fx + 72, fy - 42), fill=(70, 46, 30, int(255 * mm)))     # brown iris, like yours
            d.ellipse((fx + 56, fy - 62, fx + 66, fy - 52), fill=mix((225, 222, 210), (8, 8, 10)))             # pinprick on your boots
            fs = eio_(P.get("fsmile", 0.0))
            if fs < 0.05: d.line((fx - 10, fy + 170, fx + 60, fy + 160), fill=(24, 24, 28, 255), width=5)      # thin mouth
            else: d.arc((fx - 40, fy + 90 - 30 * fs, fx + 110, fy + 175), 10, 150, fill=(24, 24, 28, 255), width=7)  # Part 3: it smiles, too wide
        shapes(img, face, blur=3.5)
        glow(img, fx + 80, fy, 120, (255, 150, 80), 0.08 * fl)

def _sl_p5(img, P, t, fl):
    """Part 5 PUSH HER OFF: your shove (push), the grey hands on the rails from behind (grip) + snow spray, the low peeking face (peek)."""
    pu = eio_(P.get("push", 0.0)); gp = eio_(P.get("grip", 0.0)); pk = eio_(P.get("peek", 0.0))
    grey, dk = (116, 120, 126, 255), (20, 22, 26, 255)
    if gp > 0.02:
        rng = np.random.default_rng(735)                                                                   # spray kicked up behind the sled
        for i in range(26):
            side = -1 if i % 2 else 1; ph = (t * rng.uniform(0.9, 1.6) + rng.uniform(0, 1)) % 1.0
            x0 = 450 + side * rng.uniform(380, 470); y = CH + 20 - ph * rng.uniform(160, 300) * gp
            x = x0 + side * ph * rng.uniform(10, 60); r = rng.uniform(2.0, 4.5) * (1 - 0.5 * ph)
            glow(img, x, y, r, (205, 214, 240), 0.55 * gp * (1 - ph))
        fx = 3 * math.sin(t * 2 * math.pi / 0.9)                                                           # knuckles flexing
        def hands(d):
            for s_, (rx, ry) in ((-1, (214, 1330)), (1, (686, 1330))):                                    # on the rails, level with your knees
                sx_ = rx + s_ * 58; sy_ = CH + 160 - (CH + 160 - ry) * gp
                ax = sx_ + s_ * 120                                                                        # the arm reaches up from behind, outside the rail
                d.line((ax, CH + 60, sx_ + s_ * 10, sy_ + 40), fill=dk, width=96); d.line((ax, CH + 60, sx_ + s_ * 10, sy_ + 40), fill=grey, width=80)
                d.ellipse((sx_ - 62, sy_ - 34, sx_ + 62, sy_ + 74), fill=grey)                               # back of the hand
                for j in range(4):                                                                         # long fingers curled over the rail, inward
                    y0 = sy_ - 24 + 26 * j; x1 = sx_ - s_ * (112 + fx + 8 * j); y1 = y0 - 34 + 6 * j
                    d.line((sx_ - s_ * 26, y0, x1, y1), fill=dk, width=30); d.line((sx_ - s_ * 26, y0, x1, y1), fill=grey, width=20)
                    d.ellipse((x1 - 11, y1 - 11, x1 + 11, y1 + 11), fill=(180, 182, 182, 255))
        shapes(img, hands, blur=1.3)
        glow(img, 450, 1360, 320, (255, 150, 80), 0.08 * fl, sy=0.4)
    if pk > 0.02:                                                                                          # the top of a grey face over the bottom-right corner
        cx, cy = 840, CH + 40 - 210 * pk
        def face(d):
            d.ellipse((cx - 130, cy - 120, cx + 150, cy + 220), fill=(86, 90, 96, 255))
            for ex in (cx - 50, cx + 50):
                d.ellipse((ex - 34, cy - 40, ex + 34, cy + 20), fill=(18, 18, 22, 255))
                d.ellipse((ex - 22, cy - 30, ex + 22, cy + 10), fill=(4, 4, 6, 255))
                d.ellipse((ex - 6, cy - 16, ex + 6, cy - 4), fill=(230, 226, 214, 255))                    # pinpricks: on you
        shapes(img, face, blur=3.0)
        glow(img, cx, cy - 20, 110, (255, 150, 80), 0.07 * fl)
    if pu > 0.02:                                                                                          # your shove, out to the left
        def arms(d):
            for k, (bx, by) in enumerate(((260, CH + 40), (640, CH + 40))):
                hx = bx + (60 + 40 * k - bx) * pu; hy = by + (1260 + 70 * k - by) * pu
                d.line((bx, by, hx + 30, hy + 30), fill=(14, 20, 40, 255), width=104); d.line((bx, by, hx + 30, hy + 30), fill=(48, 66, 120, 255), width=90)
                d.rounded_rectangle((hx - 56, hy - 60, hx + 56, hy + 64), 40, fill=(40, 92, 150, 255))   # YOUR blue mittens, palms out
        shapes(img, arms, blur=1.6 + 2.0 * (pu < 0.98))

def _sl_mtap(img, P, tl):
    m = eio_(P.get("mtap", 0.0))
    if m < 0.02: return
    tap = _sl_taps(tl) if m > 0.98 else 0.0
    tx, ty = 560, 1150 - 26 * tap
    sx, sy = CW + 80, 820
    tx, ty = sx + (tx - sx) * m, sy + (ty - sy) * m
    _cr_limb(img, (sx, sy), ((sx + tx) / 2 + 40, sy + 40), (tx + 50, ty - 50), 110, 80, (34, 52, 44, 255), (16, 22, 20, 255), blur=2)
    shapes(img, lambda d: d.rounded_rectangle((tx - 40, ty - 50, tx + 50, ty + 20), 28, fill=(210, 44, 40, 255)), blur=1.2)

def _sprite(img, fn, s, src, dst):
    """Draw fn(canvas) at full size, then composite it into img scaled by s so that point src lands on dst. Draws twice (black and
    white canvases) to recover the coverage mask exactly: m = 1 - (white - black); additive glows stay in the colour (2026-12-25)."""
    r0 = np.zeros_like(img); r1 = np.ones_like(img)
    fn(r0); fn(r1)
    M = np.float32([[s, 0, dst[0] - s * src[0]], [0, s, dst[1] - s * src[1]]])
    m = np.clip(1 - (r1 - r0).mean(axis=2, keepdims=True), 0, 1)
    m = cv2.warpAffine(m, M, (CW, CH), flags=cv2.INTER_AREA)[..., None]
    c = cv2.warpAffine(r0, M, (CW, CH), flags=cv2.INTER_AREA)
    img[:] = img * (1 - m) + c

def _sl_rider(img, P, t, lamp):
    """Part 3: the empty sled behind Dad (full-size coords, drawn into the sprite), and the grey thing sitting in your place,
    wearing your blue mittens on the rails. rturn turns its head back over its shoulder at you (grey face, one eye, thin smile)."""
    rd = eio_(P.get("rider", 0.0)); rt = eio_(P.get("rturn", 0.0))
    wood, wood_d = (120, 78, 44, 255), (58, 36, 22, 255)
    def sled(d):
        d.polygon([(300, 1290), (350, 1060), (590, 1060), (640, 1290)], fill=(96, 62, 36, 255))
        for x0, x1 in ((300, 350), (640, 590)):
            d.line((x0, 1290, x1, 1060), fill=wood_d, width=22); d.line((x0, 1284, x1, 1056), fill=wood, width=12)
        d.rectangle((300, 1290, 640, 1312), fill=wood_d)                                                     # the back board
        d.chord((350, 1000, 590, 1110), 180, 360, fill=wood); d.arc((350, 1000, 590, 1110), 180, 360, fill=wood_d, width=10)
    shapes(img, sled, blur=1.2)
    lx, ly = 470 + 5 * math.sin(t * 1.7), 1040                                                               # lantern at the curl
    fl = (0.88 + 0.12 * math.sin(t * 9.0) * math.sin(t * 3.7)) * lamp
    glow(img, lx, ly, 14, (255, 210, 130), 1.3 * fl); glow(img, lx, ly + 40, 220, (255, 150, 70), 0.22 * fl, sy=0.7)
    if rd > 0.02:
        grey, dk, navy = (112, 116, 122, 255), (20, 22, 26, 255), (48, 66, 120, 255)
        hy = 1010 + 200 * (1 - rd)                                                                            # it sits up
        def body(d):
            d.rounded_rectangle((372, hy + 40, 568, 1270), 70, fill=navy)                                     # your navy snowsuit, from behind
            d.line((380, hy + 120, 330, 1190), fill=navy, width=46); d.line((560, hy + 120, 610, 1190), fill=navy, width=46)
            for x in (330, 610): d.rounded_rectangle((x - 34, 1170, x + 34, 1236), 26, fill=(40, 92, 150, 255))   # YOUR blue mittens on the rails
            d.rounded_rectangle((440, hy + 30, 500, hy + 70), 14, fill=grey)                                  # a long grey neck
            if rt < 0.5:
                d.ellipse((402, hy - 90, 538, hy + 50), fill=grey)                                            # back of a bald grey head
            else:                                                                                             # turned over its shoulder
                rm = eio_(P.get("rmimic", 0.0))                                                               # Part 8: it wears YOUR face
                mx = lambda a, b: tuple(int(a[k] + (b[k] - a[k]) * rm) for k in range(3)) + (255,)
                d.polygon([(396, hy - 80), (530, hy - 96), (556, hy - 10), (540, hy + 50), (420, hy + 56), (392, hy - 10)], fill=mx((96, 100, 106), (206, 158, 132)))
                if rm > 0.02:
                    d.ellipse((410, hy + 4, 456, hy + 40), fill=(226, 128, 120, int(255 * rm)))                # your cold pink cheek
                    d.chord((380, hy - 170, 560, hy - 20), 180, 360, fill=(40, 92, 150, int(255 * rm)))        # YOUR blue knit hat
                    d.rectangle((380, hy - 100, 560, hy - 64), fill=(30, 72, 124, int(255 * rm)))
                    d.ellipse((450, hy - 200, 494, hy - 156), fill=(230, 230, 236, int(255 * rm)))             # pompom
                for ex, ew in ((430, 30), (500, 22)):                                                         # two sockets (far one narrower: 3/4 turn)
                    d.ellipse((ex - ew, hy - 52, ex + ew, hy + 2), fill=(18, 18, 22, 255))
                    d.ellipse((ex - ew + 9, hy - 42, ex + ew - 9, hy - 6), fill=(4, 4, 6, 255))
                    d.ellipse((ex - 5, hy - 29, ex + 5, hy - 19), fill=(230, 226, 214, 255))                    # pinpricks: on you
                    if rm > 0.5:                                                                              # Part 8: white eyes, brown irises, like yours
                        d.ellipse((ex - ew + 6, hy - 46, ex + ew - 6, hy - 2), fill=(236, 232, 226, 255))
                        d.ellipse((ex - 8, hy - 32, ex + 8, hy - 16), fill=(70, 46, 30, 255))
                d.line((466, hy - 10, 458, hy + 14), fill=(70, 72, 78, 255), width=5)                         # nose ridge
                d.arc((412, hy + 2, 516, hy + 48), 15, 165, fill=(26, 24, 28, 255), width=6)                  # thin, too-wide smile
        shapes(img, body, blur=1.3)
        add_layer(img, lambda d: d.arc((396, hy - 96, 544, hy + 60), 300, 60, fill=(255, 160, 90), width=10), 0.35 * fl, blur=6)   # rim from the lantern
    return fl

def _sl_off(img, P, t, lamp):
    """Part 3: you jumped off. Low POV lying in the snow on the path: your boots up from the bottom edge, no sled under you; Dad and
    the sled shrink away down the path (far 0..1); the lantern goes with them, so the foreground gets darker."""
    far = eio_(P.get("far", 0.0)); s = 0.56 - 0.22 * far
    # two sprites: Dad further away, the sled a little closer (bigger, lower), so the rider never sits on Dad's boots
    ry = 1090 - 170 * far; sr = s * 1.06; dy_ = ry - sr * (1312 - 1000) - s * 60                             # Dad's feet a rope-length up the path
    if P.get("nodad", 0.0) < 0.5:                                                                            # Part 8: Dad went inside
        _sprite(img, lambda c: _sl_dad(c, P, t, lamp), s, (470, 930), (470, dy_))
        shapes(img, lambda d: d.line([(470, ry - sr * (1312 - 1010)), (470, dy_ - s * (930 - 776))], fill=(70, 56, 40, 255), width=max(2, int(7 * s))), blur=1.0)   # taut tow rope
    _sprite(img, lambda c: _sl_rider(c, P, t, lamp), sr, (470, 1312), (470, ry))
    st = P.get("still", 0.0); br = 4 * math.sin(t * 2 * math.pi / 2.6) * (1 - st)
    def heap(d):                                                                                              # the snow you landed in
        d.ellipse((-200, 1260, 1100, 1900), fill=(40, 48, 72, 255))
        d.ellipse((520, 1220, 1040, 1500), fill=(46, 54, 80, 255))
    shapes(img, heap, blur=4)
    def legs(d):
        for (bx, by), (lx, ly) in (((385, 1215 + br), (250, CH + 60)), ((535, 1215 + br), (650, CH + 60))):
            d.line((lx, ly, bx, by + 70), fill=(10, 14, 28, 255), width=190); d.line((lx, ly, bx, by + 70), fill=(30, 40, 74, 255), width=176)
            d.rounded_rectangle((bx - 74, by + 40, bx + 74, by + 110), 30, fill=(120, 110, 92, 255))
            d.rounded_rectangle((bx - 64, by - 50, bx + 64, by + 70), 40, fill=(24, 18, 14, 255))
            d.ellipse((bx - 56, by - 62, bx + 56, by + 10), fill=(38, 28, 20, 255))
            d.ellipse((bx - 70, by + 60, bx + 70, by + 130), fill=(200, 206, 230, 255))                       # snow caked on the cuffs
        for x in (110, 790): d.ellipse((x - 60, 1440, x + 60, 1500), fill=(150, 160, 190, 255))               # dents where your mittens hit the snow
    shapes(img, legs, blur=1.8)
    return 0.55 * lamp * (1 - 0.5 * far)

def _sl_porch(img, P, t):
    """Part 6 (2026-12-26 02:29 run): porch (0..1) = the far home glow at the vanishing point grows into a log cabin front with a lit
    porch, snow on the roof, two warm windows; gma (0..1) = a pale figure in a nightgown + shawl standing on the porch steps right of
    Dad, holding a small lantern that sways (the REAL Grandma: we walked in a circle back to her house). gwave (0..1) lifts her
    lantern arm. Drawn behind Dad, so Dad + Lily stay the nearest silhouette."""
    pr = eio_(P.get("porch", 0.0))
    if pr <= 0.01: return
    vx, vy = SL_VP; sc = 0.15 + 0.85 * pr
    cx = vx + 10; base = vy + 14 + 150 * pr; w = 520 * sc; h = 300 * sc
    dr = eio_(P.get("door", 0.0)); pl = P.get("plight", 1.0)                                                  # Part 8: door 0..1 opens, plight 1..0 lights out
    wc = tuple(int(16 + (c - 16) * pl) for c in (230, 150, 70)) + (255,)
    def cabin(d):
        d.rectangle((cx - w / 2, base - h, cx + w / 2, base), fill=(20, 16, 14, 255))                          # log wall
        for k in range(1, 9): y = base - h * k / 9; d.line((cx - w / 2, y, cx + w / 2, y), fill=(32, 25, 20, 255), width=max(1, int(3 * sc)))
        d.polygon([(cx - w * 0.62, base - h), (cx, base - h - 170 * sc), (cx + w * 0.62, base - h)], fill=(14, 12, 12, 255))   # roof
        d.polygon([(cx - w * 0.62, base - h), (cx, base - h - 170 * sc), (cx + w * 0.62, base - h), (cx + w * 0.56, base - h - 14 * sc),
                   (cx, base - h - 150 * sc), (cx - w * 0.56, base - h - 14 * sc)], fill=(170, 180, 210, 255))         # snow on the roof
        for wx in (-0.3, 0.3):                                                                                # warm windows
            d.rectangle((cx + w * wx - 46 * sc, base - h * 0.72, cx + w * wx + 46 * sc, base - h * 0.38), fill=wc)
            d.line((cx + w * wx, base - h * 0.72, cx + w * wx, base - h * 0.38), fill=(40, 26, 16, 255), width=max(1, int(5 * sc)))
        d.rectangle((cx + w * 0.02, base - h * 0.62, cx + w * 0.16, base), fill=(60, 34, 18, 255))              # front door
        if dr > 0.02:                                                                                         # Part 8: door open, warm hall light
            d.rectangle((cx + w * 0.02, base - h * 0.62, cx + w * (0.02 + 0.14 * dr), base), fill=(255, 196, 120, 255))
        d.rectangle((cx - w * 0.56, base - 10 * sc, cx + w * 0.56, base + 14 * sc), fill=(36, 28, 22, 255))    # porch deck
        d.ellipse((cx - w * 0.7, base + 4 * sc, cx + w * 0.7, base + 60 * sc), fill=(60, 68, 98, 255))         # snow drift in front
    shapes(img, cabin, blur=1.6 + 1.0 * (1 - pr))
    for wx in (-0.3, 0.3): glow(img, cx + w * wx, base - h * 0.55, 60 * sc, (255, 160, 80), 0.25 * pr * pl)
    glow(img, cx + w * 0.22, base - h * 0.8, 10 * sc, (255, 210, 140), 0.9 * pr * pl); glow(img, cx + w * 0.22, base - h * 0.8, 90 * sc, (255, 170, 90), 0.22 * pr * pl)  # porch bulb
    if dr > 0.02: glow(img, cx + w * 0.09, base - h * 0.3, 110 * sc, (255, 180, 100), 0.35 * dr * pl, sy=1.6)                # door spill
    g = eio_(P.get("gma", 0.0))
    if g <= 0.01: return
    gx = cx + w * 0.4; gy = base; gh = 230 * sc
    wave = eio_(P.get("gwave", 0.0)); sway = 6 * sc * math.sin(t * 2.1)
    lx = gx + 34 * sc + sway; ly = gy - gh * (0.48 + 0.32 * wave)
    def gran(d):
        d.polygon([(gx - 34 * sc, gy), (gx - 22 * sc, gy - gh * 0.62), (gx + 22 * sc, gy - gh * 0.62), (gx + 36 * sc, gy)], fill=(196, 190, 200, int(255 * g)))   # nightgown
        d.polygon([(gx - 30 * sc, gy - gh * 0.58), (gx, gy - gh * 0.8), (gx + 30 * sc, gy - gh * 0.58), (gx, gy - gh * 0.44)], fill=(90, 50, 60, int(255 * g)))     # shawl
        d.ellipse((gx - 17 * sc, gy - gh * 0.96, gx + 17 * sc, gy - gh * 0.8), fill=(210, 170, 150, int(255 * g)))                                                  # face
        d.ellipse((gx - 19 * sc, gy - gh * 1.0, gx + 19 * sc, gy - gh * 0.9), fill=(210, 210, 220, int(255 * g)))                                                   # white hair
        d.line((gx + 20 * sc, gy - gh * 0.62, lx, ly - 8 * sc), fill=(150, 140, 150, int(255 * g)), width=max(2, int(9 * sc)))                                     # lantern arm
        d.rectangle((lx - 9 * sc, ly, lx + 9 * sc, ly + 22 * sc), fill=(255, 200, 120, int(255 * g)))
    shapes(img, gran, blur=1.2)
    glow(img, lx, ly + 11 * sc, 14 * sc, (255, 200, 120), 0.8 * g); glow(img, lx, ly + 11 * sc, 120 * sc, (255, 160, 80), 0.2 * g)

def sc_sledpath(P, t):
    C = _sl_static()
    if P.get("off", 0.0) > 0.5:                                                                               # Part 3 view
        img = C["s"].copy(); tl = P.get("_tl"); tl = t if tl is None else tl; lamp = P.get("lamp", 1.0)
        _sl_porch(img, P, t)                                                                                 # Part 8: Grandma's cabin behind the sled
        particles(img, t, "snow", 30, (0, 0, CW, 1000), seed=732, col=(200, 210, 240), s=0.30)
        fl = _sl_off(img, P, t, lamp)
        _sl_arm(img, P, t, tl, fl)
        particles(img, t, "snow", 18, (0, 700, CW, CH), seed=734, col=(190, 200, 235), s=0.26)
        fog(img, t, 0.04, col=(90, 100, 140), speed=5)
        img *= C["v"]
        return img
    C = _sl_static()
    img = C["s"].copy()
    tl = P.get("_tl"); tl = t if tl is None else tl
    lamp = P.get("lamp", 1.0)
    _sl_porch(img, P, t)
    particles(img, t, "snow", 30, (0, 0, CW, 1000), seed=732, col=(200, 210, 240), s=0.30)
    if P.get("mtap", 0.0) < 0.5:
        dx, dy = _sl_dad(img, P, t, lamp)
    else:
        dx, dy = 470, 776
    lx, ly, fl = _sl_me(img, P, t, lamp)
    sw = 10 * math.sin(t * 1.3)                                                                              # the tow rope, sagging
    shapes(img, lambda d: d.line([(450, 1060), ((450 + dx) / 2 + sw, (1060 + dy) / 2 + 40), (dx, dy)], fill=(70, 56, 40, 255), width=7, joint="curve"), blur=1.2)
    _sl_arm(img, P, t, tl, fl)
    _sl_p5(img, P, t, fl)
    _sl_mtap(img, P, tl)
    particles(img, t, "snow", 22, (0, 900, CW, CH), seed=733, col=(255, 200, 150), s=0.32 * fl)             # flakes lit by the lantern
    fog(img, t, 0.03, col=(90, 100, 140), speed=5)
    img *= C["v"]
    return img

SCENES["sledpath"] = sc_sledpath

# ------------------------------------------------------------------ pew (2026-12-24 00:29 run, Reel 74 "Back Row")
# Christmas Eve candlelight service, seen from the pew in front of us, looking back: Mom (left) and me (right) in the BACK ROW, each
# holding a small white candle with a paper drip guard (the ONE motivated source: warm, low, from under our faces). Behind the pew
# back: the dark back wall, tall wooden doors, a high arched window with blue night in it, two far neighbours' candles at the edges.
# FG = the blurred top rail + hymnal rack of the pew in front. Mom sings, candle in her right hand and the open songbook in her left
# (BOTH hands IN frame = the proof). Something stands behind the back row and lays its hand on my shoulder.
# Params: mtap (0..1 the ritual: Mom's left arm round me, her hand squeezing my near shoulder twice per 1.2 s cycle; hides the book),
#   reach (0..1 a long grey arm over the pew back onto my far shoulder), sq (1 = its fingers squeeze twice per 1.2 s cycle at SL_TAP,
#   shot-local; sound shoulder_sq uses the same clock), face (0..1 a gaunt grey face rises behind the pew back between us), drop (0..1
#   the far neighbours' candles go out), whisper (Mom stops singing, eyes slide to me), look (my eyes slide toward Mom), still (my
#   breathing stops), lamp.
PW_MOM = (262, 520)
PW_ME = (640, 700)
PW_RAIL = 812          # top of our pew back
_PW_CACHE = {}

def _pw_static():
    if "s" in _PW_CACHE: return _PW_CACHE
    img = canvas((10, 9, 14), (22, 18, 20))
    def wall(d):
        for k in range(9):                                                                                    # wainscot boards
            d.line((k * 110 - 20, 880, k * 110 - 20, 1500), fill=(26, 20, 18, 255), width=4)
        d.rectangle((0, 860, CW, 880), fill=(30, 24, 22, 255))
        d.rectangle((300, 140, 600, 900), fill=(30, 22, 18, 255))                                            # tall double doors
        d.line((450, 140, 450, 900), fill=(14, 10, 10, 255), width=6)
        for x0 in (320, 470):
            d.rectangle((x0, 180, x0 + 110, 480), outline=(18, 14, 12, 255), width=6)
            d.rectangle((x0, 540, x0 + 110, 860), outline=(18, 14, 12, 255), width=6)
        d.chord((300, 40, 600, 260), 180, 360, fill=(30, 22, 18, 255))
        d.chord((40, 60, 220, 240), 180, 360, fill=(20, 28, 52, 255))                                        # high arched window
        d.rectangle((40, 150, 220, 420), fill=(20, 28, 52, 255))
        d.line((130, 60, 130, 420), fill=(8, 8, 12, 255), width=8); d.line((40, 270, 220, 270), fill=(8, 8, 12, 255), width=8)
        d.rectangle((700, 120, 900, 420), fill=(16, 14, 16, 255))                                            # a hymn board
        for k in range(3): d.rectangle((730, 160 + 80 * k, 870, 210 + 80 * k), fill=(40, 34, 30, 255))
    shapes(img, wall, blur=3.0)
    glow(img, 130, 240, 120, (90, 120, 200), 0.10, sy=1.6)                                                   # blue night in the window
    def pewback(d):
        d.rectangle((0, PW_RAIL, CW, 1420), fill=(52, 30, 18, 255))
        d.rectangle((0, PW_RAIL - 16, CW, PW_RAIL + 14), fill=(74, 44, 26, 255))                            # top rail
        for x in range(40, CW, 150): d.line((x, PW_RAIL + 40, x, 1400), fill=(40, 22, 14, 255), width=5)
    shapes(img, pewback, blur=1.2)
    add_layer(img, lambda d: d.line((0, PW_RAIL - 14, CW, PW_RAIL - 14), fill=(255, 160, 90), width=4), 0.10, blur=2)
    _PW_CACHE["s"] = img
    yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)
    _PW_CACHE["v"] = np.clip(1 - (((xx - 450) / 760) ** 2 + ((yy - 820) / 1000) ** 2), 0.2, 1)[..., None]
    return _PW_CACHE

def _pw_flame(img, x, y, t, s, seed=0):
    """A small candle flame with a white drip-guard disc below; s scales the light (0 = out, a thin smoke thread instead)."""
    if s < 0.05:
        add_layer(img, lambda d: d.line([(x + 6 * math.sin(t * 2 + k * 0.5 + seed), y - 8 - 14 * k) for k in range(8)], fill=(120, 120, 130), width=2), 0.25, blur=2)
        return
    fl = 0.85 + 0.15 * math.sin(t * 11 + seed) * math.sin(t * 4.3 + 2 * seed)
    sway = 2.5 * math.sin(t * 3.1 + seed)
    shapes(img, lambda d: d.polygon([(x + sway, y - 34 * fl), (x - 7, y - 6), (x, y + 2), (x + 7, y - 6)], fill=(255, 226, 160, 255)), blur=1.2)
    glow(img, x + sway * 0.5, y - 12, 9, (255, 240, 200), 1.1 * s * fl)
    glow(img, x, y - 10, 90, (255, 170, 90), 0.28 * s * fl)
    glow(img, x, y + 40, 230, (255, 140, 70), 0.10 * s * fl, sy=0.9)

def _pw_eye(d, x, y, r, gx, wide, col_w=(214, 204, 190, 255)):
    d.ellipse((x - r, y - r * (0.55 + 0.25 * wide), x + r, y + r * (0.55 + 0.25 * wide)), fill=col_w)
    d.ellipse((x + gx * r * 0.45 - r * 0.42, y - r * 0.42, x + gx * r * 0.45 + r * 0.42, y + r * 0.42), fill=(34, 24, 20, 255))

def _pw_mom(img, P, t, lamp):
    hx, hy = PW_MOM; wh = eio_(P.get("whisper", 0.0)); mt = eio_(P.get("mtap", 0.0))
    tilt = 10 * wh
    coat, coat_d = (52, 40, 64, 255), (24, 18, 30, 255)
    shapes(img, lambda d: (d.rounded_rectangle((hx - 170, hy + 90, hx + 170, 1420), 90, fill=coat),
                           d.polygon([(hx - 40, hy + 90), (hx + 40, hy + 90), (hx, hy + 200)], fill=(170, 150, 130, 255)),   # scarf V
                           d.line((hx - 150, hy + 330, hx - 150, 1400), fill=coat_d, width=6)), blur=1.6)
    skin = (168, 128, 108, 255); hair = (44, 28, 22, 255)
    shapes(img, lambda d: d.ellipse((hx - 92 + tilt, hy - 100, hx + 92 + tilt, hy + 110), fill=hair), blur=2)          # hair
    shapes(img, lambda d: d.ellipse((hx - 66 + tilt, hy - 78, hx + 66 + tilt, hy + 86), fill=skin), blur=1.2)
    shapes(img, lambda d: d.chord((hx - 74 + tilt, hy - 96, hx + 74 + tilt, hy + 4), 180, 360, fill=hair), blur=1.4)
    gx = 0.9 * wh
    shapes(img, lambda d: (_pw_eye(d, hx - 26 + tilt, hy - 4, 13, gx, 0), _pw_eye(d, hx + 26 + tilt, hy - 4, 13, gx, 0)), blur=0.6)
    sing = 0.0 if wh > 0.5 else (0.5 + 0.5 * math.sin(t * 2 * math.pi / 1.6)) * (1 - wh)
    mw = 4 + 6 * wh * abs(math.sin(t * 9))
    shapes(img, lambda d: d.ellipse((hx - 12 + tilt, hy + 46 - 4 * sing, hx + 12 + tilt, hy + 52 + 12 * sing + mw * 0.3), fill=(70, 30, 30, 255)), blur=0.8)
    glow(img, hx + tilt, hy + 70, 80, (255, 170, 100), 0.20 * lamp)                                       # candle on her chin
    # her candle (right hand, screen left) - always held
    cx, cy = hx - 112, 900
    shapes(img, lambda d: (d.rectangle((cx - 9, cy - 4, cx + 9, cy + 120), fill=(226, 220, 206, 255)),
                           d.ellipse((cx - 44, cy + 6, cx + 44, cy + 26), fill=(236, 232, 222, 255)),
                           d.ellipse((cx - 26, cy + 60, cx + 26, cy + 120), fill=skin)), blur=1)
    _pw_flame(img, cx, cy - 6, t, lamp, seed=1.0)
    if mt < 0.5:                                                                                            # the open songbook, left hand
        bx, by = hx + 70, 960
        shapes(img, lambda d: (d.polygon([(bx - 90, by - 50), (bx, by - 36), (bx + 90, by - 50), (bx + 90, by + 60), (bx, by + 74), (bx - 90, by + 60)], fill=(204, 190, 160, 255)),
                               d.line((bx, by - 36, bx, by + 74), fill=(120, 100, 80, 255), width=3),
                               *[d.line((bx - 76, by - 26 + 14 * k, bx - 12, by - 18 + 14 * k), fill=(120, 106, 90, 255), width=2) for k in range(6)],
                               *[d.line((bx + 12, by - 18 + 14 * k, bx + 76, by - 26 + 14 * k), fill=(120, 106, 90, 255), width=2) for k in range(6)],
                               d.ellipse((bx - 30, by + 50, bx + 30, by + 100), fill=skin)), blur=1)
        glow(img, bx - 60, by, 70, (255, 190, 120), 0.12 * lamp)

def _pw_me(img, P, t, lamp):
    hx, hy = PW_ME
    st = P.get("still", 0.0); br = 3 * math.sin(t * 2 * math.pi / 2.8) * (1 - st)
    yb = hy - br; lk = eio_(P.get("look", 0.0)); wide = eio_(P.get("reach", 0.0)) * 0.8
    coat, coat_d = (110, 36, 40, 255), (56, 16, 20, 255)
    shapes(img, lambda d: (d.rounded_rectangle((hx - 130, yb + 80, hx + 130, 1420), 70, fill=coat),
                           d.line((hx, yb + 110, hx, 1400), fill=coat_d, width=5),
                           *[d.ellipse((hx - 8, yb + 160 + 70 * k, hx + 8, yb + 176 + 70 * k), fill=(200, 180, 140, 255)) for k in range(3)]), blur=1.4)
    skin = (184, 142, 120, 255); hair = (96, 62, 34, 255)
    shapes(img, lambda d: d.ellipse((hx - 74, yb - 84, hx + 74, yb + 70), fill=hair), blur=1.8)
    shapes(img, lambda d: d.ellipse((hx - 58, yb - 64, hx + 58, yb + 76), fill=skin), blur=1.2)
    shapes(img, lambda d: d.chord((hx - 66, yb - 84, hx + 66, yb + 0), 180, 360, fill=hair), blur=1.4)
    gx = -0.9 * lk
    shapes(img, lambda d: (_pw_eye(d, hx - 22, yb + 2, 12, gx, wide), _pw_eye(d, hx + 22, yb + 2, 12, gx, wide)), blur=0.6)
    shapes(img, lambda d: d.line((hx - 10, yb + 44, hx + 10, yb + 44), fill=(110, 56, 54, 255), width=4), blur=0.8)
    glow(img, hx, yb + 60, 70, (255, 170, 100), 0.22 * lamp)
    # my candle, both hands round it at the drip guard
    cx, cy = hx, 1010
    shapes(img, lambda d: (d.rectangle((cx - 8, cy - 4, cx + 8, cy + 110), fill=(226, 220, 206, 255)),
                           d.ellipse((cx - 40, cy + 6, cx + 40, cy + 24), fill=(236, 232, 222, 255)),
                           d.ellipse((cx - 44, cy + 50, cx + 4, cy + 104), fill=skin), d.ellipse((cx - 4, cy + 54, cx + 44, cy + 108), fill=skin)), blur=1)
    _pw_flame(img, cx, cy - 6, t, lamp * (1 - 0.3 * P.get("drop", 0.0)), seed=2.3)
    return yb

def _pw_mtap(img, P, tl, yb):
    m = eio_(P.get("mtap", 0.0))
    if m < 0.02: return
    sq = _sl_taps(tl) if m > 0.98 else 0.0
    tx, ty = PW_ME[0] - 112, yb + 104 + 10 * sq
    sx, sy = PW_MOM[0] + 120, PW_MOM[1] + 200
    tx, ty = sx + (tx - sx) * m, sy + (ty - sy) * m
    _cr_limb(img, (sx, sy), ((sx + tx) / 2, min(sy, ty) - 60), (tx - 10, ty - 10), 76, 60, (52, 40, 64, 255), (24, 18, 30, 255), blur=1.6)
    skin = (168, 128, 108, 255)
    shapes(img, lambda d: (d.ellipse((tx - 40, ty - 34, tx + 40, ty + 30), fill=skin),
                           *[d.line((tx - 26 + 16 * k, ty + 6, tx - 24 + 16 * k + 4, ty + 44 - 6 * sq), fill=skin, width=14) for k in range(4)]), blur=1)

def _pw_face(img, P, t, lamp):
    fc = eio_(P.get("face", 0.0))
    if fc < 0.02: return
    fx, fy = 470, PW_RAIL + 160 - 330 * fc
    def face(d):
        d.polygon([(fx - 70, fy - 150), (fx + 60, fy - 160), (fx + 92, fy - 40), (fx + 70, fy + 110), (fx + 20, fy + 190), (fx - 40, fy + 190), (fx - 88, fy + 100), (fx - 96, fy - 40)], fill=(96, 100, 104, 255))
        for s in (-1, 1):
            d.polygon([(fx + s * 8, fy - 30), (fx + s * 74, fy - 44), (fx + s * 66, fy + 14), (fx + s * 14, fy + 18)], fill=(22, 22, 26, 255))   # sockets
            d.ellipse((fx + s * 38 - 16, fy - 22, fx + s * 38 + 16, fy + 4), fill=(4, 4, 6, 255))
            d.ellipse((fx + s * 38 + 5, fy - 14, fx + s * 38 + 12, fy - 7), fill=(232, 228, 216, 255))     # pinpricks, on me
            d.line((fx + s * 30, fy + 40, fx + s * 70, fy + 110), fill=(70, 72, 78, 255), width=6)            # hollow cheeks
        d.line((fx - 30, fy + 120, fx + 34, fy + 114), fill=(26, 26, 30, 255), width=5)                     # thin mouth
        d.line((fx - 4, fy + 30, fx - 10, fy + 80), fill=(70, 72, 76, 255), width=4)
    shapes(img, face, blur=2.2)
    glow(img, fx + 60, fy + 60, 110, (255, 150, 80), 0.10 * lamp)                                         # lit from my candle
    # the pew back is IN FRONT of it: redraw the rail + panel over its lower part
    shapes(img, lambda d: (d.rectangle((fx - 110, PW_RAIL, fx + 110, PW_RAIL + 260), fill=(52, 30, 18, 255)),
                           d.rectangle((fx - 110, PW_RAIL - 16, fx + 110, PW_RAIL + 14), fill=(74, 44, 26, 255))), blur=1.2)

def _pw_arm(img, P, t, tl, yb, lamp):
    """The grey arm: up from behind our pew back in the gap between Mom and me, over the rail, and down onto my NEAR shoulder
    (the same spot Mom squeezes). Long knuckled fingers drape over the front of my coat and squeeze twice per cycle."""
    a = eio_(P.get("reach", 0.0))
    if a < 0.02: return
    sq = _sl_taps(tl) if P.get("sq", 0.0) > 0.5 else 0.0
    grey, dk = (124, 128, 132, 255), (24, 26, 30, 255)
    bx, by = 470, PW_RAIL + 70                                                                               # hidden base behind the rail
    tx, ty = PW_ME[0] - 96, yb + 96 + 8 * sq                                                                 # my near shoulder
    hx, hy = bx + (tx - bx) * a, by + (ty - by) * a - 40 * math.sin(math.pi * a)
    _cr_limb(img, (bx, by), (bx - 10, min(by, hy) - 120 * a), (hx - 20, hy - 26), 50, 40, grey, dk, blur=1.3)
    shapes(img, lambda d: (d.rectangle((434, PW_RAIL + 14, 508, PW_RAIL + 200), fill=(52, 30, 18, 255)),
                           d.rectangle((434, PW_RAIL - 16, 508, PW_RAIL + 14), fill=(74, 44, 26, 255))), blur=1.0)
    def hand(d):
        d.ellipse((hx - 46, hy - 40, hx + 44, hy + 22), fill=dk); d.ellipse((hx - 42, hy - 36, hx + 40, hy + 18), fill=grey)
        for j in range(4):                                                                                    # long knuckled fingers
            x0, y0 = hx - 26 + 18 * j, hy + 4
            x1, y1 = x0 + 6 + 3 * j, y0 + 58 - 4 * j
            ln = 70 - 8 * abs(j - 1.5) - 14 * sq
            x2, y2 = x1 - 4, y1 + ln
            for w, c in ((20, dk), (13, grey)):
                d.line((x0, y0, x1, y1), fill=c, width=w); d.line((x1, y1, x2, y2), fill=c, width=w - 2)
            d.ellipse((x1 - 7, y1 - 7, x1 + 7, y1 + 7), fill=(104, 108, 112, 255))                            # knuckle
            d.ellipse((x2 - 7, y2 - 4, x2 + 7, y2 + 10), fill=(176, 176, 172, 255))                           # pale nail
    shapes(img, hand, blur=1.0)
    glow(img, hx, hy + 60, 70, (255, 150, 80), 0.12 * lamp)
    if sq > 0.2:                                                                                              # the coat dimples under it
        shapes(img, lambda d: d.arc((hx - 50, hy + 70, hx + 60, hy + 140), 200, 340, fill=(56, 16, 20, 255), width=5), alpha=0.6 * sq, blur=1.5)

def _pw_hands(img, P, t, lamp):
    """Hands + candles redrawn over the sleeves (the candles stay the brightest thing)."""
    hx = PW_MOM[0]; skin = (168, 128, 108, 255); kid = (184, 142, 120, 255)
    cx, cy = hx - 112, 900
    shapes(img, lambda d: (d.rectangle((cx - 9, cy - 4, cx + 9, cy + 70), fill=(226, 220, 206, 255)),
                           d.ellipse((cx - 44, cy + 6, cx + 44, cy + 26), fill=(236, 232, 222, 255)),
                           d.ellipse((cx - 28, cy + 56, cx + 28, cy + 118), fill=skin)), blur=1)
    _pw_flame(img, cx, cy - 6, t, lamp, seed=1.0)
    if eio_(P.get("mtap", 0.0)) < 0.5:
        bx, by = hx + 70, 960
        shapes(img, lambda d: d.ellipse((bx - 30, by + 50, bx + 30, by + 100), fill=skin), blur=1)
    mx, my = PW_ME[0], 1010
    shapes(img, lambda d: (d.rectangle((mx - 8, my - 4, mx + 8, my + 60), fill=(226, 220, 206, 255)),
                           d.ellipse((mx - 40, my + 6, mx + 40, my + 24), fill=(236, 232, 222, 255)),
                           d.ellipse((mx - 44, my + 50, mx + 4, my + 104), fill=kid), d.ellipse((mx - 4, my + 54, mx + 44, my + 108), fill=kid)), blur=1)
    _pw_flame(img, mx, my - 6, t, lamp * (1 - 0.3 * P.get("drop", 0.0)), seed=2.3)

def _pw_arms(img, P, t, yb):
    """Sleeves from our shoulders to the hands we hold things with (Mom: candle + book; me: candle)."""
    hx, hy = PW_MOM; mt = eio_(P.get("mtap", 0.0))
    coat, coat_d = (58, 44, 72, 255), (24, 18, 30, 255)
    _cr_limb(img, (hx - 140, hy + 150), (hx - 190, hy + 330), (hx - 118, 980), 58, 46, coat, coat_d, blur=1.4)
    if mt < 0.5: _cr_limb(img, (hx + 140, hy + 150), (hx + 170, hy + 360), (hx + 80, 1030), 58, 46, coat, coat_d, blur=1.4)
    mx = PW_ME[0]; c2, c2d = (124, 42, 46, 255), (56, 16, 20, 255)
    for s in (-1, 1): _cr_limb(img, (mx + s * 112, yb + 150), (mx + s * 140, yb + 300), (mx + s * 30, 1086), 46, 38, c2, c2d, blur=1.3)

def sc_pew(P, t):
    C = _pw_static()
    img = C["s"].copy()
    tl = P.get("_tl"); tl = t if tl is None else tl
    lamp = P.get("lamp", 1.0); dr = eio_(P.get("drop", 0.0))
    for (x, y, sd) in ((34, 930, 4.1), (868, 960, 5.7)):                                                    # far neighbours at the row ends
        shapes(img, lambda d, x=x, y=y: d.rounded_rectangle((x - 90, y - 330, x + 90, 1420), 80, fill=(14, 12, 16, 255)), blur=5)
        _pw_flame(img, x, y, t, lamp * (1 - dr) * 0.8, seed=sd)
    _pw_face(img, P, t, lamp)
    _pw_mom(img, P, t, lamp)
    yb = _pw_me(img, P, t, lamp)
    _pw_arms(img, P, t, yb)
    _pw_hands(img, P, t, lamp)
    _pw_mtap(img, P, tl, yb)
    _pw_arm(img, P, t, tl, yb, lamp)
    particles(img, t, "dust", 26, (60, 600, 860, 1200), seed=741, col=(255, 200, 140), s=0.22 * lamp)       # motes in the candlelight
    def front(d):                                                                                            # FG: the pew in front of us
        d.rectangle((0, 1400, CW, CH), fill=(30, 18, 12, 255)); d.rectangle((0, 1384, CW, 1420), fill=(64, 38, 22, 255))
        d.rectangle((120, 1440, 780, 1560), fill=(40, 24, 16, 255))
        for k in range(5): d.rectangle((150 + 120 * k, 1452, 230 + 120 * k, 1548), fill=(70, 22, 26, 255))   # hymnal spines
    shapes(img, front, blur=4.0)
    add_layer(img, lambda d: d.line((80, 1386, 820, 1386), fill=(255, 150, 80), width=5), 0.18 * lamp, blur=3)
    fog(img, t, 0.025, col=(110, 90, 80), speed=4)
    img *= C["v"]
    return img

SCENES["pew"] = sc_pew


# ------------------------------------------------------------------ backdoor (2026-12-24 04:29 run, Reel 75 "Grandma's Bells")
# The dark mudroom on Christmas Eve, seen from the kitchen doorway at kid height: the back door straight ahead with a 3x2-pane window
# (blue snowy yard outside, snow falling, frost in the pane corners). ONE motivated source: a small electric window candle on a wall
# shelf right of the door, lighting Grandma's leather strap of brass sleigh bells on the coat hook above it (her red boots under it).
# FG: blurred edge of the kitchen table with Santa's milk + cookie plate. Everything outside is drawn on a copy and only shows
# through the glass (the door is redrawn over it).
# Params: gma (0..1 the ritual memory: Grandma outside the glass in her red knit hat, smiling, shaking her bells up at the window),
#   ring (0..1 a long grey hand rises into the lower panes holding a strap of bells), shake (1 = its bells shake on the GB_RING clock,
#   shot-local; sfx 'bells3' uses the same clock), fig (0..1 a gaunt grey face lowers into the TOP panes: far too tall), smile (0..1
#   its grin widens), breath (fog blooms on the glass in front of its mouth), hook (0..1 the camera-side glint on HER strap: it never
#   moves = the proof), lamp, snow.
GB_WIN = (282, 550, 560, 910)     # window glass box
GB_STRAP = (782, 700)             # hook point of Grandma's strap
GB_CANDLE = (712, 1000)
GB_RING = (0.25, 0.55, 1.15)      # shake times inside each 2.0 s cycle (two quick, a pause, one)
_GB_CACHE = {}

def _gb_shake(tl):
    ph = tl % 2.0; v = 0.0; ph_ = 0.0
    for c in GB_RING:
        dt = ph - c
        if 0 <= dt < 0.4:
            a = math.exp(-dt / 0.11)
            if a > v: v, ph_ = a, dt
    return v * math.sin(ph_ * 46)

def _gb_static():
    if "s" in _GB_CACHE: return _GB_CACHE
    img = canvas((18, 20, 22), (26, 24, 24))
    x0, y0, x1, y1 = GB_WIN
    def room(d):
        for k in range(0, CW, 46): d.line((k, 0, k, 1060), fill=(22, 25, 26, 255), width=3)               # beadboard
        d.rectangle((0, 1060, CW, 1080), fill=(34, 30, 28, 255))                                            # chair rail
        d.rectangle((0, 1380, CW, CH), fill=(30, 30, 34, 255))                                              # slate floor
        for k in range(-4, 12): d.line((k * 120, 1380, k * 120 - 260, CH), fill=(20, 20, 24, 255), width=4)
        d.line((0, 1460, CW, 1460), fill=(20, 20, 24, 255), width=4)
        d.rectangle((210, 460, 630, 1400), fill=(30, 29, 28, 255))                                          # door casing
        d.rectangle((230, 482, 610, 1396), fill=(50, 49, 47, 255))                                          # the door
        for (a, b) in ((990, 1160), (1200, 1350)):
            d.rectangle((262, a, 578, b), outline=(34, 33, 32, 255), width=8)                               # lower panels
        d.rectangle((x0 - 14, y0 - 14, x1 + 14, y1 + 14), fill=(40, 38, 37, 255))                           # window frame
        d.ellipse((570, 1050, 600, 1080), fill=(150, 130, 90, 255))                                           # brass knob
        d.rectangle((640, 1030, 800, 1046), fill=(60, 44, 32, 255))                                           # candle shelf
        d.rectangle((650, 650, 900, 670), fill=(60, 44, 32, 255))                                           # coat-hook rail
        for hx in (690, 782, 870): d.line((hx, 670, hx, 700), fill=(130, 110, 80, 255), width=6)
        d.polygon([(860, 700), (900, 700), (900, 1180), (848, 1160)], fill=(40, 46, 70, 255))                # a coat at the edge
        for bx in (750, 812):                                                                                # her red boots
            d.rounded_rectangle((bx - 26, 1250, bx + 26, 1390), 12, fill=(120, 26, 30, 255))
            d.ellipse((bx - 30, 1366, bx + 40, 1400), fill=(110, 22, 26, 255))
        d.rectangle((700, 1392, 880, 1404), fill=(26, 26, 28, 255))                                         # boot tray
    shapes(img, room, blur=1.4)
    _GB_CACHE["s"] = img
    out = canvas((10, 16, 40), (60, 70, 100))
    def yard(d):
        d.polygon([(0, 820), (300, 780), (600, 810), (900, 790), (900, CH), (0, CH)], fill=(150, 160, 190, 255))  # snow
        for k in range(0, CW, 40): d.rectangle((k, 760, k + 6, 830), fill=(30, 32, 50, 255))             # fence
        d.rectangle((0, 776, CW, 782), fill=(30, 32, 50, 255))
        d.polygon([(430, 600), (470, 600), (520, 780), (380, 780)], fill=(16, 18, 34, 255))               # a far pine
        d.polygon([(400, 520), (500, 520), (450, 420)], fill=(16, 18, 34, 255))
        d.polygon([(390, 670), (510, 670), (450, 510)], fill=(16, 18, 34, 255))
    shapes(out, yard, blur=3.0)
    glow(out, 470, 600, 160, (120, 140, 220), 0.12)
    _GB_CACHE["out"] = out
    yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)
    _GB_CACHE["v"] = np.clip(1 - (((xx - 560) / 720) ** 2 + ((yy - 900) / 980) ** 2), 0.22, 1)[..., None]
    return _GB_CACHE

def _gb_bells(img, cx, cy, n, sh, col=(196, 150, 70), lamp=1.0, sp=34, r=15, lit=0.3):
    """A leather strap hanging from (cx, cy) with n brass bells down it; sh swings it (px)."""
    pts = [(cx + sh * (k / max(1, n)) ** 1.3, cy + 26 + k * sp) for k in range(n)]
    shapes(img, lambda d: d.line([(cx, cy)] + [(x, y + r) for x, y in pts], fill=(70, 40, 24, 255), width=12), blur=1.0)
    def b(d):
        for (x, y) in pts:
            d.ellipse((x - r, y - r, x + r, y + r), fill=col + (255,))
            d.line((x - r * 0.6, y + 2, x + r * 0.6, y + 2), fill=(60, 40, 20, 255), width=3)                # the slot
    shapes(img, b, blur=0.8)
    for (x, y) in pts: glow(img, x - 4, y - 5, 4, (255, 236, 180), lit * lamp)

def _gb_gma(img, P, t, tl):
    g = eio_(P.get("gma", 0.0))
    if g < 0.02: return
    hx, hy = 470, 980 - 230 * g
    sh = _gb_shake(tl)
    shapes(img, lambda d: (d.rounded_rectangle((hx - 120, hy + 90, hx + 120, hy + 400), 60, fill=(70, 30, 36, 255)),
                           d.ellipse((hx - 62, hy - 70, hx + 62, hy + 80), fill=(150, 120, 108, 255)),
                           d.ellipse((hx - 70, hy - 40, hx + 70, hy + 10), fill=(200, 200, 206, 255)),          # white curls
                           d.chord((hx - 68, hy - 116, hx + 68, hy - 4), 180, 360, fill=(170, 30, 36, 255)),     # red knit hat
                           d.ellipse((hx - 18, hy - 140, hx + 18, hy - 104), fill=(220, 210, 200, 255)),         # pompom
                           d.ellipse((hx - 56, hy - 8, hx + 56, hy + 76), fill=(156, 124, 110, 255)),
                           d.arc((hx - 30, hy + 20, hx + 30, hy + 56), 20, 160, fill=(80, 40, 40, 255), width=5),  # smile
                           d.ellipse((hx - 30, hy + 12, hx - 16, hy + 22), fill=(40, 30, 30, 255)),
                           d.ellipse((hx + 16, hy + 12, hx + 30, hy + 22), fill=(40, 30, 30, 255))), blur=2.4)
    _cr_limb(img, (hx + 80, hy + 140), (hx + 150, hy + 60), (hx + 70 + sh * 8, hy - 60), 42, 30, (70, 30, 36, 255), (34, 14, 18, 255), blur=2.0)
    _gb_bells(img, hx + 70 + sh * 8, hy - 90, 5, sh * 22, lamp=0.8, sp=30, r=13, lit=0.4)
    glow(img, hx, hy + 20, 120, (255, 190, 130), 0.10)                                                     # porch-warm memory

def _gb_ring(img, P, t, tl):
    a = eio_(P.get("ring", 0.0))
    if a < 0.02: return
    sh = _gb_shake(tl) if P.get("shake", 0.0) > 0.5 else 0.0
    hx, hy = 452 + 6 * sh, 1040 - 420 * a
    grey, dk = (120, 124, 130, 255), (24, 26, 30, 255)
    _cr_limb(img, (hx + 90, hy + 440), (hx + 90, hy + 220), (hx + 10, hy + 50), 58, 46, grey, dk, blur=1.6)
    def hand(d):                                                                                             # knuckled fist round the strap
        d.ellipse((hx - 54, hy - 14, hx + 54, hy + 92), fill=dk); d.ellipse((hx - 50, hy - 10, hx + 50, hy + 88), fill=grey)
        for j in range(4):                                                                                    # four long fingers curled round
            y = hy + 6 + 21 * j
            d.line((hx - 44, y, hx + 46, y + 6), fill=(70, 74, 80, 255), width=6)
            d.ellipse((hx + 40, y - 8, hx + 58, y + 10), fill=(184, 184, 178, 255))                         # pale nails
        d.line((hx - 50, hy + 10, hx - 66, hy - 30), fill=grey, width=18)                                    # thumb over the strap
    _gb_bells(img, hx, hy - 6, 6, sh * 34, lamp=1.0, sp=36, r=18, lit=0.3)
    shapes(img, hand, blur=1.0)

def _gb_fig(img, P, t):
    f = eio_(P.get("fig", 0.0))
    if f < 0.02: return
    fx, fy = 400, 400 + 240 * f
    sm = eio_(P.get("smile", 0.0))
    def face(d):
        d.polygon([(fx - 80, fy - 200), (fx + 70, fy - 210), (fx + 100, fy - 60), (fx + 80, fy + 110), (fx + 24, fy + 200), (fx - 44, fy + 200), (fx - 96, fy + 100), (fx - 104, fy - 60)], fill=(98, 102, 108, 255))
        for s in (-1, 1):
            d.polygon([(fx + s * 8, fy - 36), (fx + s * 80, fy - 50), (fx + s * 70, fy + 14), (fx + s * 14, fy + 20)], fill=(20, 20, 26, 255))
            d.ellipse((fx + s * 40 - 16, fy - 26, fx + s * 40 + 16, fy + 4), fill=(4, 4, 6, 255))
            d.ellipse((fx + s * 40 - 4, fy - 16, fx + s * 40 + 4, fy - 8), fill=(236, 232, 220, 255))      # pinpricks, on me
            d.line((fx + s * 34, fy + 40, fx + s * 76, fy + 116), fill=(70, 72, 78, 255), width=6)
        w = 30 + 46 * sm
        d.arc((fx - w, fy + 70 - 30 * sm, fx + w, fy + 140 + 20 * sm), 15, 165, fill=(20, 20, 24, 255), width=6)   # the grin
        if sm > 0.4:
            for k in range(-3, 4): d.line((fx + k * w / 4.2, fy + 128 + 10 * sm, fx + k * w / 4.2, fy + 140 + 14 * sm), fill=(200, 196, 184, 255), width=3)
    shapes(img, face, blur=2.0)
    glow(img, fx + 120, fy + 40, 120, (255, 170, 90), 0.08)                                                 # the candle catches its cheek

def sc_backdoor(P, t):
    C = _gb_static()
    img = C["s"].copy()
    tl = P.get("_tl"); tl = t if tl is None else tl
    lamp = P.get("lamp", 1.0)
    x0, y0, x1, y1 = GB_WIN
    out = C["out"].copy()
    particles(out, t, "snow", int(40 * P.get("snow", 1.0)) + 10, (x0 - 40, y0 - 60, x1 + 40, y1 + 40), seed=751, col=(220, 226, 255), s=0.5)
    _gb_gma(out, P, t, tl)
    _gb_fig(out, P, t)
    _gb_ring(out, P, t, tl)
    img[y0:y1, x0:x1] = out[y0:y1, x0:x1]
    b = P.get("breath", 0.0)
    if b > 0.02:                                                                                             # fog on the glass under its mouth
        pul = 0.6 + 0.4 * math.sin(t * 2 * math.pi / 2.4)
        glow(img, 404, 768, 52, (170, 180, 200), 0.22 * b * pul, sy=0.6)
    def muntins(d):
        for k in (1, 2): d.line((x0 + (x1 - x0) * k / 3, y0, x0 + (x1 - x0) * k / 3, y1), fill=(54, 52, 50, 255), width=12)
        d.line((x0, (y0 + y1) / 2, x1, (y0 + y1) / 2), fill=(54, 52, 50, 255), width=12)
    shapes(img, muntins, blur=0.8)
    for i in range(3):                                                                                        # frost in the pane corners
        for j in range(2):
            px0 = x0 + (x1 - x0) * i / 3; py0 = y0 + (y1 - y0) * j / 2
            glow(img, px0 + 8, py0 + 8, 26, (180, 196, 230), 0.16); glow(img, px0 + (x1 - x0) / 3 - 8, py0 + (y1 - y0) / 2 - 8, 22, (180, 196, 230), 0.10)
    add_layer(img, lambda d: d.line((236, 1395, 604, 1395), fill=(120, 150, 230), width=4), 0.35, blur=3)  # cold under the door
    glow(img, 420, 1380, 160, (80, 110, 200), 0.05, sy=0.3)
    # the window candle: the one warm light
    cx, cy = GB_CANDLE
    fl = 0.9 + 0.1 * math.sin(t * 9) * math.sin(t * 3.7)
    shapes(img, lambda d: (d.rectangle((cx - 16, cy - 50, cx + 16, cy + 30), fill=(230, 224, 210, 255)),
                           d.ellipse((cx - 26, cy + 20, cx + 26, cy + 38), fill=(200, 160, 80, 255))), blur=1)
    shapes(img, lambda d: d.ellipse((cx - 8, cy - 78, cx + 8, cy - 50), fill=(255, 214, 140, 255)), blur=1.5)
    glow(img, cx, cy - 64, 12, (255, 236, 190), 1.0 * lamp * fl)
    glow(img, cx, cy - 60, 150, (255, 160, 80), 0.30 * lamp * fl)
    glow(img, cx + 40, cy - 200, 260, (255, 140, 70), 0.10 * lamp * fl, sy=1.4)
    glow(img, 480, 720, 70, (255, 170, 90), 0.05 * lamp * fl)                                                # its reflection in the glass
    # Grandma's strap on the hook: lit, and it NEVER moves
    _gb_bells(img, GB_STRAP[0], GB_STRAP[1], 6, 0.0, lamp=lamp, sp=40, r=17, lit=0.55 + 0.5 * P.get("hook", 0.0))
    glow(img, GB_STRAP[0], GB_STRAP[1] + 140, 90, (255, 180, 90), 0.10 * lamp * (1 + P.get("hook", 0.0)))
    particles(img, t, "dust", 18, (600, 500, 860, 900), seed=752, col=(255, 200, 140), s=0.20 * lamp)
    def fg(d):                                                                                                # Santa's milk + cookies, kitchen table edge
        d.rectangle((0, 1470, 520, CH), fill=(50, 34, 24, 255)); d.rectangle((0, 1462, 520, 1480), fill=(74, 52, 34, 255))
        d.ellipse((60, 1430, 300, 1490), fill=(200, 196, 186, 255))
        for k in range(3): d.ellipse((90 + 62 * k, 1430, 150 + 62 * k, 1468), fill=(150, 104, 60, 255))
        d.rounded_rectangle((340, 1330, 410, 1470), 10, fill=(214, 214, 220, 255))
    shapes(img, fg, blur=5.0)
    glow(img, 380, 1360, 60, (255, 170, 100), 0.06 * lamp)
    fog(img, t, 0.03, col=(90, 100, 130), speed=5)
    img *= C["v"]
    return img

SCENES["backdoor"] = sc_backdoor


# ------------------------------------------------------------------ barn (2026-12-24 05:29 run, Reel 76 "Last Stall")
# Grandpa's barn at midnight on Christmas Eve, from where I sit on a hay bale at kid height, looking down the centre aisle. ONE
# motivated source: a kerosene lantern hanging from the post at the left, warm, flickering. Down the aisle: stall half-doors on the
# right receding to the LAST STALL at the far end (dark, its top half open). Moonlight leaks between the wall boards in thin blue lines.
# Left: Grandpa asleep on a hay bale (red plaid coat, cap, white beard, hands folded, chin down). Right: Bessie the cow lying in the
# straw, her brass bell on a strap round her neck (the PROOF: she's right here, so who's talking from the last stall?).
# Params: gpa (0..1 memory: Grandpa awake, sitting up, a hand cupped at his mouth doing "Bessie's voice", lantern brighter), hand (0..1
#   long grey fingers curl over the top of the last stall's half-door), fig (0..1 a long grey face rises over that door, far too
#   high), smile (0..1 its grin widens), chew (1 = its jaw works slowly, a straw in its mouth), breath (fog from its mouth in the cold),
#   hook (0..1 glint on Bessie's bell), lamp.
BN_STALL = (372, 520, 528, 880)     # last stall doorway box (x0, y0, x1, y1); half-door from y 720 down
BN_LANTERN = (232, 640)
BN_BELL = (700, 1150)
_BN_CACHE = {}

def _bn_static():
    if "s" in _BN_CACHE: return _BN_CACHE
    img = canvas((16, 14, 14), (30, 24, 20))
    sx0, sy0, sx1, sy1 = BN_STALL
    def barn(d):
        d.polygon([(0, 0), (CW, 0), (CW, 300), (560, 470), (340, 470), (0, 300)], fill=(14, 12, 12, 255))     # roof dark
        for k in range(1, 7): y = 470 - 470 * (k / 7) ** 1.6; d.line((340 - (340 * (1 - y / 470) ** 0.9), y, 560 + (340 * (1 - y / 470) ** 0.9), y), fill=(24, 19, 17, 255), width=int(4 + 8 * (1 - y / 470)))   # crossbeams
        d.rectangle((300, 470, 600, 900), fill=(36, 28, 22, 255))                                              # far end wall
        for k in range(300, 600, 30): d.line((k, 470, k, 900), fill=(28, 22, 18, 255), width=3)
        d.rectangle((sx0, sy0, sx1, sy1), fill=(4, 4, 6, 255))                                                  # last stall opening (black)
        d.rectangle((sx0, 720, sx1, sy1), fill=(58, 42, 30, 255))                                               # its half-door
        d.line((sx0, 720, sx1, sy1), fill=(40, 30, 22, 255), width=8); d.line((sx0, sy1, sx1, 720), fill=(40, 30, 22, 255), width=8)
        d.rectangle((sx0 - 10, 712, sx1 + 10, 728), fill=(70, 52, 36, 255))                                     # door top rail
        d.polygon([(0, 300), (300, 470), (300, 900), (0, 1240)], fill=(30, 24, 20, 255))                       # left wall in perspective
        d.polygon([(CW, 300), (600, 470), (600, 900), (CW, 1240)], fill=(34, 26, 22, 255))                     # right wall: stalls
        for i, u in enumerate((0.0, 0.35, 0.62, 0.84)):                                                        # stall posts receding
            x = CW - (CW - 600) * u; ytop = 300 + 170 * u; ybot = 1240 - 340 * u
            d.line((x, ytop + 60, x, ybot), fill=(22, 16, 14, 255), width=int(26 - 18 * u))
            hd = (ybot - ytop) * 0.42
            d.polygon([(x, ybot - hd), (x - (CW - 600) * 0.27 * (1 - u * 0.6), ybot - hd + 40 * (1 - u)), (x - (CW - 600) * 0.27 * (1 - u * 0.6), ybot), (x, ybot)], fill=(52, 38, 28, 255))
        d.polygon([(0, 1240), (300, 900), (600, 900), (CW, 1240), (CW, CH), (0, CH)], fill=(70, 56, 34, 255))  # straw floor
        for k in range(160):
            import random as _r; r = _r.Random(k * 7 + 3)
            x = r.uniform(0, CW); y = r.uniform(920, CH); L = r.uniform(10, 40); a = r.uniform(-0.6, 0.6)
            d.line((x, y, x + L * math.cos(a), y + L * math.sin(a)), fill=(120, 96, 52, 255), width=2)
        d.rectangle((220, 300, 246, 1300), fill=(40, 30, 22, 255))                                              # lantern post
        d.line((232, 560, 232, BN_LANTERN[1] - 50), fill=(30, 26, 22, 255), width=3)
    shapes(img, barn, blur=1.2)
    for x, ya, yb in ((70, 360, 1120), (180, 420, 1000), (700, 420, 1000), (820, 360, 1120)):                 # moonlight between wall boards
        add_layer(img, lambda d, x=x, ya=ya, yb=yb: d.line((x, ya, x, yb), fill=(110, 140, 220), width=2), 0.10, blur=2.5)
    _BN_CACHE["s"] = img
    yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)
    _BN_CACHE["v"] = np.clip(1 - (((xx - 430) / 700) ** 2 + ((yy - 900) / 950) ** 2), 0.2, 1)[..., None]
    return _BN_CACHE

def _bn_gpa(img, P, t):
    a = eio_(P.get("gpa", 0.0))                                   # 0 asleep, 1 awake doing the voice
    bob = 4 * math.sin(t * 2 * math.pi / 3.6) * (1 - a)           # slow sleeping breath
    hx, hy = 190, 1010 - 40 * a + bob
    def body(d):
        d.rounded_rectangle((20, 1180, 380, 1420), 30, fill=(150, 120, 60, 255))                         # hay bale
        for k in range(40, 380, 22): d.line((k, 1186, k + 10, 1414), fill=(120, 92, 44, 255), width=2)
        d.line((20, 1260, 380, 1260), fill=(80, 50, 30, 255), width=4); d.line((20, 1350, 380, 1350), fill=(80, 50, 30, 255), width=4)
        d.rounded_rectangle((hx - 120, hy + 60, hx + 130, hy + 250), 50, fill=(130, 30, 30, 255))          # red plaid coat
        for k in range(-100, 130, 40): d.line((hx + k, hy + 64, hx + k, hy + 246), fill=(60, 14, 16, 255), width=6)
        for k in range(90, 250, 40): d.line((hx - 116, hy + k, hx + 126, hy + k), fill=(60, 14, 16, 255), width=6)
        d.rounded_rectangle((hx - 110, hy + 230, hx + 150, hy + 300), 30, fill=(46, 52, 70, 255))          # legs
        d.ellipse((hx - 54, hy - 60 + 30 * (1 - a), hx + 54, hy + 50 + 30 * (1 - a)), fill=(196, 150, 126, 255))   # face (chin down asleep)
        fy = hy + 30 * (1 - a)
        d.chord((hx - 50, fy - 10, hx + 50, fy + 70), 0, 180, fill=(222, 222, 226, 255))                  # white beard
        d.chord((hx - 64, fy - 78, hx + 64, fy - 10), 180, 360, fill=(40, 60, 46, 255))                    # green cap
        d.rectangle((hx - 70, fy - 30, hx + 30, fy - 18), fill=(34, 50, 38, 255))                          # brim
        if a < 0.5:
            for s in (-1, 1): d.arc((hx + s * 22 - 12, fy - 8, hx + s * 22 + 12, fy + 6), 10, 170, fill=(70, 40, 34, 255), width=3)   # shut eyes
            d.ellipse((hx - 9, fy + 22, hx + 9, fy + 36), fill=(60, 30, 30, 255))                          # mouth open, snoring
        else:
            for s in (-1, 1): d.ellipse((hx + s * 22 - 6, fy - 8, hx + s * 22 + 6, fy + 4), fill=(30, 24, 22, 255))
            d.arc((hx - 18, fy + 14, hx + 18, fy + 36), 20, 160, fill=(70, 30, 30, 255), width=4)          # grin
    shapes(img, body, blur=1.4)
    if a < 0.5:                                                                                           # hands folded on his belly
        shapes(img, lambda d: (d.ellipse((hx - 34, hy + 150, hx + 20, hy + 196), fill=(190, 146, 120, 255)), d.ellipse((hx - 4, hy + 146, hx + 50, hy + 192), fill=(180, 138, 114, 255))), blur=1.2)
    else:                                                                                                 # hand cupped at his mouth
        _cr_limb(img, (hx + 90, hy + 110), (hx + 120, hy + 60), (hx + 52, hy + 30), 40, 30, (130, 30, 30, 255), (50, 12, 14, 255), blur=1.4)
        shapes(img, lambda d: d.ellipse((hx + 30, hy + 6, hx + 76, hy + 56), fill=(190, 146, 120, 255)), blur=1.2)

def _bn_cow(img, P, t):
    bob = 3 * math.sin(t * 2 * math.pi / 4.2 + 1)
    def cow(d):
        d.ellipse((520, 1080 + bob, 920, 1360), fill=(90, 60, 42, 255))                                   # body lying in straw
        d.ellipse((600, 1120 + bob, 740, 1220), fill=(210, 200, 186, 255))                                # white patch
        d.ellipse((800, 1180 + bob, 900, 1300), fill=(210, 200, 186, 255))
        d.polygon([(560, 1090 + bob), (640, 1060 + bob), (660, 1180 + bob), (580, 1200 + bob)], fill=(82, 54, 38, 255))   # neck
        d.ellipse((520, 950 + bob, 650, 1110 + bob), fill=(96, 64, 46, 255))                              # head
        d.ellipse((540, 1060 + bob, 640, 1130 + bob), fill=(190, 150, 140, 255))                          # pale muzzle
        for s in (-1, 1):
            d.ellipse((585 + s * 26 - 6, 1090 + bob, 585 + s * 26 + 6, 1102 + bob), fill=(60, 36, 34, 255))   # nostrils
            d.ellipse((585 + s * 56 - 30, 960 + bob, 585 + s * 56 + 20, 990 + bob), fill=(84, 56, 40, 255))   # ears
            d.arc((585 + s * 34 - 12, 1010 + bob, 585 + s * 34 + 12, 1030 + bob), 10, 170, fill=(30, 20, 16, 255), width=4)  # sleepy eyes
        d.ellipse((545, 950 + bob, 625, 975 + bob), fill=(220, 214, 200, 255))                            # blaze
        d.line((600, 1120 + bob, BN_BELL[0], BN_BELL[1] - 40 + bob), fill=(70, 40, 24, 255), width=10)    # bell strap
    shapes(img, cow, blur=1.4)
    bx, by = BN_BELL[0], BN_BELL[1] + bob
    shapes(img, lambda d: (d.polygon([(bx - 26, by - 40), (bx + 26, by - 40), (bx + 40, by + 30), (bx - 40, by + 30)], fill=(186, 140, 64, 255)),
                           d.ellipse((bx - 8, by + 22, bx + 8, by + 38), fill=(90, 64, 30, 255))), blur=1.0)
    lp = P.get("lamp", 1.0)
    glow(img, bx - 12, by - 20, 6, (255, 240, 190), (0.45 + 0.6 * P.get("hook", 0.0)) * lp)
    glow(img, bx, by, 60, (255, 180, 90), (0.06 + 0.10 * P.get("hook", 0.0)) * lp)

def _bn_thing(img, P, t):
    sx0, sy0, sx1, sy1 = BN_STALL
    f = eio_(P.get("fig", 0.0)); hd = eio_(P.get("hand", 0.0))
    grey, dk = (124, 128, 132, 255), (30, 32, 36, 255)
    if f > 0.02:                                                                                          # long face rising over the door
        cx, cy = 450, 720 - 250 * f
        sm = eio_(P.get("smile", 0.0)); ch = (0.5 + 0.5 * math.sin(t * 2 * math.pi / 1.1)) * P.get("chew", 0.0)
        def face(d):
            d.ellipse((cx - 64, cy - 210, cx + 64, cy - 60), fill=grey)                                      # rounded skull
            d.polygon([(cx - 62, cy - 140), (cx + 62, cy - 140), (cx + 60, cy + 40), (cx + 36, cy + 200 + 8 * ch), (cx - 36, cy + 200 + 8 * ch), (cx - 60, cy + 40)], fill=grey)
            for s_ in (-1, 1): d.polygon([(cx + s_ * 58, cy + 10), (cx + s_ * 30, cy + 40), (cx + s_ * 34, cy + 120), (cx + s_ * 52, cy + 90)], fill=(92, 96, 102, 255))   # hollow cheeks
            for s in (-1, 1):
                d.polygon([(cx + s * 6, cy - 70), (cx + s * 58, cy - 80), (cx + s * 50, cy - 20), (cx + s * 10, cy - 16)], fill=(22, 22, 28, 255))
                d.ellipse((cx + s * 30 - 12, cy - 66, cx + s * 30 + 12, cy - 42), fill=(4, 4, 6, 255))
                d.ellipse((cx + s * 30 - 3, cy - 58, cx + s * 30 + 3, cy - 52), fill=(240, 236, 224, 255))   # pinprick eyes, on me
                d.line((cx + s * 24, cy + 10, cx + s * 50, cy + 120), fill=(76, 78, 84, 255), width=5)
            w = 22 + 30 * sm; my = cy + 150 + 8 * ch
            d.arc((cx - w, my - 20 - 20 * sm, cx + w, my + 20 + 10 * sm), 15, 165, fill=(18, 18, 22, 255), width=6)
            if sm > 0.4:
                for k in range(-3, 4): d.line((cx + k * w / 4.2, my + 12 + 6 * sm, cx + k * w / 4.2, my + 22 + 8 * sm), fill=(200, 196, 184, 255), width=3)
            d.line((cx + 10, my + 4, cx + 70, my + 30 + 10 * ch), fill=(176, 146, 70, 255), width=3)             # a straw, chewing
        shapes(img, face, blur=1.6)
        img[720:, sx0 - 10:sx1 + 10] = img[720:, sx0 - 10:sx1 + 10]  # (door redrawn below covers the neck)
    if hd > 0.02 or f > 0.02:                                                                              # fingers curled over the door rail
        hh = max(hd, f)
        def fingers(d):
            for k in range(4):                                                                          # long, bony, knuckled
                x = 396 + 32 * k; L = 40 + 60 * hh + (8 if k in (1, 2) else 0)
                d.rounded_rectangle((x - 13, 716 - 10, x + 13, 716 + L), 12, fill=dk)
                d.rounded_rectangle((x - 11, 716 - 8, x + 11, 716 + L - 2), 10, fill=grey)
                d.line((x - 8, 716 + L * 0.45, x + 8, 716 + L * 0.45), fill=(80, 84, 90, 255), width=3)   # knuckle crease
                d.ellipse((x - 9, 716 + L - 18, x + 9, 716 + L - 2), fill=(196, 196, 186, 255))            # pale nails
            d.ellipse((380, 688, 520, 726), fill=grey)
        shapes(img, fingers, blur=1.0)
    b = P.get("breath", 0.0)
    if b > 0.02 and f > 0.02:
        pul = 0.6 + 0.4 * math.sin(t * 2 * math.pi / 2.2)
        glow(img, 450, 720 - 250 * f + 190, 46, (190, 200, 220), 0.25 * b * pul, sy=0.7)

def _bn_door_over(img):
    sx0, sy0, sx1, sy1 = BN_STALL
    shapes(img, lambda d: (d.rectangle((sx0, 728, sx1, sy1), fill=(58, 42, 30, 255)),
                           d.line((sx0, 728, sx1, sy1), fill=(40, 30, 22, 255), width=8), d.line((sx0, sy1, sx1, 728), fill=(40, 30, 22, 255), width=8)), blur=1.0)

def sc_barn(P, t):
    C = _bn_static()
    img = C["s"].copy()
    lamp = P.get("lamp", 1.0)
    _bn_thing(img, P, t)
    _bn_door_over(img)
    if P.get("hand", 0.0) > 0.02 or P.get("fig", 0.0) > 0.02:                                             # fingers stay over the rail
        _bn_thing(img, dict(hand=max(P.get("hand", 0.0), P.get("fig", 0.0))), t)
    _bn_cow(img, P, t)
    _bn_gpa(img, P, t)
    lx, ly = BN_LANTERN
    fl = 0.88 + 0.12 * math.sin(t * 8.3) * math.sin(t * 3.1)
    g = 1.0 + 0.35 * eio_(P.get("gpa", 0.0))
    shapes(img, lambda d: (d.rectangle((lx - 26, ly - 50, lx + 26, ly + 40), outline=(40, 34, 28, 255), width=5),
                           d.ellipse((lx - 22, ly - 40, lx + 22, ly + 34), fill=(255, 210, 140, 255)),
                           d.rectangle((lx - 30, ly + 36, lx + 30, ly + 50), fill=(50, 40, 30, 255)),
                           d.arc((lx - 20, ly - 80, lx + 20, ly - 40), 180, 360, fill=(40, 34, 28, 255), width=4)), blur=1.0)
    glow(img, lx, ly - 4, 16, (255, 240, 200), 1.0 * lamp * fl)
    glow(img, lx, ly, 170, (255, 160, 70), 0.34 * lamp * fl * g)
    glow(img, lx + 120, ly + 400, 420, (255, 140, 60), 0.12 * lamp * fl * g, sy=1.1)
    glow(img, 450, 760, 90, (255, 150, 70), 0.04 * lamp * fl)                                               # a little reaches the far door
    particles(img, t, "dust", 50, (60, 420, 640, 1100), seed=761, col=(255, 210, 150), s=0.28 * lamp)      # hay dust in the lantern light
    particles(img, t, "dust", 14, (330, 500, 560, 900), seed=762, col=(150, 170, 230), s=0.18)              # moonlit motes down the aisle
    def fg(d):                                                                                            # my knees in jeans + straw, blurred FG
        d.ellipse((260, 1450, 560, 1700), fill=(40, 50, 80, 255)); d.ellipse((520, 1460, 820, 1720), fill=(38, 48, 76, 255))
        for k in range(30):
            d.line((k * 31, CH, k * 31 + 40, 1520 + (k % 5) * 14), fill=(150, 120, 60, 255), width=4)
    shapes(img, fg, blur=6.0)
    add_layer(img, lambda d: d.arc((260, 1450, 820, 1720), 200, 340, fill=(255, 150, 70), width=6), 0.25 * lamp, blur=4)
    fog(img, t, 0.03, col=(120, 110, 100), speed=4)
    img *= C["v"]
    return img

SCENES["barn"] = sc_barn


# ------------------------------------------------------------------ stairtop (2026-12-24 18:29 run, Reel 77 "Five O'Clock")
# Christmas morning, 5 AM, from the TOP STEP, looking down the staircase into the living room. ONE motivated source: the tree's
# lights (warm, multicolour, twinkling) at the right; a faint blue window at the left (snow outside). My little brother is asleep
# with his head on my shoulder (big, left foreground: the PROOF he's right here) holding his plush reindeer. Down by the tree, a far
# too tall thin grey figure sits hunched with its back to us in a paper cracker crown, unwrapping our presents (paper scraps flutter).
# Params: kid (0..1 memory: brother awake, eyes open, grinning, finger at his lips), sit (0..1 the figure by the tree), rip (paper
#   scraps + its elbows working on the 1.3 s ST_RIP clock), turn (0..1 its head turns all the way round to us: pinprick eyes, grin),
#   smile, tag (0..1 glint on the last wrapped box at the foot of the stairs: mine), hook (rim glint on the brother), lamp.
ST_TREE = (700, 250, 860)            # tree tip x, tip y, base y
ST_FIG = (500, 800)                  # figure's seat (x, base y)
ST_BOX = (470, 905)                  # my present on the bottom step
ST_RIP = 1.3
_ST_CACHE = {}

def _st_static():
    if "s" in _ST_CACHE: return _ST_CACHE
    img = canvas((14, 13, 20), (20, 16, 18))
    def room(d):
        d.rectangle((0, 0, CW, 700), fill=(22, 20, 28, 255))                                                  # living-room back wall
        d.rectangle((0, 700, CW, 900), fill=(40, 30, 28, 255))                                                # floor below
        d.rectangle((90, 260, 290, 540), fill=(36, 48, 74, 255))                                              # window (blue snow light)
        d.rectangle((90, 260, 290, 540), outline=(12, 12, 16, 255), width=10); d.line((190, 260, 190, 540), fill=(12, 12, 16, 255), width=8)
        d.line((90, 400, 290, 400), fill=(12, 12, 16, 255), width=8)
        d.polygon([(90, 540), (290, 540), (290, 500), (200, 486), (90, 510)], fill=(150, 160, 190, 255))     # snow on the sill outside
        d.rectangle((60, 700, 330, 740), fill=(30, 24, 24, 255))                                              # a sofa back at the left
        d.rounded_rectangle((40, 640, 340, 760), 30, fill=(46, 30, 34, 255))
        # stairs: treads from the bottom step (far, y 880) up to me (near, bottom of frame)
        steps = 9
        for i in range(steps, -1, -1):
            u = i / steps; y = 880 + (CH - 880) * u ** 1.25
            x0 = 330 - 270 * u; x1 = 600 + 240 * u
            yn = 880 + (CH - 880) * ((i + 1) / steps) ** 1.25 if i < steps else CH
            d.rectangle((x0, y, x1, yn), fill=(64, 44, 34, 255) if i % 2 == 0 else (58, 40, 31, 255))       # tread
            d.line((x0, y, x1, y), fill=(92, 66, 48, 255), width=max(2, int(3 + 6 * u)))                    # nosing highlight
        d.rectangle((420, 880, 520, 1600), fill=(80, 34, 40, 80))                                             # runner (worn red carpet)
        for i in range(steps + 1):
            u = i / steps; y = 880 + (CH - 880) * u ** 1.25
            d.rectangle((420 - 120 * u, y, 520 + 120 * u, y + 8 + 20 * u), fill=(96, 36, 40, 255))
    shapes(img, room, blur=1.2)
    def runner(d):                                                                                          # red runner down the middle
        pts = [(420, 880), (520, 880), (640, CH), (300, CH)]
        d.polygon(pts, fill=(90, 32, 38, 255))
        for i in range(10):
            u = i / 9; y = 880 + (CH - 880) * u ** 1.25
            d.line((420 - 120 * u, y, 520 + 120 * u, y), fill=(120, 50, 52, 255), width=max(2, int(2 + 6 * u)))
    shapes(img, runner, blur=1.4)
    _ST_CACHE["s"] = img
    yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)
    _ST_CACHE["v"] = np.clip(1 - (((xx - 560) / 760) ** 2 + ((yy - 760) / 1000) ** 2), 0.22, 1)[..., None]
    return _ST_CACHE

def _st_tree(img, P, t):
    tx, ty, tb = ST_TREE; lp = P.get("lamp", 1.0)
    def tree(d):
        for k in range(5):                                                                                   # tiers of branches
            u0 = k / 5; u1 = (k + 1.25) / 5
            y0 = ty + (tb - ty) * u0; y1 = ty + (tb - ty) * min(1, u1)
            d.polygon([(tx, y0), (tx - 170 * min(1, u1), y1), (tx + 170 * min(1, u1), y1)], fill=(16, 40, 26, 255))
        d.rectangle((tx - 18, tb, tx + 18, tb + 30), fill=(40, 26, 20, 255))
        d.polygon([(tx, ty - 34), (tx + 10, ty - 10), (tx + 34, ty - 8), (tx + 14, ty + 6), (tx + 22, ty + 30), (tx, ty + 16), (tx - 22, ty + 30), (tx - 14, ty + 6), (tx - 34, ty - 8), (tx - 10, ty - 10)], fill=(220, 190, 90, 255))
        for bx, by, bw, bh, col in ((600, 820, 70, 50, (120, 30, 40)), (800, 830, 60, 46, (40, 80, 120)), (860, 800, 50, 70, (150, 130, 50))):   # opened boxes
            d.rectangle((bx - bw / 2, by - bh, bx + bw / 2, by), fill=col + (255,))
            d.polygon([(bx - bw / 2, by - bh), (bx - bw / 2 - 20, by - bh - 26), (bx + bw / 2 - 30, by - bh - 30), (bx + bw / 2, by - bh)], fill=tuple(int(c * 0.7) for c in col) + (255,))   # flap open
        r = __import__("random").Random(77)
        for k in range(26):                                                                                  # torn paper on the floor
            x = r.uniform(400, 900); y = r.uniform(800, 880); s = r.uniform(10, 26)
            col = r.choice(((170, 40, 50), (40, 110, 70), (200, 180, 80), (190, 190, 200)))
            d.polygon([(x, y), (x + s, y + r.uniform(-6, 6)), (x + s * 0.6, y + s * 0.5), (x - s * 0.2, y + s * 0.4)], fill=col + (255,))
    shapes(img, tree, blur=1.3)
    rng = np.random.default_rng(1225)
    for i in range(44):                                                                                      # twinkling lights
        u = rng.uniform(0.08, 1.0); yy = ty + (tb - ty) * u; xx = tx + rng.uniform(-1, 1) * 160 * u
        tw = 0.55 + 0.45 * math.sin(t * (1.6 + rng.uniform(0, 2.2)) + i)
        glow(img, xx, yy, 7, [(255, 80, 60), (255, 200, 80), (80, 200, 255), (120, 255, 120), (255, 240, 200)][i % 5], 1.25 * lp * tw)
    glow(img, tx, ty, 26, (255, 230, 150), 0.6 * lp)
    glow(img, tx, (ty + tb) / 2, 380, (255, 170, 110), 0.22 * lp, sy=1.1)
    glow(img, 500, 1150, 520, (255, 150, 90), 0.10 * lp, sy=1.2)                                               # spill up the stairs

def _st_fig(img, P, t):
    s = eio_(P.get("sit", 0.0))
    if s < 0.02: return
    fx, fb = ST_FIG; tu = eio_(P.get("turn", 0.0)); sm = eio_(P.get("smile", 0.0))
    work = P.get("rip", 0.0) * (0.5 + 0.5 * math.sin(t * 2 * math.pi / ST_RIP))
    grey, dk = (110, 112, 118, 255), (40, 42, 48, 255)
    hx, hy = fx + 6, fb - 420                                                                                # head far too high for a sitter
    def body(d):
        d.polygon([(fx - 110, fb), (fx - 70, fb - 250), (fx - 36, fb - 360), (fx + 40, fb - 360), (fx + 80, fb - 250), (fx + 120, fb)], fill=dk)   # hunched back
        for k in range(7):                                                                                   # spine bumps
            y = fb - 340 + k * 40 + (3 if k % 2 else -2); w_ = 15 - k * 1.2                                  # knobbly vertebrae: wide flat ridges, not round 'buttons'
            d.polygon([(fx - w_, y), (fx + 1, y - 7), (fx + w_ + 2, y), (fx + 1, y + 6)], fill=(88, 90, 98, 255))
        for sd in (-1, 1):                                                                                   # shoulder blades: angular wings pointing in, so the hunch reads as a BACK
            d.polygon([(fx + sd * 18, fb - 338), (fx + sd * 78, fb - 326), (fx + sd * 62, fb - 248), (fx + sd * 26, fb - 290)], fill=(56, 58, 64, 255))
            d.line((fx + sd * 20, fb - 336, fx + sd * 60, fb - 252), fill=(34, 36, 40, 255), width=3)
        for sd in (-1, 1):                                                                                   # elbows working out to the sides
            ex = fx + sd * (130 + 30 * work); ey = fb - 220 - 40 * work
            d.line((fx + sd * 50, fb - 320, ex, ey), fill=dk, width=26); d.line((ex, ey, fx + sd * 40, fb - 120), fill=dk, width=22)
            d.ellipse((ex - 16, ey - 16, ex + 16, ey + 16), fill=dk)
        d.ellipse((hx - 50, hy - 64, hx + 50, hy + 60), fill=grey if tu > 0.5 else (70, 72, 78, 255))        # head (back of it, or its face)
        cr = (210, 180, 70, 255)                                                                             # paper cracker crown
        d.polygon([(hx - 46, hy - 46), (hx - 34, hy - 92), (hx - 16, hy - 60), (hx, hy - 98), (hx + 16, hy - 60), (hx + 34, hy - 92), (hx + 46, hy - 46)], fill=cr)
        if tu > 0.5:
            for sd in (-1, 1):
                d.ellipse((hx + sd * 20 - 13, hy - 18, hx + sd * 20 + 13, hy + 8), fill=(6, 6, 8, 255))
                d.ellipse((hx + sd * 20 - 3, hy - 9, hx + sd * 20 + 3, hy - 3), fill=(240, 236, 224, 255))  # pinprick eyes, on me
            w = 16 + 30 * sm
            d.arc((hx - w, hy + 8 - 10 * sm, hx + w, hy + 40 + 6 * sm), 15, 165, fill=(18, 18, 22, 255), width=5)
            if sm > 0.4:
                for k in range(-3, 4): d.line((hx + k * w / 4.2, hy + 36 + 3 * sm, hx + k * w / 4.2, hy + 44 + 4 * sm), fill=(200, 196, 184, 255), width=3)
        else:
            for sd in (-1, 1): d.ellipse((hx + sd * 50 - 10, hy - 14, hx + sd * 50 + 8, hy + 18), fill=(62, 64, 70, 255))   # ears, from behind
            for k in range(-5, 6):                                                                           # lank strands hanging from under the crown: the BACK of a head
                x0 = hx + k * 8.5; sway = 3 * math.sin(t * 0.9 + k)
                d.line((x0, hy - 44, x0 + k * 1.5 + sway, hy + 58 + 10 * (1 - abs(k) / 5)), fill=(30, 30, 34, 255), width=4)
            d.line((hx - 46, hy - 46, hx + 46, hy - 46), fill=(170, 140, 50, 255), width=4)                     # crown's glued seam at the back
    shapes(img, body, alpha=s, blur=1.5)
    glow(img, hx + 50, hy, 70, (255, 160, 100), 0.10 * s * P.get("lamp", 1.0))                               # tree light on its cheek
    if P.get("rip", 0.0) > 0.02:
        particles(img, t, "dust", 16, (fx - 200, fb - 260, fx + 200, fb - 20), seed=771, col=(220, 120, 110), s=0.55 * P["rip"])   # paper bits
        particles(img, t, "dust", 10, (fx - 200, fb - 260, fx + 200, fb - 20), seed=772, col=(140, 230, 150), s=0.45 * P["rip"])

def _st_box(img, P, t):
    bx, by = ST_BOX
    def box(d):
        d.rectangle((bx - 46, by - 60, bx + 46, by), fill=(170, 36, 46, 255))
        d.rectangle((bx - 7, by - 60, bx + 7, by), fill=(230, 210, 120, 255)); d.rectangle((bx - 46, by - 36, bx + 46, by - 26), fill=(230, 210, 120, 255))
        d.ellipse((bx - 24, by - 78, bx - 2, by - 58), outline=(230, 210, 120, 255), width=5); d.ellipse((bx + 2, by - 78, bx + 24, by - 58), outline=(230, 210, 120, 255), width=5)
        d.polygon([(bx + 46, by - 34), (bx + 86, by - 44), (bx + 92, by - 18), (bx + 52, by - 10)], fill=(236, 232, 220, 255))   # name tag
        d.line((bx + 58, by - 30, bx + 82, by - 34), fill=(60, 60, 70, 255), width=2); d.line((bx + 60, by - 22, bx + 78, by - 25), fill=(60, 60, 70, 255), width=2)
    shapes(img, box, blur=1.1)
    tg = P.get("tag", 0.0)
    glow(img, bx + 70, by - 28, 10, (255, 250, 230), (0.25 + 0.9 * tg) * P.get("lamp", 1.0))

def _st_kid(img, P, t):
    a = eio_(P.get("kid", 0.0)); bob = 5 * math.sin(t * 2 * math.pi / 3.4) * (1 - a)
    hx, hy = 250, 1210 + bob - 30 * a
    def kid(d):
        d.rounded_rectangle((-40, hy + 90, 360, CH + 40), 90, fill=(150, 30, 40, 255))                      # red pyjamas
        for k in range(14):                                                                                  # snowflake print
            x = -10 + (k * 71) % 360; y = hy + 140 + (k * 53) % 300
            d.line((x - 8, y, x + 8, y), fill=(220, 220, 230, 255), width=3); d.line((x, y - 8, x, y + 8), fill=(220, 220, 230, 255), width=3)
        d.ellipse((hx - 120, hy - 130, hx + 120, hy + 120), fill=(214, 160, 130, 255))                      # face, cheek on my shoulder
        d.chord((hx - 132, hy - 150, hx + 132, hy + 30), 180, 360, fill=(70, 44, 30, 255))                    # messy hair
        for k in range(7): d.polygon([(hx - 120 + k * 38, hy - 70), (hx - 100 + k * 38, hy - 40), (hx - 80 + k * 38, hy - 72)], fill=(70, 44, 30, 255))
        d.ellipse((hx + 50, hy + 10, hx + 96, hy + 46), fill=(232, 140, 130, 255))                          # rosy cheek
        if a < 0.5:
            for sd in (-1, 1): d.arc((hx + sd * 44 - 22, hy - 10, hx + sd * 44 + 22, hy + 14), 10, 170, fill=(70, 40, 34, 255), width=5)   # shut eyes
            d.ellipse((hx - 10, hy + 54, hx + 12, hy + 70), fill=(120, 50, 50, 255))                         # mouth open, asleep
        else:
            for sd in (-1, 1):
                d.ellipse((hx + sd * 44 - 15, hy - 14, hx + sd * 44 + 15, hy + 14), fill=(40, 28, 24, 255))
                d.ellipse((hx + sd * 44 - 4, hy - 8, hx + sd * 44 + 3, hy - 1), fill=(255, 250, 240, 255))
            d.arc((hx - 36, hy + 30, hx + 36, hy + 80), 20, 160, fill=(120, 40, 40, 255), width=6)           # grin
            d.rounded_rectangle((hx + 2, hy + 20, hx + 26, hy + 110), 12, fill=(214, 160, 130, 255))         # finger at his lips
        # plush reindeer under his arm
        d.ellipse((240, hy + 200, 380, hy + 330), fill=(140, 96, 60, 255)); d.ellipse((300, hy + 150, 400, hy + 240), fill=(150, 104, 66, 255))
        d.ellipse((380, hy + 186, 404, hy + 208), fill=(220, 40, 40, 255))
        for sd in (-1, 1): d.line((340 + sd * 20, hy + 160, 330 + sd * 40, hy + 100), fill=(110, 80, 50, 255), width=7)
    shapes(img, kid, blur=1.6)
    lp = P.get("lamp", 1.0)
    add_layer(img, lambda d: d.arc((hx - 132, hy - 150, hx + 132, hy + 110), 280, 20, fill=(255, 170, 110), width=7), (0.35 + 0.45 * P.get("hook", 0.0)) * lp, blur=3)   # tree-light rim

def sc_stairtop(P, t):
    C = _st_static()
    img = C["s"].copy()
    _st_tree(img, P, t)
    _st_fig(img, P, t)
    _st_box(img, P, t)
    glow(img, 190, 400, 160, (110, 140, 220), 0.10)                                                            # window cold light
    particles(img, t, "dust", 30, (300, 300, 900, 1000), seed=773, col=(255, 200, 150), s=0.22 * P.get("lamp", 1.0))
    def rail(d):                                                                                            # banister, right FG
        d.line((900, 980, 640, CH), fill=(30, 20, 16, 255), width=36)
        for k in range(5):
            x = 690 + k * 52; y0 = 1000 + (900 - x) * -1.9 + 0
            d.rectangle((x, max(900, 1600 - (x - 640) * 2.3), x + 18, CH), fill=(36, 24, 18, 255))
    shapes(img, rail, blur=5.0)
    _st_kid(img, P, t)
    fog(img, t, 0.03, col=(150, 120, 110), speed=4)
    img *= C["v"]
    return img

SCENES["stairtop"] = sc_stairtop

# ------------------------------------------------------------------ whiteout (2026-12-25 16:29 run, Reel 78 "Whiteout")
# SIDE VIEW of a blizzard field on the walk up from a drifted-shut road. ONE motivated source: Mom's oil lantern, held out ahead
# of her (right), swinging on a pendulum; everything else is blue-grey whiteout. Far up the hill (top right) the farmhouse window is
# a tiny warm dot (the goal, not a light on us). Mom walks uphill to the right with my baby brother bundled on her chest: BOTH
# hands busy (lantern + bundle). I'm roped to her belt (rope 1, forward). Rope 2 runs from the back of MY belt into the white at
# the left, where a tall grey shape leans out of the haze holding the other end.
# Params: walk (0..1 stride/bob + fence posts scrolling), tugf (forward rope double-tug amplitude), mytug (my two tugs back on rope 1),
#   rope2 (0..1 the back rope exists), tautb (0 slack on the snow .. 1 snapped taut), tugb (back rope double-tug amplitude, jerks me
#   left), shape (0..1 the grey shape in the haze), lean (0..1 it leans toward us), whisper (Mom's head tips back + breath), lamp.
# Tugs run on a 2.2 s local clock: two pulses at 0.25 s and 0.60 s (the ritual: "still there?"), so they land on known frames for sfx.
WO_ME = (360, 1258)                  # my feet (x, ground y)
WO_MOM = (650, 1229)                 # Mom's feet
WO_SHAPE = (60, 1300)               # grey shape's feet (in the haze, left)
WO_TUG = 2.2
_WO_CACHE = {}

def _wo_ground(x):
    return 1294 - 0.10 * x

def _wo_tug(tl, amp):
    if amp <= 0.001: return 0.0
    ph = tl % WO_TUG
    return amp * (math.exp(-((ph - 0.25) / 0.06) ** 2) + math.exp(-((ph - 0.60) / 0.06) ** 2))

def _wo_static():
    if "s" in _WO_CACHE: return _WO_CACHE
    img = canvas((52, 60, 82), (120, 128, 150))
    def land(d):
        d.polygon([(0, _wo_ground(0) - 260), (300, _wo_ground(300) - 330), (620, 560), (900, 470), (900, 900), (0, 1000)], fill=(96, 104, 128, 255))   # far hill
        d.polygon([(0, _wo_ground(0)), (CW, _wo_ground(CW)), (CW, CH), (0, CH)], fill=(150, 158, 182, 255))                                         # snow field
        for k in range(9):                                                                                                                   # drift ridges
            y0 = _wo_ground(0) + 60 + k * 36
            d.arc((-200 + k * 40, y0 - 30, 1100 - k * 20, y0 + 40), 190, 350, fill=(170, 178, 200, 255), width=3)
    shapes(img, land, blur=2.0)
    def house(d):                                                                                                                        # farmhouse far up the hill
        d.polygon([(760, 520), (800, 488), (842, 520), (842, 560), (760, 560)], fill=(70, 74, 92, 255))
        d.rectangle((790, 528, 806, 544), fill=(255, 200, 120, 255))
    shapes(img, house, blur=1.6)
    glow(img, 798, 536, 14, (255, 190, 110), 0.55)
    _WO_CACHE["s"] = img
    yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)
    _WO_CACHE["v"] = np.clip(1.08 - (((xx - 470) / 820) ** 2 + ((yy - 1000) / 1150) ** 2), 0.30, 1)[..., None]
    h = np.clip((420 - xx) / 420, 0, 1) ** 1.3                                                                                            # whiteout haze, thickest at the left
    _WO_CACHE["haze"] = (0.62 * h * np.clip(1 - np.abs(yy - 1150) / 900, 0.35, 1))[..., None]
    rng = np.random.default_rng(1226)
    _WO_CACHE["streaks"] = (rng.uniform(0, 1, 160), rng.uniform(0, CH, 160), rng.uniform(0.5, 1.6, 160))
    return _WO_CACHE

def _wo_blizzard(img, t, near, s=1.0):
    xs, ys, sp = _WO_CACHE["streaks"]; idx = range(0, 160, 2) if near else range(1, 160, 2)
    v = 900 if near else 380; ln = 46 if near else 18; w = 3 if near else 2
    def draw(d):
        for i in idx:
            x = (xs[i] * (CW + 300) - t * v * sp[i]) % (CW + 300) - 150; y = ys[i] + 40 * math.sin(t * 1.7 * sp[i] + i)
            L = ln * sp[i]; c = int(150 + 70 * sp[i] / 1.6)
            d.line((x, y, x + L, y - L * 0.18), fill=(c, c + 4, min(255, c + 16)), width=w)
    add_layer(img, draw, (0.55 if near else 0.40) * s, blur=1.4 if near else 1.0)

def _wo_fence(img, t, walk):
    off = (t * 46 * walk) % 150
    def fence(d):
        for k in range(-1, 8):
            x = k * 150 - off + 40; gy = _wo_ground(x) - 70
            d.rectangle((x - 5, gy - 110, x + 5, gy + 10), fill=(70, 74, 90, 255))
            for j in range(4): d.line((x + 10 + j * 30, gy - 70, x + 18 + j * 30, gy + 6), fill=(80, 84, 100, 255), width=4)   # slats, half buried
        d.line((-20, _wo_ground(-20) - 150, CW + 20, _wo_ground(CW + 20) - 150), fill=(62, 66, 82, 255), width=3)                 # top wire
    shapes(img, fence, alpha=0.75, blur=2.4)

def _wo_shape(img, P, t, tb):
    s = eio_(P.get("shape", 0.0))
    if s < 0.02: return None
    fx, fy = WO_SHAPE; ln = eio_(P.get("lean", 0.0)); jerk = 10 * tb
    hx, hy = fx + 40 + 70 * ln + jerk, fy - 560 + 40 * ln
    hand = (fx + 115 + 30 * ln + jerk, fy - 200 + 10 * ln)
    grey = (66, 70, 84, 255)
    def body(d):
        d.polygon([(fx - 46, fy), (fx - 30, fy - 300), (hx - 34, hy + 70), (hx + 40, hy + 66), (fx + 50, fy - 300), (fx + 44, fy)], fill=grey)
        d.line((fx - 30, fy, fx - 40, fy + 6), fill=grey, width=18); d.line((fx + 40, fy, fx + 52, fy + 6), fill=grey, width=18)
        d.ellipse((hx - 34, hy - 44, hx + 34, hy + 44), fill=grey)                                                                          # small head
        d.line((hx + 20, hy + 80, hand[0] - 20, hand[1] - 130), fill=grey, width=16); d.line((hand[0] - 20, hand[1] - 130, hand[0], hand[1]), fill=grey, width=14)  # long arm, elbow bent
        for k in range(4): d.line((hand[0], hand[1], hand[0] + 16 + k * 4, hand[1] + 8 + k * 8), fill=grey, width=6)                    # long fingers round the rope
        d.line((hx - 30, hy + 80, fx - 70, fy - 190), fill=grey, width=14)                                                                 # other arm hanging, too long
        for sd in (-1, 1): d.ellipse((hx + 10 + sd * 13 - 5, hy - 10, hx + 10 + sd * 13 + 5, hy), fill=(14, 14, 18, 255))                    # two dark eyes
    shapes(img, body, alpha=s, blur=2.2)
    return hand

def _wo_rope(d, pts, col=(110, 86, 56, 255), w=7):
    d.line(pts, fill=col, width=w, joint="curve")

def _wo_mom(img, P, t, lamp):
    fx, fy = WO_MOM; wk = P.get("walk", 0.0)
    bob = 7 * abs(math.sin(t * 2 * math.pi / 1.1)) * wk
    wh = eio_(P.get("whisper", 0.0))
    top = fy - 470 - bob
    hx, hy = fx + 6 - 18 * wh, top + 40
    coat = (28, 30, 40, 255)
    sw = 0.32 * math.sin(t * 2.5)                                                                                                  # lantern pendulum
    hand = (fx + 150, fy - 270 - bob)
    lx, ly = hand[0] + 62 * math.sin(sw), hand[1] + 62 * math.cos(sw)
    step = math.sin(t * 2 * math.pi / 1.1) * wk
    def body(d):
        d.line((fx - 20, fy - 200 - bob, fx - 30 - 30 * step, fy), fill=(20, 20, 28, 255), width=30)                                   # legs
        d.line((fx + 20, fy - 200 - bob, fx + 30 + 30 * step, fy - 4), fill=(20, 20, 28, 255), width=30)
        d.polygon([(fx - 70, fy - 150 - bob), (fx - 50, top + 90), (fx + 56, top + 90), (fx + 80, fy - 150 - bob)], fill=coat)           # long coat
        d.ellipse((hx - 46, hy - 52, hx + 46, hy + 50), fill=coat)                                                                        # hooded head
        d.ellipse((hx + 14, hy - 26, hx + 50, hy + 30), fill=(150, 110, 96, 255))                                                         # sliver of face (profile)
        d.line((fx + 30, top + 110, hand[0], hand[1]), fill=coat, width=24)                                                               # lantern arm out ahead
        d.ellipse((fx - 6, top + 120, fx + 96, top + 220), fill=(92, 120, 150, 255))                                                     # baby bundle (blue blanket) on her chest
        d.ellipse((fx + 44, top + 116, fx + 90, top + 160), fill=(200, 160, 140, 255))                                                    # baby's little face
        d.line((fx - 40, top + 120, fx + 70, top + 210), fill=coat, width=22)                                                             # other arm wrapped round the bundle
        d.line((hand[0], hand[1], lx, ly - 20), fill=(30, 30, 30, 255), width=3)                                                          # lantern bail
        d.rectangle((lx - 18, ly - 22, lx + 18, ly + 26), fill=(60, 44, 24, 255))
        d.rectangle((lx - 13, ly - 14, lx + 13, ly + 18), fill=(255, 210, 130, 255))
    shapes(img, body, blur=1.4)
    glow(img, lx, ly, 22, (255, 220, 150), 1.1 * lamp)
    glow(img, lx, ly, 170, (255, 170, 90), 0.40 * lamp)
    glow(img, lx - 120, ly + 160, 300, (255, 160, 90), 0.12 * lamp, sy=0.5)                                                          # warm pool on the snow
    add_layer(img, lambda d: d.arc((hx - 46, hy - 52, hx + 46, hy + 50), 300, 60, fill=(255, 180, 110), width=6), 0.6 * lamp, blur=2.5)   # lantern rim on her hood
    glow(img, hx + 70, hy + 20 - 6 * wh, 26 + 20 * wh, (200, 210, 230), (0.10 + 0.20 * wh) * (0.6 + 0.4 * math.sin(t * 2.2)))      # breath
    return (fx - 40, fy - 210 - bob)                                                                                                   # her belt (rope 1 end)

def _wo_me(img, P, t, tf, tb, lamp):
    fx, fy = WO_ME; wk = P.get("walk", 0.0)
    bob = 5 * abs(math.sin(t * 2 * math.pi / 0.8 + 0.6)) * wk
    jx = 16 * tf - 22 * tb                                                                                                          # yanked by whichever rope tugs
    my = eio_(min(1.0, P.get("_mytug", 0.0)))
    top = fy - 300 - bob
    cx = fx + jx * 0.6
    suit = (150, 52, 44, 255)
    step = math.sin(t * 2 * math.pi / 0.8) * wk
    belt_f, belt_b = (cx + 34 + jx * 0.4, fy - 140 - bob), (cx - 34 + jx * 0.4, fy - 140 - bob)
    mit = (cx + 78 + jx * 0.4 - 30 * my, fy - 156 - bob)
    def body(d):
        d.line((cx - 14, fy - 110, cx - 20 - 18 * step, fy), fill=(110, 36, 34, 255), width=30)
        d.line((cx + 14, fy - 110, cx + 20 + 18 * step, fy - 3), fill=(110, 36, 34, 255), width=30)
        d.rounded_rectangle((cx - 50, top + 90, cx + 54, fy - 90), 40, fill=suit)                                                       # puffy snowsuit
        d.rectangle((cx - 52, fy - 150 - bob, cx + 56, fy - 132 - bob), fill=(40, 30, 26, 255))                                         # belt
        d.ellipse((cx - 50, top, cx + 52, top + 104), fill=suit)                                                                           # hood
        d.ellipse((cx + 4, top + 26, cx + 46, top + 80), fill=(196, 150, 126, 255))                                                     # face peeking out (profile)
        d.ellipse((cx + 30, top + 42, cx + 38, top + 52), fill=(20, 16, 16, 255))                                                        # eye
        d.line((cx + 10, top + 120, mit[0], mit[1]), fill=suit, width=22)                                                                  # arm to the rope
        d.ellipse((mit[0] - 15, mit[1] - 15, mit[0] + 15, mit[1] + 15), fill=(230, 200, 60, 255))                                       # yellow mitten on rope 1
    shapes(img, body, blur=1.3)
    add_layer(img, lambda d: d.arc((cx - 50, top, cx + 52, top + 104), 290, 70, fill=(255, 170, 100), width=5), 0.45 * lamp, blur=2.5)
    glow(img, cx + 70, top + 50, 22, (200, 210, 230), 0.12 * (0.6 + 0.4 * math.sin(t * 2.6 + 1)))                                    # breath
    return belt_f, belt_b, mit

def sc_whiteout(P, t):
    C = _wo_static()
    img = C["s"].copy()
    tl = P.get("_tl"); tl = t if tl is None else tl; lamp = P.get("lamp", 1.0)
    tf = _wo_tug(tl, P.get("tugf", 0.0)); tb = _wo_tug(tl, P.get("tugb", 0.0))
    P = dict(P); P["_mytug"] = _wo_tug(tl - 0.9, P.get("mytug", 0.0)) * 1.2
    _wo_blizzard(img, t, False)
    _wo_fence(img, t, P.get("walk", 0.0))
    hand = _wo_shape(img, P, t, tb)
    rb = P.get("rope2", 0.0)
    img[:] = img * (1 - C["haze"]) + np.array((200, 206, 222), np.float32) / 255 * C["haze"]                                           # the whiteout swallows the left
    mb = _wo_mom(img, P, t, lamp)
    bf, bb, mit = _wo_me(img, P, t, tf, tb, lamp)
    sag = 34 * (1 - min(1, tf * 1.5 + P.get("_mytug", 0.0)))                                                                            # rope 1 sags, snaps straight on a tug
    shapes(img, lambda d: _wo_rope(d, [bf, ((bf[0] + mb[0]) / 2, (bf[1] + mb[1]) / 2 + sag), mb]), blur=1.0)
    if rb > 0.02:
        ta = eio_(P.get("tautb", 0.0)); end = hand if hand else (-30, 1150)
        g0 = _wo_ground(bb[0] - 120) + 6; g1 = _wo_ground(-30) + 8
        slack = [bb, (bb[0] - 60, g0 - 10), (bb[0] - 160, g0 + 4), (-30, g1)]
        taut = [bb, (bb[0] + (end[0] - bb[0]) * 0.33, bb[1] + (end[1] - bb[1]) * 0.33 + 6 * (1 - tb)),
                (bb[0] + (end[0] - bb[0]) * 0.66, bb[1] + (end[1] - bb[1]) * 0.66 + 4 * (1 - tb)), end]
        pts = [(a[0] + (b[0] - a[0]) * ta, a[1] + (b[1] - a[1]) * ta) for a, b in zip(slack, taut)]
        shapes(img, lambda d: _wo_rope(d, pts, col=(96, 76, 52, 255), w=8), alpha=rb, blur=1.0)
        if ta > 0.5:                                                                                                                       # fibres catch the lantern a little
            add_layer(img, lambda d: d.line(pts[:2], fill=(255, 190, 120), width=2), 0.35 * lamp * ta, blur=1.2)
    _wo_blizzard(img, t, True)
    particles(img, t, "snow", 20, (0, 900, CW, CH), seed=781, col=(255, 200, 150), s=0.25 * lamp)
    fog(img, t, 0.05, col=(170, 180, 210), speed=30)
    img *= C["v"]
    return img

SCENES["whiteout"] = sc_whiteout


# ------------------------------------------------------------------ firstfoot (2026-12-25 22:29 run, Reel 79 "First Foot", New Year's Eve)
# The dark front hall at midnight on New Year's Eve, seen from the bottom stair at kid height. Straight ahead, down the hall: the front
# door with a tall frosted half-glass; outside, fireworks bloom over the snowy street and Dad stands on the porch as a silhouette in the
# glass, a lump of coal in his right hand (the Scottish "first foot": he must be the first one in after midnight). ONE motivated source:
# the firework light through that glass, colour-cycling and pulsing down the hall floor. Near right: the cellar door in the right wall,
# side-on, with a dark gap under it. FG: a blurred newel post + banister on the left (depth).
# Params: dad (0..1 Dad's silhouette in the glass), watch (0..1 he lifts his left wrist to read his watch = he's still waiting out
#   there), knock (1 = the CELLAR door jolts three slow knocks on the FF_KNOCK clock, shot-local; sfx 'slowknock3' uses the same clock),
#   fingers (0..1 long grey fingers slide out of the gap under the cellar door), coal (0..1 they push a lump of coal out onto the boards),
#   eyes (0..1 two pinprick eyes low in the gap), fw (firework intensity), lamp.
FF_GLASS = (342, 560, 558, 880)
FF_KNOCK = (0.30, 1.00, 1.70)      # three slow knocks inside each 2.6 s cycle
FF_CYC = 2.6
FF_CELLAR = [(690, 300), (885, 160), (885, 1560), (690, 1330)]   # cellar door polygon (near edge on the right)
_FF_CACHE = {}

def _ff_knock(tl):
    ph = tl % FF_CYC; v = 0.0
    for c in FF_KNOCK:
        dt = ph - c
        if 0 <= dt < 0.25: v = max(v, math.exp(-dt / 0.06))
    return v

def _ff_fw(t):
    """Firework light (r, g, b, level): a burst every ~1.1 s with a hue from a fixed table, fast attack, slow decay, + a soft base."""
    hues = [(255, 120, 90), (120, 200, 255), (255, 210, 110), (200, 120, 255), (120, 255, 170), (255, 150, 200)]
    col = np.zeros(3, np.float32); lv = 0.0
    for k in range(int(t / 1.1) - 2, int(t / 1.1) + 1):
        if k < 0: continue
        t0 = k * 1.1 + 0.37 * ((k * 7) % 3)
        dt = t - t0
        if dt < 0: continue
        a = (1 - math.exp(-dt / 0.05)) * math.exp(-dt / 0.55)
        col += np.array(hues[k % len(hues)], np.float32) * a; lv += a
    return (col / max(lv, 1e-3)), min(1.0, lv)

def _ff_static():
    if "s" in _FF_CACHE: return _FF_CACHE
    img = canvas((16, 16, 20), (24, 22, 24))
    x0, y0, x1, y1 = FF_GLASS
    def hall(d):
        d.polygon([(0, 0), (300, 470), (300, 1190), (0, 1600)], fill=(22, 22, 28, 255))                 # left wall
        d.polygon([(900, 0), (600, 470), (600, 1190), (900, 1600)], fill=(20, 20, 26, 255))             # right wall
        d.rectangle((300, 470, 600, 1190), fill=(26, 26, 32, 255))                                       # end wall
        d.polygon([(0, 1600), (300, 1190), (600, 1190), (900, 1600)], fill=(34, 28, 24, 255))           # floorboards
        for k in range(-6, 7): d.line((450 + k * 25, 1190, 450 + k * 120, 1600), fill=(24, 20, 18, 255), width=3)
        d.rectangle((322, 520, 578, 1190), fill=(40, 30, 26, 255))                                       # the front door
        d.rectangle((x0 - 10, y0 - 10, x1 + 10, y1 + 10), fill=(52, 40, 34, 255))                        # glass frame
        for (a, b) in ((920, 1030), (1060, 1170)): d.rectangle((352, a, 548, b), outline=(30, 22, 20, 255), width=6)
        d.ellipse((540, 960, 562, 982), fill=(150, 126, 80, 255))                                        # brass knob
        d.rectangle((330, 1176, 570, 1192), fill=(60, 50, 40, 255))                                      # doormat edge
        for k in range(4): d.line((90 + k * 50, 500 + k * 40, 90 + k * 50, 860 + k * 50), fill=(30, 30, 38, 255), width=4)  # frame edges
        d.polygon([(80, 520), (230, 600), (230, 860), (80, 830)], fill=(28, 28, 36, 255))                # a picture frame on the left wall
        d.polygon(FF_CELLAR, fill=(46, 36, 30, 255))                                                     # the cellar door, side-on
        d.polygon([(706, 340), (868, 220), (868, 760), (706, 800)], outline=(34, 26, 22, 255), width=8)
        d.polygon([(706, 870), (868, 840), (868, 1420), (706, 1250)], outline=(34, 26, 22, 255), width=8)
        d.ellipse((704, 860, 730, 900), fill=(140, 116, 76, 255))                                        # its knob
    shapes(img, hall, blur=1.2)
    _FF_CACHE["s"] = img
    out = canvas((8, 8, 22), (40, 40, 60))
    def street(d):
        d.polygon([(0, 800), (CW, 780), (CW, CH), (0, CH)], fill=(140, 146, 170, 255))                   # snowy porch + street
        for k in range(0, CW, 90): d.rectangle((k + 20, 700, k + 70, 800), fill=(24, 22, 34, 255))        # houses over the road
        d.rectangle((0, 770, CW, 790), fill=(30, 30, 44, 255))
    shapes(out, street, blur=3.0)
    _FF_CACHE["out"] = out
    yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)
    _FF_CACHE["v"] = np.clip(1 - (((xx - 470) / 760) ** 2 + ((yy - 860) / 1000) ** 2), 0.2, 1)[..., None]
    return _FF_CACHE

def _ff_dad(out, P, t, fc, fl):
    a = eio_(P.get("dad", 0.0))
    if a < 0.02: return
    w = eio_(P.get("watch", 0.0))
    cx, top = 452 + 4 * math.sin(t * 0.7), 660
    dk = (6, 6, 10, 255)
    hx, hy = cx + 96, top + 30                                                                            # coal hand, held up by his shoulder
    def sil(d):
        d.ellipse((cx - 40, top, cx + 40, top + 92), fill=dk)                                             # head
        d.chord((cx - 46, top - 16, cx + 46, top + 46), 180, 360, fill=dk)                                # winter hat
        d.ellipse((cx - 12, top - 34, cx + 12, top - 10), fill=dk)                                        # pompom
        d.rounded_rectangle((cx - 92, top + 92, cx + 92, top + 420), 46, fill=dk)                         # coat shoulders
        d.line((cx + 80, top + 130, cx + 112, top + 90), fill=dk, width=32)                               # right arm bent up
        d.line((cx + 112, top + 90, hx, hy + 18), fill=dk, width=28)
        ex, ey = cx - 20 + 10 * w, top + 250 - 170 * w                                                    # left wrist up to his face
        d.line((cx - 80, top + 130, cx - 96, top + 230 - 60 * w), fill=dk, width=32)
        d.line((cx - 96, top + 230 - 60 * w, ex, ey), fill=dk, width=28)
    shapes(out, sil, alpha=a, blur=2.2)
    add_layer(out, lambda d: d.arc((cx - 42, top - 2, cx + 42, top + 94), 200, 340, fill=tuple(int(c) for c in fc), width=5), 0.5 * fl * a, blur=2)
    # the lump of coal held up in his fist, against the bright sky: dark lump + firework glints
    K = 1.6                                                                                                # 12-26 18:29: coal 1.6x (was a speck at phone size)
    shapes(out, lambda d: d.polygon([(hx - 24 * K, hy + 4 * K), (hx - 10 * K, hy - 20 * K), (hx + 16 * K, hy - 18 * K), (hx + 26 * K, hy + 4 * K), (hx + 8 * K, hy + 22 * K), (hx - 18 * K, hy + 18 * K)], fill=(2, 2, 4, 255)), alpha=a, blur=1.2)
    glow(out, hx + 8, hy - 16, 7, fc, 1.3 * fl * a); glow(out, hx - 14, hy - 3, 4, fc, 0.8 * fl * a); glow(out, hx + 20, hy + 8, 3, fc, 0.6 * fl * a)
    if w > 0.3: glow(out, cx - 20 + 10 * w, top + 250 - 170 * w, 4, (200, 230, 255), 0.7 * w * a)        # his watch face catches the light

def _ff_fingers(img, P, t, fc, fl):
    f = eio_(P.get("fingers", 0.0)); c = eio_(P.get("coal", 0.0))
    if f < 0.02 and c < 0.02: return
    grey, dk, nail = (118, 122, 128, 255), (20, 22, 26, 255), (190, 188, 180, 255)
    def hand(d):
        for j in range(4):                                                                                # four long knuckled fingers out of the gap
            u = 0.14 + 0.15 * j                                                                           # 12-26 19:29: tighter, 4th finger off the frame edge
            bx, by = 690 + (885 - 690) * u, 1334 + (1566 - 1334) * u
            L = (190 + 36 * (j in (1, 2))) * f
            pts = [(bx, by)]
            ang = math.radians(176 + 6 * j)                                                               # pointing left, curling down
            x, y = bx, by
            for seg, bend in ((0.45, 0), (0.33, 22), (0.22, 30)):                                          # knuckles curl down to the boards
                ang += math.radians(bend * f)
                x += math.cos(ang) * L * seg; y -= math.sin(ang) * L * seg
                pts.append((x, y))
            for wdt, col in ((32, dk), (23, grey)):                                                        # 12-26 18:29: thicker, reads at phone size
                d.line(pts, fill=col, width=wdt, joint="curve")
            for (kx, ky) in pts[1:3]: d.ellipse((kx - 12, ky - 10, kx + 12, ky + 10), fill=(104, 108, 114, 255))   # knuckles
            d.ellipse((x - 10, y - 8, x + 10, y + 8), fill=nail)
    if f > 0.02:
        shapes(img, lambda d: d.polygon([(700, 1336), (885, 1560), (885, 1600), (690, 1360)], fill=(1, 1, 2, 255)), blur=3)   # the gap widens
        shapes(img, hand, blur=1.0)
    if c > 0.02:                                                                                          # the coal, pushed out onto the boards
        kx, ky = 700 - 150 * c, 1440 + 30 * c
        shapes(img, lambda d: d.polygon([(kx - 34, ky), (kx - 10, ky - 26), (kx + 26, ky - 18), (kx + 36, ky + 10), (kx + 4, ky + 24), (kx - 26, ky + 18)], fill=(4, 4, 6, 255)), blur=1.2)
        glow(img, kx + 6, ky - 14, 5, fc, 0.9 * fl); glow(img, kx - 14, ky - 4, 3, fc, 0.6 * fl)

def sc_firstfoot(P, t):
    C = _ff_static()
    img = C["s"].copy()
    tl = P.get("_tl"); tl = t if tl is None else tl
    lamp = P.get("lamp", 1.0); fwk = P.get("fw", 1.0)
    fc, fl = _ff_fw(t); fl = (0.35 + 0.65 * fl) * fwk
    x0, y0, x1, y1 = FF_GLASS
    out = C["out"].copy()
    for k in range(int(t / 1.1) - 2, int(t / 1.1) + 1):                                                   # the bursts themselves, high in the glass
        if k < 0: continue
        t0 = k * 1.1 + 0.37 * ((k * 7) % 3); dt = t - t0
        if dt < 0 or dt > 1.6: continue
        bx, by = 380 + (k * 53) % 160, 600 + (k * 31) % 90
        hue = [(255, 120, 90), (120, 200, 255), (255, 210, 110), (200, 120, 255), (120, 255, 170), (255, 150, 200)][k % 6]
        R = 20 + 70 * (1 - math.exp(-dt / 0.3)); fade = math.exp(-dt / 0.5) * fwk
        for j in range(12):
            an = j * math.pi / 6
            glow(out, bx + R * math.cos(an), by + R * math.sin(an) + 18 * dt * dt, 6, hue, 1.5 * fade)   # 12-29 run: 4/1.1 vanished in the frost
        glow(out, bx, by, R * 0.9, hue, 0.38 * fade)
    glow(out, 450, 680, 220, tuple(int(c) for c in fc), 0.30 * fl)                                          # the sky glow
    particles(out, t, "snow", 24, (x0 - 30, y0 - 40, x1 + 30, y1 + 20), seed=791, col=(220, 226, 255), s=0.4)
    _ff_dad(out, P, t, fc, fl)
    frost = cv2.GaussianBlur(out[y0:y1, x0:x1], (0, 0), 2.0)                                               # frosted glass
    img[y0:y1, x0:x1] = frost * 0.85 + 0.03
    shapes(img, lambda d: (d.line(((x0 + x1) / 2, y0, (x0 + x1) / 2, y1), fill=(52, 40, 34, 255), width=10),
                           d.line((x0, (y0 + y1) / 2, x1, (y0 + y1) / 2), fill=(52, 40, 34, 255), width=10)), blur=0.8)
    # the firework light spilling down the hall: a pool on the boards and a wash on both walls (the one source)
    col = tuple(int(c) for c in fc)
    glow(img, 450, 1230, 220, col, 0.48 * fl * lamp, sy=0.35)                                               # 12-26 18:29: pool brighter (stills read near-black at phone size)
    glow(img, 450, 1420, 320, col, 0.22 * fl * lamp, sy=0.45)
    glow(img, 760, 900, 220, col, 0.16 * fl * lamp, sy=2.2)
    shapes(img, lambda d: d.line((690, 300, 690, 1330), fill=tuple(int(min(255, 60 + 0.5 * c)) for c in col) + (255,), width=5), alpha=0.55 * fl * lamp, blur=2.5)   # rim light on the cellar door's near edge                                                 # catches the cellar door
    glow(img, 140, 800, 220, col, 0.06 * fl * lamp, sy=2.0)
    add_layer(img, lambda d: d.polygon([(x0, y1), (x1, y1), (x1 + 120, 1500), (x0 - 120, 1500)], fill=col), 0.05 * fl * lamp, blur=40)
    # the cellar door jolts on the knock clock + cold dark gap under it
    kv = _ff_knock(tl) if P.get("knock", 0.0) > 0.5 else 0.0
    if kv > 0.01:
        jolt = img[150:1570, 680:900].copy()
        img[150:1570, 680 + 0:900] = np.roll(jolt, int(-6 * kv), axis=1)
        glow(img, 790, 860, 80, (255, 255, 255), 0.03 * kv)
        particles(img, tl * 3, "dust", 10, (700, 1300, 880, 1560), seed=793 + int(tl / FF_CYC * 3), col=(180, 170, 160), s=0.5 * kv)   # dust shaken out of the gap
    shapes(img, lambda d: d.line((690, 1334, 885, 1566), fill=(2, 2, 3, 255), width=14), blur=1.5)        # the gap under the cellar door
    e = eio_(P.get("eyes", 0.0))
    if e > 0.02:
        for ex in (770, 806): glow(img, ex, 1430 + (ex - 770) * 0.9, 3.5, (240, 236, 226), 1.2 * e)
    _ff_fingers(img, P, t, fc, fl)
    particles(img, t, "dust", 16, (320, 900, 600, 1300), seed=792, col=col, s=0.18 * fl)
    def fg(d):                                                                                              # newel post + banister, blurred FG
        d.rectangle((0, 900, 70, CH), fill=(40, 28, 20, 255)); d.rectangle((-10, 880, 86, 930), fill=(52, 36, 26, 255))
        d.polygon([(70, 930), (260, 1240), (260, 1270), (70, 965)], fill=(44, 30, 22, 255))
    shapes(img, fg, blur=6.0)
    fog(img, t, 0.025, col=(90, 90, 120), speed=4)
    img *= C["v"]
    return img

SCENES["firstfoot"] = sc_firstfoot


# ------------------------------------------------------------------ carwash (2026-12-25 23:29 run, Reel 80 "Car Wash")
# POV from the back seat, facing MY side window, inside a tunnel car wash at night. ONE motivated warm source: the lobby viewing
# window on the far tunnel wall (left), where Dad stands behind the glass with a coffee in one hand and his phone at his ear (the
# "he's outside" proof, visible in every frame). Everything else in the tunnel is cold blue from the LED strip along the ceiling.
# A huge blue brush sweeps across behind the glass; spray streaks; pink-white foam slides down my window. The impossible thing:
# a long grey hand pressed FLAT on the OUTSIDE of my window, fingers spread, foam smeared away around it.
# Params: hand (0..1 the grey hand on the glass), spread (0..1 fingers spread wider), drag (0..1 the hand slides down, leaving a
#   clear streak), press (amplitude of the press pulses on CWH_T: palm flattens + whitens, sfx 'glasspress' at shot-local 0.30 s),
#   myhand (0..1 my small hand rises to the glass from inside), dadpalm (0..1 Dad's palm flat on the lobby glass), drop (0..1 Dad's
#   coffee falls), mouth (0..1 Dad mouths 'don't'), brush (0..1 brush position right->left, None = slow auto sweep), foam (0..1),
#   lobby (lobby light level).
CWH_T = 2.4                       # press-pulse cycle (shot-local s); pulse at 0.30 s
CW_WIN = [(96, 290), (836, 300), (860, 1030), (70, 1030)]     # my side window (glass quad)
CW_LOBBY = (150, 430, 470, 760)   # lobby viewing window on the far wall
CW_HAND = (600, 640)              # grey palm centre on my glass
_CW_CACHE = {}

def _cw_press(tl, amp):
    if amp <= 0.001: return 0.0
    ph = tl % CWH_T
    return amp * math.exp(-((ph - 0.30) / 0.07) ** 2) + 0.25 * amp * math.exp(-max(0.0, ph - 0.30) * 2.0) * (ph > 0.30)

def _cw_static():
    if "s" in _CW_CACHE: return _CW_CACHE
    tun = canvas((10, 16, 30), (16, 22, 34))
    def walls(d):
        d.rectangle((0, 300, CW, 980), fill=(18, 26, 40, 255))                                     # far wall (wet tile)
        for y in range(330, 980, 46): d.line((0, y, CW, y), fill=(24, 34, 52, 255), width=2)        # tile courses
        for x in range(0, CW, 64): d.line((x, 300, x, 980), fill=(22, 30, 46, 255), width=2)
        d.rectangle((0, 980, CW, 1060), fill=(12, 14, 20, 255))                                      # floor channel
        x0, y0, x1, y1 = CW_LOBBY
        d.rectangle((x0 - 14, y0 - 14, x1 + 14, y1 + 14), fill=(40, 42, 50, 255))                    # window frame
        d.rectangle((x0, y0, x1, y1), fill=(196, 150, 96, 255))                                      # warm lobby behind the glass
        d.rectangle((x0, y1 - 90, x1, y1), fill=(120, 88, 60, 255))                                  # lobby counter / floor
        d.rectangle((x1 - 80, y0 + 40, x1 - 30, y0 + 120), fill=(230, 210, 160, 255))                # vending machine glow
    shapes(tun, walls, blur=1.0)
    glow(tun, (CW_LOBBY[0] + CW_LOBBY[2]) / 2, (CW_LOBBY[1] + CW_LOBBY[3]) / 2, 260, (255, 170, 90), 0.20, sy=0.8)
    add_layer(tun, lambda d: d.line((0, 316, CW, 326), fill=(70, 130, 255), width=10), 0.9, blur=6)      # LED strip
    glow(tun, 450, 320, 520, (60, 110, 230), 0.16, sy=0.25)
    m = Image.new("L", (CW, CH), 0); ImageDraw.Draw(m).polygon(CW_WIN, fill=255)
    mask = cv2.GaussianBlur(np.asarray(m, np.float32) / 255, (0, 0), 2.0)[..., None]
    cab = canvas((8, 8, 12), (5, 5, 8))
    def cabin(d):
        d.polygon([(0, 0), (CW, 0), (CW, 290), (0, 280)], fill=(14, 14, 18, 255))                     # headliner
        d.polygon([(0, 1030), (CW, 1030), (CW, CH), (0, CH)], fill=(12, 12, 16, 255))                 # door panel
        d.rounded_rectangle((120, 1120, 860, 1220), 30, fill=(18, 18, 24, 255))                      # armrest
        d.rounded_rectangle((640, 1070, 760, 1104), 14, fill=(30, 30, 36, 255))                      # door handle
        d.polygon([(0, 260), (70, 290), (60, 1040), (0, 1050)], fill=(10, 10, 14, 255))               # B-pillar edge
        d.polygon([(CW, 280), (836, 300), (860, 1040), (CW, 1050)], fill=(10, 10, 14, 255))           # C-pillar edge
    shapes(cab, cabin, blur=0.8)
    add_layer(cab, lambda d: d.line((70, 1032, 860, 1032), fill=(90, 130, 220), width=4), 0.35, blur=2)    # window-sill rim (LED)
    _CW_CACHE.update(s=tun, mask=mask, cab=cab)
    rng = np.random.default_rng(1225)
    _CW_CACHE["foam"] = (rng.uniform(80, 860, 26), rng.uniform(0, 1, 26), rng.uniform(30, 90, 26), rng.uniform(0.4, 1.0, 26))
    _CW_CACHE["drops"] = (rng.uniform(90, 850, 40), rng.uniform(0, 1, 40), rng.uniform(0.5, 1.5, 40))
    yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)
    _CW_CACHE["v"] = np.clip(1.12 - (((xx - 450) / 760) ** 2 + ((yy - 700) / 1050) ** 2), 0.28, 1)[..., None]
    return _CW_CACHE

def _cw_dad(img, P, t, lob):
    x0, y0, x1, y1 = CW_LOBBY
    cx, base = 300, y1 - 10
    drop = eio_(P.get("drop", 0.0)); palm = eio_(P.get("dadpalm", 0.0)); mo = P.get("mouth", 0.0)
    sh = (24, 20, 22, 255)
    hx, hy = cx, y0 + 108
    def body(d):
        d.polygon([(cx - 70, base), (cx - 64, y0 + 172), (cx - 36, y0 + 144), (cx + 36, y0 + 144), (cx + 64, y0 + 172), (cx + 70, base)], fill=sh)   # coat + shoulders
        d.rectangle((cx - 16, hy + 20, cx + 16, y0 + 152), fill=sh)                                            # neck
        d.ellipse((hx - 40, hy - 48, hx + 40, hy + 44), fill=sh)                                              # head
        d.line((cx + 50, y0 + 190, hx + 50, hy + 10), fill=sh, width=22)                                       # phone arm up to ear
        if palm < 0.5:
            d.line((cx - 50, y0 + 190, cx - 80, y0 + 260), fill=sh, width=22)                                  # cup arm
            d.line((cx - 80, y0 + 260, cx - 70 + 30 * drop, y0 + 270 - 20 * drop), fill=sh, width=20)
        else:
            d.line((cx - 50, y0 + 190, cx - 120, y0 + 150), fill=sh, width=22)                                 # palm flat on the glass
            d.ellipse((cx - 150, y0 + 110, cx - 100, y0 + 175), fill=(150, 108, 84, 255))
    shapes(img, body, blur=1.2)
    glow(img, hx + 46, hy + 2, 12, (150, 200, 255), 0.9 * lob)                                                    # phone screen
    add_layer(img, lambda d: d.arc((hx - 40, hy - 48, hx + 40, hy + 44), 200, 330, fill=(255, 200, 130), width=4), 0.5 * lob, blur=1.5)
    if palm < 0.5:                                                                                               # the coffee cup (white, lid)
        cy = y0 + 250 + drop * (y1 - 70 - (y0 + 250)); rot = drop * 70
        shapes(img, lambda d: d.polygon([(cx - 100 + rot * 0.3, cy), (cx - 70 + rot * 0.6, cy - rot * 0.2), (cx - 74, cy + 46), (cx - 98, cy + 46)], fill=(235, 230, 220, 255)), blur=1.0)
        if drop > 0.6:
            shapes(img, lambda d: d.ellipse((cx - 150, base - 14, cx - 30, base + 6), fill=(90, 56, 30, 255)), alpha=(drop - 0.6) * 2.5, blur=2)
    if mo > 0.01:                                                                                                # mouth opening ('don't')
        o = 0.5 + 0.5 * math.sin(t * 7.5)
        shapes(img, lambda d: d.ellipse((hx - 10, hy + 18, hx + 10, hy + 18 + 14 * mo * o), fill=(60, 30, 26, 255)), blur=0.8)

def _cw_brush(img, t, bx):
    """The big blue brush: a vertical drum of foam-soaked strands, spinning (strands slide sideways), centre at x = bx."""
    if bx < -260 or bx > CW + 260: return
    def strands(d):
        for k in range(46):
            ph = (k / 46 + t * 1.6) % 1.0; a = ph * math.pi
            x = bx + math.cos(a) * 210; w = 4 + 10 * math.sin(a)
            c = int(60 + 120 * math.sin(a))
            pts = [(x + 14 * math.sin(y * 0.02 + t * 9 + k), y) for y in range(300, 1040, 40)]
            d.line(pts, fill=(c // 3, c // 2 + 10, min(255, c + 90)), width=int(w))
    add_layer(img, lambda d: None, 0)
    shapes(img, lambda d: d.ellipse((bx - 240, 240, bx + 240, 1100), fill=(12, 22, 56, 255)), alpha=0.45, blur=30)
    add_layer(img, strands, 0.50, blur=3.0)
    def suds(d):                                                                                  # white suds caught in the strands
        for k in range(30):
            ph = (k / 30 + t * 1.6) % 1.0; x = bx + math.cos(ph * math.pi) * 190; y = 320 + ((k * 137) % 700)
            r = 8 + (k % 4) * 5; d.ellipse((x - r, y - r, x + r, y + r), fill=(150, 160, 190))
    add_layer(img, suds, 0.35, blur=3)

def _cw_spray(img, t):
    rng = np.random.default_rng(55)
    xs = rng.uniform(0, CW, 50); off = rng.uniform(0, 1, 50); sp = rng.uniform(0.7, 1.4, 50)
    def draw(d):
        for x, o, s in zip(xs, off, sp):
            p = (t * 1.8 * s + o) % 1.0; y = 300 + p * 760
            d.line((x - 30 * p, y, x - 30 * p - 10, y + 46), fill=(150, 180, 230), width=2)
    add_layer(img, draw, 0.30, blur=1.2)

def _cw_glass(img, P, t, tl):
    """On my window: foam clusters sliding down, droplet trails, the grey hand pressed flat outside (with its cleared smear)."""
    C = _CW_CACHE; fo = P.get("foam", 1.0)
    fx, fp, fr, fa = C["foam"]
    hand = eio_(P.get("hand", 0.0)); dr = eio_(P.get("drag", 0.0)); pr = _cw_press(tl, P.get("press", 0.0))
    hx, hy = CW_HAND[0], CW_HAND[1] + 150 * dr
    def foam(d):
        for i, (x, p, r, a) in enumerate(zip(fx, fp, fr, fa)):
            y = 300 + ((p + t * 0.035 * a) % 1.0) * 740
            if hand > 0.3 and abs(x - hx) < 170 and hy - 300 < y < 1040: continue                     # the hand + arm wiped it away
            for k in range(9):                                                                          # a cluster of small bubbles
                bx = x + math.cos(i * 3.1 + k * 2.4) * r * 0.8 * ((k % 3) / 2 + 0.3); by = y + math.sin(i * 1.7 + k * 2.4) * r * 0.5
                br = r * (0.18 + 0.10 * ((k * 7 + i) % 4))
                d.ellipse((bx - br, by - br, bx + br, by + br), fill=(240, 232, 244, int(170 * a)))
    shapes(img, foam, alpha=0.45 * fo, blur=2.2)
    dx, dp, ds = C["drops"]
    def drops(d):
        for x, p, s in zip(dx, dp, ds):
            y = 300 + ((p + t * 0.12 * s) % 1.0) * 740
            d.line((x, y - 50 * s, x, y), fill=(160, 190, 240), width=2)
            d.ellipse((x - 4, y - 4, x + 4, y + 5), fill=(200, 220, 255))
    add_layer(img, drops, 0.30, blur=0.9)
    if hand < 0.02: return
    sp = 0.75 + 0.35 * eio_(P.get("spread", 0.0))
    if dr > 0.02:                                                                                                  # clear streak the palm leaves
        add_layer(img, lambda d: d.rounded_rectangle((hx - 95, CW_HAND[1] - 40, hx + 95, hy + 60), 60, fill=(30, 40, 60)), 0.25 * dr, blur=10)
    F = []
    for k in range(4):                                                                                             # four long jointed fingers fanned up
        a = math.radians(-90 + (k - 1.5) * 15 * sp); L = 62 + 12 * (1.5 - abs(k - 1.5))
        x, y = hx - 60 + k * 40, hy - 70; pts = [(x, y)]
        for seg, bend in ((1.0, 0), (0.9, 6 * (k - 1.5)), (0.72, 10 * (k - 1.5))):
            a += math.radians(bend * 0.4); x += math.cos(a) * L * seg; y += math.sin(a) * L * seg; pts.append((x, y))
        F.append(pts)
    def hd(d, col, w0, grow=0):
        d.polygon([(hx - 88 - grow, hy - 70), (hx + 86 + grow, hy - 78), (hx + 80 + grow, hy + 40), (hx + 52 + grow, hy + 90),
                   (hx - 50 - grow, hy + 90), (hx - 84 - grow, hy + 30)], fill=col)                                        # palm
        d.polygon([(hx - 52 - grow, hy + 80), (hx + 54 + grow, hy + 80), (hx + 38 + grow, 1060), (hx - 30 - grow, 1060)], fill=col)   # thin forearm down past the sill
        for pts in F:
            for j in range(3):
                w = int(w0 * (1 - 0.16 * j)) + grow; d.line((pts[j], pts[j + 1]), fill=col, width=w)
                d.ellipse((pts[j + 1][0] - w / 2 - 1, pts[j + 1][1] - w / 2 - 1, pts[j + 1][0] + w / 2 + 1, pts[j + 1][1] + w / 2 + 1), fill=col)   # knuckle
        d.line(((hx - 78, hy + 10), (hx - 78 - 50 * sp, hy - 40), (hx - 90 - 70 * sp, hy - 70)), fill=col, width=w0 - 4 + grow, joint="curve")  # thumb
    shapes(img, lambda d: hd(d, (14, 16, 24, 255), 40, 7), alpha=0.65 * hand, blur=4)                                   # dark wet seal around it
    shapes(img, lambda d: hd(d, (112 + int(30 * pr), 116 + int(30 * pr), 128 + int(30 * pr), 255), 38), alpha=hand, blur=1.2)   # the grey skin
    add_layer(img, lambda d: d.ellipse((hx - 60, hy - 60, hx + 60, hy + 50), fill=(200, 210, 240)), (0.05 + 0.12 * pr) * hand, blur=22)  # pressed-flat pale centre
    add_layer(img, lambda d: [d.line(p_, fill=(170, 190, 240), width=3) for p_ in F], 0.22 * hand, blur=1.5)           # LED highlight on the bones
    add_layer(img, lambda d: [d.line((x_, hy - 40, x_ + 4, hy + 30), fill=(20, 20, 30), width=3) for x_ in (hx - 30, hx + 6, hx + 40)], 0.0, blur=1)
    shapes(img, lambda d: [d.line((p_[1][0] - 10, p_[1][1], p_[1][0] + 10, p_[1][1] + 2), fill=(70, 72, 84, 255), width=3) for p_ in F], alpha=0.8 * hand, blur=0.8)  # knuckle creases
    add_layer(img, lambda d: [d.ellipse((p_[-1][0] - 7, p_[-1][1] - 7, p_[-1][0] + 7, p_[-1][1] + 7), fill=(190, 180, 120)) for p_ in F], 0.45 * hand, blur=0.6)

def _cw_myhand(img, P, t):
    m = eio_(P.get("myhand", 0.0))
    if m < 0.02: return
    hx, hy = 540, 1280 - 480 * m
    def h(d):
        d.polygon([(hx - 40, hy + 40), (hx + 40, hy + 40), (hx + 50, CH), (hx - 50, CH)], fill=(60, 40, 90, 255))         # pajama sleeve
        d.rounded_rectangle((hx - 46, hy - 50, hx + 46, hy + 46), 30, fill=(186, 134, 104, 255))
        for k in range(4): d.rounded_rectangle((hx - 44 + k * 23, hy - 100 + 8 * abs(k - 1.5), hx - 28 + k * 23, hy - 40), 8, fill=(186, 134, 104, 255))
        d.rounded_rectangle((hx + 40, hy - 30, hx + 76, hy - 12), 8, fill=(186, 134, 104, 255))
    shapes(img, h, blur=1.4)
    add_layer(img, lambda d: d.arc((hx - 46, hy - 100, hx + 46, hy + 46), 200, 340, fill=(90, 140, 230), width=4), 0.4, blur=2)

def sc_carwash(P, t):
    C = _cw_static()
    tl = P.get("_tl"); tl = t if tl is None else tl
    lob = P.get("lobby", 1.0) * (0.95 + 0.05 * math.sin(t * 3.1))
    o = C["s"].copy()
    _cw_dad(o, P, t, lob)
    b = P.get("brush")
    bx = (CW + 240 - ((t * 0.09) % 1.0) * (CW + 480)) if b is None else (CW + 240 - b * (CW + 480))
    _cw_brush(o, t, bx)
    _cw_spray(o, t)
    _cw_glass(o, P, t, tl)
    img = C["cab"] * (1 - C["mask"]) + o * C["mask"]
    glow(img, 470, 1032, 380, (80, 120, 230), 0.10, sy=0.2)                                                       # LED spill on the sill
    _cw_myhand(img, P, t)
    shapes(img, lambda d: d.ellipse((-80, 1380, 380, 1700), fill=(30, 26, 40, 255)), blur=6)                     # my knee (foreground depth)
    fog(img, t, 0.03, col=(110, 140, 210), speed=10)
    img *= C["v"]
    return img

SCENES["carwash"] = sc_carwash

# ------------------------------------------------------------------ 81 Thirteen (2026-12-26 06:29 run): elevator
EL_DOOR = (190, 400, 710, 1330)    # the steel doors (seam at x = 450)
EL_IND = (330, 262, 570, 352)      # floor indicator above the doors
EL_HAND = (520, 1240)              # where my hand is held (grey hand closes around it)
_EL_CACHE = {}

def _el_static():
    if "s" in _EL_CACHE: return _EL_CACHE
    img = canvas((30, 30, 32), (18, 18, 20))
    def box(d):
        d.polygon([(0, 0), (CW, 0), (CW, 180), (0, 180)], fill=(22, 22, 24, 255))                             # ceiling
        d.polygon([(0, 180), (150, 230), (150, 1400), (0, 1600)], fill=(52, 50, 46, 255))                     # left wall (wood-grain laminate)
        d.polygon([(CW, 180), (750, 230), (750, 1400), (CW, 1600)], fill=(56, 54, 50, 255))                   # right wall
        d.rectangle((150, 230, 750, 1400), fill=(66, 66, 70, 255))                                            # front wall around the doors
        d.polygon([(0, 1600), (150, 1400), (750, 1400), (CW, 1600)], fill=(34, 30, 28, 255))                  # floor (rubber mat)
        for k in range(9): d.line((150 + k * 75, 1400, -60 + k * 128, 1600), fill=(28, 25, 23, 255), width=3)   # mat ribs
        x0, y0, x1, y1 = EL_DOOR
        d.rectangle((x0 - 22, y0 - 22, x1 + 22, y1), fill=(40, 40, 44, 255))                                  # door frame
        d.rectangle(EL_IND, fill=(10, 8, 8, 255)); d.rectangle((EL_IND[0] - 8, EL_IND[1] - 8, EL_IND[2] + 8, EL_IND[3] + 8), outline=(80, 80, 86, 255), width=6)
        d.rounded_rectangle((770, 520, 860, 980), 10, fill=(78, 78, 84, 255))                                 # button panel (right wall)
        for i in range(8):
            for j in range(2):
                bx, by = 793 + j * 44, 560 + i * 50; d.ellipse((bx - 13, by - 13, bx + 13, by + 13), fill=(50, 50, 56, 255))
        for k in range(14): d.line((150, 260 + k * 80, 0, 230 + k * 100), fill=(48, 46, 42, 255), width=2)      # laminate grain L
        d.line((750, 1100, CW, 1180), fill=(120, 110, 90, 255), width=10)                                     # brass handrail
    shapes(img, box, blur=1.0)
    rng = np.random.default_rng(1313)
    _EL_CACHE["steel"] = np.clip(0.30 + 0.025 * cv2.GaussianBlur(np.repeat(rng.normal(0, 1, (1, CW)).astype(np.float32), CH, 0), (0, 0), 1.2), 0, 1)
    _EL_CACHE["s"] = img
    yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)
    _EL_CACHE["v"] = np.clip(1.15 - (((xx - 450) / 720) ** 2 + ((yy - 640) / 1100) ** 2), 0.25, 1)[..., None]
    return _EL_CACHE

def _el_digits(img, txt, k):
    """Amber 7-segment-ish digits in the indicator (txt like '12', '13'), brightness k."""
    if not txt or k <= 0: return
    SEG = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg"}
    x0 = 450 - 34 * len(txt) + 6; y0 = 274; w, h = 52, 66
    def dr(d):
        for i, ch in enumerate(txt):
            X = x0 + i * 68; s = SEG.get(ch, "")
            P = {"a": (X, y0, X + w, y0), "b": (X + w, y0, X + w, y0 + h / 2), "c": (X + w, y0 + h / 2, X + w, y0 + h), "d": (X, y0 + h, X + w, y0 + h),
                 "e": (X, y0 + h / 2, X, y0 + h), "f": (X, y0, X, y0 + h / 2), "g": (X, y0 + h / 2, X + w, y0 + h / 2)}
            for c in s: d.line(P[c], fill=(255, 150, 40), width=9)
    add_layer(img, dr, 0.9 * k, blur=1.0); add_layer(img, dr, 0.5 * k, blur=6)

def _el_doors(img, P, t):
    x0, y0, x1, y1 = EL_DOOR; C = _EL_CACHE
    op = eio_(P.get("doors", 0.0)); gap = op * (x1 - x0) / 2
    if op > 0.01:   # behind the doors: an unlit hallway, the far end a red EXIT glow, '13' stencilled on the wall, a tall grey shape
        def hall(d):
            d.rectangle((450 - gap, y0, 450 + gap, y1), fill=(8, 7, 8, 255))
            d.polygon([(450 - gap, y1), (450 + gap, y1), (470, 900), (430, 900)], fill=(20, 16, 16, 255))
        shapes(img, hall)
        glow(img, 450, 760, 60, (200, 30, 20), 0.35 * op)
        fg = P.get("fig", 0.0)
        if fg > 0:
            shapes(img, lambda d: (d.ellipse((432, 690, 468, 735), fill=(120, 124, 130, 255)), d.polygon([(424, 735), (476, 735), (484, 905), (416, 905)], fill=(95, 98, 104, 255))), alpha=0.8 * fg, blur=2)
    for side in (-1, 1):   # two brushed-steel panels
        a = 450 - gap if side < 0 else 450 + gap
        px0, px1 = (x0, a) if side < 0 else (a, x1)
        if px1 - px0 < 2: continue
        st = C["steel"][y0:y1, int(px0):int(px1)]
        img[y0:y1, int(px0):int(px1)] = st[..., None] * np.array([1.0, 1.0, 1.05], np.float32) * 0.95
    shapes(img, lambda d: (d.line((450 - gap, y0, 450 - gap, y1), fill=(14, 14, 16, 255), width=4), d.line((450 + gap, y0, 450 + gap, y1), fill=(14, 14, 16, 255), width=4)))
    add_layer(img, lambda d: d.rectangle((x0, y0, x1, y0 + 260), fill=(70, 70, 80)), 0.10, blur=40)            # ceiling light sheen on the steel

def _el_dad(img, P, t):
    """Dad at the left, side-on, cropped at the chest (kid-height camera): long wool coat, jeans, boots, a paper grocery bag in each
    hand (celery out of the near one). The fluorescent panel rims his coat's front edge so he reads against the wall."""
    k = P.get("dad", 1.0)
    if k <= 0: return
    br = math.sin(t * 1.3) * 3                                                                                  # breathing / bag sway
    bags = P.get("bags", 1)
    coat = (40, 38, 46, 255); bag = (150, 112, 70, 255)
    def body(d):
        d.polygon([(30, 0), (230, 0), (262, 300), (272, 760), (262, 1250), (40, 1262), (20, 700)], fill=coat)     # coat, front edge curving out at the belly
        d.polygon([(70, 1250), (150, 1250), (160, 1545), (80, 1545)], fill=(28, 34, 52, 255))                    # near leg (jeans)
        d.polygon([(160, 1245), (240, 1245), (250, 1530), (172, 1532)], fill=(24, 30, 46, 255))                  # far leg
        d.rounded_rectangle((60, 1530, 190, 1580), 18, fill=(18, 14, 12, 255)); d.rounded_rectangle((165, 1515, 285, 1560), 18, fill=(16, 12, 10, 255))
        if not bags:   # an ordinary night: his near arm reaches down and across to hold my hand (EL_HAND)
            d.polygon([(190, 330), (250, 330), (470, 1200), (420, 1230)], fill=(34, 32, 40, 255))
            return
        d.polygon([(190, 330), (250, 330), (280, 930), (230, 940)], fill=(34, 32, 40, 255))                      # near arm (sleeve), down to the bag
        d.polygon([(205 + br, 960), (385 + br, 950), (395 + br, 1300), (195 + br, 1310)], fill=bag)              # near bag
        d.polygon([(205 + br, 960), (385 + br, 950), (375 + br, 990), (217 + br, 1000)], fill=(120, 88, 54, 255))
        d.polygon([(0, 990), (80, 985), (90, 1270), (0, 1280)], fill=(126, 94, 58, 255))                          # far bag (other hand), mostly hidden
        for i, dx in enumerate((265, 295, 325)): d.line((dx + br, 960, dx - 20 + br + i * 10, 820 - i * 18), fill=(70, 110, 50, 255), width=14)   # celery
        d.rounded_rectangle((232 + br, 925, 284 + br, 975), 16, fill=(170, 128, 100, 255))                       # fist on the near bag's handle
        for y in (420, 620): d.ellipse((238, y, 252, y + 14), fill=(20, 20, 24, 255))                            # coat buttons
    shapes(img, body, alpha=k, blur=1.4)
    add_layer(img, lambda d: d.line(((230, 0), (262, 300), (272, 760), (262, 1250)), fill=(210, 215, 230), width=5), 0.22 * k, blur=3)   # rim light

def _el_hands(img, P, t, tl):
    """My hand (mitten-less, coat cuff) raised at the bottom; the grey hand closing round it from the empty right side."""
    m = eio_(P.get("myhand", 0.0)); g = eio_(P.get("grey", 0.0)); sq = P.get("squeeze", 0.0)
    pul = 0.0
    if sq > 0:   # two squeezes on the picture's clock: 0.35 s and 0.75 s shot-local
        for tp in (0.35, 0.75): pul = max(pul, math.exp(-((tl - tp) / 0.08) ** 2))
        pul *= sq
    hx, hy = EL_HAND[0] - 10 * pul, EL_HAND[1] + 220 * (1 - m)
    if m > 0.02:
        def h(d):
            d.polygon([(hx - 140, CH), (hx - 30, hy + 30), (hx + 20, hy + 70), (hx - 60, CH)], fill=(40, 60, 110, 255))   # blue coat sleeve
            d.rounded_rectangle((hx - 50, hy - 40, hx + 40, hy + 50), 30, fill=(196, 146, 116, 255))
            for k in range(4): d.rounded_rectangle((hx + 20, hy - 36 + k * 22, hx + 72, hy - 18 + k * 22), 9, fill=(196, 146, 116, 255))   # fingers pointing right
        shapes(img, h, blur=1.3)
    if m > 0.02 and not P.get("bags", 1):   # Dad's big warm hand wrapped over mine from the left (his sleeve comes down from the coat)
        def dh(d):
            d.rounded_rectangle((hx - 70, hy - 62, hx + 46, hy + 40), 34, fill=(176, 132, 104, 255))
            d.rounded_rectangle((hx - 92, hy - 20, hx - 40, hy + 30), 20, fill=(176, 132, 104, 255))                    # thumb over the back of my hand
            for k in range(3): d.line((hx - 30 + k * 26, hy - 56, hx - 26 + k * 26, hy + 30), fill=(150, 108, 84, 255), width=3)
        shapes(img, dh, blur=1.3)
        add_layer(img, lambda d: d.arc((hx - 70, hy - 62, hx + 46, hy + 40), 200, 330, fill=(220, 225, 240), width=4), 0.18, blur=2)
    if g > 0.02:
        ax = CW + 40 - 260 * g; c = (122, 126, 136, 255)
        def gh(d):
            d.polygon([(CW + 60, hy - 260), (CW + 60, hy - 160), (ax + 40, hy + 10), (ax, hy - 60)], fill=c)           # long thin forearm from the right edge
            d.polygon([(ax - 30, hy - 70), (ax + 50, hy - 80), (ax + 60, hy + 30), (ax - 20, hy + 40)], fill=c)          # palm over mine
            for k in range(4):                                                                                         # four long fingers wrapping round my hand
                y = hy - 60 + k * 27 + 4 * pul; ex = hx - 40 - 30 * g
                d.line(((ax - 10, y), (hx + 10, y + 2), (ex, y + 20), (ex - 16, y + 44)), fill=c, width=24, joint="curve")
                d.ellipse((hx + 10 - 14, y - 12, hx + 10 + 14, y + 14), fill=c)                                          # knuckle
        shapes(img, lambda d: gh(d), alpha=g, blur=1.2)
        add_layer(img, lambda d: [d.line((ax - 10, hy - 70 + k * 27, hx + 10, hy - 68 + k * 27), fill=(200, 210, 230), width=3) for k in range(4)], 0.18 * g, blur=1.5)
        shapes(img, lambda d: [d.line((hx + 4, hy - 66 + k * 27, hx + 16, hy - 50 + k * 27), fill=(70, 72, 80, 255), width=3) for k in range(4)], alpha=0.8 * g, blur=0.8)   # knuckle creases
        shapes(img, lambda d: [d.ellipse((hx - 66 - 30 * g, hy - 26 + k * 27, hx - 50 - 30 * g, hy - 12 + k * 27), fill=(60, 58, 52, 255)) for k in range(4)], alpha=0.9 * g, blur=0.8)   # dark nails curling under my palm
        shapes(img, lambda d: d.polygon([(CW + 60, hy - 160), (ax + 40, hy + 10), (ax + 60, hy + 30), (CW + 60, hy - 120)], fill=(70, 72, 82, 255)), alpha=0.7 * g, blur=3)   # underside shadow

def sc_elevator(P, t):
    """Reel 81 Thirteen: inside an apartment elevator at night, kid height, facing the steel doors. ONE motivated source: the flickering
    fluorescent panel in the ceiling (top); the amber floor indicator is the second, tiny key. Dad stands side-on in the left foreground
    with a paper grocery bag in each hand. Params: floor ('12', '13', '14'...), bags 1 (0 = no groceries: Dad's near arm reaches down and holds my hand), skip 0..1 (the indicator blanks/flickers between floors),
    flick 0..1 (fluorescent flicker strength), dad 0..1, myhand 0..1, grey 0..1 (the grey hand from the empty right side), squeeze 0..1
    (two squeezes at 0.35/0.75 s shot-local), doors 0..1 (they open), fig 0..1 (tall grey shape down the dark hall)."""
    C = _el_static(); tl = P.get("_tl"); tl = t if tl is None else tl
    img = C["s"].copy()
    _el_doors(img, P, t)
    fl = P.get("flick", 0.3)
    # flicker = smooth dips lasting several frames (check_animation flagged single-frame strobes from the old square-wave flicker)
    nz = 0.5 + 0.5 * math.sin(t * 2.3) * math.sin(t * 5.1 + 1.0)
    dip = min(1.0, max(0.0, (nz - 0.62) / 0.3)) ** 2
    lv = 1.0 - fl * 0.5 * dip
    sk = P.get("skip", 0.0)
    bl = 0.5 + 0.5 * math.sin(tl * 9.0)                                                   # indicator fades out/in (~1.4 Hz), never a 1-frame blink
    dk = 1.0 if sk <= 0 else 1.0 - sk * (0.85 * bl)
    _el_digits(img, P.get("floor", "12"), dk)
    shapes(img, lambda d: d.ellipse((794 - 13, 560 + 6 * 50 - 13, 794 + 13, 560 + 6 * 50 + 13), fill=(255, 170, 60, 255)), blur=1)   # lit button (14)
    glow(img, 794, 860, 22, (255, 150, 40), 0.35)
    add_layer(img, lambda d: d.rectangle((260, 40, 640, 150), fill=(230, 240, 255)), 0.85 * lv, blur=6)        # the fluorescent panel
    glow(img, 450, 120, 380, (200, 220, 255), 0.22 * lv, sy=0.6)
    glow(img, 450, 700, 600, (150, 170, 200), 0.08 * lv)
    _el_dad(img, P, t)
    _el_hands(img, P, t, tl)
    particles(img, t, "dust", 40, (200, 150, 700, 900), seed=13, col=(220, 230, 255), s=0.25 * lv)
    img *= (0.82 + 0.18 * lv)
    img *= C["v"]
    return img

SCENES["elevator"] = sc_elevator

# ------------------------------------------------------------------ 82 Push Off (2026-12-26 12:29 run): rink
# A frozen town pond at night, kid height, looking ahead at Dad, who skates BACKWARDS in front of me holding both my mittens (the
# ritual: when I wobble he lets go with one hand and steadies my back). ONE motivated source: the pond's single lamp post BEHIND me
# (off-frame, high left): it lights Dad's front warm and throws our shadows ahead of us across the ice, so the impossible thing is
# readable in frame 1: Dad has both my hands, and there are TWO shadows on the ice in front of me, the second one far too tall, its
# arm on my shadow's shoulder. Params: grey 0..1 (long grey fingers over MY left shoulder, bottom-left; pulse on SL_TAP like the
# `shoulder_sq` sfx), shadow2 0..1 (the tall second shadow), onehand 0..1 (an ordinary night: Dad's arm leaves my right mitten and
# reaches round my side), look 0..1 (Dad's eyes go past me, over my shoulder: whites show), spd (ice scroll speed, 1 = gliding),
# lamp (level), push (0..1 Dad jolts closer: the shove from behind), dad 0..1.
RK_HOR = 610
_RK_CACHE = {}

def _rk_static():
    if "s" in _RK_CACHE: return _RK_CACHE
    img = canvas((5, 7, 16), (40, 52, 76))
    sky = np.linspace(0, 1, RK_HOR, dtype=np.float32)[:, None, None]
    img[:RK_HOR] = (np.array((5, 7, 16), np.float32) + (np.array((20, 26, 46), np.float32) - np.array((5, 7, 16), np.float32)) * sky) / 255
    rng = np.random.default_rng(8282)
    for i in range(70):                                                                                     # a few stars
        glow(img, rng.uniform(0, CW), rng.uniform(0, 380), rng.uniform(0.8, 1.6), (200, 210, 255), rng.uniform(0.2, 0.5))
    def trees(d):
        x = -40
        while x < CW + 60:
            h = rng.uniform(90, 200); w = rng.uniform(40, 80)
            d.polygon([(x - w, RK_HOR + 10), (x, RK_HOR - h), (x + w, RK_HOR + 10)], fill=(6, 8, 12, 255))
            x += rng.uniform(28, 60)
        d.rectangle((0, RK_HOR - 30, CW, RK_HOR + 14), fill=(6, 8, 12, 255))
    shapes(img, trees, blur=1.2)
    shapes(img, lambda d: d.polygon([(0, RK_HOR + 8), (CW, RK_HOR + 2), (CW, RK_HOR + 34), (0, RK_HOR + 40)], fill=(64, 72, 98, 255)), blur=3)   # far snowbank
    ice = np.linspace(0, 1, CH - RK_HOR - 30, dtype=np.float32)[:, None, None]
    img[RK_HOR + 30:] = (np.array((26, 34, 54), np.float32) + (np.array((44, 56, 84), np.float32) - np.array((26, 34, 54), np.float32)) * ice) / 255
    # frozen-in texture: faint cloudy streaks + air bubbles (static; the moving blade scratches are drawn per frame)
    n = cv2.GaussianBlur(rng.normal(0, 1, (CH, CW)).astype(np.float32), (0, 0), 9)
    img[RK_HOR + 30:] += (n[RK_HOR + 30:, :, None] * 0.018)
    for i in range(60):
        y = rng.uniform(RK_HOR + 60, CH); r = 1 + 3 * (y - RK_HOR) / CH
        glow(img, rng.uniform(0, CW), y, r, (150, 170, 210), 0.10)
    _RK_CACHE["s"] = img
    yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)
    _RK_CACHE["v"] = np.clip(1.18 - (((xx - 450) / 760) ** 2 + ((yy - 820) / 1150) ** 2), 0.28, 1)[..., None]
    _RK_CACHE["sc"] = [(rng.uniform(0, 1), rng.uniform(-1, 1), rng.uniform(0.3, 1.0), rng.uniform(-0.25, 0.25)) for _ in range(34)]
    return _RK_CACHE

def _rk_pulse(tl):
    c = tl % 1.2; return max(math.exp(-((c - tp) / 0.07) ** 2) for tp in SL_TAP)

def _rk_ice(img, P, t, lamp):
    """Blade scratches streaming toward the camera (we glide forward) + the lamp's warm pool on the ice behind Dad's feet."""
    C = _RK_CACHE; spd = P.get("spd", 1.0)
    def sc(d):
        for ph0, xo, a, ang in C["sc"]:
            ph = (ph0 + t * 0.22 * spd) % 1.0; z = ph ** 2.2
            y = RK_HOR + 40 + (CH - RK_HOR) * z; x = 450 + xo * (60 + 620 * z)
            L = 20 + 260 * z
            col = int(60 + 60 * a * (0.3 + z))
            d.line((x - L * 0.5, y - L * ang, x + L * 0.5, y + L * ang), fill=(col, col + 8, col + 26), width=max(1, int(1 + 3 * z)))
    add_layer(img, sc, 0.45, blur=0.8)
    glow(img, 470, 1240, 420, (255, 170, 100), 0.13 * lamp, sy=0.45)                                       # the lamp's pool
    glow(img, 300, 1500, 520, (255, 160, 90), 0.06 * lamp, sy=0.5)

def _rk_shadows(img, P, t):
    """Our shadows thrown ahead across the ice by the lamp behind us (high left): they fall forward-RIGHT, beside Dad, so both read.
    Mine (kid-sized, from the bottom edge) and, with shadow2, a second one beside it: much taller and thinner, its long arm resting
    on my shadow's shoulder. Both sway with the glide."""
    sw = 10 * math.sin(t * 1.5) - 110; s2 = eio_(P.get("shadow2", 0.0))
    glow(img, 640, 1180, 300, (255, 175, 110), 0.30 * P.get("lamp", 1.0), sy=1.5)                         # lit ice where they fall
    def mine(d):
        d.polygon([(560 - 60, CH), (690 - 60, CH), (720 + sw, 1200), (700 + sw, 1110), (650 + sw, 1110), (630 + sw, 1200)], fill=(4, 6, 12, 255))
        d.ellipse((640 + sw, 1030, 712 + sw, 1114), fill=(4, 6, 12, 255))
        d.ellipse((664 + sw, 1008, 690 + sw, 1034), fill=(4, 6, 12, 255))                                     # pompom
    shapes(img, mine, alpha=0.85, blur=4)
    if s2 > 0.02:
        def tall(d):
            top = 1100 - 470 * s2; x = 830 + sw * 1.3 + 30
            d.polygon([(640, CH), (730, CH), (x + 10, 1120), (x - 4, top + 80), (x - 40, top + 80), (x - 60, 1120)], fill=(2, 3, 8, 255))
            d.ellipse((x - 46, top - 4, x + 2, top + 84), fill=(2, 3, 8, 255))                               # small head, too high
            d.line(((x - 30, top + 130), (x - 110, 980), (712 + sw, 1140)), fill=(2, 3, 8, 255), width=20, joint="curve")   # arm down to my shoulder
            for k in range(4): d.line((712 + sw, 1140, 680 + sw + k * 9, 1168 + k * 5), fill=(2, 3, 8, 255), width=8)
        shapes(img, tall, alpha=0.92 * s2, blur=4)

def _rk_dad(img, P, t, tl, lamp):
    k = P.get("dad", 1.0)
    if k <= 0: return
    sw = 14 * math.sin(t * 1.5); pu = P.get("push", 0.0)
    sc = 1.0 + 0.06 * pu; ox = 450 + sw; oy = 1230
    X = lambda x: ox + (x - 450) * sc
    Y = lambda y: oy + (y - 1230) * sc
    oh = eio_(P.get("onehand", 0.0)); lk = eio_(P.get("look", 0.0))
    coat, coat_d = (150, 44, 38, 255), (70, 20, 18, 255)
    def body(d):
        for (hx, kx, sx) in ((418, 400, 392), (486, 506, 516)):                                          # bent knees, skates
            d.line((X(hx), Y(990), X(kx + 18), Y(1110), X(sx), Y(1215)), fill=(30, 34, 50, 255), width=int(54 * sc), joint="curve")
            d.rounded_rectangle((X(sx - 46), Y(1196), X(sx + 40), Y(1228)), 10, fill=(22, 20, 22, 255))
            d.line((X(sx - 50), Y(1236), X(sx + 46), Y(1236)), fill=(190, 196, 210, 255), width=4)          # blade glint
        d.polygon([(X(352), Y(700)), (X(548), Y(700)), (X(572), Y(1010)), (X(330), Y(1010))], fill=coat)        # puffy red coat, leaning in
        for yy in (790, 880, 960): d.line((X(338), Y(yy), X(562), Y(yy)), fill=coat_d, width=4)                 # quilting
        d.rounded_rectangle((X(392), Y(650), X(508), Y(724)), 24, fill=(36, 70, 58, 255))                       # scarf
        d.ellipse((X(395), Y(520), X(505), Y(664)), fill=(196, 148, 118, 255))                                  # face
        d.chord((X(388), Y(470), X(512), Y(600)), 180, 360, fill=(30, 52, 44, 255))                             # knit hat
        d.rectangle((X(388), Y(530), X(512), Y(556)), fill=(44, 74, 62, 255))                                   # hat cuff
        d.ellipse((X(436), Y(448), X(464), Y(476)), fill=(200, 196, 180, 255))                                  # pompom
        ey = Y(590 - 8 * lk)
        for ex in (428, 472):
            d.ellipse((X(ex - 12), ey - 7 * sc, X(ex + 12), ey + 7 * sc), fill=(40, 26, 22, 255))
            if lk > 0.05:                                                                                       # eyes wide, looking past me
                d.ellipse((X(ex - 11), ey - 8 * lk * sc, X(ex + 11), ey + 8 * lk * sc), fill=(236, 230, 220, int(255 * lk)))
                d.ellipse((X(ex + 1), ey - 6 * sc, X(ex + 9), ey + 2 * sc), fill=(10, 8, 8, 255))
        d.line((X(432), Y(630), X(468), Y(630 + 8 * lk)), fill=(110, 60, 50, 255), width=4)                     # mouth (opens a little)
        # arms: both down-forward to my mittens (left one) / round my side (onehand)
        d.line((X(372), Y(730), X(338), Y(940), 350, 1290), fill=coat_d, width=int(48 * sc), joint="curve")
        d.line((X(372), Y(730), X(338), Y(940), 350, 1290), fill=coat, width=int(38 * sc), joint="curve")
        rx = 552 + (820 - 552) * oh; ry = 1290 + (1560 - 1290) * oh
        d.line((X(528), Y(730), X(562 + 60 * oh), Y(940), rx, ry), fill=coat_d, width=int(48 * sc), joint="curve")
        d.line((X(528), Y(730), X(562 + 60 * oh), Y(940), rx, ry), fill=coat, width=int(38 * sc), joint="curve")
        for (ex, ey_, hx_, hy_) in ((X(338), Y(940), 350, 1290), (X(562 + 60 * oh), Y(940), rx, ry)):   # elbow crease + knit cuff at the glove
            d.ellipse((ex - 10, ey_ - 6, ex + 10, ey_ + 6), fill=coat_d)
            cx_ = ex + (hx_ - ex) * 0.86; cy_ = ey_ + (hy_ - ey_) * 0.86
            d.line((ex + (hx_ - ex) * 0.80, ey_ + (hy_ - ey_) * 0.80, cx_, cy_), fill=(30, 52, 44, 255), width=int(40 * sc))
            for f in (0.3, 0.55): d.line((ex + (hx_ - ex) * f - 16, ey_ + (hy_ - ey_) * f, ex + (hx_ - ex) * f + 16, ey_ + (hy_ - ey_) * f + 4), fill=coat_d, width=3)   # sleeve quilting
    shapes(img, body, alpha=k, blur=1.3)
    shapes(img, lambda d: d.polygon([(X(470), Y(700)), (X(548), Y(700)), (X(572), Y(1010)), (X(470), Y(1010))], fill=(20, 6, 8, 255)), alpha=0.35 * k, blur=14)   # far side of the coat in shade
    add_layer(img, lambda d: d.line((X(330), Y(1010), X(352), Y(700), X(395), Y(560)), fill=(255, 190, 130), width=6), 0.25 * lamp * k, blur=4)   # warm key on his edge
    glow(img, X(450), Y(800), 200, (255, 170, 110), 0.10 * lamp * k, sy=1.3)
    br = (tl * 0.8) % 1.0                                                                                       # breath puffs
    if br < 0.6:
        a = math.sin(br / 0.6 * math.pi)
        glow(img, X(452) + 30 * br, Y(640) - 60 * br, 18 + 50 * br, (200, 210, 230), 0.16 * a * k)
    return oh

def _rk_me(img, P, t, tl, oh):
    """My arms from the bottom corners (navy coat), my blue mittens held in Dad's brown gloves; the grey hand over my left shoulder."""
    sw = 6 * math.sin(t * 1.5)
    def arms(d):
        d.line((90, CH + 40, 250, 1460, 350 + sw, 1318), fill=(14, 20, 40, 255), width=110, joint="curve")
        d.line((90, CH + 40, 250, 1460, 350 + sw, 1318), fill=(34, 46, 86, 255), width=96, joint="curve")
        d.line((810, CH + 40, 650, 1460, 552 + sw, 1318), fill=(14, 20, 40, 255), width=110, joint="curve")
        d.line((810, CH + 40, 650, 1460, 552 + sw, 1318), fill=(34, 46, 86, 255), width=96, joint="curve")
        for mx in (350 + sw, 552 + sw): d.rounded_rectangle((mx - 48, 1262, mx + 48, 1346), 34, fill=(40, 92, 150, 255))   # my mittens
        d.rounded_rectangle((350 + sw - 54, 1250, 350 + sw + 40, 1318), 30, fill=(78, 52, 34, 255))                       # Dad's glove over my left
        if oh < 0.5: d.rounded_rectangle((552 + sw - 40, 1250, 552 + sw + 54, 1318), 30, fill=(78, 52, 34, 255))         # and my right
    shapes(img, arms, blur=1.4)
    if oh >= 0.5:
        shapes(img, lambda d: d.rounded_rectangle((790, 1520, 880, 1600), 30, fill=(78, 52, 34, 255)), blur=1.4)          # his glove round my side
    g = eio_(P.get("grey", 0.0))
    if g > 0.02:
        pul = _rk_pulse(tl)
        grey, dk = (120, 124, 132, 255), (22, 24, 30, 255)
        def arm(d):                                                                                          # a long grey forearm rising behind my shoulder
            ax = -90 + 120 * g
            d.line(((ax - 60, 1120), (ax + 40, 1300), (120, 1440 - 10 * pul)), fill=dk, width=74, joint="curve")
            d.line(((ax - 60, 1120), (ax + 40, 1300), (120, 1440 - 10 * pul)), fill=grey, width=62, joint="curve")
        shapes(img, arm, alpha=g, blur=1.6)
        shapes(img, lambda d: d.ellipse((-200, 1450, 330, 1900), fill=(26, 36, 70, 255)), blur=2)             # my left shoulder (navy puffer)
        add_layer(img, lambda d: d.arc((-200, 1450, 330, 1900), 200, 330, fill=(255, 190, 130), width=6), 0.18, blur=3)
        def hand(d):                                                                                         # the hand over the crest, fingers draped down the front
            cy = 1440 - 12 * pul
            d.polygon([(10, cy - 40), (120, cy - 84), (250, cy - 60), (290, cy + 10), (250, cy + 40), (30, cy + 46)], fill=grey)   # back of the hand on the crest
            th = [(250, cy - 20), (320, cy + 30), (330, cy + 110)]                                           # thumb, splayed out
            d.line(th, fill=dk, width=40, joint="curve"); d.line(th, fill=grey, width=29, joint="curve")
            for j in range(4):
                x0 = 40 + j * 58; L = 190 + 34 * (j in (1, 2)) + 14 * pul; sp = (j - 1.5) * 26
                pts = [(x0, cy + 10), (x0 + 16 + sp * 0.4, cy + L * 0.45), (x0 + 4 + sp, cy + L * 0.8), (x0 - 10 + sp * 1.1, cy + L)]
                d.line(pts, fill=dk, width=42, joint="curve"); d.line(pts, fill=grey, width=31, joint="curve")
                for f in (0.22, 0.5): d.line((pts[0][0] + 20 * f - 10, cy + L * f, pts[0][0] + 20 * f + 10, cy + L * f + 4), fill=(72, 74, 82, 255), width=3)   # knuckle creases
                tx, ty = pts[-1]; d.ellipse((tx - 15, ty - 8, tx + 15, ty + 24), fill=(48, 46, 42, 255))      # long dark nails
        shapes(img, hand, alpha=g, blur=1.2)
        add_layer(img, lambda d: d.arc((20, 1370, 270, 1490), 190, 330, fill=(255, 200, 150), width=4), 0.25 * g, blur=2)   # lamp rim on the knuckles

def sc_rink(P, t):
    C = _rk_static(); tl = P.get("_tl"); tl = t if tl is None else tl
    lamp = P.get("lamp", 1.0)
    img = C["s"].copy()
    _rk_ice(img, P, t, lamp)
    _rk_shadows(img, P, t)
    oh = _rk_dad(img, P, t, tl, lamp) or 0.0
    _rk_me(img, P, t, tl, oh)
    particles(img, t, "snow", 34, (0, 0, CW, CH), seed=8283, col=(220, 225, 255), s=0.30)
    glow(img, -60, 120, 260, (255, 180, 110), 0.10 * lamp)                                                     # spill from the lamp behind me
    fog(img, t, 0.035, col=(90, 100, 140), speed=6)
    img *= C["v"] * 0.92
    return img

SCENES["rink"] = sc_rink


# ------------------------------------------------------------------ wheel (2026-12-26 17:29 run, Reel 83 "Guess Who")
# A Ferris wheel gondola at a winter fair, seen from just in front of the open car, stopped at the very top. ONE motivated source:
# firework bursts high to the upper right (colour-cycling key on our faces, on noir._ff_fw's burst clock so sound.py's `wheel` bed
# booms land on the same frames); the fair's warm bulbs far below give only a faint under-rim. Depth: FG lap bar + tub front, MG
# me (left, blue puffer + blue hat) and Mom (right, cream knit hat, green coat), BG the lit spokes dropping to the fair grid + town.
# Params: top (1 = at the top; the stop jolt = damped pendulum from the shot start), rise (0..1 car climbing: the fair slides down),
# point (0..1 Mom's BOTH mittens rise to point at the fireworks, with an anticipation dip), mhands (0..1 Mom's mittens over my eyes =
# the ritual), grey (0..1 two long grey hands over my eyes from behind the seat back, fingers sliding in one at a time), fw (firework
# level), drop (0..1 camera tilts down past the car: its underside + long grey arms rising out of the dark drop), lamp.
WL_PIV = (450, 20)
WL_FW_PHASE = 0.6     # sound.py `wheel` subtracts the same phase from its boom times
_WL_CACHE = {}
WL_EXTRA = 900          # tall background: rise shift (350) + drop tilt (550)

def _wl_static():
    if "s" in _WL_CACHE: return _WL_CACHE
    H = CH + WL_EXTRA
    y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    top, bot = np.array((6, 6, 18), np.float32) / 255, np.array((26, 16, 22), np.float32) / 255
    img = np.broadcast_to(top + (bot - top) * np.clip(y * 1.6, 0, 1), (H, CW, 3)).copy()
    rng = np.random.default_rng(831)
    lay = Image.new("RGBA", (CW, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    hz = 1180                                                                                             # town horizon (tall coords)
    d.rectangle((0, hz, CW, H), fill=(14, 12, 18, 255))
    for k in range(40):                                                                                   # town rooftops on the horizon
        x = k * 24; hgt = 20 + (k * 37) % 60
        d.rectangle((x, hz - hgt, x + 22, hz), fill=(12, 10, 16, 255))
    hub = (450, H + 260)
    for j in range(13):                                                                                   # wheel spokes from the hub up
        an = math.radians(-60 + j * 10)
        ex, ey = hub[0] + math.sin(an) * 1900, hub[1] - math.cos(an) * 1900
        d.line((hub[0], hub[1], ex, ey), fill=(40, 36, 44, 255), width=9)
    d.arc((hub[0] - 1700, hub[1] - 1700, hub[0] + 1700, hub[1] + 1700), 235, 305, fill=(46, 40, 48, 255), width=14)   # the rim
    for k in range(14):                                                                                   # fair tents far below
        x = 30 + k * 64; ty = 1700 + (k * 29) % 120
        d.polygon([(x, ty), (x - 40, ty + 60), (x + 40, ty + 60)], fill=(60, 24, 30, 255) if k % 2 else (28, 40, 60, 255))
        d.rectangle((x - 36, ty + 60, x + 36, ty + 110), fill=(22, 18, 24, 255))
    _WL_CACHE["lay"] = lay
    a = np.asarray(lay, np.float32) / 255
    a = cv2.GaussianBlur(a, (0, 0), 1.6); m = a[..., 3:4]
    img = img * (1 - m) + a[..., :3] * m
    # bulbs: along the spokes + the rim (warm), strings over the fair, town windows
    def gl(x, yy, r, col, s):
        x0, x1 = int(max(0, x - 3 * r)), int(min(CW, x + 3 * r)); y0, y1 = int(max(0, yy - 3 * r)), int(min(H, yy + 3 * r))
        if x1 <= x0 or y1 <= y0: return
        Y, X = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        img[y0:y1, x0:x1] += np.exp(-(((X - x) / r) ** 2 + ((Y - yy) / r) ** 2))[..., None] * (np.array(col, np.float32) / 255 * s)
    for j in range(13):
        an = math.radians(-60 + j * 10)
        for u in np.arange(0.62, 0.99, 0.035):
            x, yy = hub[0] + math.sin(an) * 1900 * u, hub[1] - math.cos(an) * 1900 * u
            if 0 <= x < CW and 0 <= yy < H: gl(x, yy, 3.2, (255, 190, 110), 0.9); gl(x, yy, 12, (255, 150, 70), 0.10)
    for k in range(60):
        x = rng.uniform(0, CW); yy = rng.uniform(1640, 1900)
        gl(x, yy, 2.6, [(255, 200, 120), (255, 120, 120), (140, 200, 255)][k % 3], 0.8)
    for k in range(70):
        gl(rng.uniform(0, CW), rng.uniform(hz - 70, hz + 200), 1.6, (255, 210, 150), rng.uniform(0.3, 0.7))
    for k in range(50): gl(rng.uniform(0, CW), rng.uniform(0, 700), rng.uniform(0.8, 1.4), (200, 210, 255), rng.uniform(0.2, 0.5))
    img += np.clip((np.linspace(0, 1, H, dtype=np.float32)[:, None, None] - 0.62) * 0.35, 0, None) * (np.array((255, 150, 80), np.float32) / 255)  # fair glow haze
    _WL_CACHE["s"] = img
    yv, xv = np.mgrid[0:CH, 0:CW].astype(np.float32)
    _WL_CACHE["v"] = np.clip(1.05 - (((xv - 460) / 900) ** 2 + ((yv - 780) / 1150) ** 2), 0.35, 1)[..., None]
    return _WL_CACHE

def _wl_angle(P, t, tl):
    a = 0.7 * math.sin(t * 0.9)                                                                           # the car rocks on its pin
    if P.get("top", 0.0) > 0.5 and P.get("rise", 1.0) >= 0.99 and not P.get("_still"):
        a += 4.5 * math.exp(-tl * 0.6) * math.sin(tl * 2.3 + 0.2)                                          # stop jolt
    return a

def _wl_car(P, t, tl, fc, fl):
    lay = Image.new("RGBA", (CW, CH), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    br = math.sin(t * 2 * math.pi / 3.2)
    red, red_d, steel = (150, 34, 40, 255), (90, 18, 24, 255), (60, 60, 70, 255)
    pt = eio_(P.get("point", 0.0)); mh = eio_(P.get("mhands", 0.0)); g = eio_(P.get("grey", 0.0))
    # hanger rods from the pin + canopy bar
    for x in (180, 720): d.line((450, 20, x, 560), fill=steel, width=12)
    d.ellipse((424, 0, 476, 46), fill=(70, 70, 80, 255))
    # seat back (painted metal, chipped, riveted)
    d.rounded_rectangle((160, 560, 740, 930), 60, fill=red)
    d.rounded_rectangle((176, 576, 724, 610), 16, fill=(176, 50, 54, 255))                                 # rolled top edge
    for x in range(200, 720, 64): d.ellipse((x - 5, 590, x + 5, 600), fill=(60, 14, 18, 255))              # rivets
    for (cx, cy, r) in ((220, 680, 14), (700, 760, 10), (240, 860, 9), (660, 640, 8)): d.ellipse((cx - r, cy - r * 0.7, cx + r, cy + r * 0.7), fill=(70, 66, 70, 255))  # chipped paint
    # the grey arms from behind the seat back: they hook over the rolled top edge on both sides of my head and come DOWN to my
    # temples (drawn before me, so my hat and face overlap them); a dark contact shadow where each one bends over the metal
    if g > 0.02:
        gr, gd = (122, 126, 134, 255), (24, 26, 32, 255)
        for side in (-1, 1):
            ox = 370 + side * 190
            pts = ((ox, 600), (ox - side * 30, 578), (370 + side * 112, 584), (370 + side * 92, 640), (370 + side * 82, 700))   # lies ALONG the edge, then bends down
            d.rounded_rectangle((min(ox, 370 + side * 112) - 20, 588, max(ox, 370 + side * 112) + 20, 612), 12, fill=(70, 14, 20, 255))   # contact shadow on the edge
            d.line(pts, fill=gd, width=50, joint="curve"); d.line(pts, fill=gr, width=39, joint="curve")
            d.ellipse((370 + side * 112 - 22, 562, 370 + side * 112 + 22, 604), fill=(104, 108, 116, 255))   # knobbly wrist bone where it bends
            d.line((370 + side * 100 - 10, 650, 370 + side * 100 + 10, 654), fill=(90, 94, 100, 255), width=4)   # crease
    # me (left)
    hx, hy = 370, 735 + br * 1.5
    d.rounded_rectangle((268, 810 + br, 472, 1010), 60, fill=(40, 92, 150, 255))
    d.line((370, 820, 370, 1000), fill=(28, 68, 116, 255), width=5)
    d.ellipse((hx - 62, hy - 70, hx + 62, hy + 74), fill=(176, 134, 110, 255))
    d.chord((hx - 70, hy - 108, hx + 70, hy + 6), 180, 360, fill=(40, 92, 150, 255))                       # blue hat
    d.ellipse((hx - 22, hy - 140, hx + 22, hy - 96), fill=(220, 222, 230, 255))                             # pompom
    d.ellipse((hx - 46, hy + 34, hx - 22, hy + 50), fill=(200, 120, 110, 255)); d.ellipse((hx + 22, hy + 34, hx + 46, hy + 50), fill=(200, 120, 110, 255))  # cold cheeks
    ey = hy + 2
    if g < 0.5 and mh < 0.5:
        d.ellipse((hx - 38, ey, hx - 12, ey + 18), fill=(232, 232, 228, 255)); d.ellipse((hx + 12, ey, hx + 38, ey + 18), fill=(232, 232, 228, 255))
        lk = -4 if pt > 0.3 else 0
        d.ellipse((hx - 28, ey + 4 + lk, hx - 16, ey + 16 + lk), fill=(60, 40, 24, 255)); d.ellipse((hx + 22, ey + 4 + lk, hx + 34, ey + 16 + lk), fill=(60, 40, 24, 255))
    mo = 8 if g > 0.5 else 3
    d.ellipse((hx - 10, hy + 42, hx + 10, hy + 42 + mo * 2), fill=(60, 22, 26, 255))                       # mouth (open when the grey hands close)
    # Mom (right): green coat, cream knit hat, dark hair; head turned up to the fireworks when pointing
    mx, my = 592 + 6 * pt - 40 * mh, 712 + br * 2 - 14 * pt + 10 * mh
    d.rounded_rectangle((492 - 30 * mh, 790 + br * 2, 708, 1010), 64, fill=(46, 84, 70, 255))
    d.ellipse((mx - 70, my - 40, mx + 76, my + 120), fill=(48, 30, 24, 255))                                # hair behind
    d.ellipse((mx - 62, my - 72, mx + 62, my + 76), fill=(190, 146, 120, 255))
    d.chord((mx - 70, my - 112, mx + 70, my + 4), 180, 360, fill=(226, 214, 190, 255))                      # cream knit hat
    for k in range(-3, 4): d.line((mx + k * 18, my - 100, mx + k * 18, my - 40), fill=(200, 188, 166, 255), width=3)
    ey = my - 2; up = -7 * pt
    d.ellipse((mx - 40, ey, mx - 14, ey + 18), fill=(234, 232, 228, 255)); d.ellipse((mx + 12, ey, mx + 38, ey + 18), fill=(234, 232, 228, 255))
    d.ellipse((mx - 28 + 6 * pt, ey + 4 + up, mx - 16 + 6 * pt, ey + 16 + up), fill=(50, 34, 22, 255)); d.ellipse((mx + 24 + 6 * pt, ey + 4 + up, mx + 36 + 6 * pt, ey + 16 + up), fill=(50, 34, 22, 255))
    d.arc((mx - 22, my + 30, mx + 22, my + 60), 20, 160, fill=(120, 50, 50, 255), width=5)                  # smile
    # Mom's arms: rest on the bar / BOTH up pointing / both over my eyes
    dip = -0.10 * math.sin(math.pi * min(1.0, pt * 1.6)) if 0 < pt < 0.62 else 0.0                       # anticipation dip
    p2 = max(0.0, min(1.06, pt + dip + 0.06 * math.sin(math.pi * pt)))                                    # overshoot, settle
    mit = (190, 50, 50, 255)
    for j, (shx, shy, rx, ry, ux, uy, cx_) in enumerate(((520, 840, 560, 960, 650, 500, 338), (676, 840, 640, 960, 724, 540, 402))):
        if mh > 0.02:
            hx2, hy2 = rx + (cx_ - rx) * mh, ry + (hy + 10 - ry) * mh
        else:
            hx2, hy2 = rx + (ux - rx) * p2, ry + (uy - ry) * p2
        elx, ely = (shx + hx2) / 2 + 40 * (1 - mh) * (1 if j else 0.4), (shy + hy2) / 2 + 40
        d.line((shx, shy, elx, ely, hx2, hy2), fill=(30, 60, 50, 255), width=48, joint="curve")
        d.line((shx, shy, elx, ely, hx2, hy2), fill=(46, 84, 70, 255), width=38, joint="curve")
        d.rounded_rectangle((hx2 - 34, hy2 - 30, hx2 + 34, hy2 + 30), 24, fill=mit)
        if mh < 0.02 and p2 > 0.6: d.rounded_rectangle((hx2 + 14, hy2 - 52, hx2 + 34, hy2 - 16), 9, fill=mit)   # mitten thumb/finger aimed up
    # the grey hands over my eyes: palms at my temples, long fingers sliding across, one at a time
    if g > 0.02:
        gr, gd, nail = (126, 130, 138, 255), (24, 26, 32, 255), (60, 56, 52, 255)
        for side in (-1, 1):
            px, py = hx + side * 72, hy - 6
            d.ellipse((px - 34, py - 40, px + 34, py + 40), fill=gd); d.ellipse((px - 28, py - 34, px + 28, py + 34), fill=gr)
            for k in range(4):
                f = max(0.0, min(1.0, g * 4.2 - k * 0.8))
                if f <= 0: continue
                fy = py - 20 + k * 15; L = (96 + 14 * (k in (1, 2))) * f
                tx = px - side * L
                d.line((px, fy, (px + tx) / 2, fy - 4, tx, fy + 2), fill=gd, width=19, joint="curve")
                d.line((px, fy, (px + tx) / 2, fy - 4, tx, fy + 2), fill=gr, width=13, joint="curve")
                d.ellipse((tx - 8, fy - 5, tx + 8, fy + 9), fill=nail)
    # lap bar + the tub front (FG)
    d.rounded_rectangle((170, 1000, 730, 1300), 40, fill=red_d)
    d.rounded_rectangle((186, 1012, 714, 1040), 12, fill=red)
    for x in range(210, 700, 70): d.ellipse((x - 5, 1022, x + 5, 1032), fill=(50, 12, 16, 255))
    d.line((150, 975, 750, 975), fill=(30, 30, 38, 255), width=22); d.line((150, 969, 750, 969), fill=(110, 110, 120, 255), width=6)
    d.rounded_rectangle((300, 948, 356, 998), 18, fill=(40, 92, 150, 255)); d.rounded_rectangle((392, 948, 448, 998), 18, fill=(40, 92, 150, 255))   # my mittens on the bar
    d.line((180, 1300, 720, 1300), fill=(30, 30, 38, 255), width=10)
    return lay

def sc_wheel(P, t):
    C = _wl_static()
    tl = P.get("_tl"); tl = t if tl is None else tl
    lamp = P.get("lamp", 1.0); fwk = P.get("fw", 1.0)
    r = max(eio_(P.get("rise", 1.0)), 1.0 if P.get("top", 0) > 0.5 else 0.0)
    dr = eio_(P.get("drop", 0.0))
    y0 = int(350 * (1 - r) + 550 * dr)
    img = C["s"][y0:y0 + CH].copy()
    tf = t + WL_FW_PHASE                                                                                  # burst clock, shifted so frame 1 + the 1.5 s thumbnail sit in a bloom
    fc, fl = _ff_fw(tf); fl = (0.25 + 0.75 * fl) * fwk
    # the bursts, high to the upper right, with falling sparks
    hues = [(255, 120, 90), (120, 200, 255), (255, 210, 110), (200, 120, 255), (120, 255, 170), (255, 150, 200)]
    for k in range(int(tf / 1.1) - 2, int(tf / 1.1) + 1):
        if k < 0 or fwk < 0.02: continue
        t0 = k * 1.1 + 0.37 * ((k * 7) % 3); dt = tf - t0
        if dt < 0 or dt > 1.8: continue
        bx, by = 560 + (k * 53) % 220, 150 + (k * 31) % 200 + 300 * dr
        hue = hues[k % 6]; R = 30 + 120 * (1 - math.exp(-dt / 0.3)); fade = math.exp(-dt / 0.55) * fwk
        for j in range(16):
            an = j * math.pi / 8
            glow(img, bx + R * math.cos(an), by + R * math.sin(an) + 30 * dt * dt, 4.5, hue, 1.2 * fade)
            glow(img, bx + R * 0.7 * math.cos(an), by + R * 0.7 * math.sin(an) + 22 * dt * dt, 2.5, hue, 0.6 * fade)
        glow(img, bx, by, R, hue, 0.18 * fade)
    glow(img, 760, 200 + 300 * dr, 420, tuple(int(c) for c in fc), 0.16 * fl)                              # the sky wash
    # the car
    lay = np.asarray(_wl_car(P, t, tl, fc, fl), np.float32) / 255
    M = cv2.getRotationMatrix2D(WL_PIV, _wl_angle(P, t, tl), 1.0)
    M[1, 2] -= 560 * dr
    lay = cv2.warpAffine(lay, M, (CW, CH), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
    lay = cv2.GaussianBlur(lay, (0, 0), 1.2)
    m = lay[..., 3:4]
    xr = np.linspace(0, 1, CW, dtype=np.float32)[None, :, None]; yr = np.linspace(0, 1, CH, dtype=np.float32)[:, None, None]
    key = (np.array(fc, np.float32) / 255) * (0.25 + 0.55 * xr) * (1.1 - 0.5 * yr) * fl * 1.3
    light = (0.52 + 0.14 * xr) * lamp + key * lamp
    light = light + np.array((0.10, 0.05, 0.02), np.float32) * yr                                          # fair bulbs: warm from below
    img[:] = img * (1 - m) + lay[..., :3] * light * m
    # long grey arms rising out of the drop to the back of the car (the camera tilted down)
    if dr > 0.05 and P.get("grey", 0) > 0.5:
        cb = 1300 - 560 * dr
        def arms(dd):
            for (bx, kx, tx) in ((120, 40, 250), (560, 690, 520)):
                ky = (CH + cb) / 2 + 80
                for w, c in ((40, (16, 18, 22, 255)), (30, (84, 88, 96, 255))):
                    dd.line((bx, CH + 40, kx, ky, tx, cb + 24), fill=c, width=w, joint="curve")
                dd.ellipse((kx - 20, ky - 22, kx + 20, ky + 22), fill=(70, 74, 80, 255))                   # knobbly elbow
                for j in range(4):                                                                         # fingers curled over the tub's bottom lip
                    fx = tx - 36 + j * 24
                    dd.line((tx, cb + 24, fx, cb - 6, fx + 4, cb - 26), fill=(16, 18, 22, 255), width=16, joint="curve")
                    dd.line((tx, cb + 24, fx, cb - 6, fx + 4, cb - 26), fill=(92, 96, 104, 255), width=10, joint="curve")
        shapes(img, arms, alpha=dr, blur=1.8)
        yr2 = np.clip((np.arange(CH, dtype=np.float32) - (cb + 200)) / 500, 0, 1)[:, None, None]
        img *= 1 - 0.55 * yr2 * dr                                                                         # the drop falls into the dark
    # breath puffs from both of us, snow, haze
    for (bx_, by_, ph) in ((372, 790 - 560 * dr, 0.0), (594, 770 - 560 * dr, 1.4)):
        b = (t * 0.6 + ph) % 1.0
        if b < 0.55: glow(img, bx_ + 40 * b, by_ - 50 * b, 14 + 40 * b, (200, 210, 230), 0.13 * math.sin(b / 0.55 * math.pi))
    particles(img, t, "snow", 30, (0, 0, CW, CH), seed=832, col=(220, 225, 255), s=0.30)
    fog(img, t, 0.04, col=(110, 90, 120), speed=5)                                                          # firework smoke drift
    img *= C["v"]
    return img

SCENES["wheel"] = sc_wheel


# ------------------------------------------------------------------ cartlot (2026-12-26 21:29 run, Reel 84 "Blast Off")
# A supermarket parking lot on a snowy night, from the kid seat of a shopping cart facing backwards at Mom, who runs pushing it
# (the ritual: after shopping she races the cart to the car and yells "blast off" at the last lamp). ONE motivated source type:
# the lot's sodium lamps; each one we pass sweeps a warm orange top light over Mom (CT_LAMP clock), the rest of the lot recedes
# into blue dark behind her toward the far lit store front. Because we roll BACKWARDS the ground lines and lamp posts stream AWAY
# from camera (toward the horizon). Params: spd (0 = stopped, 1 = running), yell 0..1 (Mom's mouth open, big breath puff),
# look 0..1 (Mom looks down at me, smiling), grey 0..1 (a long grey hand rising from under the cart's bottom rack, wrapped round
# my left boot; squeeze pulse on CT_SQ), glint 0..1 (two pale eyes in the dark under the rack), lamp (level), mom 0..1.
CT_HOR = 600
CT_STEP = 0.36                     # Mom's running stride (s); sound.py `cartlot` bed puts a CC0 snow footstep on the same clock
CT_HAND_TOP = 1270                 # grey hand's top at full rise (was 1310: lifted so the under-card area carries the hand)
CT_LAMP = 2.2                      # seconds between lamps passing overhead at spd 1
CT_SQ = (0.25, 0.55)               # squeeze pulses inside each 1.4 s cycle (shot-local)
_CT_CACHE = {}

def _ct_static():
    if "s" in _CT_CACHE: return _CT_CACHE
    rng = np.random.default_rng(8484)
    img = canvas((4, 6, 14), (30, 34, 52))
    sky = np.linspace(0, 1, CT_HOR, dtype=np.float32)[:, None, None]
    img[:CT_HOR] = (np.array((4, 6, 14), np.float32) + (np.array((34, 30, 44), np.float32) - np.array((4, 6, 14), np.float32)) * sky) / 255
    glow(img, 450, CT_HOR - 40, 380, (255, 150, 80), 0.10, sy=0.25)                                         # town glow on low cloud
    def store(d):                                                                                           # far store front (no sign text)
        d.rectangle((190, CT_HOR - 120, 720, CT_HOR + 6), fill=(18, 20, 28, 255))
        d.rectangle((190, CT_HOR - 132, 720, CT_HOR - 118), fill=(28, 30, 40, 255))
        for i in range(9): d.rectangle((214 + i * 56, CT_HOR - 64, 252 + i * 56, CT_HOR - 4), fill=(210, 220, 200, 255))
        d.rectangle((400, CT_HOR - 112, 520, CT_HOR - 88), fill=(200, 60, 50, 255))                         # plain red sign panel
    shapes(img, store, blur=1.4)
    glow(img, 455, CT_HOR - 30, 170, (230, 240, 220), 0.12, sy=0.35)
    def cars(d):                                                                                            # parked cars, dark humps
        for (x, w) in ((70, 150), (250, 130), (640, 140), (810, 160)):
            d.rounded_rectangle((x - w / 2, CT_HOR - 26, x + w / 2, CT_HOR + 14), 16, fill=(10, 11, 16, 255))
            d.rounded_rectangle((x - w / 3, CT_HOR - 50, x + w / 3, CT_HOR - 20), 14, fill=(10, 11, 16, 255))
    shapes(img, cars, blur=1.2)
    g = np.linspace(0, 1, CH - CT_HOR - 10, dtype=np.float32)[:, None, None]                               # snowy asphalt
    img[CT_HOR + 10:] = (np.array((40, 42, 56), np.float32) + (np.array((70, 72, 90), np.float32) - np.array((40, 42, 56), np.float32)) * g) / 255
    n = cv2.GaussianBlur(rng.normal(0, 1, (CH, CW)).astype(np.float32), (0, 0), 6)
    img[CT_HOR + 10:] += n[CT_HOR + 10:, :, None] * 0.025
    _CT_CACHE["s"] = img
    yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)
    _CT_CACHE["v"] = np.clip(1.2 - (((xx - 450) / 720) ** 2 + ((yy - 760) / 1100) ** 2), 0.3, 1)[..., None]
    return _CT_CACHE

def _ct_phase(P, tl):
    return tl * P.get("spd", 1.0)

def _ct_ground(img, P, t, tl, lamp):
    """Parking lines + lamp posts streaming AWAY toward the horizon (we roll backwards). Returns the overhead-lamp key level."""
    ph = _ct_phase(P, tl)
    def lines(d):
        for k in range(8):                                                                                  # cross lines between bays
            u = 1.0 - ((k / 8 + ph * 0.18) % 1.0); z = u ** 2.4
            y = CT_HOR + 14 + (CH - CT_HOR) * z; L = 60 + 820 * z
            for sgn in (-1, 1):
                x0 = 450 + sgn * (90 + 560 * z)
                d.line((x0, y, x0 + sgn * L * 0.6, y + 6 * z), fill=(150, 150, 140), width=max(1, int(1 + 7 * z)))
        d.line((450 - 70, CH, 450 - 4, CT_HOR + 14), fill=(120, 116, 80), width=6)                       # centre lane line
        d.line((450 + 70, CH, 450 + 4, CT_HOR + 14), fill=(120, 116, 80), width=6)
    add_layer(img, lines, 0.42, blur=1.2)
    key = 0.0
    for k in range(4):                                                                                      # lamp posts, both sides
        u = 1.0 - ((k / 4 + ph / (CT_LAMP * 4)) % 1.0); z = u ** 2.4
        key = max(key, math.exp(-((u - 1.0) / 0.10) ** 2))                                                  # the one just behind us
        for sgn in (-1, 1) if k % 2 == 0 else (1, -1):
            if (k + (sgn > 0)) % 2: continue
            xb = 450 + sgn * (120 + 780 * z); yb = CT_HOR + 10 + (CH - CT_HOR) * z * 0.55; h = 40 + 1500 * z
            if yb - h < -200 and z > 0.9: continue
            shapes(img, lambda d, xb=xb, yb=yb, h=h, z=z: (d.line((xb, yb, xb, yb - h), fill=(14, 15, 20, 255), width=max(2, int(3 + 14 * z))),
                                                                d.line((xb, yb - h, xb - 0.06 * h * (1 if xb > 450 else -1), yb - h), fill=(14, 15, 20, 255), width=max(2, int(2 + 10 * z)))),
                   blur=1.0)
            hx = xb - 0.06 * h * (1 if xb > 450 else -1)
            glow(img, hx, yb - h + 6, 6 + 40 * z, (255, 170, 80), 0.9 * lamp)
            glow(img, hx, yb - h + 6, 30 + 160 * z, (255, 150, 70), 0.10 * lamp)
            glow(img, xb, yb + 4, 20 + 260 * z, (255, 160, 80), 0.07 * lamp, sy=0.3)                       # pool on the snow
    return key * lamp

def _ct_mom(img, P, t, tl, key, lamp):
    k = P.get("mom", 1.0)
    if k <= 0: return
    spd = P.get("spd", 1.0); ph = (tl / CT_STEP) % 2.0
    bob = 12 * abs(math.sin(math.pi * tl / CT_STEP)) * spd
    yl = eio_(P.get("yell", 0.0)); lk = eio_(P.get("look", 0.0))
    oy = -bob; X = lambda x: x; Y = lambda y: y + oy
    coat, coat_d = (52, 96, 132, 255), (24, 46, 66, 255)
    def body(d):
        for j, sx in enumerate((372, 528)):                                                                  # running legs (alternate)
            s = math.sin(math.pi * (ph + j)) * spd
            d.line((X(sx), Y(1050), X(sx + 40 * s), Y(1300), X(sx - 30 * s), Y(1560 - 40 * max(0, s))), fill=(26, 26, 34, 255), width=70, joint="curve")
            d.rounded_rectangle((X(sx - 30 * s) - 48, Y(1540 - 40 * max(0, s)), X(sx - 30 * s) + 50, Y(1600 - 40 * max(0, s))), 18, fill=(60, 40, 30, 255))
        d.polygon([(X(338), Y(700)), (X(562), Y(700)), (X(590), Y(1090)), (X(310), Y(1090))], fill=coat)  # long puffer, leaning in
        for yy in (800, 900, 1000): d.line((X(322), Y(yy), X(578), Y(yy)), fill=coat_d, width=4)
        d.rounded_rectangle((X(386), Y(640), X(514), Y(722)), 26, fill=(170, 60, 70, 255))                   # red scarf
        fd = 1.0 - 0.24 * max(0.0, key - 0.5) / 0.5                                                          # face/hat dim under a full lamp so the sweep never blows them out
        d.ellipse((X(392), Y(500), X(508), Y(652)), fill=(int(206 * fd), int(160 * fd), int(130 * fd), 255))   # face
        d.chord((X(384), Y(452), X(516), Y(584)), 180, 360, fill=(int(176 * fd), int(166 * fd), int(150 * fd), 255))   # oat knit hat
        d.rectangle((X(384), Y(512), X(516), Y(540)), fill=(150, 140, 126, 255))
        ey = Y(578 + 6 * lk)
        for ex in (430, 470):
            if lk > 0.5: d.arc((X(ex - 12), ey - 8, X(ex + 12), ey + 8), 200, 340, fill=(40, 26, 22, 255), width=4)   # smiling eyes, looking down at me
            else: d.ellipse((X(ex - 10), ey - 6, X(ex + 10), ey + 6), fill=(40, 26, 22, 255))
        if yl > 0.05: d.ellipse((X(432), Y(606), X(468), Y(612 + 34 * yl)), fill=(70, 24, 28, 255))           # mouth open (yelling)
        else: d.line((X(434), Y(618), X(450), Y(622), X(466), Y(618)), fill=(120, 60, 56, 255), width=4)      # mouth shut, a small smile
        for (sx, ex_, hx) in ((350, 250, 290), (550, 650, 610)):                                             # arms, elbows out, to the handle
            d.line((X(sx), Y(740), X(ex_), Y(930), hx, 1100), fill=coat_d, width=56, joint="curve")
            d.line((X(sx), Y(740), X(ex_), Y(930), hx, 1100), fill=coat, width=44, joint="curve")
            d.ellipse((X(ex_) - 12, Y(930) - 7, X(ex_) + 12, Y(930) + 7), fill=coat_d)                       # elbow crease
    shapes(img, body, alpha=k, blur=1.3)
    kf = key if key <= 0.6 else 0.6 + 0.4 * (key - 0.6)                                                     # soft-knee the sweep on her face (was blowing out at the yell)
    add_layer(img, lambda d: d.chord((X(384), Y(452), X(516), Y(584)), 180, 360, fill=(255, 170, 90)), 0.10 * kf * k, blur=6)   # lamp on her hat
    glow(img, 450, Y(560), 120, (255, 160, 90), 0.10 * kf * k, sy=1.2)                                      # sweep over her face
    glow(img, 450, Y(860), 220, (255, 150, 80), 0.10 * key * k, sy=1.4)
    add_layer(img, lambda d: d.line((X(310), Y(1090), X(338), Y(700), X(392), Y(560)), fill=(150, 170, 220), width=5), 0.16 * lamp * k, blur=4)   # cool rim from the store
    add_layer(img, lambda d: (d.line((X(326), Y(745), X(226), Y(930), 266, 1080), fill=(255, 170, 100), width=5),
                              d.line((X(574), Y(745), X(674), Y(930), 634, 1080), fill=(255, 170, 100), width=5)), (0.10 + 0.25 * key) * k, blur=3)   # lamp rim on her arms
    br = (tl * 0.9) % 1.0
    a = math.sin(min(br, 0.6) / 0.6 * math.pi) if br < 0.6 else 0.0
    a = max(a, 0.6 * yl)
    if a > 0: glow(img, 452, Y(640 + 30 * yl) - 50 * br, 20 + 60 * br + 30 * yl, (210, 215, 235), 0.15 * a * k)   # breath puff below the mouth (on the yell it was whiting out her face)

def _ct_cart(img, P, t, tl):
    """Foreground: the cart's handle bar with Mom's gloves on it, the fold-down seat wires, my boots through the leg holes, the
    bottom rack in the dark below, and (grey) the hand coming up through it round my left ankle; (glint) eyes under the rack."""
    sh = 3 * math.sin(tl * 2 * math.pi / CT_STEP) * P.get("spd", 1.0)                                       # rattle
    def rack(d):
        d.rectangle((0, 1440, CW, CH), fill=(6, 7, 10, 255))                                                # dark under the cart
        for i in range(-2, 20):                                                                             # bottom rack wires
            d.line((i * 56 + sh, 1460, i * 56 - 40 + sh, CH), fill=(90, 94, 104, 255), width=4)
        d.line((0, 1462 + sh, CW, 1462 + sh), fill=(110, 114, 124, 255), width=8)
    shapes(img, rack, blur=1.0)
    gl = eio_(P.get("glint", 0.0))
    if gl > 0.02:
        # a faint grey brow/cheek shape catches the lamp under the rack, so the eyes read as a FACE at phone size (r 9 -> 12)
        add_layer(img, lambda d: d.arc((340 + sh, 1500, 478 + sh, 1600), 200, 340, fill=(120, 124, 128), width=5), 0.55 * gl, blur=2.0)
        for ex in (382, 436): glow(img, ex + sh, 1540, 12, (235, 235, 215), 1.0 * gl, sy=0.6); glow(img, ex + sh, 1540, 26, (200, 200, 190), 0.28 * gl)
    def seat(d):
        for i in range(12):                                                                                 # seat flap wires (vertical)
            x = 110 + i * 62
            d.line((x + sh, 1110, x + sh, 1300), fill=(120, 124, 136, 255), width=5)
        for y in (1180, 1250): d.line((90 + sh, y, 820 + sh, y), fill=(120, 124, 136, 255), width=5)
        d.rounded_rectangle((40 + sh, 1080, 860 + sh, 1136), 22, fill=(170, 34, 40, 255))                  # red plastic handle
        d.line((70 + sh, 1092, 830 + sh, 1092), fill=(230, 90, 90, 255), width=4)                           # handle highlight
        for hx in (290, 610):                                                                               # Mom's gloves on it
            d.rounded_rectangle((hx - 58 + sh, 1060, hx + 58 + sh, 1146), 30, fill=(46, 40, 44, 255))
            for f in range(4): d.line((hx - 40 + f * 26 + sh, 1070, hx - 40 + f * 26 + sh, 1138), fill=(30, 26, 30, 255), width=3)
    shapes(img, seat, blur=1.1)
    bt = 10 * math.sin(tl * 2 * math.pi / (CT_STEP * 2))
    def boots(d):                                                                                           # my legs through the leg holes
        for j, bx in enumerate((340, 560)):
            o = bt if j else -bt
            d.line((bx + sh, 1140, bx + 4 + sh, 1320 + o), fill=(40, 52, 96, 255), width=66)
            d.rounded_rectangle((bx - 44 + sh, 1300 + o, bx + 52 + sh, 1420 + o), 22, fill=(150, 40, 46, 255))   # red rain boots
            d.ellipse((bx - 40 + sh, 1390 + o, bx + 70 + sh, 1440 + o), fill=(110, 28, 34, 255))
    shapes(img, boots, blur=1.2)
    g = eio_(P.get("grey", 0.0))
    if g > 0.02:
        tlp = tl % 1.4; pul = max(math.exp(-((tlp - tp) / 0.07) ** 2) for tp in CT_SQ)
        grey, dk = (118, 122, 130, 255), (22, 24, 30, 255)
        bx = 340 + sh - bt
        def hand(d):
            top = CH + 40 - (CH + 40 - CT_HAND_TOP) * g
            d.line(((bx - 150, CH + 40), (bx - 110, 1480), (bx - 56, top + 30)), fill=dk, width=92, joint="curve")   # forearm up through the rack
            d.line(((bx - 150, CH + 40), (bx - 110, 1480), (bx - 56, top + 30)), fill=grey, width=78, joint="curve")
            d.ellipse((bx - 110, top - 20, bx - 10, top + 120), fill=grey)                                  # back of the hand
            for j in range(4):                                                                              # long fingers wrapping round the boot
                y = top - 20 + j * 34 + 4 * pul
                pts = [(bx - 60, y), (bx + 10, y - 14 - 5 * pul), (bx + 66, y + 4), (bx + 84 - 8 * pul, y + 40)]
                d.line(pts, fill=dk, width=38, joint="curve"); d.line(pts, fill=grey, width=28, joint="curve")
                for f in (1, 2): d.line((pts[f][0] - 4, pts[f][1] - 9, pts[f][0] + 4, pts[f][1] + 9), fill=(72, 74, 82, 255), width=3)   # knuckle creases
                tx, ty = pts[-1]; d.ellipse((tx - 11, ty - 4, tx + 13, ty + 18), fill=(46, 44, 40, 255))     # dark nails
        shapes(img, hand, alpha=g, blur=1.2)
        tp_ = CH + 40 - (CH + 40 - CT_HAND_TOP) * g
        add_layer(img, lambda d: d.arc((bx - 60, tp_ - 20, bx + 80, tp_ + 100), 200, 330, fill=(255, 170, 100), width=4), 0.22 * g, blur=2)   # lamp rim on the knuckles

def sc_cartlot(P, t):
    C = _ct_static(); tl = P.get("_tl"); tl = t if tl is None else tl
    lamp = P.get("lamp", 1.0)
    img = C["s"].copy()
    key = _ct_ground(img, P, t, tl, lamp)
    _ct_mom(img, P, t, tl, key, lamp)
    _ct_cart(img, P, t, tl)
    particles(img, t, "snow", 50, (0, 0, CW, CH), seed=8485, col=(255, 220, 190), s=0.32)
    fog(img, t, 0.04, col=(120, 100, 110), speed=6)
    img *= C["v"] * 0.95
    return img

SCENES["cartlot"] = sc_cartlot

class XDraw:
    """2026-12-27: drawing proxy that scales + moves everything drawn through it about a pivot (coordinates, widths, radii), so a
    figure written at one size can be placed smaller/farther without rewriting its numbers: shapes(img, lambda d: fn(XDraw(d, k, px, py)))."""
    def __init__(self, d, k=1.0, px=450, py=800, dx=0, dy=0):
        self.d, self.k, self.px, self.py, self.dx, self.dy = d, k, px, py, dx, dy
    def P(self, x, y): return (self.px + (x - self.px) * self.k + self.dx, self.py + (y - self.py) * self.k + self.dy)
    def _pts(self, xy):
        if len(xy) and isinstance(xy[0], (tuple, list)): return [self.P(*q) for q in xy]
        return [c for i in range(0, len(xy), 2) for c in self.P(xy[i], xy[i + 1])]
    def _box(self, b): (x0, y0), (x1, y1) = self.P(b[0], b[1]), self.P(b[2], b[3]); return (x0, y0, x1, y1)
    def _w(self, kw):
        if "width" in kw: kw["width"] = max(1, int(round(kw["width"] * self.k)))
        return kw
    def line(self, xy, **kw): self.d.line(self._pts(xy), **self._w(kw))
    def polygon(self, xy, **kw): self.d.polygon(self._pts(xy), **self._w(kw))
    def ellipse(self, b, **kw): self.d.ellipse(self._box(b), **self._w(kw))
    def rectangle(self, b, **kw): self.d.rectangle(self._box(b), **self._w(kw))
    def rounded_rectangle(self, b, r=0, **kw): self.d.rounded_rectangle(self._box(b), max(0, r * self.k), **self._w(kw))
    def chord(self, b, a0, a1, **kw): self.d.chord(self._box(b), a0, a1, **self._w(kw))
    def arc(self, b, a0, a1, **kw): self.d.arc(self._box(b), a0, a1, **self._w(kw))

# ------------------------------------------------------------------ haywagon (2026-12-27 00:29 run, Reel 85 "Whistle Back")
# Grandpa's tractor pulling the hay wagon home across a snowy field at night, from my seat in the hay facing forward at his back.
# ONE motivated source: the oil lantern hung on the tractor's rear left fender (warm, swaying with the bumps); it lights Grandpa's
# plaid coat, the near tyre and the front of the wagon; everything else is blue snow-light, with the far barn window (home, "two
# fences away") a tiny warm point on the horizon. We move FORWARD, so fence posts on both sides stream TOWARD camera and out.
# Params: spd (0 stopped .. 1 rolling), look 0..1 (Grandpa looks back over his left shoulder), scarf 0..1 (scarf pulled up over his
# mouth), whistle 0..1 (puckered lips + breath, only readable with the scarf down), wave 0..1 (his right hand raised, waving),
# hay 0..1 (loose straws lifting off the wagon floor and drifting past, as if something behind me sat up), grey 0..1 (a long grey
# hand coming over my left shoulder from behind and resting on my coat; slow squeeze on HW_SQ), lamp (level).
HW_HOR = 700
HW_BUMP = 0.9                      # field-bump clock (s); sound.py `haywagon` bed puts the wagon creak on the same clock
HW_POST = 1.6                      # seconds between fence posts passing at spd 1
HW_SQ = (0.4,)                     # squeeze pulse inside each 1.6 s cycle (shot-local)
_HW_CACHE = {}

def _hw_static():
    if "s" in _HW_CACHE: return _HW_CACHE
    rng = np.random.default_rng(8585)
    img = canvas((3, 5, 14), (26, 32, 54))
    sky = np.linspace(0, 1, HW_HOR, dtype=np.float32)[:, None, None]
    img[:HW_HOR] = (np.array((3, 5, 14), np.float32) + (np.array((30, 34, 58), np.float32) - np.array((3, 5, 14), np.float32)) * sky) / 255
    for i in range(70):                                                                                     # faint stars
        glow(img, rng.uniform(0, CW), rng.uniform(0, HW_HOR - 120), rng.uniform(0.8, 1.6), (210, 220, 255), rng.uniform(0.15, 0.45))
    def far(d):                                                                                             # tree line + barn on the horizon
        for x in range(-20, CW + 40, 34):
            h = 30 + 26 * math.sin(x * 0.07) + 14 * math.sin(x * 0.19)
            d.polygon([(x - 26, HW_HOR + 4), (x, HW_HOR - h), (x + 26, HW_HOR + 4)], fill=(8, 10, 18, 255))
        d.polygon([(600, HW_HOR + 4), (600, HW_HOR - 44), (640, HW_HOR - 70), (680, HW_HOR - 44), (680, HW_HOR + 4)], fill=(10, 10, 16, 255))
    shapes(img, far, blur=1.2)
    glow(img, 640, HW_HOR - 30, 4, (255, 200, 120), 1.0); glow(img, 640, HW_HOR - 30, 28, (255, 170, 90), 0.12)   # barn window = home
    g = np.linspace(0, 1, CH - HW_HOR, dtype=np.float32)[:, None, None]                                     # snowy field
    img[HW_HOR:] = (np.array((44, 52, 78), np.float32) + (np.array((86, 96, 128), np.float32) - np.array((44, 52, 78), np.float32)) * g) / 255
    n = cv2.GaussianBlur(rng.normal(0, 1, (CH, CW)).astype(np.float32), (0, 0), 5)
    img[HW_HOR:] += n[HW_HOR:, :, None] * 0.02
    _HW_CACHE["s"] = img
    yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)
    _HW_CACHE["v"] = np.clip(1.22 - (((xx - 450) / 700) ** 2 + ((yy - 820) / 1050) ** 2), 0.3, 1)[..., None]
    return _HW_CACHE

def _hw_bump(P, tl):
    return 7 * math.sin(2 * math.pi * tl / HW_BUMP) * P.get("spd", 1.0) + 3 * math.sin(2 * math.pi * tl / (HW_BUMP * 2.7))

def _hw_field(img, P, t, tl):
    """Wheel ruts converging to the barn + fence posts on both sides streaming toward camera (we roll forward)."""
    ph = tl * P.get("spd", 1.0)
    def ruts(d):
        for sx in (-1, 1):
            d.line((450 + sx * 360, CH, 640 + sx * 8, HW_HOR + 4), fill=(56, 62, 88), width=16)
    add_layer(img, ruts, 0.18, blur=3)
    def posts(d):
        for k in range(5):
            u = (k / 5 + ph / (HW_POST * 5)) % 1.0; z = u ** 2.6                                           # 0 = far, 1 = at camera
            for sgn in (-1, 1):
                x = 640 + sgn * (40 + 900 * z) - 190 * z; y = HW_HOR + 6 + (CH - HW_HOR) * z * 0.45; h = 12 + 520 * z
                w = max(2, int(2 + 26 * z))
                d.line((x, y, x, y - h), fill=(14, 14, 20, 255), width=w)
                if k < 4:                                                                                   # wire to the next post (sagging)
                    u2 = ((k + 1) / 5 + ph / (HW_POST * 5)) % 1.0
                    if u2 > u:
                        z2 = u2 ** 2.6; x2 = 640 + sgn * (40 + 900 * z2) - 190 * z2; y2 = HW_HOR + 6 + (CH - HW_HOR) * z2 * 0.45; h2 = 12 + 520 * z2
                        d.line((x, y - h * 0.8, (x + x2) / 2, (y - h * 0.8 + y2 - h2 * 0.8) / 2 + 6 * z2, x2, y2 - h2 * 0.8), fill=(30, 30, 40, 255), width=max(1, int(1 + 3 * z)))
    shapes(img, posts, blur=1.1)

HW_K, HW_PY = 0.7, 1060
HW_SHX = 110                       # my shoulder + the grey hand moved in from the left edge (r2: cut off at hook zoom)           # tractor + Grandpa drawn at full size, scaled 0.7 about y 1060 (sits on the field, head above the horizon)

def _hw_tractor(img, P, t, tl, b, lamp):
    """Tractor from behind: two big rear tyres, the seat, Grandpa (red plaid coat, cap), the lantern on the left fender."""
    _shapes = globals()['shapes']
    def shapes(img_, fn, alpha=1.0, blur=0): _shapes(img_, lambda d: fn(XDraw(d, HW_K, 450, HW_PY)), alpha=alpha, blur=blur)
    _glow = globals()['glow']
    def glow(img_, x, y, r, col, s_=1.0, sy=1.0):
        X_, Y_ = 450 + (x - 450) * HW_K, HW_PY + (y - HW_PY) * HW_K; _glow(img_, X_, Y_, r * HW_K, col, s_, sy)
    _add = globals()['add_layer']
    def add_layer(img_, fn, s_=1.0, blur=0): _add(img_, lambda d: fn(XDraw(d, HW_K, 450, HW_PY)), s_, blur)
    lk = eio_(P.get("look", 0.0)); sc = eio_(P.get("scarf", 0.0)); wh = P.get("whistle", 0.0); wv = eio_(P.get("wave", 0.0))
    Y = lambda y: y + b * 0.6
    rot = tl * P.get("spd", 1.0) * 2.2
    def tyres(d):
        for cx in (200, 700):
            d.ellipse((cx - 190, Y(720), cx + 190, Y(1100)), fill=(12, 12, 16, 255))
            for j in range(9):                                                                              # turning tread lugs
                a = rot + j * 2 * math.pi / 9; s = math.sin(a)
                if math.cos(a) < 0: continue
                d.line((cx - 180 * math.cos(a) * 0 + (170 if cx < 450 else -170) * 0, Y(910 + 180 * s) - 4, cx + (176 if cx > 450 else -176) * math.cos(a), Y(910 + 180 * s) + 4), fill=(52, 50, 60, 255), width=15)   # r6: lugs lifted (were 30,30,38 = lost at phone size)
            d.arc((cx - 186, Y(724), cx + 186, Y(1096)), 150 if cx < 450 else 300, 240 if cx < 450 else 30, fill=(70, 62, 58, 255), width=5)  # rim catch-light, lantern side
            d.ellipse((cx - 60, Y(850), cx + 60, Y(970)), fill=(96, 22, 24, 255))                           # red hub
        d.rectangle((300, Y(840), 600, Y(1000)), fill=(62, 16, 18, 255))                                   # red body between the tyres
        d.rectangle((420, Y(1000), 480, Y(1140)), fill=(40, 34, 30, 255))                                   # drawbar to the wagon
        for cx in (200, 700): d.chord((cx - 200, Y(722), cx + 200, Y(900)), 180, 360, fill=(84, 20, 22, 255))    # fenders (in shadow: only the lantern side warms)
    shapes(img, tyres, blur=1.2)
    gx, hy = 450, Y(520)                                                                                    # Grandpa
    plaid, plaid_d = (112, 34, 34, 255), (56, 16, 18, 255)    # r2: darker, the lantern was pushing it to orange
    def gpa(d):
        d.rounded_rectangle((330, Y(800), 570, Y(860)), 20, fill=(30, 26, 24, 255))                         # seat
        d.polygon([(340, Y(600)), (560, Y(600)), (590, Y(840)), (310, Y(840))], fill=plaid)                 # back in a plaid coat
        for xx in range(320, 590, 46): d.line((xx, Y(600), xx + 8, Y(840)), fill=plaid_d, width=6)
        for yy in range(630, 840, 52): d.line((316, Y(yy), 584, Y(yy)), fill=plaid_d, width=6)
        ax = 600 - 20 * wv
        if wv > 0.05:                                                                                       # right arm up, waving
            sw = 26 * math.sin(2 * math.pi * tl / 0.7) * wv
            d.line((540, Y(640), 620, Y(560 - 60 * wv), 640 + sw, Y(430 - 90 * wv)), fill=plaid_d, width=50, joint="curve")
            d.line((540, Y(640), 620, Y(560 - 60 * wv), 640 + sw, Y(430 - 90 * wv)), fill=plaid, width=40, joint="curve")
            d.ellipse((610 + sw, Y(380 - 90 * wv), 676 + sw, Y(450 - 90 * wv)), fill=(196, 150, 120, 255))   # bare hand
        else:
            d.line((550, Y(640), 600, Y(760), 520, Y(800)), fill=plaid, width=40, joint="curve")            # arm to the wheel
        d.line((350, Y(640), 300, Y(760), 380, Y(800)), fill=plaid, width=40, joint="curve")
        # head: from behind (look 0) to three-quarter over his left shoulder (look 1)
        hx = gx - 30 * lk
        d.ellipse((hx - 72, hy - 80, hx + 72, hy + 84), fill=(int(70 + 112 * lk), int(56 + 86 * lk), int(50 + 66 * lk), 255))   # face shows as he turns (r5: dimmer, read white-hot at phone size)
        d.ellipse((hx - 78, hy - 30, hx + 78, hy + 40), outline=(220, 220, 214, 255), width=0)
        d.chord((hx - 84, hy - 110, hx + 84, hy + 6), 180, 360, fill=(40, 70, 50, 255))                    # green cap
        if lk > 0.3: d.rectangle((hx - 84 - 40 * lk, hy - 30, hx + 84 - 40 * lk, hy - 14), fill=(30, 54, 38, 255))   # cap brim (hidden from behind)
        if lk > 0.3:
            ey = hy + 4
            for ex in (hx - 40, hx - 4):
                d.line((ex - 12, ey - 14, ex + 12, ey - 16), fill=(230, 230, 224, 255), width=6)            # white bushy brows
                d.ellipse((ex - 8, ey - 6, ex + 8, ey + 6), fill=(30, 22, 20, 255))
            d.chord((hx - 70, hy + 10, hx + 50, hy + 96), 0, 180, fill=(226, 226, 220, 255))                 # white beard
            if sc < 0.5:
                if wh > 0.05: d.ellipse((hx - 30, hy + 36, hx - 10, hy + 58), fill=(70, 30, 30, 255))       # puckered lips (whistling)
                else: d.line((hx - 40, hy + 46, hx - 20, hy + 50, hx, hy + 46), fill=(110, 60, 56, 255), width=4)
        sy = hy + 130 - 100 * sc                                                                            # green-wool scarf rising
        d.rounded_rectangle((hx - 92, sy - 6, hx + 72, sy + 64), 24, fill=(46, 96, 64, 255))
        for k in range(4): d.line((hx - 80 + k * 40, sy, hx - 80 + k * 40, sy + 60), fill=(34, 74, 48, 255), width=4)   # knit ribs
    shapes(img, gpa, blur=1.3)
    sw = 14 * math.sin(2 * math.pi * tl / HW_BUMP + 0.8)                                                    # lantern on the left fender
    lx, ly = 120 + sw, Y(690)
    shapes(img, lambda d: (d.line((140, Y(620), lx, ly - 40), fill=(20, 20, 20, 255), width=4),
                           d.rounded_rectangle((lx - 22, ly - 40, lx + 22, ly + 30), 8, fill=(60, 50, 30, 255)),
                           d.rectangle((lx - 14, ly - 30, lx + 14, ly + 20), fill=(255, 200, 120, 255))), blur=1.0)
    glow(img, lx, ly - 5, 16, (255, 210, 130), 0.9 * lamp)
    glow(img, lx, ly, 210, (255, 160, 80), 0.16 * lamp)
    glow(img, 360, Y(700), 260, (255, 150, 80), 0.06 * lamp, sy=1.3)                                        # warm light across his back
    add_layer(img, lambda d: d.line((340, Y(600), 310, Y(840)), fill=(255, 170, 100), width=8), 0.35 * lamp, blur=4)   # lantern rim on his coat
    if lk > 0.3:
        glow(img, gx - 60, hy + 10, 90, (255, 170, 100), 0.07 * lamp * lk * (1 - 0.3 * wh))                 # lantern on his turned face (soft)
    br = (tl * 0.8) % 1.0                                                                                   # breath: through the scarf it fogs, whistling it streams
    a = math.sin(min(br, 0.6) / 0.6 * math.pi) if br < 0.6 else 0.0
    if a > 0: glow(img, gx - 30 - 90 * lk - 40 * br, hy + 70 - 20 * br, 18 + 40 * br, (210, 215, 235), (0.09 + 0.03 * wh) * a)   # r5: puff drifts out BELOW/left of the mouth, not over the face

def _hw_wagon(img, P, t, tl, b, lamp):
    """Foreground: the wagon's front rail with my red mittens on it, hay on the floor, my left shoulder bottom-left; (hay) straws
    lifting and drifting past; (grey) the long grey hand over my left shoulder from behind."""
    def front(d):
        d.rectangle((0, 1150 + b, CW, 1600), fill=(30, 26, 20, 255))                                        # wagon floor (dark)
        for y in (1150, 1194): d.rectangle((0, y + b, CW, y + 36 + b), fill=(96, 70, 44, 255))              # front rail planks
        for y in (1150, 1194): d.line((0, y + 4 + b, CW, y + 4 + b), fill=(130, 98, 62, 255), width=3)
        for x in (60, 840): d.rectangle((x - 16, 1080 + b, x + 16, 1240 + b), fill=(80, 58, 36, 255))         # stakes
    shapes(img, front, blur=1.0)
    rng = np.random.default_rng(858)
    def hay(d):                                                                                             # hay heaped on the floor
        for i in range(160):
            x = rng.uniform(-40, CW + 40); y = rng.uniform(1250, CH + 20); a = rng.uniform(-0.9, 0.9); L = rng.uniform(40, 110)
            c = int(rng.uniform(150, 215))
            d.line((x, y + b, x + L * math.cos(a), y + b - L * math.sin(a)), fill=(c, int(c * 0.82), int(c * 0.45), 255), width=3)
    shapes(img, hay, blur=0.9)
    glow(img, 300, 1260 + b, 300, (255, 160, 80), 0.10 * lamp, sy=0.6)                                    # lantern spill on the hay
    def mitts(d):
        for mx in (300, 600):
            d.rounded_rectangle((mx - 50, 1120 + b, mx + 50, 1200 + b), 26, fill=(170, 36, 40, 255))
            d.ellipse((mx - 66 + (0 if mx > 450 else 100), 1130 + b, mx - 30 + (0 if mx > 450 else 100), 1172 + b), fill=(150, 30, 36, 255))   # thumbs
    shapes(img, mitts, blur=1.1)
    def shoulder(d):                                                                                        # my left shoulder (blue coat)
        d = XDraw(d, 1.0, dx=HW_SHX)
        d.ellipse((-260, 1330 + b, 330, 1880 + b), fill=(36, 56, 104, 255))
        d.arc((-260, 1330 + b, 330, 1880 + b), 200, 330, fill=(60, 84, 140, 255), width=6)
    shapes(img, shoulder, blur=1.2)
    hy_ = eio_(P.get("hay", 0.0))
    if hy_ > 0.02:                                                                                          # straws lifting and drifting forward
        for i in range(26):
            u = ((i * 0.137 + tl * 0.35) % 1.0)
            x = 80 + (i * 97) % 760 + 40 * math.sin(i + tl); y = 1580 - 900 * u * hy_
            a = i * 0.7 + tl * 2
            add_layer(img, lambda d, x=x, y=y, a=a: d.line((x, y, x + 34 * math.cos(a), y + 34 * math.sin(a)), fill=(255, 210, 120), width=3), 0.45 * hy_ * (1 - u), blur=0.8)
    g = eio_(P.get("grey", 0.0))
    if g > 0.02:
        tlp = tl % 1.6; pul = max(math.exp(-((tlp - tp) / 0.10) ** 2) for tp in HW_SQ)
        grey, dk = (118, 122, 130, 255), (22, 24, 30, 255)
        def hand(d):
            d = XDraw(d, 1.0, dx=HW_SHX)
            ox = -240 * (1 - g)                                                                             # slides in over the shoulder
            d.line(((-120 + ox, 1620 + b), (60 + ox, 1360 + b), (200 + ox, 1330 + b)), fill=dk, width=96, joint="curve")   # forearm over my shoulder
            d.line(((-120 + ox, 1620 + b), (60 + ox, 1360 + b), (200 + ox, 1330 + b)), fill=grey, width=82, joint="curve")
            d.ellipse((170 + ox, 1290 + b, 290 + ox, 1400 + b), fill=grey)                                  # back of the hand
            for j in range(4):                                                                              # long fingers draped down my coat
                x = 210 + ox + j * 30; y = 1350 + b + 6 * pul
                pts = [(x, y), (x + 40, y + 30 + 4 * pul), (x + 52, y + 110 + 8 * pul), (x + 40, y + 170 + 6 * pul)]
                d.line(pts, fill=dk, width=34, joint="curve"); d.line(pts, fill=grey, width=24, joint="curve")
                d.line((pts[1][0] - 9, pts[1][1] + 2, pts[1][0] + 9, pts[1][1] - 2), fill=(72, 74, 82, 255), width=3)   # knuckle crease
                tx, ty = pts[-1]; d.ellipse((tx - 11, ty - 6, tx + 11, ty + 16), fill=(46, 44, 40, 255))     # dark nails
        shapes(img, hand, alpha=g, blur=1.2)
        add_layer(img, lambda d: d.arc((140 + HW_SHX - 240 * (1 - g), 1280 + b, 320 + HW_SHX - 240 * (1 - g), 1420 + b), 200, 330, fill=(255, 170, 100), width=4), 0.30 * g * lamp, blur=2)   # lantern rim on the knuckles

def sc_haywagon(P, t):
    C = _hw_static(); tl = P.get("_tl"); tl = t if tl is None else tl
    lamp = P.get("lamp", 1.0)
    img = C["s"].copy()
    b = _hw_bump(P, tl)
    _hw_field(img, P, t, tl)
    _hw_tractor(img, P, t, tl, b, lamp)
    _hw_wagon(img, P, t, tl, b, lamp)
    particles(img, t, "snow", 46, (0, 0, CW, CH), seed=8586, col=(230, 225, 235), s=0.30)
    fog(img, t, 0.04, col=(110, 120, 150), speed=8)
    img *= C["v"] * 0.95
    return img

SCENES["haywagon"] = sc_haywagon
