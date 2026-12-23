#!/usr/bin/env python3
"""fccheck.py - score first-comment / reply drafts with ig-human detect.py before posting.

Usage:
  python3 engine/fccheck.py "draft one" ["draft two" ...]
  python3 engine/fccheck.py --log log.md      # checks every 'First comment draft' still pending in log.md

Prints the HUMAN SCORE per draft (PASS needs 75+). Draft first comments in the log kept scoring
69-71 (REVIEW) and had to be rewritten at posting time; check them at prep time instead.
What lifted 69 -> 80.7 on #68: one short sentence, one long, a casual aside ("Weird thing is,"),
vote words in lower-case inside a question instead of an ALL-CAPS line ("caps-shout" tell).
Looks for the skill repo at ../../instagram-agent-skill or $IG_SKILL.
"""
import os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CANDS = [os.environ.get("IG_SKILL", ""),
         os.path.join(HERE, "..", "..", "..", "instagram-agent-skill"),
         "/home/claude/instagram-agent-skill"]


def detect_path():
    for c in CANDS:
        p = os.path.join(c, "skills", "ig-human", "detect.py") if c else ""
        if p and os.path.exists(p):
            return p
    sys.exit("fccheck: clone https://github.com/Jakeschincariol/instagram-agent-skill first (or set IG_SKILL)")


def score(text, det):
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
        f.write(text)
        fn = f.name
    try:
        out = subprocess.run([sys.executable, "-I", det, fn], stdin=subprocess.DEVNULL,
                             capture_output=True, text=True).stdout
    finally:
        os.unlink(fn)
    m = re.search(r"HUMAN SCORE\s+\S+\s+([\d.]+)\s+(\w+)", out)
    weak = re.search(r"Weakest signal:\s*(.+)", out)
    return (float(m.group(1)), m.group(2)) if m else (0.0, "?"), (weak.group(1).strip() if weak else "")


def drafts_from_log(path):
    txt = open(path, encoding="utf-8").read()
    found = re.findall(r'First comment draft[^:]*:\s*"([^"]+)"', txt)
    seen, out = set(), []
    for d in found[::-1]:
        if d not in seen:
            seen.add(d); out.append(d)
    return out[:4]


def main():
    args = sys.argv[1:]
    if not args:
        sys.exit(__doc__)
    det = detect_path()
    drafts = drafts_from_log(args[1]) if args[0] == "--log" else args
    bad = 0
    for d in drafts:
        (s, verdict), weak = score(d, det)
        flag = "PASS" if s >= 75 else "REWRITE"
        bad += flag != "PASS"
        print(f"{flag} {s:5.1f} ({verdict}; weakest {weak or '-'}) :: {d[:90]}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
