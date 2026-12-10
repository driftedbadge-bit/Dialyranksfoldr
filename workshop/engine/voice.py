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
                                  "acompressor=threshold=-18dB:ratio=3:makeup=2,aecho=0.8:0.5:90|200:0.25|0.12,tremolo=f=5:d=0.15"),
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
ONES = "zero one two three four five six seven eight nine ten eleven twelve".split()
TEENS = {13: "thirteen", 14: "fourteen", 15: "fifteen", 16: "sixteen", 17: "seventeen", 18: "eighteen", 19: "nineteen"}
TENS = {2: "twenty", 3: "thirty", 4: "forty", 5: "fifty"}

def _num(n):
    if n <= 12: return ONES[n]
    if n in TEENS: return TEENS[n]
    t, o = divmod(n, 10)
    return TENS[t] + ("" if o == 0 else " " + ONES[o])

def _clock(m):
    h, mm = int(m.group(1)), int(m.group(2))
    words = _num(h) + " " + ("o'clock" if mm == 0 else ("oh " + _num(mm) if mm < 10 else _num(mm)))
    ap = m.group(3)
    return words + (" " + " ".join(ap.replace(".", "").upper()) if ap else "")

def clean(text):
    t = text.replace("*", "").replace("|", " ")
    t = re.sub(r"\b(\d{1,2}):(\d{2})\s*(AM|PM|am|pm)?", _clock, t)
    t = t.replace("...", "…")
    return re.sub(r"\s+", " ", t).strip()

# names and words the dictionaries miss
EXTRA = {"jay": "ʤˈA", "kiddo": "kˈɪdO", "tv": "tˌivˈi", "voted": "vˈOɾᵻd", "opens": "ˈOpənz", "honks": "hˈɑŋks", "snoring": "snˈɔɹɪŋ", "puts": "pˈʊts", "opened": "ˈOpənd", "unlocks": "ʌnlˈɑks"}

def _entry(e):
    return e.get("DEFAULT") or next(iter(e.values())) if isinstance(e, dict) else e

def _word(w):
    for k in (w, w.lower(), w.capitalize(), w.upper() if len(w) <= 3 else None):
        if k and k in _lex and _entry(_lex[k]): return _entry(_lex[k])
    lw = w.lower()
    if lw in EXTRA: return EXTRA[lw]
    if lw.endswith("'s"):
        base = _word(w[:-2])
        if base: return base + ("ɪz" if base[-1] in "szʃʒʧʤ" else "s" if base[-1] in "ptkfθ" else "z")
    # compound words the dictionary misses (Pinecrest = pine + crest): second part gets secondary stress
    for i in range(3, len(lw) - 2):
        a, b = _lex.get(lw[:i]), _lex.get(lw[i:])
        if a and b and _entry(a) and _entry(b):
            return _entry(a) + _entry(b).replace("ˈ", "ˌ")
    return None

def phonemize(text):
    out = []
    for tok in re.findall(r"[A-Za-z]+(?:'[A-Za-z]+)?|[.,!?;:…—]", text):
        if not tok[0].isalpha():
            out.append(tok); continue
        p = _word(tok)
        if p is None:  # spell it out letter by letter as a last resort
            p = " ".join(_entry(_lex.get(c.upper(), "")) or "" for c in tok)
            print("voice: no pronunciation for", repr(tok), flush=True)
        out.append(" " + p)
    s = "".join(out).strip()
    return "".join(c for c in s if c in _vocab)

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

def _render(text, kind):
    v, speed, af = VOICES[kind]
    a = _kokoro(text, v, speed)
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

def speak(text, kind="narrator"):
    """Return mono float audio at 44.1 kHz for the caption text."""
    text = clean(text)
    key = (text, kind)
    if key not in _cache:
        a = _render(text, "monster" if kind == "monster" else "narrator")
        if kind == "monster":
            b = _render(text, "whisper")
            m = np.zeros(max(len(a), len(b))); m[:len(a)] += a; m[:len(b)] += b; a = m
        _cache[key] = a / (np.abs(a).max() or 1) * 0.8
    return _cache[key]

def dur(text, kind="narrator"):
    return len(speak(text, kind)) / SR
