import math, os, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from art import *
from art import _wrap
import sound
import voice

W, H, FPS = 1080, 1920, 30
HI = (205, 255, 70)
REDT = (235, 45, 45)

# ------------------------------------------------------------------ timing
def chunks_of(shot):
    if "say" in shot:
        n = len(shot["say"].split())
        return [(shot["say"], 0.7 + 0.4 * n, True)]
    out = []
    for c in shot["text"].split("|"):
        c = c.strip(); n = len(c.replace("*", "").split())
        out.append((c, 0.2 + 0.32 * n, False))
    return out

def voiced(shot):
    """Caption chunks stretched so they cover the narration, plus (offset, audio) voice clips for the shot.
    Plain captions are read by the narrator one sentence at a time; the chunks of a sentence share its
    spoken length in proportion to their word count. Italic 'say' lines are read by the monster voice.
    A 'hook' shot speaks the hook while a separate short on-screen 'card' is up from frame 1."""
    if "hook" in shot:
        a = voice.speak(shot["hook"], "narrator")
        return [(shot["card"], 0.05 + len(a) / voice.SR + 0.3, "card")], [(0.05, a)]
    ch = chunks_of(shot); clips = []
    if "say" in shot:
        a = voice.speak(shot["say"], "monster")
        d = max(ch[0][1], 0.15 + len(a) / voice.SR + 0.35)
        return [(ch[0][0], d, True)], [(0.15, a)]
    groups, cur = [], []
    for c in ch:
        cur.append(c)
        if c[0].rstrip("*").rstrip()[-1:] in ".?!": groups.append(cur); cur = []
    if cur: groups.append(cur)
    out, at = [], 0.0
    for g in groups:
        a = voice.speak(" ".join(c[0] for c in g), "narrator")
        base = sum(c[1] for c in g); need = 0.05 + len(a) / voice.SR + 0.2
        k = max(1.0, need / base)
        clips.append((at + 0.05, a))
        for txt, d, s in g: out.append((txt, d * k, s)); at += d * k
    return out, clips

def plan(story):
    t = 0; out = []; clips = []
    for sh in story["shots"]:
        ch, cl = voiced(sh); dur = sum(c[1] for c in ch) + sh.get("hold", 0.25)
        clips += [(t + o, a) for o, a in cl]
        out.append((t, dur, sh, ch)); t += dur
    story["_voice"] = clips
    return out, t

def V(v, k):
    if isinstance(v, list) and len(v) == 2 and all(isinstance(x, (int, float)) for x in v):
        return lerp(v[0], v[1], eio(k))
    return v

# ------------------------------------------------------------------ scenes
_bg = {}
def bg(name):
    if name not in _bg:
        _bg[name] = {"kitchen": bg_kitchen, "bedroom": lambda: bg_bedroom(True), "hall": bg_hall, "living": bg_living, "snowyard": bg_snowyard, "tvroom": bg_tvroom, "closetroom": bg_closetroom}[name]()
    return _bg[name]

def dark_bg(c1=(14, 20, 44), c2=(4, 6, 14)):
    key = ("dark", c1, c2)
    if key not in _bg: _bg[key] = Image.fromarray(vgrad(CH, CW, c1, c2).copy())
    return _bg[key]

