"""Narration with Kokoro-82M, a free open-source neural TTS model (Apache-2.0), run locally with onnxruntime.

narrator: am_michael at 0.93 speed, light natural processing (set NARRATOR=bm_george, or a blend like "am_michael:0.6+am_fenrir:0.4") - formerly deepened with
          formants preserved, compressed and EQ'd like a close-mic voiceover
monster:  am_fenrir spoken slowly by the model, pitched down, doubled with a quiet whisper layer and echo

The model (~325 MB) is not in git: it downloads once from the kokoro-onnx GitHub release into
engine/kokoro/cache/ (gitignored). Pronunciation comes from the misaki US English dictionaries
(engine/kokoro/us_gold.json, us_silver.json, Apache-2.0), which is the phoneme set Kokoro was trained on.
"""
import json, os, re, subprocess, tempfile, urllib.request, wave
import numpy as np

SR = 44100
KSR = 24000
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "kokoro")
CACHE = os.path.join(HERE, "cache")
REL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"

# Narrator chain: a touch deeper with the formants kept (so it stays a natural voice, not a slowed tape),
# warm low end, presence, de-essing and compression for the close-mic "storyteller" sound used on Reels.
# Narrator chain (2026-12-09, user asked for a more natural voice): no pitch shifting (it caused the robotic edge),
# just gentle EQ, de-essing, light compression and a small room. Speed 0.93 = unhurried storyteller pace.
NARR_FX = ("highpass=f=70,equalizer=f=150:t=q:w=1:g=2,equalizer=f=3000:t=q:w=1.5:g=1.5,deesser,"
           "acompressor=threshold=-20dB:ratio=2.5:attack=8:release=150:makeup=2,aecho=0.8:0.25:35:0.05")
NARRATOR = os.environ.get("NARRATOR", "am_michael")

VOICES = {
    # kind: (kokoro voice, speed, ffmpeg post-processing)
    "narrator": (NARRATOR, float(os.environ.get("NARRATOR_SPEED", "0.93")), NARR_FX),
    # slowed in the model (natural slow speech), then pitched down with formants moved too (inhuman throat)
    "monster": ("am_fenrir", 0.8, "highpass=f=60,rubberband=pitch=0.8,equalizer=f=100:t=q:w=1:g=4,"
                                  "equalizer=f=2600:t=q:w=1.2:g=4,acompressor=threshold=-18dB:ratio=3:makeup=2,aecho=0.8:0.5:90|200:0.14|0.06,tremolo=f=5:d=0.10"),
    # 2026-12-16 06:55: clarity pass. Whisper missed "Warmer, kiddo" (monster, right after a sting) in 2 of 3 renders: the 90/200 ms
    # echo at 0.25/0.12 + deep tremolo smeared the consonants. Echo tails halved, tremolo 0.15->0.10, +4 dB presence at 2.6 kHz.
    # a real family member speaking (2026-12-16, Two Rings P2: Mom's warning must NOT sound like the monster). Natural female voice,
    # slightly slower and soft (a scared whisper-ish delivery via gentle high-shelf cut + light room), no pitch shifting.
    "mom": ("af_sarah", 0.88, "highpass=f=90,treble=g=-3:f=6000,acompressor=threshold=-20dB:ratio=2.5:makeup=2,aecho=0.8:0.3:25:0.12"),
    # a real DAD speaking (2026-12-16, Glass Pickle P3): the narrator is am_michael (male), so Dad's own whispered line needs a different,
    # older/deeper male voice or viewers can't tell narrator from Dad. am_onyx, a touch slower, soft high-shelf cut + small room, no pitch shift.
    "dad": ("am_onyx", 0.88, "highpass=f=80,treble=g=-4:f=5500,acompressor=threshold=-20dB:ratio=2.5:makeup=2,aecho=0.8:0.3:22:0.12"),
    # GRANDMA speaking (2026-12-16, Music Box P1): an older, softer female voice that is clearly not the narrator or Mom; af_nicole
    # (breathy) at a slow pace + the same soft family-member chain, no pitch shifting.
    "grandma": ("af_nicole", 0.84, "highpass=f=90,treble=g=-2:f=6000,acompressor=threshold=-20dB:ratio=2.5:makeup=3,aecho=0.8:0.3:25:0.12"),
    # GRANDPA speaking (2026-12-19, Pocket Watch P1): an older, warmer male voice clearly not the narrator (am_michael) or Dad
    # (am_onyx): a blend leaning on bm_george's age/gravel with am_onyx for an American feel, slow, soft family chain, no pitch shift.
    "grandpa": ("bm_george:0.6+am_onyx:0.4", 0.84, "highpass=f=75,treble=g=-4:f=5500,acompressor=threshold=-20dB:ratio=2.5:makeup=3,aecho=0.8:0.3:25:0.12"),
    # a big SISTER (2026-12-17, Top Bunk P1): young, light female voice (not Mom/Grandma/narrator), soft family chain, no pitch shift.
    "sister": ("af_bella", 0.9, "highpass=f=100,treble=g=-2:f=6500,acompressor=threshold=-20dB:ratio=2.5:makeup=2,aecho=0.8:0.3:22:0.12"),
    # a little BROTHER (2026-12-17, Door Gap P1: the thing in the hall uses his voice): Kokoro has no boy voice, so af_sky (the
    # youngest-sounding, lightest voice; kids are usually voiced by women) a touch quicker, thin and close (no room), no pitch shift.
    "brother": ("af_sky", 0.95, "highpass=f=140,treble=g=-1:f=7000,acompressor=threshold=-20dB:ratio=2.5:makeup=2,aecho=0.8:0.2:15:0.08"),
    # MIMIC (2026-12-25, Still On? P3): the thing answers in YOUR voice (the narrator's). Same model voice as the narrator, a touch slower,
    # thinner (highpass 180) and doubled by a 14 ms comb echo so it sounds almost right but hollow. No pitch shift (user rule).
    "mimic": (NARRATOR, 0.88, "highpass=f=180,equalizer=f=3000:t=q:w=1.5:g=2,acompressor=threshold=-20dB:ratio=2.5:makeup=2,aecho=0.8:0.55:14|31:0.35|0.15"),
    # GRANDPA MIMIC (2026-12-28, Fire Pit P1): the thing in the trees answers in GRANDPA's voice (not the narrator's): the grandpa
    # blend, a touch slower, thinned (highpass 170) and doubled by the mimic's 14/31 ms comb, plus a longer 140 ms outdoor slap so it
    # sounds far off between the trees. No pitch shift (user rule).
    "grandpa_mimic": ("bm_george:0.6+am_onyx:0.4", 0.8, "highpass=f=170,equalizer=f=3000:t=q:w=1.5:g=2,acompressor=threshold=-20dB:ratio=2.5:makeup=3,aecho=0.8:0.55:14|31|140:0.35|0.15|0.12"),
    # quiet breathy double just under the monster voice
    "whisper": ("af_nicole", 0.8, "rubberband=pitch=0.9,highpass=f=1400,aecho=0.6:0.5:60:0.3,volume=0.3"),
}

