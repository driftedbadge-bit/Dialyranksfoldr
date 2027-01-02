"""Engine v2 ("noir"): cinematic night scenes (noir.py) + TikTok-style word-by-word captions synced to the narration.

Story format (same dict as v1, with style="noir"):
  shots: list of dict(scene=<noir scene>, one of:
           hook="spoken hook line", card="ON-SCREEN HOOK, MAX 6 WORDS"   (first shot only)
           text="Narration. *Highlight* words with stars."                (narrator, captions word by word)
           say="Line the thing says."                                     (monster voice, big red-white italic line)
         cam=[zoom_from, zoom_to, cx, cy]  (cx/cy 0..1 or [from, to]); fx=["shake","flicker","red","glitch"]; flash=True;
         sfx=["knock","sting","riser","buzz","steps"]; p=dict(scene params, numbers or [from, to] pairs); hold=extra seconds)
  choice=(("WORD", icon), ("WORD", icon)) or 4 options for the A-D grid.
"""
import math, os, re, subprocess, time
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont
import noir, sound, voice

W, H, FPS = 1080, 1920, 30
SAFE_X = (W - 230) / 2 + 40      # optical centre of the Instagram safe zone (right 230 px kept clear)
SAFE_W = 760
DOT_PAUSE = 0.45                  # seconds of near-silence a mid-line "..." really gets
CAP_Y = 1180                      # caption line (inside y 230..1440)
GOLD = (255, 214, 64); WHITE = (255, 255, 255); RED = (255, 60, 60)
MONT = "/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"
ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/" + next((f for f in os.listdir("/usr/share/fonts/truetype/google-fonts/ofl/anton/") if f.endswith(".ttf")), "")
SERIF_I = "/usr/share/fonts/truetype/freefont/FreeSerifBoldItalic.ttf"

_fc = {}
def mont(size, wght=900):
    k = ("m", int(size), wght)
    if k not in _fc:
        f = ImageFont.truetype(MONT, int(size)); f.set_variation_by_axes([wght]); _fc[k] = f
    return _fc[k]
def font(path, size):
    k = (path, int(size))
    if k not in _fc: _fc[k] = ImageFont.truetype(path, int(size))
    return _fc[k]

