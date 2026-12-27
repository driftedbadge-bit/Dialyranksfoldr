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
import signal; signal.signal(signal.SIGPIPE, signal.SIG_DFL)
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


def history_oldest(path):
    """executed_at of the oldest entry in the action-history pull (it holds only the newest 100)."""
    try:
        d = json.load(open(path))
        return min(e.get("executed_at") or "9" for e in d.get("result", [])) or None
    except Exception:
        return None


def main(path, hist=None):
    done = history_ids(hist) if hist else set()
    oldest = history_oldest(hist) if hist else None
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
    # Renamed handles (2026-12-27 21:29): @Youtubee-r8u's Dec 11 "Turn" came back as TODO because
    # the reply was logged under the old handle (Shrek-q7x) and the action history (newest 100 only)
    # no longer reaches Dec 11. A comment older than the history window whose author has ANOTHER
    # comment within 2 h that IS answered was almost surely answered in the same pass -> PRE-HISTORY.
    answered = [r for r in rows if r not in todo]
    def _t(r):
        from datetime import datetime
        try:
            return datetime.fromisoformat((r.get("comment_published_at") or "").replace("Z", "+00:00"))
        except Exception:
            return None
    keep = []
    for r in todo:
        pub = r.get("comment_published_at") or ""
        sib = [a for a in answered if a.get("comment_author") == r.get("comment_author")
               and _t(a) and _t(r) and abs((_t(a) - _t(r)).total_seconds()) <= 7200]
        if oldest and pub < oldest and sib:
            print("PRE-HISTORY", pub, r.get("comment_video_id"), r.get("comment_id"), r.get("comment_author"),
                  "| older than the action history; same author's", sib[0].get("comment_id"),
                  "is answered -> likely answered under an old handle. Check log.md for the text, then log",
                  "'YT reply", r.get("comment_id") + "' (no second reply).")
        else:
            keep.append(r)
    todo = keep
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