_sess = _voices = _vocab = _lex = None
_cache = {}

def _load():
    global _sess, _voices, _vocab, _lex
    if _sess is not None: return
    import onnxruntime as ort
    os.makedirs(CACHE, exist_ok=True)
    for f in ("kokoro-v1.0.onnx", "voices-v1.0.bin"):
        p = os.path.join(CACHE, f)
        if not os.path.exists(p):
            print("downloading", f, flush=True); urllib.request.urlretrieve(REL + f, p + ".part"); os.replace(p + ".part", p)
    _sess = ort.InferenceSession(os.path.join(CACHE, "kokoro-v1.0.onnx"), providers=["CPUExecutionProvider"])
    _voices = np.load(os.path.join(CACHE, "voices-v1.0.bin"))
    _vocab = json.load(open(os.path.join(HERE, "vocab_config.json")))["vocab"]
    _lex = json.load(open(os.path.join(HERE, "us_silver.json")))
    _lex.update(json.load(open(os.path.join(HERE, "us_gold.json"))))

# ------------------------------------------------------------------ text -> phonemes
# 2026-12-10 (user: "the words are sometimes wrong, fix it"). Found and fixed:
#  1. digits were silently DROPPED ("12 bare footprints" was read "bare footprints"): numbers, years, ordinals,
#     money, percents, "#1" and plain "11 PM" are now spoken in words;
#  2. heteronyms took the dictionary default ("close the door" as klOs, "I read it" as reed): context rules below;
#  3. unknown words were spelled letter by letter: now stem + suffix (-s/-ed/-ing/-er/-ly...) and hyphen splits first;
#  4. per-story fixes: a story dict may carry pron={"word": "phonemes"} (run.py loads it into PRON).
ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = {2: "twenty", 3: "thirty", 4: "forty", 5: "fifty", 6: "sixty", 7: "seventy", 8: "eighty", 9: "ninety"}
ORD = {"one": "first", "two": "second", "three": "third", "five": "fifth", "eight": "eighth", "nine": "ninth", "twelve": "twelfth"}
PRON = {}

def _num(n):
    n = int(n)
    if n < 20: return ONES[n]
    if n < 100:
        t, o = divmod(n, 10); return TENS[t] + ("" if o == 0 else " " + ONES[o])
    if n < 1000:
        h, r = divmod(n, 100); return ONES[h] + " hundred" + ("" if r == 0 else " " + _num(r))
    for div, name in ((10 ** 9, "billion"), (10 ** 6, "million"), (1000, "thousand")):
        if n >= div:
            a, r = divmod(n, div); return _num(a) + " " + name + ("" if r == 0 else " " + _num(r))

def _year(n):
    n = int(n)
    if 2000 <= n <= 2009: return _num(n)
    a, b = divmod(n, 100)
    return _num(a) + (" hundred" if b == 0 else (" oh " + ONES[b] if b < 10 else " " + _num(b)))

def _ordinal(n):
    w = _num(n).split(); last = w[-1]
    if last in ORD: w[-1] = ORD[last]
    elif last.endswith("y"): w[-1] = last[:-1] + "ieth"
    else: w[-1] = last + "th"
    return " ".join(w)

def _clock(m):
    h, mm = int(m.group(1)), int(m.group(2))
    words = _num(h) + " " + ("o'clock" if mm == 0 and not m.group(3) else ("" if mm == 0 else ("oh " + _num(mm) if mm < 10 else _num(mm))))
    ap = m.group(3)
    return re.sub(r"\s+", " ", words + (" " + " ".join(ap.replace(".", "").upper()) if ap else "")).strip()