def eio(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def eob(x):
    x = min(1, max(0, x)); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def V(v, k):
    if isinstance(v, list) and len(v) == 2 and all(isinstance(x, (int, float)) for x in v): return v[0] + (v[1] - v[0]) * eio(k)
    return v

# ------------------------------------------------------------------ timing: narration + word timings
def words_of(text):
    """[(word, highlighted)] from narration with *stars*; '|' (v1 chunk marks) is ignored."""
    out = []
    for part in re.split(r"(\*[^*]+\*)", text.replace("|", " ")):
        hl = part.startswith("*")
        for w in part.strip("*").split(): out.append((w, hl))
    return out

def keep_warn(story):
    """2026-12-17 23:40: a keep box wider/taller than the shot's tightest base framing (cam zoom max, before auto-cut detail beats)
    used to be ignored SILENTLY - Only Dad Knows #3 P2 said "Five." over a frame that showed four stockings. Now every such shot is
    printed (stills.py and run.py both call plan()), so the framing gets fixed before a 15-minute render."""
    bad = []
    for i, sh in enumerate(story["shots"]):
        kb = sh.get("keep")
        if not kb: continue
        z = max(sh.get("cam", [1.0, 1.08])[:2])
        if kb[2] - kb[0] > noir.CW / z or kb[3] - kb[1] > noir.CH / z:
            zmax = min(noir.CW / (kb[2] - kb[0]), noir.CH / (kb[3] - kb[1]))
            if z <= zmax * 1.05 and "cam" in sh:
                # 2026-12-28 23:29: overshoot <= 5% (Fire Pit P1 hook 1.36 vs max 1.34) is a rounding miss, not a framing idea:
                # scale both zooms down so the keep box fits, instead of only warning and cropping the subject at render time.
                f = (zmax - 0.001) / z; c = list(sh["cam"]); c[0] = round(c[0] * f, 3); c[1] = round(c[1] * f, 3); sh["cam"] = c
                print(f"KEEP FIX shot {i}: cam zoom {z:.2f} -> {max(c[:2]):.3f} so keep box {kb} fits", flush=True)
                continue
            bad.append(i)
            print(f"KEEP WARN shot {i}: keep box {kb} does not fit the base framing at zoom {z:.2f} "
                  f"(max zoom for it {min(noir.CW / (kb[2] - kb[0]), noir.CH / (kb[3] - kb[1])):.2f}) - widen the cam", flush=True)
    return bad

def plan(story):
    keep_warn(story)
    t = 0.0; P = []; clips = []; stage = None; stage_t = 0.0
    for sh in story["shots"]:
        if "stage" in sh:
            stage = sh["stage"]; stage_t = t
        sh["_stage"] = (stage, stage_t) if stage else None
        if "hook" in sh:
            a = voice.speak(sh["hook"], "narrator", voice.HOOK_SPEED); d = 0.1 + len(a) / voice.SR + 0.25
            clips.append((t + 0.1, a)); P.append(dict(st=t, dur=d + sh.get("hold", 0), sh=sh, words=[], kind="hook")); t += d + sh.get("hold", 0); continue
        if "say" in sh:
            a = voice.speak(sh["say"], sh.get("voice", "monster"))   # voice="mom" for a real person's line (not the copy)
            if sh.get("radio"): a = voice.radio(a)     # line heard through a walkie-talkie / phone speaker
            if sh.get("muffle"): a = voice.muffled(a, 1.0 if sh["muffle"] is True else float(sh["muffle"]))   # from under the bed / behind a door
            d = 0.2 + len(a) / voice.SR + 0.35
            clips.append((t + 0.2, a)); P.append(dict(st=t, dur=d + sh.get("hold", 0.2), sh=sh, words=[], kind="say")); t += d + sh.get("hold", 0.2); continue
        # Human-sounding read (2026-12-10, user: "make the voice sound like a person made it"): the whole shot is spoken as ONE
        # utterance, so the model carries intonation across sentences and makes its own natural pauses, instead of restarting
        # flat on every sentence. Caption words are spread over the clip by length, with extra time after punctuation.
        ws = words_of(sh["text"])
        # REAL "..." PAUSES (2026-12-11 20:40 UTC): measured, Kokoro speaks a mid-line "..." like a comma (0 ms of silence in
        # "Last night... halfway down."), so the dramatic pause before a reveal never happened. Now the line is split after
        # every word ending in "..." / "…"; each part is its own utterance (trailing intonation on the first) and DOT_PAUSE s
        # of room tone sits between them. Caption words are timed inside each part, so they also stay in sync past the pause.
        segs = [[]]
        for w in ws:
            segs[-1].append(w)
            if w[0].endswith("...") or w[0].endswith("\u2026"): segs.append([])
        segs = [g for g in segs if g]
        at = 0.08; timed = []
        for gi, seg in enumerate(segs):
            # the part right after a "..." is the reveal: read slower (voice.REVEAL_SPEED); everything else at the normal pace
            a = voice.speak(" ".join(w for w, _ in seg), "narrator", voice.REVEAL_SPEED if gi > 0 else None); L = len(a) / voice.SR
            clips.append((t + at, a))
            wt = [len(w) + 2.5 + (7 if w[-1:] in ".?!" else 3.5 if w[-1:] in ",:;" else 0) for w, _ in seg]; tot = sum(wt); c = at + 0.04
            for (w, hl), x in zip(seg, wt):
                span = L * 0.96 * x / tot
                pause = (L * 0.96 * (7 if w[-1:] in ".?!" else 3.5 if w[-1:] in ",:;" else 0) / tot)
                timed.append((c, c + span - pause, w, hl)); c += span
            at += L + (DOT_PAUSE if gi < len(segs) - 1 else 0.22)
        d = at + sh.get("hold", 0.15)
        P.append(dict(st=t, dur=d, sh=sh, words=timed, kind="text")); t += d
    story["_voice"] = clips
    return P, t

def groups(words, maxw=3):
    """Caption pages: up to 3 words, broken after punctuation."""
    out = []; cur = []
    for w in words:
        cur.append(w)
        if len(cur) >= maxw or w[2][-1:] in ".?!,": out.append(cur); cur = []
    if cur: out.append(cur)
    return out

# ------------------------------------------------------------------ text drawing
def stroke_text(d, xy, txt, f, fill, sw=8, anchor="mm", shadow=True):
    if shadow: d.text((xy[0] + 5, xy[1] + 7), txt, font=f, fill=(0, 0, 0, 150), anchor=anchor, stroke_width=sw, stroke_fill=(0, 0, 0, 150))
    d.text(xy, txt, font=f, fill=fill, anchor=anchor, stroke_width=sw, stroke_fill=(0, 0, 0))

def draw_caption(d, page, tl, cy=None):
    """One caption page centred at CAP_Y; the word being spoken pops and turns gold; *highlighted* words stay gold.
    2027-01-02 13:29: cy = per-shot "cap_y" (e.g. 1380 or 420) so the karaoke words can move off the reveal; Snowman's
    "TAP." sat on the grey hand at y ~1180. Clamped to the safe band 300..1400."""
    cy = CAP_Y if cy is None else max(300, min(1400, int(cy)))
    f = mont(92)
    toks = [w[2].upper() for w in page]
    space = f.getlength(" ") + 30          # + room for the 9 px strokes on both words and the pop, or words run together
    widths = [f.getlength(x) for x in toks]; tot = sum(widths) + space * (len(toks) - 1)
    scale = min(1.0, SAFE_W / max(1, tot))
    f = mont(92 * scale); widths = [f.getlength(x) for x in toks]; space = f.getlength(" ") + 30 * scale; tot = sum(widths) + space * (len(toks) - 1)
    x = SAFE_X - tot / 2
    for (s, e, w, hl), tok, wd in zip(page, toks, widths):
        if tl < s - 0.02: x += wd + space; continue
        active = s - 0.02 <= tl < e
        pop = 1.0 + (0.12 * (1 - eio((tl - s) / 0.12)) if active else 0)
        ff = mont(f.size * pop) if pop > 1.001 else f
        col = GOLD if (active or hl) else WHITE
        stroke_text(d, (x + wd / 2, cy), tok, ff, col, sw=9)
        x += wd + space

def draw_hook(d, card, tl, y0=520):
    """y0 = top line's y (default 520). 2026-12-25: hook shot key card_y moves the card (e.g. 1240) when the impossible thing sits
    in the default card band and the camera cannot pan it out (scene edge clamps the cam)."""
    words = card.upper().split(); mid = (len(words) + 1) // 2
    lines = [" ".join(words[:mid]), " ".join(words[mid:])] if len(words) > 3 else [" ".join(words)]
    k = eob(tl / 0.25)
    for j, l in enumerate(lines):
        f = font(ANTON, 150 * (0.85 + 0.15 * k))
        while f.getlength(l) > SAFE_W + 40: f = font(ANTON, f.size - 4)
        stroke_text(d, (SAFE_X, y0 + j * 165), l, f, WHITE if j == 0 else GOLD, sw=10)

def draw_say(d, txt, tl, t):
    a = int(255 * eio(tl / 0.25))
    txt = txt.replace("*", "")    # emphasis marks are for the voice only; they were showing as literal *asterisks* on screen
    f = font(SERIF_I, 100); words = txt.split(); lines = []; cur = ""
    for w in words:
        if f.getlength((cur + " " + w).strip()) > SAFE_W: lines.append(cur); cur = w
        else: cur = (cur + " " + w).strip()
    lines.append(cur)
    y = 1150 - (len(lines) - 1) * 58
    for l in lines:
        jx = math.sin(t * 40) * 2; jy = math.cos(t * 33) * 2
        d.text((SAFE_X + 6 + jx, y + 8 + jy), l, font=f, fill=(120, 0, 0, a), anchor="mm")
        d.text((SAFE_X + jx, y + jy), l, font=f, fill=(255, 235, 230, a), anchor="mm", stroke_width=4, stroke_fill=(30, 0, 0, a))
        y += 118

def draw_stage(d, stage, since):
    """Countdown/stages template ("5 stages of ..."): big numbered badge at the top that pops in when a new stage starts.
    stage = "1|DENIAL" (number | word). Carries over to later shots until the next stage."""
    num, word = stage.split("|")
    k = eob(since / 0.3); a = int(255 * min(1, since / 0.12))
    # top-left, under the pill, so it never covers a subject framed at the centre of the shot
    fn = font(ANTON, 118 * (0.7 + 0.3 * k)); fw = mont(44 * (0.8 + 0.2 * k), 900)
    stroke_text(d, (44, 382), "STAGE " + num, fn, GOLD + (a,), sw=9, anchor="lm")
    stroke_text(d, (48, 470), word.upper(), fw, WHITE + (a,), sw=7, anchor="lm")

def draw_part(d, story):
    p = story.get("part", 1)
    txt = story.get("series") or story.get("pill") or f"PART {p}"
    f = mont(30, 800); w = f.getlength(txt) + 36
    d.rounded_rectangle((40, 250, 40 + w, 296), 23, fill=story.get("pill_col", (200, 20, 20)) + (230,))
    d.text((40 + w / 2, 273), txt, font=f, fill=WHITE, anchor="mm")

# ------------------------------------------------------------------ ranks format (countdowns, 2026-12-10)
ICE = (150, 225, 255)
def draw_rank(d, sh, tl, story):
    """Countdown overlay: big #N slam, item name, a stat that ticks to its value, a source/date line, and a left-side meter."""
    r = sh["rank"]; k = eob(tl / 0.32)
    f = font(ANTON, 260 * (0.6 + 0.4 * k))
    stroke_text(d, (SAFE_X, 430), f"#{r}", f, GOLD, sw=12)
    if tl > 0.15 and sh.get("label"):
        a = eio((tl - 0.15) / 0.3); f2 = mont(62, 800)
        while f2.getlength(sh["label"].upper()) > SAFE_W - 150: f2 = mont(f2.size - 3, 800)
        stroke_text(d, (SAFE_X, 610 + 20 * (1 - a)), sh["label"].upper(), f2, WHITE, sw=7)
    if sh.get("stat") is not None and tl > 0.3:
        v = sh["stat"]; u = eio((tl - 0.3) / 0.9); p0 = sh.get("prev", 0) if story.get("meter") else 0; val = p0 + (v - p0) * u   # counts up from the last item
        dec = 1 if (abs(v) % 1) > 0.01 else 0
        txt = ("\u2212" if val < 0 else "") + f"{abs(val):.{dec}f}" + sh.get("unit", "")
        f3 = font(ANTON, 210)
        stroke_text(d, (SAFE_X, 790), txt, f3, sh.get("stat_col", story.get("stat_col", ICE)), sw=12)
    if sh.get("sub") and tl > 0.9:
        stroke_text(d, (SAFE_X, 935), sh["sub"], mont(40, 700), (220, 230, 245), sw=5)
    m = story.get("meter")
    if m and sh.get("stat") is not None:   # vertical thermometer on the left edge, fills from the previous item's level
        lo, hi = m["range"]; prev = sh.get("prev", hi); MC = tuple(story.get("meter_col", ICE))   # mercury colour (ice blue / heat orange)
        lv = prev + (sh["stat"] - prev) * eio((tl - 0.3) / 0.9)
        x0, x1, y0, y1 = 52, 92, 430, 1330
        d.rounded_rectangle((x0 - 6, y0 - 6, x1 + 6, y1 + 46), 26, fill=(0, 0, 0, 140))
        d.rounded_rectangle((x0, y0, x1, y1), 20, outline=(230, 240, 255, 220), width=4)
        d.ellipse((x0 - 12, y1 - 10, x1 + 12, y1 + 44), fill=MC + (255,))
        frac = (lv - lo) / (hi - lo); yt = y1 - (y1 - y0 - 10) * max(0.02, min(1, frac))   # mercury drops as it gets colder
        d.rounded_rectangle((x0 + 8, yt, x1 - 8, y1 + 10), 12, fill=MC + (255,))
        for tv in m.get("ticks", []):
            ty = y1 - (y1 - y0 - 10) * (tv - lo) / (hi - lo)
            d.line((x1 + 6, ty, x1 + 22, ty), fill=(230, 240, 255, 200), width=3)
            d.text((x1 + 28, ty), ("\u2212" if tv < 0 else "") + str(abs(tv)), font=mont(28, 700), fill=(230, 240, 255, 220), anchor="lm")

# ------------------------------------------------------------------ vote card
def icon(d, kind, cx, cy, s, col=WHITE):
    s *= 1.1
    if kind == "door":
        d.rectangle((cx - 22 * s, cy - 34 * s, cx + 22 * s, cy + 34 * s), outline=col, width=int(6 * s)); d.ellipse((cx + 8 * s, cy - 2 * s, cx + 16 * s, cy + 6 * s), fill=col)
    elif kind == "run":
        d.line((cx - 30 * s, cy, cx + 26 * s, cy), fill=col, width=int(8 * s)); d.polygon([(cx + 34 * s, cy), (cx + 10 * s, cy - 20 * s), (cx + 10 * s, cy + 20 * s)], fill=col)
    elif kind == "eye":
        d.ellipse((cx - 34 * s, cy - 18 * s, cx + 34 * s, cy + 18 * s), outline=col, width=int(6 * s)); d.ellipse((cx - 10 * s, cy - 10 * s, cx + 10 * s, cy + 10 * s), fill=col)
    elif kind == "wake":   # 2026-12-18: a little rising sun (ring + 8 rays) = "wake him up" (was falling through to the triangle)
        d.ellipse((cx - 16 * s, cy - 16 * s, cx + 16 * s, cy + 16 * s), outline=col, width=int(6 * s))
        for k in range(8):
            an = k * math.pi / 4
            d.line((cx + math.cos(an) * 24 * s, cy + math.sin(an) * 24 * s, cx + math.cos(an) * 36 * s, cy + math.sin(an) * 36 * s), fill=col, width=int(6 * s))
    elif kind == "hand":
        d.rounded_rectangle((cx - 26 * s, cy - 6 * s, cx + 26 * s, cy + 34 * s), 10, fill=col)
        for i in range(4): d.rounded_rectangle((cx - 26 * s + i * 14 * s, cy - 34 * s, cx - 16 * s + i * 14 * s, cy), 5, fill=col)
    elif kind == "gift":
        d.rectangle((cx - 30 * s, cy - 10 * s, cx + 30 * s, cy + 32 * s), outline=col, width=int(6 * s)); d.rectangle((cx - 36 * s, cy - 24 * s, cx + 36 * s, cy - 10 * s), fill=col)
    elif kind == "sleep":
        d.arc((cx - 34 * s, cy - 10 * s, cx - 2 * s, cy + 14 * s), 20, 160, fill=col, width=int(6 * s)); d.arc((cx + 2 * s, cy - 10 * s, cx + 34 * s, cy + 14 * s), 20, 160, fill=col, width=int(6 * s))
    elif kind == "note":
        d.ellipse((cx - 30 * s, cy + 8 * s, cx - 2 * s, cy + 32 * s), fill=col); d.rectangle((cx - 8 * s, cy - 34 * s, cx - 1 * s, cy + 20 * s), fill=col)
        d.polygon([(cx - 1 * s, cy - 34 * s), (cx + 28 * s, cy - 20 * s), (cx + 28 * s, cy - 8 * s), (cx - 1 * s, cy - 20 * s)], fill=col)
    elif kind == "bulb":
        d.ellipse((cx - 24 * s, cy - 36 * s, cx + 24 * s, cy + 12 * s), outline=col, width=int(6 * s)); d.rectangle((cx - 12 * s, cy + 14 * s, cx + 12 * s, cy + 30 * s), fill=col)
    elif kind == "radio":   # walkie-talkie: body, antenna, grille
        d.rounded_rectangle((cx - 20 * s, cy - 22 * s, cx + 20 * s, cy + 36 * s), int(8 * s), outline=col, width=int(6 * s))
        d.line((cx - 10 * s, cy - 22 * s, cx - 12 * s, cy - 44 * s), fill=col, width=int(6 * s))
        for i in range(3): d.line((cx - 9 * s, cy + (2 + i * 10) * s, cx + 9 * s, cy + (2 + i * 10) * s), fill=col, width=int(4 * s))
    elif kind == "phone":   # hang-up handset
        d.arc((cx - 36 * s, cy - 20 * s, cx + 36 * s, cy + 40 * s), 200, 340, fill=col, width=int(10 * s))
        d.rounded_rectangle((cx - 40 * s, cy - 6 * s, cx - 18 * s, cy + 14 * s), int(5 * s), fill=col); d.rounded_rectangle((cx + 18 * s, cy - 6 * s, cx + 40 * s, cy + 14 * s), int(5 * s), fill=col)
    elif kind == "bell":    # sleigh bell on a strap
        d.line((cx, cy - 40 * s, cx, cy - 20 * s), fill=col, width=int(6 * s)); d.ellipse((cx - 26 * s, cy - 22 * s, cx + 26 * s, cy + 30 * s), outline=col, width=int(6 * s))
        d.line((cx - 20 * s, cy + 6 * s, cx + 20 * s, cy + 6 * s), fill=col, width=int(5 * s)); d.ellipse((cx - 6 * s, cy + 12 * s, cx + 6 * s, cy + 24 * s), fill=col)
    elif kind == "candle":  # candle with a flame (blow it out)
        d.rectangle((cx - 9 * s, cy - 6 * s, cx + 9 * s, cy + 34 * s), fill=col)
        d.ellipse((cx - 9 * s, cy - 36 * s, cx + 9 * s, cy - 10 * s), outline=col, width=int(5 * s))
    elif kind == "shade":   # 2026-12-20 (Palm Circles P2): airplane window with its shade pulled half down
        d.rounded_rectangle((cx - 24 * s, cy - 34 * s, cx + 24 * s, cy + 34 * s), int(16 * s), outline=col, width=int(6 * s))
        d.rounded_rectangle((cx - 24 * s, cy - 34 * s, cx + 24 * s, cy + 2 * s), int(12 * s), fill=col)
    elif kind == "check":   # tick mark (yes / got it)
        d.line([(cx - 32 * s, cy + 2 * s), (cx - 8 * s, cy + 26 * s), (cx + 34 * s, cy - 26 * s)], fill=col, width=int(11 * s), joint="curve")
    elif kind == "cross":   # X (no / missed it)
        d.line((cx - 28 * s, cy - 28 * s, cx + 28 * s, cy + 28 * s), fill=col, width=int(11 * s)); d.line((cx - 28 * s, cy + 28 * s, cx + 28 * s, cy - 28 * s), fill=col, width=int(11 * s))
    else:  # hide / default: triangle
        d.polygon([(cx - 36 * s, cy + 26 * s), (cx, cy - 30 * s), (cx + 36 * s, cy + 26 * s)], outline=col, width=int(6 * s))

COLS = [(205, 30, 30), (30, 95, 210), (215, 150, 20), (35, 150, 75)]
def vote_card(frame, story, u):
    d = ImageDraw.Draw(frame, "RGBA")
    d.rectangle((0, 0, W, H), fill=(0, 0, 0, int(170 * eio(u / 0.4))))
    ch = story["choice"]; n = len(ch)
    if u > 0.05:
        hf = font(ANTON, 110); ask = story.get("ask", "WHAT DO YOU DO?")
        while hf.getlength(ask) > SAFE_W + 40: hf = font(ANTON, hf.size - 4)
        stroke_text(d, (SAFE_X, 560), ask, hf, WHITE, sw=9)
    for i, (txt, ic) in enumerate(ch):
        k = eob((u - 0.15 - i * 0.12) / 0.35)
        if k <= 0: continue
        if n == 2: cx = SAFE_X + (-190 if i == 0 else 190); cy = 900; w, h = 330 * k, 230 * k
        else: cx = SAFE_X + (-190 if i % 2 == 0 else 190); cy = 830 + (i // 2) * 240; w, h = 350 * k, 210 * k
        d.rounded_rectangle((cx - w / 2 + 6, cy - h / 2 + 10, cx + w / 2 + 6, cy + h / 2 + 10), 34, fill=(0, 0, 0, 170))
        d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), 34, fill=COLS[i])
        if k > 0.6:
            if n == 4: d.text((cx - w / 2 + 36, cy - h / 2 + 36), "ABCD"[i], font=mont(52), fill=WHITE, anchor="mm")
            icon(d, ic, cx, cy - 38, 0.9)
            f = mont(56);
            while f.getlength(txt) > w - 40: f = mont(f.size - 3)
            d.text((cx, cy + 58), txt, font=f, fill=WHITE, anchor="mm")
    if u > 0.7:
        pulse = 1 + 0.05 * math.sin(u * 7)
        stroke_text(d, (SAFE_X, 1240), "COMMENT ONE LETTER" if n == 4 else "COMMENT ONE WORD", mont(70 * pulse), GOLD, sw=8)
        stroke_text(d, (SAFE_X, 1330), story.get("ask_foot", "THE MAJORITY WRITES PART " + str(story.get("part", 1) + 1)), mont(40, 800), WHITE, sw=6)

