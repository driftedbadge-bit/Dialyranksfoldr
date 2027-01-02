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

# 2027-01-02 18:29: also accept "~17:33" and "17:3x" (approximate minutes). Before this, the Pump Four line
# "17:3x UTC" was skipped and slot.py said the last Reel was 14:31 (243 min ago -> DUE) 1 h after a post.
# An "x" minute digit counts as 9 (the latest possible time), so the 170-min gap is never under-counted.
LINE = re.compile(r"^- (\d{4}-\d{2}-\d{2}) ~?(\d{2}):(\d)([\dx]) UTC \| Instagram \| (REEL|STORY)\b[^|]*\|")
MONTHS = {"jan": 1, "january": 1, "feb": 2, "february": 2, "dec": 12, "december": 12, "nov": 11, "november": 11}
MON_RE = "(Dec|December|Jan|January|Feb|February|Nov|November)"


def lock_date(mon, day, now=None):
    """(month name, day) -> a date near now (a January date seen in December is next year)."""
    now = now or dt.datetime.now(dt.timezone.utc)
    m = MONTHS[mon.lower()]
    y = now.year + (1 if m < now.month - 6 else -1 if m > now.month + 6 else 0)
    return dt.date(y, m, int(day))
GAP_MIN = 170
STORY_UTC_HOURS = (4, 18)  # 18:00 HST and 08:00 HST


def last_posts(path):
    last = {}
    for ln in open(path, encoding="utf-8"):
        m = LINE.match(ln)
        if m:
            hm = f"{m.group(2)}:{m.group(3)}{m.group(4).replace('x', '9')}"
            t = dt.datetime.strptime(m.group(1) + " " + hm, "%Y-%m-%d %H:%M").replace(tzinfo=dt.timezone.utc)
            k = m.group(5)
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
        if "HELD" in after or "HOLD" in after:
            flags.append(hold_window(after))
        if COND.search(after):
            flags.append("CONDITIONAL (only if the P1 earns it) - not a slot Reel")
        if "SHELVED" in after or name.startswith("23-most-searched"):
            flags.append("SHELVED - never post")
        print(f"BACKLOG {len(seen)}: {name}: " + ", ".join(flags))
    ready = [n for n in seen if n not in posted]
    tails = {n: pend.split(n, 1)[1][:90].split("videos/")[0] for n in ready}
    cond = sum(1 for n in ready if COND.search(tails[n]))
    locked = sum(1 for n in ready if not COND.search(tails[n]) and DATE_LOCK.search(tails[n]))
    und = len(ready) - locked - cond
    print(f"BACKLOG: {len(ready)} rendered ({und} undated, {locked} date-locked, {cond} conditional; cap 2 undated) -> "
          f"{'improve, do not render new' if und >= 2 else 'room to render one (see SLOT EMPTY lines)'}")



def hold_window(after, today=None):
    """'HELD for Dec 20-21' / 'HOLD for Jan 5' -> HELD + whether the window is open today (UTC or Hawaii date)."""
    m = re.search(r"HOLD for " + MON_RE + r" (\d+)(?:\s*-\s*(\d+))?", after[:120].replace("HELD", "HOLD"))
    if not m:
        return "HELD"
    now = today or dt.datetime.now(dt.timezone.utc)
    a = lock_date(m.group(1), m.group(2), now)
    b = lock_date(m.group(1), m.group(3) or m.group(2), now)
    days = {now.date(), (now - dt.timedelta(hours=10)).date()}
    tag = f"HELD {a:%b %d}-{b:%d}"
    if any(a <= d <= b for d in days):
        return tag + ": WINDOW OPEN TODAY -> post at the next Reel slot"
    if min(days) > b:
        return tag + ": WINDOW PASSED -> re-plan (shelve or re-date)"
    return tag + ": not yet"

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


DATE_LOCK = re.compile(r"(?:HELD for |HOLD for |on/after [^,;)]*?|first slot [^,;)]*?)?" + MON_RE + r" (\d{1,2})\b")
# "only if P1 >= ~244 / votes" = a Part 2 waiting on its Part 1: never given a slot, never counted as ready.
COND = re.compile(r"\bonly if\b", re.I)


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
        after = (pend[m.end():m.end() + 90]).split("videos/")[0]
        if COND.search(after):
            print(f"SLOT -: {n} CONDITIONAL (waits for its Part 1 to earn it)")
            continue
        d = DATE_LOCK.search(after)
        # 2026-12-24 03:29: "Dec 24 23:31 slot" pins a Reel to a TIME, not just a day (Back Row = a Christmas Eve
        # candlelight service, so it should land in the US evening, not at 07:31 HST). Day-only locks work as before.
        hm = re.search(MON_RE + r" (\d{1,2}) (\d{1,2}):(\d\d) slot", after)
        if hm:
            ld = lock_date(hm.group(1), hm.group(2), now)
            at = dt.datetime(ld.year, ld.month, ld.day, int(hm.group(3)), int(hm.group(4)), tzinfo=dt.timezone.utc)
        else:
            at = None
        items.append((n, lock_date(d.group(1), d.group(2), now) if d else None, at))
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
                if s_.date() >= day and s_ not in plan:
                    plan[s_] = n + f" ({day:%b %d})"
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