def _numbers(t):
    # 2026-12-27 19:29: the optional "\s*" used to swallow the space after a bare time ("9:40 to 3:12" -> "nine fortyto three twelve");
    # the space is now only taken together with an AM/PM suffix (\b after am/pm so "9:40 amazing" stays a bare time).
    t = re.sub(r"\b(\d{1,2}):(\d{2})(?:\s*(AM|PM|am|pm|a\.m\.|p\.m\.)(?![A-Za-z]))?", _clock, t)
    t = re.sub(r"\b(\d{1,2})\s*(AM|PM|am|pm)\b", lambda m: _num(m.group(1)) + " " + " ".join(m.group(2).upper()), t)
    t = re.sub(r"\$(\d[\d,]*)(?:\.(\d\d))?", lambda m: _num(m.group(1).replace(",", "")) + " dollars" + (" and " + _num(m.group(2)) + " cents" if m.group(2) and int(m.group(2)) else ""), t)
    t = re.sub(r"(\d+(?:\.\d+)?)\s*%", lambda m: m.group(1) + " percent", t)
    t = re.sub(r"#\s*(\d+)", lambda m: "number " + _num(m.group(1)), t)
    t = re.sub(r"\b(\d+)(st|nd|rd|th)\b", lambda m: _ordinal(m.group(1)), t)
    t = re.sub(r"\b(1[1-9]\d\d|20\d\d)s\b", lambda m: _year(m.group(1)) .rstrip() + "s", t)   # the 1990s
    t = re.sub(r"\b(?:in|of|since|from|year|summer|winter|spring|fall|until|by)\s+(1[1-9]\d\d|20\d\d)\b",
               lambda m: m.group(0)[:-4] + _year(m.group(1)), t, flags=re.I)
    # bare years: "Driveway 2026" / "it was 1999" -> twenty twenty six / nineteen ninety nine, unless a counted noun follows ("1500 people")
    t = re.sub(r"\b(19\d\d|20\d\d)\b(?![,.]\d)(?!\s+(?:[A-Za-z]+s|feet|foot|km|kg|lb|mph|percent|degrees?)\b)", lambda m: _year(m.group(1)), t)
    t = re.sub(r"\b(\d+)\.(\d+)\b", lambda m: _num(m.group(1)) + " point " + " ".join(ONES[int(c)] for c in m.group(2)), t)
    t = re.sub(r"\b(\d+)-(\d+)\b", lambda m: _num(m.group(1)) + " to " + _num(m.group(2)), t)
    t = re.sub(r"\b\d{1,3}(?:,\d{3})+\b", lambda m: _num(m.group(0).replace(",", "")), t)
    t = re.sub(r"\b\d+\b", lambda m: _num(m.group(0)), t)
    return t

def clean(text):
    t = text.replace("*", "").replace("|", " ")
    for ab, full in (("Dr", "Doctor"), ("Mr", "Mister"), ("Mrs", "Missus"), ("Ms", "Miz"), ("St", "Saint")):   # no full-stop pause after titles
        t = re.sub(r"\b" + ab + r"\.\s+(?=[A-Z])", full + " ", t)
    t = _numbers(t)
    t = t.replace("...", "…").replace("&", " and ")
    return re.sub(r"\s+", " ", t).strip()

# names and words the dictionaries miss
EXTRA = {"makes": "mˈAks", "takes": "tˈAks", "wakes": "wˈAks", "bakes": "bˈAks", "sundays": "sˈʌndˌAz", "mondays": "mˈʌndˌAz", "tuesdays": "tˈuzdˌAz", "wednesdays": "wˈɛnzdˌAz", "thursdays": "θˈɜɹzdˌAz", "fridays": "fɹˈIdˌAz", "saturdays": "sˈæɾəɹdˌAz", "headlight": "hˈɛdlˌIt", "headlights": "hˈɛdlˌIts", "ferris": "fˈɛɹɪs", "firework": "fˈIəɹwˌɜɹk", "fireworks": "fˈIəɹwˌɜɹks", "jay": "ʤˈA", "kiddo": "kˈɪdO", "tv": "tˌivˈi", "voted": "vˈOɾᵻd", "opens": "ˈOpənz", "honks": "hˈɑŋks", "snoring": "snˈɔɹɪŋ", "puts": "pˈʊts", "opened": "ˈOpənd", "unlocks": "ʌnlˈɑks",
         # 2026-12-18 09:40 UTC seasonal pass: these were spelled out letter by letter (S-A-N-T-A) - Santa's Note #48 / New Year's Eve
         "santa": "sˈæntə", "santas": "sˈæntəz", "lang": "lˈæŋ",
         # 2026-12-25 14:40 UTC: -ted past tenses the guesser had to build (Still On? P4 "wanted")
         "wanted": "wˈɑntᵻd", "counted": "kˈWntᵻd", "waited": "wˈAɾᵻd", "hunted": "hˈʌntᵻd",
         # 2026-12-25 16:29 UTC: Whiteout P1, the guesser doubled the i in "buries" (bˈɛɹiiz)
         "buries": "bˈɛɹiz", "buried": "bˈɛɹid", "carrying": "kˈɛɹiɪŋ", "tugs": "tˈʌɡz", "tugged": "tˈʌɡd", "untie": "ʌntˈI"}
