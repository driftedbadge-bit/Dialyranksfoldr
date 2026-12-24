#!/usr/bin/env python3
"""pace.py - is a young Reel starting slow or fast, compared with earlier Reels at the SAME age?

board.py compares Reels only after 24 h. A first-hours read ("22 views at 1 h") means nothing
without the same number for earlier Reels at that age, and Instagram only ever gives today's total.
So every run appends a snapshot (pull time, media_id, age in hours, views, avg watch) of every Reel
under 48 h to workshop/pace.csv, and prints each young Reel's views against the median of earlier
Reels' snapshots in the same age bucket (1 h buckets up to 6 h, then 6 h buckets). The history fills
in run by run; until a bucket has 3+ other Reels it says "building".

Usage: python3 engine/pace.py ig.json [--no-write]
ig.json = Windsor Instagram rows with media_id, timestamp, media_views, media_reel_avg_watch_time.
"""
import csv, json, os, statistics, sys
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


def main():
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
    for s in sorted(snaps, key=lambda s: s["age_h"]):
        others = {}
        for h in hist:
            if h["media_id"] != s["media_id"] and bucket(float(h["age_h"])) == bucket(s["age_h"]):
                others.setdefault(h["media_id"], int(h["views"]))  # first snapshot per Reel per bucket
        if len(others) >= 3:
            med = statistics.median(others.values())
            ratio = s["views"] / med if med else 0
            tag = "FAST" if ratio >= 1.5 else "SLOW" if ratio <= 0.6 else "normal"
            print(f"{s['media_id']}  {s['age_h']:5.1f} h  {s['views']:5d} v  {s['avg_s']:4.1f} s  "
                  f"vs median {med:.0f} at {bucket(s['age_h'])} (n={len(others)})  x{ratio:.2f} {tag}")
        else:
            print(f"{s['media_id']}  {s['age_h']:5.1f} h  {s['views']:5d} v  {s['avg_s']:4.1f} s  "
                  f"{bucket(s['age_h'])}: building (n={len(others)})")
    if "--no-write" not in sys.argv and snaps:
        new = not os.path.exists(CSV)
        with open(CSV, "a", newline="") as f:
            w = csv.DictWriter(f, fieldnames=FIELDS)
            if new:
                w.writeheader()
            w.writerows(snaps)
        print(f"pace.csv +{len(snaps)} snapshots")


if __name__ == "__main__":
    main()
