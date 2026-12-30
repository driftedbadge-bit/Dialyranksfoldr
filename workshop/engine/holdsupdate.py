#!/usr/bin/env python3
"""holdsupdate.py - refresh holds.csv straight from a Windsor Instagram pull.

Pull instagram media_caption, timestamp, media_views, media_reel_avg_watch_time
(last_3dT or last_7dT) with _save_result_to_file, then:

  python3 -I engine/holdsupdate.py <pull.json> [--dry]

Each post is matched to its slug/part by the caption's first line (the vote ask),
compared with the first line of every captions/*.txt. Rows already in holds.csv
are updated in place (only when the new view count is >= the old one, so an
older cached pull never rolls numbers back); new posts are appended. Posts younger
than 3 h are skipped (early numbers mislead holdfit/hookvariety). Unmatched
captions are printed so nothing is silently dropped.
(2026-12-30 00:29 run: replaces hand-editing holds.csv every run.)
"""
import csv, datetime as dt, glob, json, os, re, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOLDS = os.path.join(HERE, "holds.csv")
MIN_AGE_H = 3.0


def norm(s):
    return re.sub(r"[^a-z0-9 ]", "", (s or "").lower()).strip()


def caption_index():
    idx = {}
    for f in glob.glob(os.path.join(HERE, "captions", "*.txt")):
        base = os.path.basename(f)[:-4]
        m = re.match(r"(.+)-part(\d+)$", base)
        slug, part = (m.group(1), int(m.group(2))) if m else (base, 1)
        try:
            first = open(f, encoding="utf-8").readline()
        except OSError:
            continue
        idx.setdefault(norm(first), []).append((slug, part))
    return idx


def main(argv):
    if not argv:
        print(__doc__); return 2
    dry = "--dry" in argv
    d = json.load(open(argv[0], encoding="utf-8"))
    rows = d.get("data", d) if isinstance(d, dict) else d
    idx = caption_index()
    with open(HOLDS, newline="", encoding="utf-8") as fh:
        table = list(csv.DictReader(fh))
    key = {(r["slug"], str(r["part"])): r for r in table}
    now = dt.datetime.now(dt.timezone.utc)
    today = now.date().isoformat()
    changed = added = 0
    for r in rows:
        cap = (r.get("media_caption") or "").split("\n", 1)[0]
        hits = idx.get(norm(cap), [])
        if len(hits) != 1:
            print(("UNMATCHED " if not hits else "AMBIGUOUS ") + cap[:70], hits or "")
            continue
        slug, part = hits[0]
        ts = r.get("timestamp")
        try:
            age_h = (now - dt.datetime.strptime(ts, "%Y-%m-%dT%H:%M:%S%z")).total_seconds() / 3600
        except Exception:
            age_h = 99
        if age_h < MIN_AGE_H:
            print(f"SKIP young {slug} P{part} ({age_h:.1f} h)")
            continue
        v = int(r.get("media_views") or 0)
        w = round((r.get("media_reel_avg_watch_time") or 0) / 1000.0, 1)
        k = (slug, str(part))
        if k in key:
            old = key[k]
            if v >= int(old["ig_views"] or 0) and (str(v), str(w)) != (old["ig_views"], old["ig_avg_watch_s"]):
                print(f"UPDATE {slug} P{part}: {old['ig_views']}/{old['ig_avg_watch_s']} -> {v}/{w}")
                old.update(ig_views=str(v), ig_avg_watch_s=str(w), as_of=today); changed += 1
        else:
            nr = dict(slug=slug, part=str(part), ig_views=str(v), ig_avg_watch_s=str(w), as_of=today)
            table.append(nr); key[k] = nr; added += 1
            print(f"ADD {slug} P{part}: {v}/{w}")
    print(f"{changed} updated, {added} added" + (" (dry run)" if dry else ""))
    if not dry and (changed or added):
        with open(HOLDS, "w", newline="", encoding="utf-8") as fh:
            wr = csv.DictWriter(fh, fieldnames=["slug", "part", "ig_views", "ig_avg_watch_s", "as_of"])
            wr.writeheader(); wr.writerows(table)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