# 2026-12-31 05:40 UTC: "pockets" was a stem guess at every DRY check (right, but noisy); confirmed by ear-free check (pocket + s, z after t = s)
# and fixed here with the other verb forms of pocket, so the GUESSED list stays short enough to read every word in it.
EXTRA.update({"pockets": "pˈɑkəts", "pocketed": "pˈɑkəɾᵻd", "pocketing": "pˈɑkəɾɪŋ", "jigsaw": "ʤˈɪɡsˌɔ", "jigsaws": "ʤˈɪɡsˌɔz"})
EXTRA.update({"selfie": "sˈɛlfi", "selfies": "sˈɛlfiz", "photobomb": "fˈoʊɾoʊbˌɑm", "photobombed": "fˈoʊɾoʊbˌɑmd"})   # 2026-12-31 09:29: Selfies #113 (selfies was GUESSED)
EXTRA.update({"suitcases": "sˈutkˌAsɪz"})   # 2026-12-31 12:29: Suitcase #114 (GUESSED form was right; pinned so it never drifts)
# FORCE beats the lexicon (EXTRA only fills gaps). 2026-12-16 18:45 UTC: solstice was sˈOlstəs (British "sole"), US says "sol".
FORCE = {"solstice": "sˈɑlstɪs", "solstices": "sˈɑlstɪsᵻz"}

def _entry(e, pos=None):
    if isinstance(e, dict):
        if pos:
            for k in pos:
                if e.get(k): return e[k]
        return e.get("DEFAULT") or next(iter(e.values()))
    return e

# heteronyms: pick the reading from the neighbouring words (no tagger available offline)
SUBJ = {"i", "you", "we", "they", "he", "she", "it", "dad", "mom", "who", "grandma", "grandpa", "nobody", "someone", "something"}
INV_AUX = {"do", "does", "did", "will", "would", "can", "could", "should", "shall", "may", "might", "let", "make", "makes", "made", "help", "watch", "won't", "don't", "didn't", "can't"}
OBJ = {"me", "him", "her", "us", "them"}
_PREV2 = [""]  # word two back, set by phonemize() for rules that need it
AUX = {"to", "will", "would", "can", "could", "should", "must", "don't", "didn't", "won't", "can't", "please", "let", "never", "just", "slowly", "quickly"}
DET = {"the", "a", "your", "his", "her", "my", "their", "its", "it", "them", "him", "me", "us", "that", "this", "every", "up", "in", "behind", "off"}
LIVE_ADJ_NEXT = {"camera", "cameras", "feed", "stream", "streams", "wire", "wires", "broadcast", "footage", "bait", "audience", "music",
                 "tv", "show", "video", "call", "chat", "round", "rounds", "ammo", "coals", "coal", "oak", "on", "map", "update", "updates"}
LIVES_NOUN_PREV = {"their", "our", "your", "my", "his", "her", "its", "whose", "nine", "two", "three", "many", "saved", "save", "saves",
                   "risk", "risked", "own", "the", "ruined", "changed", "real", "past", "other", "both", "all", "whole", "entire", "of"}
PAST = {"had", "has", "have", "i've", "you've", "we've", "they've", "was", "were", "been", "already", "is", "are"}

VERB_S_NEXT = {"up", "open", "off", "down", "apart", "it", "itself", "the", "his", "her", "its", "my", "your", "through", "around", "back", "a"}
NOUN_S_PREV = {"the", "a", "her", "his", "my", "your", "cold", "strong", "high", "icy", "north", "winter", "these", "those", "in", "of", "with", "no", "happy", "real"}

DOVE_VERB_NEXT = {"into", "under", "off", "behind", "out", "for", "down", "back", "through", "toward", "towards", "after", "across", "beneath", "below", "in"}
CLOSE_SUBJ_PL = {"fingers", "hands", "arms", "jaws", "teeth", "lids", "eyelids", "curtains", "blinds", "gates", "walls", "they", "doors", "lips"}

