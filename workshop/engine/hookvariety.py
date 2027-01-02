"""Hook-formula variety check (2026-12-16 21:30 UTC run).

Why: the last six Part 1s all opened "Don't X. <Parent>'s asleep, but Y." Two of the last three (Window Heart, Door
Seventeen) started far below our usual first hours on Instagram. One formula repeated back to back is also the kind of
"template-made" sameness YouTube and Instagram demote. This tool shows the formula streak across STORIES (in post order)
and scores a candidate hook against it.

Usage:
  python3 engine/hookvariety.py                       # streak report for the last 10 stories
  python3 engine/hookvariety.py "Only Dad sets the sunrise timer. It's ringing at four."
Exit code 2 when the candidate would make a run of 3+ Part 1s with the same formula.
"""
import re
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

FORMULAS = [
    ("dont-asleep-but", re.compile(r"^don'?t .+?\. .+?(?:'s| is) asleep(?: [^,.]{1,24})?, but ", re.I)),
    ("dont-away", re.compile(r"^don'?t .+?\. .+?(?:'s| is) (?:way |still |all the way )?(?:at work|away|outside|out front|out back|up front|at the front|across the \w+|upstairs|downstairs|next door|in the car|in the next lane|in the next car|not back|on a plane|in the water|under the ice|inside|in the (?:gift |coffee |corner )?(?:shop|store)|at the counter|in the kitchen|in the garage|(?:up |on the \w+ |in the \w+ )?ahead)", re.I)),
    # 2026-12-29 06:29: "+ up front / at the front / across the <place>" and an optional "way/still" (a skater chain's leader,
    # a parent across the rink/lot was falling through to dont-other).
    # 2027-01-02 16:29: + inside / in the (gift) shop / store / at the counter / in the kitchen / garage: Pump Four
    # ("Don't look up. Dad's inside, but ...") was logged dont-away but classified dont-other, skewing HOLD CHECK + streaks.
    ("dont-other", re.compile(r"^don'?t ", re.I)),
    # 2026-12-17 08:30: was a fixed verb list, so "Only Dad hangs..." / "Only you and Mom keep..." fell through to
    # "other" and the streak check undercounted only-knows. Any "Only <who> <verb>" opener counts now.
    ("only-knows", re.compile(r"^only (?:your |you and )?(?:\w+ )?(?:mom|dad|grandma|grandpa|sister|brother|\w+) \w+s?\b", re.I)),
    ("you-voted", re.compile(r"^you (?:voted|ran|hid)", re.I)),
    ("timestamp", re.compile(r"^\d{1,2}(?::\d\d)? ?(?:am|pm)", re.I)),
    ("is-but-away", re.compile(r"\.\.\. but (?:she|he)'s|but (?:she|he)'s on a", re.I)),
]


def formula(hook):
    h = (hook or "").strip()
    for name, rx in FORMULAS:
        if rx.search(h):
            return name
    return "other"


WHO = re.compile(r"\b(mom|dad|grandma|grandpa|sister|brother|jay|max)\b", re.I)


def who_of(text):
    m = WHO.search(text or "")
    return m.group(1).lower() if m else "-"


def scene_of(st):
    from collections import Counter
    c = Counter(sh.get("scene") for sh in st.get("shots", []) if sh.get("scene"))
    return c.most_common(1)[0][0] if c else "-"


def hook_of(st):
    for sh in st.get("shots", []):
        if sh.get("hook"):
            return sh["hook"]
    return ""


def sentences(hook):
    """2026-12-18 00:40: number of spoken sentences (each '.', '?' or '!' = a full stop the narrator pauses on).
    Why: 3-sentence hooks (Paper Star 10.6 s, Flag's Up 10.3 s, Locked Up Tight 6.1 s avg watch) held worse than the
    2-sentence ones (Window Heart 16.8, Top Bunk 16.0, Music Box 15.7; 2-sentence mean ~13.7 s, n=9). Every full stop
    is a pause inside the first 2 s, the exact window where viewers swipe. '3:12 AM.' counts as a sentence."""
    h = re.sub(r"\.\.\.", ",", (hook or "").strip())
    return max(1, len([x for x in re.split(r"[.?!]+", h) if x.strip()]))