# ------------------------------------------------------------------ finishing
_VIG = None; _GR = None
def finish(frame, fi, fx, tl, t):
    global _VIG, _GR
    if _VIG is None:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        dd = np.sqrt(((xx - W / 2) / (W * 0.6)) ** 2 + ((yy - H * 0.47) / (H * 0.62)) ** 2)
        _VIG = np.clip(1.15 - dd * 0.75, 0.15, 1)[..., None].astype(np.float32)
        rng = np.random.default_rng(3); _GR = [rng.normal(0, 0.035, (H // 2, W // 2)).astype(np.float32) for _ in range(8)]
    f = frame * 1.45 * _VIG
    if "red" in fx: f = f * np.array([1.25, 0.75, 0.75], np.float32) + np.array([0.06, 0, 0], np.float32) * (0.6 + 0.4 * math.sin(t * 6))
    if "flicker" in fx and ((math.sin(fi * 12.9898) * 43758.5453) % 1) < 0.14: f = f * 0.35
    if "glitch" in fx or ("shake" in fx and tl < 0.35):   # chromatic split on scares
        sft = 10 if "glitch" in fx else int(14 * (1 - tl / 0.35))
        if sft > 0: f = np.dstack([np.roll(f[..., 0], sft, 1), f[..., 1], np.roll(f[..., 2], -sft, 1)])
    g = cv2.resize(_GR[fi % 8], (W, H), interpolation=cv2.INTER_NEAREST)[..., None]
    f = f + g
    # filmic contrast curve
    f = np.clip(f, 0, 1); f = f * f * (3 - 2 * f) * 0.35 + f * 0.65
    return f

WT = 0.2   # whip half-length (6 frames)
def whip(fr, story, P, seg, tl, t, total):
    """Whip transition (shot key tr="whip"): the outgoing shot smears off to the left with motion blur, the next smears in
    from the right. Technique from the novitckii stick-figure explainer style (see references/novitckii/stick-figure.md)."""
    if t >= total: return fr
    i = P.index(seg); p = 0.0; sgn = 0
    if seg["sh"].get("tr") == "whip" and i < len(P) - 1 and tl > seg["dur"] - WT:
        p = ((tl - (seg["dur"] - WT)) / WT) ** 2; sgn = -1
    elif i > 0 and P[i - 1]["sh"].get("tr") == "whip" and tl < WT:
        q = tl / WT; p = (1 - q) ** 2; sgn = 1
    if p <= 0.01: return fr
    dx = sgn * p * 420; k = int(1 + p * 160) | 1
    M = np.float32([[1, 0, dx], [0, 1, 0]])
    fr = cv2.warpAffine(fr, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    return cv2.blur(fr, (k, 1))

_BOIL = {}
def boil(fr, fi):
    """Hand-drawn 'line boil': a tiny smooth wobble of every edge that changes on twos (12 fps), like traced cel animation,
    so the drawings never sit machine-still. ~1.5 px, invisible as distortion, felt as 'drawn by hand'."""
    k = (fi // 2) % 6
    if k not in _BOIL:
        rng = np.random.default_rng(100 + k)
        dx = cv2.resize(rng.normal(0, 1, (12, 7)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) * 1.5
        dy = cv2.resize(rng.normal(0, 1, (12, 7)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) * 1.5
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        _BOIL[k] = (xx + dx, yy + dy)
    mx, my = _BOIL[k]
    return cv2.remap(fr, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def frame_at(story, P, total, t, fi):
    if t >= total: seg = P[-1]; k = 1.0; tl = seg["dur"]
    else:
        seg = next(s for s in P if t < s["st"] + s["dur"]); tl = t - seg["st"]; k = tl / seg["dur"]
    sh = seg["sh"]
    params = {key: V(v, k) for key, v in sh.get("p", {}).items()}
    params["_tl"] = tl                                                  # shot-local clock (timed events like a fireball)
    img = noir.render(sh["scene"], params, t)
    cam = sh.get("cam", [1.0, 1.08, 0.5, 0.5])
    z = cam[0] + (cam[1] - cam[0]) * eio(min(1, k))
    if tl < 0.18 and t < total: z *= 1 + 0.05 * (1 - tl / 0.18)        # punch-in on every cut
    cx = V(cam[2], k) * noir.CW; cy = V(cam[3], k) * noir.CH
    # AUTO-CUT (2026-12-11 research: Shorts hold best with a visual change every 1.5-2.5 s; our shots averaged 4+ s). A long shot
    # is split into ~2.2 s beats; odd beats cut to a tighter detail framing on the same subject (scene action stays continuous).
    beatdip = None
    # 2026-12-17 20:20: shots that START in the first 15 s (the drop-off zone) use 1.5 s beats and split from 1.9 s, later shots keep
    # 2.2 s / 2.6 s. Before, the opening cut ~24/min vs ~32/min after (eyescheck PACE warn on Locked Up Tight); viewers leave in
    # the first seconds, so the opening must be the FASTEST part. Decided per shot (seg start) so a shot's beats stay even.
    op = seg["st"] < 15
    bl0, split0 = (1.5, 1.9) if op else (2.2, 2.6)
    nb = max(1, int(seg["dur"] / bl0 + 0.5)) if (t < total and seg["dur"] > split0 and sh["scene"] != "black" and not sh.get("nocut")) else 1
    if nb > 1:
        bl = seg["dur"] / nb; j = min(nb - 1, int(tl / bl)); bt = tl - j * bl
        early = t < 15                                                  # 2026-12-16: opening beats read as REAL cuts (eyes PACE)
        # LOOP-SAFE (2026-12-17 23:50): in the LAST shot the final beat is always the wide one, so the frame under the vote card
        # matches the hook framing (the loop) without nocut freezing the shot (ODK3 P2: nocut gave a 3.4 s static end shot).
        det = (j % 2 == 1) if not (seg is P[-1] and nb % 2 == 0) else (j % 2 == 0)
        if det and seg["kind"] == "hook":
            # CARD-SAFE HOOK BEATS (2026-12-25 05:29 run): the hook card sits over ~0.28-0.47 of the frame for the whole hook shot.
            # hookframe.py only checks the WIDE framing, and the x1.42 detail beat pushed the impossible thing up under the card
            # (Head Count P2: "EMMA'S GREY." printed across Emma's grey face at 1.7 s). Hook detail beats now stay close to the
            # checked framing: a gentle x1.12 push + small sideways shift, still a visible change for the pacing rule.
            z *= 1.12 + 0.03 * eio(bt / bl)
            cx += (0.04 if (j // 2) % 2 == 0 else -0.04) * noir.CW
        elif det:
            z *= (1.42 if early else 1.32) + 0.04 * eio(bt / bl)
            cx += ((0.08 if early else 0.05) if (j // 2) % 2 == 0 else -(0.08 if early else 0.05)) * noir.CW; cy -= 0.02 * noir.CH
        if j > 0 and bt < 0.15: z *= 1 + 0.04 * (1 - bt / 0.15)          # small punch on each beat cut
        # 2026-12-28 20:40: the 0.06 s beat dip was ~1 frame at 30 fps and bottomed at 35%, so check_animation flagged a
        # single dark frame mid-shot (Shadow Dog P1 f358 on "NIGHT"). Now 0.12 s, eased, floor 55%: reads as a cut, never a blink.
        if j > 0 and bt < 0.12: beatdip = (bt / 0.12) ** 0.8
    cx += math.sin(t * 0.7) * 6; cy += math.cos(t * 0.5) * 5            # handheld drift
    fx = sh.get("fx", [])
    if "shake" in fx and t < total:
        a = 26 * math.exp(-tl * 3) + 3; cx += math.sin(t * 57) * a; cy += math.cos(t * 43) * a
    ww, hh = noir.CW / z, noir.CH / z
    x0 = min(max(cx - ww / 2, 0), noir.CW - ww); y0 = min(max(cy - hh / 2, 0), noir.CH - hh)
    # KEEP BOX (2026-12-17 18:29): shot key keep=(x0, y0, x1, y1) in scene pixels = something that must stay fully in frame through
    # every auto-cut beat / punch / shake (eyescheck CLIP: Longest Night's stove clock lost its "AM" on the detail beats). The
    # framing slides just enough to contain it; if the box is wider than the view it is ignored.
    kb = sh.get("keep")
    if kb:
        # KEEP MARGIN + CAPTION-SAFE (2026-12-18 08:29): pad the box by 4% of the view so OCR'd text never sits on the edge (eyescheck
        # CLIP: Longest Night's "AM" at 0.99 of the width), and on narrated shots slide the view so the box ends above the caption band
        # (the "THEN YOU BLOW" caption sat on the 7:21 clock). Each part is skipped when it cannot fit.
        mx, my = 0.04 * ww, 0.04 * hh
        if kb[2] - kb[0] + 2 * mx <= ww: x0 = min(max(min(x0, kb[0] - mx), kb[2] + mx - ww), noir.CW - ww); x0 = max(x0, 0)
        elif kb[2] - kb[0] <= ww: x0 = min(max(min(x0, kb[0]), kb[2] - ww), noir.CW - ww); x0 = max(x0, 0)
        if kb[3] - kb[1] <= hh: y0 = min(max(min(y0, kb[1] - my), kb[3] + my - hh), noir.CH - hh); y0 = max(y0, 0)
        if seg["kind"] in ("text", "say") and t < total:
            lim = (CAP_Y - 110) * hh / H                                  # scene px from the view top where the caption band starts
            if kb[3] - y0 > lim and kb[1] - (kb[3] - lim) >= 0: y0 = min(max(y0, kb[3] - lim), noir.CH - hh, kb[1])
    M = np.float32([[W / ww, 0, -x0 * W / ww], [0, H / hh, -y0 * H / hh]])
    fr = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    fr = boil(fr, fi)
    fr = whip(fr, story, P, seg, tl, t, total)
    if sh.get("flash") and tl < 0.2 and t < total: fr = fr + (1 - tl / 0.2) * 0.85
    # 2026-12-19 08:50: the 0.07 s dip started at pure black and lasted ~1 frame at 30 fps, so check_animation saw a
    # single dark frame ("flash") on shot changes. Now a 0.12 s eased dip that bottoms at 30%: reads as a cut, never a blink.
    if t < total and tl < 0.12 and seg is not P[0]: fr = fr * (0.3 + 0.7 * (tl / 0.12) ** 0.8)  # quick dip between shots
    if beatdip is not None and t < total: fr = fr * (0.55 + 0.45 * beatdip)  # softer dip on auto-cut beats
    fr = finish(fr, fi, fx if t < total else [], tl, t)
    out = Image.fromarray((np.clip(fr, 0, 1) * 255).astype(np.uint8))
    d = ImageDraw.Draw(out, "RGBA")
    if t < total:
        # 2026-12-31: no series pill under the hook card (the card covered it except a red sliver beside its first letter)
        if (sh["scene"] != "black" or seg["kind"] != "text") and seg["kind"] != "hook": draw_part(d, story)
        if sh.get("_stage") and seg["kind"] != "hook": draw_stage(d, sh["_stage"][0], t - sh["_stage"][1])
        if sh.get("rank"): draw_rank(d, sh, tl, story)
        if seg["kind"] == "hook": draw_hook(d, sh["card"], tl, sh.get("card_y", 520))
        elif seg["kind"] == "say": draw_say(d, sh["say"], tl, t)
        else:
            pages = groups(seg["words"]); page = None
            for pg in pages:
                if tl >= pg[0][0] - 0.02: page = pg
            if page and tl < page[-1][1] + 0.6: draw_caption(d, page, tl, sh.get("cap_y"))
    else:
        vote_card(out, story, t - total)
    return out

def encoder(path):
    return subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                             "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-maxrate", "6000k", "-bufsize", "12000k", "-pix_fmt", "yuv420p", path],
                            stdin=subprocess.PIPE)

# PER-SHOT AMBIENCE (2026-12-11): the room tone follows the location. A shot may set amb="..." itself; with story amb_map=True
# (set it on every new story) each scene gets its own bed from SCENE_AMB, black/face/close-up shots keep the previous bed,
# and the story's amb is the fallback. Returns a plain kind string when nothing changes (old renders sound identical).
SCENE_AMB = {"aquarium": "aquarium", "gasstop": "gasstation", "snowman": "frontsnow", "ovenlight": "ovenkitchen", "shoehall": "shoehall", "busstop": "busstop", "hoops": "hoopyard", "telescope": "stargaze", "trainset": "basement", "dishes": "sink", "arcade": "arcade", "haircut": "house", "cinema": "cinema", "sunrise": "snowpath", "bucketsill": "nyeyard", "porchpots": "nyeyard", "suitcase": "nyeyard", "selfies": "house", "grapes": "house", "sparklers": "nyeyard", "dumplings": "simmer", "icehall": "hotelhall", "redlight": "tollidle", "escalator": "mall", "crossing": "crossing", "icepool": "ice", "shoulders": "house", "pond": "rink", "roofline": "snowpath", "hottub": "pool", "firepit": "firepit", "garage": "driveway", "lanes": "alley", "piano": "house", "drivethru": "drivethru", "tollbooth": "tollidle", "yardtent": "yardtent", "hotelpool": "pool", "footbridge": "snowpath", "snowmobile": "snowmobile", "laundromat": "laundromat", "rowboat": "lake", "nightbus": "nightbus", "haywagon": "haywagon", "cartlot": "cartlot", "wheel": "wheel", "rink": "rink", "resurfacer": "arena", "elevator": "elevator", "carwash": "carwash", "firstfoot": "nyehall", "whiteout": "whiteout", "barn": "barn", "backdoor": "winterwin", "pew": "church", "sledpath": "snowpath", "cousinrow": "house", "xmasbed": "bedroom", "pullout": "house", "chairlift": "chairlift", "skylight": "winterwin", "treehouse": "treehouse", "hullbunk": "harbor", "tuckbed": "bedroom", "airbed": "bedroom", "landline": "house", "kitchen": "house", "living": "house", "tvroom": "house", "stairs": "house", "stairview": "house", "understairs": "house",
             "pond": "ice", "polar": "wind", "desert": "wind", "sky": "night", "snowyard": "wind", "driveway": "night", "porch": "night",
             "gamer": "room", "candle": "storm", "tree": "house", "fogwindow": "winterwin", "stairwell": "house", "advent": "house", "backseat": "car", "musicbox": "bedroom", "hearth": "fire", "shanty": "ice", "lockup": "house", "guestroom": "house", "angelyard": "winterwin", "twinbeds": "bedroom", "tent": "winterwin", "woodstove": "fire", "fort": "fort", "train": "train", "hairbrush": "bedroom", "radiator": "house", "rocker": "bedroom", "pocketwatch": "fire", "planeseat": "plane"}
KEEP_AMB = {"black", "face", "eye", "herohead", "phone", "photos", "videocall", "book"}
def amb_segments(story, P):
    base = story.get("amb", "bedroom"); segs = []; cur = base
    for s in P:
        sh = s["sh"]; k = sh.get("amb")
        if k is None and story.get("amb_map"):
            sc = sh.get("scene"); k = cur if sc in KEEP_AMB else SCENE_AMB.get(sc, base)
        k = k or cur
        if not segs or segs[-1][1] != k: segs.append((s["st"], k))
        cur = k
    return segs[0][1] if len(segs) <= 1 else segs

END = 5.0
LUFS_TARGET, LUFS_TOL = -15.0, 0.7

def level_wav(wav, target=LUFS_TARGET, tol=LUFS_TOL):
    """Two-pass linear loudnorm of the final mix to ~-15 LUFS / -1 dBTP, only when it lands outside target +- tol.
    Linear mode = one fixed gain (no pumping); if the peaks would not allow it ffmpeg falls back to dynamic, which we log.
    (2026-12-30 09:29 run: replaces the manual loudnorm fix after a quiet -16.9 LUFS mix.) LEVEL=0 skips it."""
    if os.environ.get("LEVEL") == "0": return None
    import json as _json, re as _re
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", wav, "-af", "loudnorm=I=%s:TP=-1:LRA=11:print_format=json" % target,
                        "-f", "null", "-"], capture_output=True, text=True)
    m = _re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr)
    if not m: print("level_wav: no loudnorm stats"); return None
    st = _json.loads(m.group(0)); li = float(st["input_i"])
    if abs(li - target) <= tol:
        print("level_wav: %.1f LUFS, within %.1f of %.1f, untouched" % (li, tol, target)); return li
    af = ("loudnorm=I=%s:TP=-1:LRA=11:linear=true:measured_I=%s:measured_TP=%s:measured_LRA=%s:measured_thresh=%s:offset=%s:print_format=json"
          % (target, st["input_i"], st["input_tp"], st["input_lra"], st["input_thresh"], st["target_offset"]))
    tmp = wav + ".lev.wav"
    r2 = subprocess.run(["ffmpeg", "-y", "-hide_banner", "-nostats", "-i", wav, "-af", af, "-ar", "48000", tmp], capture_output=True, text=True)
    if r2.returncode != 0 or not os.path.exists(tmp): print("level_wav: second pass failed, mix kept"); return li
    m2 = _re.search(r"\{[^{}]*\"output_i\"[^{}]*\}", r2.stderr); st2 = _json.loads(m2.group(0)) if m2 else {}
    os.replace(tmp, wav)
    print("level_wav: %.1f -> %s LUFS (%s)" % (li, st2.get("output_i", "?"), st2.get("normalization_type", "?")))
    return li

def render(story, out, stills=None):
    P, total_story = plan(story)
    total = total_story + story.get("end", END)
    if stills: return [frame_at(story, P, total_story, t, int(t * FPS)) for t in stills]
    vt = out + ".v.tmp.mp4"
    if os.environ.get("AUDIO_ONLY") and os.path.exists(out + ".mp4"):   # re-mix the sound only, keep the rendered picture (minutes, not 15+)
        import shutil; shutil.copy(out + ".mp4", vt)
    else:
        p = encoder(vt)
        n = int(total * FPS); t0 = time.time()
        for i in range(n):
            p.stdin.write(frame_at(story, P, total_story, i / FPS, i).tobytes())
            if i and i % (FPS * 5) == 0:   # progress every 5 s of video so a background render.log can be polled (2026-12-23)
                el = time.time() - t0
                print("  %s frame %d/%d (%d%%) %.0fs elapsed, ETA %.0fs" % (story["slug"], i, n, 100 * i // n, el, el * (n - i) / i),
                      flush=True)
        p.stdin.close(); assert p.wait() == 0
    ev = []
    for s in P:
        for x in s["sh"].get("sfx", []):   # "name@0.7" (2027-01-02) lands the effect at 70 % of the shot, "name@0.3s" at 0.3 s (e.g. on the frame a param reaches 1)
            nm, _, fr = x.partition("@")
            off = (float(fr[:-1]) if fr.endswith("s") else float(fr) * s["dur"]) if fr else 0.02   # "name@0.3s" = 0.3 s into the shot
            ev.append((s["st"] + off, nm, s["dur"]))
        if s["sh"].get("flash"):
            ev.append((s["st"], "whoosh", 0))
            ev.append((max(0, s["st"] - 0.6), "hush", 0.55))   # drop the room to near-silence right before the scare
        if s["sh"].get("tr") == "whip": ev.append((s["st"] + s["dur"] - 0.05, "whoosh", 0))
        if s["sh"].get("rank"):   # countdown beats: whoosh into the slam, impact on the number, ticks while the stat counts
            ev += [(max(0, s["st"] - 0.15), "whoosh", 0), (s["st"] + 0.1, "thud", 0)]
            if s["sh"].get("stat") is not None: ev.append((s["st"] + 0.3, "tick", 0))   # ticks only when a number actually counts
    ev.append((total_story, "boom", 0)); ev.append((total_story + 0.1, "whoosh", 0))
    ch = story["choice"]
    if story.get("outro"): outro = story["outro"]
    elif len(ch) == 4: outro = "What do you do? " + " ".join(f"{'ABCD'[i]}, {c[0].lower()}." for i, c in enumerate(ch)) + " Comment one letter."
    else: outro = f"Comment one word. {ch[0][0].lower()}, or {ch[1][0].lower()}."
    clips = story["_voice"] + [(total_story + 0.75, voice.speak(outro, "narrator"))]
    wav = out + ".wav"
    sound.build(total, ev, amb_segments(story, P), story.get("horror", True), wav, seed=hash(story["slug"]) % 1000, voice=clips)
    level_wav(wav)   # 2026-12-30 09:29: final loudness pass (Thumbs Up came out -16.9 LUFS and needed a manual loudnorm)
    try:   # automatic sound QC on every render (2026-12-11): per-cue levels + spectrogram next to the video, read before posting
        rows, clip = sound.report(wav, ev, out + "-sound.png")
        with open(out + "-sound.txt", "w") as f:
            f.write("clipping: %s\n" % clip)
            for r_ in rows: f.write(str(r_) + "\n")
    except Exception as e:
        print("sound report failed:", e)
    tmp = out + ".tmp.mp4"
    r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", vt, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                        "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2", "-shortest", "-movflags", "+faststart", tmp])
    if r.returncode == 0:
        os.replace(tmp, out + ".mp4"); os.remove(vt); os.remove(wav)
    return total
