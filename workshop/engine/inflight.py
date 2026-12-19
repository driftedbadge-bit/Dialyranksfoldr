#!/usr/bin/env python3
"""Render claims shared through git, so overlapping hourly runs don't render the same Reel twice.

    python3 engine/inflight.py check <slug>   # exit 1 if another run claimed <slug> < 90 min ago
    python3 engine/inflight.py claim <slug>   # write the claim (then commit + push workshop/inflight.txt)
    python3 engine/inflight.py done  <slug>   # drop the claim after the render is pushed

Always `git pull --rebase origin main` before `check`.
"""
import sys, time, os

PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "inflight.txt")
MAX_AGE = 90 * 60


def load():
    rows = []
    if os.path.exists(PATH):
        for ln in open(PATH):
            p = ln.strip().split()
            if len(p) >= 2 and p[1].isdigit():
                rows.append((p[0], int(p[1])))
    return rows


def save(rows):
    with open(PATH, "w") as f:
        f.write("".join(f"{s} {t} {time.strftime('%Y-%m-%dT%H:%MZ', time.gmtime(t))}\n" for s, t in rows))


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in ("check", "claim", "done"):
        print(__doc__); return 2
    cmd, slug = sys.argv[1:]
    now = int(time.time())
    rows = [(s, t) for s, t in load() if now - t < MAX_AGE]
    if cmd == "check":
        hit = [t for s, t in rows if s == slug]
        if hit:
            print(f"IN FLIGHT: {slug} claimed {(now - hit[0]) // 60} min ago by another run; skip this render")
            return 1
        print(f"free: {slug}"); return 0
    rows = [(s, t) for s, t in rows if s != slug]
    if cmd == "claim":
        rows.append((slug, now))
    save(rows)
    print(f"{cmd}: {slug}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
