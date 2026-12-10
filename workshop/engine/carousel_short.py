"""Turn a rules carousel into a narrated 1080x1920 YouTube Short / Reel (ig-repurpose).
Each slide sits inside the safe zone with a slow zoom while the narrator reads it; ambience from sound.py."""
import os, sys, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import voice, sound
from art import cond
from film import vignette_mask, grain, G_ALPHA, BLACK, rich, SAFE_X

W, H, FPS = 1080, 1920, 30
SW, SH = 760, 950          # slide size on screen: x 70-830, inside the safe zone
X0, Y0 = int(SAFE_X - SW / 2), 300

def render(slide_dir, lines, vote, out, amb="bedroom", seed=7):
    """lines: list of (slide_number, narration_text). vote: (question, answer_hint) for the end card."""
    slides, clips, t = [], [], 0.3
    for n, text in lines:
        a = voice.speak(text, "narrator")
        d = len(a) / voice.SR + 0.55
        slides.append((t, d, Image.open(os.path.join(slide_dir, f"{n:02d}.jpg")).convert("RGB")))
        clips.append((t + 0.1, a)); t += d
    end_t = t; total = t + 3.5
    q = voice.speak(vote[0], "narrator"); clips.append((end_t + 0.3, q))
    total = max(total, end_t + 0.3 + len(q) / voice.SR + 1.0)
    bg = Image.new("RGB", (W, H), (8, 10, 20))
    vt = out + ".v.tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-b:v", "4500k", "-pix_fmt", "yuv420p", vt], stdin=subprocess.PIPE)
    for i in range(int(total * FPS)):
        tt = i / FPS; fr = bg.copy()
        cur = slides[-1]
        for s in slides:
            if tt < s[0] + s[1]: cur = s; break
        st, d, im = cur
        k = min(1, max(0, (tt - st) / d)); z = 1.0 + 0.05 * k
        w, h = int(SW * z), int(SH * z)
        fr.paste(im.resize((w, h), Image.BILINEAR), (int(X0 + SW / 2 - w / 2), int(Y0 + SH / 2 - h / 2)))
        if tt < st + 0.2:  # quick fade between slides
            dd = ImageDraw.Draw(fr, "RGBA"); dd.rectangle((0, 0, W, H), fill=(0, 0, 0, int(255 * (1 - (tt - st) / 0.2))))
        if tt >= end_t:
            dd = ImageDraw.Draw(fr, "RGBA"); u = tt - end_t
            dd.rectangle((0, 0, W, H), fill=(0, 0, 0, int(min(1, u / 0.4) * 190)))
            if u > 0.3:
                rich(dd, SAFE_X, 760, vote[1].upper(), cond(92, 800))
                rich(dd, SAFE_X, 880, "COMMENT *THE NUMBER*", cond(84, 800))
                rich(dd, SAFE_X, 970, "THE MOST BROKEN RULE IS PART 2", cond(50, 700), sw=5)
        fr.paste(BLACK, (0, 0), vignette_mask()); fr.paste(grain(i), (0, 0), G_ALPHA)
        p.stdin.write(fr.tobytes())
    p.stdin.close(); assert p.wait() == 0
    wav = out + ".wav"
    sound.build(total, [(0.05, "riser", 2.0), (end_t, "boom", 0), (end_t + 0.1, "whoosh", 0)], amb, True, wav, seed=seed, voice=clips)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", vt, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out], check=True)
    os.remove(vt); os.remove(wav)
    return total

NIGHT_SHIFT_LINES = [
    (1, "Pinecrest Motel. Night desk. Your new job has rules. Break one, and you don't clock out."),
    (2, "The last night clerk didn't follow them. His car is still in the parking lot. It's been there since March."),
    (3, "Rule one. Never give out Room 9's key. Room 9 has been empty since 1987. If someone asks for its key, they already have one."),
    (4, "Rule two. The 3 AM guest pays cash. Take it. Don't count it. Don't look at the year on the bills."),
    (5, "Rule three. Don't answer the lobby phone after 2 AM. The screen says it's the front desk calling. You're the front desk."),
    (6, "Rule four. If the manager shows up, look at his shoes. He doesn't work nights."),
    (7, "Rule five. If the ice machine stops humming, hide. Lights off. Count to 300. Not out loud."),
]

if __name__ == "__main__":
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(root, "videos", "carousel-01-night-shift-rules.mp4")
    print(render(os.path.join(root, "carousels", "01-night-shift-rules"), NIGHT_SHIFT_LINES,
                 ("Which rule do you break first? Comment the number.", "Which rule do you break?"), out))
