"""Sweep every story line (plus captions-free story text) for words the narrator GUESSES (not in the dictionary).
`cd workshop && python3 engine/voice_audit.py` -> prints each guessed word once with its phonemes and how it was built.
A wrong guess goes into voice.EXTRA (global fix) or a story's pron= (one story)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import voice
from stories import STORIES
voice.GUESSED.clear()
for S in STORIES:
    voice.PRON.clear(); voice.PRON.update({k.lower(): v for k, v in S.get("pron", {}).items()})
    for sh in S["shots"]:
        for k in ("hook", "text", "say"):
            if sh.get(k): voice.phonemize(voice.clean(sh[k]))
for w, (ph, how) in sorted(voice.GUESSED.items()):
    print(f"{w:18s} {ph:24s} {how}")
print(len(voice.GUESSED), "guessed words;", len(voice.MISSING), "spelled out")

# heteronyms: every word whose dictionary entry has more than one reading, with its context and the reading we chose
import re
print("\nHETERONYMS (dictionary has several readings; check the chosen one fits the sentence):")
seen = set()
for S in STORIES:
    for sh in S["shots"]:
        for k in ("hook", "text", "say"):
            if not sh.get(k): continue
            said = voice.clean(sh[k])
            toks = re.findall(r"[A-Za-z]+(?:[-'][A-Za-z]+)*|[.,!?;:…—]", said)
            words = [t.lower() for t in toks]
            for i, tok in enumerate(toks):
                lw = tok.lower(); e = voice._lex.get(lw)
                if not isinstance(e, dict) or lw in voice.PRON or lw in voice.EXTRA: continue
                if len(set(v.replace("ˈ", "").replace("ˌ", "") for v in e.values() if v)) < 2: continue  # stress-only variants: skip
                prev = words[i - 1] if i and toks[i - 1][0].isalpha() else ""
                nxt = words[i + 1] if i + 1 < len(toks) and toks[i + 1][0].isalpha() else ""
                if voice._function(tok, prev, nxt) is not None: continue
                ph = voice._word(tok, prev, nxt)
                key = (lw, prev, nxt)
                if key in seen: continue
                seen.add(key)
                print(f"  {lw:10s} {ph:12s} ...{prev} [{tok}] {nxt}...   ({S['slug']})   options: {dict((k, v) for k, v in e.items() if v)}")