def render_scene(sh, k, t, story):
    P = {key: V(v, k) for key, v in sh.get("p", {}).items()}
    sc = sh["scene"]
    if sc in ("kitchen", "bedroom", "hall", "living", "snowyard"):
        im = bg(sc).copy(); d = ImageDraw.Draw(im, "RGBA")
        if sc == "kitchen":
            if P.get("mim", True):
                mimic(d, P.get("mx", 660), P.get("my", 1720), P.get("ms", 1.0), stretch=P.get("stretch", 0), face=P.get("face", 0),
                      grin=P.get("grin", 0), seated=P.get("seated", True), t=t, hair=(60, 40, 32), arms=P.get("arms", "down"))
                if P.get("seated", True) and P.get("stretch", 0) < 0.05:
                    d.rectangle((300, 1480, 1040, 1520), fill=(70, 52, 40))
            if P.get("hero", True):
                hero(d, P.get("hx", 230), P.get("hy", 2050), P.get("hs", 1.45), P.get("pose", "stand"), t, face=1, emo=P.get("emo", "calm"))
        elif sc == "bedroom":
            d.text((875, 1411), story["clock"], font=cond(46, 700, 100), fill=(255, 40, 40), anchor="mm")
            hero_in_bed(d, 210, 1360, 1.0, emo=P.get("emo", "calm"), look=(0.5, 0.3), t=t)
            head = lump(d, 860, 1880, 1.0, rise=P.get("rise", 0), t=t)
            if head:
                hx, hy = head
                d.ellipse((hx - 110, hy - 130, hx + 110, hy + 150), fill=(50, 34, 28))
                if P.get("face", 0) > 0: mask_face(d, hx, hy + 10, 230, grin=P.get("grin", 0))
                else: d.ellipse((hx - 92, hy - 92, hx + 92, hy + 92), fill=(50, 34, 28))
        elif sc == "living":
            snow(d, t); tree_lights(d, P.get("lights", 1.0), t)
            extra_present(d, P.get("bx", 930), FLOOR + 140, P.get("bs", 1.25), breathe=P.get("breathe", 0), lid=P.get("lid", 0), eyes=P.get("eyes", 0), t=t)
            if P.get("hero", True):
                hero(d, P.get("hx", 1210), P.get("hy", 2080), P.get("hs", 1.45), P.get("pose", "stand"), t, face=1, emo=P.get("emo", "calm"))
        elif sc == "snowyard":
            footprints(d, P.get("prints", 1.0))
            treeline_figure(d, P.get("fx", 150), 1120, P.get("fs", 0.9), P.get("fig", 0))
        elif sc == "hall":
            if P.get("wet", 0): wet_prints(d, P.get("wet", 0))
            if P.get("watch", 0): stair_watcher(d, P.get("watch", 0), P.get("grin", 1.0))
            if P.get("knock", 0):
                ph = (t * 3) % 1
                if ph < 0.25:
                    for i in range(5):
                        a = math.radians(-60 + i * 30)
                        d.line((675 + math.cos(a) * 150, 1200 + math.sin(a) * 150, 675 + math.cos(a) * 230, 1200 + math.sin(a) * 230), fill=(255, 255, 255, 160), width=8)
            if P.get("hero", True):
                hero(d, P.get("hx", 300), P.get("hy", 2060), P.get("hs", 1.45), P.get("pose", "stand"), t, face=1, emo=P.get("emo", "calm"))
        return im
    if sc == "understairs":
        im = bg("hall").copy(); d = ImageDraw.Draw(im, "RGBA")
        hall_door_open(d, P.get("door", 0))
        if P.get("mim", 0):
            mimic(d, P.get("mx", 675), P.get("my", FLOOR + 40), P.get("ms", 1.0), stretch=P.get("stretch", 0), face=P.get("face", 0),
                  grin=P.get("grin", 0), t=t, hair=(12, 10, 14), arms=P.get("arms", "down"))
        d.rectangle((0, 0, CW, CH), fill=(0, 0, 10, 40))
        stair_slats(im, look=P.get("look", (0.4, -0.1)), emo=P.get("emo", "scared"), show_head=P.get("me", True))
        return im
    if sc == "closetroom":
        im = bg("closetroom").copy(); d = ImageDraw.Draw(im, "RGBA")
        if P.get("mom", 0): mom_in_doorway(d, P.get("mom", 0))
        closet_doors(d, P.get("gap", 0), P.get("eyes", 0), P.get("fingers", 0), t, P.get("tall", 1.0))
        if P.get("tap", 0): tap_marks(d, P.get("tx", 650), P.get("ty", 1180), t)
        d.text((940, 1431), P.get("clk", story["clock"]), font=cond(42, 700, 100), fill=(255, 40, 40), anchor="mm")
        d.rounded_rectangle((60, 1400, 820, 1660), 40, fill=(50, 44, 40))
        hero_in_bed(d, 200, 1400, 1.05, emo=P.get("emo", "calm"), look=P.get("look", (0.6, -0.1)), t=t)
        if P.get("dim", 0): d.rectangle((0, 0, CW, CH), fill=(0, 0, 10, int(P.get("dim", 0))))
        return im
    if sc == "tvroom":
        im = bg("tvroom").copy(); d = ImageDraw.Draw(im, "RGBA")
        crt(im, d, 675, 1180, 460, 350, P.get("mode", "static"), t, P)
        if P.get("hero", True):
            hero(d, P.get("hx", 1060), P.get("hy", 2080), P.get("hs", 1.45), P.get("pose", "stand"), t, face=-1, emo=P.get("emo", "calm"))
        return im
    if sc == "tv":
        im = dark_bg((10, 12, 26), (2, 2, 6)).copy(); d = ImageDraw.Draw(im, "RGBA")
        crt(im, d, CW / 2, CH * 0.44, 1040, 800, P.get("mode", "alert"), t, P)
        return im
    if sc == "phone":
        im = dark_bg((20, 28, 60), (6, 8, 18)).copy(); d = ImageDraw.Draw(im, "RGBA")
        bz = P.get("buzz", 0); dx = math.sin(t * 90) * 10 * bz
        phone(d, CW / 2 + dx, CH * 0.47, P.get("ps", 1.25), mode=P.get("mode", "lock"), time_=story["clock"], date=story["date"],
              contact=P.get("contact", ""), msgs=P.get("msgs", ()), stamp=P.get("stamp", ""))
        return im
    if sc == "black":
        return Image.new("RGB", (CW, CH), (0, 0, 0))
    if sc == "face":
        im = dark_bg((18, 22, 46), (2, 2, 6)).copy(); d = ImageDraw.Draw(im, "RGBA")
        cy = CH * 0.43; h = P.get("size", 1300)
        d.ellipse((CW / 2 - h * 0.5, cy - h * 0.62, CW / 2 + h * 0.5, cy + h * 0.75), fill=(50, 34, 28))
        mask_face(d, CW / 2 + math.sin(t * 1.1) * 8, cy + math.sin(t * 0.8) * 6, h, grin=P.get("grin", 1.0), glow=P.get("glow", 0))
        return im
    if sc == "herohead":
        im = dark_bg((22, 32, 70), (8, 10, 24)).copy(); d = ImageDraw.Draw(im, "RGBA")
        d.polygon([(CW / 2 - 140, CH * 0.62), (CW / 2 + 140, CH * 0.62), (CW / 2 + 520, CH), (CW / 2 - 520, CH)], fill=(14, 14, 20))
        hero_head(d, CW / 2, CH * 0.43, 380, look=P.get("look", (0.6, 0.0)), emo=P.get("emo", "scared"))
        return im
    if sc == "peephole":
        return peephole_view(CW / 2, CH * 0.44, 560, t, smile=P.get("smile", 1.0), press=P.get("press", 0))
    raise ValueError(sc)

