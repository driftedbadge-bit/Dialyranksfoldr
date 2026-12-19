#!/usr/bin/env python3
"""slot.py - is this run a posting run?

Reads workshop/log.md, finds the last Instagram REEL and STORY lines
("- YYYY-MM-DD HH:MM UTC | Instagram | REEL | ..."), and prints:
  minutes since the last Reel, whether a Reel is DUE (170+ min),
  and whether a Story is due (first run after 08:00 / 18:00 HST = 18:00 / 04:00 UTC).
Usage: python3 engine/slot.py [log.md]
"""
import re, sys, datetime as dt

LINE = re.compile(r"^- (\d{4}-\d{2}-\d{2} \d{2}:\d{2}) UTC \| Instagram \| (REEL|STORY) \|")
GAP_MIN = 170
STORY_UTC_HOURS = (4, 18)  # 18:00 HST and 08:00 HST


def last_posts(path):
    last = {}
    for ln in open(path, encoding="utf-8"):
        m = LINE.match(ln)
        if m:
            t = dt.datetime.strptime(m.group(1), "%Y-%m-%d %H:%M").replace(tzinfo=dt.timezone.utc)
            k = m.group(2)
            if k not in last or t > last[k]:
                last[k] = t
    return last


def story_window_start(now):
    """Most recent Story window start at or before now."""
    cands = []
    for d in (0, 1):
        day = (now - dt.timedelta(days=d)).date()
        for h in STORY_UTC_HOURS:
            t = dt.datetime(day.year, day.month, day.day, h, tzinfo=dt.timezone.utc)
            if t <= now:
                cands.append(t)
    return max(cands)


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "log.md"
    now = dt.datetime.now(dt.timezone.utc)
    last = last_posts(path)
    reel = last.get("REEL")
    if reel is None:
        print("REEL: no Instagram REEL line found -> DUE")
    else:
        mins = (now - reel).total_seconds() / 60
        due = mins >= GAP_MIN
        nxt = reel + dt.timedelta(minutes=GAP_MIN)
        print(f"REEL: last {reel:%Y-%m-%d %H:%M} UTC, {mins:.0f} min ago -> "
              f"{'DUE' if due else 'not due (next after ' + nxt.strftime('%H:%M') + ' UTC)'}")
    win = story_window_start(now)
    st = last.get("STORY")
    sdue = st is None or st < win
    print(f"STORY: window opened {win:%Y-%m-%d %H:%M} UTC; last Story "
          f"{st:%Y-%m-%d %H:%M} UTC" if st else "STORY: none logged", end="")
    print(f" -> {'DUE' if sdue else 'done for this window'}")


if __name__ == "__main__":
    main()