def _hetero(lw, prev, nxt):
    if lw == "read":
        # 2026-12-18 17:45 UTC: inverted questions / causatives ("Will you read it?", "Did Mom read the note?", "let her read it",
        # "make you read") were read as the past (red) because the subject sits right before "read" -> present after aux + subject
        if prev in SUBJ | OBJ and _PREV2[0] in AUX | INV_AUX: return None
        if prev in PAST or nxt in {"it", "that", "the", "page", "aloud", "out"} and prev in SUBJ: return ["VBD"]
        return None
    if lw == "close":
        if prev in AUX or prev in SUBJ or nxt in DET or prev in {"door", "doors", "eyes"}: return ["VERB"]
        # 2026-12-23 13:40 UTC (voice_audit): "her fingers close around mine" (Palm Circles #62) was read as the adjective klOs.
        # A plural body-part / thing subject, or a motion particle after it, makes it the verb klOz; "close to" stays klOs.
        if prev in CLOSE_SUBJ_PL or nxt in {"around", "over", "behind", "tight", "slowly", "shut", "softly", "together"}: return ["VERB"]
        return None
    if lw in ("closes", "closed", "closing"): return None
    if lw == "live":  # 2026-12-11 21:55 UTC: verb unless it's the adjective (a live camera, it's live, go live on air)
        if nxt in LIVE_ADJ_NEXT or prev in {"a", "is", "was", "are", "were", "it's", "go", "goes", "went", "going", "gone", "being"}: return None
        return ["VERB"]
    if lw == "tear":
        if nxt in {"up", "open", "off", "down", "apart", "it", "the", "through", "out"} or prev in AUX: return ["VERB"]
        return None
    if lw == "wind":  # 2026-12-16 13:45 UTC: sentence-initial imperative "Wind the music box." was read as the weather (wInd)
        if nxt in {"up", "down"} or prev in AUX or prev in SUBJ: return ["VERB"]
        if prev == "" and nxt in DET | {"back", "a"}: return ["VERB"]
        return None
    if lw in ("minute",):
        if prev in {"a", "one", "every", "the", "last", "next", "each", "per"} or nxt in {"later", "ago"}: return ["DEFAULT"]
        return None
    if lw in ("object", "record", "present", "content", "desert", "project", "subject", "refuse", "permit"):
        # 2026-12-30 20:40 UTC: sentence-initial imperatives ("Present it now.", "Record the tap.", "Project the light.") were read as
        # the noun (PREZ-ent, REK-ord): nothing before + an object right after makes it the verb.
        if prev == "" and nxt in DET | OBJ | {"it", "them", "this", "that"}: return ["VERB"]
        return ["VERB"] if (prev in AUX or prev in SUBJ) else None
    if lw == "lives":  # 2026-12-11 21:55 UTC: "No one lives out here" was read as the noun (lIvz); noun only after owners/numbers
        return None if prev in LIVES_NOUN_PREV else ["VERB"]
    # 2026-12-11 17:40 UTC heteronym pass (test sentences in README "Function words + heteronyms")
    if lw == "wound":  # past of wind (wound the music box / wound up) vs injury (the wound)
        if prev in SUBJ or prev in {"was", "were", "got", "had", "been", "be", "is", "and", "then"} or nxt in {"up", "around", "round", "through", "its", "his", "her", "their", "the", "back", "down", "tight"}: return ["VBD"]
        return None
    if lw == "use":
        return ["NOUN"] if prev in {"no", "any", "the", "what's", "of", "much", "good", "in", "for"} else None
    if lw == "excuse":
        return ["NOUN"] if prev in {"an", "the", "no", "my", "his", "her", "your", "good", "every", "their", "one"} else None
    if lw == "dove":
        # 2026-12-29 05:45 UTC: "the ball dove into the pool" read as the bird (dUv): a motion particle after it makes it the verb
        return ["VERB"] if (prev in SUBJ or prev in {"and", "then", "just"} or nxt in DOVE_VERB_NEXT) else None
    if lw == "bow":  # 2026-12-16 13:45 UTC: the gesture noun ("take a bow", "a deep bow", "bow to") rhymes with cow too
        if prev in {"deep", "low", "polite", "slight", "quick", "stiff", "formal", "final"} or nxt in {"to", "before"}: return ["VERB"]
        if prev == "a" and nxt == "": return ["VERB"]
        return ["VERB"] if (nxt in {"your", "his", "her", "their", "its", "my", "our", "down", "low"} or prev in AUX or prev in SUBJ) else None
    if lw == "row":  # 2026-12-16 18:45 UTC: the argument ("had a row", "a row with Mom") rhymes with cow; seats/rows stay "roe"
        if prev == "a" and nxt in {"about", "with", "over", ""} or prev in {"blazing", "huge", "big", "massive"}: return ["ARG"]
        return None
    if lw == "bass": return ["ADJ"]
    return None

# function words the way misaki (Kokoro's own phonemizer) reads them: "a" = ɐ not the letter A, "the" = ðə before
# consonants, "to" = tə/tʊ. Without this the narrator said "ay" and "thee" in every line, which sounds read-aloud.
VOWEL_PH = set("aeiouɑɔəɛɪʊʌæAIOWYɐɜ")
def _starts_vowel(w):
    if not w: return False
    p = _lookup(w) or EXTRA.get(w.lower())
    if p:
        s = p.lstrip("ˈˌ")
        return bool(s) and s[0] in VOWEL_PH
    return w[0].lower() in "aeio"

def _function(tok, prev, nxt):
    lw = tok.lower()
    if tok == "A" and nxt == "m": return "ˌA"   # "A M" from 2:14 AM is the letter, not the article (2026-12-11 18:45 fix)
    if lw == "a":
        if nxt and prev not in {"plan", "vitamin", "grade", "letter", "option", "door", "side", "part", "type"}: return "ɐ"
        return "ˈA"
    if lw == "an" and nxt: return "ɐn"
    if lw == "the" and nxt: return "ði" if _starts_vowel(nxt) else "ðə"
    if lw == "to" and nxt: return "tʊ" if _starts_vowel(nxt) else "tə"
    if lw == "used" and nxt == "to": return "jˈust"
    if lw == "does" and prev in {"the", "two", "three", "few", "some", "deer"}: return "dˈOz"
    if lw == "lead" and (prev in {"pencil", "of", "heavy"} or nxt in {"pipe", "paint", "weight", "pencil"}): return "lˈɛd"
    return None

