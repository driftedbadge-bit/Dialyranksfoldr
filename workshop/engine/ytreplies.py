#!/usr/bin/env python3
"""YouTube comment to-do list (the YouTube twin of replies.py).

Usage: python3 engine/ytreplies.py <windsor youtube comment pull .json> [action_history.json]
  (optional 2nd file = Windsor get_action_history connector=youtube; its successful
   reply_to_comment comment ids count as answered, which catches replies logged by handle)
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


# vote filler: "Hide bro", "HIDE BROOO", "run lol" all count as the bare option
FILLER = re.compile(r"^(?:bro+|bruh+|lol+|lmao+|now|pls|please|fr|tho)$", re.I)


def answered_by_name(author, published, log):
    """Before 2026-12-23 YouTube replies were logged by handle, not comment id
    ("YT: Alica-z3l9w x4 ...", "@RigoMonzon-i9z ... -> replied"). Count a comment as
    answered when its handle sits on a YouTube reply line of a run dated on/after it."""
    h = author.lstrip("@").strip()
    if len(h) < 4:
        return False
    day = published[:10]
    cur = ""  # run date: the last date seen on this or an earlier line (run headers carry it)
    for line in log.splitlines():
        m = re.search(r"(20\d\d-\d\d-\d\d)", line)
        if m:
            cur = m.group(1)
        if h in line and re.search(r"YT|YouTube", line) and re.search(r"repl", line, re.I) and cur >= day:
            return True
    return False


def history_ids(path):
    """comment ids we already replied to, from a Windsor get_action_history pull (youtube)."""
    try:
        import json as _j
        d = _j.load(open(path))
    except Exception:
        return set()
    return {(e.get("params") or {}).get("comment_id") for e in d.get("result", [])
            if e.get("action") == "reply_to_comment" and e.get("succeeded")} - {None}


def main(path, hist=None):
    done = history_ids(hist) if hist else set()
    raw = json.load(open(path))
    err = raw.get("error", "") if isinstance(raw, dict) else ""
    if err:
        if re.search(r"quota", err, re.I):
            print("YT QUOTA: Windsor's daily YouTube read quota is used up (resets midnight Pacific = 08:00 UTC).")
            print("YT REPLIES: UNCHECKED this run (do NOT log 'all answered'). Retry the first run after 08:00 UTC.")
            print("NOTE: on 2026-12-26 05:29 upload_video still went through while reads were quota-blocked; try the upload once.")
        else:
            print("YT REPLIES: UNCHECKED, pull failed:", err[:200])
        return
    rows = raw.get("data", raw if isinstance(raw, list) else [])
    log = open(LOG).read() if os.path.exists(LOG) else ""
    todo, votes = [], defaultdict(lambda: defaultdict(int))
    for r in sorted(rows, key=lambda r: r.get("comment_published_at") or ""):
        cid = r.get("comment_id") or ""
        author = (r.get("comment_author") or "").strip()
        text = (r.get("comment_text") or "").strip()
        if author.lower() in OWN:
            continue
        words = [w for w in re.findall(r"[A-Za-z']+", text) if not FILLER.match(w)]
        if 1 <= len(words) <= 3:
            votes[r.get("comment_video_id")][" ".join(words).upper()] += 1
        if cid and (cid[:12] in log or cid in done):
            continue
        if answered_by_name(author, r.get("comment_published_at") or "", log):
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
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2] if len(sys.argv) == 3 else None)
