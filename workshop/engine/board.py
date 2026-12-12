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
Video files are found through youtube_queue.md ("media <id>" ... "videos/<file>") and
measured with ffprobe, so hold % uses the real length of what was posted.
"""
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
    ig = rows(sys.argv[1])
    yt = {r.get("video"): r.get("video_view_count") for r in rows(sys.argv[2])} if len(sys.argv) > 2 else {}
    mm = media_map()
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
        L = length(path)
        hold = 100.0 * avg / L if (L and avg) else None
        rep = v / reach if reach else None
        table.append(dict(title=title[:28], views=v, avg=avg, L=L, hold=hold, rep=rep,
                          likes=r.get("media_like_count") or 0, shares=r.get("media_shares") or 0,
                          yt=yt.get(yid), ts=(r.get("timestamp") or "")[:16]))
    table.sort(key=lambda t: -(t["hold"] or 0))
    print(f"{'title':28} {'views':>5} {'avg s':>6} {'len s':>6} {'hold%':>6} {'replay':>6} {'YT':>5}  posted")
    for t in table:
        print(f"{t['title']:28} {t['views']:5d} {t['avg']:6.1f} {t['L'] or 0:6.1f} "
              f"{(t['hold'] or 0):6.1f} {(t['rep'] or 0):6.2f} {str(t['yt'] or '-'):>5}  {t['ts']}")
    holds = [t["hold"] for t in table if t["hold"]]
    reps = [t["rep"] for t in table if t["rep"]]
    if holds:
        print(f"\nmedian hold {statistics.median(holds):.1f}%  median replay {statistics.median(reps):.2f}  (n={len(holds)})")
    # loop effect: Reels whose story ends back on the hook framing started 2026-12-11 (research rules)
    new = [t for t in table if t["ts"] >= "2026-12-11T09" and t["hold"]]
    old = [t for t in table if t["ts"] < "2026-12-11T09" and t["hold"]]
    if new and old:
        f = lambda xs, k: statistics.median([x[k] for x in xs])
        print(f"before research rules: hold {f(old,'hold'):.1f}% replay {f(old,'rep'):.2f} (n={len(old)}) | "
              f"after: hold {f(new,'hold'):.1f}% replay {f(new,'rep'):.2f} (n={len(new)})")


if __name__ == "__main__":
    main()
