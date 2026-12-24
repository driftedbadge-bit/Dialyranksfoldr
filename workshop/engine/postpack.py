#!/usr/bin/env python3
"""postpack.py <NN-name-partK>: print everything a posting run needs for one backlog Reel.

Finds the caption file, the latest commit that contains videos/<slug>.mp4 (raw + jsDelivr URLs),
and the LATEST first-comment draft and YouTube title written in log.md on lines that name the
video (re-renders often replace the title, so the last mention wins). Exits 1 if anything is missing.
Then feed the title + first comment to ytmeta.py and, after posting, the ids to postlog.py.
"""
import os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
WS = os.path.dirname(HERE)
ROOT = os.path.dirname(WS)


def main(slug):
    ok = True
    vid = f"videos/{slug}.mp4"
    cap_p = os.path.join(WS, "captions", slug + ".txt")
    if not os.path.exists(os.path.join(ROOT, vid)):
        print("MISSING video", vid); ok = False
    sha = subprocess.run(["git", "-C", ROOT, "log", "-1", "--format=%H", "--", vid],
                         capture_output=True, text=True).stdout.strip()
    if not sha:
        print("MISSING commit for", vid); ok = False
    caption = open(cap_p).read().strip() if os.path.exists(cap_p) else None
    if caption is None:
        print("MISSING caption", cap_p); ok = False
    num = slug.split("-")[0]
    fc = title = None
    for line in open(os.path.join(WS, "log.md"), encoding="utf-8"):
        own = re.match(r"- (PREPPED|RENDERED|RE-RENDERED|HOLD REVIEWED|FIRST COMMENT|TITLE)\b.*?\(#%s[ ,)]" % num, line)
        if vid not in line and not own:
            continue
        # on Pending lines several videos share one line: only look at the text after our filename
        seg = line[line.index(vid):] if vid in line else line
        nxt = re.search(r"\s\d\)\s", seg[len(vid):])
        if nxt:
            seg = seg[:len(vid) + nxt.start()]
        m = re.findall(r'[Ff]irst comment(?: draft)?(?: \([^)]*\))?(?: unchanged)?:\s*"(.+?)"(?=[;.)]?\s|$)', seg)
        if m:
            fc = m[-1]
        t = re.findall(r'YouTube title:?\s*"(.+?#shorts)"', seg)
        if t:
            title = t[-1]
    posted = any(("| Instagram | REEL |" in l and vid in l) for l in open(os.path.join(WS, "log.md")))
    print("SLUG", slug, "(ALREADY POSTED ON INSTAGRAM)" if posted else "")
    print("RAW  https://raw.githubusercontent.com/driftedbadge-bit/Dialyranksfoldr/%s/%s" % (sha, vid))
    print("CDN  https://cdn.jsdelivr.net/gh/driftedbadge-bit/Dialyranksfoldr@%s/%s" % (sha, vid))
    print("TITLE", title or "MISSING")
    print("FIRST COMMENT", fc or "MISSING")
    print("CAPTION ---\n%s\n---" % caption)
    if not title or not fc:
        ok = False
    if title and (len(title) >= 70 or "#shorts" not in title):
        print("BAD TITLE (70+ chars or no #shorts)"); ok = False
    print("POSTPACK OK" if ok and not posted else "POSTPACK NOT READY")
    return 0 if ok and not posted else 1


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__); sys.exit(2)
    sys.exit(main(sys.argv[1]))
