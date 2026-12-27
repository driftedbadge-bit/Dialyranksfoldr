import os
#!/usr/bin/env python3
"""Leaderboard with comparable numbers: HOLD % and REPLAY ratio.

Raw average-watch seconds can't compare a 33 s Reel with a 55 s one, and the loop
change (last shot = hook framing) should show up as rewatches. Instagram counts
every play in media_views but each person once in media_reach, so
views / reach > 1 means people watched again (loops, rewatches).

Usage:
  python3 engine/board.py ig.json [yt.json]
ig.json = the Windsor Instagram rows (list, or {"data": [...]}) with media_id, timestamp,
media_views, media_reach, media_reel_avg_watch_time (ms), media_like_count, media_shares.
yt.json (optional) = YouTube rows with video, video_view_count.
Extra args ending in .json after those two are FRESHER pulls (e.g. a last_3dT pull that is newer than
the 14-day cache): their rows replace same-media_id rows.
Reels under 24 h old are marked "young" and left out of the medians; the last lines print the
median views of the last 10 Reels (24 h+) and every Reel at 2x that = Part 2 due (WHAT'S WORKING rule).
Video files are found through youtube_queue.md ("media <id>" ... "videos/<file>") and
measured with ffprobe, so hold % uses the real length of what was posted.
"""
import signal; signal.signal(signal.SIGPIPE, signal.SIG_DFL)
import json, re, subprocess, sys, os, statistics

HERE = os.path.dirname(os.path.abspath(__file__))
WS = os.path.dirname(HERE)
REPO = os.path.dirname(WS)


def rows(path):
    d = json.load(open(path))
    return d["data"] if isinstance(d, dict) else d


def media_map():
    """media id -> (title, video path, youtube id) from youtube_queue.md."""
    out = {}
    for line in open(os.path.join(WS, "youtube_queue.md")):
        m = re.search(r"media (\d{15,})", line)
        f = re.search(r"\| (videos/[^ |]+\.mp4)", line)
        if not (m and f):
            continue
        cells = [c.strip() for c in line.split("|")]
        title = re.sub(r"\s*\(.*", "", cells[2]) if len(cells) > 2 else f.group(1)
        y = re.search(r"uploaded: ([A-Za-z0-9_-]{11})", line)
        out[m.group(1)] = (title, f.group(1), y.group(1) if y else None)
    return out


def length(path):
    p = os.path.join(REPO, path)
    if not os.path.exists(p):
        return None
    try:
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                            "-of", "csv=p=0", p], capture_output=True, text=True, timeout=30)
        return float(r.stdout.strip())
    except Exception:
        return None


