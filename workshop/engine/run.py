import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
# line-buffer stdout/stderr so `nohup ... > render.log` shows progress while rendering
try:
    sys.stdout.reconfigure(line_buffering=True); sys.stderr.reconfigure(line_buffering=True)
except Exception:
    pass
from stories import STORIES
# 2026-12-26 10:29: ALT=<dict name in stories.py> (e.g. ALT=SLED7_TELL) swaps in a prepped vote branch for the story with the
# same slug + part, for DRY voice checks, stills and renders, without editing STORIES.
if os.environ.get("ALT"):
    import stories as _st
    _alt = getattr(_st, os.environ["ALT"])
    _key = (_alt["slug"], _alt.get("part", 1))
    # 2026-12-27 07:29: a prepped next Part that is not in STORIES yet (e.g. ALT=SLED9) is ADDED instead of silently doing nothing
    if any((S["slug"], S.get("part", 1)) == _key for S in STORIES):
        STORIES = [_alt if (S["slug"], S.get("part", 1)) == _key else S for S in STORIES]
        print("ALT: %s swapped in for %s part %s" % (os.environ["ALT"], _key[0], _key[1]))
    else:
        STORIES = list(STORIES) + [_alt]
        print("ALT: %s added as %s part %s (not in STORIES yet)" % (os.environ["ALT"], _key[0], _key[1]))
out = sys.argv[1] if len(sys.argv) > 1 else "out"; os.makedirs(out, exist_ok=True)
only = os.environ.get("ONLY"); part = os.environ.get("PART")
# 2026-12-18 06:40: an ONLY slug with no match used to exit 0 silently (looked like a clean DRY); fail loudly instead
if only and not any(S["slug"] == only and (not part or str(S.get("part", 1)) == part) for S in STORIES):
    # 2026-12-19 08:40: list slug + PART once each (it printed "54-three-zips" x4 with no part numbers)
    near = sorted({"ONLY=%s PART=%s" % (S["slug"], S.get("part", 1)) for S in STORIES if only.split("-part")[0].lstrip("0123456789-") in S["slug"]})
    # 2026-12-27 05:29: ONLY=hold-your-breath (no number) stopped with one obvious match; resolve a single unambiguous match
    # (slug + part) instead of stopping. Two or more matches still STOP and list them.
    _key = only.split("-part")[0].lstrip("0123456789-")
    _cand = sorted({(S["slug"], str(S.get("part", 1))) for S in STORIES if _key in S["slug"] and (not part or str(S.get("part", 1)) == part)})
    if len(_cand) == 1:
        only, part = _cand[0]
        print("ONLY resolved: ONLY=%s PART=%s" % (only, part))
if only and not any(S["slug"] == only and (not part or str(S.get("part", 1)) == part) for S in STORIES):
    print("STOP: no story matches ONLY=%s%s. Did you mean: %s" % (only, " PART=" + part if part else "", ", ".join(near) or "(none)")); sys.exit(3)
