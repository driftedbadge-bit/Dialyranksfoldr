#!/usr/bin/env python3
"""slot.py - is this run a posting run?

Reads workshop/log.md, finds the last Instagram REEL and STORY lines
("- YYYY-MM-DD HH:MM UTC | Instagram | REEL | ..."), and prints:
  minutes since the last Reel, whether a Reel is DUE (170+ min),
  and whether a Story is due (first run after 08:00 / 18:00 HST = 18:00 / 04:00 UTC).
Also prints the BACKLOG: the videos named on the newest "Pending Instagram"
log line, whether each file exists (videos/ at the repo root), whether its
caption exists (captions/<NN-name-partK>.txt), and HELD/SHELVED marks, so the
posting run picks the oldest ready story and never a SHELVED one.
Usage: python3 engine/slot.py [log.md]
"""
import re, sys, datetime as dt

LINE = re.compile(r"^- (\d{4}-\d{2}-\d{2} \d{2}:\d{2}) UTC \| Instagram \| (REEL|STORY)\b[^|]*\|")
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


VID = re.compile(r"videos/([\w.-]+?\.mp4)(?=(.{0,40}))")


def backlog(path):
    import os
    pend = None
    for ln in open(path, encoding="utf-8"):
        if "Pending Instagram" in ln:
            pend = ln
    if pend is None:
        print("BACKLOG: no 'Pending Instagram' line")
        return
    posted = set()
    for ln in open(path, encoding="utf-8"):
        if "| Instagram | REEL |" in ln:
            posted.update(m.group(1) for m in VID.finditer(ln))
    base = os.path.dirname(os.path.abspath(path))
    root = os.path.dirname(base)
    seen = []
    for m in VID.finditer(pend):
        name, after = m.group(1), m.group(2)
        if name in seen:
            continue
        seen.append(name)
        if name in posted:
            print(f"BACKLOG -: {name}: already POSTED to Instagram (log REEL line) - skip")
            continue
        f = os.path.join(root, "videos", name)
        cap = os.path.join(base, "captions", name[:-4] + ".txt")
        flags = []
        flags.append("file ok %.1f MB" % (os.path.getsize(f) / 1e6) if os.path.exists(f) else "FILE MISSING")
        flags.append("caption ok" if os.path.exists(cap) else "NO CAPTION")
        if "HELD" in after:
            flags.append(hold_window(after))
        if "SHELVED" in after or name.startswith("23-most-searched"):
            flags.append("SHELVED - never post")
        print(f"BACKLOG {len(seen)}: {name}: " + ", ".join(flags))
    ready = [n for n in seen if n not in posted]
    locked = sum(1 for n in ready if DATE_LOCK.search(pend.split(n, 1)[1][:70].split("videos/")[0]))
    und = len(ready) - locked
    print(f"BACKLOG: {len(ready)} rendered ({und} undated, {locked} date-locked; cap 2 undated) -> "
          f"{'improve, do not render new' if und >= 2 else 'room to render one (see SLOT EMPTY lines)'}")



def hold_window(after, today=None):
    """'HELD for Dec 20-21' -> HELD + whether the window is open today (UTC and Hawaii date)."""
    import re, datetime as dt
    m = re.search(r"HELD for (?:Dec|December) (\d+)(?:\s*-\s*(\d+))?", after[:120])
    if not m:
        return "HELD"
    a = int(m.group(1)); b = int(m.group(2) or a)
    now = today or dt.datetime.now(dt.timezone.utc).replace(tzinfo=None)
    days = {now.day, (now - dt.timedelta(hours=10)).day} if now.month == 12 else set()
    if any(a <= d <= b for d in days):
        return f"HELD Dec {a}-{b}: WINDOW OPEN TODAY -> post at the next Reel slot"
    if now.month == 12 and min(days) > b:
        return f"HELD Dec {a}-{b}: WINDOW PASSED -> re-plan (shelve or re-date)"
    return f"HELD Dec {a}-{b}: not yet"

