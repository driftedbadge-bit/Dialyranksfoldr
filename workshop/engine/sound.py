import wave, os
import numpy as np

SR = 44100

def lp(x, n):
    if n <= 1: return x
    return np.convolve(x, np.ones(n) / n, "same")

def env(d, a=0.005, r=8):
    tt = np.arange(int(d * SR)) / SR
    return tt, np.minimum(1, tt / max(a, 1e-4)) * np.exp(-tt * r)

# Rooms for the effects bus. A dry synthetic effect sounds like it is inside your head; a short early-reflection
# pattern plus a filtered decaying-noise tail puts it in a space. rt = RT60 in s, wet = send level, damp = tail low-pass (Hz).
ROOMS = {"bedroom": dict(rt=0.45, wet=0.20, damp=4500, pre=0.008), "room": dict(rt=0.5, wet=0.18, damp=5000, pre=0.010),
         "wind": dict(rt=1.6, wet=0.12, damp=3000, pre=0.030), "night": dict(rt=1.4, wet=0.14, damp=3500, pre=0.025),
         "forest": dict(rt=1.2, wet=0.12, damp=3000, pre=0.020), "street": dict(rt=0.9, wet=0.14, damp=4000, pre=0.015),
         "storm": dict(rt=0.7, wet=0.20, damp=4000, pre=0.012), "ice": dict(rt=2.2, wet=0.18, damp=2800, pre=0.045),
         "car": dict(rt=0.18, wet=0.22, damp=3500, pre=0.003), "fire": dict(rt=0.6, wet=0.18, damp=4500, pre=0.012)}

def ice_chirp(dur, f_hi, f_lo, rng, k=9.0):
    """The 'pew' a frozen lake makes: a flexural wave in the ice is dispersive (high frequencies travel faster), so a crack or a
    stomp arrives as a falling whistle, high first then low. Instantaneous freq glides f_hi -> f_lo exponentially."""
    tt = np.arange(int(dur * SR)) / SR
    fr = f_lo + (f_hi - f_lo) * np.exp(-tt * k)
    ph = 2 * np.pi * np.cumsum(fr) / SR
    e = np.minimum(1, tt / 0.004) * np.exp(-tt * 3.2)
    return (np.sin(ph) + 0.35 * np.sin(2 * ph + 0.3)) * e

def _bq(x, kind, f, order=2):
    from scipy.signal import butter, sosfilt
    return sosfilt(butter(order, f, kind, fs=SR, output="sos"), x)

def space(fx, room, seed=0):
    """Effects bus: high-pass 45 Hz (no sub mud), low-pass 11 kHz (synth noise gets harsh above that), a gentle 3 kHz dip
    so effects never mask the narrator's consonants, then a room reverb. Returns dry + wet."""
    from scipy.signal import fftconvolve
    if not np.any(fx): return fx
    x = _bq(_bq(fx, "highpass", 45), "lowpass", 11000)
    x = x - 0.25 * _bq(_bq(x, "highpass", 2200), "lowpass", 4200)      # presence dip for the voice
    rng = np.random.default_rng(seed + 99)
    L = int(room["rt"] * 1.2 * SR); tt = np.arange(L) / SR
    ir = rng.standard_normal(L) * np.exp(-6.9 * tt / room["rt"])       # -60 dB at rt
    ir = _bq(ir, "lowpass", room["damp"]); ir[:int(room["pre"] * SR)] = 0
    for d_, g_ in ((0.011, 0.5), (0.017, 0.35), (0.023, 0.3), (0.031, 0.2)):   # early reflections (walls, ceiling)
        ir[int(d_ * SR)] += g_ * 3
    ir /= np.sqrt(np.sum(ir ** 2)) + 1e-9
    wet = fftconvolve(x, ir)[:len(x)]
    return x + room["wet"] * wet * 2.2

def report(path, events, png=None):
    """Sound QC without ears: per-event peak/RMS level around each cue, spectral centroid, clipping, and an optional
    spectrogram picture to look at. Flags events that are too quiet to notice (< -38 dBFS RMS) or too hot (> -3 dBFS peak)."""
    import wave as _w
    with _w.open(path) as w: a = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2)[:, 0] / 32768.0
    rows = []
    for at, name, dur in events:
        i = int(at * SR); seg = a[i:i + int(0.6 * SR)]
        if len(seg) < 100: continue
        pk = 20 * np.log10(np.abs(seg).max() + 1e-9); rms = 20 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-9)
        sp = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))); fr = np.fft.rfftfreq(len(seg), 1 / SR)
        cen = float((sp * fr).sum() / (sp.sum() + 1e-9))
        flag = "QUIET" if rms < -38 else ("HOT" if pk > -3 else "ok")
        hp = _bq(seg, "highpass", 250, 4)                                      # what a phone speaker can actually play
        phone = round(20 * np.log10(np.sqrt(np.mean(hp ** 2)) + 1e-9), 1)
        if phone < -40: flag += " PHONE-INAUDIBLE"
        rows.append((round(at, 2), name, round(pk, 1), round(rms, 1), int(cen), round(phone, 2), flag))
    clip = int(np.sum(np.abs(a) > 0.99))
    if png:
        import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
        plt.figure(figsize=(14, 4)); Pxx, _, _, _ = plt.specgram(a, NFFT=2048, Fs=SR, noverlap=1024, cmap="magma"); plt.clf()
        # fixed 75 dB window under the loudest bin (2026-12-11): auto-scaling painted -50 dB room tone as a "bright hiss block"
        top = 10 * np.log10(Pxx.max() + 1e-20)
        plt.specgram(a, NFFT=2048, Fs=SR, noverlap=1024, cmap="magma", vmin=top - 75, vmax=top); plt.ylim(0, 12000)
        for at, name, _ in events: plt.axvline(at, color="cyan", lw=0.6); plt.text(at, 11000, name, color="cyan", fontsize=7, rotation=90)
        plt.tight_layout(); plt.savefig(png, dpi=80); plt.close()
    return rows, clip

# ---- real recorded CC0 foley (Kenney packs, workshop/sfx_cc0/SOURCES.md). Recorded sounds beat synthesis for footsteps, doors,
# creaks and cloth; synthesis stays for tonal/abstract things (stings, drones, bells, radio).
_CC0_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "sfx_cc0")
_CC0_CACHE = {}
HC_SNIP_SFX = (0.30, 0.62)   # = noir.HC_SNIP (Reel 119 Haircut)
DW_TAP_SFX = (0.30, 0.62)    # = noir.DW_TAP (Reel 121 Dishes)
TS_TOOT_SFX = (0.30, 0.62)   # = noir.TS_TOOT (Reel 122 Train Set)
TL_TAP_SFX = (0.30, 0.62)
SNM_T_SFX = (0.30, 0.62)      # = noir.SNM_T (Reel 129 Snowman)    # = noir.TL_TAP (Reel 123 Stargazing)
BP_B_SFX = (0.30, 0.62)      # = noir.BP_B (Reel 124 Bounce Pass)
PL_F_SFX = (0.30, 0.62)      # = noir.PL_F (Reel 125 Porch Light)
OV_K_SFX = (0.30, 0.62)      # = noir.OV_K (Reel 128 Oven Knock)
GZ_T_SFX = (0.30, 0.62)      # = noir.GZ_T (Reel 130 Pump Four)
AQ_T_SFX = (0.30, 0.62)      # = noir.AQ_T (Reel 131 Shark Glass)

def _cc0(pattern, rng):
    """Random file matching pattern (glob under sfx_cc0), decoded to mono float at SR, or None if missing."""
    import glob, subprocess
    files = sorted(glob.glob(os.path.join(_CC0_DIR, pattern)))
    if not files: return None
    f = files[int(rng.random() * len(files))]
    if f not in _CC0_CACHE:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
        a = np.frombuffer(raw, np.float32).astype(np.float64)
        _CC0_CACHE[f] = a / (np.abs(a).max() + 1e-9)
    return _CC0_CACHE[f]

def _pitch(a, semis):
    """Resample-based pitch/speed change (down = slower, heavier, creepier)."""
    if not semis: return a
    r = 2 ** (semis / 12.0); idx = np.arange(0, len(a) - 1, r)
    return np.interp(idx, np.arange(len(a)), a)