def main():
    import datetime as _dt
    ig = rows(sys.argv[1])
    yt = {r.get("video"): r.get("video_view_count") for r in rows(sys.argv[2])} if len(sys.argv) > 2 else {}
    for extra in sys.argv[3:]:
        fresh = {r.get("media_id"): r for r in rows(extra)}
        ig = [dict(r, **fresh.pop(r.get("media_id"))) if r.get("media_id") in fresh else r for r in ig] + list(fresh.values())
    now = _dt.datetime.now(_dt.timezone.utc)
    # 2026-12-24 13:29: say how old the Instagram numbers are, so a cached pull is never read as "views stalled"
    try:
        ca = (json.load(open(sys.argv[1])).get("cache_age") or {}).get("instagram")
    except Exception:
        ca = None
    if ca:
        asof = (now - _dt.timedelta(seconds=ca)).strftime("%H:%M")
        print(f"IG cache age {ca/60:.0f} min: numbers as of ~{asof} UTC"
              + ("  (CACHED: treat unchanged views as no new data)" if ca >= 2700 else ""))

    def age_h(ts):
        try:
            return (now - _dt.datetime.strptime(ts[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=_dt.timezone.utc)).total_seconds() / 3600
        except Exception:
            return 999
    mm = media_map()
    # 2026-12-25 13:29: Windsor sometimes serves an OLDER cache copy (8 Reels read lower than the 12:29 pull).
    # Use the best snapshot pace.csv already holds (higher views + its avg watch) and mark the row "pace".
    peak = {}
    try:
        import csv as _csv
        for pr in _csv.DictReader(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pace.csv"))):
            try:
                pv = int(float(pr["views"]))
            except Exception:
                continue
            if pv > peak.get(pr["media_id"], (0, None))[0]:
                peak[pr["media_id"]] = (pv, float(pr["avg_s"]) if pr.get("avg_s") else None)
    except Exception:
        peak = {}
    older = 0
    table = []
    for r in ig:
        mid = r.get("media_id")
        title, path, yid = mm.get(mid, (None, None, None))
        if not title:
            continue  # stories / unknown
        if "SHELVED" in title or "ranks" in title.lower():
            continue
        v, reach = r.get("media_views") or 0, r.get("media_reach") or 0
        avg = (r.get("media_reel_avg_watch_time") or 0) / 1000.0
        if mid in peak and peak[mid][0] > v:
            older += 1
            v = peak[mid][0]
            avg = peak[mid][1] or avg
            frompace = True
        else:
            frompace = False
        L = length(path)
        hold = 100.0 * avg / L if (L and avg) else None
        rep = v / reach if reach else None
        lag = bool(rep and rep > 3)  # reach lags views in Insights' first hours (Head Count at 1 h: 123 v / reach 7 = "replay 17.6"); a real replay ratio sits ~1.0-1.5
        if lag:
            rep = None
        glitch = bool(hold and hold > 100)  # avg watch longer than the Reel = bad Insights row (e.g. Only Dad Knows #3 P2: 21 v, 99.7 s avg on a 41 s Reel)
        if glitch:
            hold = None
        table.append(dict(title=title[:40], views=v, avg=avg, L=L, hold=hold, rep=rep,
                          likes=r.get("media_like_count") or 0, shares=r.get("media_shares") or 0,
                          yt=yt.get(yid), yid=yid, ts=(r.get("timestamp") or "")[:16],
                          young=age_h(r.get("timestamp") or "") < 24, glitch=glitch, lag=lag, pace=frompace))
    # 2026-12-26 01:29: a last_3dT pull (the fresh force_refresh one) leaves out every Reel older than 3 days, so the
    # "top 3 (7 d)" line silently became a 3-day list (Palm Circles P1 1,936 v vanished). Back-fill Reels the pull
    # missed from pace.csv (best snapshot; posted time = pulled_utc - age_h), marked "(pace.csv only)".
    seen = {r.get("media_id") for r in ig}
    backfilled = 0
    try:
        import csv as _csv
        best = {}
        for pr in _csv.DictReader(open(os.path.join(WS, "pace.csv"))):
            try:
                pv = int(float(pr["views"]))
                posted = _dt.datetime.strptime(pr["pulled_utc"][:16], "%Y-%m-%dT%H:%M") - _dt.timedelta(hours=float(pr["age_h"]))
            except Exception:
                continue
            if pv > best.get(pr["media_id"], (0,))[0]:
                best[pr["media_id"]] = (pv, float(pr["avg_s"]) if pr.get("avg_s") else 0.0, posted.strftime("%Y-%m-%dT%H:%M"))
        for mid, (pv, pavg, pts) in best.items():
            if mid in seen or mid not in mm:
                continue
            title, path, yid = mm[mid]
            if "SHELVED" in title or "ranks" in title.lower() or age_h(pts + ":00") > 14 * 24:
                continue
            L = length(path)
            hold = 100.0 * pavg / L if (L and pavg) else None
            glitch = bool(hold and hold > 100)
            table.append(dict(title=title[:40], views=pv, avg=pavg, L=L, hold=None if glitch else hold, rep=None,
                              likes=0, shares=0, yt=yt.get(yid), yid=yid, ts=pts, young=age_h(pts + ":00") < 24,
                              glitch=glitch, lag=False, pace=False, paceonly=True))
            backfilled += 1
    except Exception as e:
        print(f"(pace.csv back-fill skipped: {e})")
    table.sort(key=lambda t: -(t["hold"] or 0))
    print(f"{'title':28} {'views':>5} {'avg s':>6} {'len s':>6} {'hold%':>6} {'replay':>6} {'YT':>5}  posted")
    for t in table:
        print(f"{t['title']:28} {t['views']:5d} {t['avg']:6.1f} {t['L'] or 0:6.1f} "
              f"{(t['hold'] or 0):6.1f} {(f"{t['rep']:6.2f}" if t['rep'] else '   lag' if t['lag'] else '     -')} {str(t['yt'] or '-'):>5}  {t['ts']}{'  young' if t['young'] else ''}{'  (pace.csv: pull was older)' if t.get('pace') else ''}{'  (pace.csv only: outside the pull window)' if t.get('paceonly') else ''}{'  GLITCH (avg>len, left out of medians)' if t['glitch'] else ''}")
    if older:
        print(f"NOTE: {older} Reel(s) read lower than pace.csv (OLDER Windsor cache copy): their views/avg come from the best pace.csv snapshot")
    if backfilled:
        print(f"NOTE: {backfilled} Reel(s) older than the pull window filled from pace.csv (best snapshot)")
    ripe = [t for t in table if not t["young"] and not t["glitch"]]
    holds = [t["hold"] for t in ripe if t["hold"]]
    reps = [t["rep"] for t in ripe if t["rep"]]
    if holds:
        print(f"\nmedian hold {statistics.median(holds):.1f}%  median replay {(f"{statistics.median(reps):.2f}" if reps else "n/a (no media_reach in pull)")}  (n={len(holds)})")
    # loop effect: Reels whose story ends back on the hook framing started 2026-12-11 (research rules)
    new = [t for t in ripe if t["ts"] >= "2026-12-11T09" and t["hold"]]
    old = [t for t in ripe if t["ts"] < "2026-12-11T09" and t["hold"]]
    if new and old:
        f = lambda xs, k: statistics.median([x[k] for x in xs if x[k] is not None] or [0])
        print(f"before research rules: hold {f(old,'hold'):.1f}% replay {f(old,'rep'):.2f} (n={len(old)}) | "
              f"after: hold {f(new,'hold'):.1f}% replay {f(new,'rep'):.2f} (n={len(new)})")

    # 2026-12-24 16:29: research question "do shorter Reels lift watch?" - hold % alone flatters short Reels
    # (same seconds = higher %), so print views + avg seconds + hold per length bucket, after research rules only.
    buckets = [("<=33 s", 0, 33.5), ("34-40 s", 33.5, 40.5), (">40 s", 40.5, 999)]
    parts = []
    for name, lo, hi in buckets:
        b = [t for t in new if t["L"] and lo <= t["L"] < hi]
        if b:
            md = lambda k: statistics.median([x[k] for x in b])
            parts.append(f"{name}: n={len(b)} views {md('views'):.0f} avg {md('avg'):.1f} s hold {md('hold'):.0f}%")
    if parts:
        print("by length (24 h+, after rules): " + " | ".join(parts))

    last10 = sorted(ripe, key=lambda t: t["ts"])[-10:]
    if last10:
        med = statistics.median([t["views"] for t in last10])
        titles = {v[0] for v in mm.values()}

        # 2026-12-25 02:29: compare titles without punctuation/case ("Still On? Part 1" vs the logged
        # "Still On Part 2" never matched) and also accept the next Part's videos/ path being posted.
        norm = lambda x: re.sub(r"[^a-z0-9 ]", "", x.lower()).strip()
        ntitles = {norm(x) for x in titles}
        posted_paths = {v[1] for v in mm.values() if v[1]}

        def has_next(title):
            m = re.match(r"(.*) Part (\d+)$", title)
            if not m:
                return False
            if norm(f"{m.group(1)} Part {int(m.group(2)) + 1}") in ntitles:
                return True
            vp = paths.get(title) or ""
            m2 = re.match(r"(videos/.*-part)(\d+)\.mp4$", vp)
            return bool(m2) and f"{m2.group(1)}{int(m2.group(2)) + 1}.mp4" in posted_paths
        # 2026-12-25 01:29: a next Part that is RENDERED but not yet posted (videos/NN-name-partK+1.mp4 on disk)
        # is not "due" any more - it was listed as due for hours while it sat in the backlog.
        paths = {v[0]: v[1] for v in mm.values()}

        def rendered_next(title):
            vp = paths.get(title) or ""
            m = re.match(r"(videos/.*-part)(\d+)\.mp4$", vp)
            if not m:
                return None
            nxt = f"{m.group(1)}{int(m.group(2)) + 1}.mp4"
            return nxt if os.path.exists(os.path.join(REPO, nxt)) else None
        cand = [t for t in table if t["views"] >= 2 * med and t["ts"] >= last10[0]["ts"] and not has_next(t["title"])]
        hot = [t for t in cand if not rendered_next(t["title"])]
        ready = [t for t in cand if rendered_next(t["title"])]
        print(f"median views last 10 (24 h+): {med:.0f} -> 2x = {2*med:.0f}; Part 2 due: "
              + (", ".join(f"{t['title']} ({t['views']})" for t in hot) or "none")
              + ("" if not ready else "; next Part already rendered (post it): "
                 + ", ".join(f"{t['title']} -> {rendered_next(t['title'])}" for t in ready)))
        # 2026-12-27 11:29: name the Reels CLOSE to the 2x line (75%+) so a run can prep their next Part
        # before they cross it (Still On? P8 sat at 361 -> 397 -> 409 v under a 452 line for three runs).
        close = [t for t in table if 1.5 * med <= t["views"] < 2 * med and t["ts"] >= last10[0]["ts"]
                 and not has_next(t["title"])]
        if close:
            print("close to 2x (prep the next Part, re-check next run): "
                  + ", ".join(f"{t['title']} {t['views']} v ({t['views'] / (2 * med):.0%} of {2 * med:.0f})"
                              + (" [next Part rendered]" if rendered_next(t["title"]) else "") for t in close))
    # 2026-12-24 17:29: task step 5 wants "what the top 3 share vs the bottom 3" every run. Compare the story
    # Reels of the last 7 days (24 h+) by views, with length, hold and the hook formula of their YouTube title
    # (hookvariety.formula), so the line can be pasted into log.md instead of written by hand.
    try:
        sys.path.insert(0, HERE)
        from hookvariety import formula as _formula
    except Exception:
        _formula = lambda h: "?"
    yt_titles = {r.get("video"): r.get("video_title") for r in rows(sys.argv[2])} if len(sys.argv) > 2 else {}
    cutoff = (now - _dt.timedelta(days=7)).strftime("%Y-%m-%dT%H:%M")
    week = sorted([t for t in ripe if t["ts"] >= cutoff and "Part" in t["title"]], key=lambda t: -t["views"])
    if len(week) >= 6:
        def desc(t):
            hook = (yt_titles.get(t["yid"]) or "").replace(" #shorts", "")
            return f"{t['title']} {t['views']} v/{t['L'] or 0:.0f} s/{(t['hold'] or 0):.0f}%/{_formula(hook) if hook else '?'}"
        print("top 3 (7 d): " + "; ".join(desc(t) for t in week[:3]))
        print("bottom 3 (7 d): " + "; ".join(desc(t) for t in week[-3:]))
        md = lambda xs, k: statistics.median([x[k] or 0 for x in xs])
        print(f"top3 vs bottom3: len {md(week[:3],'L'):.0f} vs {md(week[-3:],'L'):.0f} s, "
              f"hold {md(week[:3],'hold'):.0f} vs {md(week[-3:],'hold'):.0f}%, "
              f"Part1 share {sum('Part 1' in t['title'] for t in week[:3])}/3 vs {sum('Part 1' in t['title'] for t in week[-3:])}/3")
    young = [t for t in table if t["young"]]
    if young:
        print("young (<24 h): " + "; ".join(f"{t['title']} {t['views']} v / {t['avg']:.1f} s / hold {(t['hold'] or 0):.0f}%" for t in young))


if __name__ == "__main__":
    main()
