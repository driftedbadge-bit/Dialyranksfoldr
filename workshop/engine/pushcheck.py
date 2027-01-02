#!/usr/bin/env python3
"""pushcheck.py: run right before `git commit` on a posting run.
Usage: python3 engine/pushcheck.py "<commit message>"
Refuses (exit 1) when the message says something was posted/uploaded/queued but workshop/log.md
(and, for YouTube, workshop/youtube_queue.md) is not staged. Added 2027-01-02 03:29: the 02:29 run
pushed "posted First Foot P2" without its log.md / youtube_queue.md lines, so the next run had to
rebuild them from Windsor's action history."""
import subprocess, sys, re
msg = " ".join(sys.argv[1:]).lower()
staged = subprocess.run(["git", "diff", "--cached", "--name-only"], capture_output=True, text=True).stdout.split()
need = []
if re.search(r"\b(posted|story|reel)\b", msg) and not any(p.endswith("workshop/log.md") for p in staged):
    need.append("workshop/log.md")
if re.search(r"\b(yt|youtube|upload|queued)\b", msg) and not any(p.endswith("workshop/youtube_queue.md") for p in staged):
    need.append("workshop/youtube_queue.md")
if need:
    print("PUSHCHECK STOP: message mentions a post/upload but these are not staged:", ", ".join(need)); sys.exit(1)
print("pushcheck ok:", len(staged), "files staged")