# 2026-12-29 10:45 UTC: "-ies"/"-ied" on a "-y" base doubled the vowel ("carries" kˈɛɹiiz, "tries" tɹˈIiz, "puppies" pˈʌpiiz):
# the base already ends in its i/I sound, so only z/d is added (kˈɛɹiz, tɹˈIz, kˈɛɹid, tɹˈId).
def _ies(b, end):
    if b.endswith("i"): return b + end[-1]
    if b[-1:] in "IA": return b + end[-1]
    return b + end
SUFFIX = [("ies", lambda b: _ies(b, "iz"), "y"), ("es", None, ""), ("s", None, ""), ("ed", None, ""), ("ied", lambda b: _ies(b, "id"), "y"),
          ("ing", lambda b: b + "ɪŋ", ""), ("ing", lambda b: b + "ɪŋ", "e"), ("ed", None, "e"), ("er", lambda b: b + "əɹ", ""),
          ("ly", lambda b: b + "li", ""), ("ness", lambda b: b + "nəs", ""), ("y", lambda b: b + "i", "")]

def _plural(base):
    return base + ("ɪz" if base[-1] in "szʃʒʧʤ" else "s" if base[-1] in "ptkfθ" else "z")
def _past(base):
    return base + ("ᵻd" if base[-1] in "td" else "t" if base[-1] in "pkfsʃʧθ" else "d")

def _lookup(w, pos=None):
    for k in (w, w.lower(), w.capitalize(), w.upper() if len(w) <= 3 else None):
        if k and k in _lex and _entry(_lex[k], pos): return _entry(_lex[k], pos)
    return None

def _word(w, prev="", nxt=""):
    lw = w.lower()
    if lw in PRON: return PRON[lw]
    if lw in FORCE: return FORCE[lw]
    if lw in ("tears", "winds"):  # 2026-12-18 09:40 UTC: 3rd-person verbs read as the nouns ("she tears the paper" = teers)
        if prev in SUBJ or prev in AUX or (nxt in VERB_S_NEXT and prev not in NOUN_S_PREV):
            return "tˈɛɹz" if lw == "tears" else "wˈIndz"
    # 2026-12-18 16:45 UTC: "bowed his head" was read as bˈOd (bow-tie); "tried to console her" as the noun (KON-sole)
    if lw in ("bowed", "bowing", "bows") and (nxt in {"his", "her", "their", "its", "my", "your", "our", "low", "down", "to", "deeply", "slightly", "politely"} or prev in SUBJ or prev in AUX):
        return {"bowed": "bˈWd", "bowing": "bˈWɪŋ", "bows": "bˈWz"}[lw]
    if lw in ("console", "consoled", "consoling") and (prev in AUX or prev in SUBJ or nxt in {"her", "him", "them", "me", "us", "you", "himself", "herself", "myself"}):
        return {"console": "kənsˈOl", "consoled": "kənsˈOld", "consoling": "kənsˈOlɪŋ"}[lw]
    # 2026-12-29 05:45 UTC: "Do not object." read as the noun (OB-ject); "Polish the boots." read as the nationality (POH-lish)
    if lw in ("object", "objects", "objected") and (prev in AUX or prev in SUBJ or prev in {"not", "never", "i'd", "you'd"}):
        return {"object": "əbʤˈɛkt", "objects": "əbʤˈɛkts", "objected": "əbʤˈɛktᵻd"}[lw]
    if lw == "polish" and (nxt in DET or prev in AUX or prev in SUBJ or prev in {"floor", "nail", "shoe", "silver", "boot"}):
        return "pˈɑlɪʃ"
    h = _hetero(lw, prev, nxt)
    if h == ["ARG"]: return "ɹˈW"  # row = argument
    if h is None and lw not in HETERO_HANDLED: h = _pos_guess(lw, prev, nxt)
    p = _lookup(w, h)
    if p: return p
    if lw in EXTRA: return EXTRA[lw]
    if lw.endswith("'s"):
        base = _word(w[:-2])
        if base: return _plural(base)
    if "-" in w:
        parts = [_word(x) for x in w.split("-") if x]
        if parts and all(parts): return " ".join(parts)
    # stem + suffix (doubled consonants too: stopped, running)
    for suf, fn, add in SUFFIX:
        if lw.endswith(suf) and len(lw) - len(suf) >= 2:
            stem = lw[:-len(suf)] + add
            cands = [stem] + ([stem[:-1]] if len(stem) > 2 and stem[-1] == stem[-2] else [])
            for c in cands:
                b = _lookup(c)
                if b:
                    r = fn(b) if fn else (_past(b) if suf == "ed" else _plural(b))
                    _guess(lw, r, f"{c}+{suf}"); return r
    # compound words the dictionary misses (Pinecrest = pine + crest): second part gets secondary stress
    for i in range(3, len(lw) - 2):
        a, b = _lex.get(lw[:i]), _lex.get(lw[i:])
        if a and b and _entry(a) and _entry(b):
            r = _entry(a) + _entry(b).replace("ˈ", "ˌ")
            _guess(lw, r, f"{lw[:i]}+{lw[i:]}"); return r
    return None