for S in STORIES:
    if only and S["slug"] != only: continue
    if part and str(S.get("part", 1)) != part: continue
    import voice, re as _re
    voice.PRON.clear(); voice.PRON.update({k.lower(): v for k, v in S.get("pron", {}).items()})
    lines = [sh[k] for sh in S["shots"] for k in ("hook", "text", "say") if sh.get(k)]
    del voice.MISSING[:]; voice.GUESSED.clear()
    for ln in lines:
        said = voice.clean(ln)
        if _re.search(r"\d", said): voice.MISSING.append("digits in: " + said)
        voice.phonemize(said)
        if os.environ.get("SHOW_VOICE"): print("  SAY:", said)
    # 2027-01-02 06:29: names / places / foreign words are where "the words are sometimes wrong" hides even when the dictionary
    # HAS them (Abuela, Dundee, Rialto): SHOW_VOICE now lists every capitalised word that is not a sentence start or "I" with the
    # phonemes the narrator will use, once each, so the DRY check reads them instead of trusting the lexicon.
    if os.environ.get("SHOW_VOICE"):
        _names = {}
        for ln in lines:
            _t = _re.findall(r"[A-Za-z]+(?:'[A-Za-z]+)?|[.!?…]", voice.clean(ln))
            for _j, _w in enumerate(_t):
                if _w[0].isupper() and _w not in ("I", "I'm", "I'll", "I'd", "I've") and _j and _t[_j - 1] not in ".!?…":
                    _names.setdefault(_w.split("'")[0], None)
        for _w in _names: print("  NAME (check it):", _w, "->", voice.phonemize(_w))
    for w, (ph, how) in sorted(voice.GUESSED.items()):
        print("  GUESSED (not in dictionary, check it):", w, "->", ph, "(" + how + ")")
    if voice.MISSING and not os.environ.get("VOICE_OK"):
        print("STOP: the narrator can't pronounce", voice.MISSING, "- add pron={...} to the story or reword (VOICE_OK=1 to force)"); sys.exit(2)
    # story lint (research rules): dead black shots, hook card length, word count, loop, pause before the reveal
    sh_ = S["shots"]; lint = []; stop = []
    for i, sh in enumerate(sh_):
        nw = len(voice.clean(sh.get("text", "") or "").split())
        if sh.get("scene") == "black" and 0 < i < len(sh_) - 1 and nw > 5:
            stop.append("shot %d is a BLACK screen under %d narrated words (dead visual mid-story: show the thing the line describes)" % (i, nw))
    card = sh_[0].get("card", "")
    if len(card.split()) > 6: lint.append("hook card has %d words (max 6)" % len(card.split()))
    words = sum(len(voice.clean(l).split()) for l in lines)
    # length budget (2026-12-12 05:40 UTC): least-squares fit over the 25 posted noir Reels (words -> real file length, ffprobe):
    # total s ~= 13.8 + 0.336 * words (+/- 4.5 s; intercept = hook card, "..." pauses, hush, 3 s end card). board.py: shortest
    # Reels hold best in %, so fresh Part 1s aim at 32-38 s = ~55-72 words; Part 2+ may run to ~45 s (~92 words).
    est = 13.8 + 0.336 * words; lo, hi = (55, 72) if int(S.get("part", 1)) == 1 else (55, 92)
    if not lo <= words <= hi:
        lint.append("narration is %d words = ~%.0f s total (target %d-%d words = %.0f-%.0f s for a Part %s)"
                    % (words, est, lo, hi, 13.8 + 0.336 * lo, 13.8 + 0.336 * hi, S.get("part", 1)))
    if sh_[-1].get("scene") != sh_[0].get("scene"): lint.append("last shot is not back at the hook location (no loop)")
    fl = [i for i, sh in enumerate(sh_) if sh.get("flash")]
    if fl and not any("..." in (sh_[j].get("text", "") or "") or "…" in (sh_[j].get("text", "") or "") for j in range(max(0, fl[0] - 1), fl[0] + 1)):
        lint.append("no '...' pause in or right before the reveal shot %d" % fl[0])
    # 2026-12-18 03:40 UTC: peak position + jump-cut lint.
    # (a) research rule "peak beat by the 60% mark": share of narrated words spoken before the first flash shot starts.
    if fl:
        def _nw(sh): return sum(len(voice.clean(sh.get(k) or "").split()) for k in ("hook", "text", "say"))
        before = sum(_nw(sh) for sh in sh_[:fl[0]])
        if words and before / words > 0.68:
            lint.append("peak (flash shot %d) lands at %.0f%% of the narration (rule: by ~60%%; cut setup lines)" % (fl[0], 100.0 * before / words))
    # (b) back-to-back shots in the same scene with near-identical framing read as a jump cut / frozen picture.
    for i in range(1, len(sh_)):
        a, b = sh_[i - 1], sh_[i]
        ca, cb = a.get("cam"), b.get("cam")
        # (2026-12-19 02:40: skip keyframed cams like [1.2, [0.4, 0.6], ...] - they crashed this lint and so the whole DRY pass)
        # (2026-12-29 01:29: a change of p["view"] (e.g. hottub floor -> tub, hotelpool deep -> surface) IS a new picture: skip)
        same_view = (a.get("p") or {}).get("view") == (b.get("p") or {}).get("view")
        if a.get("scene") == b.get("scene") and same_view and ca and cb and len(ca) >= 4 and len(cb) >= 4 and not b.get("flash") \
                and all(isinstance(v, (int, float)) for v in list(ca[:4]) + list(cb[:4])):
            if abs(ca[1] - cb[0]) < 0.12 and abs(ca[2] - cb[2]) < 0.05 and abs(ca[3] - cb[3]) < 0.05:
                lint.append("shots %d->%d: same scene, camera carries on (zoom %.2f->%.2f): no new picture on the new line - reframe unless the push is the point" % (i - 1, i, ca[1], cb[0]))
    # 2026-12-18 21:40 UTC: names lint. A typo'd or not-yet-built scene / sfx name used to pass DRY silently and only fail ~10 min
    # into a render (or, for sfx, play nothing at all). Scenes = noir.SCENES keys; sfx = every name the effects bus dispatches on.
    if S.get("style") == "noir":
        import re as _re, noir as _noir
        _src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sound.py")).read()
        _sfx = set(_re.findall(r'name == "([a-z0-9_]+)"', _src))
        for _tup in _re.findall(r'name in \(([^)]*)\)', _src): _sfx |= set(_re.findall(r'"([a-z0-9_]+)"', _tup))
        # 2026-12-27 19:29: the recorded footsteps dispatch on name.startswith("steps") (steps_snow, steps_slow...), which the two
        # patterns above miss, so DRY flagged real effects as 'plays nothing'. Count every quoted steps_* name in sound.py.
        if 'name.startswith("steps")' in _src: _sfx |= set(_re.findall(r'"(steps(?:_[a-z]+)?)"', _src))
        _seen = set()
        for i, sh in enumerate(sh_):
            if sh.get("scene") not in _noir.SCENES and sh.get("scene") not in _seen:
                _seen.add(sh.get("scene")); (lint if os.environ.get("DRY") else stop).append("shot %d: scene %r is not in noir.SCENES (build it first)" % (i, sh.get("scene")))
            for n in sh.get("sfx", []) or []:
                n = n.partition("@")[0]   # "name@0.7" / "name@0.3s" = timed inside the shot (film2)
                if _sfx and n not in _sfx: lint.append("shot %d: sfx %r is not a sound.py effect (it would play nothing)" % (i, n))
    # 2026-12-19 01:40 UTC: vote lint. The spoken vote (last shot), the caption's line 1 and so the first comment must offer the
    # SAME two options, or comment tallies split across words nobody was offered. Checks captions/<slug>-part<N>.txt line 1.
    _cap = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "captions", "%s-part%s.txt" % (S["slug"], S.get("part", 1)))
    # 2026-12-29 15:29: Marco P4's caption was saved to the REPO-ROOT captions/ (log.md writes "captions/NN-..."), where
    # prepost.py --post never looks (FAIL caption exists at post time) and this vote lint silently said "no caption yet".
    # Lint it from there anyway and say where it must go.
    _cap2 = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "captions", os.path.basename(_cap))
    if not os.path.exists(_cap) and os.path.exists(_cap2):
        (lint if os.environ.get("DRY") else stop).append("caption is in repo-root captions/, move it to workshop/captions/ (prepost --post reads only that)")
        _cap = _cap2
    if os.path.exists(_cap):
        _m = _re.match(r"Comment one word:\s*(.+?)\s+or\s+(.+?)\.", open(_cap).readline().strip())
        _last = voice.clean(sh_[-1].get("text", "") or "").lower()
        if not _m: lint.append("caption line 1 is not 'Comment one word: X or Y.' (%s)" % os.path.basename(_cap))
        else:
            for _opt in _m.groups():
                _ws = [w for w in _re.findall(r"[a-z']+", _opt.lower())]
                if not all(w in _last for w in _ws):
                    # 2026-12-25 20:29: STOP outside DRY (P5 prep reached the render step with a caption vote the narrator never says)
                    (lint if os.environ.get("DRY") else stop).append("vote option %r from the caption is not in the spoken last line %r" % (_opt, sh_[-1].get("text")))
    elif os.environ.get("DRY"): lint.append("no caption yet at captions/%s" % os.path.basename(_cap))
    # 2026-12-19 02:40 UTC: clock lint. Many scenes draw a clock (p=dict(clock="9:40")); when a line SAYS a time, the time on screen
    # in that shot must be the same one, or sharp-eyed viewers comment "the clock says 7:21" instead of voting.
    _NUM = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split())}
    _NUM.update({"twenty": 20, "thirty": 30, "forty": 40, "fifty": 50})
    def _said_times(txt):
        out_, ws = [], _re.findall(r"[a-z]+|\d{1,2}:\d{2}", voice.clean(txt).lower().replace("-", " "))
        for k, w in enumerate(ws):
            if ":" in w: out_.append(w.lstrip("0")); continue
            if k and ws[k - 1] == "at" and w in _NUM and 1 <= _NUM[w] <= 12:
                h, m, j = _NUM[w], 0, k + 1
                if j < len(ws) and ws[j] in _NUM and _NUM[ws[j]] >= 20:
                    m = _NUM[ws[j]]; j += 1
                    if j < len(ws) and ws[j] in _NUM and _NUM[ws[j]] < 10: m += _NUM[ws[j]]
                elif j < len(ws) and ws[j] in _NUM and 10 <= _NUM[ws[j]] < 20: m = _NUM[ws[j]]
                out_.append("%d:%02d" % (h, m))
        return out_
    for i, sh in enumerate(sh_):
        _clk = str((sh.get("p") or {}).get("clock") or "")
        if not _re.match(r"^\d{1,2}:\d{2}$", _clk): continue
        for _t in _said_times(" ".join(sh.get(k) or "" for k in ("hook", "text", "say"))):
            if _t != _clk.lstrip("0") and not (_t.endswith(":00") and _t.split(":")[0] == _clk.split(":")[0].lstrip("0")):
                lint.append("shot %d says %s but its clock shows %s" % (i, _t, _clk))
    # 2026-12-26 13:29 UTC: setup lint. pace.py marks fresh Part 1s LEAKY (Car Wash, Last Stall: avg watch <= 0.8x) when the body
    # loses people at 3-8 s, which is where the backstory lines sit. Count the words between the hook and the first turn
    # (a line starting Tonight / This year / Last night / Then / But, or a flash shot); over 18 words (~6 s) = LEAKY risk.
    if int(S.get("part", 1)) == 1:
        _sw, _per = 0, []
        for _k, sh in enumerate(sh_[1:], 1):
            _t = (sh.get("text") or sh.get("say") or "").strip()
            if sh.get("flash") or _re.match(r"^(tonight|this year|this time|last night|then|but)\b", _t.lower()): break
            _sw += len(_t.split()); _per.append("shot %d=%d" % (_k, len(_t.split())))
        # 2026-12-27 10:29: name the words per setup shot, so the fix (trim the longest line) is obvious; SETUP=1 prints it always
        if _sw > 18: lint.append("setup is %d words (~%.1f s) before the first turn (%s); LEAKY Reels lose people at 3-8 s, aim <= 18" % (_sw, _sw / 2.9, ", ".join(_per)))
        elif os.environ.get("SETUP"): print("  setup %d words (%s) OK" % (_sw, ", ".join(_per)))
    # 2026-12-27 17:29 UTC: length note. board.py (24 h+, n=63): <=33 s Reels average 254 views / 38% hold vs 193 v / 32% at
    # 34-40 s and 155 v / 31% over 40 s; the top 3 run 30 s vs 35 s for the bottom 3. Advisory only (the task allows 35-45 s
    # of narration); name the longest spoken line so the trim is obvious. LEN_MAX overrides the 33 s line.
    _lmax = float(os.environ.get("LEN_MAX", "33"))
    if est > _lmax:
        # 2026-12-29 23:29: the hook is sized by hookscore, never the trim target; name the two longest BODY lines
        # (vote line excluded too) with their est seconds, so the cut lands where the time actually goes.
        _body = sorted(((len((sh.get("text") or sh.get("say") or "").split()), _k) for _k, sh in enumerate(sh_)
                        if _k > 0 and _k < len(sh_) - 1 and not sh.get("hook")), reverse=True)[:2]
        _need = est - _lmax
        lint.append("est %.1f s > %.0f s: <=33 s Reels hold ~38%% vs ~32%% at 34-40 s (board.py); cut ~%d words; longest body lines = %s"
                    % (est, _lmax, round(_need * 2.9), ", ".join("shot %d (%d words, ~%.1f s)" % (k, w, w / 2.9) for w, k in _body)))
        # 2026-12-30 14:29: also list soft words in body lines (still/just/really/actually/so/very/right/...) with their shot,
        # so the trim can start with words that carry no story (Rock Paper went 66 -> 62 words by hand this way).
        _soft = {"still", "just", "really", "actually", "so", "very", "right", "even", "all", "only", "kind", "literally", "suddenly", "tonight,"}
        _hits = []
        for _k, sh in enumerate(sh_):
            if _k == 0 or _k == len(sh_) - 1 or sh.get("hook"): continue
            for _w in (sh.get("text") or sh.get("say") or "").lower().split():
                if _w.strip(".,!?") in _soft or _w in _soft: _hits.append("%d:%s" % (_k, _w.strip(".!?")))
        if _hits: lint.append("soft words to trim first: " + ", ".join(_hits[:8]))
        # 2026-12-31 23:29: phrase-level trims (First Sunrise went 61 -> 57 words with "He points and says... X" ->
        # "He points... X" and "It's not pointing at the sun" -> "Not at the sun"): name multi-word fillers whose
        # meaning the shot / the next line already carries, with the shorter form.
        _ph = [(r"\b(\w+) and (says|said)\b", r"\1..."), (r"\bit'?s not (\w+ing) at\b", "not at"),
               (r"\b(started|began) to (\w+)", r"\2(ed)"), (r"\bthere (was|is) a\b", "a"), (r"\bi could (see|hear|feel)\b", r"\1 / cut"),
               (r"\bout of nowhere\b", "cut"), (r"\bfor some reason\b", "cut"), (r"\ball of a sudden\b", "cut")]
        _phits = []
        for _k, sh in enumerate(sh_):
            if _k == 0 or _k == len(sh_) - 1 or sh.get("hook"): continue
            _tl = (sh.get("text") or sh.get("say") or "").lower()
            for _pat, _rep in _ph:
                _m = _re.search(_pat, _tl)
                if _m: _phits.append("%d:'%s' -> '%s'" % (_k, _m.group(0), _m.expand(_rep) if "\\" in _rep else _rep))
        if _phits: lint.append("filler phrases: " + ", ".join(_phits[:6]))
    # 2026-12-28 13:29 UTC: POV lint. The hook may talk to the viewer ("you"), but the story body must keep ONE narrator:
    # a body that says both "I/my" and "you/your" makes viewers lose who the narrator is (Goodnight Notes prep had "beside
    # you" in the hook and "I hum" in the body; the hook lost "beside you" and got shorter). Advisory; names the shots.
    _fp, _sp = [], []
    for _k, sh in enumerate(sh_[1:], 1):
        _ws = set(_re.findall(r"[a-z']+", voice.clean(sh.get("text") or sh.get("say") or "").lower()))
        if _ws & {"i", "my", "me", "i'm", "i've", "we", "our", "us"}: _fp.append(_k)
        _ln_ = voice.clean(sh.get("text") or sh.get("say") or "").lower()
        if _re.search(r"\b(said|says|whispered|whispers|asked|asks|called|calls|told|tells|hissed|answered)\b.*\byou", _ln_): continue  # quoted speech
        # 2027-01-01 04:29: the trusted person's RITUAL LINE is speech, not the narrator ("Dad shakes twice... your turn",
        # "Your turn... in Dad's voice" flagged Popcorn). Skip a line tagged "in X's voice", drop quoted spans and the
        # story's pov_ok=("your turn", ...) phrases, then check what's left. The vote line (last shot) may address the viewer.
        if _k == len(sh_) - 1 or _re.search(r"\bin (\w+'s|her|his|my|our) (own )?voice\b", _ln_): continue
        _ln2 = _re.sub(r'["\u201c][^"\u201d]*["\u201d]', " ", (sh.get("text") or sh.get("say") or "")).lower()
        for _ph_ in S.get("pov_ok", ()): _ln2 = _ln2.replace(_ph_.lower(), " ")
        if set(_re.findall(r"[a-z']+", _ln2)) & {"you", "your", "you're", "yours"}: _sp.append(_k)
    if _fp and _sp: lint.append("body mixes first person (shots %s) and second person (shots %s): pick one narrator" % (_fp, _sp))
    # 2026-12-29 12:29 UTC: over-explain lint. Duck P1 said "duck" in three body lines ("Duck!" / "At my door, he says duck." /
    # "Dad said duck..."): the ritual was explained twice, ~1.5 s of setup nobody needed. A lowercase content word (not a name,
    # not a stopword) spoken in 3+ body lines (hook and vote line excluded) = the beat is repeated; merge or cut one line.
    _STOPW = set("the a an and but or so then to of in on at by for with from up down out over into onto off back i me my we us our you your "
                 "he him his she her it its they them their this that these those was were is are be been had has have do did does not no "
                 "just still all one every night tonight what who when where why how said says say like as if again too very".split())
    _cnt = {}
    for _k, sh in enumerate(sh_[1:-1], 1):
        _raw = voice.clean(sh.get("text") or sh.get("say") or "")
        _ws_ = set()
        for _mm in _re.finditer(r"[A-Za-z']+", _raw):
            _w = _mm.group(0); _pre = _raw[:_mm.start()].rstrip()
            if _w[0].isupper() and _pre and _pre[-1] not in ".!?…": continue   # a name mid-sentence (Dad, Mom, Pike Lake)
            _w = _w.lower().rstrip("'s")
            if len(_w) > 2 and _w not in _STOPW: _ws_.add(_w)
        for _w in _ws_: _cnt.setdefault(_w, []).append(_k)
    for _w, _ks in sorted(_cnt.items()):
        if len(_ks) >= 3: lint.append("%r is said in %d body lines (shots %s): the beat may be explained twice; merge or cut one" % (_w, len(_ks), _ks))
    # 2026-12-29 21:29 UTC: heard-as lint. hearcheck on High Five P1 heard the narrator's "riding / ride / rides" as
    # "writing / write / writes" (Kokoro devoices the final d after the long i). Words in HEARD_AS were misheard by hearcheck
    # at least once; advisory: reword (High Five: "coming down", "I go up, she comes down") or run hearcheck before rendering.
    HEARD_AS = {"ride": "write", "rides": "writes", "riding": "writing"}
    for _k, sh in enumerate(sh_):
        _ln_ = voice.clean(sh.get("text") or sh.get("say") or sh.get("hook") or "").lower()
        for _w, _h in HEARD_AS.items():
            if _re.search(r"\b%s\b" % _w, _ln_): lint.append("shot %d says %r, which hearcheck has heard as %r: reword or hearcheck it" % (_k, _w, _h))
    if S.get("style") == "noir":   # 2026-12-30 09:29: a new scene's helper/cache names silently replaced older scenes' ones (5 scenes broken)
        try:
            import dupcheck
            for _k, _v in {**dupcheck.duplicates(), **dupcheck.dup_globals()}.items():
                stop.append("noir.py defines %s more than once (lines %s): older scenes now use the newer one; rename (engine/dupcheck.py)" % (_k, _v))
        except Exception as _e: lint.append("dupcheck failed: %r" % _e)
    # 2027-01-02 11:29 UTC: YouTube title lint. The YT title is the hook + " #shorts" and must be < 70 chars; Three Kings'
    # hook made a 78-char title that was only caught at upload-prep time. Now the DRY check prints the title length and,
    # when too long, the longest sentence-boundary cut that fits, so the title is settled with the script.
    _hk = next((sh.get("hook") for sh in sh_ if sh.get("hook")), None)
    if _hk:
        _yt = _hk.rstrip(".") + " #shorts"
        _sc_yt = None                                                                          # 2027-01-02 17:29: a title already
        try:                                                                                   # settled in the score satisfies the lint
            _scp = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "projects", "%s-part%d" % (S["slug"], S.get("part", 1)), "score.md")
            for _ln in open(_scp):
                if _re.match(r"\s*(YouTube|YT) title", _ln):
                    _q = _re.findall(r'"([^"]+)"', _ln)
                    if _q and _q[-1].endswith(" #shorts") and len(_q[-1]) < 70: _sc_yt = _q[-1]
        except OSError: pass
        if _sc_yt: print("  YT title (score.md, %d chars): %s" % (len(_sc_yt), _sc_yt))
        elif len(_yt) >= 70:
            _parts = _re.split(r"(?<=[.?!])\s+", _hk); _fit = None
            for _n in range(len(_parts), 0, -1):
                _c = " ".join(_parts[:_n]).rstrip(".") + " #shorts"
                if len(_c) < 70: _fit = _c; break
            lint.append("YouTube title %r is %d chars (need < 70); %s" % (_yt, len(_yt),
                        ("sentence cut that fits: %r (or write one in the score)" % _fit) if _fit else "write a shorter one in the score"))
    for m in lint: print("  LINT:", m)
    if stop and not os.environ.get("LINT_OK"):
        print("STOP:", "; ".join(stop), "(LINT_OK=1 to force)"); sys.exit(3)
    if os.environ.get("DRY") and S.get("style") == "noir":
        import film2; film2.keep_warn(S)   # 2026-12-18 02:40: DRY never reached plan(), so KEEP WARN only showed in a full render
    if os.environ.get("DRY"): print("voice ok:", S["slug"], len(lines), "lines,", words, "words, est %.1f s total" % est); continue
    if S.get("style") == "noir":
        from film2 import render       # engine v2 (cinematic noir + word-by-word captions): use for every new Reel
    else:
        from film import render        # engine v1 (old cartoon style), kept only so old stories still render
    total = render(S, os.path.join(out, S["slug"] + "-part" + str(S.get("part", 1))))
    print("done", S["slug"], round(total, 1), "s", flush=True)
    # 2026-12-31 20:29: renders come out ~23 MB (Bucket P1 23.5 MB); the task wants media under 20 MB, so every run had a manual
    # prepost --fix step. Now automatic when the file is over 20 MB (AUTOFIX=0 skips); prepost re-encodes to ~2.8 Mbps + faststart.
    _mp4 = os.path.join(out, S["slug"] + "-part" + str(S.get("part", 1)) + ".mp4")
    if os.environ.get("AUTOFIX", "1") != "0" and os.path.exists(_mp4) and os.path.getsize(_mp4) > 20e6:
        import subprocess
        print("autofix: %.1f MB > 20 MB -> prepost --fix" % (os.path.getsize(_mp4) / 1e6), flush=True)
        subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "prepost.py"), _mp4, "--fix"])
        print("autofix: now %.1f MB" % (os.path.getsize(_mp4) / 1e6), flush=True)