# ------------------------------------------------------------------ overlays
VIG = None
def vignette_mask():
    global VIG
    if VIG is None:
        yy, xx = np.mgrid[0:H, 0:W]
        dd = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H * 0.45) / (H * 0.6)) ** 2)
        VIG = Image.fromarray((np.clip(dd - 0.5, 0, 1) / 0.5 * 230).clip(0, 255).astype(np.uint8), "L")
    return VIG

GRAIN = None
def grain(fi):
    global GRAIN
    if GRAIN is None:
        rng = np.random.default_rng(2); GRAIN = []
        for i in range(6):
            g = Image.fromarray(rng.integers(0, 255, (H // 2, W // 2), dtype=np.uint8), "L").resize((W, H), Image.NEAREST)
            GRAIN.append(Image.merge("RGB", (g, g, g)))
    return GRAIN[fi % 6]
G_ALPHA = Image.new("L", (W, H), 22)
BLACK = Image.new("RGB", (W, H), (0, 0, 0))

# Instagram safe zone (ig-reel skill): keep text between y=230 and y=1440 and out of the right 230 px,
# where the caption, the action rail and the audio strip sit on top of the video.
SAFE_X = (W - 230) / 2 + 55      # visual centre, nudged right of the strict box centre so it still looks centred
SAFE_W = 740

def rich(d, x, y, text, f, anchor="mm", base=(255, 255, 255), sw=7, maxw=SAFE_W):
    """Draw text where *word* is highlighted, centered at x; shrinks the font to fit maxw."""
    parts = re.split(r"(\*[^*]+\*)", text)
    segs = [(p.strip("*"), HI if p.startswith("*") else base) for p in parts if p]
    total = sum(f.getlength(s) for s, _ in segs)
    if total > maxw:
        f = cond(f.size * maxw / total, *f.axes) if hasattr(f, "axes") else f.font_variant(size=int(f.size * maxw / total))
        total = sum(f.getlength(s) for s, _ in segs)
    cx = x - total / 2
    for s, col in segs:
        d.text((cx, y), s, font=f, fill=col, anchor="lm", stroke_width=sw, stroke_fill=(0, 0, 0)); cx += f.getlength(s)

def label(d, story):
    x, y = 46, 240
    d.text((x, y), story["title"].upper(), font=cond(44, 800), fill=(255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0))
    d.text((x, y + 52), f"PART {story.get('part', 1)}  ·  {story['place'].upper()}", font=cond(24, 600), fill=(220, 225, 235), stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((x, y + 82), story["clock"] + " AM", font=cond(46, 800), fill=REDT, stroke_width=3, stroke_fill=(0, 0, 0))

def icon(d, kind, cx, cy, s, col=(255, 255, 255)):
    if kind == "door":
        d.rectangle((cx - 22 * s, cy - 34 * s, cx + 22 * s, cy + 34 * s), outline=col, width=int(6 * s)); d.ellipse((cx + 8 * s, cy - 2 * s, cx + 16 * s, cy + 6 * s), fill=col)
    elif kind == "run":
        d.line((cx - 30 * s, cy, cx + 26 * s, cy), fill=col, width=int(8 * s)); d.polygon([(cx + 34 * s, cy), (cx + 10 * s, cy - 20 * s), (cx + 10 * s, cy + 20 * s)], fill=col)
    elif kind == "chair":
        d.line((cx - 20 * s, cy - 34 * s, cx - 20 * s, cy + 34 * s), fill=col, width=int(7 * s)); d.line((cx - 20 * s, cy + 4 * s, cx + 22 * s, cy + 4 * s), fill=col, width=int(7 * s)); d.line((cx + 22 * s, cy + 4 * s, cx + 22 * s, cy + 34 * s), fill=col, width=int(7 * s))
    elif kind == "eye":
        d.ellipse((cx - 34 * s, cy - 18 * s, cx + 34 * s, cy + 18 * s), outline=col, width=int(6 * s)); d.ellipse((cx - 10 * s, cy - 10 * s, cx + 10 * s, cy + 10 * s), fill=col)
    elif kind == "sleep":
        d.arc((cx - 34 * s, cy - 10 * s, cx - 2 * s, cy + 14 * s), 20, 160, fill=col, width=int(6 * s)); d.arc((cx + 2 * s, cy - 10 * s, cx + 34 * s, cy + 14 * s), 20, 160, fill=col, width=int(6 * s))
    elif kind == "hand":
        d.rounded_rectangle((cx - 26 * s, cy - 6 * s, cx + 26 * s, cy + 34 * s), 10, fill=col)
        for i in range(4): d.rounded_rectangle((cx - 26 * s + i * 14 * s, cy - 34 * s, cx - 16 * s + i * 14 * s, cy), 5, fill=col)
    elif kind == "gift":
        d.rectangle((cx - 30 * s, cy - 10 * s, cx + 30 * s, cy + 32 * s), outline=col, width=int(6 * s)); d.rectangle((cx - 36 * s, cy - 24 * s, cx + 36 * s, cy - 10 * s), fill=col)
        d.line((cx, cy - 24 * s, cx, cy + 32 * s), fill=col, width=int(6 * s)); d.arc((cx - 26 * s, cy - 44 * s, cx, cy - 20 * s), 180, 360, fill=col, width=int(5 * s)); d.arc((cx, cy - 44 * s, cx + 26 * s, cy - 20 * s), 180, 360, fill=col, width=int(5 * s))
    elif kind == "hide":
        d.polygon([(cx - 36 * s, cy + 26 * s), (cx, cy - 30 * s), (cx + 36 * s, cy + 26 * s)], outline=col, width=int(6 * s))

GRID_COLS = [(205, 38, 38), (36, 104, 215), (210, 150, 20), (40, 150, 80)]

def choice_grid(frame, story, u):
    """Four options, A-D, in a 2x2 grid; viewers comment one letter."""
    d = ImageDraw.Draw(frame, "RGBA")
    d.rectangle((0, 0, W, H), fill=(0, 0, 0, int(160 * eo(u / 0.5))))
    if u > 0.05: rich(d, SAFE_X, 600, "WHAT DO YOU DO?", cond(92, 800))
    for i, (txt, ic) in enumerate(story["choice"]):
        k = eob((u - 0.1 - i * 0.12) / 0.4)
        if k <= 0: continue
        cx = SAFE_X + (-190 if i % 2 == 0 else 190); cy = 830 + (i // 2) * 215
        w, h = 350 * k, 190 * k
        d.rounded_rectangle((cx - w / 2, cy - h / 2 + 8, cx + w / 2, cy + h / 2 + 8), 26, fill=(0, 0, 0, 160))
        d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), 26, fill=GRID_COLS[i])
        if k > 0.6:
            d.text((cx - w / 2 + 34, cy - h / 2 + 34), "ABCD"[i], font=cond(54, 900), fill=(255, 255, 255), anchor="mm")
            icon(d, ic, cx + 20, cy - 30, 0.85)
            rich(d, cx, cy + 52, txt, cond(52, 800), sw=4, maxw=w - 40)
    if u > 0.8:
        pulse = 1 + 0.04 * math.sin(u * 6)
        rich(d, SAFE_X, 1300, "COMMENT *ONE LETTER*", cond(84 * pulse, 800))
        rich(d, SAFE_X, 1385, "THE MAJORITY WRITES PART 2", cond(48, 700), sw=5)

def choice_card(frame, story, u):
    if len(story["choice"]) == 4: return choice_grid(frame, story, u)
    d = ImageDraw.Draw(frame, "RGBA")
    d.rectangle((0, 0, W, H), fill=(0, 0, 0, int(150 * eo(u / 0.5))))
    (a, ai), (b, bi) = story["choice"]
    for i, (txt, ic, col) in enumerate(((a, ai, (205, 38, 38)), (b, bi, (36, 104, 215)))):
        k = eob((u - 0.1 - i * 0.15) / 0.4)
        if k <= 0: continue
        cx = SAFE_X + (-185 if i == 0 else 185); cy = 1000
        w, h = 300 * k, 170 * k
        d.rounded_rectangle((cx - w / 2, cy - h / 2 + 8, cx + w / 2, cy + h / 2 + 8), 26, fill=(0, 0, 0, 160))
        d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), 26, fill=col)
        if k > 0.6:
            icon(d, ic, cx, cy - 30, 0.9)
            d.text((cx, cy + 48), txt, font=cond(58, 800), fill=(255, 255, 255), anchor="mm")
    if u > 0.3:
        d.text((SAFE_X, 1000), "or", font=cond(34, 600), fill=(230, 230, 230), anchor="mm")
    if u > 0.7:
        pulse = 1 + 0.04 * math.sin(u * 6)
        rich(d, SAFE_X, 1200, "COMMENT *ONE WORD*", cond(84 * pulse, 800))
        rich(d, SAFE_X, 1290, "THE MAJORITY WRITES PART 2", cond(50, 700), sw=5)

# ------------------------------------------------------------------ render
def encoder(path):
    return subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                             "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-b:v", "4500k", "-maxrate", "5000k", "-bufsize", "10000k", "-pix_fmt", "yuv420p", path],
                            stdin=subprocess.PIPE)

