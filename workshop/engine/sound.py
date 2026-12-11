import wave
import numpy as np

SR = 44100

def lp(x, n):
    if n <= 1: return x
    return np.convolve(x, np.ones(n) / n, "same")

def env(d, a=0.005, r=8):
    tt = np.arange(int(d * SR)) / SR
    return tt, np.minimum(1, tt / max(a, 1e-4)) * np.exp(-tt * r)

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
    noise = rng.standard_normal(n)
    if kind == "forest":
        out += lp(noise, 60) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.11 * t)) * 0.6 * 0.18
        for i in range(int(total * 2)):
            at = rng.uniform(0, total); tt, e = env(0.08, 0.01, 30)
            add(np.sin(2 * np.pi * 4200 * tt) * (np.sin(2 * np.pi * 40 * tt) > 0) * e, at, 0.02)
    elif kind == "street":
        out += lp(noise, 120) * 0.25 * 0.3
    elif kind == "car":
        out += lp(noise, 200) * 0.6 * 0.5
    elif kind == "fire":
        out += lp(noise, 40) * 0.12
        for i in range(int(total * 14)):
            at = rng.uniform(0, total); tt, e = env(0.02, 0.0005, 200)
            add(rng.standard_normal(len(tt)) * e, at, rng.uniform(0.05, 0.2))
    elif kind == "bedroom":
        out += lp(noise, 300) * 0.15
    elif kind == "wind":   # polar wind: low rumble + gusting hiss that swells and falls
        gust = 0.55 + 0.45 * np.sin(2 * np.pi * 0.07 * t + np.sin(2 * np.pi * 0.023 * t) * 2)
        out += (lp(noise, 120) * 0.5 + lp(rng.standard_normal(n), 12) * 0.25) * gust * 0.22
    elif kind == "room":   # a bedroom with a gaming PC on: low fan hum, faint coil whine, soft air
        hum = np.sin(2 * np.pi * 60 * t) * 0.5 + np.sin(2 * np.pi * 120 * t) * 0.25
        out += (lp(noise, 90) * 0.25 + hum * 0.04 + np.sin(2 * np.pi * 7400 * t) * 0.004) * 0.3
    elif kind == "night":  # open field on a cold clear night: a faint breath of air, far-off highway hush, very low
        sway = 0.6 + 0.4 * np.sin(2 * np.pi * 0.05 * t)
        out += (lp(noise, 60) * 0.35 + lp(rng.standard_normal(n), 400) * 0.06) * sway * 0.18
    # ---- events
    for at, name, dur in events:
        if name == "boom":
            tt, e = env(1.2, 0.002, 3.5)
            add(np.sin(2 * np.pi * (35 + 90 * np.exp(-tt * 18)) * tt) * e, at, 1.0)
        elif name == "sting":
            tt, e = env(2.0, 0.003, 2.2)
            cl = sum(np.sin(2 * np.pi * f * tt + 0.3 * np.sin(2 * np.pi * 6 * tt)) for f in (233.1, 246.9, 261.6, 349.2, 370.0)) / 5
            add(cl * e, at, 0.55)
            add(np.sin(2 * np.pi * (40 + 70 * np.exp(-tt * 15)) * tt) * e, at, 0.9)
            tt2, e2 = env(0.4, 0.001, 10)
            add(np.diff(rng.standard_normal(len(tt2)), prepend=0) * e2, at, 0.25)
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
            tt, e = env(1.5, 0.05, 2.0)
            add(lp(rng.standard_normal(len(tt)), 5) * e * 2.5, at, 0.6)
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
                add((lp(rng.standard_normal(len(tt)), 2) + 0.5 * np.sin(2 * np.pi * 2400 * tt)) * e, at + off, 0.18)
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
        elif name == "keys":    # typing on a mechanical keyboard: ~20 uneven key clicks with a heavier space bar, then the enter key
            at2 = at
            for j in range(20):
                tt, e = env(0.035, 0.0004, 140); g = 0.10 + 0.05 * rng.random()
                add((np.diff(rng.standard_normal(len(tt)), prepend=0) * 0.6 + np.sin(2 * np.pi * rng.uniform(1800, 2600) * tt) * 0.4) * e, at2, g)
                at2 += rng.uniform(0.045, 0.09) + (0.08 if j % 6 == 5 else 0)
            tt, e = env(0.08, 0.0005, 60); add((np.diff(rng.standard_normal(len(tt)), prepend=0) + np.sin(2 * np.pi * 700 * tt)) * e, at2 + 0.12, 0.2)
        elif name == "riser":
            tt = np.arange(int(max(dur, 1.0) * SR)) / SR
            fr = 80 + 300 * (tt / tt[-1]) ** 2
            add(np.sin(2 * np.pi * np.cumsum(fr) / SR) * (tt / tt[-1]) ** 2, at, 0.25)
        elif name == "siren":
            tt = np.arange(int(dur * SR)) / SR
            fr = np.where((tt * 2).astype(int) % 2 == 0, 760, 960)
            ph = 2 * np.pi * np.cumsum(fr) / SR
            add(np.sin(ph) * np.minimum(1, tt / 0.5) * 0.5 * (1 - tt / dur), at, 0.12)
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