def build(total, events, kind, horror, path, seed=0, voice=None):
    n = int(SR * total); out = np.zeros(n); rng = np.random.default_rng(seed)
    t = np.arange(n) / SR
    def add(sig, at, g):
        i = int(at * SR)
        if i < 0 or i >= n: return
        m = min(len(sig), n - i); out[i:i + m] += sig[:m] * g
    # ---- ambience
    f0 = 49 if horror else 55
    drone = np.sin(2 * np.pi * f0 * t) + 0.6 * np.sin(2 * np.pi * f0 * 1.498 * t + np.sin(t * 0.5) * 2)
    if horror: drone += 0.35 * np.sin(2 * np.pi * f0 * 2.12 * t) + 0.25 * np.sin(2 * np.pi * 311 * t) * (0.5 + 0.5 * np.sin(t * 0.3))
    out += drone * np.minimum(1, t / 1.0) * 0.07
    def bed(kind):   # one ambience bed (room tone) for `kind`; seeded per kind so a scene sounds the same every time it returns
        o = np.zeros(n); rng = np.random.default_rng(seed * 31 + sum(map(ord, kind)))
        def addo(sig, at, g):
            i = int(at * SR)
            if i < 0 or i >= n: return
            m = min(len(sig), n - i); o[i:i + m] += sig[:m] * g
        noise = rng.standard_normal(n)
        if kind == "forest":
            o += lp(noise, 60) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.11 * t)) * 0.6 * 0.18
            for i in range(int(total * 2)):
                at = rng.uniform(0, total); tt, e = env(0.08, 0.01, 30)
                addo(np.sin(2 * np.pi * 4200 * tt) * (np.sin(2 * np.pi * 40 * tt) > 0) * e, at, 0.02)
        elif kind == "street":
            o += lp(noise, 120) * 0.25 * 0.3
        elif kind == "car":    # (2026-12-16 15:50) inside a car on a snowy highway at night: engine hum at ~1,900 rpm WITH harmonics
            # (phones can't play the 32 Hz fundamental, they play 96-260 Hz), muffled tyre roar on packed snow (nothing above ~1 kHz),
            # a slow road sway, and the wiper: rubber squeak up + soft thunk at rest, on noir.WIPER_T (3.4 s, global clock) like the picture
            sway = 0.8 + 0.2 * np.sin(2 * np.pi * 0.09 * t)
            eng = sum(np.sin(2 * np.pi * f * t + 0.3 * np.sin(2 * np.pi * 0.7 * t)) * g for f, g in ((64, 0.5), (96, 0.45), (128, 0.35), (192, 0.2), (256, 0.12)))
            tyre = _bq(rng.standard_normal(n), "lowpass", 420) * 0.9 + _bq(rng.standard_normal(n), "bandpass", [450, 1000]) * 0.12
            o += (eng * 0.030 + tyre * 0.10) * sway
            for k in range(int(total / 3.4) + 1):
                at = k * 3.4
                tt, e = env(0.35, 0.05, 6); sq = np.sin(2 * np.pi * (900 + 500 * tt / 0.35) * tt) * (np.sin(2 * np.pi * 55 * tt) > 0.3)
                addo(_bq(sq * e, "bandpass", [700, 2200]), at + 0.05, 0.010)
                tt, e = env(0.12, 0.002, 40); addo(_bq(rng.standard_normal(len(tt)), "lowpass", 500) * e, at + 1.09, 0.08)
        elif kind == "fire":   # (2026-12-16 22:50) a dying fire in a living-room hearth (scene `hearth`). Was lp(noise,40) + raw
            # white-noise clicks = full-band hiss up to 12 kHz. Now: a low breathing roar (gas flow, <300 Hz) that flickers on a slow
            # irregular clock, a warm 300-900 Hz flutter that phones CAN play, crackles band-limited 1.2-4.5 kHz in little clusters
            # (sap pockets pop in bursts, not evenly), a rare louder pop with a short low body, and every ~8 s a log settling (soft
            # low thud + a 1 s ember sizzle). Nothing above ~5 kHz, so no hiss block on the spectrogram.
            flick = np.clip(0.65 + 0.2 * np.sin(2 * np.pi * 0.31 * t) + 0.15 * np.sin(2 * np.pi * 0.83 * t + 1.1)
                            + 0.1 * _bq(rng.standard_normal(n), "lowpass", 2) * 40, 0.25, 1.2)
            roar = _bq(noise, "lowpass", 280) * 0.9
            flutter = _bq(rng.standard_normal(n), "bandpass", [300, 900]) * 0.22
            o += (roar + flutter) * flick * 0.10
            k = 0
            while k < int(total * 3):          # ~3 clusters a second, 1-5 crackles each, 8-40 ms apart
                at = rng.uniform(0, total); k += 1
                for j in range(int(rng.integers(1, 6))):
                    tt, e = env(rng.uniform(0.006, 0.02), 0.0003, rng.uniform(250, 600))
                    c = _bq(rng.standard_normal(len(tt)), "bandpass", [1200, 4500]) * e
                    addo(c, at + j * rng.uniform(0.008, 0.04), rng.uniform(0.04, 0.12))
            for i in range(int(total / 2.5)):   # louder pops with a body
                at = rng.uniform(0.5, total - 0.5); tt, e = env(0.06, 0.0005, 90)
                pop = _bq(rng.standard_normal(len(tt)), "bandpass", [900, 3500]) * e + np.sin(2 * np.pi * 140 * tt) * e * 0.6
                addo(pop, at, rng.uniform(0.10, 0.18))
            for i in range(int(total / 8)):     # a log settles
                at = rng.uniform(2, total - 2); tt, e = env(0.35, 0.01, 9)
                addo(_bq(rng.standard_normal(len(tt)), "lowpass", 220) * e, at, 0.22)
                tt, e = env(1.0, 0.05, 3.5); addo(_bq(rng.standard_normal(len(tt)), "bandpass", [2000, 4800]) * e, at + 0.1, 0.03)
        elif kind == "firepit":  # (2026-12-28 21:29, Reel 98 Fire Pit) an OUTDOOR backyard fire pit on a still snowy night: the
            # hearth fire's crackle clusters + pops (same 1.2-4.5 kHz band-limits) but a lighter roar (open air, no chimney draw), no room
            # tone, and the cold air around it: a slow, wide pine-wind swell (band 180-700 Hz, ~9 s cycle) far behind, and a faint
            # distant hush. Low-passed at 4.8 kHz overall: crackle stays crisp on phones, no hiss block.
            flick = np.clip(0.65 + 0.2 * np.sin(2 * np.pi * 0.29 * t) + 0.15 * np.sin(2 * np.pi * 0.77 * t + 0.6), 0.3, 1.2)
            o += (_bq(noise, "lowpass", 240) * 0.7 + _bq(rng.standard_normal(n), "bandpass", [300, 900]) * 0.18) * flick * 0.08
            k = 0
            while k < int(total * 2.5):
                at = rng.uniform(0, total); k += 1
                for j in range(int(rng.integers(1, 5))):
                    tt, e = env(rng.uniform(0.006, 0.02), 0.0003, rng.uniform(250, 600))
                    addo(_bq(rng.standard_normal(len(tt)), "bandpass", [1200, 4500]) * e, at + j * rng.uniform(0.008, 0.04), rng.uniform(0.035, 0.10))
            for i in range(int(total / 3.0)):
                at = rng.uniform(0.5, total - 0.5); tt, e = env(0.06, 0.0005, 90)
                addo(_bq(rng.standard_normal(len(tt)), "bandpass", [900, 3500]) * e + np.sin(2 * np.pi * 140 * tt) * e * 0.6, at, rng.uniform(0.08, 0.15))
            swell = 0.3 + 0.7 * np.sin(np.pi * ((t / 9.0) % 1.0)) ** 3
            o += _bq(rng.standard_normal(n), "bandpass", [180, 700], 2) * swell * 0.035
            o[:] = _bq(o, "lowpass", 4800)
        elif kind == "bedroom":
            o += lp(noise, 300) * 0.15
        elif kind == "wind":   # polar wind: low rumble + gusting hiss that swells and falls
            gust = 0.55 + 0.45 * np.sin(2 * np.pi * 0.07 * t + np.sin(2 * np.pi * 0.023 * t) * 2)
            # 2026-12-11: was lp(noise, 12) = a 12-tap moving average that let hiss through up to 12 kHz (a bright full-band block on the
            # spectrogram). Now a real low body + a gust-swept band (the 'howl') that rises in pitch as the gust builds, nothing above ~2 kHz
            body = _bq(noise, "lowpass", 300) * 0.9
            howl = _bq(rng.standard_normal(n), "bandpass", [450, 1500]) * 0.35 * gust
            o += (body + howl) * gust * 0.22
        elif kind == "room":   # a bedroom with a gaming PC on: low fan hum, faint coil whine, soft air
            hum = np.sin(2 * np.pi * 60 * t) * 0.5 + np.sin(2 * np.pi * 120 * t) * 0.25
            o += (lp(noise, 90) * 0.25 + hum * 0.04 + np.sin(2 * np.pi * 7400 * t) * 0.004) * 0.3
        elif kind == "night":  # open field on a cold clear night: a faint breath of air, far-off highway hush, very low
            sway = 0.6 + 0.4 * np.sin(2 * np.pi * 0.05 * t)
            o += (lp(noise, 60) * 0.35 + lp(rng.standard_normal(n), 400) * 0.06) * sway * 0.18
        elif kind == "storm":  # inside a house in a winter storm, power out (no fridge/HVAC hum): wind pressing on the walls in
            # slow gusts, a thin whistle through a window gap that rises with each gust, and the odd soft thump of snow off the roof
            gust = np.clip(0.5 + 0.5 * np.sin(2 * np.pi * 0.06 * t + 1.5 * np.sin(2 * np.pi * 0.019 * t)), 0, 1) ** 1.5
            body = _bq(rng.standard_normal(n), "lowpass", 380) * 0.9 + _bq(rng.standard_normal(n), "bandpass", [380, 1400]) * 0.25
            whistle = _bq(rng.standard_normal(n), "bandpass", [690, 740], 2) * 2.2
            o += (body * (0.35 + 0.65 * gust) + whistle * gust ** 2) * 0.16
            for i in range(int(total / 9)):
                tt, e = env(0.5, 0.01, 7); addo(_bq(rng.standard_normal(len(tt)), "lowpass", 300) * e, rng.uniform(2, total - 2), 0.10)
        elif kind == "cartlot":   # (2026-12-26 21:29, Reel 84 Blast Off) racing a shopping cart across a snowy parking lot at night:
            # low wind across the open lot (nothing above ~1.2 kHz), the cart's wheels rumbling on packed snow (low-passed noise with a
            # slow wobble), the wire basket rattling (short 700-2200 Hz ticks, quiet, never broadband), Mom's running boots on recorded
            # CC0 snow footsteps on noir.CT_STEP (0.36 s, the same clock as her stride bob), and a far car-park sodium-lamp buzz (120 Hz).
            gust = np.clip(0.5 + 0.5 * np.sin(2 * np.pi * 0.05 * t + 1.3 * np.sin(2 * np.pi * 0.02 * t)), 0, 1)
            o += (_bq(rng.standard_normal(n), "lowpass", 260) * 0.7 + _bq(rng.standard_normal(n), "bandpass", [450, 1200]) * 0.10 * gust ** 2) * (0.5 + 0.5 * gust) * 0.15
            wob = 0.75 + 0.25 * np.sin(2 * np.pi * 2.6 * t) * np.sin(2 * np.pi * 0.31 * t)
            o += _bq(rng.standard_normal(n), "lowpass", 320) * 0.10 * wob                                       # wheel rumble
            o += np.sin(2 * np.pi * 120 * t) * 0.004 + np.sin(2 * np.pi * 240 * t) * 0.002                     # far lamp buzz
            for i in range(int(total * 9)):                                                                   # basket rattle ticks
                tt = np.arange(int(0.03 * SR)) / SR; e = np.exp(-tt / 0.006)
                addo(_bq(rng.standard_normal(len(tt)), "bandpass", [700, 2200]) * e, rng.uniform(0, total - 0.05), rng.uniform(0.006, 0.016))
            k = 0
            while k * 0.36 < total:
                cr = _cc0("kenney_impactsounds/footstep_snow_*.ogg", rng)
                if cr is not None: addo(_bq(_pitch(cr, rng.uniform(-2, 0)), "lowpass", 2400), k * 0.36 + rng.uniform(-0.015, 0.015), 0.10 * (0.85 + 0.3 * rng.random()))
                k += 1
        elif kind == "snowmobile":   # (2026-12-27 15:29, Reel 89 Hold Tight) riding Grandpa's snowmobile across a frozen lake at night
            # (scene `snowmobile`): a two-stroke engine (~95 Hz firing heard through its 190-600 Hz harmonics so phones play it, low-passed
            # at 700 Hz, revs swaying slowly), the track clatter (12 Hz amplitude flutter on a 150-500 Hz band), low wind past the helmetless
            # riders (lowpass 300 + a gust band 400-1100 Hz), snow spray hush (800-1800 Hz, very quiet), and a soft ice "thunk" on the
            # crack clock (noir.SM_CRACK 2.4 s, CC0 soft impact pitched down 6 st). Nothing above ~1.8 kHz: no hiss block.
            gust = np.clip(0.5 + 0.5 * np.sin(2 * np.pi * 0.06 * t + 1.1 * np.sin(2 * np.pi * 0.021 * t)), 0, 1)
            o += (_bq(rng.standard_normal(n), "lowpass", 300) * 0.7 + _bq(rng.standard_normal(n), "bandpass", [400, 1100]) * 0.10 * gust ** 2) * (0.5 + 0.5 * gust) * 0.15
            rev = 95.0 * (1 + 0.04 * np.sin(2 * np.pi * 0.17 * t) + 0.015 * np.sin(2 * np.pi * 0.9 * t))
            ph = 2 * np.pi * np.cumsum(rev) / SR
            eng = sum(np.sin(ph * h) * g for h, g in ((2, 0.5), (3, 0.4), (4, 0.3), (5, 0.2), (6, 0.12)))
            o += _bq(eng * (0.8 + 0.2 * np.sin(ph)), "lowpass", 700) * 0.020
            clat = 0.6 + 0.4 * np.clip(np.sin(2 * np.pi * 12 * t), 0, 1) ** 3
            o += _bq(rng.standard_normal(n), "bandpass", [150, 500]) * clat * 0.05
            o += _bq(rng.standard_normal(n), "bandpass", [800, 1800], 2) * 0.008 * (0.6 + 0.4 * gust)
            k = 0
            while k * 2.4 + 0.10 < total:                                                                     # = noir.SM_CRACK / SM_CRACK_AT
                im = _cc0("kenney_impactsounds/impactSoft_heavy_*.ogg", rng)
                if im is not None: addo(_bq(_pitch(im, -6), "lowpass", 800, 4)[:int(0.3 * SR)], k * 2.4 + 0.10, 0.08)
                k += 1
        elif kind == "laundromat":   # (2026-12-27 12:29, Reel 88 Dryer Six) a 24-hour laundromat late at night (scene `laundromat`): a
            # wall of dryers = low drum roar (lowpass 180 Hz + 90-400 Hz band, slow swell), the TUMBLE = soft cloth thuds on each drum's
            # turn (lowpass 220 Hz bursts every 0.55-0.9 s, uneven like real loads), a zipper/button tick against the steel now and then
            # (CC0 light glass impact pitched down 7 st, low-passed 2.2 kHz, very quiet), and the fluorescent tube's 120 Hz hum heard
            # through its 240/360 Hz harmonics (phones), wavering. Low-passed at 3 kHz overall: no hiss block.
            sw = 0.8 + 0.2 * np.sin(2 * np.pi * 0.05 * t + 0.4)
            o += _bq(rng.standard_normal(n), "lowpass", 180) * 0.10 * sw + _bq(rng.standard_normal(n), "bandpass", [90, 400]) * 0.035 * sw
            at = 0.2
            while at < total:
                tt, e = env(0.16, 0.012, 22)
                addo(_bq(rng.standard_normal(len(tt)), "lowpass", 220) * e, at, 0.10 * rng.uniform(0.5, 1.0))
                at += rng.uniform(0.55, 0.9)
            at = rng.uniform(0.8, 2.0)
            while at < total:
                gl = _cc0("kenney_impactsounds/impactGlass_light_*.ogg", rng)
                if gl is not None: addo(_bq(_pitch(gl, -7)[:int(0.25 * SR)], "lowpass", 2200), at, 0.035)
                at += rng.uniform(1.8, 3.6)
            hum = sum(np.sin(2 * np.pi * f * t) * g for f, g in ((120, 0.4), (240, 0.5), (360, 0.25)))
            o += hum * (0.8 + 0.2 * np.sin(2 * np.pi * 0.23 * t)) * 0.010
            o[:] = _bq(o, "lowpass", 3000)
        elif kind == "nightbus":   # (2026-12-27 03:29, Reel 86 Hold Your Breath) the last city bus through a long river tunnel at night:
            # a smooth diesel hum (28 Hz firing heard through 84-336 Hz harmonics so phones play it), the tunnel's enclosed roar (low noise
            # 60-450 Hz, steady, slow swell), a soft air "whum" each time a tunnel lamp passes (noir.NB_LAMP 0.5 s: 250-800 Hz puff, very
            # quiet, under the voice), window rattle ticks now and then (CC0 metal click pitched down, low-passed) and seat creaks.
            # Nothing above ~2.5 kHz in the bed: no hiss block (measure with sound.report + spectrogram).
            sw = 0.75 + 0.25 * np.sin(2 * np.pi * 0.07 * t)
            o += _bq(rng.standard_normal(n), "bandpass", [60, 450]) * sw * 0.11 + _bq(rng.standard_normal(n), "lowpass", 120) * 0.10
            fire = 28.0 * (1 + 0.01 * np.sin(2 * np.pi * 0.3 * t))
            ph = 2 * np.pi * np.cumsum(fire) / SR
            eng = sum(np.sin(ph * h) * g for h, g in ((3, 0.5), (4, 0.35), (6, 0.3), (8, 0.18), (12, 0.1)))
            o += _bq(eng, "lowpass", 400) * 0.022
            NB_LAMP = 0.5                                                                                     # = noir.NB_LAMP
            k = 0
            while k * NB_LAMP < total:
                tt = np.arange(int(0.32 * SR)) / SR; e = np.sin(np.pi * tt / 0.32) ** 2
                addo(_bq(rng.standard_normal(len(tt)), "bandpass", [250, 800], 4) * e, k * NB_LAMP + 0.09, 0.022)   # lamp passes at ph 0.5 -> whum peaks with the sweep
                k += 1
            for i in range(int(total / 2.5)):
                mc = _cc0("kenney_rpgaudio/metalClick*.ogg", rng)
                if mc is not None: addo(_bq(_pitch(mc, rng.uniform(-9, -6)), "lowpass", 1800, 4)[:int(0.12 * SR)], rng.uniform(0.5, total - 0.5), 0.035)
            for i in range(int(total / 9)):
                cr = _cc0("kenney_rpgaudio/creak*.ogg", rng)
                if cr is not None: addo(_bq(_pitch(cr, -6)[:int(0.4 * SR)], "lowpass", 1400, 4), rng.uniform(1.0, total - 1.0), 0.03)
        elif kind == "haywagon":   # (2026-12-27 01:29, Reel 85 Whistle Back) riding in the hay wagon behind Grandpa's tractor across a
            # snowy field at night: an old diesel putter (14 Hz firing pulses heard through 70-420 Hz harmonics so phones play it, nothing
            # above ~500 Hz), the wagon's wooden bed creaking on noir.HW_BUMP (0.9 s, CC0 wood impacts + CC0 creaks pitched down), tyre
            # crunch on packed snow (CC0 snow footsteps, fast and quiet, low-passed), hay rustle on bumps (1-3 kHz, very quiet) and a low
            # open-field wind. Low-passed overall so no hiss block (measure with sound.report + spectrogram).
            gust = np.clip(0.5 + 0.5 * np.sin(2 * np.pi * 0.05 * t + 1.2 * np.sin(2 * np.pi * 0.02 * t)), 0, 1)
            o += (_bq(rng.standard_normal(n), "lowpass", 250) * 0.6 + _bq(rng.standard_normal(n), "bandpass", [400, 900]) * 0.06 * gust ** 2) * (0.5 + 0.5 * gust) * 0.14
            fire = 14.0 * (1 + 0.015 * np.sin(2 * np.pi * 0.4 * t))
            ph = 2 * np.pi * np.cumsum(fire) / SR
            pulse = np.clip(np.sin(ph), 0, 1) ** 6                                                            # one bang per firing
            eng = sum(np.sin(ph * h) * g for h, g in ((5, 0.5), (7, 0.4), (10, 0.3), (14, 0.2), (21, 0.12)))  # 70-294 Hz
            o += _bq(eng * (0.35 + 0.65 * pulse), "lowpass", 480) * 0.028
            o += _bq(rng.standard_normal(n), "bandpass", [90, 400]) * pulse * 0.05                            # exhaust chuff
            HW_BUMP = 0.9                                                                                     # = noir.HW_BUMP
            k = 0
            while k * HW_BUMP < total:
                at = k * HW_BUMP + HW_BUMP * 0.25                                                             # bump peak (sin max)
                im = _cc0("kenney_impactsounds/impactWood_light_*.ogg", rng)
                if im is not None: addo(_bq(_pitch(im, -5), "lowpass", 1200, 4)[:int(0.18 * SR)], at, 0.07 * (0.8 + 0.4 * rng.random()))
                if k % 3 == 1:
                    cr = _cc0("kenney_rpgaudio/creak*.ogg", rng)
                    if cr is not None: addo(_bq(_pitch(cr, -4)[:int(0.5 * SR)], "lowpass", 1600, 4), at + 0.05, 0.06)
                tt = np.arange(int(0.25 * SR)) / SR; e = np.sin(np.pi * tt / 0.25) ** 2
                addo(_bq(rng.standard_normal(len(tt)), "bandpass", [900, 2200], 4) * e, at + 0.03, 0.014)     # hay rustle
                k += 1
            k = 0
            while k * 0.22 < total:                                                                           # tyre crunch
                cr = _cc0("kenney_impactsounds/footstep_snow_*.ogg", rng)
                if cr is not None: addo(_bq(_pitch(cr, rng.uniform(-6, -3)), "lowpass", 1500, 4)[:int(0.2 * SR)], k * 0.22 + rng.uniform(-0.02, 0.02), 0.035)
                k += 1
        elif kind == "rink":   # (2026-12-26 12:29, Reel 82 Push Off) gliding on a frozen town pond at night: the still-pond air of
            # "ice" (low breeze in the pines, a far ice 'pew' now and then) + skate blades: Dad's backward C-cut strokes every 1.1 s (a
            # soft long scrape: band-passed noise 350-1600 Hz with a 0.08 s attack and 0.45 s decay, nothing above ~2 kHz so no hiss on
            # phones) + my own slower glide under them, and a faint low rumble of blades on hard ice (the 'hum' of a frozen lake).
            o += (_bq(rng.standard_normal(n), "lowpass", 220) * 0.5 + _bq(rng.standard_normal(n), "bandpass", [500, 1400]) * 0.04) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.04 * t)) * 0.13
            o += _bq(rng.standard_normal(n), "bandpass", [90, 260]) * 0.05
            for i in range(int(total / 7)):
                addo(ice_chirp(rng.uniform(0.6, 1.2), rng.uniform(1800, 3000), rng.uniform(120, 240), rng), rng.uniform(1.5, total - 2), rng.uniform(0.010, 0.020))
            k = 0
            while k * 1.1 < total:
                d_ = 0.55; tt = np.arange(int(d_ * SR)) / SR
                e = np.minimum(1, tt / 0.08) * np.exp(-np.maximum(0, tt - 0.08) / 0.18)
                sc = _bq(rng.standard_normal(len(tt)), "bandpass", [350, 1600]) * e
                addo(sc, k * 1.1 + rng.uniform(-0.03, 0.03), 0.10 * (0.8 + 0.4 * rng.random()))
                if k % 2 == 0:
                    tt2 = np.arange(int(0.9 * SR)) / SR; e2 = np.sin(np.pi * tt2 / 0.9) ** 2
                    addo(_bq(rng.standard_normal(len(tt2)), "bandpass", [250, 900]) * e2, k * 1.1 + 0.5, 0.05)
                k += 1
        elif kind == "ice":    # a frozen pond on a still night: almost silent air, the faintest moving breeze in the pines, and every few
            # seconds the ice itself 'singing' far away (quiet dispersive pew chirps, the sound frozen lakes really make)
            o += (_bq(rng.standard_normal(n), "lowpass", 220) * 0.5 + _bq(rng.standard_normal(n), "bandpass", [500, 1800]) * 0.05) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.04 * t)) * 0.14
            for i in range(int(total / 6)):
                addo(ice_chirp(rng.uniform(0.6, 1.2), rng.uniform(1800, 3200), rng.uniform(120, 260), rng), rng.uniform(1.5, total - 2), rng.uniform(0.012, 0.025))
        elif kind == "barn":  # (2026-12-24 05:29, scene `barn`) Grandpa's barn at midnight: wind pressing on the board walls (low body,
            # nothing above ~1 kHz, slow gusts) with a faint whistle through the board gaps (narrow band ~700 Hz, only on gust peaks),
            # Bessie's slow breaths on the picture's 4.2 s cow-bob clock (out-breath = soft low-passed noise puff 150-600 Hz),
            # rare straw rustles (band 1.5-4 kHz, very quiet) and the odd low board creak. No broadband hiss.
            gust = np.clip(0.5 + 0.5 * np.sin(2 * np.pi * 0.06 * t + 1.4 * np.sin(2 * np.pi * 0.021 * t)), 0, 1)
            o += _bq(rng.standard_normal(n), "lowpass", 300) * (0.45 + 0.55 * gust) * 0.15
            o += _bq(rng.standard_normal(n), "bandpass", [640, 760]) * np.clip(gust - 0.7, 0, 1) * 0.10
            ph0 = 4.2 * (0.25 - 1 / (2 * np.pi))
            for k in range(int(total / 4.2) + 1):
                at = ph0 + k * 4.2 + 1.4
                tb = np.arange(int(1.3 * SR)) / SR; eb = np.sin(np.pi * tb / 1.3) ** 2
                addo(_bq(rng.standard_normal(len(tb)), "bandpass", [150, 600]) * eb, at, 0.05)
            for i in range(int(total / 5)):
                tt = np.arange(int(0.35 * SR)) / SR; e = np.sin(np.pi * tt / 0.35) ** 2 * (0.5 + 0.5 * np.sin(tt * 90))
                addo(_bq(rng.standard_normal(len(tt)), "bandpass", [1500, 4000]) * e, rng.uniform(0.5, total - 0.6), 0.012)
            for i in range(int(total / 9)):
                tt = np.arange(int(0.6 * SR)) / SR; f = 95 + 25 * np.sin(tt * 7)
                cr = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / 0.6) * (0.6 + 0.4 * np.sign(np.sin(tt * 2 * np.pi * 38)))
                addo(_bq(cr, "lowpass", 700), rng.uniform(1, total - 1), 0.035)
        elif kind == "winterwin":  # (2026-12-16 08:45) bedroom by a closed, fogged window on a snowy night: the glass muffles the
            # outside, so the wind is a low pressing body (nothing above ~1 kHz), a soft radiator tick-tick in the room, the odd dry
            # snow grain flicked against the pane (tiny 3-6 kHz ticks, rare and quiet), and one far car hissing by on wet snow
            gust = np.clip(0.55 + 0.45 * np.sin(2 * np.pi * 0.05 * t + 1.2 * np.sin(2 * np.pi * 0.017 * t)), 0, 1)
            o += (_bq(rng.standard_normal(n), "lowpass", 260) * 0.8 + _bq(rng.standard_normal(n), "bandpass", [300, 900]) * 0.12 * gust) * (0.4 + 0.6 * gust) * 0.16
            for k in range(int(total / 2.6)):   # radiator: pairs of soft metallic ticks
                at = 0.9 + k * 2.6 + rng.uniform(-0.3, 0.3)
                for d in (0, rng.uniform(0.14, 0.22)):
                    tt, e = env(0.04, 0.0005, 120); addo(_bq(rng.standard_normal(len(tt)), "bandpass", [1400, 2600]) * e, at + d, 0.022)
            for i in range(int(total / 3)):     # snow grains on the glass
                tt, e = env(0.012, 0.0003, 400); addo(_bq(rng.standard_normal(len(tt)), "bandpass", [3000, 6000]) * e, rng.uniform(0.5, total - 0.5), rng.uniform(0.008, 0.016))
            if total > 12:                       # one far car passing on wet snow: slow swell of filtered hiss, panned by level only
                cl = 6.0; tt = np.arange(int(cl * SR)) / SR; sw = np.sin(np.pi * tt / cl) ** 2
                addo(_bq(rng.standard_normal(len(tt)), "bandpass", [250, 1200]) * sw, rng.uniform(4, total - cl - 1), 0.09)
        elif kind == "house":  # kitchen / living room at night: fridge compressor hum WITH harmonics (phones can't play 60 Hz),
            # a faint wall-clock tick every second, the odd pipe/house settle tick
            hum = sum(np.sin(2 * np.pi * f * t) * g for f, g in ((120, 0.5), (240, 0.35), (360, 0.2), (480, 0.1)))
            o += (hum * (0.8 + 0.2 * np.sin(2 * np.pi * 0.13 * t)) * 0.035 + _bq(rng.standard_normal(n), "lowpass", 260) * 0.05)
            for k in range(int(total)):
                tt, e = env(0.03, 0.0005, 160)
                addo(_bq(rng.standard_normal(len(tt)), "bandpass", [2500, 5000]) * e, k + 0.37, 0.05 if k % 2 else 0.035)
            for i in range(int(total / 8)):
                tt, e = env(0.08, 0.001, 60); addo(_bq(rng.standard_normal(len(tt)), "bandpass", [600, 2400]) * e, rng.uniform(1, total - 1), 0.06)
        elif kind == "simmer":  # (2026-12-30 16:29, Reel 108 Coin Dumpling) Grandma's kitchen at night, a pot of water simmering on the
            # stove across the room: fridge hum WITH harmonics (120-480 Hz, phones can't play 60 Hz), a steady low simmer bed (band
            # 150-600 Hz wobbled at 4-7 Hz so it bubbles), single bubble pops (short 300-1200 Hz blips, random 0.15-0.6 s apart), a soft
            # wooden-spoon scrape on her stir cycle (2.6 s = noir dumplings stir 2.4 rad/s), a faint wall-clock tick. Low-passed 3 kHz.
            hum = sum(np.sin(2 * np.pi * f * t) * g for f, g in ((120, 0.5), (240, 0.35), (360, 0.2), (480, 0.1)))
            o += hum * 0.028 + _bq(rng.standard_normal(n), "lowpass", 240) * 0.04
            wob = 0.55 + 0.25 * np.sin(2 * np.pi * 4.3 * t) + 0.2 * np.sin(2 * np.pi * 6.7 * t + 1.1)
            o += _bq(rng.standard_normal(n), "bandpass", [150, 600], 4) * wob * 0.035
            at = 0.1
            while at < total:
                d_ = rng.uniform(0.03, 0.07); tt = np.arange(int(d_ * SR)) / SR
                f0 = rng.uniform(300, 1200)
                addo(np.sin(2 * np.pi * (f0 + 900 * tt) * tt) * np.minimum(1, tt / 0.004) * np.exp(-tt * 70), at, 0.03 * rng.uniform(0.5, 1.0))
                at += rng.uniform(0.15, 0.6)
            at = 0.8
            while at < total:
                d_ = 0.7; tt = np.arange(int(d_ * SR)) / SR
                addo(_bq(rng.standard_normal(len(tt)), "bandpass", [400, 1500], 2) * np.sin(np.pi * tt / d_) ** 2, at, 0.018)
                at += 2.62
            for k in range(int(total)):
                tt, e = env(0.03, 0.0005, 160)
                addo(_bq(rng.standard_normal(len(tt)), "bandpass", [2000, 3500]) * e, k + 0.41, 0.025)
            o[:] = _bq(o, "lowpass", 3000)
        elif kind == "fort":   # (2026-12-18 19:50) INSIDE a blanket fort in the living room (scene `fort`). Was the plain "house" bed,
            # which put the wall-clock tick and fridge hum right in your ear. Under a blanket the room is muffled: the house hum is
            # low-passed hard (only its 120/240 Hz harmonics survive, quieter), the clock tick is gone, and what's CLOSE is: the
            # fairy-light plug transformer (a thin 240/360/480 Hz buzz that slowly beats, phone-audible), the air inside the fort
            # (a soft 200-700 Hz breath that swells every ~4 s, like your own breathing against the cloth) and the odd cloth shift
            # (a 0.4 s band-limited 900-3,000 Hz rustle). Nothing above ~3.5 kHz: no hiss block.
            hum = sum(np.sin(2 * np.pi * f * t) * g for f, g in ((120, 0.5), (240, 0.3)))
            o += hum * 0.018 + _bq(rng.standard_normal(n), "lowpass", 180) * 0.035
            buzz = sum(np.sin(2 * np.pi * f * t) * g for f, g in ((240, 0.5), (360, 0.3), (480, 0.18)))
            o += buzz * (0.75 + 0.25 * np.sin(2 * np.pi * 0.37 * t)) * 0.010
            breath = np.clip(np.sin(2 * np.pi * t / 4.1), 0, 1) ** 2
            o += _bq(rng.standard_normal(n), "bandpass", [200, 700]) * breath * 0.035
            for i in range(int(total / 5)):
                tt, e = env(0.4, 0.08, 7)
                addo(_bq(rng.standard_normal(len(tt)), "bandpass", [900, 3000]) * e, rng.uniform(1, total - 1), 0.035)
        elif kind == "plane":  # (2026-12-19 21:50) inside an airliner cabin on an overnight flight (scene `planeseat`): the jet
            # roar is a broadband LOW rumble (most energy 60-400 Hz, felt more than heard), a 120-450 Hz band phones can play, a soft
            # air-vent breath 600-1500 Hz, and a slow swell of the engines (0.05 Hz). Low-passed at 2.5 kHz overall: no hiss block.
            sw_ = 0.85 + 0.15 * np.sin(2 * np.pi * 0.05 * t)
            roar = _bq(rng.standard_normal(n), "lowpass", 380) * 0.9 + _bq(rng.standard_normal(n), "bandpass", [120, 450]) * 0.40
            vent = _bq(rng.standard_normal(n), "bandpass", [600, 1500]) * 0.035
            o += _bq((roar * 0.11 + vent) * sw_, "lowpass", 2500)
        elif kind == "pool":  # (2026-12-28 00:29, Reel 91 Marco) a hotel's INDOOR pool after hours (scene `hotelpool`): a big tiled
            # room = the air handler (lowpass 140 Hz noise + a very quiet 120 Hz partial), the filter pump gurgling in the gutters (band
            # 250-1100 Hz, amplitude-wobbled at 2-4 Hz so it bubbles), small laps against the tile every 1.2-2.6 s, and a ceiling drip
            # every ~3-5 s with a tiled-room echo (two quieter repeats at 90/210 ms). Low-passed at 3 kHz: no hiss block.
            o += _bq(rng.standard_normal(n), "lowpass", 140) * 0.10 + np.sin(2 * np.pi * 120 * t) * 0.004
            wob = 0.55 + 0.3 * np.sin(2 * np.pi * 2.3 * t) + 0.15 * np.sin(2 * np.pi * 3.7 * t + 1.1)
            o += _bq(rng.standard_normal(n), "bandpass", [250, 1100], 4) * wob * 0.035
            at = 0.4
            while at < total:
                d_ = rng.uniform(0.2, 0.45); tt = np.arange(int(d_ * SR)) / SR
                e = np.minimum(1, tt / 0.02) * np.exp(-tt * rng.uniform(7, 11))
                addo(_bq(rng.standard_normal(len(tt)), "bandpass", [180, 900], 4) * e, at, 0.06 * rng.uniform(0.6, 1.0))
                at += rng.uniform(1.2, 2.6)
            at = rng.uniform(1.0, 3.0)
            while at < total:
                tt = np.arange(int(0.09 * SR)) / SR
                fr = 1000 + 700 * np.minimum(1, tt / 0.03); ph_ = 2 * np.pi * np.cumsum(fr) / SR
                e = np.minimum(1, tt / 0.002) * np.exp(-tt * 40)
                for j, (dl, g) in enumerate(((0.0, 0.035), (0.09, 0.014), (0.21, 0.006))):
                    addo(np.sin(ph_) * e, at + dl, g)
                at += rng.uniform(3.0, 5.0)
            o[:] = _bq(o, "lowpass", 3000)
        elif kind == "yardtent":  # (2026-12-28 03:29, Reel 92 Blink Back) INSIDE a dome tent in a snowy backyard at night (scene
            # `yardtent`): still winter air outside (lowpass 180 Hz), the nylon breathing in slow gusts (a 400-1600 Hz flutter,
            # amplitude-modulated at 7-11 Hz only while a gust swells, ~every 5-8 s: that's the tent fabric, not hiss), Mom's slow
            # sleeping breath close by (a soft 250-900 Hz in-out every ~5 s, phone-audible but under the voice), a far furnace hum
            # from the house (60/120 Hz, very quiet) and a snow clump sliding off the flysheet now and then (short 200-700 Hz thump).
            # Low-passed at 3 kHz: no hiss block.
            o += _bq(rng.standard_normal(n), "lowpass", 180) * 0.08 + np.sin(2 * np.pi * 120 * t) * 0.003 + np.sin(2 * np.pi * 60 * t) * 0.004
            at = rng.uniform(0.5, 2.0)
            while at < total:
                d_ = rng.uniform(1.4, 2.4); tt = np.arange(int(d_ * SR)) / SR
                e = np.sin(np.pi * tt / d_) ** 2 * (0.6 + 0.4 * np.sin(2 * np.pi * rng.uniform(7, 11) * tt))
                addo(_bq(rng.standard_normal(len(tt)), "bandpass", [400, 1600], 4) * e, at, 0.030 * rng.uniform(0.7, 1.0))
                at += rng.uniform(5.0, 8.0)
            at = 0.8
            while at < total:
                for dl, d_, g in ((0.0, 1.5, 0.022), (1.9, 2.0, 0.016)):          # in, then the longer out
                    tt = np.arange(int(d_ * SR)) / SR
                    addo(_bq(rng.standard_normal(len(tt)), "bandpass", [250, 900], 2) * np.sin(np.pi * tt / d_) ** 2, at + dl, g)
                at += rng.uniform(4.6, 5.4)
            at = rng.uniform(3.0, 6.0)
            while at < total:
                tt = np.arange(int(0.25 * SR)) / SR
                addo(_bq(rng.standard_normal(len(tt)), "bandpass", [200, 700], 2) * np.minimum(1, tt / 0.01) * np.exp(-tt * 14), at, 0.05)
                at += rng.uniform(7.0, 11.0)
            o[:] = _bq(o, "lowpass", 3000)
        elif kind == "lake":  # (2026-12-27 06:29, Reel 87 Twenty Strokes) OUT on a still lake at night in a small rowboat (scene `rowboat`):
            # low open-water air (lowpass 220 Hz + a faint 300-700 Hz breeze on a slow swell), the hull sliding through water = a steady
            # gurgle (band 180-900 Hz order 4, amplitude-wobbled at 3-5 Hz so it bubbles, never a flat hiss), small laps on the planks every
            # ~1.3-2.4 s (soft slap 150-800 Hz + short trickle 800-2000 Hz), a far loon-like two-note call once (sine glide 600->900 Hz,
            # very quiet) and a wood creak now and then. Low-passed at 3 kHz overall: no hiss block. The strokes themselves are sfx
            # `oar_stroke` (only while Dad rows), drips are `oar_drips` (oars up).
            sw = 0.7 + 0.3 * np.sin(2 * np.pi * 0.06 * t + 1.0)
            o += _bq(rng.standard_normal(n), "lowpass", 220) * 0.09 + _bq(rng.standard_normal(n), "bandpass", [300, 700], 4) * 0.025 * sw
            wob = 0.6 + 0.25 * np.sin(2 * np.pi * 3.3 * t) + 0.15 * np.sin(2 * np.pi * 4.9 * t + 0.7)
            o += _bq(rng.standard_normal(n), "bandpass", [180, 900], 4) * wob * 0.045
            at = 0.3
            while at < total:
                d_ = rng.uniform(0.25, 0.5); tt = np.arange(int(d_ * SR)) / SR
                e = np.minimum(1, tt / 0.025) * np.exp(-tt * rng.uniform(6, 10))
                addo(_bq(rng.standard_normal(len(tt)), "bandpass", [150, 800], 4) * e, at, 0.07 * rng.uniform(0.6, 1.0))
                addo(_bq(rng.standard_normal(len(tt)), "bandpass", [800, 2000], 4) * e * np.exp(-tt * 8), at + 0.04, 0.012)
                at += rng.uniform(1.3, 2.4)
            if total > 6:
                tl_ = np.arange(int(1.6 * SR)) / SR; at = rng.uniform(3.0, min(8.0, total - 2))
                for j, (f0, f1) in enumerate(((600, 900), (900, 760))):
                    fr = f0 + (f1 - f0) * np.minimum(1, tl_ / 0.5); ph_ = 2 * np.pi * np.cumsum(fr) / SR
                    e = np.minimum(1, tl_ / 0.12) * np.minimum(1, np.maximum(0, 1.6 - tl_) / 0.5)
                    addo(np.sin(ph_) * e, at + j * 1.5, 0.010)
            for k in range(int(total / 7.0) + 1):
                cr = _cc0("kenney_rpgaudio/creak*.ogg", rng)
                if cr is not None: addo(_bq(_pitch(cr, -5)[:int(0.45 * SR)], "lowpass", 1600, 4), k * 7.0 + rng.uniform(2.0, 5.0), 0.05)
            o[:] = _bq(o, "lowpass", 3000)
        elif kind == "harbor":  # (2026-12-23 11:29, Reel 66 Hull Knock) INSIDE a small wooden boat at anchor (scene `hullbunk`):
            # water lapping on the hull = band-passed 150-900 Hz noise bursts on an irregular ~1.6 s swell (each lap = a soft slap +
            # a short trickle), a low hull resonance 70-160 Hz that swells with the roll (noir rock period 5.0 s), a rope/wood creak
            # every ~5 s on the roll's turn (recorded CC0 creak pitched down), and a far-off bell buoy now and then. Low-passed at
            # 3 kHz overall: no hiss block.
            roll = 0.75 + 0.25 * np.sin(2 * np.pi * t / 5.0)
            hull = _bq(rng.standard_normal(n), "lowpass", 160) * 0.9 * roll
            o += hull * 0.10
            at = 0.2
            while at < total:
                d_ = rng.uniform(0.25, 0.55); tt = np.arange(int(d_ * SR)) / SR
                e = np.minimum(1, tt / 0.03) * np.exp(-tt * rng.uniform(5, 9))
                addo(_bq(rng.standard_normal(len(tt)), "bandpass", [150, 900]) * e, at, 0.09 * rng.uniform(0.6, 1.0))
                addo(_bq(rng.standard_normal(len(tt)), "bandpass", [900, 2400]) * e * np.exp(-tt * 6), at + 0.05, 0.015)
                at += rng.uniform(1.1, 2.1)
            for k in range(int(total / 5.0) + 1):
                cr = _cc0("kenney_rpgaudio/creak*.ogg", rng)
                if cr is not None: addo(_bq(_pitch(cr, -6), "lowpass", 1800), k * 5.0 + 1.2 + rng.uniform(-0.2, 0.2), 0.10)
            for k in range(int(total / 9.0) + 1):
                tt = np.arange(int(2.5 * SR)) / SR
                bell = (np.sin(2 * np.pi * 523 * tt) + 0.4 * np.sin(2 * np.pi * 1307 * tt)) * np.exp(-tt * 1.6) * np.minimum(1, tt / 0.004)
                addo(_bq(bell, "lowpass", 2200), k * 9.0 + rng.uniform(3, 7), 0.018)
            o[:] = _bq(o, "lowpass", 3000)
        elif kind == "treehouse":  # (2026-12-23 12:29, Reel 67 Treehouse Bell) INSIDE a small plank treehouse in a bare tree on a
            # winter night (scene `treehouse`): wind gusting through bare branches = band-passed 250-1400 Hz noise on two slow
            # incommensurate swells (never constant), a low 60-140 Hz body of the tree/boards that rises with each gust, a branch/board
            # creak (recorded CC0 creak pitched -3 st) every ~6 s on a gust peak, and the rope tapping the door frame now and then (CC0
            # plank knock, -2 st, LP 1.5 kHz, very soft). Low-passed at 3 kHz overall: no hiss block.
            gust = 0.55 + 0.30 * np.sin(2 * np.pi * t / 7.3) + 0.15 * np.sin(2 * np.pi * t / 2.9 + 1.0)
            o += _bq(rng.standard_normal(n), "bandpass", [250, 1400]) * gust * 0.05
            o += _bq(rng.standard_normal(n), "lowpass", 140) * (0.6 + 0.4 * gust) * 0.08
            for k in range(int(total / 6.0) + 1):
                cr = _cc0("kenney_rpgaudio/creak*.ogg", rng)
                if cr is not None: addo(_bq(_pitch(cr, -3), "lowpass", 2000), k * 6.0 + 2.0 + rng.uniform(-0.6, 0.6), 0.07)
            at = 1.5
            while at < total:
                kn = _cc0("kenney_impactsounds/impactPlank_medium_*.ogg", rng)
                if kn is not None: addo(_bq(_pitch(kn, -2), "lowpass", 1500), at, 0.035)
                at += rng.uniform(3.5, 7.0)
            o[:] = _bq(o, "lowpass", 3000)
        elif kind == "church":  # (2026-12-24 00:29, Reel 74 Back Row) the back pew of a dark church at a candlelight service: big
            # still room air (low rumble under ~220 Hz + a very soft 300-900 Hz hall wash), now and then a far pew creak (CC0 creak pitched
            # down, band-limited, quiet) and a coat rustle a few seats away (CC0 cloth, low-passed). No singing, no organ (no music).
            o += (_bq(rng.standard_normal(n), "lowpass", 220) * 0.8 + _bq(rng.standard_normal(n), "bandpass", [300, 900]) * 0.10) * 0.14
            for k in range(int(total / 4.2)):
                cr = _cc0("kenney_rpgaudio/creak*.ogg", rng)
                if cr is not None: addo(_bq(_pitch(cr, -5)[:int(0.6 * SR)], "bandpass", [200, 1400]), 1.5 + k * 4.2 + rng.uniform(-0.8, 0.8), 0.022)
            for k in range(int(total / 3.1)):
                cl = _cc0("kenney_rpgaudio/cloth*.ogg", rng)
                if cl is not None: addo(_bq(cl, "lowpass", 1800), 0.8 + k * 3.1 + rng.uniform(-0.6, 0.6), 0.018)
        elif kind == "nyehall":  # (2026-12-25 22:29, Reel 79 First Foot) a dark front hall at midnight on New Year's Eve: still house
            # air (low body < 200 Hz), and fireworks OUTSIDE heard through the door: a muffled boom every ~1.1 s on noir._ff_fw's burst clock
            # (low thump 60-180 Hz + harmonics 150-700 Hz so phones play it, never sharp), a short crackle cluster after some bursts
            # (band 1.2-3.5 kHz, quiet), and now and then a far cheer wash (band 300-900 Hz noise swell). Low-passed at 3.5 kHz: no hiss.
            o += _bq(rng.standard_normal(n), "lowpass", 200) * 0.06
            k = 0
            while k * 1.1 < total:
                t0 = k * 1.1 + 0.37 * ((k * 7) % 3) + 0.06
                tt, e = env(0.6, 0.004, 7)
                bm = np.sin(2 * np.pi * (70 + 20 * rng.random()) * tt) * e
                addo(bm * 0.10, t0, 1.0); addo(_bq(np.tanh(bm * 4) * e, "bandpass", [150, 700]), t0, 0.035)
                if k % 2 == 0:
                    for c in range(int(rng.integers(4, 10))):
                        ct, ce = env(0.02, 0.0005, 200)
                        addo(_bq(rng.standard_normal(len(ct)) * ce, "bandpass", [1200, 3500]), t0 + 0.25 + rng.uniform(0, 0.5), 0.05)
                k += 1
            for c0 in np.arange(2.5, total, 7.0):
                L = int(2.5 * SR); sw = np.sin(np.pi * np.arange(L) / L) ** 2
                addo(_bq(rng.standard_normal(L), "bandpass", [300, 900]) * sw, c0 + rng.uniform(-0.8, 0.8), 0.018)
            o[:] = _bq(o, "lowpass", 3500)
        elif kind == "wheel":   # (2026-12-26 17:29, Reel 83 Guess Who) an open Ferris wheel car at the top, winter fair below: high
            # open-air wind (low body < 350 Hz in slow gusts), the fair far below as a muffled crowd/ride murmur (band 250-800 Hz swells),
            # the car's pin creaking on the picture's rock (kenney CC0 creak, band 200-1400 Hz, ~every 3.5 s), and the fireworks ON
            # noir._ff_fw's burst clock (the same one that lights our faces): open-air booms (low thump 55-160 Hz + band 150-700 Hz
            # harmonics so phones play them) + crackle tails (1.2-3.5 kHz, quiet). Low-passed at 3.8 kHz: no hiss block.
            gust = np.clip(0.5 + 0.5 * np.sin(2 * np.pi * 0.05 * t + 1.3 * np.sin(2 * np.pi * 0.017 * t)), 0, 1)
            o += _bq(rng.standard_normal(n), "lowpass", 350) * (0.45 + 0.55 * gust) * 0.16
            o += _bq(rng.standard_normal(n), "bandpass", [250, 800]) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.11 * t)) * 0.035
            for k in range(int(total / 3.5)):
                cr = _cc0("kenney_rpgaudio/creak*.ogg", rng)
                if cr is not None: addo(_bq(_pitch(cr, -3)[:int(0.7 * SR)], "bandpass", [200, 1400]), 1.2 + k * 3.5 + rng.uniform(-0.4, 0.4), 0.020)
            k = 0
            while k * 1.1 < total:
                t0 = k * 1.1 + 0.37 * ((k * 7) % 3) + 0.04 - 0.6     # noir.WL_FW_PHASE
                if t0 < 0: k += 1; continue
                tt, e = env(0.9, 0.003, 5)
                bm = np.sin(2 * np.pi * (55 + 25 * rng.random()) * tt) * e
                addo(bm * 0.13, t0, 1.0); addo(_bq(np.tanh(bm * 4) * e, "bandpass", [150, 700]), t0, 0.045)
                if k % 2 == 1:
                    for c in range(int(rng.integers(5, 12))):
                        ct, ce = env(0.02, 0.0005, 200)
                        addo(_bq(rng.standard_normal(len(ct)) * ce, "bandpass", [1200, 3500]), t0 + 0.3 + rng.uniform(0, 0.7), 0.04)
                k += 1
            o[:] = _bq(o, "lowpass", 3800)
        elif kind == "alley":  # (2026-12-28 15:29, Reel 96 Strike) an empty bowling alley after closing (scene `lanes`): big hall
            # air (low wash < 220 Hz + a soft 250-900 Hz hall band), the strip light's ballast hum (120/240/360 Hz, phones play 240+),
            # the neon sign's faint buzz that stutters with the picture (gated 180-500 Hz band), a far pinsetter machine ticking over
            # once (a dull 80-400 Hz mechanical churn, 2 s). Low-passed 2.4 kHz overall: no hiss block.
            o += _bq(rng.standard_normal(n), "lowpass", 220) * 0.07
            o += _bq(rng.standard_normal(n), "bandpass", [250, 900], 2) * 0.012 * (0.85 + 0.15 * np.sin(2 * np.pi * 0.11 * t))
            o += (np.sin(2 * np.pi * 120 * t) + 0.6 * np.sin(2 * np.pi * 240 * t) + 0.3 * np.sin(2 * np.pi * 360 * t)) * 0.006
            gate = (np.sin(t * 13.0) * np.sin(t * 3.7) < 0.7).astype(float)
            o += _bq(rng.standard_normal(n), "bandpass", [180, 500], 4) * 0.010 * lp(gate, int(0.02 * SR))
            at = rng.uniform(5.0, 10.0)
            if at < total:
                tt = np.arange(int(2.0 * SR)) / SR
                ch = _bq(rng.standard_normal(len(tt)), "bandpass", [80, 400], 2) * (0.6 + 0.4 * (np.sin(2 * np.pi * 6 * tt) > 0)) * np.sin(np.pi * tt / 2.0) ** 2
                addo(ch, at, 0.06)
            o[:] = _bq(o, "lowpass", 2400)
        elif kind == "drivethru":  # (2026-12-28 10:29, Reel 94 Drive-Thru) back seat of our car at a burger drive-thru speaker on a
            # snowy night (scene `drivethru`): the same idling engine as `tollidle` (50-200 Hz harmonics with a slow lope), the heater
            # fan a little softer, the menu board's ballast buzz (120 Hz + 240 Hz, louder than the toll lamps: it is right outside the
            # window), and the car ahead creeping forward once (a low 60-300 Hz swell, 2.5 s). Low-passed at 2.5 kHz: no hiss block.
            # The speaker's voice crackle is the `speaker` sfx on its shots.
            lope = 0.85 + 0.15 * np.sin(2 * np.pi * 0.9 * t) * np.sin(2 * np.pi * 0.23 * t + 0.4)
            eng = sum(np.sin(2 * np.pi * f * t + 0.2 * np.sin(2 * np.pi * 0.5 * t)) * g for f, g in ((50, 0.4), (75, 0.5), (100, 0.45), (150, 0.3), (200, 0.15)))
            o += eng * 0.026 * lope + _bq(rng.standard_normal(n), "lowpass", 160) * 0.05
            fan = _bq(rng.standard_normal(n), "bandpass", [300, 1100], 4) * (0.8 + 0.2 * np.sin(2 * np.pi * 3.1 * t))
            o += fan * 0.016 + (np.sin(2 * np.pi * 120 * t) + 0.5 * np.sin(2 * np.pi * 240 * t)) * 0.006 * (0.9 + 0.1 * np.sin(2 * np.pi * 0.3 * t))
            at = rng.uniform(4.0, 9.0)
            if at < total:
                tt = np.arange(int(2.5 * SR)) / SR
                addo(_bq(rng.standard_normal(len(tt)), "bandpass", [60, 300], 2) * np.sin(np.pi * tt / 2.5) ** 2, at, 0.08)
            o[:] = _bq(o, "lowpass", 2500)
        elif kind == "driveway":  # (2026-12-28 18:29, Reel 97 Shadow Dog) back seat of our car, parked in the driveway with the
            # engine IDLING and the headlights on the garage door, light snow: the tollidle engine (75/100/150/200 Hz harmonics with a
            # slow lope) + heater fan, no sodium buzz, and soft snow wind outside the glass (band 200-900 Hz, slow gusts every ~5 s).
            # Low-passed at 2.4 kHz overall: no hiss block.
            lope = 0.85 + 0.15 * np.sin(2 * np.pi * 0.9 * t) * np.sin(2 * np.pi * 0.23 * t + 0.4)
            eng = sum(np.sin(2 * np.pi * f * t + 0.2 * np.sin(2 * np.pi * 0.5 * t)) * g for f, g in ((50, 0.4), (75, 0.5), (100, 0.45), (150, 0.3), (200, 0.15)))
            o += eng * 0.026 * lope + _bq(rng.standard_normal(n), "lowpass", 160) * 0.05
            o += _bq(rng.standard_normal(n), "bandpass", [300, 1100], 4) * (0.8 + 0.2 * np.sin(2 * np.pi * 3.1 * t)) * 0.016
            gust = 0.35 + 0.65 * np.sin(np.pi * ((t / 5.2) % 1.0)) ** 4
            o += _bq(rng.standard_normal(n), "bandpass", [200, 900], 2) * gust * 0.03
            o[:] = _bq(o, "lowpass", 2400)
        elif kind == "crossing":  # (2026-12-29 16:29, Reel 102 Feet Up) Grandpa's pickup idling at a railroad crossing, a freight
            # going by (scene `crossing`): the tollidle engine (50-200 Hz harmonics with a lope), the crossing bell outside on the
            # flasher clock (noir._cr_flash: 1.05 Hz, one strike per lamp = 2.1 strikes/s; modal bell f0 ~760 Hz, partials < 3.2 kHz,
            # heard through glass), the freight's rumble (40-330 Hz, phones play the 110-330 band) and its wheel clacks: two knocks
            # 0.11 s apart every 0.885 s (460 px car / 520 px/s, the picture's car rate). Low-passed at 3 kHz: no hiss block.
            lope = 0.85 + 0.15 * np.sin(2 * np.pi * 0.9 * t) * np.sin(2 * np.pi * 0.23 * t + 0.4)
            eng = sum(np.sin(2 * np.pi * f * t + 0.2 * np.sin(2 * np.pi * 0.5 * t)) * g for f, g in ((50, 0.4), (75, 0.5), (100, 0.45), (150, 0.3), (200, 0.15)))
            o += eng * 0.020 * lope
            body = _bq(rng.standard_normal(n), "lowpass", 160) * 0.9 + _bq(rng.standard_normal(n), "bandpass", [110, 330]) * 0.35
            o += body * 0.09 * (0.85 + 0.15 * np.sin(2 * np.pi * 0.3 * t))
            for k in range(int(total / 0.885) + 1):
                for dd, g in ((0.0, 0.06), (0.11, 0.05)):
                    tt, e = env(0.08, 0.001, 50)
                    addo(_bq(rng.standard_normal(len(tt)), "bandpass", [90, 700]) * e, k * 0.885 + dd + 0.2, g)
            for k in range(int(total * 2.1) + 1):
                tt = np.arange(int(0.45 * SR)) / SR; e = np.exp(-tt * 9.0) * np.minimum(1, tt / 0.002)
                bell = (np.sin(2 * np.pi * 760 * tt) + 0.5 * np.sin(2 * np.pi * 760 * 2.76 * tt) * np.exp(-tt * 6) + 0.25 * np.sin(2 * np.pi * 760 * 4.1 * tt) * np.exp(-tt * 12)) * e
                addo(_bq(bell, "lowpass", 3200), k / 2.1 + 0.17 / 1.05, 0.030)
            o[:] = _bq(o, "lowpass", 3000)
        elif kind == "tollidle":  # (2026-12-28 04:29, Reel 93 Wave Back) back seat of our car, stopped at a highway toll booth on a
            # snowy night (scene `tollbooth`): the engine IDLING (~750 rpm: phones play its 75/100/150/200 Hz harmonics, with a slow
            # lope so it breathes, not a flat tone), the heater fan (band 300-1100 Hz, steady but amplitude-wobbled so it is air, not hiss),
            # the sodium lamps' faint 120 Hz buzz outside, and a passing truck on the next lane once (a low swell 60-400 Hz, 3 s).
            # Low-passed at 2.5 kHz overall: no hiss block. Dad's breathing is the `snore` sfx on his shots.
            lope = 0.85 + 0.15 * np.sin(2 * np.pi * 0.9 * t) * np.sin(2 * np.pi * 0.23 * t + 0.4)
            eng = sum(np.sin(2 * np.pi * f * t + 0.2 * np.sin(2 * np.pi * 0.5 * t)) * g for f, g in ((50, 0.4), (75, 0.5), (100, 0.45), (150, 0.3), (200, 0.15)))
            o += eng * 0.028 * lope + _bq(rng.standard_normal(n), "lowpass", 160) * 0.06
            fan = _bq(rng.standard_normal(n), "bandpass", [300, 1100], 4) * (0.8 + 0.2 * np.sin(2 * np.pi * 3.1 * t))
            o += fan * 0.022 + np.sin(2 * np.pi * 120 * t) * 0.0025
            at = rng.uniform(6.0, 12.0)
            if at < total:
                tt = np.arange(int(3.0 * SR)) / SR
                addo(_bq(rng.standard_normal(len(tt)), "bandpass", [60, 400], 2) * np.sin(np.pi * tt / 3.0) ** 2, at, 0.10)
            o[:] = _bq(o, "lowpass", 2500)
        elif kind == "carwash":  # (2026-12-25 23:29, Reel 80 Car Wash) inside a car in a tunnel car wash: heard THROUGH the glass, so
            # everything is low-passed: conveyor/drive rumble (< 160 Hz), the spray as band-limited noise 400-2200 Hz pulsing slowly as the
            # jets pass, the brush drum whirring = 200-1200 Hz noise amplitude-modulated at ~6 Hz (strands slapping) on a slow swell
            # (it comes and goes), water drumming on the roof (soft CC0 impactSoft taps, low-passed), and a CC0 creak of the car on the
            # conveyor now and then. Low-passed at 2.8 kHz overall: no hiss block.
            sw = 0.55 + 0.45 * np.sin(2 * np.pi * t / 9.0)
            o += _bq(rng.standard_normal(n), "lowpass", 160) * 0.10
            o += _bq(rng.standard_normal(n), "bandpass", [400, 2200]) * (0.5 + 0.5 * np.sin(2 * np.pi * t / 3.7) ** 2) * 0.035
            o += _bq(rng.standard_normal(n), "bandpass", [200, 1200]) * sw * (0.6 + 0.4 * np.sin(2 * np.pi * 6.0 * t)) * 0.05
            at = 0.2
            while at < total:
                im = _cc0("kenney_impactsounds/impactSoft_medium_*.ogg", rng)
                if im is not None: addo(_bq(_pitch(im, rng.uniform(-6, -2)), "lowpass", 1400)[:int(0.15 * SR)], at, 0.018)
                at += rng.uniform(0.08, 0.25)
            for k in range(int(total / 5.5)):
                cr = _cc0("kenney_rpgaudio/creak*.ogg", rng)
                if cr is not None: addo(_bq(_pitch(cr, -6)[:int(0.5 * SR)], "bandpass", [150, 1200]), 2.0 + k * 5.5 + rng.uniform(-0.7, 0.7), 0.03)
            o[:] = _bq(o, "lowpass", 2800)
        elif kind == "cinema":  # (2027-01-01 02:29, Reel 118 Popcorn) the back row of a nearly empty movie theater during the trailers
            # (scene `cinema`): a big quiet room's air handling (lowpass 200 Hz + a faint 250-600 Hz band phones hear), the projector
            # booth fan behind us (120/240 Hz hum, very low), and the trailer's soundtrack far away through the room = low-passed
            # (<800 Hz) rumble swells that change every ~2.4 s like the picture's cuts, with a soft low "braam" hit on some cuts.
            # Low-passed at 2.0 kHz overall: a muffled, distant soundtrack, never hiss, never in the way of the narration.
            o += _bq(rng.standard_normal(n), "lowpass", 200) * 0.08 + _bq(rng.standard_normal(n), "bandpass", [250, 600]) * 0.008
            o += (np.sin(2 * np.pi * 120 * t) + 0.4 * np.sin(2 * np.pi * 240 * t)) * 0.004
            cutp = (t % 2.4) / 2.4
            sw = (0.35 + 0.65 * np.sin(np.pi * cutp) ** 2) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.13 * t))
            o += _bq(rng.standard_normal(n), "bandpass", [90, 800], 2) * sw * 0.045
            k = 0
            while k * 2.4 < total:
                if k % 2 == 1:
                    tt, e = env(1.6, 0.02, 2.5)
                    br = sum(np.sin(2 * np.pi * f * tt) for f in (55, 110, 165, 220)) / 4 * e
                    addo(_bq(np.tanh(br * 3), "lowpass", 700), k * 2.4 + 0.05, 0.05)
                k += 1
            o[:] = _bq(o, "lowpass", 2000)
        elif kind == "shoehall":  # (2027-01-02 10:29, Reel 126 Three Kings) a front hall at night, the door glass between us and the
            # driveway where Abuela is warming the car: a house air bed (lowpass 190 Hz + a quiet 250-700 Hz band phones hear), the car
            # idling outside THROUGH the glass (30 Hz firing pulse on a 60/90/120 Hz body, low-passed at 400 Hz, steady, very low), her
            # ice-scraper strokes on the windshield (band 900-2,600 Hz, 0.35 s eased strokes in pairs every 3-5 s, muffled by the
            # glass: LP 2.2 kHz) and the furnace ticking in the wall now and then (band 1.5-3 kHz, 10 ms). LP 3 kHz overall: no hiss.
            o += _bq(rng.standard_normal(n), "lowpass", 190) * 0.05 + _bq(rng.standard_normal(n), "bandpass", [250, 700]) * 0.005
            fire = 0.55 + 0.45 * np.sin(2 * np.pi * 30 * t) ** 2
            o += _bq((np.sin(2 * np.pi * 60 * t) + 0.6 * np.sin(2 * np.pi * 90 * t) + 0.4 * np.sin(2 * np.pi * 120 * t)) * fire, "lowpass", 400) * 0.005
            at = rng.uniform(0.8, 2.5)
            while at < total:
                for k in range(2):
                    d = 0.35; tt = np.arange(int(d * SR)) / SR; e = np.sin(np.pi * tt / d) ** 2
                    addo(_bq(_bq(rng.standard_normal(len(tt)), "bandpass", [900, 2600]) * e, "lowpass", 2200), at + k * 0.45, 0.010)
                at += rng.uniform(3.0, 5.0)
            at = rng.uniform(3.0, 7.0)
            while at < total:
                tt, e = env(0.010, 0.0005, 400); addo(_bq(rng.standard_normal(len(tt)), "bandpass", [1500, 3000]) * e, at, 0.008)
                at += rng.uniform(6.0, 11.0)
            o[:] = _bq(o, "lowpass", 3000)
        elif kind == "ovenkitchen":  # (2027-01-02 09:29, Reel 128 Oven Knock) a dark kitchen at night with the oven on: a room air bed
            # (lowpass 200 Hz + a quiet 250-700 Hz band phones hear), the oven's convection fan hum (100/200/300 Hz, low, steady), the
            # element's slow tick as it cycles (band 2-4 kHz, 8 ms, every 3-6 s, very low), the fridge compressor now and then (60/120 Hz
            # swell, 6-9 s) and the TV murmuring in the next room (band 300-1,100 Hz noise with a talk envelope, very low). LP 3 kHz.
            o += _bq(rng.standard_normal(n), "lowpass", 200) * 0.05 + _bq(rng.standard_normal(n), "bandpass", [250, 700]) * 0.005
            o += (np.sin(2 * np.pi * 100 * t) + 0.6 * np.sin(2 * np.pi * 200 * t) + 0.3 * np.sin(2 * np.pi * 300 * t)) * 0.004 * (0.92 + 0.08 * np.sin(2 * np.pi * 0.4 * t))
            at = rng.uniform(1.0, 3.0)
            while at < total:
                tt, e = env(0.008, 0.0005, 400); addo(_bq(rng.standard_normal(len(tt)), "bandpass", [2000, 4000]) * e, at, 0.010)
                at += rng.uniform(3.0, 6.0)
            at = rng.uniform(4.0, 8.0)
            while at < total:
                tt, e = env(7.0, 2.0, 0.5); addo((np.sin(2 * np.pi * 60 * tt) + 0.5 * np.sin(2 * np.pi * 120 * tt)) * e, at, 0.004)
                at += rng.uniform(14.0, 20.0)
            talk = (np.abs(np.sin(2 * np.pi * 2.4 * t)) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.23 * t)) > 0.5).astype(float)
            o += _bq(_bq(rng.standard_normal(n), "bandpass", [300, 1100]) * _bq(talk, "lowpass", 20), "lowpass", 1200) * 0.005
            o[:] = _bq(o, "lowpass", 3000)
        elif kind == "busstop":  # (2027-01-02 04:29, Reel 125 Porch Light) a suburban curb at 6:45 AM before dawn in snow: outdoor air
            # bed (lowpass 170 Hz + a quiet 250-700 Hz band phones hear), the sodium streetlight's ballast hum (120/240 Hz, very low,
            # slow flutter), soft snow-wind swells (band 220-650 Hz), a far snowplow scrape swell now and then (band 300-900 Hz, 3-5 s)
            # and the kitchen radio through the glass (band 300-1,000 Hz, a slow talk envelope, very low). Low-passed at 3 kHz: no hiss.
            o += _bq(rng.standard_normal(n), "lowpass", 170) * 0.06 + _bq(rng.standard_normal(n), "bandpass", [250, 700]) * 0.006
            o += (np.sin(2 * np.pi * 120 * t) + 0.5 * np.sin(2 * np.pi * 240 * t)) * 0.003 * (0.85 + 0.15 * np.sin(2 * np.pi * 0.6 * t))
            o += _bq(rng.standard_normal(n), "bandpass", [220, 650]) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.06 * t + 0.4)) * 0.009
            at = rng.uniform(2.0, 5.0)
            while at < total:
                tt, e = env(4.0, 1.5, 0.8); addo(_bq(rng.standard_normal(len(tt)), "bandpass", [300, 900]) * e, at, 0.008)
                at += rng.uniform(10.0, 16.0)
            talk = (np.abs(np.sin(2 * np.pi * 2.2 * t)) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.27 * t)) > 0.5).astype(float)
            o += _bq(_bq(rng.standard_normal(n), "bandpass", [300, 1000]) * _bq(talk, "lowpass", 20), "lowpass", 1200) * 0.005
            o[:] = _bq(o, "lowpass", 3000)
        elif kind == "hoopyard":  # (2027-01-01 20:29, Reel 124 Bounce Pass) a shoveled driveway on a still winter night under the garage
            # floodlight: an outdoor air bed (lowpass 180 Hz + a quiet 250-700 Hz band phones hear), the floodlight's ballast buzz (120/240/
            # 360 Hz, very low, a slight flutter), soft snow-wind swells (band 200-600 Hz), a far highway swell now and then (band 150-500 Hz,
            # 4-6 s) and Dad's muffled phone voice from the upstairs window (band 250-900 Hz noise with a talking envelope, very low).
            # Low-passed at 3 kHz: no hiss block.
            o += _bq(rng.standard_normal(n), "lowpass", 180) * 0.06 + _bq(rng.standard_normal(n), "bandpass", [250, 700]) * 0.006
            o += (np.sin(2 * np.pi * 120 * t) + 0.6 * np.sin(2 * np.pi * 240 * t) + 0.3 * np.sin(2 * np.pi * 360 * t)) * 0.0035 * (0.9 + 0.1 * np.sin(2 * np.pi * 7.3 * t))
            o += _bq(rng.standard_normal(n), "bandpass", [200, 600]) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.07 * t + 1.1)) * 0.009
            at = rng.uniform(1.0, 3.0)
            while at < total:
                tt, e = env(5.0, 2.0, 0.6); addo(_bq(rng.standard_normal(len(tt)), "bandpass", [150, 500]) * e, at, 0.010)
                at += rng.uniform(9.0, 14.0)
            talk = (np.abs(np.sin(2 * np.pi * 2.6 * t)) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.31 * t)) > 0.45).astype(float)
            o += _bq(_bq(rng.standard_normal(n), "bandpass", [250, 900]) * _bq(talk, "lowpass", 20), "lowpass", 1200) * 0.006
            o[:] = _bq(o, "lowpass", 3000)
        elif kind == "aquarium":  # (2027-01-02 17:29, Reel 131 Shark Glass) a dim aquarium hall after hours-ish: a room air bed (lowpass
            # 170 Hz + a quiet 250-700 Hz band phones hear), the tank's pump/filter hum (60/120/180 Hz with a slow beat, band 80-400 Hz, very
            # low), the bubbler's soft stream (band 400-1,800 Hz noise gated in small random blips), and a far crowd murmur from the gift
            # shop (band 250-900 Hz gated like talk, very low). Low-passed at 3 kHz: no hiss block.
            o += _bq(rng.standard_normal(n), "lowpass", 170) * 0.06 + _bq(rng.standard_normal(n), "bandpass", [250, 700]) * 0.006
            hum = (np.sin(2 * np.pi * 60 * t) + 0.6 * np.sin(2 * np.pi * 120 * t) + 0.3 * np.sin(2 * np.pi * 181 * t)) * (0.85 + 0.15 * np.sin(2 * np.pi * 0.2 * t))
            o += _bq(hum, "bandpass", [80, 400]) * 0.004
            gate = (_bq(rng.standard_normal(n), "lowpass", 12) > 0.4).astype(float)
            o += _bq(rng.standard_normal(n), "bandpass", [400, 1800]) * _bq(gate, "lowpass", 40) * 0.004
            talk = (np.abs(np.sin(2 * np.pi * 2.3 * t)) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.27 * t)) > 0.5).astype(float)
            o += _bq(_bq(rng.standard_normal(n), "bandpass", [250, 900]) * _bq(talk, "lowpass", 20), "lowpass", 1200) * 0.005
            o[:] = _bq(o, "lowpass", 3000)
        elif kind == "gasstation":  # (2027-01-02 15:29, Reel 130 Pump Four) inside a parked car at a gas station at night, engine off:
            # a cabin air bed (lowpass 160 Hz + a quiet 250-700 Hz band phones hear), the canopy's fluorescent ballast hum heard through the
            # glass (120/240/360 Hz with a slow beat, band-passed 100-500 Hz so it is a hum, not a whine, very low), highway swells passing
            # behind the station (band 150-600 Hz, 3-5 s, every 7-12 s), and the pump's soft price-tick clicks now and then (band 1.2-3 kHz,
            # 10 ms, very low). Low-passed at 3 kHz: no hiss block.
            o += _bq(rng.standard_normal(n), "lowpass", 160) * 0.06 + _bq(rng.standard_normal(n), "bandpass", [250, 700]) * 0.006
            hum = (np.sin(2 * np.pi * 120 * t) + 0.5 * np.sin(2 * np.pi * 240 * t) + 0.3 * np.sin(2 * np.pi * 361 * t)) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.3 * t))
            o += _bq(hum, "bandpass", [100, 500]) * 0.0035
            at = rng.uniform(1.0, 3.0)
            while at < total:
                tt, e = env(rng.uniform(3.0, 5.0), 1.6, 0.8); addo(_bq(rng.standard_normal(len(tt)), "bandpass", [150, 600]) * e, at, 0.012)
                at += rng.uniform(7.0, 12.0)
            at = rng.uniform(0.5, 2.0)
            while at < total:
                tt, e = env(0.010, 0.0005, 300); addo(_bq(rng.standard_normal(len(tt)), "bandpass", [1200, 3000]) * e, at, 0.006)
                at += rng.uniform(2.5, 5.0)
            o[:] = _bq(o, "lowpass", 3000)
        elif kind == "frontsnow":  # (2027-01-02 12:29, Reel 129 Snowman) a front yard in fresh snow on a windless night: an outdoor air bed
            # (lowpass 180 Hz + a quiet 250-700 Hz band phones hear), soft snowfall hush (band 300-900 Hz, slow swell), a far plow swell now and
            # then (band 120-450 Hz, 5-7 s) and, through the front window, the kitchen: a spoon stirring a mug (two soft clinks, band
            # 1.5-3 kHz, very low, every 4-7 s). Low-passed at 3 kHz: no hiss block.
            o += _bq(rng.standard_normal(n), "lowpass", 180) * 0.06 + _bq(rng.standard_normal(n), "bandpass", [250, 700]) * 0.006
            o += _bq(rng.standard_normal(n), "bandpass", [300, 900]) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.05 * t + 0.4)) * 0.008
            at = rng.uniform(2.0, 4.0)
            while at < total:
                tt, e = env(6.0, 2.5, 0.5); addo(_bq(rng.standard_normal(len(tt)), "bandpass", [120, 450]) * e, at, 0.010)
                at += rng.uniform(11.0, 16.0)
            at = rng.uniform(1.0, 3.0)
            while at < total:
                for off in (0.0, 0.32):
                    tt, e = env(0.12, 0.001, 35); addo((np.sin(2 * np.pi * 2350 * tt) + 0.4 * np.sin(2 * np.pi * 1610 * tt)) * e, at + off, 0.0025)
                at += rng.uniform(4.0, 7.0)
            o[:] = _bq(o, "lowpass", 3000)
        elif kind == "stargaze":  # (2027-01-01 17:29, Reel 123 Stargazing) a snowy back yard on a still, clear winter night by the
            # telescope: an outdoor air bed (lowpass 180 Hz + a quiet 250-700 Hz band phones hear), soft wind swells (band 200-600 Hz), and
            # Dad rummaging in the open garage across the yard: sparse tool clinks (CC0 metalClick pitched down 5-8 st, band 700-2,800 Hz,
            # very low, every 1.8-3.6 s) + a drawer slide now and then (band 300-1,200 Hz, 0.35 s, very low). Low-passed at 3 kHz: no hiss.
            o += _bq(rng.standard_normal(n), "lowpass", 180) * 0.06 + _bq(rng.standard_normal(n), "bandpass", [250, 700]) * 0.007
            o += _bq(rng.standard_normal(n), "bandpass", [200, 600]) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.06 * t + 0.4)) * 0.010
            mc = _cc0("kenney_rpgaudio/metalClick.ogg", rng)
            at = rng.uniform(0.6, 1.4)
            while at < total:
                if mc is not None and rng.random() < 0.75:
                    addo(_bq(_pitch(mc, -rng.uniform(5, 8)), "bandpass", [700, 2800])[:int(0.12 * SR)], at, 0.018)
                else:
                    tt, e = env(0.35, 0.05, 6); addo(_bq(rng.standard_normal(len(tt)), "bandpass", [300, 1200]) * e, at, 0.010)
                at += rng.uniform(1.8, 3.6)
            o[:] = _bq(o, "lowpass", 3000)
        elif kind == "basement":  # (2027-01-01 14:29, Reel 122 Train Set) Grandpa's basement at night by the train table: a furnace
            # rumble (lowpass 120 Hz noise), a room air band phones hear (250-700 Hz, quiet), the train transformer's hum (60/120 Hz, very
            # low), and the model train going round: rail-joint clicks in pairs every ~0.42 s (band 1-3 kHz, very low) that swell as it
            # comes round the near side and fade at the back (14 s loop, same as the picture). Low-passed at 3 kHz: no hiss block.
            o += _bq(rng.standard_normal(n), "lowpass", 120) * 0.08 + _bq(rng.standard_normal(n), "bandpass", [250, 700]) * 0.007
            o += (np.sin(2 * np.pi * 60 * t) + 0.5 * np.sin(2 * np.pi * 120 * t)) * 0.004
            at = 0.2
            while at < total:
                sw = 0.35 + 0.65 * (0.5 + 0.5 * np.sin(2 * np.pi * at / 14.0 + 0.9))
                for dt in (0.0, 0.07):
                    tt, e = env(0.012, 0.0005, 300); addo(_bq(rng.standard_normal(len(tt)), "bandpass", [1000, 3000]) * e, at + dt, 0.010 * sw)
                at += 0.42
            o[:] = _bq(o, "lowpass", 3000)
        elif kind == "sink":  # (2027-01-01 11:29, Reel 121 Dishes) Grandma's kitchen sink at night: a room air bed (lowpass 220 Hz + a quiet
            # 250-700 Hz band phones hear), the fridge compressor hum (60/120 Hz, very low), wind pressing on the window over the sink
            # (band 200-600 Hz, slow swells), the faucet's slow drip into the dishwater (a 35 ms sine chirp 650 -> 1,400 Hz every 1.3-2.8 s,
            # very low) and a soft suds crackle (sparse 2-4 kHz ticks at very low level). Low-passed at 3 kHz overall: no hiss block.
            o += (np.sin(2 * np.pi * 60 * t) + 0.5 * np.sin(2 * np.pi * 120 * t)) * 0.004
            o += _bq(rng.standard_normal(n), "lowpass", 220) * 0.07 + _bq(rng.standard_normal(n), "bandpass", [250, 700]) * 0.008
            o += _bq(rng.standard_normal(n), "bandpass", [200, 600]) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.07 * t + 1.0)) * 0.010
            at = rng.uniform(0.4, 1.2)
            while at < total:
                L = int(0.035 * SR); tt = np.arange(L) / SR
                addo(np.sin(2 * np.pi * np.cumsum(650 + 750 * tt / 0.035) / SR) * np.sin(np.pi * tt / 0.035), at, 0.012)
                at += rng.uniform(1.3, 2.8)
            for _ in range(int(total * 6)):
                tt, e = env(0.004, 0.0005, 900); addo(_bq(rng.standard_normal(len(tt)), "bandpass", [2000, 4000]) * e, rng.uniform(0, total), 0.004)
            o[:] = _bq(o, "lowpass", 3000)
        elif kind == "arcade":  # (2027-01-01 08:29, Reel 120 Claw) a pizza-place arcade at night, standing at the claw machine (scene
            # `arcade`): the cabinet's fluorescent/ballast hum right in front of us (60/120/180 Hz, very low), a room air bed (lowpass 220 Hz
            # + a quiet 250-700 Hz band phones hear), far diners' murmur (band 250-900 Hz, slow swells), and other machines' attract-mode
            # bleeps far across the room (short soft sine blips 600-1,400 Hz every ~0.7-1.8 s at very low level, low-passed). Low-passed at
            # 2.6 kHz overall: busy but distant, no hiss block, never over the narration.
            o += (np.sin(2 * np.pi * 60 * t) + 0.5 * np.sin(2 * np.pi * 120 * t) + 0.2 * np.sin(2 * np.pi * 180 * t)) * 0.005
            o += _bq(rng.standard_normal(n), "lowpass", 220) * 0.07 + _bq(rng.standard_normal(n), "bandpass", [250, 700]) * 0.008
            o += _bq(rng.standard_normal(n), "bandpass", [250, 900]) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.09 * t)) * 0.012
            at = rng.uniform(0.3, 1.0)
            while at < total:
                f = rng.choice([660, 784, 880, 988, 1175, 1319]); tt, e = env(0.09, 0.004, 30)
                addo(np.sin(2 * np.pi * f * tt) * e, at, 0.006)
                if rng.random() < 0.4: addo(np.sin(2 * np.pi * f * 1.5 * tt) * e, at + 0.1, 0.005)
                at += rng.uniform(0.7, 1.8)
            o[:] = _bq(o, "lowpass", 2600)
        elif kind == "mall":  # (2026-12-29 20:29, Reel 103 High Five) an empty two-level mall atrium after closing, riding the
            # escalator (scene `escalator`): the escalator drive (a 50 Hz motor + 100 Hz harmonic with a slow wobble), the step chain's
            # soft comb clacks every 0.42 s (band 200-900 Hz, short), a big empty-room HVAC air bed (lowpass 220 Hz + a quiet 250-700 Hz
            # band so phones hear it), and a far roll-down grate rattle once. Low-passed at 2.4 kHz overall: no hiss block.
            o += (np.sin(2 * np.pi * 50 * t) + 0.45 * np.sin(2 * np.pi * 100 * t + 0.4 * np.sin(t * 0.6))) * 0.020
            o += _bq(rng.standard_normal(n), "lowpass", 220) * 0.09 + _bq(rng.standard_normal(n), "bandpass", [250, 700]) * 0.010
            for k in range(int(total / 0.42) + 1):
                tt, e = env(0.05, 0.001, 70)
                addo(_bq(rng.standard_normal(len(tt)), "bandpass", [200, 900]) * e, k * 0.42 + 0.1, 0.018)
            at = rng.uniform(5.0, 9.0); tt = np.arange(int(1.6 * SR)) / SR
            addo(_bq(rng.standard_normal(len(tt)), "bandpass", [150, 800]) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 14 * tt))) * np.sin(np.pi * tt / 1.6), at, 0.020)
            o[:] = _bq(o, "lowpass", 2400)
        elif kind == "atvtow":  # (2026-12-30 04:29, Reel 105 Thumbs Up) towed on an inner tube behind Uncle Ray's ATV across a snowy
            # field (scene `sledtow`): a single-cylinder four-stroke AHEAD of me (firing ~22-28 Hz with throttle swells -> phones hear
            # its 2nd-8th harmonics, 45-220 Hz, plus exhaust bark 250-700 Hz), knobby tires chattering on crust (band 150-700 Hz
            # modulated ~18 Hz), the tube hissing over snow (250-1300 Hz, quiet, swelling) and a soft thump each time the tube hops a
            # ridge (~1.7 s, jittered, < 380 Hz). Low-passed at 2.2 kHz overall: no hiss block.
            thr = 0.8 + 0.2 * np.sin(2 * np.pi * 0.11 * t + 0.6 * np.sin(2 * np.pi * 0.05 * t))
            ph = 2 * np.pi * np.cumsum(22 + 6 * thr) / SR
            eng = sum(np.sin(ph * h + 0.3 * h) / h ** 0.6 for h in (2, 3, 4, 6, 8))
            o += _bq(eng, "lowpass", 600) * 0.034 * thr
            o += _bq(rng.standard_normal(n), "bandpass", [250, 700]) * np.clip(np.sin(ph), 0, 1) * 0.014
            o += _bq(rng.standard_normal(n), "bandpass", [150, 700]) * (0.6 + 0.4 * np.sin(2 * np.pi * 18 * t)) * 0.016
            o += _bq(rng.standard_normal(n), "bandpass", [250, 1300]) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.6 * t) ** 2) * 0.010
            o += _bq(rng.standard_normal(n), "lowpass", 200) * 0.05
            at = 0.6
            while at < total:
                tt, e = env(0.18, 0.004, 22)
                addo(_bq(rng.standard_normal(len(tt)), "lowpass", 380) * e, at, 0.12)
                at += 1.7 + rng.uniform(-0.4, 0.4)
            o[:] = _bq(o, "lowpass", 2200)
        elif kind == "arena":  # (2026-12-30 09:29, Reel 106 Goodnight Ice) riding the back step of an ice resurfacer in an empty
            # indoor rink after close (scene `resurfacer`): the machine's engine right under me (~30 Hz firing -> harmonics 60-240 Hz
            # that phones play, slow throttle wobble), the big empty arena's air handling (lowpass 200 Hz + a quiet 300-700 Hz band),
            # the conditioner blade + water laying down = a wet swish band 300-1100 Hz pulsing gently with the machine's judder,
            # a slow rattle of the rear rail (band 400-1500 Hz, quiet, ~13 Hz AM) and one far, echoing CC0 clunk off the boards.
            # Low-passed at 2.4 kHz overall: no hiss block.
            thr = 0.85 + 0.15 * np.sin(2 * np.pi * 0.09 * t)
            ph = 2 * np.pi * np.cumsum(30 + 3 * thr) / SR
            o += _bq(sum(np.sin(ph * h + 0.2 * h) / h ** 0.7 for h in (2, 3, 4, 6, 8)), "lowpass", 500) * 0.030 * thr
            o += _bq(rng.standard_normal(n), "lowpass", 200) * 0.08 + _bq(rng.standard_normal(n), "bandpass", [300, 700]) * 0.008
            o += _bq(rng.standard_normal(n), "bandpass", [300, 1100]) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.8 * t) ** 2) * 0.014
            o += _bq(rng.standard_normal(n), "bandpass", [400, 1500]) * np.clip(np.sin(2 * np.pi * 13 * t), 0, 1) * 0.004
            at = rng.uniform(4.0, 8.0)
            im = _cc0("kenney_impactsounds/impactSoft_heavy_*.ogg", rng)
            if im is not None and at < total:
                hit = _bq(_pitch(im, -5), "lowpass", 900)[:int(0.4 * SR)]
                for j, g in enumerate((0.05, 0.025, 0.012)): addo(hit, at + j * 0.23, g)   # the echo off the far boards
            o[:] = _bq(o, "lowpass", 2400)
        elif kind == "skilift":  # (2026-12-29 22:29, Reel 104 Chair Count) riding a chairlift up a floodlit night-ski slope (scene
            # `skilift`): open mountain wind in slow gusts (lowpass 300 Hz body + a 400-1400 Hz whistle band on the gusts, nothing above
            # ~1.6 kHz so it never turns to hiss), the haul rope's hum (90/180/270 Hz harmonics, phones play 180+), and the sheave
            # rattle each time a tower passes MY chair, on the picture's clock (noir.SL_T = 4 s, first at t = 1.0): the grip running
            # over the wheels = 6 dull metallic knocks 0.09 s apart (band 250-1800 Hz) + one CC0 creak of the chair swinging after.
            gust = np.clip(0.5 + 0.5 * np.sin(2 * np.pi * 0.07 * t + 1.4 * np.sin(2 * np.pi * 0.019 * t)), 0, 1)
            o += (_bq(rng.standard_normal(n), "lowpass", 300) * 0.8 + _bq(rng.standard_normal(n), "bandpass", [400, 1400]) * 0.22 * gust ** 2) * (0.4 + 0.6 * gust) * 0.16
            o += (np.sin(2 * np.pi * 90 * t) * 0.5 + np.sin(2 * np.pi * 180 * t) + 0.5 * np.sin(2 * np.pi * 270 * t)) * 0.004 * (0.9 + 0.1 * np.sin(2 * np.pi * 0.4 * t))
            k = 0
            while 1.0 + k * 4.0 < total:
                t0 = 1.0 + k * 4.0 - 0.27
                for j in range(6):
                    tt, e = env(0.06, 0.001, 60)
                    knock = _bq(rng.standard_normal(len(tt)), "bandpass", [250, 1800]) * e + np.sin(2 * np.pi * (420 + 30 * j) * tt) * e * 0.6
                    addo(knock, t0 + j * 0.09, 0.05 * (1.0 - 0.08 * abs(j - 2.5)))
                cr = _cc0("kenney_rpgaudio/creak*.ogg", rng)
                if cr is not None: addo(_bq(_pitch(cr, -4)[:int(0.6 * SR)], "bandpass", [180, 1400]), t0 + 0.75, 0.03)
                k += 1
            o[:] = _bq(o, "lowpass", 2600)
        elif kind == "hotelhall":  # (2026-12-30 15:29, Marco Part 6) a hotel's second-floor hall at night (scene `icehall`): the ice
            # machine's compressor at the end of the hall (a 50 Hz + 100/150/200 Hz harmonic hum, so phones play it, swelling slowly as if
            # cycling), building air handling (< 160 Hz body + a soft 250-700 Hz duct breath), Dad's bare feet on carpet every ~0.62 s
            # (recorded CC0 carpet footsteps, low-passed, quiet: we're being carried) and a far ice drop now and then. Low-passed 3 kHz.
            cyc = 0.75 + 0.25 * np.sin(2 * np.pi * 0.06 * t)
            o += sum(np.sin(2 * np.pi * f * t) * g for f, g in ((50, 0.5), (100, 0.6), (150, 0.35), (200, 0.2))) * cyc * 0.016
            o += _bq(rng.standard_normal(n), "lowpass", 160) * 0.07 + _bq(rng.standard_normal(n), "bandpass", [250, 700]) * 0.012
            k = 0.4
            while k < total - 0.5:
                st = _cc0("kenney_impactsounds/footstep_carpet_*.ogg", rng)
                if st is not None: addo(_bq(_pitch(st, -3), "lowpass", 1800), k, 0.05)
                k += 0.62 * (0.94 + 0.12 * rng.random())
            for c0 in np.arange(5.0, total - 1, 9.0):
                for c in range(int(rng.integers(3, 6))):
                    g_ = _cc0("kenney_impactsounds/impactGlass_light_*.ogg", rng)
                    if g_ is not None: addo(_bq(_pitch(g_, 7)[:int(0.25 * SR)], "bandpass", [500, 3000]), c0 + c * 0.07 + rng.uniform(0, 0.05), 0.012)
            o[:] = _bq(o, "lowpass", 3000)
        elif kind == "elevator":  # (2026-12-26 06:29, Reel 81 Thirteen) inside a moving apartment elevator: motor/cable hum (60 Hz + 120 Hz
            # harmonics, slow wobble), the car's low rumble (< 140 Hz noise), a faint fluorescent buzz (band 180-500 Hz, NOT the 8-12 kHz
            # ballast whine: that reads as hiss on phones), cable whir band 300-900 Hz, and a CC0 creak of the car on its rails now and then.
            o += (np.sin(2 * np.pi * 60 * t) + 0.5 * np.sin(2 * np.pi * 120 * t + 0.3 * np.sin(t * 0.7))) * 0.025
            o += _bq(rng.standard_normal(n), "lowpass", 140) * 0.10
            o += _bq(rng.standard_normal(n), "bandpass", [180, 500]) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.37 * t)) * 0.012
            o += _bq(rng.standard_normal(n), "bandpass", [300, 900]) * (0.5 + 0.5 * np.sin(2 * np.pi * t / 6.0) ** 2) * 0.016
            for k in range(int(total / 6.0)):
                cr = _cc0("kenney_rpgaudio/creak*.ogg", rng)
                if cr is not None: addo(_bq(_pitch(cr, -5)[:int(0.5 * SR)], "bandpass", [150, 1200]), 2.5 + k * 6.0 + rng.uniform(-0.8, 0.8), 0.025)
            o[:] = _bq(o, "lowpass", 2400)
        elif kind == "whiteout":  # (2026-12-25 16:29, Reel 78 Whiteout) open blizzard field: a stronger, gustier wind than snowpath
            # (low body + a gust-swept whistle band 500-1600 Hz, nothing above ~1.8 kHz so it never turns to hiss), wind-blown snow grains
            # hitting coats (soft 700-1500 Hz patter on gusts), slow coat flap, and boots crunching on recorded CC0 snow footsteps every
            # 0.55 s (Mom + me), low-passed and quiet under the narration.
            gust = np.clip(0.5 + 0.5 * np.sin(2 * np.pi * 0.08 * t + 1.6 * np.sin(2 * np.pi * 0.023 * t)), 0, 1)
            o += (_bq(rng.standard_normal(n), "lowpass", 300) * 0.9 + _bq(rng.standard_normal(n), "bandpass", [500, 1600]) * 0.26 * gust ** 2) * (0.45 + 0.55 * gust) * 0.2
            o += _bq(rng.standard_normal(n), "bandpass", [700, 1500]) * 0.018 * gust ** 3
            o += _bq(rng.standard_normal(n), "lowpass", 140) * 0.05 * np.clip(np.sin(2 * np.pi * 2.3 * t), 0, 1) * gust      # coat flap
            k = 0
            while k * 0.55 < total:
                cr = _cc0("kenney_impactsounds/footstep_snow_*.ogg", rng)
                if cr is not None: addo(_bq(_pitch(cr, rng.uniform(-3, -1)), "lowpass", 2200), k * 0.55 + rng.uniform(-0.02, 0.02), 0.09 * (0.85 + 0.3 * rng.random()))
                k += 1
        elif kind == "snowpath":  # (2026-12-23 23:29, Reel 73 Still On?) a sled pulled through still pine woods at night: soft low wind
            # in the trees (nothing above ~1.4 kHz), the sled runners' low hush on packed snow, and Dad's boots crunching on noir.SL_STEP
            # (0.55 s, the same global clock as the picture's walk bob) using recorded CC0 snow footsteps, quiet, low-passed (he's ahead).
            gust = np.clip(0.5 + 0.5 * np.sin(2 * np.pi * 0.05 * t + 1.2 * np.sin(2 * np.pi * 0.017 * t)), 0, 1)
            o += (_bq(rng.standard_normal(n), "lowpass", 260) * 0.7 + _bq(rng.standard_normal(n), "bandpass", [500, 1300]) * 0.12 * gust ** 2) * (0.5 + 0.5 * gust) * 0.16
            o += _bq(rng.standard_normal(n), "bandpass", [180, 700]) * 0.025 * (0.8 + 0.2 * np.sin(2 * np.pi * 1.0 / 0.55 * t))   # runners
            k = 0
            while k * 0.55 < total:
                cr = _cc0("kenney_impactsounds/footstep_snow_*.ogg", rng)
                if cr is not None: addo(_bq(_pitch(cr, rng.uniform(-3, -1)), "lowpass", 2400), k * 0.55, 0.11 * (0.85 + 0.3 * rng.random()))
                k += 1
        elif kind == "nyeyard":  # (2026-12-31 00:29, Reel 110 Sparkler) our snowy back yard minutes before midnight on New Year's Eve:
            # soft low wind (nothing above ~1.3 kHz), and the neighbourhood's early fireworks FAR away: a muffled thump every ~3.3 s on
            # noir.sparklers' sky-flash clock (60-160 Hz + harmonics 150-600 Hz so phones play it, quiet), a faint crackle after some.
            gust = np.clip(0.5 + 0.5 * np.sin(2 * np.pi * 0.05 * t + 1.2 * np.sin(2 * np.pi * 0.017 * t)), 0, 1)
            o += (_bq(rng.standard_normal(n), "lowpass", 240) * 0.7 + _bq(rng.standard_normal(n), "bandpass", [500, 1300]) * 0.10 * gust ** 2) * (0.5 + 0.5 * gust) * 0.14
            k = 0
            while k * 3.3 < total:
                tt, e = env(0.7, 0.006, 6)
                bm = np.sin(2 * np.pi * (60 + 25 * rng.random()) * tt) * e
                addo(bm * 0.06, k * 3.3 + 0.05, 1.0); addo(_bq(np.tanh(bm * 4) * e, "bandpass", [150, 600]), k * 3.3 + 0.05, 0.02)
                if k % 2 == 1:
                    for c in range(int(rng.integers(3, 7))):
                        ct, ce = env(0.02, 0.0005, 200)
                        addo(_bq(rng.standard_normal(len(ct)) * ce, "bandpass", [1200, 3000]), k * 3.3 + 0.4 + rng.uniform(0, 0.5), 0.025)
                k += 1
        elif kind == "suitcaselap":  # (2026-12-31 12:29, Reel 114 Suitcase) rolling a hard-shell spinner suitcase down a shoveled
            # sidewalk at a jog, minutes before midnight: the nyeyard bed (soft low wind + far fireworks thumps, quiet) under a wheel
            # rumble with harmonics phones can play (60-180 Hz body + 180-700 Hz band, nothing above ~1.5 kHz), a double clack at each
            # expansion joint on noir.suitcase's joint clock (1 / (1.6 * run) s, run 0.8 = every 0.78 s: front wheels, rear wheels
            # 0.07 s later, band 250-1500 Hz), and my CC0 snow footsteps at a jog (0.34 s) low-passed and quiet.
            gust = np.clip(0.5 + 0.5 * np.sin(2 * np.pi * 0.05 * t + 1.2 * np.sin(2 * np.pi * 0.017 * t)), 0, 1)
            o += _bq(rng.standard_normal(n), "lowpass", 240) * 0.7 * (0.5 + 0.5 * gust) * 0.12
            jit = 0.85 + 0.15 * np.sin(2 * np.pi * 9.0 * t) * np.sin(2 * np.pi * 3.1 * t)
            o += (_bq(rng.standard_normal(n), "lowpass", 180) * 0.9 + _bq(rng.standard_normal(n), "bandpass", [180, 700]) * 0.30) * jit * 0.16
            k = 0
            while k * 0.78 < total:
                for dd, gg in ((0.0, 1.0), (0.07, 0.7)):
                    tt, e = env(0.06, 0.001, 70)
                    hit = _bq(rng.standard_normal(len(tt)), "bandpass", [250, 1500]) * e + 0.6 * np.sin(2 * np.pi * 140 * tt) * e
                    addo(hit, 0.2 + k * 0.78 + dd, 0.10 * gg)
                k += 1
            k = 0
            while k * 0.34 < total:
                cr = _cc0("kenney_impactsounds/footstep_snow_*.ogg", rng)
                if cr is not None: addo(_bq(cr, "lowpass", 2200), 0.1 + k * 0.34, 0.05 * (0.8 + 0.4 * rng.random()))
                k += 1
            k = 0
            while k * 3.3 < total:
                tt, e = env(0.7, 0.006, 6)
                bm = np.sin(2 * np.pi * (60 + 25 * rng.random()) * tt) * e
                addo(bm * 0.05, k * 3.3 + 0.05, 1.0); addo(_bq(np.tanh(bm * 4) * e, "bandpass", [150, 600]), k * 3.3 + 0.05, 0.018)
                k += 1
        elif kind == "chairlift":  # (2026-12-23 16:29, Reel 69 Last Chair) a stopped chairlift high over the trees at night: open
            # mountain wind (low body + a gust-swept whistle band, nothing above ~1.6 kHz), the chair's hanger creaking on slow swings,
            # and now and then a far, small metal tick from the next tower (cable settling). No hum: the lift is stopped.
            gust = np.clip(0.5 + 0.5 * np.sin(2 * np.pi * 0.06 * t + 1.4 * np.sin(2 * np.pi * 0.021 * t)), 0, 1)
            o += (_bq(rng.standard_normal(n), "lowpass", 280) * 0.85 + _bq(rng.standard_normal(n), "bandpass", [600, 1500]) * 0.22 * gust ** 2) * (0.45 + 0.55 * gust) * 0.2
            for k in range(int(total / 3.4)):   # hanger creak on the slow sway
                cr = _cc0("kenney_rpgaudio/creak*.ogg", rng)
                if cr is not None: addo(_bq(_pitch(cr, -4)[:int(0.5 * SR)], "bandpass", [250, 1800]), 1.2 + k * 3.4 + rng.uniform(-0.4, 0.4), 0.035)
            for k in range(int(total / 5)):     # far cable tick
                tt, e = env(0.03, 0.0005, 140); addo(_bq(rng.standard_normal(len(tt)), "bandpass", [1200, 2600]) * e, rng.uniform(0.5, total - 0.5), 0.012)
        elif kind == "train":  # (2026-12-18 22:55) inside a sleeper compartment on a moving night train (scene `train`): a low
            # rail rumble WITH harmonics phones can play (the 40-70 Hz body is felt, the 110-330 Hz band is heard), a soft carriage
            # rattle band, and the clack-clack of the wheels over each rail joint on noir.TR_JOINT (1.1 s, the same clock as the
            # picture's bump): two low knocks 0.12 s apart, front bogie then rear. Nothing above ~3 kHz: no hiss block.
            sway = 0.8 + 0.2 * np.sin(2 * np.pi * 0.23 * t)
            body = _bq(rng.standard_normal(n), "lowpass", 160) * 0.9 + _bq(rng.standard_normal(n), "bandpass", [110, 330]) * 0.35
            rattle = _bq(rng.standard_normal(n), "bandpass", [700, 1800]) * 0.05 * (0.6 + 0.4 * np.sin(2 * np.pi * 1.7 * t) ** 2)
            o += (body * 0.12 + rattle) * sway
            for k in range(int(total / 1.1) + 1):
                at = k * 1.1
                for dd, g in ((0.0, 0.10), (0.12, 0.08)):
                    tt, e = env(0.09, 0.001, 45)
                    clk = _bq(rng.standard_normal(len(tt)), "bandpass", [180, 900]) * e + np.sin(2 * np.pi * 95 * tt) * e * 0.5
                    addo(clk, at + dd, g)
        return o
    # PER-SHOT AMBIENCE (2026-12-11 13:40 UTC): kind may be a list of (start_s, kind) segments -> each bed is built once and the
    # beds crossfade over 0.35 s at the cuts, so the roof sounds like wind and the kitchen hums instead of one bedroom tone throughout
    if isinstance(kind, (list, tuple)):
        segs = sorted(kind); beds = {k: bed(k) for k in {k for _, k in segs}}
        span = {}
        for j, (t0, k) in enumerate(segs): span[k] = span.get(k, 0) + ((segs[j + 1][0] if j + 1 < len(segs) else total) - t0)
        rkind = max(span, key=span.get)   # effects reverb: the room we spend the most time in
        w = {k: np.zeros(n) for k in beds}; xf = int(0.35 * SR)
        for j, (t0, k) in enumerate(segs):
            i0 = 0 if j == 0 else int(t0 * SR); i1 = n if j == len(segs) - 1 else int(segs[j + 1][0] * SR)
            w[k][i0:i1] = 1.0
        for k in w:   # smooth each weight with a short moving average = equal-length linear crossfades at every change
            w[k] = np.convolve(w[k], np.ones(xf) / xf, mode="same")
            out += beds[k] * w[k]
    else:
        out += bed(kind); rkind = kind
    # ---- events go on their own bus (2026-12-11): filtered, placed in a small room with a reverb tail, then mixed back
    amb = out.copy(); out[:] = 0
    for at, name, dur in events:
        if name == "boom":
            tt, e = env(1.2, 0.002, 3.5)
            b_ = np.sin(2 * np.pi * (35 + 90 * np.exp(-tt * 18)) * tt) * e
            add(b_, at, 0.8); add(_bq(np.tanh(b_ * 5), "bandpass", [140, 900]), at, 0.55)          # harmonics so the boom exists on phone speakers
        elif name == "sting":
            tt, e = env(2.0, 0.003, 2.2)
            cl = sum(np.sin(2 * np.pi * f * tt + 0.3 * np.sin(2 * np.pi * 6 * tt)) for f in (233.1, 246.9, 261.6, 349.2, 370.0)) / 5
            add(cl * e, at, 0.55)
            sub = np.sin(2 * np.pi * (40 + 70 * np.exp(-tt * 15)) * tt) * e
            add(sub, at, 0.75); add(_bq(np.tanh(sub * 5), "bandpass", [140, 900]), at, 0.55)               # saturated copy: harmonics phones can play
            tt2, e2 = env(0.4, 0.001, 10)
            # 2026-12-31: the differentiated (blue) noise crack ran to 12 kHz; band-limit it to 6 kHz (phones still hear the crack)
            add(_bq(_bq(np.diff(rng.standard_normal(len(tt2)), prepend=0), "lowpass", 6000), "lowpass", 6000) * 1.3 * e2, at, 0.25)
            # pre-hit reverse swell (0.45 s of rising filtered noise that stops ON the hit) + a short high screech layer
            ts = np.arange(int(0.45 * SR)) / SR; sw = _bq(rng.standard_normal(len(ts)), "bandpass", [400, 3000]) * (ts / ts[-1]) ** 3
            add(sw, at - 0.45, 0.35)
            tt3, e3 = env(0.6, 0.002, 6)
            add(np.sin(2 * np.pi * np.cumsum(2600 + 900 * np.sin(2 * np.pi * 7 * tt3)) / SR) * e3 * (0.6 + 0.4 * rng.random(len(tt3))), at, 0.05)
        elif name.startswith("steps") and _cc0("kenney_impactsounds/footstep_wood_*.ogg", rng) is not None:
            # recorded footsteps: steps (wood floor), steps_snow, steps_carpet, steps_slow (heavy, pitched down: something big)
            surf = {"steps_snow": "snow", "steps_carpet": "carpet", "steps_grass": "grass", "steps_concrete": "concrete"}.get(name, "wood")
            slow = name == "steps_slow"; k = 0.0; gap = 0.78 if slow else 0.5
            while k < max(dur - 0.2, 0.4):
                a = _cc0(f"kenney_impactsounds/footstep_{surf}_*.ogg", rng)
                g = {"snow": 0.30, "grass": 0.35}.get(surf, 0.75) * (1.25 if slow else 1.0)   # wood/carpet thumps are quiet: lift them
                st_ = _pitch(a, -5 if slow else rng.uniform(-1.5, 1.0))
                st_ = st_ + (1.6 * _bq(st_, "highpass", 900) if surf in ("wood", "carpet") else 0)   # heel/board click a phone can play
                add(st_, at + k, g * (0.85 + 0.3 * rng.random())); k += gap * (0.92 + 0.16 * rng.random())
        elif name == "stove_log" and _cc0("kenney_rpgaudio/metalLatch.ogg", rng) is not None:
            # 2026-12-18 Reel 55 (One More Log): the woodstove ritual = iron latch clack, short hinge creak, then a log dropped
            # onto the grate (heavy wood impact, pitched down) and a breath of flame (a 300-900 Hz whoosh, phone-audible).
            add(_pitch(_cc0("kenney_rpgaudio/metalLatch.ogg", rng), -3), at, 0.45)
            a = _cc0("kenney_rpgaudio/creak*.ogg", rng)
            if a is not None: add(_pitch(a, 3)[: int(0.5 * SR)], at + 0.12, 0.30)          # small iron hinge: higher + cut short
            b = _cc0("kenney_impactsounds/impactWood_heavy_*.ogg", rng)
            if b is not None: add(_pitch(b, -4), at + 0.85, 0.55)
            tt, e = env(0.9, 0.08, 4)
            add(_bq(rng.standard_normal(len(tt)), "bandpass", [300, 900]) * e, at + 0.95, 0.18)
        elif name in ("door_open", "door_close", "cloth", "latch", "glass", "thud_wood"):
            pat = {"door_open": "kenney_rpgaudio/doorOpen_*.ogg", "door_close": "kenney_rpgaudio/doorClose_*.ogg", "cloth": "kenney_rpgaudio/cloth*.ogg",
                   "latch": "kenney_rpgaudio/metalLatch.ogg", "glass": "kenney_impactsounds/impactGlass_light_*.ogg",
                   "thud_wood": "kenney_impactsounds/impactWood_heavy_*.ogg"}[name]
            a = _cc0(pat, rng)
            if a is not None: add(_pitch(a, -2 if name.startswith("door") else 0), at, 0.4)
        elif name == "icedrop" and _cc0("kenney_impactsounds/impactGlass_light_*.ogg", rng) is not None:
            # 2026-12-30 Marco Part 6: the ice machine dumps a batch: a dull plastic thunk of the tray (CC0 plank impact pitched down)
            # then a quick cascade of small light-glass impacts pitched UP (ice cubes) settling over ~0.5 s, band-limited 400-4,000 Hz.
            pl = _cc0("kenney_impactsounds/impactPlank_medium_*.ogg", rng)
            if pl is not None: add(_bq(_pitch(pl, -5), "lowpass", 1200), at, 0.30)
            for c in range(9):
                g_ = _cc0("kenney_impactsounds/impactGlass_light_*.ogg", rng)
                add(_bq(_pitch(g_, 6 + rng.integers(0, 4))[:int(0.3 * SR)], "bandpass", [400, 4000]), at + 0.05 + 0.5 * (c / 9) ** 1.6 + rng.uniform(0, 0.03), 0.22 * (1 - 0.06 * c))
        elif name == "clink" and _cc0("kenney_impactsounds/impactBell_heavy_*.ogg", rng) is not None:
            # 2026-12-30 Reel 109 Clink: two shovel blades tapped together in the cold: a short CC0 heavy-bell impact pitched UP
            # (thin steel, not a church bell), trimmed to 0.45 s with a fast fade, band-limited 700-6,000 Hz so it never hisses;
            # a soft dull plastic knock under it (my blue plastic blade).
            b = _cc0("kenney_impactsounds/impactBell_heavy_*.ogg", rng)
            b = _bq(_pitch(b, 5)[:int(0.45 * SR)], "bandpass", [700, 6000]); b = b * np.linspace(1, 0, len(b)) ** 2
            add(b, at, 0.34)
            pl = _cc0("kenney_impactsounds/impactPlank_medium_*.ogg", rng)
            if pl is not None: add(_bq(_pitch(pl, 2), "lowpass", 1600), at, 0.16)
        elif name == "scrape":
            # 2026-12-30 Reel 109 Clink: a shovel blade pushed over packed snow on asphalt: gritty band noise (300-2,400 Hz) with a
            # rough 30 Hz grain, swelling over ~0.7 s per push and cut off as the blade lifts, plus a CC0 snow footstep at each push.
            k = 0.0
            while k < max(dur - 0.3, 0.6):
                n_ = int(0.7 * SR); tt = np.arange(n_) / SR
                e = np.sin(np.pi * np.clip(tt / 0.7, 0, 1)) ** 1.5
                g_ = _bq(rng.standard_normal(n_), "bandpass", [300, 2400]) * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 30 * tt + rng.uniform(0, 6))))
                add(g_ * e, at + k, 0.10)
                fs = _cc0("kenney_impactsounds/footstep_snow_*.ogg", rng)
                if fs is not None: add(_bq(fs, "lowpass", 3000), at + k + 0.05, 0.18)
                k += 1.1
        elif name == "creak" and _cc0("kenney_rpgaudio/creak*.ogg", rng) is not None:
            a = _cc0("kenney_rpgaudio/creak*.ogg", rng)
            add(_pitch(a, -4), at, 0.45)                       # recorded wood creak, pitched down + slowed: bigger, older house
        elif name == "steps":
            k = 0.0
            while k < max(dur - 0.2, 0.4):
                tt, e = env(0.12, 0.001, 40)
                s = lp(rng.standard_normal(len(tt)), 12) * 3 + np.sin(2 * np.pi * 70 * tt)
                add(s * e, at + k, 0.35); k += 0.46
        elif name == "creak":
            tt = np.arange(int(1.3 * SR)) / SR
            fr = 260 - 90 * tt + 25 * np.sin(2 * np.pi * 9 * tt)
            ph = 2 * np.pi * np.cumsum(fr) / SR
            saw = (ph / (2 * np.pi)) % 1 * 2 - 1
            add(lp(saw, 4) * np.sin(np.pi * tt / 1.3) * (0.6 + 0.4 * np.sin(2 * np.pi * 13 * tt)), at, 0.28)
        elif name == "snap":
            tt, e = env(0.15, 0.0005, 45)
            add(np.diff(rng.standard_normal(len(tt)), prepend=0) * e * 2, at + 0.2, 0.6)
        elif name == "swim":   # 2026-12-28 Reel 91 Marco: front-crawl strokes in an indoor pool, UNDER the narration (the old `splash`
            # is one 1.8 s full-band burst that measured HOT at -0.3 dB peak over the voice): 4 short strokes 0.55 s apart, each a soft
            # entry (band 300-1800 Hz noise, 15 ms attack, ~0.2 s decay) + a small trickle after it, low-passed at 2.8 kHz, quiet.
            for k in range(4):
                tt, e = env(0.28, 0.015, 14)
                add(_bq(_bq(rng.standard_normal(len(tt)), "bandpass", [300, 1800], 4) * e, "lowpass", 2800), at + k * 0.55, 0.10 * rng.uniform(0.8, 1.0))
                tt, e = env(0.22, 0.01, 18)
                add(_bq(rng.standard_normal(len(tt)), "bandpass", [900, 2400], 4) * e, at + k * 0.55 + 0.12, 0.025)
        elif name == "splash":
            tt, e = env(1.8, 0.01, 2.5)
            add(lp(rng.standard_normal(len(tt)), 6) * e * 2, at, 0.7)
        elif name == "bubbles":
            for i in range(int(max(dur, 1) * 14)):
                b = at + rng.uniform(0, max(dur, 1)); tt, e = env(0.06, 0.002, 50)
                f = rng.uniform(300, 900)
                add(np.sin(2 * np.pi * (f + 2500 * tt) * tt) * e, b, 0.2)
        elif name in ("thud", "thud2"):
            tt, e = env(0.35, 0.001, 14)
            off = 0.9 if name == "thud2" else 0.3
            add(np.sin(2 * np.pi * (55 + 40 * np.exp(-tt * 30)) * tt) * e, at + off, 0.9)
        elif name == "whoosh":
            tt = np.arange(int(0.3 * SR)) / SR
            add(lp(rng.standard_normal(len(tt)), 8) * np.sin(np.pi * tt / 0.3) ** 2 * 2, at - 0.05, 0.18)
        elif name == "tick":
            tt, e = env(0.05, 0.0005, 80); add(np.sin(2 * np.pi * 2100 * tt) * e, at, 0.3)
        elif name == "heart":
            for hb, g in ((0, 0.9), (0.2, 0.6)):
                tt, e = env(0.18, 0.003, 25); add(np.sin(2 * np.pi * 58 * tt) * e, at + hb, g)
        elif name == "buzzer":
            tt, e = env(0.45, 0.003, 4)
            add(np.sign(np.sin(2 * np.pi * 98 * tt)) * lp(np.ones(len(tt)), 1) * e, at, 0.16)
        elif name == "chime":
            tt, e = env(2.0, 0.004, 1.8)
            add(sum(np.sin(2 * np.pi * f * tt) for f in (523.25, 659.25, 783.99, 1046.5)) / 4 * e, at, 0.55)
        elif name == "fireburst":
            # 2026-12-18 16:50 UTC: was a 5-tap average of white noise = a 2.5 s bright hiss block up to 12 kHz on the
            # spectrogram (One More Log). Now a low roar (two cascaded box filters, ~150-900 Hz body) + sparse wood crackles.
            tt, e = env(1.5, 0.05, 2.0)
            nz = rng.standard_normal(len(tt))
            roar = lp(lp(nz, 24), 24) - lp(lp(nz, 160), 4)
            roar = roar / (np.abs(roar).max() + 1e-9) * np.sin(np.pi * np.minimum(1, tt / 0.25) / 2)
            add(roar * e * 1.6, at, 0.6)
            for c in range(int(1.5 * 9)):
                ct, ce = env(0.025, 0.0005, 160)
                add(lp(rng.standard_normal(len(ct)), 3) * ce, at + rng.uniform(0.02, 1.3), rng.uniform(0.08, 0.2))
        elif name == "buzz":
            for k in range(3):
                tt = np.arange(int(0.35 * SR)) / SR
                add(np.sin(2 * np.pi * 150 * tt) * (np.sin(2 * np.pi * 30 * tt) > 0) * np.sin(np.pi * tt / 0.35), at + k * 0.5, 0.35)
        elif name == "ping":
            tt, e = env(0.6, 0.002, 7); add((np.sin(2 * np.pi * 1318 * tt) + 0.5 * np.sin(2 * np.pi * 1760 * tt)) * e, at, 0.3)
        elif name == "voice":
            tt = np.arange(int(max(dur, 1.0) * SR)) / SR
            v = sum(np.sin(2 * np.pi * f * tt + 2 * np.sin(2 * np.pi * 0.7 * tt)) for f in (82, 123, 164.5))
            add(v * np.sin(np.pi * tt / tt[-1]) * lp(np.abs(rng.standard_normal(len(tt))), 400) * 0.6, at, 0.35)
        elif name == "bucket_throw":   # 2026-12-31 18:29 Reel 116 Bucket: I lift Abuela's full pail (slosh at ~0.35 s), swing it out the
            # window and the water sheet leaves the bucket (~1.0-1.9 s on noir.bucketsill's throw tween), falling away into the dark: a
            # pour = band 250-2,200 Hz noise with a slow 1.1 s swell + downward band sweep (moving away), and NO splash after it (the
            # story beat). A tiny CC0 cloth rustle for the sleeves. All under ~2.5 kHz (phone band, no hiss block).
            tt, e = env(0.45, 0.03, 7)
            add(_bq(_bq(rng.standard_normal(len(tt)), "bandpass", [180, 1100], 4) * e, "lowpass", 1600), at + 0.3, 0.16)
            add(_bq(rng.standard_normal(len(tt)), "bandpass", [700, 1800], 4) * e * np.exp(-tt * 8), at + 0.36, 0.05)
            cl = _cc0("kenney_rpgaudio/cloth*.ogg", rng)
            if cl is not None: add(_bq(cl[:int(0.4 * SR)], "lowpass", 2400, 4), at + 0.15, 0.10)
            n_ = int(1.1 * SR); tt = np.arange(n_) / SR
            sw = np.sin(np.pi * np.minimum(1, tt / 1.1)) ** 1.5
            lo = _bq(rng.standard_normal(n_), "bandpass", [250, 1400], 4); hi = _bq(rng.standard_normal(n_), "bandpass", [1000, 2200], 4)
            mix = lo * (0.7 + 0.3 * (tt / 1.1)) + hi * (1 - tt / 1.1) * 0.6
            add(_bq(mix * sw, "lowpass", 2500, 4), at + 0.95, 0.20)
        elif name == "bucket_set":   # 2026-12-31 18:29 Reel 116 Bucket: the pail set back down on the wooden sill, FULL: a CC0 heavy wood
            # impact pitched down 3 st (base on the sill) + a dull galvanised ring (partials of 220 Hz, short) + a slosh 0.08 s later +
            # three drips off the grey fingers on noir.bucketsill's drip clock (~0.37 s apart). Under ~3 kHz.
            w = _cc0("kenney_impactsounds/impactWood_heavy_*.ogg", rng)
            if w is not None: add(_bq(_pitch(w, -3)[:int(0.5 * SR)], "lowpass", 2600, 4), at + 0.05, 0.40)
            tt, e = env(0.6, 0.001, 9)
            add(sum(a_ * np.sin(2 * np.pi * 220 * r_ * tt) for r_, a_ in ((1, 1.0), (2.4, 0.5), (4.1, 0.25))) * e, at + 0.05, 0.06)
            tt, e = env(0.5, 0.02, 8)
            add(_bq(rng.standard_normal(len(tt)), "bandpass", [200, 1200], 4) * e, at + 0.13, 0.14)
            for k in range(3):
                tt = np.arange(int(0.09 * SR)) / SR
                fr = 800 + 700 * np.minimum(1, tt / 0.025); ph_ = 2 * np.pi * np.cumsum(fr) / SR
                add(np.sin(ph_) * np.minimum(1, tt / 0.002) * np.exp(-tt * 45), at + 0.55 + k * 0.37, 0.05)
        elif name in ("potbang", "potbang_big") and _cc0("kenney_impactsounds/impactBell_heavy_*.ogg", rng) is not None:
            # 2026-12-31 15:29 Reel 115 Pot Bang: a wooden spoon (potbang: my small saucepan) or a steel ladle (potbang_big: Grandpa's
            # big dented stockpot) hitting a pot rim on our NYE beat, three fast + one slow, on the SAME clock as noir PP_BEAT (+ the
            # 0.02 s sfx offset), repeating every 2.0 s for the shot. Each hit = CC0 heavy-bell impact pitched (small pan +3 st, short
            # 0.5 s; stockpot -4 st, 1.1 s, darker) band-limited 300-5,500 Hz (no hiss block), an inharmonic pot-wall ring
            # (partials 1 : 2.32 : 4.25 : 6.8 of 410 Hz / 260 Hz, phone band), and the striker: dry CC0 wood tick (spoon) or a light
            # metal click (ladle). The 4th (slow) hit of each bar is a little louder, like a real beat.
            big = name == "potbang_big"; base = 260.0 if big else 410.0; cyc = 2.0
            k = 0.0
            while k < max(dur - 0.1, 0.5):
                for j, off in enumerate((0.15, 0.40, 0.65, 1.30)):
                    tt_ = k + off
                    if tt_ >= max(dur - 0.05, 0.4): break
                    acc = 1.2 if j == 3 else 1.0
                    b = _cc0("kenney_impactsounds/impactBell_heavy_*.ogg", rng)
                    b = _pitch(b, -4 if big else 3)[:int((1.1 if big else 0.5) * SR)]
                    b = _bq(_bq(b, "bandpass", [300, 5500]), "lowpass", 5500); b = b * np.linspace(1, 0, len(b)) ** 2
                    add(b, at + tt_, (0.36 if big else 0.24) * acc)
                    tt, e = env(1.0 if big else 0.45, 0.001, 5 if big else 9)
                    ring = sum(a_ * np.sin(2 * np.pi * base * r_ * tt + rng.uniform(0, 6)) for r_, a_ in ((1, 1.0), (2.32, 0.6), (4.25, 0.35), (6.8, 0.18)))
                    add(ring * e, at + tt_, (0.10 if big else 0.07) * acc)
                    st = _cc0("kenney_impactsounds/impactWood_light_*.ogg" if not big else "kenney_rpgaudio/metalClick*.ogg", rng)
                    if st is not None:   # r1b: cut to 60 ms + two passes (metalClick files hold several clicks; one order-2 pass let 8-10 kHz through)
                        st = _bq(_bq(st[:int(0.06 * SR)], "bandpass", [500, 4500]), "lowpass", 4500); st = st * np.linspace(1, 0, len(st))
                        add(st, at + tt_, 0.25 * acc)
                k += cyc
        elif name == "knock":
            for k_, off in enumerate((0, 0.32, 0.64, 1.25, 1.5)):
                tt, e = env(0.18, 0.001, 30)
                add((np.sin(2 * np.pi * 95 * tt) + lp(rng.standard_normal(len(tt)), 6) * 1.5) * e, at + off, 0.9)
        elif name == "honk":    # two short car-horn honks (dad's signal)
            for off in (0, 0.42):
                tt = np.arange(int(0.26 * SR)) / SR
                h = sum(np.sign(np.sin(2 * np.pi * f * tt)) for f in (370, 465)) * 0.5
                add(lp(h, 3) * np.minimum(1, tt / 0.01) * np.minimum(1, (0.26 - tt) / 0.03), at + off, 0.22)
        elif name == "hum":     # an old woman humming a slow carol behind a closed door (muffled, wavering)
            notes = [(392, 0.55), (440, 0.25), (392, 0.4), (330, 1.0), (392, 0.55), (440, 0.25), (392, 0.4), (330, 1.0)]
            k = 0.0
            for f, d_ in notes:
                if k >= max(dur, 1.0): break
                tt = np.arange(int(d_ * SR)) / SR
                vib = 1 + 0.012 * np.sin(2 * np.pi * 5.2 * tt)
                ph = 2 * np.pi * np.cumsum(f * 0.5 * vib) / SR
                v = np.sin(ph) + 0.45 * np.sin(2 * ph) + 0.2 * np.sin(3 * ph)
                e = np.minimum(1, tt / 0.06) * np.minimum(1, (d_ - tt) / 0.08)
                add(lp(v * e, 18), at + k, 0.16); k += d_
        elif name == "shutter":   # a phone camera shutter (2026-12-11, Reel 28): band-passed mechanical click pair (blade close + open,
            # 85 ms apart, the second lower) over a very short air puff; lives 1.5-6 kHz so it reads on phone speakers
            for off, g, fc in ((0, 0.9, [1800, 6000]), (0.085, 0.6, [1200, 4500])):
                tt, e = env(0.035, 0.0003, 160)
                add(_bq(rng.standard_normal(len(tt)), "bandpass", fc) * e * 2.2 + np.sin(2 * np.pi * 3100 * tt) * e * 0.3, at + off, g * 0.55)
            tt, e = env(0.12, 0.001, 30); add(_bq(rng.standard_normal(len(tt)), "bandpass", [500, 2500]) * e, at, 0.08)
        elif name == "click":   # a wall switch flipped: sharp double click
            for off, g in ((0, 0.7), (0.035, 0.4)):
                tt, e = env(0.05, 0.0005, 120)
                add((lp(rng.standard_normal(len(tt)), 2) + np.sin(2 * np.pi * 2400 * tt)) * e, at + off, g)
        elif name == "growl":   # a dog's low growl, rumbling and rough
            tt = np.arange(int(max(dur, 1.6) * SR)) / SR
            am = 0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 11 * tt + 2 * np.sin(2 * np.pi * 0.8 * tt)))
            g = sum(np.sin(2 * np.pi * f * tt + 0.8 * np.sin(2 * np.pi * 31 * tt)) for f in (72, 108, 151)) / 3
            g = g * am + lp(rng.standard_normal(len(tt)), 25) * 0.6 * am
            e = np.minimum(1, tt / 0.3) * np.minimum(1, (tt[-1] - tt) / 0.4)
            add(lp(g * e, 6), at, 0.5)
        elif name == "snore":   # a man's slow snore: rough inhale, soft whistling exhale, repeating across the shot
            k = 0.0
            while k < max(dur, 2.2) - 0.4:
                tt = np.arange(int(1.1 * SR)) / SR
                am = 0.55 + 0.45 * np.abs(np.sin(2 * np.pi * 38 * tt))
                rasp = lp(rng.standard_normal(len(tt)), 30) * am + 0.5 * np.sin(2 * np.pi * 62 * tt) * am
                add(lp(rasp * np.sin(np.pi * tt / 1.1) ** 1.5, 5), at + k, 0.32)
                tt2 = np.arange(int(0.9 * SR)) / SR
                add(lp(rng.standard_normal(len(tt2)), 14) * np.sin(np.pi * tt2 / 0.9) * 0.5, at + k + 1.15, 0.12)
                k += 2.3
        elif name == "lock":    # a deadbolt turning: scrape then a heavy clack
            tt, e = env(0.25, 0.01, 10)
            add(lp(rng.standard_normal(len(tt)), 8) * e, at, 0.35)
            tt, e = env(0.12, 0.0005, 40)
            add((np.sin(2 * np.pi * 180 * tt) + lp(rng.standard_normal(len(tt)), 3)) * e, at + 0.22, 0.8)
        elif name in ("whistle", "whistle3", "whistle_low"):  # Mom's two-note "come up to bed" whistle (high, then a falling third), breathy
            notes = [(1568, 0.32), (1318.5, 0.5)]
            if name == "whistle3": notes.append((1174.7, 0.6))
            if name == "whistle_low": notes = [(f * 0.84, d_ * 1.25) for f, d_ in notes]   # same tune, slower and lower: not quite her
            k = 0.08
            for f, d_ in notes:
                tt = np.arange(int(d_ * SR)) / SR
                fr = f * (1 + 0.006 * np.sin(2 * np.pi * 6 * tt)) * (1 + 0.02 * np.exp(-tt * 30))
                ph = 2 * np.pi * np.cumsum(fr) / SR
                e = np.minimum(1, tt / 0.03) * np.minimum(1, (d_ - tt) / 0.06)
                add((np.sin(ph) + 0.08 * lp(rng.standard_normal(len(tt)), 3)) * e, at + k, 0.13); k += d_ + 0.06
        elif name == "tick":    # a counter ticking down: quick dry clicks that speed up then stop
            for j in range(12):
                off = 0.9 * (1 - (1 - j / 12) ** 1.8); tt, e = env(0.03, 0.0005, 160)
                add(np.sin(2 * np.pi * 3200 * tt) * e, at + off, 0.12)
        elif name == "chime":   # a cold glassy chime for the number one reveal
            tt, e = env(2.0, 0.002, 2.2)
            add(sum(np.sin(2 * np.pi * f * tt) * (0.6 ** i) for i, f in enumerate((1318.5, 1975.5, 2637, 3951))) * e, at, 0.22)
        elif name == "zip":     # a sleeping-bag zipper pulled slowly open: a train of tiny teeth clicks that speeds up
            n_ = 70
            for j in range(n_):
                off = 1.4 * (j / n_) ** 0.8; tt, e = env(0.012, 0.0003, 260)
                # 2026-12-19: teeth noise band-passed 700-4,500 Hz (lp(.., 2) left it white: 70 clicks in 1.4 s drew a solid block to
                # 12 kHz on the Three Zips P3 spectrogram = harsh hiss on phones); a little louder to keep the same phone-band level.
                # 2026-12-31 14:29 (Suitcase P1): one order-2 lowpass still leaked a 1.4 s block to 12 kHz on the spectrogram
                # (70 clicks stacked); cascade the lowpass twice (order 4, per the README periodic-noise lesson).
                add((_bq(_bq(_bq(rng.standard_normal(len(tt)), "highpass", 700), "lowpass", 4500), "lowpass", 4500) * 1.9 + 0.5 * np.sin(2 * np.pi * 2400 * tt)) * e, at + off, 0.18)
        elif name == "zip3":    # 2026-12-18 Reel 54: Dad's ritual = three SHORT zipper tugs (zip, zip, zip): three quick bursts of
            # teeth clicks (each ~0.18 s, 14 teeth, fast then slowing), 0.42 s apart, band-limited so they read on phone speakers,
            # each ending in a tiny metal tick of the pull tab; meant to land on the tug frames of the tent scene (period 1.6 s / 3).
            for g in range(3):
                g0 = at + g * 0.42
                for j in range(14):
                    off = 0.18 * (j / 14) ** 1.3; tt, e = env(0.010, 0.0003, 300)
                    add((_bq(_bq(rng.standard_normal(len(tt)), "highpass", 700), "lowpass", 4500) * 1.6 + 0.6 * np.sin(2 * np.pi * 2600 * tt)) * e, g0 + off, 0.20)
                tt, e = env(0.05, 0.0005, 90); add(np.sin(2 * np.pi * 3400 * tt) * e, g0 + 0.2, 0.08)
        elif name == "trace":   # 2026-12-19 Reel 62 (Palm Circles): Mom's ritual = three slow fingertip circles on your palm, then
            # one squeeze. Each circle = a soft skin rub (noise band-passed 700-2600 Hz, 0.55 s, loudness swelling with the finger's
            # speed around the circle) on noir.PS_CYCLE: circles at +0.0/+0.6/+1.2 s, squeeze at +2.0 s = CC0 cloth + a soft low
            # press (120 Hz thump). Quiet and band-limited: phones hear it, no hiss above 3 kHz.
            for g in range(3):
                d_ = 0.55; tt = np.arange(int(d_ * SR)) / SR
                sw = np.sin(np.pi * np.clip(tt / d_, 0, 1)) ** 2 * (0.7 + 0.3 * np.sin(2 * np.pi * tt / d_ * 2) ** 2)
                rub = _bq(_bq(_bq(_bq(rng.standard_normal(len(tt)), "highpass", 700), "lowpass", 2400), "lowpass", 2400), "lowpass", 2400)   # 3 stages: one leaked hiss to 12 kHz in the test spectrogram
                add(rub * sw, at + g * 0.6, 0.07)
            a = _cc0("kenney_rpgaudio/cloth*.ogg", rng)
            if a is not None: add(_bq(_bq(a[: int(0.4 * SR)], "lowpass", 3000), "lowpass", 3000), at + 2.0, 0.35)
            tt, e = env(0.18, 0.02, 14); add(np.sin(2 * np.pi * 120 * tt) * e, at + 2.02, 0.18)
        elif name in ("fingerwalk", "fingerwalk4"):   # 2026-12-23 07:29 run, Reel 64 (Spider Fingers): two fingertips walking up a
            # pajama sleeve. One soft pat per plant on noir.AB_STEP (0.4 s; noir airbed plants at the END of each step = +0.4, +0.8 ...):
            # a dull 170 Hz flannel thump (60 ms) + a short cloth brush (band 500-2000 Hz, 3 low-pass stages = no hiss block), alternate
            # fingers slightly different in level/pitch so it reads as two. fingerwalk = 7 pats (2.8 s), fingerwalk4 = 4 pats.
            for k in range(7 if name == "fingerwalk" else 4):
                off = 0.4 * (k + 1); lv = 0.30 + 0.06 * (k % 2) + 0.02 * k
                tt, e = env(0.06, 0.002, 50); add(np.sin(2 * np.pi * (170 + 18 * (k % 2)) * tt) * e, at + off, lv)
                tt, e = env(0.09, 0.004, 40)
                add(_bq(_bq(_bq(_bq(rng.standard_normal(len(tt)), "highpass", 500), "lowpass", 2000), "lowpass", 2000), "lowpass", 2000) * e * 1.6, at + off - 0.01, 0.6 * lv)
        elif name in ("backwrite", "backwrite3"):   # 2026-12-23 18:29 run, Reel 70 (Scoot Over): a fingertip writing letters on a
            # flannel pajama back. One stroke = a dry fabric drag (noise band-passed 300-1500 Hz, 4 low-pass stages so nothing climbs to
            # 12 kHz) with a swell-and-fade envelope, 0.22-0.34 s, plus a soft 140 Hz press at its start (the fingertip landing);
            # gaps vary like handwriting (short inside a letter, longer between letters). backwrite = 7 strokes (~2.6 s, one word),
            # backwrite3 = 3 strokes (the hook). Phones hear the 300-1500 Hz band; level sits under the narration.
            n_ = 7 if name == "backwrite" else 3
            off = 0.15
            for k in range(n_):
                d_ = 0.22 + 0.12 * rng.random(); tt = np.arange(int(d_ * SR)) / SR
                sw = np.sin(np.pi * np.clip(tt / d_, 0, 1)) ** 1.5 * (0.75 + 0.25 * np.sin(2 * np.pi * tt * (9 + 4 * rng.random())))
                rub = _bq(_bq(_bq(_bq(_bq(rng.standard_normal(len(tt)), "highpass", 300), "lowpass", 1500), "lowpass", 1500), "lowpass", 1500), "lowpass", 1500)
                add(rub * sw * 1.8, at + off, 0.16)
                tt2, e2 = env(0.07, 0.003, 40); add(np.sin(2 * np.pi * 140 * tt2) * e2, at + off, 0.16)
                off += d_ + (0.08 if k % 2 == 0 else 0.2) * (0.8 + 0.4 * rng.random())
        elif name in ("pat3", "pat3_slow"):   # 2026-12-23 09:29 run, Reel 65 (Snug as a Bug): a flat palm patting your feet through a
            # thick quilt, three times, on noir.TB_PAT (0.5 s; tuckbed pats land at +0.5 / +1.0 / +1.5 s). Each pat = a dull 120 Hz
            # body thump (90 ms, the quilt eats the attack) + a soft fabric "fff" (band 400-1800 Hz, 3 low-pass stages = no hiss block),
            # the third pat a touch heavier. pat3_slow = 0.8 s apart (Mom's version in the memory line).
            gap = 0.5 if name == "pat3" else 0.8
            for k in range(3):
                off = gap * (k + 1); lv = 0.36 + 0.05 * k
                tt, e = env(0.09, 0.004, 32); add(np.sin(2 * np.pi * (120 - 6 * k) * tt) * e, at + off, lv)
                tt, e = env(0.12, 0.006, 28)
                add(_bq(_bq(_bq(_bq(rng.standard_normal(len(tt)), "highpass", 400), "lowpass", 1800), "lowpass", 1800), "lowpass", 1800) * e * 1.5, at + off - 0.01, 0.5 * lv)
        elif name in ("nosetap", "nosetap2"):   # 2026-12-23 Reel 63 (The Last Line): a fingertip tapping the tip of your nose, right at
            # the lens = a soft, close, dry contact: a short low skin thump (150 Hz, 70 ms) + a tiny band-passed skin click (900-2600 Hz,
            # 3 low-pass stages so no hiss climbs to 12 kHz). nosetap = ONE tap at +0.45 s (noir bedtimebook tap=0.47 frame);
            # nosetap2 = Dad's ritual, two taps at +0.45 / +0.75 s.
            for off in ((0.45,) if name == "nosetap" else (0.45, 0.75)):
                tt, e = env(0.07, 0.002, 45); add(np.sin(2 * np.pi * 150 * tt) * e, at + off, 0.42)
                tt, e = env(0.03, 0.0005, 140)
                add(_bq(_bq(_bq(_bq(rng.standard_normal(len(tt)), "highpass", 900), "lowpass", 2600), "lowpass", 2600), "lowpass", 2600) * e * 2.0, at + off, 0.22)
        elif name == "brush":   # 2026-12-19 Reel 58 (Hairbrush): Mom's ritual = three long slow hairbrush strokes through hair
            # (bristle noise band-passed 1.2-5.5 kHz with a swell-and-fade envelope ~0.55 s each, 0.75 s apart, a slight pitch-up
            # of the band as the stroke speeds up), then two light wooden taps of the brush on the headboard (CC0 impactWood_light,
            # synth fallback). Band-limited like zip3 so it reads on phone speakers without a hiss block.
            for g in range(3):
                d_ = 0.55; tt = np.arange(int(d_ * SR)) / SR
                sw = np.sin(np.pi * np.clip(tt / d_, 0, 1)) ** 1.6
                nz = rng.standard_normal(len(tt))
                br_ = _bq(_bq(_bq(nz, "highpass", 1200), "lowpass", 5500), "lowpass", 5500)
                grit = (rng.random(len(tt)) > 0.992) * rng.standard_normal(len(tt)) * 2.2   # single bristles catching
                add((br_ * 1.5 + _bq(_bq(_bq(grit, "highpass", 1500), "lowpass", 5000), "lowpass", 5000) * 1.6) * sw, at + g * 0.75, 0.16)   # grit band-limited too (first render drew thin ticks to 12 kHz)
            for k_ in range(2):
                a = _cc0("kenney_impactsounds/impactWood_light_*.ogg", rng)
                if a is not None: add(_pitch(a, 2)[: int(0.35 * SR)], at + 2.35 + k_ * 0.24, 0.42)
                else:
                    tt, e = env(0.08, 0.0005, 60); add(np.sin(2 * np.pi * 900 * tt) * e, at + 2.35 + k_ * 0.24, 0.25)
        elif name in ("pipetap", "pipetap_far", "pipetap_near"):   # 2026-12-19 Reel 59 (Radiator): Mom's ritual = two taps of a spoon on
            # the cast-iron radiator pipe. Each tap = CC0 metalClick transient + an inharmonic cast-iron pipe ring (380/1040/2030/3350 Hz,
            # high partials die first) + a short band-limited strike burst. Hits at +0.00 and +0.30 s, matching the radiator scene's
            # tap frames (shot-local 0.02 / 0.32 s). _far = heard through the building from the basement: low-passed ~900 Hz, softer,
            # longer smeared tail; _near = right behind the radiator: brighter, louder, a little rattle of the radiator fins after.
            far = name == "pipetap_far"; near = name == "pipetap_near"
            for k_ in range(2):
                d_ = 1.1 if far else 0.8; tt = np.arange(int(d_ * SR)) / SR
                ring = sum(a_ * np.sin(2 * np.pi * f * tt * (1 + 0.002 * k_)) * np.exp(-tt * dk) for f, a_, dk in ((380, 1.0, 5), (1040, 0.7, 8), (2030, 0.45, 13), (3350, 0.25, 20)))
                strike = _bq(_bq(rng.standard_normal(len(tt)), "highpass", 1500), "lowpass", 5000) * np.exp(-tt * 90)
                x_ = ring * 0.5 + strike * 0.8
                a = _cc0("kenney_rpgaudio/metalClick.ogg", rng)
                if a is not None:
                    a = a[: int(0.07 * SR)] * np.linspace(1, 0, min(len(a), int(0.07 * SR))) ** 2   # first click only (the file holds a click train)
                    a = _bq(_bq(a, "lowpass", 5000), "lowpass", 5000)                                   # band-limited: no hiss block to 12 kHz
                    x_[: len(a)] += a * 1.2
                if far:
                    x_ = _bq(_bq(x_, "lowpass", 900), "lowpass", 900) * 1.6
                    x_ = x_ + 0.35 * np.concatenate([np.zeros(int(0.045 * SR)), x_[: -int(0.045 * SR)]])   # smear: echo up the riser
                lvl = 0.30 if far else (0.55 if near else 0.42)
                add(x_, at + k_ * 0.30, lvl)
            if near:   # the radiator fins buzz a moment after the second tap
                tt = np.arange(int(0.35 * SR)) / SR
                add(_bq(np.sign(np.sin(2 * np.pi * 120 * tt)) * 0.3 + 0.2 * rng.standard_normal(len(tt)), "bandpass", [300, 2500]) * np.exp(-tt * 9), at + 0.36, 0.10)
        elif name in ("rock2", "rock2_slow"):   # 2026-12-19 Reel 60 (Rocking Chair): a wooden rocking chair rocking on old floorboards.
            # One creak at each end of the swing = noir.sc_rocker extremes (shot-local 0.05 / 1.05 s, then every 1.0 s). Each = a
            # short slice of a recorded CC0 wood creak (kenney creak*.ogg, 0.38 s, pitched down 3-5 st, low-passed 4 kHz so no hiss
            # block) + a soft low "roll" of the runner on the board (90-260 Hz band, felt more than heard). _slow = darker, louder.
            slow = name == "rock2_slow"; k = 0.03; j = 0
            while k < max(dur - 0.15, 0.2):
                a = _cc0("kenney_rpgaudio/creak*.ogg", rng)
                if a is not None:
                    a = _pitch(a, -5 if slow else -3 + (j % 2))[: int(0.38 * SR)]
                    a = a * np.sin(np.pi * np.linspace(0, 1, len(a))) ** 0.7
                    add(_bq(_bq(a, "lowpass", 4000), "lowpass", 4000), at + k, 0.40 if slow else 0.30)
                else:
                    tt = np.arange(int(0.35 * SR)) / SR; fr = 230 - 60 * tt
                    saw = (np.cumsum(fr) / SR) % 1 * 2 - 1
                    add(lp(saw, 4) * np.sin(np.pi * tt / 0.35), at + k, 0.22)
                tt = np.arange(int(0.30 * SR)) / SR
                add(_bq(rng.standard_normal(len(tt)), "bandpass", [90, 260]) * np.sin(np.pi * tt / 0.30) ** 2, at + k - 0.06, 0.20)
                k += 1.0; j += 1
        elif name in ("watchtick", "watchtick_pillow", "nailtick"):   # 2026-12-19 Reel 61 (Pocket Watch): Grandpa's pocket watch ticking.
            # tick/tock every 0.5 s from +0.05 s = noir.sc_pocketwatch pulse frames (shot-local 0.05 + k*0.5). Each = a tiny
            # band-limited escapement click (1.8-4.5 kHz burst, 4 ms) + a short brass case ring (2.9/4.1 kHz, tock a touch lower),
            # never above ~5 kHz so phones play it with no hiss block. _pillow = the same ticking UNDER your pillow, right at your ear:
            # low-passed ~1.6 kHz, louder, with a soft felt thump (heard through stuffing). nailtick = what it really is: a fingernail
            # tapping in the watch's rhythm, CC0 kenney glass/wood tap slice pitched up + band-limited, drier, a little uneven.
            k = 0.05; j = 0
            while k < max(dur - 0.1, 0.3):
                tt = np.arange(int(0.09 * SR)) / SR
                click = _bq(_bq(rng.standard_normal(len(tt)), "highpass", 1800), "lowpass", 4500) * np.exp(-tt * 900)
                f1, f2 = (2900, 4100) if j % 2 == 0 else (2500, 3600)
                ring = (np.sin(2 * np.pi * f1 * tt) + 0.5 * np.sin(2 * np.pi * f2 * tt)) * np.exp(-tt * 140)
                x_ = click * 1.0 + ring * 0.35
                if name == "nailtick":
                    a = _cc0("kenney_impactsounds/impactWood_light_*.ogg", rng)
                    if a is not None:
                        a = _pitch(a, 7)[: int(0.06 * SR)]; a = a * np.linspace(1, 0, len(a)) ** 2
                        x_ = click * 0.5; x_[: len(a)] += _bq(_bq(a, "highpass", 900), "lowpass", 4200) * 1.2
                    k_at = at + k + rng.uniform(-0.015, 0.015); lvl = 0.34
                elif name == "watchtick_pillow":
                    x_ = _bq(_bq(x_, "lowpass", 1600), "lowpass", 1600) * 2.2
                    th = np.arange(int(0.08 * SR)) / SR
                    x_[: len(th)] += np.sin(2 * np.pi * 95 * th) * np.exp(-th * 60) * 0.5
                    k_at = at + k; lvl = 0.36
                else:
                    k_at = at + k; lvl = 0.22
                add(x_, k_at, lvl)
                k += 0.5; j += 1
        elif name == "piano3":  # 2026-12-28 12:29 run, Reel 95 Goodnight Notes: Mom's three goodnight notes on an old upright piano
            # (our own 3-note motif E4 - G4 - C5, code-made). Each note = 8 slightly inharmonic string partials (f_n = n f sqrt(1 + B n^2),
            # B 0.0004: what makes it sound like a piano string, not an organ) with faster decay for higher partials, a felt-hammer
            # thump (low-passed noise, 25 ms) and a 2-string beat (+0.8 Hz detune). Lands at shot-local 0.10 / 0.70 / 1.30 s
            # = noir.PN_NOTE_T, where the keys sink in the picture. Low-passed at 5 kHz: no hiss block.
            for j, f in enumerate((329.6, 392.0, 523.3)):
                tt, _ = env(2.4, 0.002, 1.0)
                sig = np.zeros(len(tt))
                for k in range(1, 9):
                    fk = k * f * np.sqrt(1 + 0.0004 * k * k)
                    sig += (np.sin(2 * np.pi * fk * tt) + 0.7 * np.sin(2 * np.pi * (fk + 0.8) * tt)) * (0.6 ** (k - 1)) * np.exp(-tt * (1.4 + 0.9 * k))
                sig *= np.minimum(1, tt / 0.003)
                th = np.arange(int(0.025 * SR)) / SR
                sig[:len(th)] += _bq(rng.standard_normal(len(th)), "lowpass", 900) * np.exp(-th * 160) * 0.8
                add(_bq(sig, "lowpass", 5000), at + 0.10 + 0.6 * j, 0.11)
        elif name == "hum4":  # 2026-12-28 Reel 95: the fourth note HUMMED back from inside the closed piano, in "my" voice: a nasal
            # "mmm" on B3 (246.9 Hz) = harmonics through two formant bumps (250 Hz + 1 kHz) with a 5 Hz vibrato that wobbles in late,
            # muffled by the lid (low-pass 1.4 kHz), plus the piano's strings ringing in sympathy (soft B partials, slow swell). 1.8 s.
            tt = np.arange(int(1.8 * SR)) / SR
            vib = 1 + 0.012 * np.sin(2 * np.pi * 5.0 * tt) * np.minimum(1, tt / 0.8)
            ph = 2 * np.pi * np.cumsum(246.9 * vib) / SR
            v = sum(np.sin(k * ph) * (0.7 ** (k - 1)) for k in range(1, 9))
            v = _bq(v, "bandpass", [180, 340]) * 1.0 + _bq(v, "bandpass", [800, 1200]) * 0.35
            v *= np.minimum(1, tt / 0.25) * np.minimum(1, (1.8 - tt) / 0.4)
            add(_bq(v, "lowpass", 1400), at + 0.1, 0.20)
            ring = sum(np.sin(2 * np.pi * k * 246.9 * np.sqrt(1 + 0.0004 * k * k) * tt) * (0.5 ** k) for k in range(1, 6))
            add(_bq(ring * np.sin(np.pi * np.minimum(1, tt / 1.8)) ** 2, "lowpass", 2500), at + 0.3, 0.05)
        elif name == "ballroll":  # 2026-12-28 Reel 96 Strike: a bowling ball rolling AWAY down a wooden lane into the dark: a low
            # rolling rumble (40-260 Hz noise + a 70 Hz body with harmonics phones can play via a saturated 140-500 Hz copy) whose
            # level and brightness fall as the ball slows and recedes (2.6 s), with the faint thump of the board seams ticking slower
            # and slower. It never ends in a crash: it just fades into the hall (the story's silence).
            d_ = 2.6; tt = np.arange(int(d_ * SR)) / SR; fall = np.exp(-tt * 1.1)
            r_ = _bq(rng.standard_normal(len(tt)), "bandpass", [40, 260], 2) * fall
            body = np.sin(2 * np.pi * np.cumsum(70 * (0.8 + 0.2 * fall)) / SR) * fall
            add(r_ + 0.5 * body, at + 0.05, 0.45); add(_bq(np.tanh((r_ + body) * 4), "bandpass", [140, 500]) * fall, at + 0.05, 0.20)
            k = 0.08; gap = 0.09
            while k < d_ - 0.2:
                tk, ek = env(0.03, 0.001, 120); add(_bq(rng.standard_normal(len(tk)), "bandpass", [150, 900]) * ek * np.exp(-k * 1.3), at + k, 0.10)
                k += gap; gap *= 1.22
        elif name == "return_clunk":  # 2026-12-28 Reel 96: the ball return waking up: the machine's belt rumble swelling from under
            # the floor (60-300 Hz, 1.4 s, rising), then the ball knocking up through the rubber flap and dropping onto the rack rails:
            # a heavy CC0 impact (kenney impactSoft_heavy, pitched down 4 st) + a short metal rail ring (CC0 metalClick pitched down).
            tt = np.arange(int(1.4 * SR)) / SR
            add(_bq(rng.standard_normal(len(tt)), "bandpass", [60, 300], 2) * (tt / 1.4) ** 1.5, at, 0.40)
            add(_bq(np.tanh(_bq(rng.standard_normal(len(tt)), "lowpass", 200) * 6), "bandpass", [140, 600]) * (tt / 1.4) ** 2, at, 0.10)
            im = _cc0("kenney_impactsounds/impactSoft_heavy_*.ogg", rng)
            if im is not None: add(_pitch(im, -4), at + 1.35, 0.55)
            else:
                tk, ek = env(0.25, 0.001, 18); add(np.sin(2 * np.pi * (60 + 80 * np.exp(-tk * 30)) * tk) * ek, at + 1.35, 0.6)
            mc = _cc0("kenney_rpgaudio/metalClick*.ogg", rng)
            if mc is not None: add(_bq(_pitch(mc, -5), "lowpass", 4000), at + 1.45, 0.25)
        elif name == "speaker":  # 2026-12-28 Reel 94: a drive-thru speaker keying on: a dull relay click, then ~1.1 s of crackle in
            # the speaker's narrow band (300-3000 Hz, gated in syllable-sized bursts so it reads as a voice line opening, not broadband
            # hiss), then a soft click off. Sits UNDER the narration.
            tt, e = env(0.03, 0.0005, 140); add(_bq(np.diff(rng.standard_normal(len(tt)), prepend=0), "bandpass", [300, 3000]) * e, at, 0.35)
            tt = np.arange(int(1.1 * SR)) / SR
            h = _bq(rng.standard_normal(len(tt)), "bandpass", [300, 3000], 2)
            gate = 0.35 + 0.65 * (np.sin(2 * np.pi * 4.2 * tt) * np.sin(2 * np.pi * 1.3 * tt + 0.5) > 0.1)
            crackle = (rng.random(len(tt)) > 0.998) * rng.standard_normal(len(tt)) * 3
            add(_bq(h * gate + crackle, "lowpass", 3000) * np.minimum(1, tt / 0.03) * np.minimum(1, (1.1 - tt) / 0.1), at + 0.04, 0.14)
            tt, e = env(0.03, 0.0005, 140); add(_bq(np.diff(rng.standard_normal(len(tt)), prepend=0), "bandpass", [300, 3000]) * e, at + 1.18, 0.25)
        elif name == "static":  # a kid's walkie-talkie keying up: squelch click, a burst of band-limited hiss, then a roger beep
            tt, e = env(0.03, 0.0005, 120); add(np.diff(rng.standard_normal(len(tt)), prepend=0) * e, at, 0.5)
            tt = np.arange(int(0.9 * SR)) / SR
            h = lp(rng.standard_normal(len(tt)), 3500) - lp(rng.standard_normal(len(tt)), 300)
            crackle = (rng.random(len(tt)) > 0.9985) * rng.standard_normal(len(tt)) * 4
            add((h + crackle) * np.minimum(1, tt / 0.02) * np.exp(-tt * 1.6), at + 0.03, 0.3)
            tt, e = env(0.12, 0.002, 18); add(np.sin(2 * np.pi * 1750 * tt) * e, at + 0.95, 0.12)
        elif name == "streak":  # a meteor: an airy hiss that swells and darts across (band-passed noise, pitch rising), with a glassy shimmer tail
            tt, e = env(0.9, 0.05, 4)
            nz = rng.standard_normal(len(tt)); hi = nz - lp(nz, 40); air = lp(hi, 6)
            sw = np.sin(np.pi * np.clip(tt / 0.7, 0, 1)) ** 1.5
            shim = sum(np.sin(2 * np.pi * f * tt * (1 + 0.15 * tt)) * (0.5 ** i) for i, f in enumerate((2093, 3136, 4186))) * np.exp(-((tt - 0.35) / 0.25) ** 2)
            add(air * sw * 1.4 + shim * 0.25, at, 0.16)
        elif name == "lullaby":  # an original 7-note music-box phrase (code-made, no borrowed melody): plucked sines with a soft decay
            notes = (659.3, 784.0, 880.0, 784.0, 659.3, 587.3, 659.3)
            for j, f in enumerate(notes):
                tt, e = env(1.2, 0.002, 3.2)
                add((np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * 2 * f * tt) * np.exp(-tt * 6)) * e, at + j * 0.36, 0.10)
        elif name in ("ratchet", "ratchet3"):   # 2026-12-16 Reel 42: a music-box key being turned: a spring ratchet = a train of dry pawl
            # clicks (band-passed 1.8-7 kHz so phones play them) with a tiny metal ring, one group per turn; ratchet3 = three turns
            for g_ in range(3 if name == "ratchet3" else 1):
                for j in range(7):
                    tt, e = env(0.035, 0.0003, 140)
                    c = _bq(rng.standard_normal(len(tt)), "bandpass", [1800, 7000]) + 0.4 * np.sin(2 * np.pi * rng.uniform(3100, 3500) * tt)
                    add(c * e, at + g_ * 0.62 + j * 0.055 * (1 + 0.15 * rng.random()), 0.20)
        elif name in ("musicbox", "musicbox_wrong"):   # Grandma's music box: an original 8-note phrase (code-made), comb tines = sines with
            # an inharmonic 2.76x partial and a fast-decaying tick; musicbox_wrong plays it to the end and keeps going: 4 more notes that
            # sag flat and slow down like a spring wound too far
            notes = [(784.0, 0.34), (987.8, 0.34), (1174.7, 0.34), (987.8, 0.34), (880.0, 0.34), (784.0, 0.34), (659.3, 0.34), (784.0, 0.7)]
            if name == "musicbox_wrong": notes += [(739.99, 0.45), (698.5, 0.55), (622.3, 0.7), (554.4, 0.9)]
            k = 0.0
            for f, d_ in notes:
                tt, e = env(1.4, 0.001, 2.8)
                tine = np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(2 * np.pi * 2.76 * f * tt) * np.exp(-tt * 9) + 0.3 * np.sin(2 * np.pi * 2 * f * tt) * np.exp(-tt * 5)
                add(tine * e, at + k, 0.11); k += d_
        elif name == "hangup":  # video call dropping: two short descending tones (phone-speaker band), then a dead click
            for j, f in enumerate((988.0, 740.0)):
                tt, e = env(0.16, 0.004, 22)
                add((np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * 2 * f * tt)) * e, at + j * 0.17, 0.22)
            tt, e = env(0.03, 0.0005, 150); add(np.diff(rng.standard_normal(len(tt)), prepend=0) * e, at + 0.42, 0.12)
        elif name == "glitch":  # a frozen video call: 5 short digital stutters (gated 1-3 kHz buzz + bit-crushed noise)
            for j in range(5):
                tt = np.arange(int(0.05 * SR)) / SR; g = np.sin(np.pi * tt / tt[-1])
                z = np.round(rng.standard_normal(len(tt)) * 3) / 3
                add((np.sin(2 * np.pi * rng.uniform(1000, 3000) * tt) * 0.5 + z * 0.3) * g, at + j * rng.uniform(0.08, 0.14), 0.12)
        elif name == "keys":    # typing on a mechanical keyboard: ~20 uneven key clicks with a heavier space bar, then the enter key
            at2 = at
            for j in range(20):
                tt, e = env(0.035, 0.0004, 140); g = 0.10 + 0.05 * rng.random()
                add((np.diff(rng.standard_normal(len(tt)), prepend=0) * 0.6 + np.sin(2 * np.pi * rng.uniform(1800, 2600) * tt) * 0.4) * e, at2, g)
                at2 += rng.uniform(0.045, 0.09) + (0.08 if j % 6 == 5 else 0)
            tt, e = env(0.08, 0.0005, 60); add((np.diff(rng.standard_normal(len(tt)), prepend=0) + np.sin(2 * np.pi * 700 * tt)) * e, at2 + 0.12, 0.2)
        elif name == "bell":    # one shake of a brass sleigh bell: 3-4 jingles, each = a pellet hitting the shell -> a short click
            # plus a cluster of inharmonic modes (modal synthesis, ratios of a thin brass sphere), slightly detuned per jingle
            nj = 3 + int(rng.random() * 2); at2 = at
            for j in range(nj):
                tt = np.arange(int(0.9 * SR)) / SR; f0 = 2350 * (1 + rng.uniform(-0.02, 0.02))
                sig = np.zeros(len(tt))
                for ratio, amp, dec in ((1.0, 1.0, 9), (1.52, 0.6, 12), (2.41, 0.45, 16), (3.17, 0.3, 22), (0.62, 0.35, 7)):
                    sig += amp * np.sin(2 * np.pi * f0 * ratio * tt + rng.uniform(0, 6.3)) * np.exp(-tt * dec * (1 + 0.3 * rng.random()))
                click = np.diff(rng.standard_normal(len(tt)), prepend=0) * np.exp(-tt * 400)
                g = (0.16 if j == 0 else 0.10) * (0.8 + 0.4 * rng.random())
                add((sig * np.minimum(1, tt / 0.0015) + click * 0.8), at2, g)
                at2 += rng.uniform(0.07, 0.13)
        elif name == "bells3":  # 2026-12-24 Reel 75 Grandma's Bells: a leather strap of brass sleigh bells shaken OUTSIDE the back door in
            # Grandma's rhythm, on the picture's clock (noir.GB_RING = 0.25 / 0.55 / 1.15 s inside each shot-local 2.0 s cycle): each shake =
            # 6-9 jingles in ~0.25 s from three bell sizes (modal synthesis as `bell`), decaying, then low-passed 5 kHz (heard through
            # the glass) and a touch of the strap's leather creak (CC0 cloth, band-passed). Kept under the narration.
            c = 0.0
            while c < max(dur - 0.3, 0.3):
                for t0 in (0.25, 0.55, 1.15):
                    if c + t0 >= dur: break
                    nj = 6 + int(rng.random() * 4); ln = int(0.8 * SR); buf = np.zeros(ln + int(0.4 * SR))
                    for j in range(nj):
                        tt = np.arange(ln) / SR; f0 = rng.choice((2050.0, 2480.0, 2950.0)) * (1 + rng.uniform(-0.02, 0.02))
                        sig = np.zeros(ln)
                        for ratio, amp, dec in ((1.0, 1.0, 10), (1.52, 0.55, 13), (2.41, 0.35, 18), (0.62, 0.3, 8)):
                            sig += amp * np.sin(2 * np.pi * f0 * ratio * tt + rng.uniform(0, 6.3)) * np.exp(-tt * dec * (1 + 0.3 * rng.random()))
                        click = np.diff(rng.standard_normal(ln), prepend=0) * np.exp(-tt * 400)
                        o = int(j * 0.25 / nj * SR + rng.uniform(0, 0.02) * SR)
                        buf[o:o + ln] += (sig * np.minimum(1, tt / 0.0015) + click * 0.6) * np.exp(-j * 0.16) * (0.7 + 0.5 * rng.random())
                    add(_bq(buf, "lowpass", 5000), at + c + t0, 0.075)
                    cl = _cc0("kenney_rpgaudio/cloth*.ogg", rng)
                    if cl is not None: add(_bq(cl[:int(0.12 * SR)], "bandpass", [250, 1500]), at + c + t0 - 0.02, 0.10)
                c += 2.0
        elif name == "paper_rip":  # 2026-12-24 Reel 77 Five O'Clock: wrapping paper being ripped DOWNSTAIRS on the picture's clock
            # (noir.ST_RIP = 1.3 s per pull): each rip = a 0.25-0.45 s band-passed noise sweep that rises in pitch (the tear running along
            # the sheet) with sparse crackle clicks (paper fibres), then a short crinkle; low-passed 4.5 kHz + quiet (it's a floor away).
            c = 0.15
            while c < max(dur - 0.3, 0.3):
                ln = rng.uniform(0.25, 0.45); tt = np.arange(int(ln * SR)) / SR; u = tt / ln
                nz = rng.standard_normal(len(tt))
                lo = _bq(nz, "bandpass", [900, 2600]); hi = _bq(nz, "bandpass", [2600, 4400])
                sig = lo * (1 - u) + hi * u
                sig *= (rng.random(len(tt)) > 0.35) * 0.6 + 0.4
                crk = np.diff(rng.standard_normal(len(tt)), prepend=0) * (rng.random(len(tt)) > 0.992)
                e = np.minimum(1, tt / 0.03) * np.minimum(1, (ln - tt) / 0.05)
                add(_bq((sig + crk * 1.5) * e, "lowpass", 4500), at + c, 0.09)
                tt2 = np.arange(int(0.18 * SR)) / SR
                cr = rng.standard_normal(len(tt2)) * (rng.random(len(tt2)) > 0.97) * np.exp(-tt2 * 14)
                add(_bq(cr, "bandpass", [1200, 4000]), at + c + ln + 0.05, 0.06)
                c += 1.3
        elif name == "match":   # striking a match: 2 dry scratches on the box, a crackling flare that whooshes up, then a soft flutter
            for j, (d_, g_) in enumerate(((0.07, 0.10), (0.11, 0.16))):
                tt, e = env(d_, 0.002, 25)
                grit = _bq(rng.standard_normal(len(tt)), "bandpass", [1500, 6000]) * (rng.random(len(tt)) > 0.6)
                add(grit * e, at + j * 0.16, g_)
            tt = np.arange(int(0.7 * SR)) / SR; sw = np.minimum(1, tt / 0.05) * np.exp(-tt * 4.5)
            flare = _bq(rng.standard_normal(len(tt)), "bandpass", [300, 3500]) * sw
            crack = rng.standard_normal(len(tt)) * (rng.random(len(tt)) > 0.997) * np.exp(-tt * 6)
            add(flare + crack * 0.8, at + 0.33, 0.20)
            tt = np.arange(int(1.2 * SR)) / SR
            add(_bq(rng.standard_normal(len(tt)), "lowpass", 250) * (0.5 + 0.5 * np.sin(2 * np.pi * 7 * tt)) * np.exp(-tt * 2), at + 0.6, 0.12)
        elif name == "sparkler":   # (2026-12-31 00:29, Reel 110 Sparkler) a sparkler catching and burning beside you: a soft "fff"
            # ignition swell, then ~1.8 s of dense tiny crackles (sparse impulses, band 1.5-5.5 kHz, never a hiss carpet above 6 kHz) over a
            # quiet low fizz (band 400-1800 Hz) so phones hear it; fades out. Band-limited on purpose: a broadband hiss reads as a harsh block.
            tt = np.arange(int(2.2 * SR)) / SR
            env_ = np.minimum(1, tt / 0.18) * np.clip((2.2 - tt) / 0.5, 0, 1)
            add(_bq(rng.standard_normal(len(tt)), "bandpass", [400, 1800]) * env_ * (0.8 + 0.2 * np.sin(2 * np.pi * 9 * tt)), at, 0.05)
            cr = rng.standard_normal(len(tt)) * (rng.random(len(tt)) > 0.992) * env_
            add(_bq(cr, "bandpass", [1500, 5500]), at + 0.05, 0.30)
            tt2, e2 = env(0.25, 0.04, 9)
            add(_bq(rng.standard_normal(len(tt2)), "bandpass", [600, 2500]) * e2, at, 0.10)   # the "fff" as it catches
        elif name == "lighter":   # a cheap lighter that won't catch: three flint-wheel flicks 0.8 s apart (gritty scratch + tiny click),
            # the last one with a weak puff of flame. Matches noir.sparklers' 0.8 s lighter flash clock.
            for j in range(3):
                tt, e = env(0.06, 0.001, 40)
                add(_bq(rng.standard_normal(len(tt)) * (rng.random(len(tt)) > 0.5), "bandpass", [1800, 5000]) * e, at + j * 0.8, 0.14)
                tt, e = env(0.01, 0.0005, 300); add(_bq(rng.standard_normal(len(tt)), "bandpass", [2000, 4500]) * e, at + j * 0.8 + 0.05, 0.10)
            tt = np.arange(int(0.3 * SR)) / SR
            add(_bq(rng.standard_normal(len(tt)), "bandpass", [250, 1500]) * np.minimum(1, tt / 0.03) * np.exp(-tt * 10), at + 1.66, 0.08)
        elif name in ("ice_thump", "ice_thump1"):   # stomps from UNDER the ice: a deep muffled boom through solid ice (no air click on
            # top, it is under you), a short wood-like knock, and the dispersive pew that runs off across the pond. Two stomps 0.55 s apart.
            for j in range(1 if name == "ice_thump1" else 2):
                a0 = at + 0.3 + j * 0.55
                tt, e = env(0.9, 0.003, 6)
                add(np.sin(2 * np.pi * (48 + 60 * np.exp(-tt * 25)) * tt) * e + 0.4 * np.sin(2 * np.pi * 96 * tt) * e * np.exp(-tt * 6), a0, 0.30)
                kn = _cc0("kenney_impactsounds/impactWood_heavy*.ogg", rng)
                if kn is not None: add(_bq(_pitch(kn, -7), "lowpass", 900), a0, 0.22)
                add(ice_chirp(0.9, 2600, 160, rng), a0 + 0.03, 0.12)
        elif name == "ice_crack":   # the ice giving way a little: sharp broadband snap, a splintering tick train, then a long pew
            tt, e = env(0.05, 0.0005, 80); add(_bq(rng.standard_normal(len(tt)), "highpass", 600) * e, at + 0.2, 0.35)
            for j in range(9): tt, e = env(0.02, 0.0005, 160); add(_bq(rng.standard_normal(len(tt)), "bandpass", [900, 5000]) * e, at + 0.22 + j * rng.uniform(0.015, 0.05), 0.12)
            add(ice_chirp(1.4, 3200, 120, rng, k=6), at + 0.24, 0.16)
        elif name in ("ring", "ring2", "ring3"):   # an old wall phone's bell (2026-12-11, Reel 31): a clapper hits two small steel gongs
            # ~20 times a second; each hit = a short cluster of inharmonic modes (modal synthesis) around 1-3 kHz, so it reads on phones.
            # ring = one 1.0 s burst; ring2/ring3 = two/three bursts with 1.0 s gaps (a short version of the real 2 s on / 4 s off cadence)
            nb = {"ring": 1, "ring2": 2, "ring3": 3}[name]
            for b in range(nb):
                t0 = at + b * 2.0; hits = 20
                for j in range(hits):
                    tt = np.arange(int(0.12 * SR)) / SR; f0 = (1180 if j % 2 == 0 else 1410) * (1 + rng.uniform(-0.004, 0.004))
                    sig = sum(a_ * np.sin(2 * np.pi * f0 * r_ * tt + rng.uniform(0, 6.3)) * np.exp(-tt * d_)
                              for r_, a_, d_ in ((1.0, 1.0, 22), (2.32, 0.45, 35), (3.9, 0.25, 50), (0.5, 0.2, 18)))
                    click = _bq(rng.standard_normal(len(tt)), "bandpass", [2000, 6000]) * np.exp(-tt * 500) * 0.6
                    g = 0.075 * min(1.0, (j + 1) / 3) * (1.0 if j < hits - 2 else 0.6)
                    add((sig + click) * np.minimum(1, tt / 0.001), t0 + j * 0.05, g)
        elif name == "machine":   # an answering machine picking up: relay clack, tape-motor whir, then a 1 kHz beep
            tt, e = env(0.05, 0.0005, 90); add(_bq(rng.standard_normal(len(tt)), "bandpass", [600, 3500]) * e * 1.6, at, 0.5)
            tt = np.arange(int(0.9 * SR)) / SR
            whir = _bq(rng.standard_normal(len(tt)), "bandpass", [380, 900]) * (0.6 + 0.4 * np.sin(2 * np.pi * 28 * tt))
            add(whir * np.minimum(1, tt / 0.1) * np.minimum(1, (0.9 - tt) / 0.2), at + 0.08, 0.06)
            tt = np.arange(int(0.45 * SR)) / SR
            add(np.sin(2 * np.pi * 1000 * tt) * np.minimum(1, tt / 0.005) * np.minimum(1, (0.45 - tt) / 0.01), at + 1.05, 0.12)
        elif name == "squeak":  # 2026-12-16 Reel 37: a fingertip dragged through wet condensation on a window (stick-slip): 3-5 short
            # squeaks, each a buzzy pulse train whose pitch glides (450 -> 1100 Hz) with jitter, band-passed 900-4500 Hz (phone-audible)
            off = 0.0; k = 0
            while off < max(dur, 0.8) and k < 6:
                ln = rng.uniform(0.14, 0.32); tt = np.arange(int(ln * SR)) / SR
                f = rng.uniform(450, 650) + rng.uniform(250, 550) * (tt / ln) ** 1.4 + 25 * rng.standard_normal(len(tt)).cumsum() / np.sqrt(len(tt))
                ph = 2 * np.pi * np.cumsum(f) / SR
                sig = np.sign(np.sin(ph)) * 0.6 + np.sin(2 * ph) * 0.4                 # rough, rubbery harmonics
                sig = _bq(sig, "bandpass", [900, 4500]) * np.minimum(1, tt / 0.012) * np.minimum(1, (ln - tt) / 0.04)
                sig *= 0.7 + 0.3 * np.sin(2 * np.pi * rng.uniform(18, 30) * tt)        # stick-slip flutter
                add(sig, at + off, 0.16); off += ln + rng.uniform(0.04, 0.12); k += 1
        elif name == "frost_spread":   # 2026-12-17 06:30 (solstice Reel): a palm pressed flat on a freezing pane, frost racing out from
            # it: a soft low "press" thump on the glass (180-600 Hz, no boom), then ~1.4 s of tiny crystal crackles that thin out as they
            # spread (dense -> sparse), each a 25-90-sample click band-passed 1.8-5.2 kHz (phone-audible, nothing above 6 kHz = no hiss
            # block), over a faint glassy 2.9 kHz ring that decays. Quiet on purpose: it sits under the narration.
            tt, e = env(0.22, 0.002, 22)
            add(_bq(rng.standard_normal(len(tt)), "bandpass", [180, 600]) * e + 0.25 * np.sin(2 * np.pi * 2900 * tt) * np.exp(-tt * 9), at, 0.22)
            ln = max(1.4, min(dur, 2.2)); m = int(ln * SR); cr = np.zeros(m)
            for _ in range(140):
                u = rng.random() ** 1.8                                    # crackles bunch up at the start, then thin out
                i_ = int(u * (m - 200)); cl = int(rng.integers(25, 90))
                cr[i_:i_ + cl] += rng.standard_normal(cl) * np.exp(-np.arange(cl) / rng.uniform(6, 22)) * rng.uniform(0.25, 1.0) * (1 - 0.6 * u)
            add(_bq(_bq(cr, "bandpass", [1800, 5200]), "lowpass", 5000) * np.minimum(1, np.arange(m) / (0.02 * SR)), at + 0.08, 0.16)
        elif name == "candle_gutter":   # 2026-12-17 06:30: a candle flame guttering in a draught: three soft breathy "fff" puffs (band
            # 300-1800 Hz, slow attack, never bright) with a tiny wax spit tick on the last one. Used for the near-silence before a reveal.
            for j in range(3):
                ln = rng.uniform(0.22, 0.34); tt = np.arange(int(ln * SR)) / SR
                puff = _bq(_bq(rng.standard_normal(len(tt)), "bandpass", [300, 1800]), "lowpass", 2200) * np.sin(np.pi * tt / ln) ** 2
                add(puff, at + j * rng.uniform(0.32, 0.45), 0.10 * (1 - 0.2 * j))
            tt, e = env(0.04, 0.0003, 180); add(np.sin(2 * np.pi * 3300 * tt) * e, at + 1.05, 0.06)
        elif name == "tap_glass":   # two fingertip taps on a window pane: short bright knocks with a glassy ring
            for j in range(2):
                tt, e = env(0.18, 0.0005, 45)
                ring_ = sum(np.sin(2 * np.pi * f * tt) * np.exp(-tt * d_) for f, d_ in ((1850, 30), (2930, 40), (4100, 55)))
                add((_bq(rng.standard_normal(len(tt)), "bandpass", [700, 3000]) * np.exp(-tt * 160) + 0.35 * ring_) * e, at + j * 0.32, 0.30)
        elif name == "paper":   # 2026-12-16 Reel 43: folded paper being opened/crinkled in the dark: 6-9 crinkle bursts, each a dense
            # cluster of micro-clicks band-passed 1.2-5.5 kHz (phone-audible, no hiss above 6 kHz) over a soft 400-1200 Hz rustle
            off = 0.0; k = 0
            while off < max(dur, 0.9) and k < 9:
                ln = rng.uniform(0.07, 0.2); m = int(ln * SR); burst = np.zeros(m)
                for _ in range(rng.integers(6, 22)):
                    i_ = rng.integers(0, max(1, m - 200)); cl = rng.integers(40, 160)
                    burst[i_:i_ + cl] += rng.standard_normal(cl) * np.exp(-np.arange(cl) / rng.uniform(12, 40)) * rng.uniform(0.3, 1.0)
                burst = _bq(burst, "bandpass", [1200, 5500]) + 0.5 * _bq(rng.standard_normal(m), "bandpass", [400, 1200]) * np.hanning(m)
                add(burst, at + off, 0.20 * rng.uniform(0.6, 1.0)); off += ln + rng.uniform(0.03, 0.16); k += 1
        elif name == "pen_scratch":   # 2026-12-17 Reel 48 Santa's Note: a ballpoint writing on a card on a wooden table. Handwriting =
            # strokes of 60-220 ms (a word) with tiny gaps; each stroke is a fine friction noise band-passed 1.5-4.5 kHz whose level
            # wobbles at the letter rate (7-11 Hz, loops and downstrokes) + a faint 180-500 Hz table thump on each stroke start, so
            # it reads as writing, not hiss. Stays under 5 kHz for phones. Length = dur (min 1.2 s).
            off = 0.0
            while off < max(dur, 1.2):
                ln = rng.uniform(0.06, 0.22); m = int(ln * SR); tt = np.arange(m) / SR
                wob = 0.55 + 0.45 * np.abs(np.sin(2 * np.pi * rng.uniform(7, 11) * tt + rng.uniform(0, 3)))
                st = _bq(_bq(rng.standard_normal(m), "bandpass", [1500, 4500]), "lowpass", 4500, order=6) * wob * np.hanning(m) ** 0.5
                add(st, at + off, 0.11 * rng.uniform(0.7, 1.0))
                tt2, e2 = env(0.03, 0.0005, 120); add(_bq(rng.standard_normal(len(tt2)), "bandpass", [180, 500]) * e2, at + off, 0.05)
                off += ln + (rng.uniform(0.18, 0.35) if rng.random() < 0.25 else rng.uniform(0.02, 0.07))
        elif name == "cup_tip":   # a small plastic cup knocked over on a wooden nightstand: hollow knock, a short roll, a tiny tooth rattle
            tt, e = env(0.25, 0.0005, 30)
            knock = (np.sin(2 * np.pi * 820 * tt) * 0.6 + np.sin(2 * np.pi * 1340 * tt) * 0.4) * np.exp(-tt * 38) + _bq(rng.standard_normal(len(tt)), "bandpass", [500, 2500]) * np.exp(-tt * 120)
            add(knock * e, at, 0.30)
            rl = 0.55; tt = np.arange(int(rl * SR)) / SR
            add(_bq(rng.standard_normal(len(tt)), "bandpass", [300, 1400]) * (1 - tt / rl) * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * tt)), at + 0.06, 0.07)
            for j in range(3):
                tt, e = env(0.05, 0.0003, 160); add(np.sin(2 * np.pi * rng.uniform(2600, 3400) * tt) * e, at + 0.12 + j * rng.uniform(0.06, 0.11), 0.10 / (j + 1))
        elif name in ("slat3", "slat2"):   # 2026-12-17 Reel 44: knuckles on the pine slats of a bunk bed, heard from right under them:
            # recorded CC0 plank/wood knocks (Kenney), muffled a little through the mattress, hits at +0.15 s then every 0.33 s (the
            # bunkbed scene jolts the slats on the same frames: _bk_jolt).
            for j in range(3 if name == "slat3" else 2):
                kn = _cc0("kenney_impactsounds/impactPlank_medium_*.ogg", rng)
                if kn is None: break
                k2 = _bq(_pitch(kn, -2 + rng.uniform(-0.5, 0.5)), "lowpass", 3200)
                add(k2 + 0.5 * _bq(k2, "highpass", 1200), at + 0.15 + 0.33 * j, 0.55)
        elif name == "bunk_sag":   # weight settling onto bunk slats: a long low wood groan (recorded creak pitched way down) + a soft
            # mattress thump + two small spring ticks
            a = _cc0("kenney_rpgaudio/creak*.ogg", rng)
            if a is not None: add(_bq(_pitch(a, -7), "lowpass", 2500), at + 0.05, 0.5)
            th = _cc0("kenney_impactsounds/impactSoft_heavy_*.ogg", rng)
            if th is not None: add(_pitch(th, -3), at + 0.1, 0.45)
            for k in range(2):
                tt, e = env(0.08, 0.001, 60); add(np.sin(2 * np.pi * (1900 + 300 * k) * tt) * e, at + 0.5 + 0.35 * k, 0.06)
        elif name in ("flick2", "flick4", "myflick2"):   # 2026-12-17 Reel 45: a kid's clicky flashlight switch, on + off for each flash,
            # at the doorgap scene's DG_ON times (0.15/0.6/1.05/1.5 s): a hard plastic click (2-5 kHz transient + 900 Hz body), the "off"
            # click softer. "flick*" = out in the hall through the door (muffled), "myflick2" = your own torch, right by your ear (dry, louder).
            near = name == "myflick2"
            for j, t0 in enumerate((0.15, 0.6, 1.05, 1.5)[:4 if name == "flick4" else 2]):
                for off, g in ((0.0, 1.0), (0.21, 0.55)):
                    tt, e = env(0.03, 0.0002, 220)
                    c = _bq(rng.standard_normal(len(tt)), "bandpass", [2000, 5200]) * e * 1.6 + np.sin(2 * np.pi * 900 * tt) * np.exp(-tt * 300) * 0.6
                    if not near: c = _bq(c, "lowpass", 2600) * 1.4
                    add(c, at + t0 + off, g * (0.42 if near else 0.30))
        elif name == "floor_tap4":   # 2026-12-17 Reel 45: long fingernails tapping floorboards, two... and two (doorgap DG_TAP times):
            # recorded CC0 plank knock pitched up + high-passed (small, hard, close) + a dry nail tick at 3.2 kHz on the hit
            for t0 in (0.2, 0.5, 1.3, 1.6):
                kn = _cc0("kenney_impactsounds/impactPlank_medium_*.ogg", rng)
                if kn is not None: add(_bq(_pitch(kn, 5 + rng.uniform(-0.5, 0.5)), "highpass", 700), at + t0, 0.32)
                tt, e = env(0.02, 0.0002, 300); add(np.sin(2 * np.pi * 3200 * tt) * e, at + t0, 0.10)
        elif name == "nail_scrape":   # nails dragged across wooden boards toward you: gritty 800-3500 Hz scrape, swelling over ~1 s
            ln = max(0.9, min(dur, 1.6)); m = int(ln * SR); tt = np.arange(m) / SR
            grit = rng.standard_normal(m) * (0.5 + 0.5 * (rng.random(m) > 0.93))
            sc = _bq(grit, "bandpass", [800, 3500]) * (tt / ln) ** 0.6 * np.hanning(m) ** 0.3 * (0.7 + 0.3 * np.sin(2 * np.pi * 11 * tt))
            add(sc, at + 0.05, 0.12)
        elif name == "pat3":   # 2026-12-17 Reel 47 Three Pats: a palm patting your foot through a thick quilt, three times at the
            # plowtuck scene's PT_PAT hits (0.25/0.65/1.05 s): recorded CC0 soft impact pitched down + low-passed (muffled by the quilt),
            # a high-passed copy so phone speakers keep the "pat", and a tiny cloth brush after each one.
            for t0 in (0.25, 0.65, 1.05):
                th = _cc0("kenney_impactsounds/impactSoft_medium_*.ogg", rng)
                if th is None: break
                th = _pitch(th, -3 + rng.uniform(-0.4, 0.4)); m = _bq(th, "lowpass", 1600)
                add(_bq(m + 0.6 * _bq(m, "highpass", 500), "lowpass", 3200), at + t0, 0.6)   # 1st spectrogram: hits reached 9 kHz -> capped
                tt, e = env(0.12, 0.01, 25); add(_bq(rng.standard_normal(len(tt)), "bandpass", [900, 2600]) * e, at + t0 + 0.04, 0.03)
        elif name == "rope_bell2":   # 2026-12-23 Reel 67 Treehouse Bell: a small brass bell tied on a pulley rope, yanked twice from
            # below = two rings at noir.TH_RING (+0.30 / +0.95 s). Each yank: a rope creak/flick (CC0 creak +3 st, band 400-2500 Hz), the
            # clapper hits one side then the other (2 strikes 70 ms apart), each strike = click + inharmonic modes of a hand bell
            # (f0 ~1250 Hz, ratios of a thin bell), long-ish decay. Modes capped < 9 kHz (no hiss).
            for c in (0.30, 0.95):
                cr = _cc0("kenney_rpgaudio/creak*.ogg", rng)
                if cr is not None: add(_bq(_pitch(cr, 3)[:int(0.25 * SR)], "bandpass", [400, 2500]), at + c - 0.08, 0.06)
                for j, g_ in enumerate((0.15, 0.09)):
                    tt = np.arange(int(1.6 * SR)) / SR; f0 = 1250 * (1 + rng.uniform(-0.01, 0.01))
                    sig = sum(a_ * np.sin(2 * np.pi * f0 * r_ * tt + rng.uniform(0, 6.3)) * np.exp(-tt * d_)
                              for r_, a_, d_ in ((1.0, 1.0, 2.6), (2.0, 0.45, 4.0), (2.76, 0.4, 5.5), (5.4, 0.18, 9.0), (0.5, 0.25, 2.0)))
                    click = _bq(np.diff(rng.standard_normal(len(tt)), prepend=0) * np.exp(-tt * 450), "lowpass", 6000)
                    add(sig * np.minimum(1, tt / 0.001) + click * 0.5, at + c + j * 0.07, g_)
        elif name == "tipbell":   # 2026-12-17 Reel 49 Flag's Up: the tiny brass bell clipped to an ice-fishing rod tip when a fish
            # (or something) tugs the line: 6-9 fast jingles in ~0.8 s, each a pellet click + a few inharmonic modes of a SMALL bell
            # (f0 ~3.1 kHz, thinner and quicker than the sleigh `bell`), getting weaker as the tip settles. Modes capped < 9 kHz.
            nj = 6 + int(rng.random() * 4); at2 = at
            for j in range(nj):
                tt = np.arange(int(0.5 * SR)) / SR; f0 = 3100 * (1 + rng.uniform(-0.025, 0.025))
                sig = sum(a_ * np.sin(2 * np.pi * f0 * r_ * tt + rng.uniform(0, 6.3)) * np.exp(-tt * d_)
                          for r_, a_, d_ in ((1.0, 1.0, 14), (1.47, 0.5, 18), (2.31, 0.3, 26), (0.71, 0.35, 10)))
                click = _bq(np.diff(rng.standard_normal(len(tt)), prepend=0) * np.exp(-tt * 500), "lowpass", 7000)
                add(sig * np.minimum(1, tt / 0.001) + click * 0.6, at2, 0.10 * (1 - 0.07 * j) * (0.8 + 0.4 * rng.random()))
                at2 += rng.uniform(0.06, 0.12)
        elif name in ("knock_wall", "knock_under"):   # 2026-12-17 Reel 51: ONE knock back at noir.GR_KNOCK (+0.30 s).
            # knock_wall: a knuckle on the plaster wall from the next room = recorded CC0 Kenney plank knock, low-passed at 900 Hz
            # (a wall eats the highs) with a soft 110 Hz body thump. knock_under: the same knock from the floor right under your bed:
            # pitched down 3 semitones, closer and drier (low-pass 1.6 kHz), plus a short wooden floor resonance at 180 Hz.
            kn = _cc0("kenney_impactsounds/impactPlank_medium_*.ogg", rng)
            tt, e = env(0.16, 0.001, 28)
            if name == "knock_wall":
                if kn is not None: add(_bq(kn, "lowpass", 900), at + 0.30, 0.55)
                add(np.sin(2 * np.pi * 110 * tt) * e, at + 0.30, 0.30)
            else:
                if kn is not None: add(_bq(_pitch(kn, -3), "lowpass", 1600), at + 0.30, 0.75)
                add(np.sin(2 * np.pi * 180 * tt) * np.exp(-tt * 18) * e, at + 0.30, 0.25)
        elif name in ("hull_knock", "hull_knock_up"):   # 2026-12-23 Reel 66 Hull Knock: TWO knocks on the boat's wooden hull at
            # noir.HB_KNOCK (0.30 / 0.62 s, shot clock). hull_knock = from OUTSIDE, below the waterline: recorded CC0 plank knock pitched
            # down 4 st and low-passed at 700 Hz (water + planking eat the highs), a 90 Hz hull boom, and a short watery "glug" tail
            # (band-passed noise with a falling 300->120 Hz tone). hull_knock_up = your own two knocks from inside: drier, brighter
            # (plank low-passed 2 kHz, 130 Hz body), no tail.
            import noir as _nr
            for j, c in enumerate(_nr.HB_KNOCK):
                g = 1.0 if j == 0 else 1.1
                pl = _cc0("kenney_impactsounds/impactPlank_medium_*.ogg", rng)
                tt, e = env(0.22, 0.001, 18)
                if name == "hull_knock":
                    if pl is not None: add(_bq(_pitch(pl, -4), "lowpass", 700), at + c, 0.85 * g)
                    add(np.sin(2 * np.pi * 90 * tt) * e, at + c, 0.38 * g)
                    tg = np.arange(int(0.35 * SR)) / SR
                    glug = np.sin(2 * np.pi * np.cumsum(300 - 180 * tg / 0.35) / SR) * np.exp(-tg * 9) * np.minimum(1, tg / 0.01)
                    add(glug + _bq(rng.standard_normal(len(tg)), "bandpass", [200, 800]) * np.exp(-tg * 12) * 0.5, at + c + 0.04, 0.10 * g)
                else:
                    if pl is not None: add(_bq(pl, "lowpass", 2000), at + c, 0.60 * g)
                    add(np.sin(2 * np.pi * 130 * tt) * e, at + c, 0.22 * g)
        elif name == "knock_glass":   # 2026-12-19 Reel 57 Night Train: Dad's ritual tap tap... tap on the frosted glass of the
            # compartment door, on noir.TR_TAP (0.10 / 0.38 / 1.05 s in every 2.0 s cycle, SHOT clock; contact at +0.11 s when the
            # fist reaches the glass). Each tap = recorded CC0 light glass impact pitched down 2 st (a thick pane, not a wine glass)
            # and low-passed at 3.2 kHz (no hiss), a dry wood-frame thock (CC0 plank, low-passed 1.4 kHz) and a 160 Hz door-leaf
            # body thump; the third tap is a touch harder. Repeats for the whole shot like the picture.
            taps, cyc = (0.10, 0.38, 1.05), 2.0
            k = 0
            while k * cyc + taps[0] < max(dur - 0.15, 0.3):
                for j, t0 in enumerate(taps):
                    c = k * cyc + t0 + 0.11
                    if c > dur - 0.05: break
                    g = (1.0 if j < 2 else 1.25) * (0.9 + 0.2 * rng.random())
                    gl = _cc0("kenney_impactsounds/impactGlass_light_*.ogg", rng)
                    if gl is not None: add(_bq(_pitch(gl, -2 + rng.uniform(-0.3, 0.3)), "lowpass", 3200), at + c, 0.34 * g)
                    pl = _cc0("kenney_impactsounds/impactPlank_medium_*.ogg", rng)
                    if pl is not None: add(_bq(pl, "lowpass", 1400), at + c, 0.30 * g)
                    tt, e = env(0.14, 0.001, 30); add(np.sin(2 * np.pi * 160 * tt) * e, at + c, 0.20 * g)
                k += 1
        elif name == "fort_tap":   # 2026-12-18 Reel 56 Password: two knuckle taps on the taut blanket wall of a fort at noir.FT_TAP
            # (0.30 / 0.62 s): recorded CC0 soft impact pitched down + low-passed (wool swallows the click) + a 140 Hz cloth "thup",
            # a high-passed copy at low level so phone speakers keep the tap, and a short wool brush after each one.
            for t0 in (0.30, 0.62):
                th = _cc0("kenney_impactsounds/impactSoft_medium_*.ogg", rng)
                if th is not None:
                    m_ = _bq(_pitch(th, -2 + rng.uniform(-0.4, 0.4)), "lowpass", 1400)
                    add(_bq(m_ + 0.5 * _bq(m_, "highpass", 450), "lowpass", 3000), at + t0, 0.55)
                tt, e = env(0.12, 0.001, 30); add(np.sin(2 * np.pi * 140 * tt) * e, at + t0, 0.22)
                tt, e = env(0.10, 0.01, 30); add(_bq(rng.standard_normal(len(tt)), "bandpass", [700, 2200]) * e, at + t0 + 0.03, 0.025)
        elif name == "snip2":   # 2027-01-01 Reel 119 Haircut: two barber-scissor snips at noir HC_SNIP (0.30 / 0.62 s, the picture's
            # blade-close clock). Each snip = a short steel shear (noise band 2.5-7 kHz, 45 ms, fast decay: blades sliding) ending in a
            # CC0 metal click pitched up 4 st (band 1.2-6 kHz) as the blades meet, + a 900 Hz ring tick (0.06 s) so phone speakers keep it.
            for t0 in HC_SNIP_SFX:
                tt, e = env(0.045, 0.004, 60)
                add(_bq(rng.standard_normal(len(tt)), "bandpass", [2500, 7000]) * e, at + t0 - 0.045, 0.05)
                mc = _cc0("kenney_rpgaudio/metalClick.ogg", rng)
                if mc is not None: add(_bq(_pitch(mc, 4 + rng.uniform(-0.4, 0.4)), "bandpass", [1200, 6000])[:int(0.12 * SR)], at + t0, 0.20)   # r2: 0.30 peaked -1.9 dB = HOT under the voice
                tt, e = env(0.06, 0.001, 50); add(np.sin(2 * np.pi * 900 * tt) * e, at + t0, 0.06)
        elif name == "grasscrunch":   # 2027-01-02 Reel 126 Three Kings: something chewing the camels' grass in the shoebox, 3 bites at
            # 0.0 / 0.33 / 0.70 s (the tufts' twitch frames). Each = CC0 footstep_grass pitched DOWN 3 st (dry stalks snapping, band
            # 600-5,000 Hz, 0.11 s) + a wet low jaw thud (impactSoft_medium -8 st, band 90-600 Hz, 0.09 s, low). The last one softer.
            for i, t0 in enumerate((0.0, 0.33, 0.70)):
                g_ = (1.0, 0.9, 0.7)[i]
                gr = _cc0("kenney_impactsounds/footstep_grass_00%d.ogg" % (i % 5), rng)
                if gr is not None: add(_bq(_pitch(gr, -3 + rng.uniform(-0.5, 0.5)), "bandpass", [600, 5000])[:int(0.11 * SR)], at + t0, 0.16 * g_)
                sf = _cc0("kenney_impactsounds/impactSoft_medium_00%d.ogg" % ((i + 2) % 5), rng)
                if sf is not None: add(_bq(_pitch(sf, -8), "bandpass", [90, 600])[:int(0.09 * SR)], at + t0 + 0.01, 0.08 * g_)
        elif name == "rooftap2":   # 2027-01-02 Reel 130 Pump Four: two knuckle taps on the car roof, heard from INSIDE, at noir GZ_T (0.30 /
            # 0.62 s, the picture's headliner-dent frames). Each = CC0 impactPlank_medium pitched DOWN 4 st (the knuckle thud, band
            # 180-2,500 Hz, 0.09 s, muffled by the headliner) + the roof skin's sheet-metal "bonk" (modes 235 / 590 / 1,310 Hz, 0.16 s decay,
            # phone-audible above 200 Hz) + a tiny fabric/dust sift after (CC0 cloth, band 1.5-5 kHz, very low). The 2nd a touch softer.
            for i, t0 in enumerate(GZ_T_SFX):
                g_ = 1.0 if i == 0 else 0.85
                im = _cc0("kenney_impactsounds/impactPlank_medium_00%d.ogg" % (i + 1), rng)
                if im is not None: add(_bq(_pitch(im, -4 + rng.uniform(-0.3, 0.3)), "bandpass", [180, 2500])[:int(0.09 * SR)], at + t0, 0.15 * g_)   # r1 0.20 peaked -1.4 dB = HOT
                tt, e = env(0.16, 0.001, 18); add((np.sin(2 * np.pi * 235 * tt) + 0.6 * np.sin(2 * np.pi * 590 * tt) + 0.25 * np.sin(2 * np.pi * 1310 * tt)) * e, at + t0, 0.05 * g_)
                cl = _cc0("kenney_rpgaudio/cloth*.ogg", rng)
                if cl is not None: add(_bq(cl, "bandpass", [1500, 5000])[:int(0.12 * SR)], at + t0 + 0.05, 0.02 * g_)
        elif name == "glasstap2":   # 2027-01-02 Reel 131 Shark Glass: two knuckle taps on a thick aquarium panel heard from the room side,
            # landing ON noir AQ_T (0.30 / 0.62 s, the palm-press frames). Each = CC0 impactGlass_heavy pitched DOWN 9 st (thick acrylic is a
            # dull thunk, not a clink; band 200-2,500 Hz, 0.10 s) + the panel's low body (120 + 330 Hz, 0.20 s decay) + a small water
            # bubble burst after (3 short rising 700-1,400 Hz blips, very low). The 2nd a touch softer.
            for i, t0 in enumerate(AQ_T_SFX):
                g_ = 1.0 if i == 0 else 0.85
                gl = _cc0("kenney_impactsounds/impactGlass_heavy_00%d.ogg" % ((i + 2) % 5), rng)
                if gl is not None: add(_bq(_pitch(gl, -9 + rng.uniform(-0.4, 0.4)), "bandpass", [200, 2500])[:int(0.10 * SR)], at + t0, 0.11 * g_)   # r1 0.18 peaked -1.3 dB = HOT
                tt, e = env(0.20, 0.001, 16); add((np.sin(2 * np.pi * 120 * tt) + 0.6 * np.sin(2 * np.pi * 330 * tt)) * e, at + t0, 0.045 * g_)
                for b in range(3):
                    tt, e = env(0.03, 0.002, 90); f0 = rng.uniform(700, 1000)
                    add(np.sin(2 * np.pi * (f0 + 8000 * tt) * tt) * e, at + t0 + 0.06 + b * 0.045, 0.012 * g_)
        elif name == "giftdrop":   # 2027-01-02 Reel 126 Three Kings: the gold-wrapped gift lowered into my shoe: a paper crinkle as the
            # grey hand lets go (CC0 cloth pitched UP 3 st = stiff wrapping paper, band 1,200-6,000 Hz, 0.25 s) then the box settling into
            # the sneaker (impactSoft_medium -4 st, band 150-1,500 Hz, 0.08 s) at +0.22 s.
            cl = _cc0("kenney_rpgaudio/cloth*.ogg", rng)
            if cl is not None: add(_bq(_pitch(cl, 3), "bandpass", [1200, 6000])[:int(0.25 * SR)], at, 0.14)
            sf = _cc0("kenney_impactsounds/impactSoft_medium_001.ogg", rng)
            if sf is not None: add(_bq(_pitch(sf, -4), "bandpass", [150, 1500])[:int(0.08 * SR)], at + 0.22, 0.16)
        elif name == "ovenknock2":   # 2027-01-02 Reel 128 Oven Knock: two knuckle knocks on the oven-door glass FROM INSIDE at noir OV_K
            # (0.30 / 0.62 s, the picture's press frames). Each = CC0 impactGlass_heavy pitched DOWN 6 st (a thick double-pane thunk,
            # band 250-3,500 Hz, 0.12 s) + the door's hollow steel box resonance (190 + 520 Hz, 0.14 s decay, muffled) + a tiny
            # rack rattle after (band 1.5-4 kHz, 50 ms, very low). The 2nd a touch softer.
            for i, t0 in enumerate(OV_K_SFX):
                g_ = 1.0 if i == 0 else 0.85
                gl = _cc0("kenney_impactsounds/impactGlass_heavy_00%d.ogg" % (i % 5), rng)
                if gl is not None: add(_bq(_pitch(gl, -6 + rng.uniform(-0.4, 0.4)), "bandpass", [250, 3500])[:int(0.12 * SR)], at + t0, 0.20 * g_)
                tt, e = env(0.14, 0.001, 22); add((np.sin(2 * np.pi * 190 * tt) + 0.5 * np.sin(2 * np.pi * 520 * tt)) * e, at + t0, 0.06 * g_)
                tt, e = env(0.05, 0.002, 60); add(_bq(rng.standard_normal(len(tt)), "bandpass", [1500, 4000]) * e, at + t0 + 0.05, 0.015 * g_)
        elif name == "switch2":   # 2027-01-02 Reel 125 Porch Light: Mom's porch-light wall switch flipped off/on twice, landing ON noir
            # PL_F (0.30 / 0.62 s, the picture's blink frames): each = the click pair of "click" (muffled a little: it is inside the house).
            for t0 in PL_F_SFX:
                for off, g in ((0, 0.5), (0.035, 0.3)):
                    tt, e = env(0.05, 0.0005, 120)
                    add(_bq((lp(rng.standard_normal(len(tt)), 2) + np.sin(2 * np.pi * 2400 * tt)) * e, "lowpass", 4000), at + t0 + off, g)
        elif name == "lampflick2":   # 2027-01-02 Reel 125 Porch Light: a palm closes over a porch lantern twice at noir PL_F (0.30 / 0.62 s,
            # the picture's cup frames). Each = a soft skin-on-glass tap (CC0 impactGlass_light pitched DOWN 5 st, band 400-4,000 Hz,
            # 80 ms) + the bulb's filament buzz dropping out (120 Hz-AM band 150-2,500 Hz noise, 0.16 s, phone-audible) + a tiny
            # relay tick when it comes back (band 2-5 kHz, 10 ms). The 2nd a touch softer.
            for i, t0 in enumerate(PL_F_SFX):
                g_ = 1.0 if i == 0 else 0.85
                gl = _cc0("kenney_impactsounds/impactGlass_light_00%d.ogg" % (i % 5), rng)
                if gl is not None: add(_bq(_pitch(gl, -5 + rng.uniform(-0.4, 0.4)), "bandpass", [400, 4000])[:int(0.08 * SR)], at + t0, 0.14 * g_)
                tt = np.arange(int(0.16 * SR)) / SR
                bz = _bq(rng.standard_normal(len(tt)), "bandpass", [150, 2500]) * (0.5 + 0.5 * np.sin(2 * np.pi * 120 * tt)) * np.exp(-tt / 0.06)
                add(bz, at + t0, 0.06 * g_)
                tt, e = env(0.010, 0.0005, 300); add(_bq(rng.standard_normal(len(tt)), "bandpass", [2000, 5000]) * e, at + t0 + 0.16, 0.02 * g_)
        elif name == "bounce2":   # 2027-01-01 Reel 124 Bounce Pass: a basketball dribbled twice on a cold concrete driveway at noir HP_B
            # (0.30 / 0.62 s, the picture's squash frames). Each bounce = CC0 impactSoft_heavy pitched UP 3 st (the rubber slap, band
            # 180-3,500 Hz, 0.16 s) + the ball's hollow "pang" (the air cavity: 430 + 1,150 Hz, 0.11 s decay, phone-audible) + a 12 ms
            # concrete grit tick (band 2-5 kHz, very low). The 2nd bounce a touch softer.
            for i, t0 in enumerate(BP_B_SFX):
                g_ = 1.0 if i == 0 else 0.85
                im = _cc0("kenney_impactsounds/impactSoft_heavy_00%d.ogg" % (i % 5), rng)
                if im is not None: add(_bq(_pitch(im, 3 + rng.uniform(-0.4, 0.4)), "bandpass", [180, 3500])[:int(0.16 * SR)], at + t0, 0.20 * g_)
                tt, e = env(0.11, 0.001, 30); add((np.sin(2 * np.pi * 430 * tt) + 0.45 * np.sin(2 * np.pi * 1150 * tt)) * e, at + t0, 0.05 * g_)
                tt, e = env(0.012, 0.0005, 300); add(_bq(rng.standard_normal(len(tt)), "bandpass", [2000, 5000]) * e, at + t0, 0.02 * g_)
        elif name == "scope_tap2":   # 2027-01-01 Reel 123 Stargazing: two fingertip taps on the aluminium telescope tube at noir TL_TAP
            # (0.30 / 0.62 s, the picture's finger clock). Each tap = CC0 metalClick pitched DOWN 2 st (band 900-6,000 Hz, 0.1 s) + the tube's
            # hollow ring (1,870 + 4,300 Hz, 0.25 s decay, phone-audible) + a low 310 Hz body knock (40 ms) so it sounds like a tube, not a bell.
            mc = _cc0("kenney_rpgaudio/metalClick.ogg", rng)
            for t0 in TL_TAP_SFX:
                if mc is not None: add(_bq(_pitch(mc, -2 + rng.uniform(-0.3, 0.3)), "bandpass", [900, 6000])[:int(0.10 * SR)], at + t0, 0.12)
                tt, e = env(0.25, 0.001, 16); add((np.sin(2 * np.pi * 1870 * tt) + 0.3 * np.sin(2 * np.pi * 4300 * tt)) * e, at + t0, 0.03)
                tt, e = env(0.04, 0.001, 60); add(np.sin(2 * np.pi * 310 * tt) * e, at + t0, 0.05)
        elif name == "carrot_tap2":   # 2027-01-02 Reel 129 Snowman: a fingertip tapping a frozen carrot nose twice at noir SNM_T (0.30 / 0.62 s,
            # the picture's finger clock). Each tap = CC0 impactWood_light pitched UP 5 st (a small, dull, woody knock, band 500-5,000 Hz,
            # 0.09 s) + a short 620 Hz body "tok" (30 ms decay, phone-audible) + a tiny snow sift after it (CC0 footstep_snow, pitched up
            # 7 st, band 1.5-6 kHz, very low). The 2nd tap slightly louder (he always pushes it in on the second).
            for i, t0 in enumerate(SNM_T_SFX):
                g_ = 0.9 if i == 0 else 1.0
                im = _cc0("kenney_impactsounds/impactWood_light_00%d.ogg" % (i + 1), rng)
                if im is not None: add(_bq(_pitch(im, 5 + rng.uniform(-0.3, 0.3)), "bandpass", [500, 5000])[:int(0.09 * SR)], at + t0, 0.22 * g_)
                tt, e = env(0.06, 0.001, 33); add(np.sin(2 * np.pi * 620 * tt) * e, at + t0, 0.06 * g_)
                sn = _cc0("kenney_impactsounds/footstep_snow_00%d.ogg" % (i + 2), rng)
                if sn is not None: add(_bq(_pitch(sn, 7), "bandpass", [1500, 6000])[:int(0.18 * SR)], at + t0 + 0.04, 0.035 * g_)
        elif name == "toot2":   # 2027-01-01 Reel 122 Train Set: Grandpa's model-train whistle pressed twice at noir TS_TOOT (0.30 / 0.62 s,
            # the picture's button clock). Each toot = a small steam-whistle chord (520 / 655 / 780 Hz + soft 2nd harmonics, a 3 % pitch
            # scoop up over the first 40 ms, 20 ms attack, 50 ms release; the 2nd toot longer) + breath noise (band 900-3,200 Hz, low), all
            # band-passed 400-4,000 Hz like a toy speaker, + the button's plastic click 20 ms before (CC0 metalClick up 6 st, very low).
            mc = _cc0("kenney_rpgaudio/metalClick.ogg", rng)
            for i, t0 in enumerate(TS_TOOT_SFX):
                L = 0.20 if i == 0 else 0.32; tt = np.arange(int(L * SR)) / SR
                sc = 1 - 0.03 * np.exp(-tt / 0.04)
                e = np.minimum(1, tt / 0.02) * np.minimum(1, (L - tt) / 0.05)
                ch = sum(np.sin(2 * np.pi * np.cumsum(f * sc) / SR) + 0.25 * np.sin(4 * np.pi * np.cumsum(f * sc) / SR) for f in (520, 655, 780)) / 3
                br = _bq(rng.standard_normal(len(tt)), "bandpass", [900, 3200]) * 0.25
                add(_bq((ch + br) * e, "bandpass", [400, 4000]), at + t0, 0.08)   # r1: 0.11 peaked -1.6 dB under the voice = HOT
                if mc is not None: add(_bq(_pitch(mc, 6), "bandpass", [1500, 6000])[:int(0.05 * SR)], at + t0 - 0.02, 0.05)
        elif name == "plate_tap2":   # 2027-01-01 Reel 121 Dishes: two taps on a wet ceramic plate rim at noir DW_TAP (0.30 / 0.62 s, the
            # picture's nail/ring clock). Each tap = a CC0 light-glass impact pitched DOWN 3 st (thicker ceramic, not glass), band 900-5,500 Hz,
            # trimmed to 0.22 s with a fast fade, + a short 1,480 Hz ring (0.18 s decay: the plate's own note, phone-audible) and a single
            # water drip 0.2 s later (a 30 ms sine chirp rising 700 -> 1,500 Hz, very low) so it sounds wet.
            for t0 in DW_TAP_SFX:
                g_ = _cc0("kenney_impactsounds/impactGlass_light_*.ogg", rng)
                if g_ is not None:
                    g_ = _bq(_pitch(g_, -3 + rng.uniform(-0.3, 0.3))[:int(0.22 * SR)], "bandpass", [900, 5500]); g_ = g_ * np.linspace(1, 0, len(g_)) ** 2
                    add(g_, at + t0, 0.14)   # r1: 0.20 peaked -2.1 dB under the voice = HOT
                tt, e = env(0.18, 0.001, 22); add((np.sin(2 * np.pi * 1480 * tt) + 0.3 * np.sin(2 * np.pi * 3950 * tt)) * e, at + t0, 0.035)
                tt = np.arange(int(0.03 * SR)) / SR; ch = np.sin(2 * np.pi * np.cumsum(700 + 800 * tt / 0.03) / SR) * np.sin(np.pi * tt / 0.03)
                add(ch, at + t0 + 0.2, 0.025)
        elif name == "claw_drop":   # 2027-01-01 Reel 120 Claw: the claw machine drops on "drop": a latch clunk at 0.30 s (CC0 metalClick
            # pitched down 5 st, band 300-3,000 Hz, + a 140 Hz cabinet thump), then the winch motor whine lowering for 0.9 s (a 210 -> 150 Hz
            # buzz with odd harmonics, band 200-2,400 Hz, soft attack/release) and the prongs closing at 1.25 s (second click, lighter).
            mc = _cc0("kenney_rpgaudio/metalClick.ogg", rng)
            if mc is not None: add(_bq(_pitch(mc, -5), "bandpass", [300, 3000])[:int(0.15 * SR)], at + 0.30, 0.13)   # r2: 0.22 peaked -2.7 dB = HOT under the voice
            tt, e = env(0.14, 0.001, 30); add(np.sin(2 * np.pi * 140 * tt) * e, at + 0.30, 0.11)
            if dur > 0.5:
                L = min(0.9, dur - 0.4); tg = np.arange(int(L * SR)) / SR
                fq = 210 - 60 * tg / L; ph = 2 * np.pi * np.cumsum(fq) / SR
                bz = np.sin(ph) + 0.33 * np.sin(3 * ph) + 0.2 * np.sin(5 * ph)
                bz *= np.minimum(1, tg / 0.06) * np.minimum(1, (L - tg) / 0.1)
                add(_bq(bz, "bandpass", [200, 2400]), at + 0.36, 0.045)
            if dur > 1.35 and mc is not None: add(_bq(_pitch(mc, -1), "bandpass", [600, 4000])[:int(0.1 * SR)], at + 1.25, 0.12)
        elif name == "popcorn_shake2":   # 2027-01-01 Reel 118 Popcorn: a paper popcorn bucket shaken twice at noir CN_SHAKE (0.30 / 0.62 s,
            # the picture's jolt clock): each shake = a dull cardboard bump (CC0 soft impact pitched down 3 st, < 900 Hz) + a dense rattle of
            # ~45 tiny kernel ticks over ~0.2 s (band 1.2-5.5 kHz, decaying) + a short paper rustle (500-1800 Hz) so phones hear the body.
            for t0 in (0.30, 0.62):
                th = _cc0("kenney_impactsounds/impactSoft_medium_*.ogg", rng)
                if th is not None: add(_bq(_pitch(th, -3), "lowpass", 900), at + t0, 0.35)
                for j in range(45):
                    u = rng.uniform(0, 1) ** 1.6 * 0.22
                    tt, e = env(rng.uniform(0.004, 0.012), 0.0002, rng.uniform(300, 700))
                    add(_bq(rng.standard_normal(len(tt)), "bandpass", [1200, 5500]) * e, at + t0 + 0.01 + u, 0.11 * (1 - u / 0.3))
                tt, e = env(0.16, 0.005, 18)
                add(_bq(rng.standard_normal(len(tt)), "bandpass", [500, 1800]) * e, at + t0, 0.10)
        elif name == "table_tap":   # 2026-12-31 Reel 111 Last Piece: two fingertip taps on a wooden card table at 0.30 / 0.62 s (same
            # clock as noir sc_puzzle's tap dip): recorded CC0 light wood impact pitched up 3 st + band 300-5,000 Hz (a nail click, not a
            # knock) + a 180 Hz table "tok" under it so small phone speakers keep the weight.
            for t0 in (0.30, 0.62):
                th = _cc0("kenney_impactsounds/impactWood_light_*.ogg", rng)
                if th is not None:
                    add(_bq(_bq(_pitch(th, 3 + rng.uniform(-0.3, 0.3)), "highpass", 300), "lowpass", 5000), at + t0, 0.5)
                tt, e = env(0.09, 0.001, 45); add(np.sin(2 * np.pi * 180 * tt) * e, at + t0, 0.25)
        elif name == "midnight_chime":   # 2026-12-31 Reel 112 Grapes: the TV's midnight countdown clock, one deep bong per chime on noir
            # sc_grapes' 1.1 s counting clock (Dad's finger peaks at shot-local 0.55 + 1.1 k). Each bong = inharmonic bell partials on a
            # 262 Hz strike (x1, 2.0, 2.76, 4.1, decaying faster as they rise) low-passed at 2.6 kHz, through a small TV-speaker band
            # (180-3,000 Hz) so it reads as "on the TV", not in the room; a faint CC0 heavy bell impact pitched down gives the metal attack.
            k = 0
            while 0.55 + 1.1 * k < dur:
                t0 = 0.55 + 1.1 * k
                tt, e = env(1.6, 0.003, 2.6)
                b_ = sum(np.sin(2 * np.pi * 262 * r_ * tt) * np.exp(-tt * (1.5 + 2.2 * i)) * a_ for i, (r_, a_) in enumerate(((1, 1), (2.0, 0.5), (2.76, 0.35), (4.1, 0.2))))
                add(_bq(_bq(b_ * e, "lowpass", 2600), "bandpass", [180, 3000]), at + t0, 0.11 if k == 0 else 0.085)   # r2: 0.16 peaked -1.9 dB = HOT under the voice (Grapes render 1)
                im = _cc0("kenney_impactsounds/impactBell_heavy_*.ogg", rng)
                if im is not None: add(_bq(_pitch(im, -5), "bandpass", [200, 2400])[:int(0.5 * SR)], at + t0, 0.04)
                k += 1
        elif name == "grape_drop":   # a peeled grape dropping onto a china plate at shot-local 0.40 s (noir sc_grapes dropt clock) with one
            # small bounce at 0.55 s: a soft wet tick (CC0 light soft impact pitched up 9 st, band 900-4,000 Hz) + a tiny china ring
            # (2.9 / 4.4 kHz sines, 0.25 s, very quiet so it never reads as hiss) + a 200 Hz body thump for phone speakers.
            for t0, g_ in ((0.40, 1.0), (0.55, 0.45)):
                th = _cc0("kenney_impactsounds/impactSoft_medium_*.ogg", rng)
                if th is not None: add(_bq(_pitch(th, 9), "bandpass", [900, 4000])[:int(0.2 * SR)], at + t0, 0.45 * g_)
                tt, e = env(0.25, 0.001, 18)
                add((np.sin(2 * np.pi * 2900 * tt) + 0.5 * np.sin(2 * np.pi * 4400 * tt)) * e, at + t0, 0.025 * g_)
                tt, e = env(0.08, 0.001, 40); add(np.sin(2 * np.pi * 200 * tt) * e, at + t0, 0.22 * g_)
        elif name == "piece_snap":   # a cardboard jigsaw piece pressed into place: short dull click (CC0 light wood impact pitched up 7 st,
            # band 800-4,500 Hz) + a tiny cardboard scuff just before it.
            tt, e = env(0.08, 0.01, 40); add(_bq(rng.standard_normal(len(tt)), "bandpass", [900, 3000]) * e, at + 0.05, 0.05)
            th = _cc0("kenney_impactsounds/impactWood_light_*.ogg", rng)
            if th is not None: add(_bq(_pitch(th, 7), "bandpass", [800, 4500]), at + 0.14, 0.45)
        elif name == "monitor_cough":   # your sister coughing upstairs, heard through the baby monitor's tiny speaker: the monitor's
            # faint carrier hiss (band 400-3 kHz) under two dry coughs. Each cough = a glottal burst (noise through a 500-2500 Hz band
            # with a fast attack and ~120 ms decay) + a short voiced tail at ~220 Hz, all squeezed through the speaker band.
            ln = 1.4; m = int(ln * SR); tt = np.arange(m) / SR
            hiss = _bq(rng.standard_normal(m), "bandpass", [400, 3000]) * np.minimum(1, tt / 0.05) * np.minimum(1, (ln - tt) / 0.1)
            add(hiss, at + 0.1, 0.012)
            for t0 in (0.25, 0.75):
                tt, e = env(0.22, 0.004, 14)
                burst = _bq(rng.standard_normal(len(tt)), "bandpass", [500, 2500]) * e
                voiced = np.sign(np.sin(2 * np.pi * 220 * tt)) * np.exp(-tt * 20) * 0.25
                add(_bq(burst + _bq(voiced, "bandpass", [300, 2500]), "bandpass", [350, 3200]), at + t0, 0.20)
        elif name == "snow_swish":   # 2026-12-18 Reel 52 Snow Angels: arms sweeping a snow angel (noir.sc_angelyard sweep, 1.4 s period =
            # two strokes): each stroke = a soft band-passed noise swell (packed snow brushed, 500-2500 Hz) + one CC0 snow-footstep crunch
            # pitched down under it, every 0.7 s across the shot, alternating slightly in level (left arm / right arm)
            k = 0.0; j = 0
            while k < max(dur, 1.4) - 0.3:
                ts = np.arange(int(0.55 * SR)) / SR
                sw = _bq(rng.standard_normal(len(ts)), "bandpass", [500, 2500]) * np.sin(np.pi * ts / ts[-1]) ** 2
                add(sw, at + k, 0.10 if j % 2 else 0.085)
                cr = _cc0("kenney_impactsounds/footstep_snow_*.ogg", rng)
                if cr is not None: add(_pitch(cr, -4), at + k + 0.18, 0.16)
                k += 0.7; j += 1
        elif name == "lift_stop":   # 2026-12-23 Reel 69: a chairlift lurching to a stop: one heavy low metal clunk through the hanger
            # (CC0 heavy bell impact -12 st, low-passed = steel, not a bell) + a latch rattle, then hanger creaks on the turning points of
            # the damped sway in noir.sc_chairlift (angle ~ exp(-0.55 t) sin(2.6 t + 0.15) -> turns at ~0.55, 1.76, 2.97 s), fading.
            bl = _cc0("kenney_impactsounds/impactBell_heavy_*.ogg", rng)
            if bl is not None: add(_bq(_pitch(bl, -12), "lowpass", 1400), at, 0.55)
            tt, e = env(0.35, 0.002, 12); add(_bq(rng.standard_normal(len(tt)), "lowpass", 180) * e, at, 0.5)
            ml = _cc0("kenney_rpgaudio/metalLatch*.ogg", rng)
            if ml is not None: add(_bq(_pitch(ml, -5), "bandpass", [300, 4000]), at + 0.04, 0.22)
            for j, tc in enumerate((0.55, 1.76, 2.97)):
                cr = _cc0("kenney_rpgaudio/creak*.ogg", rng)
                if cr is not None: add(_bq(_pitch(cr, -3 - j)[:int(0.45 * SR)], "bandpass", [250, 2200]), at + tc, 0.16 * float(np.exp(-0.55 * tc)))
        elif name == "slowknock3":   # 2026-12-25 Reel 79 First Foot: three slow knocks on a wooden cellar door on the picture's clock
            # (noir.FF_KNOCK 0.30 / 1.00 / 1.70 s in a 2.6 s cycle, shot-local, same as noir._ff_knock): a recorded CC0 plank impact pitched
            # down 3 st (a heavy knuckle on a solid door) + a soft low body thump 90 Hz, low-passed so it is felt more than heard sharp.
            c = 0.0
            while c < max(dur - 0.3, 0.3):
                for t0 in (0.30, 1.00, 1.70):
                    if c + t0 >= dur: break
                    kn = _cc0("kenney_impactsounds/impactPlank_medium_*.ogg", rng)
                    if kn is not None: add(_bq(_pitch(kn, -3), "lowpass", 2400)[:int(0.3 * SR)], at + c + t0, 0.55)
                    tt, e = env(0.16, 0.001, 30)
                    add(np.sin(2 * np.pi * 90 * tt) * e, at + c + t0, 0.35)
                c += 2.6
        elif name == "glassknock3":   # 2027-01-01 Reel 79 First Foot P2: Dad's three slow knocks on the FRONT DOOR's frosted glass, on
            # noir.FF_KNOCK (0.30 / 1.00 / 1.70 s in a 2.6 s cycle, shot-local; the sharp fist lands on the same frames). Each = recorded
            # CC0 light glass impact -4 st, low-passed 3 kHz (a thick pane, heard from down the hall), a dry frame thock (CC0 plank, LP
            # 1.2 kHz) and a 140 Hz door body; quieter + darker than the cellar's slowknock3 so the two doors sound different.
            c = 0.0
            while c < max(dur - 0.3, 0.3):
                for t0 in (0.30, 1.00, 1.70):
                    if c + t0 >= dur: break
                    gl = _cc0("kenney_impactsounds/impactGlass_light_*.ogg", rng)
                    if gl is not None: add(_bq(_pitch(gl, -4 + rng.uniform(-0.3, 0.3)), "lowpass", 3000), at + c + t0, 0.30)
                    pl = _cc0("kenney_impactsounds/impactPlank_medium_*.ogg", rng)
                    if pl is not None: add(_bq(pl, "lowpass", 1200)[:int(0.25 * SR)], at + c + t0, 0.22)
                    tt, e = env(0.14, 0.001, 30); add(np.sin(2 * np.pi * 140 * tt) * e, at + c + t0, 0.18)
                c += 2.6
        elif name == "roof_press":   # 2026-12-29 Reel 102 Feet Up: two palms slapped flat on the cab's felt headliner, right above us, at
            # shot-local 0.25 and 0.40 s: a CC0 soft impact pitched way down and low-passed (a padded roof flexing, a thump you feel), then
            # the sheet-metal roof answering (CC0 light metal-ish glass impact pitched -9 st, low-passed 1.8 kHz), then a dry felt drag.
            for k, t0 in enumerate((0.25, 0.40)):
                if t0 >= dur: break
                im = _cc0("kenney_impactsounds/impactSoft_heavy_*.ogg", rng)
                if im is not None: add(_bq(_pitch(im, -6), "lowpass", 900)[:int(0.3 * SR)], at + t0, 0.60)
                gl = _cc0("kenney_impactsounds/impactGlass_light_*.ogg", rng)
                if gl is not None: add(_bq(_pitch(gl, -9), "lowpass", 1800)[:int(0.3 * SR)], at + t0 + 0.01, 0.10)
            tt, e = env(0.35, 0.05, 6)
            if 0.55 < dur: add(_bq(rng.standard_normal(len(tt)), "bandpass", [300, 1400]) * e, at + 0.55, 0.035)
        elif name == "glasspress":   # 2026-12-25 Reel 80 Car Wash: a wet palm slapped flat on the outside of the car window on the picture's
            # clock (noir.CWH_T 2.4 s cycle, press at shot-local 0.30 s, same as noir._cw_press): a soft CC0 impact pitched down (the palm),
            # a quiet CC0 light-glass impact pitched down and low-passed (the pane flexing, not breaking) and a short squeak of skin on wet
            # glass (band-passed CC0 creak, pitched up) as it settles.
            c = 0.0
            while c < max(dur - 0.3, 0.3):
                t0 = c + 0.30
                if t0 >= dur: break
                im = _cc0("kenney_impactsounds/impactSoft_heavy_*.ogg", rng)
                if im is not None: add(_bq(_pitch(im, -3), "lowpass", 1600)[:int(0.25 * SR)], at + t0 - 0.01, 0.50)
                gl = _cc0("kenney_impactsounds/impactGlass_light_*.ogg", rng)
                if gl is not None: add(_bq(_pitch(gl, -7), "lowpass", 2500)[:int(0.3 * SR)], at + t0, 0.14)
                cr = _cc0("kenney_rpgaudio/creak*.ogg", rng)
                if cr is not None: add(_bq(_pitch(cr, 4)[:int(0.18 * SR)], "bandpass", [700, 2600]), at + t0 + 0.12, 0.07)
                c += 2.4
        elif name == "rope_tug2":   # 2026-12-25 Reel 78 Whiteout: a rope tied to my belt yanked twice on the picture's clock (noir.WO_TUG
            # 2.2 s, pulses at 0.25 / 0.60 s shot-local, the same as noir._wo_tug): a short CC0 creak (rope fibres straining, band 250-1800 Hz),
            # a cloth grab (the belt/snowsuit pulled) and a soft low CC0 impact pitched down (the jerk through my body).
            c = 0.0
            while c < max(dur - 0.25, 0.3):
                for t0 in (0.25, 0.60):
                    if c + t0 >= dur: break
                    cr = _cc0("kenney_rpgaudio/creak*.ogg", rng)
                    if cr is not None: add(_bq(_pitch(cr, -2)[:int(0.22 * SR)], "bandpass", [250, 1800]), at + c + t0 - 0.06, 0.22)
                    cl = _cc0("kenney_rpgaudio/cloth*.ogg", rng)
                    if cl is not None: add(_bq(cl[:int(0.14 * SR)], "bandpass", [300, 2200]), at + c + t0 - 0.03, 0.24)
                    im = _cc0("kenney_impactsounds/impactSoft_medium_*.ogg", rng)
                    if im is not None: add(_bq(_pitch(im, -4), "lowpass", 1000)[:int(0.14 * SR)], at + c + t0, 0.20)
                c += 2.2
        elif name in ("grandpa_tune", "grandpa_tune_back"):   # 2026-12-27 Reel 85 Whistle Back: Grandpa's whistled song, an ORIGINAL
            # 6-note phrase (G5 A5 B5 D6 B5 G5) with the high D slightly flat (-35 cents, "the part he always messes up"), breathy, with a
            # little vibrato and pitch scoop into each note. _back = the same tune from the hay BEHIND me: quieter, darker (LP 2.2 kHz),
            # drier, a touch slower and starting late, and it gets the flat note exactly the same (that's the horror).
            notes = [(784.0, 0.26), (880.0, 0.26), (987.8, 0.3), (1174.7 * 2 ** (-35 / 1200), 0.5), (987.8, 0.26), (784.0, 0.6)]
            back = name.endswith("back"); k = 0.35 if back else 0.15; sl = 1.1 if back else 1.0
            for f, d_ in notes:
                f *= 2.0; d_ *= sl                                                                            # whistles sit 1.5-2.4 kHz
                if at + k > at + dur: break
                tt = np.arange(int(d_ * SR)) / SR
                fr = f * (1 + 0.007 * np.sin(2 * np.pi * 5.5 * tt)) * (1 - 0.03 * np.exp(-tt * 25))
                phs = 2 * np.pi * np.cumsum(fr) / SR
                e = np.minimum(1, tt / 0.035) * np.minimum(1, np.maximum(0, d_ - tt) / 0.07)
                sig = np.sin(phs) + 0.12 * _bq(rng.standard_normal(len(tt)), "bandpass", [f * 0.85, f * 1.15])
                if back: sig = _bq(sig, "lowpass", 2200)
                add(sig * e, at + k, 0.07 if back else 0.09); k += d_ + 0.05
        elif name == "breath_back":   # 2026-12-27 Reel 86 Hold Your Breath: slow breathing from the EMPTY seat right behind my head, on
            # noir.NB_BREATH (2.2 s, the window fog swells on each out-breath): inhale = 0.8 s swell of noise band 400-1400 Hz, exhale =
            # 1.1 s longer, lower 180-900 Hz with a faint wet rasp (amplitude-modulated 30 Hz) - close, dry, low-passed at 2.4 kHz so it
            # reads as a mouth, not hiss. Starts at 0.4 s; its out-breaths land where the fog blooms.
            k = 0.4 - 0.6
            while k + 2.2 <= dur + 0.6:
                ti = np.arange(int(0.8 * SR)) / SR; ei = np.sin(np.pi * ti / 0.8) ** 1.5
                if k >= 0: add(_bq(_bq(rng.standard_normal(len(ti)), "bandpass", [400, 1400], 4), "lowpass", 2400) * ei, at + k, 0.05)
                te = np.arange(int(1.1 * SR)) / SR; ee = np.minimum(1, te / 0.12) * np.exp(-np.maximum(0, te - 0.12) / 0.4)
                ras = 1 + 0.35 * np.sin(2 * np.pi * 30 * te)
                if k + 0.6 >= 0: add(_bq(_bq(rng.standard_normal(len(te)), "bandpass", [180, 900], 4), "lowpass", 2400) * ee * ras, at + max(0, k + 0.6), 0.075)
                k += 2.2
        elif name == "oar_stroke":   # 2026-12-27 Reel 87 Twenty Strokes: Dad's rowing on noir.RB_STROKE (1.6 s, shot-local): blade catch at
            # phase 0 (soft low plunge: band 120-600 Hz, 0.12 s), the oarlock creak mid-drive at 0.25 (CC0 creak pitched down, LP 1.6 kHz),
            # the blade leaving the water at 0.5 (wet splash: band 300-1500 Hz + 1.5-2.6 kHz trickle, 0.35 s) - lands on the picture's splash.
            k = 0
            while k * 1.6 < dur:
                t0 = k * 1.6
                tt, e = env(0.14, 0.008, 18)
                add(_bq(rng.standard_normal(len(tt)), "bandpass", [120, 600], 4) * e, at + t0 + 0.02, 0.12)
                cr = _cc0("kenney_rpgaudio/creak*.ogg", rng)
                if cr is not None and t0 + 0.4 < dur: add(_bq(_pitch(cr, -3)[:int(0.3 * SR)], "lowpass", 1600, 4), at + t0 + 0.4, 0.09)
                if t0 + 0.8 < dur:
                    tt, e = env(0.35, 0.01, 9)
                    add(_bq(rng.standard_normal(len(tt)), "bandpass", [300, 1500], 4) * e, at + t0 + 0.8, 0.10)
                    add(_bq(rng.standard_normal(len(tt)), "bandpass", [1500, 2600], 4) * e * np.exp(-tt * 10), at + t0 + 0.85, 0.025)
                k += 1
        elif name == "oar_drips":   # 2026-12-27 Reel 87 Twenty Strokes: water dripping off the lifted blades into the lake, on the
            # picture's drip clock (noir._rb_oars: 3 drips per blade, u = tl*1.3 + k*0.33 (+0.2 right blade), a drop lands when u wraps):
            # only 2 of the 3 drips per blade are voiced (all 6 = ~8 plips/s = rain, measured r1); each drop = a tiny pitched "plip" (sine gliding 900->1700 Hz in 25 ms) + a short 600-1800 Hz ring, quiet, under 3 kHz.
            hits = sorted((n_ - off) / 1.3 for off in [k * 0.33 + s_ for k in (0, 2) for s_ in (0.0, 0.2)] for n_ in range(1, int(dur * 1.3) + 3) if 0 <= (n_ - off) / 1.3 < dur)
            for i, h in enumerate(hits):
                tt = np.arange(int(0.09 * SR)) / SR
                fr = 900 + 800 * np.minimum(1, tt / 0.025); ph_ = 2 * np.pi * np.cumsum(fr) / SR
                e = np.minimum(1, tt / 0.002) * np.exp(-tt * 45)
                add(np.sin(ph_) * e, at + h, 0.045 * rng.uniform(0.6, 1.0))
                tt, e = env(0.12, 0.003, 30)
                add(_bq(rng.standard_normal(len(tt)), "bandpass", [600, 1800], 4) * e, at + h + 0.005, 0.02)
        elif name == "ding":   # 2026-12-26 Reel 81 Thirteen: the elevator's floor chime at shot-local 0.15 s: a soft two-partial sine bell
            # (E6 1319 Hz + octave-fifth overtone, 0.9 s decay) with a quiet CC0 bell impact pitched UP and low-passed for the metal attack.
            # One chime only (not a loop), kept under 3 kHz so it never reads as hiss.
            tt, e = env(1.0, 0.004, 4.5)
            bell = (np.sin(2 * np.pi * 1319 * tt) + 0.25 * np.sin(2 * np.pi * 1976 * tt) * np.exp(-tt * 3)) * e
            add(_bq(bell, "lowpass", 3000), at + 0.15, 0.10)
            im = _cc0("kenney_impactsounds/impactBell_heavy_*.ogg", rng)
            if im is not None: add(_bq(_pitch(im, 7), "lowpass", 2600)[:int(0.4 * SR)], at + 0.15, 0.05)
        elif name == "squeeze2":   # 2026-12-26 Reel 81 Thirteen: a cold hand squeezing mine twice on the picture's clock (noir._el_hands pulses at
            # shot-local 0.35 / 0.75 s): a short CC0 cloth grab (coat cuff, band 300-2000 Hz) + a soft low CC0 impact pitched down (the grip),
            # plus a faint skin creak (band-passed CC0 creak pitched up) on the second one.
            for k, t0 in enumerate((0.35, 0.75)):
                if t0 >= dur: break
                cl = _cc0("kenney_rpgaudio/cloth*.ogg", rng)
                if cl is not None: add(_bq(cl[:int(0.14 * SR)], "bandpass", [300, 2000]), at + t0 - 0.03, 0.24)
                im = _cc0("kenney_impactsounds/impactSoft_medium_*.ogg", rng)
                if im is not None: add(_bq(_pitch(im, -5), "lowpass", 900)[:int(0.14 * SR)], at + t0, 0.22)
                if k == 1:
                    cr = _cc0("kenney_rpgaudio/creak*.ogg", rng)
                    if cr is not None: add(_bq(_pitch(cr, 3)[:int(0.2 * SR)], "bandpass", [600, 2200]), at + t0 + 0.05, 0.06)
        elif name == "shoulder_sq":   # 2026-12-24 Reel 74 Back Row: fingers squeezing a wool coat shoulder twice every 1.2 s on the picture's
            # clock (noir.SL_TAP = 0.30 / 0.62 s, shot-local, the same as noir._pw_arm / _pw_mtap): a short CC0 cloth grab (band 300-2200 Hz,
            # 0.16 s) + a soft low CC0 impact pitched down (the press), kept under the narration.
            c = 0.0
            while c < max(dur - 0.25, 0.3):
                for t0 in (0.30, 0.62):
                    if c + t0 >= dur: break
                    cl = _cc0("kenney_rpgaudio/cloth*.ogg", rng)
                    if cl is not None: add(_bq(cl[:int(0.16 * SR)], "bandpass", [300, 2200]), at + c + t0 - 0.05, 0.30)
                    im = _cc0("kenney_impactsounds/impactSoft_medium_*.ogg", rng)
                    if im is not None: add(_bq(_pitch(im, -3), "lowpass", 1200)[:int(0.14 * SR)], at + c + t0 - 0.01, 0.20)
                c += 1.2
        elif name == "boot_tapt":   # 2026-12-23 Reel 73 Still On?: two fingertip taps on a rubber snow boot every 1.2 s, on the picture's
            # clock (noir.SL_TAP = 0.30 / 0.62 s inside each shot-local 1.2 s cycle): a CC0 soft impact pitched up (+4 st, the hollow rubber toe),
            # low-passed 2.4 kHz, plus a tiny low knock body; kept under the narration.
            c = 0.0
            while c < max(dur - 0.25, 0.3):
                for t0 in (0.30, 0.62):
                    if c + t0 >= dur: break
                    im = _cc0("kenney_impactsounds/impactSoft_medium_*.ogg", rng)
                    if im is not None: add(_bq(_pitch(im, 4), "lowpass", 2400), at + c + t0 - 0.02, 0.40)
                    tt, e = env(0.07, 0.001, 70); add(np.sin(2 * np.pi * 180 * tt) * e, at + c + t0 - 0.02, 0.10)
                c += 1.2
        elif name == "dryer_knock2":   # 2026-12-27 12:29 run, Reel 88 Dryer Six: two knuckle knocks on a dryer's round glass door,
            # repeating on noir.LD_KNOCK (0.20 / 0.46 s in each 1.6 s cycle, the picture's door jolt): a recorded CC0 medium wood impact
            # pitched down 3 st and low-passed 2.4 kHz (knuckle), a 150 Hz hollow steel-drum body that rings ~0.25 s (the drum behind
            # the glass), and a tiny glass rattle (CC0 light glass, LP 3 kHz, -16 dB). One cycle per 1.6 s of the shot.
            c0 = 0.0
            while c0 < max(dur, 0.5):
                for j, k0 in enumerate((0.20, 0.46)):
                    t0 = c0 + k0
                    if t0 >= max(dur, 0.5): break
                    im = _cc0("kenney_impactsounds/impactWood_medium_*.ogg", rng)
                    g = 0.46 if j == 0 else 0.40
                    if im is not None: add(_bq(_pitch(im, -3), "lowpass", 2400), at + t0, g)
                    tt, e = env(0.28, 0.002, 14); add(np.sin(2 * np.pi * 150 * tt) * e + 0.4 * np.sin(2 * np.pi * 233 * tt) * e, at + t0, 0.16)
                    gl = _cc0("kenney_impactsounds/impactGlass_light_*.ogg", rng)
                    if gl is not None: add(_bq(gl[:int(0.15 * SR)], "lowpass", 3000), at + t0 + 0.01, 0.07)
                c0 += 1.6
        elif name == "door_knock22":   # 2026-12-27 09:29 run, Still On? P9 KNOCK: my knuckles on Grandma's wooden front door, two,
            # then two, on noir.SL_KNOCK (0.15 / 0.40 / 0.95 / 1.20 s shot-local): recorded CC0 heavy wood impacts pitched down 2 st (a solid
            # door, not a box), low-passed 3 kHz, a 95 Hz body thump, and a quiet 70 ms porch slap-back (LP 1.8 kHz) so it sounds outdoors.
            for j, t0 in enumerate((0.15, 0.40, 0.95, 1.20)):
                if t0 >= max(dur, 1.3): break
                im = _cc0("kenney_impactsounds/impactWood_heavy_*.ogg", rng)
                g = 0.50 if j % 2 == 0 else 0.42
                if im is not None:
                    k = _bq(_pitch(im, -2), "lowpass", 3000)
                    add(k, at + t0, g); add(_bq(k, "lowpass", 1800), at + t0 + 0.07, g * 0.18)
                tt, e = env(0.12, 0.001, 40); add(np.sin(2 * np.pi * 95 * tt) * e, at + t0, 0.22)
        elif name == "knee_tap2":   # 2026-12-23 Reel 69: two taps on a padded ski-pants knee at noir.CL_TAP (0.02 / 0.34 s): soft
            # recorded CC0 cloth-muffled impacts (impactSoft_medium, pitched up a little, low-passed) + a nylon swish on each
            for j, t0 in enumerate((0.0, 0.32)):
                im = _cc0("kenney_impactsounds/impactSoft_medium_*.ogg", rng)
                if im is not None: add(_bq(_pitch(im, 2), "lowpass", 2600), at + t0, 0.42)
                else:
                    tt, e = env(0.08, 0.001, 60); add(_bq(rng.standard_normal(len(tt)), "lowpass", 900) * e, at + t0, 0.35)
                cl = _cc0("kenney_rpgaudio/cloth*.ogg", rng)
                if cl is not None: add(_bq(cl[:int(0.18 * SR)], "bandpass", [500, 3500]), at + t0 - 0.02, 0.10)
        elif name in ("count_tap1", "count_tap2", "count_tap3", "count_tap4", "count_tapt"):   # 2026-12-23 Reel 72 Head Count: ONE fingertip tap on a forehead per count. The picture
            # (noir.sc_cousinrow) eases count over the shot with film2.V = smoothstep, and the finger lands at count = i + 0.5, so tap i of
            # N lands where smoothstep(k) = (i + 0.5) / N -> k by bisection, time = k * dur. "count_tapt" = held shot: one tap per 1.1 s
            # at 0.3 of the cycle (noir tapt). Sound: a CC0 soft impact pitched +5 st, LP 1.8 kHz (a dull skull tap, no room) + a tiny
            # low knock body; kept under the narration.
            def _inv_ss(y):
                lo, hi = 0.0, 1.0
                for _ in range(30):
                    m = (lo + hi) / 2
                    if m * m * (3 - 2 * m) < y: lo = m
                    else: hi = m
                return (lo + hi) / 2
            if name == "count_tapt":
                times = [k + 0.33 for k in np.arange(0, max(dur, 1.1) - 0.2, 1.1)]
            else:
                ntap = int(name[len("count_tap"):] or 1)          # NOT n: build() uses n for the mix length
                times = [_inv_ss((i + 0.5) / ntap) * dur for i in range(ntap)]
            for t0 in times:
                im = _cc0("kenney_impactsounds/impactSoft_medium_*.ogg", rng)
                if im is not None: add(_bq(_pitch(im, 5), "lowpass", 1800)[:int(0.16 * SR)], at + t0, 0.34)
                tt, e = env(0.07, 0.001, 55); add(_bq(rng.standard_normal(len(tt)), "bandpass", [180, 700]) * e, at + t0, 0.12)
        elif name == "eyelid_tap":   # 2026-12-23 Reel 71: two fingertips tapping closed eyelids, twice per 1.2 s cycle (noir.sc_xmasbed
            # tap dips at 0.25 / 0.55 of the cycle): tiny, close, intimate - a recorded CC0 soft impact pitched UP and low-passed (skin on
            # skin, no room), a breath-small 900 Hz-band puff under each; level kept low so it sits under the narration, not over it
            k = 0.0
            while k < max(dur, 1.2) - 0.2:
                for t0 in (0.30, 0.66):
                    im = _cc0("kenney_impactsounds/impactSoft_medium_*.ogg", rng)
                    if im is not None: add(_bq(_pitch(im, 7), "lowpass", 2200)[:int(0.15 * SR)], at + k + t0, 0.30)
                    tt, e = env(0.06, 0.001, 70); add(_bq(rng.standard_normal(len(tt)), "bandpass", [500, 1500]) * e, at + k + t0, 0.06)
                k += 1.2
        elif name == "snow_wipe":   # 2026-12-23 Reel 68 Skylight: a bare palm wiping packed snow off a skylight pane in circles, heard
            # from INSIDE through the glass: each half-circle = a soft scraping swell (band 300-2200 Hz, glass damps the highs) + a CC0
            # snow-footstep crunch pitched way down and low-passed (the snow giving), and a faint rubbery squeak of skin on cold glass
            # every other stroke. Period ~1.05 s (= noir.sc_skylight hand angle t*3.0 -> half turn ~1.05 s).
            k = 0.0; j = 0
            while k < max(dur, 1.1) - 0.3:
                ts = np.arange(int(0.6 * SR)) / SR
                sw = _bq(_bq(rng.standard_normal(len(ts)), "bandpass", [300, 2200], 4), "lowpass", 2400, 4) * np.sin(np.pi * ts / ts[-1]) ** 1.5
                add(sw, at + k, 0.09)   # 1st spectrogram: 2nd-order band leaked a hiss plume to 12 kHz -> 4th order + LP
                cr = _cc0("kenney_impactsounds/footstep_snow_*.ogg", rng)
                if cr is not None: add(_bq(_pitch(cr, -6), "lowpass", 1800), at + k + 0.12, 0.20)
                if j % 2:
                    ln = 0.18; tt = np.arange(int(ln * SR)) / SR
                    ph = 2 * np.pi * np.cumsum(500 + 300 * tt / ln) / SR
                    sq = _bq(np.sign(np.sin(ph)) * 0.5 + np.sin(2 * ph) * 0.5, "bandpass", [700, 2600]) * np.sin(np.pi * tt / ln)
                    add(sq, at + k + 0.3, 0.05)
                k += 1.05; j += 1
        elif name == "thud_glass":   # a face pressed against a thick pane from outside: a dull low glass thump (CC0 glass impact pitched
            # down + low-passed, so it is felt more than heard) and a short cold creak of the frame
            th = _cc0("kenney_impactsounds/impactGlass_heavy_*.ogg", rng)
            if th is not None: add(_bq(_pitch(th, -7), "lowpass", 2000), at + 0.05, 0.45)
            cr = _cc0("kenney_rpgaudio/creak*.ogg", rng)
            if cr is not None: add(_bq(_pitch(cr, -2)[:int(0.4 * SR)], "bandpass", [300, 2200]), at + 0.15, 0.08)
        elif name == "aid_take":   # 2026-12-17 Reel 51: a hearing aid lifted out of a drinking glass: a tiny plastic tick on the glass
            # wall (CC0 Kenney light glass hit, pitched up, high-passed) then a faint rim ring at 2.9 kHz decaying, at +0.35 s
            gl = _cc0("kenney_impactsounds/impactGlass_light_*.ogg", rng)
            if gl is not None: add(_bq(_pitch(gl, 4), "highpass", 1200), at + 0.35, 0.22)
            tt, e = env(0.5, 0.0005, 6); add(np.sin(2 * np.pi * 2900 * tt) * np.exp(-tt * 9) * e, at + 0.37, 0.025)
        elif name == "knob_rattle2":   # 2026-12-17 Reel 50 Locked Up Tight: a front-door knob tried twice at noir.LU_RATTLE (0.30 / 0.62 s):
            # each try = 4 fast recorded CC0 metal clicks (latch bolt knocking in the strike plate, pitched down = heavier brass knob)
            # over a short low door-in-frame thunk; second try a touch harder. Falls back to band-passed ticks if the pack is missing.
            for j, t0 in enumerate((0.30, 0.62)):
                for k in range(4):
                    mc = _cc0("kenney_rpgaudio/metal*.ogg", rng)
                    at_k = at + t0 + k * 0.045 + rng.uniform(-0.008, 0.008)
                    if mc is not None:
                        add(_bq(_pitch(mc[:int(0.12 * SR)], -3 + rng.uniform(-1, 1)), "bandpass", [400, 6000]), at_k, 0.30 + 0.08 * j)
                    else:
                        tt, e = env(0.04, 0.0005, 90); add(_bq(rng.standard_normal(len(tt)), "bandpass", [1500, 5000]) * e, at_k, 0.2)
                tt, e = env(0.14, 0.002, 30); add(_bq(rng.standard_normal(len(tt)), "lowpass", 260) * e, at + t0 + 0.03, 0.35 + 0.1 * j)
        elif name == "tap_ice":   # two long fingertips tapping the shanty floor at SH_TAP (0.30 / 0.75 s): recorded CC0 plank impact,
            # pitched UP (small, hard fingertip, not a fist), plus a wet tick (it just came out of the water)
            for t0 in (0.30, 0.75):
                th = _cc0("kenney_impactsounds/impactPlank_medium_*.ogg", rng)
                if th is None: break
                th = _pitch(th, 5 + rng.uniform(-0.5, 0.5)); add(_bq(th, "bandpass", [300, 5000]), at + t0, 0.45)
                tt, e = env(0.05, 0.001, 70); add(_bq(rng.standard_normal(len(tt)), "bandpass", [1500, 4000]) * e, at + t0 + 0.012, 0.05)
        elif name == "line_pull":   # the reel's drag giving line: ratchet clicks that speed up from ~9/s to ~30/s over ~1.6 s and
            # then stop dead; each click = a 2-4 kHz band-limited tick (phones play it), a faint low spool hum underneath
            ln = 1.6; tc = 0.0; k = 0
            while tc < ln:
                rate = 9 + 21 * (tc / ln) ** 1.5
                tt, e = env(0.012, 0.0005, 350); add(_bq(rng.standard_normal(len(tt)), "bandpass", [2000, 4200]) * e, at + tc, 0.12)
                tc += 1.0 / rate; k += 1
            tt = np.arange(int(ln * SR)) / SR
            add(np.sin(2 * np.pi * (120 + 120 * tt / ln) * tt) * np.sin(np.pi * tt / ln) ** 2, at, 0.03)
        elif name == "plow_pass":   # a snowplow going by outside, heard through a closed window: diesel rumble built from harmonics
            # of a ~34 Hz firing rate (so phones hear 100-400 Hz, not sub), the steel blade scraping the road (grit band 500-2.5 kHz), and a
            # slow swell/fade over ~4 s like it passes the house. Everything low-passed at 1.8 kHz = through the glass.
            ln = max(3.0, min(dur + 1.0, 4.5)); m = int(ln * SR); tt = np.arange(m) / SR
            f0 = 34 * (1 + 0.04 * np.sin(2 * np.pi * 0.3 * tt)); ph = 2 * np.pi * np.cumsum(f0) / SR
            rum = sum(np.sin(k * ph) / k ** 0.7 for k in range(2, 12)) * (0.75 + 0.25 * np.sin(2 * np.pi * 4.3 * tt))
            rum = np.tanh(_bq(rum, "bandpass", [80, 600]) * 1.5)
            grit = _bq(rng.standard_normal(m) * (0.6 + 0.4 * (rng.random(m) > 0.9)), "bandpass", [500, 2500])
            sw = np.sin(np.pi * tt / ln) ** 2
            add(_bq(rum * 0.8 + grit * 0.35, "lowpass", 1800) * sw, at, 0.30)
        elif name == "hush":    # handled after the mix (gain dip on room + effects), nothing to add here
            pass
        elif name == "riser":
            tt = np.arange(int(max(dur, 1.0) * SR)) / SR
            fr = 80 + 300 * (tt / tt[-1]) ** 2
            add(np.sin(2 * np.pi * np.cumsum(fr) / SR) * (tt / tt[-1]) ** 2, at, 0.25)
        elif name == "siren":
            tt = np.arange(int(dur * SR)) / SR
            fr = np.where((tt * 2).astype(int) % 2 == 0, 760, 960)
            ph = 2 * np.pi * np.cumsum(fr) / SR
            add(np.sin(ph) * np.minimum(1, tt / 0.5) * 0.5 * (1 - tt / dur), at, 0.12)
    amb = _bq(_bq(amb, "highpass", 30), "lowpass", 6500, 4)
    amb += 0.35 * _bq(np.tanh(amb * 6), "bandpass", [150, 600])          # drone harmonics a phone speaker can reproduce
    hush = np.ones(n)
    for at, name, dur in events:
        if name == "hush":
            i0, i1 = int(at * SR), int((at + dur) * SR); r = int(0.06 * SR)
            hush[i0:i1] = 0.12; hush[max(0, i0 - r):i0] = np.linspace(1, 0.12, len(hush[max(0, i0 - r):i0]))
    amb *= hush   # room tone: no hiss on top (moving-average lp leaks highs)
    out = amb + space(out, room=ROOMS.get(rkind, ROOMS["bedroom"]), seed=seed)
    fl = int(0.5 * SR); out[-fl:] *= np.linspace(1, 0, fl)
    out = np.tanh(out * 1.25) * 0.88
    if voice:
        vo = np.zeros(n)
        for at, a in voice:
            i = int(at * SR)
            if 0 <= i < n: m = min(len(a), n - i); vo[i:i + m] += a[:m]
        # duck the music/ambience under the narration, then mix the voice on top
        duck = 1 - 0.55 * np.clip(lp(np.abs(vo), 4000) * 6, 0, 1)
        out = out * duck * 0.8 + vo * 1.05
        out[-fl:] *= np.linspace(1, 0, fl)
        out = out / max(1.0, np.abs(out).max() / 0.97)
    pcm = (out * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.stack([pcm, pcm], 1).tobytes())