# 2026-12-29 08:45 UTC: generic noun/verb pick for the ~270 lexicon words that carry a VERB reading next to a DEFAULT/NOUN/ADJ one
# (separate, estimate, house, moped, contract, conduct, contest, alternate...). Before, every one of them was read with DEFAULT
# whatever the sentence: "Separate the cards" = the adjective (SEP-rit), "They house us" = the noun (hows), "He moped" = the bike,
# "a rough estimate" = the verb. Words with their own rule in _hetero/_word are left alone (HETERO_HANDLED).
HETERO_HANDLED = {"read", "close", "closes", "closed", "closing", "live", "lives", "tear", "tears", "wind", "winds", "minute", "object",
                  "objects", "record", "present", "content", "desert", "project", "subject", "refuse", "permit", "wound", "use",
                  "excuse", "dove", "bow", "bows", "row", "bass", "console", "polish", "lead", "leads", "does"}
NOUN_PREV = {"a", "an", "the", "my", "your", "his", "her", "our", "their", "its", "this", "that", "every", "each", "no", "one",
             "rough", "first", "last", "best", "new", "old", "big", "little", "whole", "own", "another"}
ADJ_PREV = {"so", "very", "too", "more", "most", "is", "was", "are", "were", "seemed", "looked", "felt", "two", "three", "four"}
def _pos_guess(lw, prev, nxt):
    e = _lex.get(lw)
    if not isinstance(e, dict) or not ({"VERB", "NOUN", "ADJ"} & set(e)): return None
    if prev in AUX or prev in SUBJ or prev in {"and", "then", "not"} or (prev == "" and nxt in DET):
        return ["VERB", "DEFAULT"]  # words like estimate/deliberate keep the verb as DEFAULT
    if prev in NOUN_PREV:
        return ["NOUN", "ADJ", "DEFAULT"] if "NOUN" in e else (["ADJ", "DEFAULT"] if "ADJ" in e else ["DEFAULT"])
    if prev in ADJ_PREV and "ADJ" in e: return ["ADJ"]
    return None

MISSING = []
# words NOT in the dictionary that we built from a stem+suffix or a compound split (2026-12-11 21:50 UTC): these are where
# "the words are sometimes wrong" comes from (e.g. a bad compound split), so run.py's DRY voice check lists them for a human-style
# look, and voice_audit.py sweeps every story. Fix a wrong one with EXTRA (global) or pron= (one story).
GUESSED = {}
def _guess(w, ph, how):
    GUESSED.setdefault(w, (ph, how))

CLAUSE_PARTICLES = {"in", "on", "up", "down", "off", "out", "through", "by", "over", "back", "along", "inside", "outside"}

def phonemize(text):
    _load()
    out = []
    toks = re.findall(r"[A-Za-z]+(?:[-'][A-Za-z]+)*|[.,!?;:…—]", text)
    words = [t.lower() for t in toks]
    for i, tok in enumerate(toks):
        if not tok[0].isalpha():
            out.append(tok); continue
        prev = words[i - 1] if i and toks[i - 1][0].isalpha() else ""
        nxt = words[i + 1] if i + 1 < len(toks) and toks[i + 1][0].isalpha() else ""
        _PREV2[0] = words[i - 2] if i > 1 and toks[i - 2][0].isalpha() and prev else ""
        p = None if tok.lower() in PRON else _function(tok, prev, nxt)
        if p is None: p = _word(tok, prev, nxt)
        if p is None:  # 2026-12-26: generic contractions ("why'd", "how'll", "where've"): base word + the clitic sound
            m = re.fullmatch(r"([A-Za-z]+)'(d|ll|ve|re|s)", tok)
            if m:
                b = _word(m.group(1), prev, nxt)
                if b and "ˈ" not in b: b = b.replace("ˌ", "ˈ", 1)   # a contraction carries the word's own stress
                if b: p = b + {"d": "d", "ll": "l", "ve": "v", "re": "ɹ", "s": "z"}[m.group(2).lower()]; _guess(tok.lower(), p, "contraction")
        # 2026-12-29 09:45 UTC: a particle that ENDS a clause ("Do I let it in... or keep it shut?", "Lie down.", "Hold on.") is
        # stressed in speech; the dictionary gave the unstressed function-word reading (ɪn / ˌɔn / dˌWn), so the vote line
        # swallowed its key word. Before punctuation or at the end, promote it to primary stress. "in the house" is unchanged.
        if p and tok.lower() in CLAUSE_PARTICLES and prev and (i + 1 >= len(toks) or not toks[i + 1][0].isalpha()) and "ˈ" not in p:
            p = p.replace("ˌ", "ˈ", 1) if "ˌ" in p else re.sub(r"([aeiouæɑɐɒɔəɛɜɪʊʌAEIOUWY])", r"ˈ\1", p, count=1)
        if p is None:  # spell it out letter by letter as a last resort, and remember it so run.py can refuse to render
            p = " ".join(_entry(_lex.get(c.upper(), "")) or "" for c in tok)
            print("voice: no pronunciation for", repr(tok), flush=True); MISSING.append(tok)
        out.append(" " + p)
    s = "".join(out).strip()
    return "".join(c for c in s if c in _vocab)

def transcript(text):
    """What the narrator will actually say, for checking: cleaned words + phonemes."""
    t = clean(text); return t, phonemize(t)

