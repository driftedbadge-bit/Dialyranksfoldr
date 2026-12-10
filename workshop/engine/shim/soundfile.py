"""Minimal stand-in for the `soundfile` package (not installable here): read/write 16-bit PCM WAV with numpy."""
import wave, numpy as np
def read(path):
    with wave.open(path) as w:
        sr, ch, n = w.getframerate(), w.getnchannels(), w.getnframes()
        a = np.frombuffer(w.readframes(n), np.int16).astype(np.float64) / 32768
    return (a.reshape(-1, ch) if ch > 1 else a), sr
def write(path, data, sr, subtype=None):
    a = np.asarray(data, dtype=np.float64); ch = 1 if a.ndim == 1 else a.shape[1]
    with wave.open(path, "wb") as w:
        w.setnchannels(ch); w.setsampwidth(2); w.setframerate(int(sr))
        w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())
