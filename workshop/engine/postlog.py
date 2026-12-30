#!/usr/bin/env python3
"""postlog.py - write the log.md + youtube_queue.md lines for a posted Reel, the same way every time.

    python3 engine/postlog.py <NN-name-partK> "<Title Part K>" <ig_media_id> <first_comment_id> <raw_sha> [<yt_id>] [--when HH:MM] [--dry]

Appends to workshop/log.md:
  - YYYY-MM-DD HH:MM UTC | Instagram | REEL | <Title> | videos/<slug>.mp4 raw@<sha7> | media <id>, is_ai_generated false, thumb_offset 1500 | first comment <id>
  - YYYY-MM-DD HH:MM UTC | YouTube | UPLOAD | <Title> | <yt_id> public cat 24        (only when yt_id given)
and to workshop/youtube_queue.md a numbered row (next number after the last row), marked uploaded when yt_id given,
otherwise "queued". Refuses (exit 1) when the media id or the video path is already in log.md, or the video file is missing,
so overlapping runs can't double-log a post.

Stories (2026-12-27 18:29 run):
    python3 engine/postlog.py --story <NN-name-partK|stories/NN-...-teaser> "<Title Part K>" <story_media_id> <raw_sha> [--when HH:MM] [--dry]
writes one uniform line slot.py parses:
  - YYYY-MM-DD HH:MM UTC | Instagram | STORY | <Title> (full N.N s Reel|teaser) | <path> raw@<sha7> | story media <id>
Refuses when the story media id is logged, or a STORY line is already logged in the last 6 h (the other run got this slot).
"""
import datetime as dt, os, re, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # workshop/
LOG = os.path.join(HERE, "log.md")
QUEUE = os.path.join(HERE, "youtube_queue.md")
VIDEOS = os.path.join(os.path.dirname(HERE), "videos")


def score_title(slug):
    """Latest 'YouTube title: "... #shorts"' in projects/<slug>/score.md (re-renders append; last wins), or None."""
    p = os.path.join(HERE, "projects", slug, "score.md")
    if not os.path.exists(p):
        return None
    t = re.findall(r'YouTube title:?\s*"(.+?#shorts)"', open(p, encoding="utf-8").read())
    return t[-1] if t else None


def story(argv, dry, when):
    if len(argv) < 4:
        print(__doc__); return 2
    slug, title, media, sha = argv[:4]
    now = dt.datetime.now(dt.timezone.utc)
    if when:
        h, m = map(int, when.split(":")); t = now.replace(hour=h, minute=m)
        now = t if t <= now + dt.timedelta(minutes=1) else now
    rel = slug if slug.startswith(("videos/", "stories/")) else f"videos/{slug}"
    rel = rel if rel.endswith(".mp4") else rel + ".mp4"
    full = os.path.join(os.path.dirname(HERE), rel)
    problems = []
    if not os.path.exists(full):
        problems.append(f"missing file {rel}")
    if not re.fullmatch(r"\d{15,20}", media):
        problems.append("story media id should be a long number")
    log = open(LOG, encoding="utf-8").read()
    if f"media {media}" in log:
        problems.append(f"media {media} already in log.md")
    for m in re.finditer(r"^- (\d{4}-\d{2}-\d{2} \d{2}:\d{2}) UTC \| Instagram \| STORY", log, re.M):
        t = dt.datetime.strptime(m.group(1), "%Y-%m-%d %H:%M").replace(tzinfo=dt.timezone.utc)
        if dt.timedelta(0) <= now - t < dt.timedelta(hours=6):
            problems.append(f"a STORY is already logged at {m.group(1)} UTC (same slot)")
    if problems:
        print("POSTLOG REFUSED:\n  " + "\n  ".join(problems)); return 1
    kind = "teaser"
    if rel.startswith("videos/"):
        try:
            import subprocess
            d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", full],
                                     capture_output=True, text=True).stdout.strip())
            kind = f"full {d:.1f} s Reel, no teaser needed"
        except Exception:
            kind = "full Reel"
    line = f"- {now.strftime('%Y-%m-%d %H:%M UTC')} | Instagram | STORY | {title} ({kind}) | {rel} raw@{sha[:7]} | story media {media}"
    print(line)
    if dry:
        print("(dry run, nothing written)"); return 0
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(("" if log.endswith("\n") else "\n") + line + "\n")
    print("POSTLOG OK")
    return 0


