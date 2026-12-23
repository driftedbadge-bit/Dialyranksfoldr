#!/usr/bin/env python3
"""YouTube comment to-do list (the YouTube twin of replies.py).

Usage: python3 engine/ytreplies.py <windsor youtube comment pull .json>
Fields expected: comment_id, comment_text, comment_author, comment_published_at, comment_video_id.

A comment counts as answered when its comment_id appears anywhere in log.md
(log every YouTube reply as "YT reply <comment_id>"). Our own channel's comments
are skipped. Prints TODO lines oldest first, or "YT REPLIES: all answered",
plus a one-word vote tally per video (short comments of 1-3 words).
"""
import json, os, re, sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(HERE, "..", "log.md")
OWN = {"@dailyranks", "@daily ranks", "daily ranks"}


def main(path):
    raw = json.load(open(path))
    rows = raw.get("data", raw if isinstance(raw, list) else [])
    log = open(LOG).read() if os.path.exists(LOG) else ""
    todo, votes = [], defaultdict(lambda: defaultdict(int))
    for r in sorted(rows, key=lambda r: r.get("comment_published_at") or ""):
        cid = r.get("comment_id") or ""
        author = (r.get("comment_author") or "").strip()
        text = (r.get("comment_text") or "").strip()
        if author.lower() in OWN:
            continue
        words = re.findall(r"[A-Za-z']+", text)
        if 1 <= len(words) <= 3:
            votes[r.get("comment_video_id")][" ".join(words).upper()] += 1
        if cid and cid[:12] in log:
            continue
        todo.append(r)
    for r in todo:
        print("TODO", r.get("comment_published_at"), r.get("comment_video_id"),
              r.get("comment_id"), r.get("comment_author"), "|", (r.get("comment_text") or "")[:120])
    if not todo:
        print("YT REPLIES: all answered")
    for vid, tally in votes.items():
        print("YT VOTES", vid, " / ".join(f"{k} {v}" for k, v in sorted(tally.items(), key=lambda x: -x[1])))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
