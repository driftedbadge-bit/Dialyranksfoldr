#!/usr/bin/env python3
"""holdsync.py - refresh holds.csv from a Windsor Instagram media pull (2026-12-18).

Usage: python3 engine/holdsync.py <windsor_instagram.json> [--min-age-h 12] [--write]

The JSON is a saved get_data result with media_caption, timestamp, media_views and
media_reel_avg_watch_time (ms). Each post is matched to its slug by the caption's first
line == the first line of captions/<slug>-partK.txt. Rows already in holds.csv are
updated, new Reels added. Guards:
  - posts younger than --min-age-h (default 12 h) are skipped (numbers not settled);
  - a watch time longer than the Reel itself (cache glitches like 279,784 ms on a 41 s
    Reel) is rejected and reported, the old row is kept.
Without --write it only prints the diff.
"""
import csv, json, os, re, subprocess, sys
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
WS = os.path.dirname(HERE)
CAP = os.path.join(WS, "captions")
HOLDS = os.path.join(WS, "holds.csv")
VIDS = os.path.join(os.path.dirname(WS), "videos")


def norm(s):
    return re.sub(r"\s+", " ", (s or "").strip().lower())


def caption_index():
    idx = {}
    for f in sorted(os.listdir(CAP)):
        m = re.match(r"(\d+-.+)-part(\d+)\.txt$", f)
        if not m:
            continue
        with open(os.path.join(CAP, f), encoding="utf-8") as fh:
            first = fh.readline()
        idx.setdefault(norm(first), (m.group(1), int(m.group(2))))
    return idx


def reel_len(slug, part):
    p = os.path.join(VIDS, f"{slug}-part{part}.mp4")
    if not os.path.exists(p):
        return None
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                              "-of", "csv=p=0", p], capture_output=True, text=True, timeout=30)
        return float(out.stdout.strip())
    except Exception:
        return None


def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__); sys.exit(1)
    src = args[0]
    write = "--write" in args
    min_age = 12.0
    if "--min-age-h" in args:
        min_age = float(args[args.index("--min-age-h") + 1])
    data = json.load(open(src)).get("data", [])
    idx = caption_index()
    rows = list(csv.DictReader(open(HOLDS)))
    key = {(r["slug"], r["part"]): r for r in rows}
    now = datetime.now(timezone.utc)
    today = now.strftime("%Y-%m-%d")
    changed = 0
    for d in data:
        cap = (d.get("media_caption") or "").split("\n")[0]
        hit = idx.get(norm(cap))
        if not hit:
            continue
        slug, part = hit
        try:
            ts = datetime.strptime(d["timestamp"], "%Y-%m-%dT%H:%M:%S%z")
        except Exception:
            continue
        age_h = (now - ts).total_seconds() / 3600
        if age_h < min_age:
            print(f"skip  {slug} p{part}: {age_h:.1f} h old (< {min_age:g} h)")
            continue
        views = d.get("media_views")
        w_ms = d.get("media_reel_avg_watch_time")
        if views is None or w_ms is None:
            continue
        w = round(w_ms / 1000.0, 1)
        L = reel_len(slug, part)
        if L and w > L + 1:
            print(f"REJECT {slug} p{part}: avg watch {w} s > Reel {L:.1f} s (cache glitch), row kept")
            continue
        k = (slug, str(part))
        new = {"slug": slug, "part": str(part), "ig_views": str(int(views)),
               "ig_avg_watch_s": f"{w}", "as_of": today}
        old = key.get(k)
        if old and old["ig_views"] == new["ig_views"] and old["ig_avg_watch_s"] == new["ig_avg_watch_s"]:
            continue
        print(("update" if old else "add   ") +
              f" {slug} p{part}: {old['ig_views'] + '/' + old['ig_avg_watch_s'] if old else '-'} -> {new['ig_views']}/{new['ig_avg_watch_s']}"
              + (f"  ({w / L * 100:.0f}% of {L:.1f} s)" if L else ""))
        if old:
            old.update(new)
        else:
            rows.append(new); key[k] = new
        changed += 1
    due_report(data, idx, now)
    if write and changed:
        with open(HOLDS, "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=["slug", "part", "ig_views", "ig_avg_watch_s", "as_of"])
            w.writeheader(); w.writerows(rows)
        print(f"holds.csv: {changed} row(s) written")
    elif changed:
        print(f"{changed} change(s); re-run with --write to save")
    else:
        print("holds.csv up to date")


def due_report(data, idx, now):
    """The 2x-median rule: any of the last 10 Reels at >= 2x their median views is due a next Part
    (unless captions/ or videos/ already hold it). Posts under 6 h old are compared too but marked
    'early' (still climbing). Non-story posts (no caption match, e.g. the compilation promo) count
    toward the median but are never flagged."""
    posts = []
    for d in data:
        if d.get("media_views") is None or not d.get("timestamp"):
            continue
        try:
            ts = datetime.strptime(d["timestamp"], "%Y-%m-%dT%H:%M:%S%z")
        except Exception:
            continue
        posts.append((ts, d))
    posts.sort(key=lambda p: p[0])
    last = posts[-10:]
    if len(last) < 5:
        return
    vs = sorted(int(d["media_views"]) for _, d in last)
    med = (vs[len(vs) // 2] + vs[(len(vs) - 1) // 2]) / 2
    print(f"\nDUE CHECK: median views of the last {len(last)} posts = {med:g} (2x = {2 * med:g})")
    for ts, d in last:
        v = int(d["media_views"])
        if v < 2 * med:
            continue
        hit = idx.get(norm((d.get("media_caption") or "").split("\n")[0]))
        if not hit:
            continue
        slug, part = hit
        nxt = part + 1
        have = [p for p in (os.path.join(CAP, f"{slug}-part{nxt}.txt"),
                            os.path.join(VIDS, f"{slug}-part{nxt}.mp4")) if os.path.exists(p)]
        age = (now - ts).total_seconds() / 3600
        tag = " (early)" if age < 6 else ""
        state = "ready/prepped: " + ", ".join(os.path.relpath(p, os.path.dirname(WS)) for p in have) if have else "DUE"
        print(f"  {slug} p{part}: {v} views = {v / med:.1f}x{tag} -> Part {nxt} {state}")


if __name__ == "__main__":
    main()
