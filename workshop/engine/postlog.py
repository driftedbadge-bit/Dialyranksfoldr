#!/usr/bin/env python3
"""postlog.py - write the log.md + youtube_queue.md lines for a posted Reel, the same way every time.

    python3 engine/postlog.py <NN-name-partK> "<Title Part K>" <ig_media_id> <first_comment_id> <raw_sha> [<yt_id>] [--when HH:MM] [--dry]

Appends to workshop/log.md:
  - YYYY-MM-DD HH:MM UTC | Instagram | REEL | <Title> | videos/<slug>.mp4 raw@<sha7> | media <id>, is_ai_generated false, thumb_offset 1500 | first comment <id>
  - YYYY-MM-DD HH:MM UTC | YouTube | UPLOAD | <Title> | <yt_id> public cat 24        (only when yt_id given)
and to workshop/youtube_queue.md a numbered row (next number after the last row), marked uploaded when yt_id given,
otherwise "queued". Refuses (exit 1) when the media id or the video path is already in log.md, or the video file is missing,
so overlapping runs can't double-log a post.
"""
import datetime as dt, os, re, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # workshop/
LOG = os.path.join(HERE, "log.md")
QUEUE = os.path.join(HERE, "youtube_queue.md")
VIDEOS = os.path.join(os.path.dirname(HERE), "videos")


def main(argv):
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
