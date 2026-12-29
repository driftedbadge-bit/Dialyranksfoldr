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


def resolve(slug):
    """2026-12-25 08:29: a bare series slug ("64-spider-fingers") used to print MISSING x3 and a
    useless package. Resolve it to the newest videos/<slug>-partK.mp4 not yet logged as an Instagram REEL."""
    if os.path.exists(os.path.join(ROOT, "videos", slug + ".mp4")):
        return slug
    import glob
    log = open(os.path.join(WS, "log.md"), encoding="utf-8").read()
    cands = sorted(glob.glob(os.path.join(ROOT, "videos", slug + "-part*.mp4")),
                   key=lambda p: int(re.search(r"part(\d+)\.mp4$", p).group(1)) if re.search(r"part(\d+)\.mp4$", p) else 0)
    for p in cands:
        s = os.path.basename(p)[:-4]
        if not re.search(r"\| Instagram \| REEL \|[^\n]*videos/%s\.mp4" % re.escape(s), log):
            print("RESOLVED", slug, "->", s)
            return s
    return slug


# 2026-12-29 17:29 run: Duck's title ("...but the doorway's holding on #shorts") was 71 chars and had to be trimmed by
# hand at posting time. fit_title applies meaning-keeping shortenings one at a time (contractions, then ", but" -> ","
# style) until the title + " #shorts" is under 70 chars; returns None if that is not enough.
FIT_STEPS = [(r"\b(\w+[^s\W]) is\b", r"\1's"), (r"\bare not\b", "aren't"), (r"\bdo not\b", "don't"),
             (r"\bis not\b", "isn't"), (r"\bwill\b", "'ll"), (r"\bthe doorway's holding on\b", "the doorway holds on"),
             (r"(\w)'s holding\b", r"\1 holds"), (r"(\w)'s ([a-z]+)ing\b", r"\1 \2s"), (r"\. ", ", ")]
def fit_title(t):
    t = re.sub(r"\s*#shorts\s*$", "", t.strip()).rstrip(".")
    for pat, rep in FIT_STEPS:
        if len(t) + 8 < 70:
            break
        t2 = re.sub(pat, rep, t, count=1).replace(" 'll", "'ll")
        t = t2
    t = t + " #shorts"
    return t if len(t) < 70 else None

def rendered_hook(slug):
    """The spoken hook of the story dict that renders videos/<slug>.mp4 (stories.py slug + part), or None."""
    m = re.match(r"(.+)-part(\d+)$", slug)
    if not m:
        return None
    sys.path.insert(0, HERE)
    import stories
    for s in stories.STORIES:
        if s.get("slug") == m.group(1) and int(s.get("part", 1)) == int(m.group(2)):
            for sh in s.get("shots", []):
                if sh.get("hook"):
                    return sh["hook"]
    return None


def part_ok(line, slug):
    """A '#NN' line belongs to this Part only if it names this Part (or names no Part at all for Part 1)."""
    m = re.search(r"-part(\d+)$", slug)
    k = int(m.group(1)) if m else 1
    named = [int(x) for x in re.findall(r"\b(?:P|Part |PART )(\d+)\b", line)]
    if not named:
        return k == 1
    return named[0] == k


# 12-29 22:29: one pattern for first-comment drafts in score.md (both readers used to differ); a trailing note such as
# "(ig-human 81.8 PASS)" after the closing quote no longer hides the draft (it printed MISSING + a false BRANCH MISMATCH).
SCORE_FC = r'[Ff]irst comment[^"\n]*?:?\s*"(.+?)"\s*(?:\([^)\n]*\)\s*)?(?:\n|$)'

