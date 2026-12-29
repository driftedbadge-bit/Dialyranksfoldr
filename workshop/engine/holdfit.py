#!/usr/bin/env python3
"""holdfit.py - which STORY features go with longer average watch? (2026-12-29 13:29 run)

The log keeps saying "a parent's own ritual at home holds, outdoor + voice mimic loses", but that is a
read of the top 3 vs bottom 3. This joins every posted story in stories.py (through youtube_queue.md:
"media <id>" + "videos/<slug>-partK.mp4") with Instagram's avg watch and views, computes features from
the story dict itself, and prints a Spearman rank correlation per feature plus a top-half vs bottom-half
split. Advisory: n is small (~40-80 Reels), so treat |rho| < 0.25 as noise.

Features: words (all narration), setup (words before the flash shot, hook excluded), flash_at (flash shot
index / shots), shots, hook_w (hook words), card_w, say (a character speaks a line), mimic (narration
says "voice" / "in Dad's ..." = something copies a voice), part (>1 = sequel), formula (hookvariety).

Usage: python3 engine/holdfit.py ig14.json [--min-age 24]
ig14.json = Windsor Instagram rows with media_id, timestamp, media_views, media_reel_avg_watch_time (ms).
"""
import json, os, re, statistics, sys
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
WS = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from stories import STORIES  # noqa: E402
import hookvariety  # noqa: E402

WORD = re.compile(r"[A-Za-z0-9']+")


def words(s):
    return len(WORD.findall(s or ""))


def line_of(sh):
    return sh.get("hook") or sh.get("text") or sh.get("say") or ""


def features(st):
    shots = st.get("shots", [])
    hook = next((sh.get("hook") for sh in shots if sh.get("hook")), "")
    flash_i = next((i for i, sh in enumerate(shots) if sh.get("flash")), None)
    body = [line_of(sh) for sh in shots if not sh.get("hook")]
    setup = sum(words(line_of(sh)) for sh in shots[:flash_i] if not sh.get("hook")) if flash_i is not None else None
    allt = " ".join(line_of(sh) for sh in shots)
    mimic = bool(re.search(r"\bvoice\b|\bin (?:mom|dad|grandma|grandpa|my|her|his)'?s? (?:exact )?voice|\bsaid it\b|\bmy voice\b", allt, re.I))
    return dict(
        words=sum(words(line_of(sh)) for sh in shots),
        setup=setup,
        flash_at=round(flash_i / len(shots), 2) if flash_i is not None and shots else None,
        shots=len(shots),
        hook_w=words(hook),
        card_w=words(next((sh.get("card") for sh in shots if sh.get("card")), "")),
        say=int(any(sh.get("say") for sh in shots)),
        mimic=int(mimic),
        part=int(st.get("part", 1) > 1),
        formula=hookvariety.formula(hook) if hook else "none",
    )


def queue_map():
    """media_id -> (slug, part) from youtube_queue.md."""
    out = {}
    for ln in open(os.path.join(WS, "youtube_queue.md"), encoding="utf-8"):
        m = re.search(r"media (\d+)", ln)
        f = re.search(r"videos/([0-9]+-[a-z0-9-]+?)-part(\d+)\.mp4", ln)
        if m and f:
            out[m.group(1)] = (f.group(1), int(f.group(2)))
    return out


def spearman(xs, ys):
    def ranks(v):
        order = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        i = 0
        while i < len(v):
            j = i
            while j + 1 < len(v) and v[order[j + 1]] == v[order[i]]:
                j += 1
            for k in range(i, j + 1):
                r[order[k]] = (i + j) / 2.0
            i = j + 1
        return r
    rx, ry = ranks(xs), ranks(ys)
    mx, my = statistics.mean(rx), statistics.mean(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = (sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry)) ** 0.5
    return num / den if den else 0.0


def main(argv):
    if not argv:
        print(__doc__)
        return 1
    min_age = float(argv[argv.index("--min-age") + 1]) if "--min-age" in argv else 24.0
    d = json.load(open(argv[0]))
    rows = d["data"] if isinstance(d, dict) else d
    qm = queue_map()
    by_key = {(S["slug"], int(S.get("part", 1))): S for S in STORIES}
    now = datetime.now(timezone.utc)
    recs = []
    for r in rows:
        mid, ts = r.get("media_id"), r.get("timestamp")
        if not mid or not ts or r.get("media_reel_avg_watch_time") is None:
            continue
        age = (now - datetime.strptime(ts.replace("+0000", "+00:00"), "%Y-%m-%dT%H:%M:%S%z")).total_seconds() / 3600
        key = qm.get(mid)
        if age < min_age or not key or key not in by_key:
            continue
        f = features(by_key[key])
        f.update(slug="%s p%d" % key, avg=r["media_reel_avg_watch_time"] / 1000.0, views=r.get("media_views") or 0)
        recs.append(f)
    if len(recs) < 8:
        print("holdfit: only %d matched Reels (need 8+)" % len(recs))
        return 1
    print("holdfit: %d posted stories matched (%.0f h+ old)\n" % (len(recs), min_age))
    print("%-9s %7s %7s   %s" % ("feature", "rho_avg", "rho_v", "top-half avg vs bottom-half avg (by avg watch)"))
    recs.sort(key=lambda x: -x["avg"])
    half = len(recs) // 2
    for k in ("words", "setup", "flash_at", "shots", "hook_w", "card_w", "say", "mimic", "part"):
        sub = [x for x in recs if x[k] is not None]
        if len(sub) < 8:
            continue
        ra = spearman([x[k] for x in sub], [x["avg"] for x in sub])
        rv = spearman([x[k] for x in sub], [x["views"] for x in sub])
        top = [x[k] for x in recs[:half] if x[k] is not None]
        bot = [x[k] for x in recs[half:] if x[k] is not None]
        flag = "  <-- " + ("longer hold" if ra > 0 else "shorter hold") if abs(ra) >= 0.25 else ""
        print("%-9s %+7.2f %+7.2f   %6.2f vs %6.2f%s" % (k, ra, rv, statistics.mean(top), statistics.mean(bot), flag))
    print("\nhook formula: n, median avg watch s, median views")
    forms = {}
    for x in recs:
        forms.setdefault(x["formula"], []).append(x)
    for fm, xs in sorted(forms.items(), key=lambda kv: -statistics.median([x["avg"] for x in kv[1]])):
        print("  %-18s n=%-3d %5.1f s  %5.0f v" % (fm, len(xs), statistics.median([x["avg"] for x in xs]), statistics.median([x["views"] for x in xs])))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
