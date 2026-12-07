"""Listen by numbers: the measures a take is judged by against its brief and against the pieces it must differ from
(docs/design/music.md "City and town music").

    python3 measure.py <file>...            one JSON line per file: seconds, LUFS, true peak, pulse, key, centroid,
                                            onsets a second, loudness by tenth, and the 12-bin pitch-class profile
    python3 measure.py --near <a> <b>...    the distance of <a>'s profile to each <b> (0 the same, 1 unrelated)

Decoded by ffmpeg to 22.05 kHz mono; needs numpy (the tools' venv). Nothing is written.
"""
from __future__ import annotations

import json
import subprocess
import sys

import numpy as np

SR, HOP, N = 22050, 512, 2048
NAMES = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]
# Krumhansl-Kessler key profiles
MAJOR = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
MINOR = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])


def decode(path: str) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32)


def loudness(path: str) -> tuple[float, float]:
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True)
    tail = r.stderr[r.stderr.rfind("Summary:"):]
    num = lambda key: float(tail.split(key, 1)[1].split()[0].replace("-inf", "-200"))
    return num("I:"), num("Peak:")


def frames(x: np.ndarray) -> np.ndarray:
    n = 1 + (len(x) - N) // HOP
    win, out = np.hanning(N), np.empty((n, N // 2 + 1))
    for a in range(0, n, 1000):  # a thousand frames at a time: the whole index grid of a long piece is over a gigabyte
        idx = np.arange(N)[None, :] + HOP * np.arange(a, min(n, a + 1000))[:, None]
        out[a:a + len(idx)] = np.abs(np.fft.rfft(x[idx] * win, axis=1))
    return out


def measure(path: str) -> dict:
    x = decode(path)
    S = frames(x)
    freqs = np.fft.rfftfreq(N, 1 / SR)
    power = S ** 2
    centroid = float(np.sum(power * freqs, axis=1).sum() / max(power.sum(), 1e-9))
    flux = np.maximum(np.diff(np.log1p(S), axis=0), 0).sum(axis=1)
    flux = flux - np.convolve(flux, np.ones(16) / 16, mode="same")
    thr = flux.std() * 1.5
    onsets = int(np.sum((flux[1:-1] > thr) & (flux[1:-1] > flux[:-2]) & (flux[1:-1] >= flux[2:])))
    # pulse: the autocorrelation of the onset envelope between 50 and 160 BPM
    env = np.maximum(flux, 0)
    ac = np.correlate(env - env.mean(), env - env.mean(), mode="full")[len(env) - 1:]
    fps = SR / HOP
    lags = np.arange(len(ac))
    ok = (lags >= fps * 60 / 160) & (lags <= fps * 60 / 50)
    lag = lags[ok][np.argmax(ac[ok])]
    bpm = 60 * fps / lag
    # pitch-class profile from 55 Hz to 2 kHz
    band = (freqs >= 55) & (freqs <= 2000)
    pc = (np.round(12 * np.log2(freqs[band] / 261.63)) % 12).astype(int)
    prof = np.bincount(pc, weights=power[:, band].sum(axis=0), minlength=12)
    prof = prof / prof.sum()
    best = max(((float(np.corrcoef(np.roll(p, k), prof)[0, 1]), k, m) for m, p in (("major", MAJOR), ("minor", MINOR))
                for k in range(12)), key=lambda t: t[0])
    rms = np.sqrt(np.mean(x[: len(x) // 10 * 10].reshape(10, -1) ** 2, axis=1))
    lufs, peak = loudness(path)
    return {"file": path, "seconds": round(len(x) / SR, 1), "lufs": lufs, "true_peak": peak, "pulse_bpm": round(bpm),
            "key": f"{NAMES[best[1]]} {best[2]}", "key_fit": round(best[0], 2), "centroid_hz": round(centroid),
            "onsets_per_s": round(onsets / (len(x) / SR), 2),
            "loudness_by_tenth_db": [round(float(20 * np.log10(max(v, 1e-9))), 0) for v in rms],
            "profile": [round(float(v), 4) for v in prof]}


def distance(a: dict, b: dict) -> float:
    """1 - the correlation of two pitch-class profiles, best over transpositions, blended with how far their pulse,
    brightness and density lie apart (each as a share of the larger): 0 the same piece, near 1 unrelated."""
    pa, pb = np.array(a["profile"]), np.array(b["profile"])
    tonal = 1 - float(np.corrcoef(pa, pb)[0, 1])
    rel = lambda k: abs(a[k] - b[k]) / max(a[k], b[k], 1e-9)
    return round(0.4 * tonal + 0.2 * rel("pulse_bpm") + 0.2 * rel("centroid_hz") + 0.2 * rel("onsets_per_s"), 3)


if __name__ == "__main__":
    if sys.argv[1:2] == ["--near"]:
        a = measure(sys.argv[2])
        for f in sys.argv[3:]:
            print(f"{distance(a, measure(f)):.3f}  {f}")
    else:
        for f in sys.argv[1:]:
            print(json.dumps(measure(f)))
