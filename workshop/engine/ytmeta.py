#!/usr/bin/env python3
"""ytmeta.py - build the YouTube upload fields for a Reel, the same way every time.

    python3 engine/ytmeta.py <NN-name-partK> "<YouTube title incl. #shorts>" "<first comment>" [extra,tags]

Reads captions/<NN-name-partK>.txt and prints JSON with title, description,
tags, category_id, made_for_kids, privacy_status, ready to pass to
youtube_upload_video. Description = first comment (line 1), the caption body
without its comment-ask line and without its hashtag line, the AI-voice note,
then 3 hashtags incl. #shorts (seasonal tag swapped in when the caption has one).
Checks: title ends with #shorts and is under 70 chars, first comment present,
no Instagram-only phrasing ("link in bio", "comment below" ask line) left in.
Exit 1 with the problems listed if a check fails.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CAP = os.path.join(HERE, "..", "captions")
BASE_TAGS = ["scary story", "horror story", "scary stories", "pov horror", "creepy"]


def build(slug, title, first, extra=()):
    path = os.path.join(CAP, slug + ".txt")
    text = open(path, encoding="utf-8").read().strip()
    paras = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    hashtags = [p for p in paras if all(w.startswith("#") for w in p.split())]
    body = [p for p in paras if p not in hashtags and not p.lower().startswith("comment one word")]
    captags = re.findall(r"#\w+", " ".join(hashtags))
    seasonal = next((t for t in captags if t.lower() not in
                     ("#scarystories", "#horrorstories", "#pov", "#creepy")), None)
    tags3 = ["#scarystories", "#christmashorror" if seasonal and "christmas" in seasonal.lower()
             else (seasonal or "#horrorstories"), "#shorts"]
    desc = "\n\n".join([first.strip()] + body + ["Narrated with an AI voice. Original content.", " ".join(tags3)])
    tags = BASE_TAGS + [t for t in extra if t]
    if seasonal and "christmas" in seasonal.lower():
        tags += ["christmas eve scary story", "christmas horror"]
    problems = []
    if not title.rstrip().endswith("#shorts"):
        problems.append("title must end with #shorts")
    if len(title) >= 70:
        problems.append(f"title is {len(title)} chars (need < 70)")
    if len(first.strip()) < 20:
        problems.append("first comment missing/too short")
    if re.search(r"link in bio", desc, re.I):
        problems.append("Instagram-only phrase in description")
    return {"title": title, "description": desc, "tags": tags, "category_id": "24",
            "made_for_kids": False, "privacy_status": "public"}, problems


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print(__doc__)
        sys.exit(2)
    extra = sys.argv[4].split(",") if len(sys.argv) > 4 else ()
    meta, problems = build(sys.argv[1], sys.argv[2], sys.argv[3], extra)
    print(json.dumps(meta, indent=1, ensure_ascii=False))
    if problems:
        print("YTMETA PROBLEMS: " + "; ".join(problems), file=sys.stderr)
        sys.exit(1)
    print("YTMETA OK", file=sys.stderr)
