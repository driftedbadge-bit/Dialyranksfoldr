"""Cut a 15-30 s Instagram Story teaser from a finished Reel, ending on a burned-in line (stickers aren't possible via the API).

    python3 engine/teaser.py videos/NN-name-partK.mp4 stories/NN-name-partK-teaser.mp4 --secs 24 --line "VOTE ON THE REEL"

Keeps the first --secs seconds (hook + build-up, stops before the reveal), then holds 3 s on a darkened last frame
with --line in big gold type and a small white sub-line, so the teaser ends on the cliffhanger."""
import argparse, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import film2

ap = argparse.ArgumentParser()
ap.add_argument("src"); ap.add_argument("dst")
ap.add_argument("--secs", type=float, default=24)
ap.add_argument("--line", default="VOTE ON THE REEL")
ap.add_argument("--sub", default="THE MAJORITY WRITES PART 2")
a = ap.parse_args()
a.secs = max(12.0, min(a.secs, 57.0))
tmp = a.dst + ".end.png"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(a.secs - 0.05), "-i", a.src, "-frames:v", "1", tmp], check=True)
im = Image.open(tmp).convert("RGB").point(lambda v: int(v * 0.35)); d = ImageDraw.Draw(im, "RGBA")
f = film2.mont(92)
while f.getlength(a.line) > film2.SAFE_W and f.size > 40: f = film2.mont(f.size - 4)
film2.stroke_text(d, (film2.SAFE_X, 820), a.line, f, film2.GOLD, sw=9)
film2.stroke_text(d, (film2.SAFE_X, 930), a.sub, film2.mont(42, 800), film2.WHITE, sw=6)
im.save(tmp)
fc = (f"[0:v]trim=0:{a.secs},setpts=PTS-STARTPTS[v0];[1:v]trim=0:3,setpts=PTS-STARTPTS,fps=30,format=yuv420p[v1];"
      f"[0:a]atrim=0:{a.secs},asetpts=PTS-STARTPTS,afade=t=out:st={a.secs - 0.6}:d=0.6[a0];[2:a]atrim=0:3[a1];"
      f"[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", a.src, "-loop", "1", "-t", "3", "-i", tmp,
                "-f", "lavfi", "-t", "3", "-i", "anullsrc=r=48000:cl=stereo", "-filter_complex", fc, "-map", "[v]", "-map", "[a]",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
                "-movflags", "+faststart", a.dst], check=True)
os.remove(tmp); print("teaser", a.dst, round(a.secs + 3, 1), "s")
