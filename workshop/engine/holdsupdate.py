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
        try:
            BODIES[(slug, part)] = norm(open(f, encoding="utf-8").read())
        except OSError:
            pass
    return idx


BODIES = {}


def break_tie(hits, caption):
    """Two captions can share the vote line (LET GO or HOLD ON); pick the one whose
    full text matches the post's caption body (first 200 normalised chars)."""
    body = norm(caption)[:200]
    best = [h for h in hits if BODIES.get(h, "")[:200] == body]
    if len(best) == 1:
        return best
    best = [h for h in hits if body[60:160] and body[60:160] in BODIES.get(h, "")]
    return best if len(best) == 1 else hits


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
        if not cap.strip():
            continue   # account-level row (followers_count only), not a post
        hits = idx.get(norm(cap), [])
        if len(hits) > 1:
            hits = break_tie(hits, r.get("media_caption") or "")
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
        if v == 0:  # 2026-12-30 11:29: a stale cached pull gave Marco P5 0 views at 3 h and added a 0/0.0 row
            print(f"SKIP zero-view {slug} P{part} (stale cache? pull media_views again)")
            continue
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
    part2_check(rows, idx, now)
    if not dry and (changed or added):
        with open(HOLDS, "w", newline="", encoding="utf-8") as fh:
            wr = csv.DictWriter(fh, fieldnames=["slug", "part", "ig_views", "ig_avg_watch_s", "as_of"])
            wr.writeheader(); wr.writerows(table)
    return 0


def part2_check(rows, idx, now):
    """Print the 2x-median Part 2 rule for this pull: median views of the last 10 posts
    (by timestamp, any age) and every post at or over 2x it. Young posts (<3 h) are also
    projected (views x 3h/age) and flagged ON PACE so a fast opener is seen a run early."""
    posts = []
    for r in rows:
        cap = (r.get("media_caption") or "").split("\n", 1)[0]
        if not cap.strip():
            continue
        try:
            t = dt.datetime.strptime(r.get("timestamp"), "%Y-%m-%dT%H:%M:%S%z")
        except Exception:
            continue
        hits = idx.get(norm(cap), [])
        name = f"{hits[0][0]} P{hits[0][1]}" if len(hits) == 1 else cap[:30]
        if len(hits) == 1:
            sl, pt = hits[0]
            if any((sl, pt + 1) in v for v in idx.values()):
                name += " (continued)"
        posts.append((t, name, int(r.get("media_views") or 0), float(r.get("media_reel_avg_watch_time") or 0) / 1000))
    posts.sort(reverse=True)
    last = posts[:10]
    if len(last) < 5:
        print("PART2 CHECK: too few posts in this pull"); return
    vs = sorted(p[2] for p in last)
    med = (vs[len(vs) // 2] + vs[(len(vs) - 1) // 2]) / 2
    bar = 2 * med
    due = []
    for t, name, v, _w in last:
        age = (now - t).total_seconds() / 3600
        if v >= bar:
            due.append(f"{name} {v} v (" + ("2x, Part 2 done" if "continued" in name else "DUE") + ")")
        elif age < MIN_AGE_H and age > 0.5 and v * (MIN_AGE_H / age) >= bar:
            due.append(f"{name} {v} v at {age:.1f} h (ON PACE)")
    print(f"PART2 CHECK: median of last {len(last)} = {med:.0f} v, 2x bar = {bar:.0f} v -> " + ("; ".join(due) if due else "none due"))
    # HOLD STANDOUT (2026-12-30 07:29 run): views lag the algorithm, average watch time
    # leads it. A post holding >= 1.25x the median watch of the last 10 (after 1 h) is the
    # shape to copy next (spin-off candidate) even before it clears the 2x views bar.
    ws = sorted(p[3] for p in last if p[3] > 0)
    if ws:
        wmed = (ws[len(ws) // 2] + ws[(len(ws) - 1) // 2]) / 2
        stand = [f"{name} {w:.1f} s ({w / wmed:.2f}x)" for t, name, v, w in last
                 if w >= 1.25 * wmed and (now - t).total_seconds() / 3600 >= 1.0]
        print(f"HOLD STANDOUT: median watch {wmed:.1f} s, bar {1.25 * wmed:.1f} s -> " + ("; ".join(stand) + " -> spin-off in this shape" if stand else "none"))
    # TOP3/BOTTOM3 (2026-12-30 10:29 run): the leaderboard line every run asks for, from the
    # same pull, so it is never hand-sorted. Score = avg watch (s) x sqrt(views): hold leads,
    # reach breaks ties. Only posts aged >= 3 h (young numbers mislead).
    ripe = [p for p in posts if (now - p[0]).total_seconds() / 3600 >= MIN_AGE_H and p[3] > 0]
    if len(ripe) >= 6:
        ranked = sorted(ripe, key=lambda p: -(p[3] * p[2] ** 0.5))
        fmt = lambda p: f"{p[1]} {p[2]} v / {p[3]:.1f} s"
        print("TOP3: " + "; ".join(fmt(p) for p in ranked[:3]))
        print("BOTTOM3: " + "; ".join(fmt(p) for p in ranked[-3:]))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