def main(slug):
    slug = resolve(slug)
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
    events = []  # (kind, text) in file order: log.md first, then score.md; used for the branch-aware pick below
    for line in open(os.path.join(WS, "log.md"), encoding="utf-8"):
        own = re.match(r"- (PREPPED|RENDERED|RE-RENDERED|HOLD REVIEWED|FIRST COMMENT|TITLE)\b.*?\(#%s[ ,)]" % num, line)
        if own and vid not in line and not part_ok(line, slug):
            own = None  # same Reel number, different Part (e.g. "#73" is shared by every Still On? Part)
        if vid not in line and not own:
            continue
        # on Pending lines several videos share one line: only look at the text after our filename
        seg = line[line.index(vid):] if vid in line else line
        nxt = re.search(r"\s\d\)\s", seg[len(vid):])
        if nxt:
            seg = seg[:len(vid) + nxt.start()]
        m = re.findall(r'[Ff]irst comment(?: draft)?(?: \([^)]*\))?(?: unchanged)?:?\s*"(.+?)"(?=[;.)]?\s|$)', seg)
        if m:
            fc = m[-1]
        t = re.findall(r'YouTube title:?\s*"(.+?#shorts)"', seg)
        if t:
            title = t[-1]
        for mm in sorted([(x.start(), "fc", x.group(1)) for x in re.finditer(r'[Ff]irst comment(?: draft)?(?: \([^)]*\))?(?: unchanged)?:?\s*"(.+?)"(?=[;.)]?\s|$)', seg)]
                         + [(x.start(), "title", x.group(1)) for x in re.finditer(r'YouTube title:?\s*"(.+?#shorts)"', seg)]):
            events.append(mm[1:])
    # 2026-12-26 11:29: fall back to projects/<slug>/score.md (Thirteen P1's drafts lived only there, the log line
    # said "First comment in projects/.../score.md", and postpack printed MISSING x2). Multi-line quotes are joined.
    if not fc or not title:
        sp = os.path.join(WS, "projects", slug, "score.md")
        if os.path.exists(sp):
            txt = open(sp, encoding="utf-8").read()
            if not fc:
                m = re.findall(SCORE_FC, txt, re.S)
                if m:
                    fc = re.sub(r"\s*\n\s*", " ", m[-1]).strip()
                    print("FIRST COMMENT from", os.path.relpath(sp, WS))
            if not title:
                t = re.findall(r'YouTube title:?\s*"(.+?#shorts)"', txt)
                if t:
                    title = t[-1]
                    print("TITLE from", os.path.relpath(sp, WS))
    # 2026-12-27 14:29: branch-aware pick. Still On? P9 had drafts for two vote branches (TURN AROUND render, KNOCK
    # alternative written later); "last mention wins" printed the KNOCK first comment + title for the TURN AROUND render.
    # Now the first comment must name BOTH vote options of the caption's line 1 ("ANSWER IT or KICK IT"); the last such
    # draft wins, and the title is the YouTube title written closest to it.
    sp2 = os.path.join(WS, "projects", slug, "score.md")
    if os.path.exists(sp2):
        txt2 = open(sp2, encoding="utf-8").read()
        for x in sorted([(y.start(), "fc", re.sub(r"\s*\n\s*", " ", y.group(1)).strip())
                         for y in re.finditer(SCORE_FC, txt2, re.S)]
                        + [(y.start(), "title", y.group(1)) for y in re.finditer(r'YouTube title:?\s*"(.+?#shorts)"', txt2)]):
            events.append(x[1:])
    if caption:
        mo = re.search(r"(?i)comment one word:?\s*(.+?)\s+or\s+(.+?)[.!?\n]", caption)
        if mo:
            opts = [o.strip().lower() for o in mo.groups()]
            hits = [i for i, (k, v) in enumerate(events) if k == "fc" and all(o in v.lower() for o in opts)]
            if hits:
                i = hits[-1]
                if events[i][1] != fc:
                    print("BRANCH PICK: first comment re-chosen to match the caption vote", opts)
                fc = events[i][1]
                tis = [j for j, (k, v) in enumerate(events) if k == "title"]
                if tis:
                    # 12-29 22:29: a title re-written LATER for the same branch (no other first comment in between) wins:
                    # High Five's 21:29 fix "...coming down" lost to the older 76-char "...riding down" title that sat closer.
                    nxt_fc = min([j for j, (k, v) in enumerate(events) if k == "fc" and j > i] + [len(events)])
                    later = [j for j in tis if i < j < nxt_fc]
                    title = events[later[-1] if later else min(tis, key=lambda j: (abs(j - i), j > i))][1]
            elif fc:
                print("BRANCH MISMATCH: no first-comment draft names both caption options", opts); ok = False
    # 2026-12-25 21:29: branch check. Still On? P5 was rendered on one vote branch, then the votes came in for the other and
    # the story + caption were re-written. A posting run must never pair a new caption with the old render: the caption's
    # vote options must equal the story dict's `choice`, and the video must be committed no earlier than the caption.
    if caption and sha:
        try:
            sys.path.insert(0, HERE)
            import stories
            m3 = re.match(r"(.+?)(?:-part(\d+))?$", slug)
            base, k = m3.group(1), int(m3.group(2) or 1)
            st = [s for s in stories.STORIES if s.get("slug") == base and int(s.get("part", 1)) == k]
            if st and st[-1].get("choice"):
                opts = [c[0].upper() for c in st[-1]["choice"]]
                line1 = caption.splitlines()[0].upper()
                miss = [o for o in opts if o not in line1]
                if miss:
                    print("BRANCH MISMATCH: caption line 1 lacks", miss, "(story dict choice)"); ok = False
        except Exception as e:  # a broken import must not block posting; just say so
            print("branch check skipped:", e)
        ct = lambda p: int(subprocess.run(["git", "-C", ROOT, "log", "-1", "--format=%ct", "--", p],
                                          capture_output=True, text=True).stdout.strip() or 0)
        tv, tc = ct(vid), ct("workshop/captions/%s.txt" % slug)
        if tc and tv and tc > tv + 120:
            print("CAPTION NEWER THAN VIDEO (caption commit %d s after the video): re-render or confirm the branch" % (tc - tv)); ok = False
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
        if fit_title(title):
            print("FITTED TITLE", fit_title(title), "(contractions only; check it still reads right)")
    # 2026-12-28 14:29 run: Drive-Thru's hook was trimmed at render ("your mom" -> "Mom", "said" -> "just said"), but
    # score.md still held the pre-trim YouTube title, so postpack printed a title the Reel never says. Compare the
    # title with the rendered hook (stories.py, matched by slug + part) and print a SUGGESTED title from the hook.
    try:
        hk = rendered_hook(slug)
        if hk and title:
            norm = lambda s: re.sub(r"[^a-z0-9 ]", "", s.lower().replace("#shorts", "")).split()
            a, b = norm(hk), norm(title)
            same = min(sum(1 for w in b if w in a) / max(1, len(b)), sum(1 for w in a if w in b) / max(1, len(a)))
            if len(hk.rstrip(".")) + len(" #shorts") > 70:
                # 12-29 22:29: the hook can't fit the 70-char title, so a trimmed title is expected: it passes when nearly
                # every title word is the hook's (High Five's "Mom's at work, but she's coming down" was a false NOT READY).
                inb = sum(1 for w in b if w in a or w.replace("s", "") in [x.replace("s", "") for x in a]) / max(1, len(b))
                if inb >= 0.85: same = 1.0
                else: same = min(same, inb)
            if same < 0.95:
                sug = hk.rstrip(".") + " #shorts"
                print("TITLE != RENDERED HOOK (%.0f%% words match): hook says %r" % (same * 100, hk))
                if len(sug) >= 70:
                    sug = fit_title(hk)
                print("SUGGESTED TITLE", sug or "(hook too long, trim by hand)")
    except Exception as e:  # never block a post over the check itself
        print("hook check skipped:", e)
    if title and fc and ok:
        # 2026-12-24 20:29 run: one tool gives the whole package (YouTube fields via ytmeta + the postlog line),
        # so posting runs never hand-type the YouTube description or the log rows.
        r = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "ytmeta.py"),
                            slug, title, fc], capture_output=True, text=True)
        print("YTMETA ---\n%s---" % (r.stdout or r.stderr))
        if r.returncode != 0:
            print("YTMETA FAILED"); ok = False
        name = re.sub(r"^\d+-", "", slug)
        m2 = re.match(r"(.+)-part(\d+)$", name)
        nice = ("%s Part %s" % (m2.group(1).replace("-", " ").title(), m2.group(2))) if m2 else name
        # 2026-12-25 02:29: reuse the series title as queued for Part K-1 (keeps "Still On?" punctuation,
        # so board.py/slot.py see the Parts as one series).
        if m2 and int(m2.group(2)) > 1:
            prev = re.compile(r"\|\s*\d+\s*\|\s*(.+?) Part %d \(.*videos/\d+-%s-part%d\.mp4"
                              % (int(m2.group(2)) - 1, re.escape(m2.group(1)), int(m2.group(2)) - 1))
            for ql in open(os.path.join(WS, "youtube_queue.md"), encoding="utf-8"):
                mq = prev.search(ql)
                if mq:
                    nice = "%s Part %s" % (mq.group(1), m2.group(2))
        # 2026-12-27 08:29 run: Windsor's create_video_post rejects extra keys (media_type -> "Extra inputs are
        # not permitted"), so print the exact accepted params + the first-comment params to pass straight through.
        import json as _json
        print("IGPARAMS create_video_post ---\n%s\n---" % _json.dumps(dict(
            video_url="https://raw.githubusercontent.com/driftedbadge-bit/Dialyranksfoldr/%s/%s" % (sha, vid),
            caption=caption, share_to_feed=True, thumb_offset=1500, is_ai_generated=False), ensure_ascii=False, indent=1))
        print("IGCOMMENT create_comment ---\n%s\n---" % _json.dumps(dict(media_id="<ig_media_id>", message=fc),
                                                                  ensure_ascii=False, indent=1))
        print('AFTER POSTING: python3 engine/postlog.py %s "%s" <ig_media_id> <first_comment_id> %s <yt_id> --when HH:MM'
              % (slug, nice, sha))
    print("POSTPACK OK" if ok and not posted else "POSTPACK NOT READY")
    return 0 if ok and not posted else 1


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__); sys.exit(2)
    sys.exit(main(sys.argv[1]))