def main(argv):
    if "--story" in argv:
        argv = [a for a in argv if a != "--story"]
        dry = "--dry" in argv; argv = [a for a in argv if a != "--dry"]
        when = None
        if "--when" in argv:
            i = argv.index("--when"); when = argv[i + 1]; del argv[i:i + 2]
        return story(argv, dry, when)
    dry = "--dry" in argv
    argv = [a for a in argv if a != "--dry"]
    when = None
    if "--when" in argv:
        i = argv.index("--when"); when = argv[i + 1]; del argv[i:i + 2]
    if len(argv) < 5:
        print(__doc__); return 2
    slug, title, media, fc, sha = argv[:5]
    yt = argv[5] if len(argv) > 5 else None
    now = dt.datetime.now(dt.timezone.utc)
    if when:
        h, m = map(int, when.split(":")); real = now; now = now.replace(hour=h, minute=m)
        # 2026-12-26 14:29 run: a guessed --when 14:36 was logged 4 min in the FUTURE (post was 14:31),
        # which would shift the 170-minute cadence check. A --when ahead of the clock is refused for now.
        if now > real + dt.timedelta(minutes=1):
            print(f"WARNING --when {when} is in the future (now {real.strftime('%H:%M')} UTC): logging the current time instead")
            now = real
    stamp = now.strftime("%Y-%m-%d %H:%M UTC")
    path = f"videos/{slug}.mp4"
    problems = []
    if not os.path.exists(os.path.join(VIDEOS, slug + ".mp4")):
        problems.append(f"missing file {path}")
    log = open(LOG, encoding="utf-8").read()
    if f"media {media}" in log:
        problems.append(f"media {media} already in log.md")
    if re.search(r"\| Instagram \| REEL[^|]*\|[^|]*\| " + re.escape(path), log):
        problems.append(f"{path} already logged as an Instagram REEL")
    if not re.fullmatch(r"\d{15,20}", media) or not re.fullmatch(r"\d{15,20}", fc):
        problems.append("media / first comment ids should be long numbers")
    if yt and not re.fullmatch(r"[A-Za-z0-9_-]{11}", yt):
        problems.append(f"youtube id {yt!r} is not 11 chars")
    q = open(QUEUE, encoding="utf-8").read()
    if yt and yt in q:
        problems.append(f"youtube id {yt} already in youtube_queue.md")
    if problems:
        print("POSTLOG REFUSED:\n  " + "\n  ".join(problems)); return 1
    nums = [int(n) for n in re.findall(r"^\| (\d+) \|", q, re.M)]
    nxt = (max(nums) + 1) if nums else 1
    lines = [f"- {stamp} | Instagram | REEL | {title} | {path} raw@{sha[:7]} | media {media}, is_ai_generated false, thumb_offset 1500 | first comment {fc}"]
    if yt:
        lines.append(f"- {(now + dt.timedelta(minutes=2)).strftime('%Y-%m-%d %H:%M UTC')} | YouTube | UPLOAD | {title} | {yt} public cat 24")
    status = f"uploaded: {yt} ({now.strftime('%Y-%m-%d')} ~{(now + dt.timedelta(minutes=2)).strftime('%H:%M')} UTC, public, cat 24)" if yt else "queued"
    if not yt:
        # 2026-12-30 05:29 run: a queued row carries its YouTube title (latest one in the project's score.md),
        # so the upload run after a daily-limit hit doesn't have to dig for it.
        ytt = score_title(slug)
        if ytt:
            status += f' (title "{ytt}")'
        else:
            print("POSTLOG NOTE: no 'YouTube title: \"...#shorts\"' in the project's score.md; add it to the row by hand")
    row = f"| {nxt} | {title} (horror, Instagram {now.strftime('%Y-%m-%d %H:%M')} UTC, media {media}) | {path} | {status} |"
    print("\n".join(lines)); print(row)
    if dry:
        print("(dry run, nothing written)"); return 0
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(("" if log.endswith("\n") else "\n") + "\n".join(lines) + "\n")
    with open(QUEUE, "a", encoding="utf-8") as f:
        f.write(("" if q.endswith("\n") else "\n") + row + "\n")
    print("POSTLOG OK")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
