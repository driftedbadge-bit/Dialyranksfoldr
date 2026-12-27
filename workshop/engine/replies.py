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

Usage: python3 engine/replies.py comments.json [more.json ...] [our_username]
  (pass the last_7dT AND last_3dT pulls: the 3-day cache is usually much fresher)
"""
import signal; signal.signal(signal.SIGPIPE, signal.SIG_DFL)
import json, re, sys

OWN = "sumin_1232"


CACHE_AGE = None


def load(path):
    global CACHE_AGE
    raw = sys.stdin.read() if path == "-" else open(path, encoding="utf-8").read()
    d = json.loads(raw)
    if isinstance(d, dict):
        CACHE_AGE = (d.get("cache_age") or {}).get("instagram")
    return d.get("data", d) if isinstance(d, dict) else d


def blind_spot(rows=()):
    """Windsor's IG comment cache can be many hours old (no on-request refresh on
    our plan). Say how old it is and which Reels (from log.md) went out after it,
    so "all answered" is never read as "nobody commented on the new Reels"."""
    if not CACHE_AGE:
        return
    import datetime as dt, os
    now = dt.datetime.now(dt.timezone.utc)
    asof = now - dt.timedelta(seconds=CACHE_AGE)
    # cache_age dates the OLDEST cached day, not the newest row: comments newer than
    # that "as of" time do show up (12-24 21:29: a 16:31 comment in a "07:30" cache).
    # The newest comment we can see is the honest floor for freshness.
    newest = None
    for r in rows:
        try:
            t = dt.datetime.strptime(r["comment_timestamp"][:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=dt.timezone.utc)
        except (KeyError, ValueError, TypeError):
            continue
        if r.get("comment_username") != OWN and (newest is None or t > newest):
            newest = t
    seen_media = {r.get("media_id") for r in rows}
    line = f"IG comment cache {CACHE_AGE/3600:.1f} h old: comments as of ~{asof:%H:%M} UTC"
    if newest and newest > asof:
        line += f" (but newest visitor comment is {newest:%H:%M} UTC, so it is fresher than cache_age says)"
    log = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "log.md")
    blind = []
    try:
        for l in open(log, encoding="utf-8"):
            m = re.match(r"- (\d{4}-\d{2}-\d{2} \d{2}:\d{2}) UTC \| Instagram \| REEL \| ([^|]+)\|", l)
            mid = re.search(r"media (\d{15,})", l)
            if m and mid and mid.group(1) in seen_media:
                continue  # its comments are in this pull, so it is not blind
            if m:
                t = dt.datetime.strptime(m.group(1), "%Y-%m-%d %H:%M").replace(tzinfo=dt.timezone.utc)
                if t > asof:
                    blind.append(m.group(2).strip())
    except OSError:
        pass
    if CACHE_AGE >= 2700:
        line += "  (CACHED"
        line += f"; not visible yet on: {', '.join(blind)})" if blind else ")"
    print(line)


def logged_replies():
    """Comment ids we already answered, from log.md REPLY lines
    ("... | REPLY | ... comment <id> -> reply <id>"). Windsor's comment cache lags
    our own replies by hours, so without this a reply posted last run shows as TODO."""
    import os
    log = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "log.md")
    try:
        txt = open(log, encoding="utf-8").read()
    except OSError:
        return set()
    ids = set(re.findall(r"\|\s*REPLY\s*\|.*?comment\s+([\w.-]+)\s*->", txt))
    # 2026-12-25 10:29: hand-typed rows also read "| REPLY | <post> | @user <id> [(thread <id>)] -> <id>";
    # take every long numeric id before the "->" on REPLY lines (the comment + its thread root).
    for line in txt.splitlines():
        if re.search(r"\|\s*REPLY\s*\|", line) and "->" in line:
            ids.update(re.findall(r"\b(\d{15,})\b", line.split("->")[0]))
    return ids


# Comments that joke about guns, drugs or real violent criminals: count the vote, never reply
# (our audience skews young; replying boosts the joke). 2026-12-25: "pull out a drac", "penjamin".
SAFETY = re.compile(r"\b(drac|draco|glock|switch|strap|blick|penjamin|pen jamin|vape|weed|blunt|perc|lean|free tayk|opps?)\b", re.I)


def load_many(paths):
    """Several comment pulls (e.g. last_7dT + last_3dT): merge by comment_id.
    Windsor caches each date range separately, so the 3-day pull is often ~20 h
    fresher than the 7-day one (2026-12-27 22:29: 7dT 22 h old, 3dT 2 h old).
    The freshest cache_age is the one reported."""
    global CACHE_AGE
    merged, ages = {}, []
    for p in paths:
        CACHE_AGE = None
        for r in load(p):
            merged[r.get("comment_id")] = r
        if CACHE_AGE:
            ages.append(CACHE_AGE)
    CACHE_AGE = min(ages) if ages else None
    if len(paths) > 1:
        print(f"merged {len(paths)} pulls: {len(merged)} comments, cache ages " + ", ".join(f"{a/3600:.1f} h" for a in ages))
    return list(merged.values())


def main():
    import os
    # any existing file is a pull (Windsor's _save_result_to_file writes .txt), anything else is a username
    args = [a for a in sys.argv[1:] if a.endswith(".json") or a == "-" or os.path.isfile(a)]
    global OWN
    extra = [a for a in sys.argv[1:] if a not in args]
    if extra:
        OWN = extra[0]
    rows = load_many(args or ["-"])
    blind_spot(rows)
    ours = [r for r in rows if r.get("comment_username") == OWN]
    logged = logged_replies()
    todo = []
    for r in rows:
        if r.get("comment_username") == OWN:
            continue
        if r["comment_id"] in logged:
            # our reply is logged in log.md but not in the (lagging) comment cache yet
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
        if SAFETY.search(r["comment_text"]):
            print(f"SAFETY {r['comment_timestamp']} media {r['media_id']} id {r['comment_id']} @{r['comment_username']}: vote only, reply only if it can ignore the slang: {r['comment_text'][:120]}")
            continue
        print(f"TODO {r['comment_timestamp']} media {r['media_id']} id {r['comment_id']} @{r['comment_username']}: {r['comment_text'][:120]}")
    if not todo:
        print("REPLIES: all answered")

    # vote tally: options come from our top-level ask "X or Y?"
    asks = {}
    for o in ours:
        if o.get("comment_parent_id") is None:
            m = re.search(r"([A-Z][A-Z' ]+?) or ([A-Z][A-Z' ]+?)[?,.]", o["comment_text"])
            if not m:
                # newer first comments ask in sentence case: "... Jump off or stay on? Drop one word."
                m = re.search(r"(?:^|[.?!]\s+)([A-Za-z][\w']*(?: [\w']+){0,2}) or ([\w']+(?: [\w']+){0,2})\?\s*(?:Drop one word|One word)",
                              o["comment_text"])
            if m:
                asks[o["media_id"]] = (m.group(1).strip().upper(), m.group(2).strip().upper())
    for media, opts in asks.items():
        counts = {k: 0 for k in opts}
        for r in rows:
            if r.get("media_id") != media or r.get("comment_username") == OWN:
                continue
            t = r["comment_text"].upper()
            hit = False
            for k in opts:
                if k in t:
                    counts[k] += 1; hit = True
            # a bare letter/number answer: "A"/"1" = first option, "B"/"2" = second
            if not hit and t.strip(" .!") in ("A", "B", "1", "2"):
                counts[opts[0 if t.strip(" .!") in ("A", "1") else 1]] += 1
        if any(counts.values()):
            print("VOTES", media, " / ".join(f"{k} {v}" for k, v in counts.items()))


if __name__ == "__main__":
    main()
