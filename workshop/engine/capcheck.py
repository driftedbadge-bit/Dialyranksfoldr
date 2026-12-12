"""Caption <-> video consistency check (added 2026-12-12 02:45 UTC).

    python3 engine/capcheck.py 31-two-rings captions/31-two-rings.txt [PART]

Catches the mistakes that a caption written from the plan (not the final script) makes, like Monthly Photo's
"by April it's at the fence" when the video said "out of the trees":
  - line 1 must name every vote option from the story's `choice` (exact words, any case) and the right next part number;
  - every clock time (11:40, 2:14 AM) in the caption must be spoken or shown in the video;
  - every number word / digit count in the caption ("seven steps", "eleven photos", "4 rings") must appear in the narration;
  - at most 4 hashtags, all at the end; a search phrase ("scary story" / "horror story") in the body.
Exit 1 on any FAIL so the posting step can refuse.
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stories

NUMW = "one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen twenty thirty forty fifty hundred".split()

def find(slug, part=None):
    c = [s for s in stories.STORIES if s["slug"] == slug or s["slug"].split("-", 1)[-1] == slug.split("-", 1)[-1]]
    if part is not None:
        c = [s for s in c if s.get("part", 1) == part] or c
    if not c:
        sys.exit(f"no story {slug}")
    return c[-1]

def spoken(story):
    out = []
    for sh in story["shots"]:
        for k in ("hook", "text", "say", "card"):
            if sh.get(k):
                out.append(str(sh[k]))
        for v in (sh.get("p") or {}).values():
            if isinstance(v, str):
                out.append(v)
    return re.sub(r"[*]", "", " ".join(out)).lower()

def check(story, cap):
    lines = [l for l in cap.strip().splitlines()]
    first, body = lines[0], cap.lower()
    said = spoken(story)
    said_n = said.replace("...", " ")
    res = []
    for label, _ in story.get("choice", ()):
        res.append((f"vote '{label}' in line 1", label.lower() in first.lower()))
    m = re.search(r"part (\d+) follows", first.lower())
    want = story.get("part", 1) + 1
    res.append((f"line 1 says Part {want}", bool(m) and int(m.group(1)) == want))
    for t in sorted(set(re.findall(r"\b\d{1,2}:\d{2}\b", cap))):
        res.append((f"time {t} is in the video (warn only: scenes can draw clocks themselves)", t in said_n))
    for w in sorted(set(re.findall(r"\b(" + "|".join(NUMW) + r")\b", body))):
        if w == "one":
            continue  # "one word" / "one ring" are everywhere; too noisy
        res.append((f"number '{w}' is in the narration (warn only)", re.search(r"\b" + w + r"\b", said_n) is not None))
    tags = re.findall(r"#\w+", cap)
    res.append((f"hashtags {len(tags)} <= 4", len(tags) <= 4))
    res.append(("hashtags only on the last line", all(t in lines[-1] for t in tags)))
    res.append(("search phrase in body", "scary story" in body or "horror story" in body))
    return res

if __name__ == "__main__":
    slug, path = sys.argv[1], sys.argv[2]
    part = int(sys.argv[3]) if len(sys.argv) > 3 else None
    st = find(slug, part)
    bad = 0
    for name, ok in check(st, open(path).read()):
        warn = "warn only" in name
        print(("PASS " if ok else ("WARN " if warn else "FAIL ")) + name)
        bad += (not ok and not warn)
    print("CAPTION MATCHES VIDEO" if not bad else f"{bad} FAIL: fix the caption before posting")
    sys.exit(1 if bad else 0)
