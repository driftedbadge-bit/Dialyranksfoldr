#!/usr/bin/env python3
"""ytmark.py - mark queued youtube_queue.md rows as uploaded and write the log lines.

    python3 engine/ytmark.py <NN-name-partK>=<yt_id> [<NN-name-partK>=<yt_id> ...] [--when HH:MM] [--dry]

For Reels that were posted to Instagram earlier (postlog.py wrote a "queued" row) and
uploaded to YouTube in a later run, e.g. after the daily upload limit reset. Rewrites the
row's status to "uploaded: <id> (<date> ~HH:MM UTC, public, cat 24)" and appends a
"| YouTube | UPLOAD |" line per video to log.md. Refuses (exit 1) when the row is missing,
already uploaded, or the YouTube id is already logged, so overlapping runs can't double-mark.
(2026-12-30 08:29 run: replaces the hand-written python used after the 08:00 UTC reset.)
"""
import datetime as dt, os, re, sys

WS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QUEUE = os.path.join(WS, "youtube_queue.md")
LOG = os.path.join(WS, "log.md")


def main(argv):
    dry = "--dry" in argv
    when = dt.datetime.now(dt.timezone.utc).strftime("%H:%M")
    if "--when" in argv:
        when = argv[argv.index("--when") + 1]
    pairs = [a for a in argv if "=" in a and not a.startswith("--")]
    if not pairs:
        print(__doc__)
        return 2
    today = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")
    q = open(QUEUE, encoding="utf-8").read()
    log = open(LOG, encoding="utf-8").read()
    add, bad = [], []
    for p in pairs:
        slug, yid = p.split("=", 1)
        if re.search(r"(?<![\w-])%s(?![\w-])" % re.escape(yid), q + log):
            bad.append("%s: id %s already recorded" % (slug, yid)); continue
        m = re.search(r"^\| \d+ \| ([^|]+?) \| videos/%s\.mp4 \| ([^\n]*)\|$" % re.escape(slug), q, re.M)
        if not m:
            bad.append("%s: no queue row" % slug); continue
        if m.group(2).strip().startswith("uploaded"):
            bad.append("%s: already uploaded (%s)" % (slug, m.group(2).strip())); continue
        title = re.sub(r"\s*\(.*$", "", m.group(1)).strip()
        new = m.group(0)[: m.start(2) - m.start(0)] + "uploaded: %s (%s ~%s UTC, public, cat 24) |" % (yid, today, when)
        q = q.replace(m.group(0), new)
        add.append("- %s %s UTC | YouTube | UPLOAD | %s | videos/%s.mp4 | %s public cat 24" % (today, when, title, slug, yid))
    for b in bad:
        print("REFUSED", b)
    if bad:
        return 1
    for a in add:
        print(a)
    if not dry:
        open(QUEUE, "w", encoding="utf-8").write(q)
        with open(LOG, "a", encoding="utf-8") as f:
            f.write("\n".join(add) + "\n")
    print("YTMARK OK" + (" (dry)" if dry else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