END = 5.0

def frame_at(story, P, total_story, t, fi):
    if t >= total_story:
        st, dur, sh, ch = P[-1]; k = 1.0; tl = dur
    else:
        for st, dur, sh, ch in P:
            if t < st + dur: break
        k = (t - st) / dur; tl = t - st
    canvas = render_scene(sh, k, t, story)
    cam = sh.get("cam", [1.15, 1.24, 0.5, 0.42] if sh["scene"] == "phone" else [1.0, 1.08, 0.5, 0.55])
    z = lerp(cam[0], cam[1], eio(min(1, k))); cx = V(cam[2], k) * CW; cy = V(cam[3], k) * CH
    if "shake" in sh.get("fx", []) and t < total_story:
        a = 18 * math.exp(-tl * 2.5) + 4
        cx += math.sin(t * 57) * a; cy += math.cos(t * 43) * a
    ww, hh = CW / z, CH / z
    x0 = clamp(cx - ww / 2, 0, CW - ww); y0 = clamp(cy - hh / 2, 0, CH - hh)
    frame = canvas.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + ww, y0 + hh))
    d = ImageDraw.Draw(frame, "RGBA")
    if "flicker" in sh.get("fx", []):
        r = (math.sin(fi * 12.9898) * 43758.5453) % 1
        if r < 0.15: d.rectangle((0, 0, W, H), fill=(0, 0, 0, 150))
    if "red" in sh.get("fx", []):
        d.rectangle((0, 0, W, H), fill=(150, 0, 0, int(35 + 25 * math.sin(t * 5))))
    if sh.get("flash") and tl < 0.18 and t < total_story:
        d.rectangle((0, 0, W, H), fill=(255, 255, 255, int(170 * (1 - tl / 0.18))))
    frame.paste(BLACK, (0, 0), vignette_mask())
    frame.paste(grain(fi), (0, 0), G_ALPHA)
    d = ImageDraw.Draw(frame, "RGBA")
    if t < total_story:
        if sh["scene"] != "black": label(d, story)
        acc = 0
        for txt, cd, is_say in ch:
            if tl < acc + cd or (txt, cd, is_say) == ch[-1]:
                lt = tl - acc
                if is_say == "card":
                    # hook card: up from frame 1, big, upper-middle of the safe zone, max 6 words
                    words = txt.upper().split(); mid = (len(words) + 1) // 2
                    lines = [" ".join(words[:mid]), " ".join(words[mid:])] if len(words) > 3 else [" ".join(words)]
                    for j, l in enumerate(lines):
                        rich(d, SAFE_X, 560 + j * 125, l, cond(122, 800), base=(255, 255, 255), sw=9)
                elif is_say:
                    a = int(255 * clamp(lt / 0.25))
                    f = ft(SERIF_I, 104); lines = _wrap(txt, f, SAFE_W)
                    yy = (1300 if sh["scene"] in ("face", "peephole") else 1250) - (len(lines) - 1) * 58
                    for l in lines:
                        d.text((SAFE_X + 4, yy + 6), l, font=f, fill=(0, 0, 0, a), anchor="mm")
                        d.text((SAFE_X, yy), l, font=f, fill=(255, 255, 255, a), anchor="mm"); yy += 116
                else:
                    pop = 0.86 + 0.14 * eob(lt / 0.12)
                    if sh["scene"] == "black":
                        words = txt.upper().split(); mid = (len(words) + 1) // 2
                        lines = [" ".join(words[:mid]), " ".join(words[mid:])] if len(words) > 2 else [" ".join(words)]
                        for j, l in enumerate(lines):
                            rich(d, SAFE_X, 880 + j * 130 - (len(lines) - 1) * 65, l, cond(130 * pop, 800))
                    else:
                        rich(d, SAFE_X, 1330, txt.upper(), cond(104 * pop, 800))
                break
            acc += cd
    else:
        choice_card(frame, story, t - total_story)
    return frame

