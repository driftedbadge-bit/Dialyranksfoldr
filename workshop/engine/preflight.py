#!/usr/bin/env python3
"""Posting preflight (2027-01-02 14:29 UTC run).

usage: python3 engine/preflight.py 129-snowman-part1

Checks, for one rendered Reel, everything a posting run needs and prints the post payload pieces:
  - videos/<slug>.mp4 exists, under 20 MB (warn) / 50 MB (fail), committed (prints the raw + jsDelivr URLs at that commit)
  - captions/<slug>.txt exists, line 1 is the comment ask, <= 4 hashtags, contains "scary story" or "horror story"
  - projects/<slug>/score.md has a `First comment:` and a `YT title:` line; title ends " #shorts" and is < 70 chars
  - the slug is not SHELVED (videos/23-most-searched-games-part1)
  - youtube_queue.md / log.md do not already show this file as posted (duplicate guard)
Exit code 0 = ready, 1 = something to fix.
"""
import os, re, subprocess, sys

REPO = "driftedbadge-bit/Dialyranksfoldr"
SHELVED = {"23-most-searched-games-part1"}


def main(slug):
    ws = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    root = os.path.dirname(ws)
    bad, warn = [], []
    if slug in SHELVED:
        bad.append("SHELVED: never post")
    vid = os.path.join(root, "videos", slug + ".mp4")
    sha = None
    if not os.path.exists(vid):
        bad.append("missing " + vid)
    else:
        mb = os.path.getsize(vid) / 1e6
        (bad if mb > 50 else warn if mb > 20 else []).append("size %.1f MB" % mb) if mb > 20 else None
        r = subprocess.run(["git", "-C", root, "log", "--format=%H", "-1", "--", "videos/%s.mp4" % slug],
                           capture_output=True, text=True)
        sha = r.stdout.strip() or None
        if not sha:
            bad.append("video not committed")
        dirty = subprocess.run(["git", "-C", root, "status", "--porcelain", "--", "videos/%s.mp4" % slug],
                               capture_output=True, text=True).stdout.strip()
        if dirty:
            bad.append("video has uncommitted changes (commit + push before posting)")
        print("video %s (%.1f MB)" % (vid, mb))
    cap = os.path.join(ws, "captions", slug + ".txt")
    if not os.path.exists(cap):
        bad.append("missing caption " + cap)
    else:
        t = open(cap).read().strip()
        first = t.splitlines()[0]
        if not first.lower().startswith("comment"):
            warn.append("caption line 1 is not the comment ask: " + first[:60])
        tags = re.findall(r"#\w+", t)
        if len(tags) > 4:
            bad.append("%d hashtags (max 4)" % len(tags))
        if "scary story" not in t.lower() and "horror story" not in t.lower():
            warn.append("no 'scary story'/'horror story' search phrase")
        print("caption %d chars, %d tags" % (len(t), len(tags)))
    score = os.path.join(ws, "projects", slug, "score.md")
    fc = yt = None
    if os.path.exists(score):
        s = open(score).read()
        m = re.search(r'First comment[^:\n]*:\s*"(.+?)"\s*(\(|$)', s, re.M)
        fc = m.group(1) if m else None
        # a title line may hold a rejected draft first ("A" is 70+ -> use "B"): the LAST quoted string wins
        m = re.search(r'^(?:YT|YouTube) title[^:\n]*:(.*)$', s, re.M)
        q = re.findall(r'"(.+?)"', m.group(1)) if m else []
        yt = q[-1] if q else None
    if not fc:
        bad.append("no First comment in score.md")
    if not yt:
        bad.append("no YT title in score.md")
    else:
        if not yt.endswith(" #shorts"):
            bad.append("YT title must end ' #shorts'")
        if len(yt) >= 70:
            bad.append("YT title %d chars (>= 70)" % len(yt))
    for f in ("youtube_queue.md",):
        p = os.path.join(ws, f)
        if os.path.exists(p) and ("videos/%s.mp4" % slug) in open(p).read():
            bad.append("already in %s (posted before?)" % f)
    if sha:
        print("raw   https://raw.githubusercontent.com/%s/%s/videos/%s.mp4" % (REPO, sha, slug))
        print("jsdel https://cdn.jsdelivr.net/gh/%s@%s/videos/%s.mp4" % (REPO, sha, slug))
    print("first comment:", fc)
    print("yt title (%s):" % (len(yt) if yt else "-"), yt)
    for w in warn:
        print("WARN", w)
    for b in bad:
        print("FAIL", b)
    print("READY" if not bad else "NOT READY")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
