#!/usr/bin/env python3
"""queuesync: cross-check videos/ against youtube_queue.md and log.md.

Catches Reels that were posted outside the hourly pipeline (e.g. a user-approved
post from another chat) and never got a youtube_queue.md row, and rendered files
that nothing tracks. Read-only; prints a report and exits 1 if anything needs a row.

Usage (from workshop/):  python3 engine/queuesync.py [--yt-ids id1,id2,...] [--due]
--due: also print the last Instagram REEL line in log.md, minutes since it, and
whether a new Reel is due (170+ min), so overlapping runs agree on the cadence.
--yt-ids: video ids currently on the channel (from Windsor get_data "video"); a
logged YouTube id that is not on the channel is flagged too.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
WS = os.path.dirname(HERE)
ROOT = os.path.dirname(WS)
YTID = re.compile(r"(?<![A-Za-z0-9_-])([A-Za-z0-9_-]{11})(?![A-Za-z0-9_-])")
SKIP = ("23-most-searched-games",)  # SHELVED forever


def due(log_lines, gap=170):
    """Last '| Instagram | REEL |' (or user-approved Reel) time in log.md -> minutes since."""
    import datetime as dt
    best = None
    for l in log_lines:
        if "| Instagram | REEL |" in l or ("Instagram Reel" in l and "posted" in l):
            m = re.search(r"(\d{4}-\d{2}-\d{2}) (\d{2}):(\d{2}) UTC", l)
            if m:
                t = dt.datetime.strptime(f"{m.group(1)} {m.group(2)}:{m.group(3)}", "%Y-%m-%d %H:%M").replace(tzinfo=dt.timezone.utc)
                if best is None or t > best[0]:
                    best = (t, l)
    if not best:
        print("due: no Instagram REEL line found in log.md")
        return
    mins = (dt.datetime.now(dt.timezone.utc) - best[0]).total_seconds() / 60
    state = "DUE" if mins >= gap else f"not due (next at {(best[0] + dt.timedelta(minutes=gap)).strftime('%H:%M')} UTC)"
    print(f"due: last Reel {best[0].strftime('%Y-%m-%d %H:%M')} UTC, {mins:.0f} min ago -> {state}")
    print("     ", best[1][:110])


def quota_hold(queue):
    """Rows held by Windsor's daily YouTube upload limit ('queued ... daily limit').
    The limit resets at midnight Pacific = 08:00 UTC; print whether this run may retry."""
    import datetime as dt
    held = [l for l in queue.splitlines() if l.startswith("|") and "queued" in l.lower() and "limit" in l.lower() and "HELD" not in l and "SHELVED" not in l]
    if not held:
        return
    now = dt.datetime.now(dt.timezone.utc)
    # a row noted 'limit hit YYYY-MM-DD HH:MM UTC' may retry from the next 08:00 UTC after that time
    times = []
    for l in held:
        m = re.search(r"(\d{4}-\d{2}-\d{2}) (\d{2}):(\d{2}) UTC", l.split("|")[-2] if l.count("|") > 2 else l)
        if m:
            times.append(dt.datetime.strptime(f"{m.group(1)} {m.group(2)}:{m.group(3)}", "%Y-%m-%d %H:%M").replace(tzinfo=dt.timezone.utc))
    hit = max(times) if times else now
    reset = hit.replace(hour=8, minute=0, second=0, microsecond=0)
    if reset <= hit:
        reset += dt.timedelta(days=1)
    state = "RETRY NOW" if now >= reset else f"wait (reset {reset.strftime('%Y-%m-%d %H:%M')} UTC, {(reset - now).total_seconds() / 3600:.1f} h)"
    print(f"yt-limit: {len(held)} row(s) held by the YouTube daily limit -> {state}")


def main(argv):
    yt_ids = set()
    if "--yt-ids" in argv:
        i = argv.index("--yt-ids")
        if i + 1 < len(argv):
            yt_ids = {x.strip() for x in argv[i + 1].split(",") if x.strip()}
    queue = open(os.path.join(WS, "youtube_queue.md"), encoding="utf-8").read()
    log_lines = open(os.path.join(WS, "log.md"), encoding="utf-8").read().splitlines()
    vids = sorted(f for f in os.listdir(os.path.join(ROOT, "videos")) if f.endswith(".mp4"))
    pending_line = next((l for l in reversed(log_lines) if "Pending Instagram" in l), "")
    problems = 0
    for f in vids:
        stem = f[:-4]
        if any(s in stem for s in SKIP):
            continue
        if f in queue:
            continue
        # slug without -partK, as stories.py / log entries often name it
        slug = re.sub(r"-part\d+$", "", stem)
        hits = [l for l in log_lines if stem in l or slug in l]
        posted = [l for l in hits if re.search(r"Instagram (Reel|\| REEL)|POSTED Reel|posted on the user", l)]
        if f in pending_line:
            print(f"ok      {f}: pending Instagram (backlog)")
            continue
        if posted:
            ids = set()
            for l in posted:
                m = re.search(r"YouTube[^.;]*?([A-Za-z0-9_-]{11})", l)
                if m:
                    ids.add(m.group(1))
            note = f"YouTube {', '.join(sorted(ids))}" if ids else "no YouTube id in log"
            if yt_ids and ids and not (ids & yt_ids):
                note += " (NOT on the channel)"
            print(f"MISSING {f}: posted to Instagram but no youtube_queue.md row ({note})")
            problems += 1
        elif not hits:
            print(f"UNTRACK {f}: not in queue or log (render never logged?)")
            problems += 1
        else:
            print(f"note    {f}: in log but not posted/pending: {hits[-1][:90]}")
    if "--due" in argv:
        due(log_lines)
    quota_hold(queue)
    print("queuesync:", "OK" if not problems else f"{problems} item(s) need a youtube_queue.md row or a log line")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
