#!/usr/bin/env python3
"""pace.py - is a young Reel starting slow or fast, compared with earlier Reels at the SAME age?

board.py compares Reels only after 24 h. A first-hours read ("22 views at 1 h") means nothing
without the same number for earlier Reels at that age, and Instagram only ever gives today's total.
So every run appends a snapshot (pull time, media_id, age in hours, views, avg watch) of every Reel
under 48 h to workshop/pace.csv, and prints each young Reel's views against the median of earlier
Reels' snapshots in the same age bucket (1 h buckets up to 6 h, then 6 h buckets). The history fills
in run by run; until a bucket has 3+ other Reels it says "building".

Usage: python3 engine/pace.py ig.json [--no-write] [--two-x N]   (N = board.py's 2x line; FAST young Reels
       print a 24 h PROJECTION and whether it crosses N)
       python3 engine/pace.py --backfill [--no-write]   (one-off: early-hours reads written in log.md,
       e.g. "Last Chair 55 v / 11.0 s / 34% at 2 h", become pace.csv rows marked pulled_utc=log:<run>)
Stale cache (2026-12-24 10:29): Windsor's Instagram cache can sit unchanged for 2+ hours (no refresh on our
plan), so the same view count would be filed again at an older age and drag that bucket's median down.
A snapshot whose views equal the same Reel's previous snapshot taken 0.75 h+ earlier prints STALE, is not
written, and such rows already in pace.csv are left out of the bucket medians.
Young Reels print with their title (from youtube_queue.md) instead of a bare media id.
ig.json = Windsor Instagram rows with media_id, timestamp, media_views, media_reel_avg_watch_time.
"""
import signal; signal.signal(signal.SIGPIPE, signal.SIG_DFL)
import csv, json, os, re, statistics, sys
from datetime import datetime, timezone

WS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV = os.path.join(WS, "pace.csv")
FIELDS = ["pulled_utc", "media_id", "age_h", "views", "avg_s"]