# ------------------------------------------------------------------ synthesis
def _kokoro(text, voice, speed):
    _load()
    ph = phonemize(text)
    toks = [_vocab[c] for c in ph][:510]
    if "+" in voice:   # blended voice, e.g. "am_michael:0.6+am_fenrir:0.4"
        vec = sum(_voices[p.split(":")[0]] * float(p.split(":")[1]) for p in voice.split("+"))
    else:
        vec = _voices[voice]
    style = vec[len(toks) - 1]
    names = [i.name for i in _sess.get_inputs()]
    tok_name = "tokens" if "tokens" in names else "input_ids"
    feed = {tok_name: np.array([[0, *toks, 0]], dtype=np.int64), "style": style.astype(np.float32),
            "speed": np.array([speed], dtype=np.float32)}
    return np.asarray(_sess.run(None, feed)[0]).ravel().astype(np.float32)

def _render(text, kind, speed=None):
    v, sp, af = VOICES[kind]
    a = _kokoro(text, v, speed or sp)
    with tempfile.TemporaryDirectory() as td:
        i, o = os.path.join(td, "i.wav"), os.path.join(td, "o.wav")
        with wave.open(i, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(KSR)
            w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", i, "-af", af, "-ac", "1", "-ar", str(SR), o], check=True)
        with wave.open(o) as w:
            a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768
    nz = np.where(np.abs(a) > 0.01)[0]
    if len(nz): a = a[max(0, nz[0] - 400): nz[-1] + int(0.25 * SR)]
    return a

# DELIVERY (2026-12-12 01:45 UTC): a storyteller is not one flat pace. The hook is read a touch quicker (it must land inside
# the first ~2 s) and the line right after a "..." (the reveal) a touch slower and heavier. film2.plan() passes these.
HOOK_SPEED = float(os.environ.get("HOOK_SPEED", "1.0"))
REVEAL_SPEED = float(os.environ.get("REVEAL_SPEED", "0.86"))

def speak(text, kind="narrator", speed=None):
    """Return mono float audio at 44.1 kHz for the caption text (speed=None = the voice's default pace)."""
    text = clean(text)
    key = (text, kind, speed)
    if key not in _cache:
        own = ("monster", "mom", "dad", "grandma", "grandpa", "sister", "brother", "mimic")   # kinds with their own voice + pace
        a = _render(text, kind if kind in own else "narrator", speed if kind not in own else None)
        if kind == "monster":
            b = _render(text, "whisper")
            m = np.zeros(max(len(a), len(b))); m[:len(a)] += a; m[:len(b)] += b; a = m
        _cache[key] = a / (np.abs(a).max() or 1) * 0.8
    return _cache[key]

def dur(text, kind="narrator"):
    return len(speak(text, kind)) / SR


def radio(a, seed=3):
    """Make a line sound like it comes out of a cheap walkie-talkie speaker: band-pass ~350-2800 Hz, soft clipping,
    a thin hiss bed and a few crackles. Used by film2 for say= shots with radio=True."""
    import numpy as _np
    n = len(a); f = _np.fft.rfftfreq(n, 1 / SR); X = _np.fft.rfft(a)
    X *= 1 / (1 + (350 / _np.maximum(f, 1)) ** 4) / (1 + (f / 2800) ** 4)
    y = _np.fft.irfft(X, n); y = _np.tanh(y / (_np.abs(y).max() or 1) * 2.2)
    rng = _np.random.default_rng(seed)
    # hiss + crackle go through the same speaker band (white hiss sounded harsh: full-band noise up to 20 kHz on the spectrogram)
    hz = rng.standard_normal(n) * 0.018 + (rng.random(n) > 0.9993) * rng.standard_normal(n) * 0.2
    H = _np.fft.rfft(hz) / (1 + (500 / _np.maximum(f, 1)) ** 4) / (1 + (f / 3200) ** 4)
    y += _np.fft.irfft(H, n)
    return y / (_np.abs(y).max() or 1) * 0.8

def muffled(a, depth=1.0):
    """A line heard from UNDER the bed / behind a door (2026-12-23 05:29, The Last Line #63): no radio band, no hiss. Wood and
    mattress eat the highs (gentle 2-pole low-pass ~1.6 kHz), a little low-mid body boost (~250 Hz, the box resonance), and a
    short dark early reflection 7 ms (the floor gap). Keeps 300-1500 Hz intact so whisper/eyescheck still hear every word.
    depth 0..1 blends dry -> muffled. Used by film2 for say= shots with muffle=True (or muffle=0.6)."""
    import numpy as _np
    n = len(a); f = _np.fft.rfftfreq(n, 1 / SR); X = _np.fft.rfft(a)
    lp = 1 / (1 + (f / 1600) ** 4) ** 0.5
    body = 1 + 0.6 * _np.exp(-((f - 250) / 120) ** 2)
    hp = 1 / (1 + (90 / _np.maximum(f, 1)) ** 4) ** 0.5
    y = _np.fft.irfft(X * lp * body * hp, n)
    d = int(0.007 * SR); r = _np.zeros(n); r[d:] = y[:-d] * 0.35 if d < n else 0
    y = y + r
    y = depth * y / (_np.abs(y).max() or 1) + (1 - depth) * a / (_np.abs(a).max() or 1)
    return y / (_np.abs(y).max() or 1) * 0.8