def holds(path=os.path.join(os.path.dirname(__file__), "..", "holds.csv")):
    """2026-12-17: mean Instagram average watch (s) per hook formula, from holds.csv (update it with each stats pull).
    Steers the next hook toward the formula that HOLDS, not just away from repeats."""
    import csv
    import stories
    if not os.path.exists(path):
        return {}
    # 2026-12-29 19:29: holds.csv sat untouched from 12-24 to 12-29 (16 posted Reels missing), so the HOLD CHECK ran on old
    # numbers. Warn when the newest as_of is 2+ days old so a run refreshes it from the stats pull it already does.
    try:
        import datetime
        last = max(r["as_of"] for r in csv.DictReader(open(path)) if r.get("as_of"))
        age = (datetime.date.today() - datetime.date.fromisoformat(last)).days
        if age >= 2:
            print(f"STALE holds.csv: newest as_of {last} ({age} days) - append the recent Reels' IG avg watch before trusting HOLD CHECK")
    except Exception:
        pass
    hooks = {(st.get("slug"), int(st.get("part", 1))): hook_of(st) for st in stories.STORIES}
    agg = {}
    for r in csv.DictReader(open(path)):
        h = hooks.get((r["slug"], int(r["part"])))
        if not h:
            continue
        w = float(r["ig_avg_watch_s"])
        d = reel_len(r["slug"], int(r["part"]))
        agg.setdefault(formula(h), []).append((w, 100.0 * w / d if d else None))
        agg.setdefault(f"{sentences(h)}-sentence", []).append((w, 100.0 * w / d if d else None))
    if agg:
        # 2026-12-17 09:30: rank by average watch as % of Reel length (seconds alone favour longer Reels)
        print("\nIG average watch by formula / hook sentence count (holds.csv; % = avg watch / Reel length):")
        def pct(v):
            ps = [p for _, p in v if p]
            return sum(ps) / len(ps) if ps else 0.0
        for f, v in sorted(agg.items(), key=lambda kv: -pct(kv[1])):
            print(f"  {f:16s} {sum(w for w, _ in v)/len(v):5.1f} s  {pct(v):5.1f} %  (n={len(v)})")
    return agg


def reel_len(slug, part):
    """Duration (s) of videos/<slug>-part<N>.mp4 via ffprobe, or None."""
    import subprocess
    f = os.path.join(os.path.dirname(__file__), "..", "..", "videos", f"{slug}-part{part}.mp4")
    if not os.path.exists(f):
        return None
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f],
                             capture_output=True, text=True, timeout=20).stdout.strip()
        return float(out) if out else None
    except Exception:
        return None


def _pct(v):
    ps = [p for _, p in v if p]
    return sum(ps) / len(ps) if ps else 0.0


