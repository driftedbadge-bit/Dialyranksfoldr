#!/usr/bin/env python3
"""replies.py - which Instagram comments still need a reply?

Feed it the JSON that Windsor get_data returns for the instagram comment
fields (comment_id, comment_text, comment_username, comment_timestamp,
comment_parent_id, media_id), saved to a file (or on stdin), and it prints
every comment by someone else that has no reply from us in its thread,
oldest first. A top-level comment counts as answered when one of our own
comments has it as parent, and a reply inside a thread (e.g. "thanks")
counts as answered when we posted in that thread after it.
It also tallies one-word votes per media_id against our first-comment ask
("WORD A or WORD B?") so the vote line in log.md is quick to update.

Usage: python3 engine/replies.py comments.json [our_username]
"""
import json, re, sys

OWN = sys.argv[2] if len(sys.argv) > 2 else "sumin_1232"


def load(path):
    raw = sys.stdin.read() if path == "-" else open(path, encoding="utf-8").read()
    d = json.loads(raw)
    return d.get("data", d) if isinstance(d, dict) else d


def main():
    rows = load(sys.argv[1] if len(sys.argv) > 1 else "-")
    ours = [r for r in rows if r.get("comment_username") == OWN]
    todo = []
    for r in rows:
        if r.get("comment_username") == OWN:
            continue
        cid, parent, ts = r["comment_id"], r.get("comment_parent_id"), r["comment_timestamp"]
        if parent is None:
            answered = any(o.get("comment_parent_id") == cid for o in ours)
        else:
            answered = any(o.get("comment_parent_id") == parent and o["comment_timestamp"] > ts for o in ours)
        if not answered:
            todo.append(r)
    todo.sort(key=lambda r: r["comment_timestamp"])
    for r in todo:
        print(f"TODO {r['comment_timestamp']} media {r['media_id']} id {r['comment_id']} @{r['comment_username']}: {r['comment_text'][:120]}")
    if not todo:
        print("REPLIES: all answered")

    # vote tally: options come from our top-level ask "X or Y?"
    asks = {}
    for o in ours:
        if o.get("comment_parent_id") is None:
            m = re.search(r"([A-Z][A-Z' ]+?) or ([A-Z][A-Z' ]+?)[?,.]", o["comment_text"])
            if m:
                asks[o["media_id"]] = (m.group(1).strip(), m.group(2).strip())
    for media, opts in asks.items():
        counts = {k: 0 for k in opts}
        for r in rows:
            if r.get("media_id") != media or r.get("comment_username") == OWN:
                continue
            t = r["comment_text"].upper()
            for k in opts:
                if k in t:
                    counts[k] += 1
        if any(counts.values()):
            print("VOTES", media, " / ".join(f"{k} {v}" for k, v in counts.items()))


if __name__ == "__main__":
    main()
