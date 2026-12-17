"""Pre-post check + Instagram-safe re-encode (added 2026-12-10 after Porch Light failed twice with "container status: ERROR").

    python3 engine/prepost.py videos/NN-name-partK.mp4          # check only
    python3 engine/prepost.py videos/NN-name-partK.mp4 --fix    # re-encode in place to the safe spec, then check
    python3 engine/prepost.py videos/NN-name-partK.mp4 --post   # + caption rules and "already posted?" guard (log.md)

Safe spec (Meta's Reels recommendations): H.264 High <= level 4.0, yuv420p, 30 fps, closed 2 s GOP, ~4.5 Mbps,
AAC 48 kHz stereo, moov atom first (faststart), 3-90 s, under 50 MB.
After pushing, post with the commit-SHA raw URL (https://raw.githubusercontent.com/dailyranks/Ranksfolder/<sha>/<path>):
it is a brand-new URL, so no CDN-cached error response can be served to Instagram's fetcher.
"""
import os as _os
import json, os, struct, subprocess, sys
_KB = int(__import__("os").environ.get("PREPOST_KBPS", "3000"))   # 3000k keeps ~40 s dark Reels under 20 MB (jsDelivr limit); was 4500k

def probe(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", p], capture_output=True, text=True)
    if r.returncode or not r.stdout.strip(): sys.exit(f"FAIL ffprobe could not read {p}: {r.stderr.strip()[:200]}")
    return json.loads(r.stdout)

def atoms(p):
    out = []
    with open(p, "rb") as f:
        while True:
            h = f.read(8)
            if len(h) < 8: break
            sz, t = struct.unpack(">I4s", h); out.append(t.decode("latin1"))
            if sz == 1: sz = struct.unpack(">Q", f.read(8))[0]; f.seek(sz - 16, 1)
            elif sz == 0: break
            else: f.seek(sz - 8, 1)
    return out

def check(p):
    j = probe(p); v = next(s for s in j["streams"] if s["codec_type"] == "video"); a = [s for s in j["streams"] if s["codec_type"] == "audio"]
    dur = float(j["format"]["duration"]); size = int(j["format"]["size"]); br = int(v.get("bit_rate", 0))
    fps = eval(v["r_frame_rate"]); at = atoms(p)
    rules = [
        ("h264", v["codec_name"] == "h264"), ("1080x1920", (v["width"], v["height"]) == (1080, 1920)),
        ("yuv420p", v["pix_fmt"] == "yuv420p"), ("level<=4.0", int(v.get("level", 99)) <= 40), ("30 fps", abs(fps - 30) < 0.01),
        ("video <= 5.5 Mbps", br <= 5_500_000), ("aac audio", bool(a) and a[0]["codec_name"] == "aac"),
        ("audio 48 kHz", bool(a) and a[0]["sample_rate"] == "48000"), ("3-90 s", 3 <= dur <= 90),
        ("< 50 MB", size < 50_000_000), ("moov before mdat", "moov" in at and at.index("moov") < at.index("mdat")),
    ]
    for name, ok in rules: print(("PASS " if ok else "FAIL ") + name)
    print(f"{dur:.1f} s, {size / 1e6:.1f} MB, video {br / 1e6:.2f} Mbps")
    return all(ok for _, ok in rules)

def fix(p):
    tmp = p + ".safe.mp4"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", p, "-c:v", "libx264", "-profile:v", "high", "-level", "4.0", "-pix_fmt", "yuv420p",
                    "-r", "30", "-g", "60", "-keyint_min", "60", "-sc_threshold", "0", "-b:v", f"{_KB}k", "-maxrate", f"{int(_KB*1.1)}k", "-bufsize", f"{_KB*2}k",
                    "-preset", "veryfast", "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart", tmp], check=True)
    os.replace(tmp, p)

HERE = os.path.dirname(os.path.abspath(__file__))
WS = os.path.dirname(HERE)

def check_post(p):
    """Caption + already-posted guard (added 2026-12-16): overlapping runs must never double-post a Reel."""
    import re
    stem = os.path.splitext(os.path.basename(p))[0]; rel = "videos/" + os.path.basename(p)
    cap = os.path.join(WS, "captions", stem + ".txt"); rules = []
    if os.path.exists(cap):
        c = open(cap).read().strip(); first = c.splitlines()[0]
        tags = re.findall(r"#\w+", c)
        rules += [("caption exists", True), ("caption <= 2200 chars", len(c) <= 2200), ("<= 4 hashtags", len(tags) <= 4),
                  ("line 1 is the comment ask", "comment" in first.lower()),
                  ("search phrase in body", "scary story" in c.lower() or "horror story" in c.lower()),
                  # 2026-12-17: "Only Dad Knows #3" in a caption becomes a junk hashtag (#3) on Instagram, eats one of the
                  # 4 tag slots and sits in the visible feed window (ig-caption TAG PLACEMENT warn). Write "episode 3" instead.
                  ("no '#<number>' series tags", not re.search(r"#\d", c))]
    else:
        rules.append(("caption exists", False))
    log = open(os.path.join(WS, "log.md")).read()
    reel_lines = [l for l in log.splitlines() if "| REEL |" in l and rel in l and "Instagram" in l]
    rules.append(("not yet posted as an IG Reel (log.md)", not reel_lines))
    shelved = "23-most-searched-games" in p or "19-hottest-ever" in p or "21-meteor-showers" in p or "17-coldest-ever" in p
    rules.append(("not SHELVED/HELD fact video", not shelved))
    for name, ok in rules: print(("PASS " if ok else "FAIL ") + name)
    for l in reel_lines: print("   already:", l[:140])
    return all(ok for _, ok in rules)

if __name__ == "__main__":
    # flags may come before or after the path (2026-12-17: `--post videos/..` crashed with a JSON error)
    paths = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(paths) != 1: sys.exit("usage: prepost.py videos/NN-name-partK.mp4 [--fix] [--post]")
    p = paths[0]
    if not os.path.isfile(p): sys.exit(f"FAIL file not found: {p}")
    if "--fix" in sys.argv: fix(p)
    ok = check(p)
    if "--post" in sys.argv: ok = check_post(p) and ok
    sys.exit(0 if ok else 1)