def ytqueue(logpath, qpath="youtube_queue.md"):
    """YOUTUBE: queue rows still to upload (file exists, not HELD/SHELVED/skipped/uploaded)
    and Instagram REEL log lines whose video is missing from the queue."""
    import os
    base = os.path.dirname(os.path.abspath(logpath))
    qpath = os.path.join(base, qpath)
    if not os.path.exists(qpath):
        print("YOUTUBE: no youtube_queue.md")
        return
    q = open(qpath, encoding="utf-8").read()
    todo = []
    for ln in q.splitlines():
        if not ln.startswith("|") or "videos/" not in ln:
            continue
        status = ln.rstrip("| ").rsplit("|", 1)[-1].lower()
        if any(k in status for k in ("uploaded", "held", "shelved", "skipped", "private on purpose", "ig only")):
            continue
        for m in VID.finditer(ln):
            f = os.path.join(os.path.dirname(base), "videos", m.group(1))
            todo.append((m.group(1), os.path.exists(f)))
    queued = set(m.group(1) for m in VID.finditer(q))
    missing = []
    for ln in open(logpath, encoding="utf-8"):
        if "| Instagram | REEL |" in ln:
            for m in VID.finditer(ln):
                n = m.group(1)
                if n not in queued and n not in missing and not n.startswith("23-most-searched"):
                    missing.append(n)
    for n, ok in todo:
        print(f"YOUTUBE TODO: {n}" + ("" if ok else " (FILE MISSING)"))
    for n in missing:
        print(f"YOUTUBE MISSING FROM QUEUE: {n} (posted on Instagram, add a queue row)")
    if not todo and not missing:
        print("YOUTUBE: queue clear, nothing to upload")


DATE_LOCK = re.compile(r"(?:HELD for |on/after [^,;)]*?|first slot [^,;)]*?)?(?:Dec|December) (\d{1,2})\b")


def slots(path, hours=24, gap_h=3):
    """SLOTS: project the Reel slots of the next `hours` (last Reel + 3 h steps, never
    earlier than now), give each backlog video a slot (date-locked ones go to the first
    slot on their UTC day, the rest fill the earliest free slots in order) and print
    EMPTY slots, so a run sees which slot needs a new Reel and when it must be rendered."""
    import os
    last = last_posts(path).get("REEL")
    now = dt.datetime.now(dt.timezone.utc)
    if last is None:
        return
    t = last + dt.timedelta(hours=gap_h)
    if t < now:
        t = now
    slist = []
    while t <= now + dt.timedelta(hours=hours):
        slist.append(t)
        t += dt.timedelta(hours=gap_h)
    pend = None
    for ln in open(path, encoding="utf-8"):
        if "Pending Instagram" in ln:
            pend = ln
    posted = set()
    for ln in open(path, encoding="utf-8"):
        if "| Instagram | REEL |" in ln:
            posted.update(m.group(1) for m in VID.finditer(ln))
    items, seen = [], set()
    for m in VID.finditer(pend or ""):
        n = m.group(1)
        if n in seen or n in posted or n.startswith("23-most-searched"):
            continue
        seen.add(n)
        after = (pend[m.end():m.end() + 70]).split("videos/")[0]
        d = DATE_LOCK.search(after)
        # 2026-12-24 03:29: "Dec 24 23:31 slot" pins a Reel to a TIME, not just a day (Back Row = a Christmas Eve
        # candlelight service, so it should land in the US evening, not at 07:31 HST). Day-only locks work as before.
        hm = re.search(r"(?:Dec|December) (\d{1,2}) (\d{1,2}):(\d\d) slot", after)
        at = dt.datetime(now.year, 12, int(hm.group(1)), int(hm.group(2)), int(hm.group(3)), tzinfo=dt.timezone.utc) if hm else None
        items.append((n, int(d.group(1)) if d else None, at))
    plan = {}
    for n, day, at in sorted(items, key=lambda it: it[2] is None):
        if at is not None:
            for s_ in slist:
                if s_ >= at - dt.timedelta(minutes=10) and s_ not in plan:
                    plan[s_] = n + f" (pinned {at:%b %d %H:%M})"
                    break
    for n, day, at in items:
        if day is not None and at is None:
            for s_ in slist:
                if s_.day >= day and s_ not in plan:
                    plan[s_] = n + f" (Dec {day})"
                    break
    for n, day, at in items:
        if day is None and at is None:
            for s_ in slist:
                if s_ not in plan:
                    plan[s_] = n
                    break
    undated = sum(1 for _, d, a in items if d is None and a is None)
    for s_ in slist:
        print(f"SLOT {s_:%b %d %H:%M} UTC: " + plan.get(s_, "EMPTY -> needs a new Reel"))
    print(f"SLOTS: {undated} undated + {len(items) - undated} date-locked in backlog")


if __name__ == "__main__":
    main()
    slots(sys.argv[1] if len(sys.argv) > 1 else "log.md")
    backlog(sys.argv[1] if len(sys.argv) > 1 else "log.md")
    ytqueue(sys.argv[1] if len(sys.argv) > 1 else "log.md")