def render(story, out, stills=None):
    P, total_story = plan(story)
    total = total_story + story.get("end", END)
    times = stills or [i / FPS for i in range(int(total * FPS))]
    if stills: return [frame_at(story, P, total_story, t, int(t * FPS)) for t in times]
    vt = out + ".v.tmp.mp4"; p = encoder(vt)
    for i, t in enumerate(times):
        p.stdin.write(frame_at(story, P, total_story, t, i).tobytes())
    p.stdin.close(); assert p.wait() == 0
    ev = []
    for st, dur, sh, ch in P:
        for s in sh.get("sfx", []): ev.append((st + 0.02, s, dur))
    ev.append((total_story, "boom", 0)); ev.append((total_story + 0.1, "whoosh", 0))
    if len(story["choice"]) == 4:
        opts = " ".join(f"{'ABCD'[i]}, {c[0].lower()}." for i, c in enumerate(story["choice"]))
        outro = f"What do you do? {opts} Comment one letter."
    else:
        (a, _), (b, _) = story["choice"]; outro = f"Comment one word. {a.lower()}, or {b.lower()}."
    clips = story["_voice"] + [(total_story + 0.75, voice.speak(outro, "narrator"))]
    wav = out + ".wav"
    sound.build(total, ev, story["amb"], True, wav, seed=hash(story["slug"]) % 1000, voice=clips)
    tmp = out + ".tmp.mp4"
    r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", vt, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                        "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", tmp])
    if r.returncode == 0:
        os.replace(tmp, out + ".mp4"); os.remove(vt); os.remove(wav)
    return total