def hold_check(full, agg, min_n=3, gap=5.0):
    """2026-12-18 14:40: flag PREPPED / not-yet-posted Reels whose hook formula holds clearly worse than the best
    proven formula (n >= min_n; the catch-all 'other' is not a formula, so it is never 'best'). 'Not yet posted' = its videos/<slug>-partN.mp4 is not in youtube_queue.md.
    Why: One More Log was prepped with 'only-knows' (29.8 % avg watch, n=4) while 'dont-asleep-but' holds 36.3 %
    (n=5); the table was printed but nothing pointed at the upcoming Reel, so the weaker hook could ship unnoticed."""
    q = os.path.join(os.path.dirname(__file__), "..", "youtube_queue.md")
    posted = open(q).read() if os.path.exists(q) else ""
    proven = {f: _pct(v) for f, v in (agg or {}).items() if len(v) >= min_n and not f.endswith("-sentence") and f != "other"}
    if not proven:
        return []
    best_f = max(proven, key=proven.get)
    flags = []
    print(f"\nHOLD CHECK (upcoming Reels vs best proven formula '{best_f}' {proven[best_f]:.1f} %):")
    # 2026-12-24 01:29: was full[-10:] (file order), so Reels written earlier but posted later (#63 Last Line, #64 Spider
    # Fingers sat above #65-74 in stories.py) were never checked and #63 nearly shipped with the weak only-knows hook.
    # Now: every story whose rendered file exists in videos/ and is not in youtube_queue.md, plus the recent tail (prepped).
    vids = os.path.join(os.path.dirname(__file__), "..", "..", "videos")
    tail = set(id(r) for r in full[-10:])
    lp = os.path.join(os.path.dirname(__file__), "..", "log.md")
    shelved = [ln for ln in open(lp)] if os.path.exists(lp) else []
    for row in full:
        slug, part, hook = row[0], row[1], row[2]
        rel = f"videos/{slug}-part{part}.mp4"
        if rel in posted:
            continue
        if id(row) not in tail and not os.path.exists(os.path.join(vids, f"{slug}-part{part}.mp4")):
            continue
        num = slug.split("-")[0]
        # 2026-12-24 03:29: was "SHELVED anywhere on a line that mentions #NN", so the 01:29 ENGINE note describing this very
        # check ("skips SHELVED ones ... Current flags: #73 ... #74") hid #64, #73 and #74 from the HOLD CHECK. Now SHELVED
        # has to follow the Reel's own number/slug (no other #NN in between) and ENGINE notes never count.
        shelf_rx = re.compile(rf"(?:#{num}\b|Reel {num}\b|{re.escape(slug)}-part)[^#]{{0,160}}?SHELVED")
        if any(not ln.lstrip("- ").startswith("ENGINE") and shelf_rx.search(ln) for ln in shelved):
            continue
        f = formula(hook)
        mine = proven.get(f)
        if mine is None:
            verdict = "untested formula (n<%d) - fine as a test" % min_n
        elif proven[best_f] - mine >= gap and any(re.search(rf"HOLD REVIEWED #{num}\b", ln) for ln in shelved):
            # 2026-12-24 03:29: a run already looked for a better hook and found none that is TRUE to the story (e.g. #74 Back
            # Row: Mom is beside you singing, so "Mom's asleep/away" would be clickbait). Log "HOLD REVIEWED #NN" to stop the nag.
            verdict = f"reviewed, kept ({mine:.1f} %; no truthful '{best_f}' alternate)"
        elif proven[best_f] - mine >= gap:
            verdict = f"WEAK HOLD {mine:.1f} % (-{proven[best_f]-mine:.1f}) - try a '{best_f}' alternate if it scores 75+"
            flags.append(slug)
        else:
            verdict = f"ok {mine:.1f} %"
        print(f"  P{part} {slug:28s} {f:16s} {verdict}")
    return flags


def main(argv):
    import stories
    full = [(st.get("slug", "?"), st.get("part", 1), hook_of(st), scene_of(st), who_of(hook_of(st) + " " + " ".join(sh.get("say", "") for sh in st.get("shots", [])[:2])))
            for st in stories.STORIES if st.get("style") != "facts"]
    full = [r for r in full if r[2]]
    rows = [r[:3] for r in full]
    print("last 10 stories (post order):")
    for slug, part, hook, scene, who in full[-10:]:
        print(f"  {formula(hook):16s} P{part}  {slug:28s} {scene:12s} {who:8s} {hook}")
    # 2026-12-17: the trusted person + location should rotate too (top 3 = Dad, Dad, Mom at tree / door / kitchen phone)
    p1w = [w for _, part, _, _, w in full if part == 1]
    if len(p1w) >= 3 and len(set(p1w[-3:])) == 1:
        print(f"WARNING: last 3 Part 1s all centre on '{p1w[-1]}' - pick another family member next")
    p1 = [formula(h) for _, part, h in rows if part == 1]
    streak_f, streak = (p1[-1], 0) if p1 else ("", 0)
    for f in reversed(p1):
        if f != streak_f:
            break
        streak += 1
    print(f"\nPart 1 streak: {streak} in a row with '{streak_f}'")
    agg = holds()
    hold_check(full, agg)
    if len(argv) > 1:
        cand = argv[1]
        f = formula(cand)
        run = streak + 1 if f == streak_f else 1
        verdict = "REPEAT (pick another formula)" if run >= 3 else "OK"
        print(f"candidate: {f} -> run of {run}: {verdict}")
        n = sentences(cand)
        if n >= 3:
            print(f"SENTENCES: {n} full stops in the hook - merge to 2 (e.g. 'At 3:12, ...' instead of '3:12 AM. ...')")
        return 2 if run >= 3 or n >= 3 else 0
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