def bucket(age):
    if age < 6:
        return f"{int(age)}-{int(age) + 1}h"
    b = int(age // 6) * 6
    return f"{b}-{b + 6}h"


def ts(s):
    return datetime.strptime(s.replace("+0000", "+00:00"), "%Y-%m-%dT%H:%M:%S%z")


def titles():
    out = {}
    try:
        for line in open(os.path.join(WS, "youtube_queue.md")):
            m = re.search(r"media (\d{15,})", line)
            cells = [c.strip() for c in line.split("|")]
            if m and len(cells) > 2:
                out[m.group(1)] = re.sub(r"\s*\(.*", "", cells[2])
    except OSError:
        pass
    return out


def backfill():
    """Early-hours reads already written in log.md -> pace.csv rows (skips ones already there)."""
    t = titles()
    by_name = {}
    for mid, title in t.items():
        name = re.sub(r"\s+Part\s+\d+.*", "", title).strip().lower()
        if "part 1" in title.lower() or name not in by_name:
            by_name[name] = mid
    have = set()
    if os.path.exists(CSV):
        have = {(h["media_id"], round(float(h["age_h"]))) for h in csv.DictReader(open(CSV))}
    run, out = "?", []
    pat = re.compile(r"([A-Z][A-Za-z' ]{2,25}?)(?:'s)? (?:had )?(\d[\d,]*) (?:v|views)\b"
                     r"(?: / ([\d.]+) s)?[^.;()]{0,30}? at (\d+) ?h\b")
    for line in open(os.path.join(WS, "log.md")):
        r = re.match(r"- (2026-\d\d-\d\d) ~?(\d\d:\d\d) UTC run", line)
        if r:
            run = r.group(1) + "T" + r.group(2)
        for m in pat.finditer(line):
            name = m.group(1).strip().lower()
            mid = next((v for k, v in by_name.items() if name.endswith(k) or k == name), None)
            if not mid:
                continue
            age = int(m.group(4))
            if (mid, age) in have:
                continue
            have.add((mid, age))
            out.append({"pulled_utc": "log:" + run, "media_id": mid, "age_h": age,
                        "views": int(m.group(2).replace(",", "")), "avg_s": float(m.group(3) or 0)})
    for o in out:
        print("backfill", t.get(o["media_id"], o["media_id"]), o["age_h"], "h", o["views"], "v")
    return out


def drop_stale(hist):
    """Leave out rows that repeat the same Reel's previous (non-log) view count 0.75 h+ later, and rows
    with FEWER views than an earlier row of the same Reel (Windsor served an older cache copy)."""
    out, last, peak = [], {}, {}
    for h in hist:
        p = last.get(h["media_id"])
        if (p and not h["pulled_utc"].startswith("log:") and int(p["views"]) == int(h["views"])
                and float(h["age_h"]) - float(p["age_h"]) >= 0.75):
            continue
        if not h["pulled_utc"].startswith("log:") and int(h["views"]) < peak.get(h["media_id"], 0):
            continue
        if not h["pulled_utc"].startswith("log:"):
            peak[h["media_id"]] = max(peak.get(h["media_id"], 0), int(h["views"]))
        if not h["pulled_utc"].startswith("log:"):
            last[h["media_id"]] = h
        out.append(h)
    return out


TWO_X = None


def projection(hist, s):
    """Median growth of earlier Reels from their first snapshot in s's age bucket to their best 20-48 h
    snapshot, applied to s's views now. Returns (projected views, multiplier, n) or None (< 3 Reels)."""
    first, late = {}, {}
    for h in hist:
        if h["media_id"] == s["media_id"] or int(h["views"]) <= 0:
            continue
        a = float(h["age_h"])
        if bucket(a) == bucket(s["age_h"]):
            first.setdefault(h["media_id"], int(h["views"]))
        if 20 <= a <= 48:
            late[h["media_id"]] = max(late.get(h["media_id"], 0), int(h["views"]))
    mults = [late[m] / first[m] for m in first if m in late and first[m] > 0]
    if len(mults) < 3:
        return None
    mult = statistics.median(mults)
    lo = sorted(mults)[len(mults) // 4]  # low quartile: fast starters often stall (Car Wash x2.39 at 2 h -> 369 v)
    return s["views"] * mult, mult, len(mults), s["views"] * lo


def main():
    global TWO_X
    if "--two-x" in sys.argv:
        i = sys.argv.index("--two-x")
        TWO_X = int(sys.argv[i + 1])
        del sys.argv[i:i + 2]
    if "--backfill" in sys.argv:
        snaps = backfill()
        if "--no-write" not in sys.argv and snaps:
            with open(CSV, "a", newline="") as f:
                csv.DictWriter(f, fieldnames=FIELDS).writerows(snaps)
            print(f"pace.csv +{len(snaps)} backfilled rows")
        return
    names = titles()
    d = json.load(open(sys.argv[1]))
    rows = d["data"] if isinstance(d, dict) else d
    now = datetime.now(timezone.utc)
    snaps = []
    for r in rows:
        if not r.get("timestamp") or r.get("media_views") is None:
            continue
        age = (now - ts(r["timestamp"])).total_seconds() / 3600
        if 0 < age < 48:
            snaps.append({"pulled_utc": now.strftime("%Y-%m-%dT%H:%M"), "media_id": r["media_id"],
                          "age_h": round(age, 2), "views": int(r["media_views"]),
                          "avg_s": round((r.get("media_reel_avg_watch_time") or 0) / 1000, 1)})
    hist = []
    if os.path.exists(CSV):
        hist = list(csv.DictReader(open(CSV)))
    hist = drop_stale(hist)
    # 2026-12-28 01:29: rows this same run already filed (< 30 min ago) are not "earlier pulls"; comparing
    # against them turned every PLATEAU into STALE and printed a false "cache looks old" TIP on a re-run.
    rerun = {h["media_id"]: h for h in hist if not h["pulled_utc"].startswith("log:")
             and (now - ts(h["pulled_utc"] + ":00+00:00")).total_seconds() < 1800}
    hist = [h for h in hist if h["pulled_utc"].startswith("log:")
            or (now - ts(h["pulled_utc"] + ":00+00:00")).total_seconds() >= 1800]
    last = {}
    for h in hist:
        if not h["pulled_utc"].startswith("log:"):
            last[h["media_id"]] = h
    peak = {}
    for h in hist:
        if not h["pulled_utc"].startswith("log:"):
            peak[h["media_id"]] = max(peak.get(h["media_id"], 0), int(h["views"]))
    fresh, older, stale = [], 0, 0
    # 2026-12-28 05:29: any Reel reading HIGHER than its last filed snapshot proves the pull is fresh (it was
    # "< 12 h only"; at 05:29 the only young Reels were 0-3 h old, so 18-24 h Reels that grew didn't count and ten
    # flat 21-45 h Reels printed STALE + a "cache looks old" TIP next to cache_age 0.0 h).
    young_grew = any(last.get(s["media_id"]) and s["views"] > int(last[s["media_id"]]["views"])
                     for s in snaps)
    for s in sorted(snaps, key=lambda s: s["age_h"]):
        p = last.get(s["media_id"])
        # 2026-12-25 15:29: a brand-new Reel read at ~1 h with single-digit views (Head Count P2: 7 v / 1.6 s) was
        # fetched by Windsor minutes after posting, not at 1 h; filing it printed x0.05 SLOW and skews the 1-2 h bucket.
        if s["age_h"] < 3 and s["views"] < 25:
            print(f"{names.get(s['media_id'], s['media_id'])[:24]:24s}  {s['age_h']:5.1f} h  {s['views']:5d} v  "
                  "TOO FRESH (fetched minutes after posting, not at this age) - not filed")
            continue
        if s["views"] < peak.get(s["media_id"], 0):
            older += 1
            print(f"{names.get(s['media_id'], s['media_id'])[:24]:24s}  {s['age_h']:5.1f} h  {s['views']:5d} v  "
                  f"OLDER cache (an earlier pull already had {peak[s['media_id']]} v) - not filed")
            continue
        if p and int(p["views"]) == s["views"] and s["age_h"] - float(p["age_h"]) >= 0.75:
            # 2026-12-25 18:29: a force_refresh 14 d pull printed 9 STALE rows and the TIP, but every Reel under
            # 12 h had grown; the flat ones were 20 h+ Reels that simply stopped growing. If the young Reels in
            # this pull grew, a flat 20 h+ Reel is a PLATEAU (real), not an old cache copy, and does not trip the TIP.
            # 2026-12-28 06:29: the 20 h floor still printed 4 STALE + the TIP next to cache_age 0.0 h while Marco
            # (1 h) and Thirteen Lamps (4 h) had grown in the same pull: Hold Tight (7 h) had sat at 130 v since 2 h
            # and Dryer Six (10 h) at 135 v since 7 h. Night-time Reels stop at 6 h+, so a Reel 6 h+ old that has been
            # flat for 2 h+ in a pull where others grew is a PLATEAU too. Under 6 h (or flat < 2 h) stays STALE.
            if young_grew and (s["age_h"] >= 20 or (s["age_h"] >= 6 and s["age_h"] - float(p["age_h"]) >= 2)):
                print(f"{names.get(s['media_id'], s['media_id'])[:24]:24s}  {s['age_h']:5.1f} h  {s['views']:5d} v  "
                      f"PLATEAU (flat since {float(p['age_h']):.1f} h; young Reels grew, so the pull is fresh) - not filed")
                continue
            # 2026-12-28 09:29: three 7-19 h Reels flat for only ~1 h (overnight in Hawaii) still printed STALE and the
            # "cache looks old" TIP, while Marco (4 h) and Blink Back (1 h) grew in the same pull; the force_refresh
            # re-pull the TIP asked for came back identical (plan note). A 6 h+ Reel flat < 2 h in a pull where others
            # grew is SLOWING: not filed, re-checked next run, and it does not count toward the TIP.
            if young_grew and s["age_h"] >= 6:
                print(f"{names.get(s['media_id'], s['media_id'])[:24]:24s}  {s['age_h']:5.1f} h  {s['views']:5d} v  "
                      f"SLOWING (flat since {float(p['age_h']):.1f} h; others grew, re-check next run) - not filed")
                continue
            stale += 1
            print(f"{names.get(s['media_id'], s['media_id'])[:24]:24s}  {s['age_h']:5.1f} h  {s['views']:5d} v  "
                  f"STALE cache (same views as at {float(p['age_h']):.1f} h) - not filed")
            continue
        # 2026-12-28 01:29: running pace.py twice in one run (a --dry try, which it didn't know) filed every
        # young Reel twice at the same age. A snapshot within 0.5 h of that Reel's last filed one is a re-run:
        # still print the comparison, but don't file it again.
        if s["media_id"] not in rerun:
            fresh.append(s)
        else:
            dup_runs = globals().setdefault("_dups", [])
            dup_runs.append(s["media_id"])
        others = {}
        for h in hist:
            # 2026-12-26 09:29: 0-view snapshots are Windsor fetch lag (insights not in yet), not a real
            # pace; they made the 0-1 h median 0 and printed Still On? P6 (131 v at 1 h) as "x0.00 SLOW".
            if h["media_id"] != s["media_id"] and bucket(float(h["age_h"])) == bucket(s["age_h"]) \
                    and int(h["views"]) > 0:
                others.setdefault(h["media_id"], int(h["views"]))  # first snapshot per Reel per bucket
        if len(others) >= 3:
            med = statistics.median(others.values())
            ratio = s["views"] / med if med else 0
            tag = "FAST" if ratio >= 1.5 else "SLOW" if ratio <= 0.6 else "normal"
            # 2026-12-26 07:29: Car Wash P1 read x2.39 FAST at 2 h but only 8.9 s average watch. Reach without
            # hold means frame 1 / the hook sells and the body leaks; Instagram stops pushing within hours.
            # Compare the average watch with the same bucket's first snapshots and say so.
            avgs = {}
            for h in hist:
                if h["media_id"] != s["media_id"] and bucket(float(h["age_h"])) == bucket(s["age_h"]) \
                        and float(h.get("avg_s") or 0) > 0:
                    avgs.setdefault(h["media_id"], float(h["avg_s"]))
            if len(avgs) >= 3 and s["avg_s"] > 0:
                mavg = statistics.median(avgs.values())
                if s["avg_s"] <= 0.8 * mavg:
                    tag += f" LEAKY (avg {s['avg_s']:.1f} s vs {mavg:.1f} s: hook sells, body loses them; watch 3-8 s)"
                elif s["avg_s"] >= 1.3 * mavg:
                    tag += f" HOLDS (avg {s['avg_s']:.1f} s vs {mavg:.1f} s)"
            print(f"{names.get(s['media_id'], s['media_id'])[:24]:24s}  {s['age_h']:5.1f} h  {s['views']:5d} v  {s['avg_s']:4.1f} s  "
                  f"vs median {med:.0f} at {bucket(s['age_h'])} (n={len(others)})  x{ratio:.2f} {tag}")
            # 2026-12-28 07:29: a FAST young Reel is the earliest hint of a Part 2 (2x the median of the last
            # 10). Project its 24 h views from how much earlier Reels grew from this bucket to 20 h+, so the
            # next run knows whether to prep the Part 2 score now instead of waiting a day for board.py.
            if ratio >= 1.5 and s["age_h"] < 20:
                proj = projection(hist, s)
                if proj:
                    pv, mult, n, low = proj
                    two_x = TWO_X or 0
                    # backtest 2026-12-28 (7 Reels, 2-3 h -> 24 h): median projection missed by 0.3x-2.5x either
                    # way, so only the LOW quartile crossing means "prep now"; the median crossing means "maybe".
                    verdict = ("" if not two_x else
                               f" -> even the low case crosses 2x ({two_x}): PREP PART 2 SCORE NOW" if low >= two_x else
                               f" -> MAYBE: median crosses 2x ({two_x}), low case does not; prep the Part 2 premise only"
                               if pv >= two_x else f" -> {pv / two_x:.0%} of 2x ({two_x})")
                    print(f"{'':24s}  PROJECTION ~{pv:.0f} v at 24 h (low {low:.0f}; earlier Reels grew x{mult:.2f} from "
                          f"{bucket(s['age_h'])} to 20 h+, n={n}){verdict}")
        else:
            print(f"{names.get(s['media_id'], s['media_id'])[:24]:24s}  {s['age_h']:5.1f} h  {s['views']:5d} v  {s['avg_s']:4.1f} s  "
                  f"{bucket(s['age_h'])}: building (n={len(others)})")
    snaps = fresh
    ca = ((d.get("cache_age") or {}).get("instagram") if isinstance(d, dict) else None) or 0
    note = (d.get("note") or "") if isinstance(d, dict) else ""
    if "does not include data refresh" in note and snaps and not older and stale < 3:
        # 2026-12-26 04:29: the plan note came back, but the cache had just refreshed on its own
        # (cache_age empty, every young Reel grew, nothing OLDER): the numbers ARE the freshest. Use them.
        print(f"REFRESH REFUSED BUT FRESH: plan note, yet this cache is newer than pace.csv ({len(snaps)} new snapshots, "
              f"0 OLDER, {stale} STALE): log these numbers.")
    elif "does not include data refresh" in note:
        # 2026-12-26 03:29: force_refresh=true was sent but Windsor answered from cache with a plan note.
        # Re-pulling again is wasted time; the cache refreshes on its own every few hours.
        print(f"REFRESH REFUSED: this pull asked for force_refresh but Windsor served its cache ({ca/3600:.1f} h old, "
              "plan note). Don't re-pull this run; keep the last fresh numbers (pace.csv / board.py back-fill).")
    elif stale >= 3 or older or ca > 7200:
        # 2026-12-25 15:29: the plain last_3dT pull came back 3 h old (12 STALE rows), the same pull with
        # get_data force_refresh=true came back with an empty cache_age and newer views on every Reel.
        print(f"TIP: cache looks old (cache_age {ca/3600:.1f} h, {stale} STALE, {older} OLDER): re-pull last_3dT with "
              "force_refresh=true once and run pace.py / board.py on that file (if it answers with the plan note, "
              "keep these numbers: our plan refuses refresh). If refresh is refused, pull the SAME fields with "
              "date_preset last_2dT instead: it is a separate cache entry and came back fresh (empty cache_age, every "
              "young Reel grew) at the 2026-12-28 11:29 run when last_3dT was 4 h old. It covers the last ~48 h, "
              "which is every Reel pace.py still files.")
    if older:
        print(f"WARNING: {older} Reel(s) read LOWER than an earlier pull: this pull is an OLDER Windsor cache copy. "
              "Log the earlier (higher) numbers, not these.")
    if globals().get("_dups"):
        print(f"RE-RUN: {len(_dups)} Reel(s) already filed within 0.5 h - not filed again")
    if "--no-write" not in sys.argv and "--dry" not in sys.argv and snaps:
        new = not os.path.exists(CSV)
        with open(CSV, "a", newline="") as f:
            w = csv.DictWriter(f, fieldnames=FIELDS)
            if new:
                w.writeheader()
            w.writerows(snaps)
        print(f"pace.csv +{len(snaps)} snapshots")


if __name__ == "__main__":
    main()
