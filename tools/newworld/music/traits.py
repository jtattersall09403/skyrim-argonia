"""A piece's traits, for setting one piece of music against another (docs/design/music.md "Hall music"): the
measures of measure.py plus dynamics, register, texture, stereo width and how it starts and ends.

    python3 -m tools.newworld.music.traits <file>...       one JSON line per file
    python3 -m tools.newworld.music.traits --pair <a> <b>  each trait of <b> beside <a>'s, and the change

Traits beyond measure.py:
  lra_lu            loudness range (EBU R128): how far the quiet and loud passages lie apart
  swing_db          loudest tenth less quietest tenth
  crest_db          true peak less integrated loudness
  bands             share of power below 150 Hz, 150-600, 600-2400 and above 2400 Hz (bass, low, middle, high register)
  percussive        share of the power in the percussive part (median-filter split of time against pitch)
  bass_percussive the percussive share of the power below 150 Hz alone (drums against a held bass)
  pulse_strength    how clear the pulse is: the onset autocorrelation's peak over its zero lag (0 none, ~0.3+ a beat)
  quiet_share       share of half-second windows more than 20 dB under the piece's loudest
  side_mid          side over mid power (0 mono, 1 very wide)
  start_db, end_db  the first and last 2 s against the piece's median level (a fade reads as -10 or lower)

Decoded by ffmpeg; needs numpy and scipy (the tools' venv). One file holds about 0.5 GB at its peak.
"""
from __future__ import annotations

import json
import subprocess
import sys

import numpy as np

from tools.newworld.music import measure as m


def _stereo(path: str) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "2", "-ar", str(m.SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2)


def _lra(path: str) -> float:
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True)
    tail = r.stderr[r.stderr.rfind("Summary:"):]
    return float(tail.split("LRA:", 1)[1].split()[0])


def _frames(x: np.ndarray) -> np.ndarray:
    """measure.frames in float32, a thousand frames at a time, so a five-minute piece stays well under a gigabyte."""
    n = 1 + (len(x) - m.N) // m.HOP
    win = np.hanning(m.N).astype(np.float32)
    out = np.empty((n, m.N // 2 + 1), dtype=np.float32)
    for a in range(0, n, 1000):
        idx = np.arange(m.N)[None, :] + m.HOP * np.arange(a, min(n, a + 1000))[:, None]
        out[a:a + len(idx)] = np.abs(np.fft.rfft(x[idx] * win, axis=1))
    return out


def traits(path: str) -> dict:
    from scipy.ndimage import median_filter

    out = m.measure(path)
    st = _stereo(path)
    x = st.mean(axis=1)
    S = _frames(x)
    freqs = np.fft.rfftfreq(m.N, 1 / m.SR)
    P = S ** 2
    total = max(P.sum(), 1e-12)
    edges = [0, 150, 600, 2400, m.SR / 2 + 1]
    out["bands"] = [round(float(P[:, (freqs >= lo) & (freqs < hi)].sum() / total), 3) for lo, hi in zip(edges, edges[1:])]
    harm = median_filter(S, size=(17, 1))
    perc = median_filter(S, size=(1, 17))
    mask = perc ** 2 / np.maximum(perc ** 2 + harm ** 2, 1e-12)
    del harm, perc
    out["percussive"] = round(float((P * mask).sum() / total), 3)
    low = freqs < 150
    out["bass_percussive"] = round(float((P[:, low] * mask[:, low]).sum() / max(P[:, low].sum(), 1e-12)), 3)
    flux = np.maximum(np.diff(np.log1p(S), axis=0), 0).sum(axis=1)
    env = flux - flux.mean()
    ac = np.correlate(env, env, mode="full")[len(env) - 1:]
    fps = m.SR / m.HOP
    lags = np.arange(len(ac))
    ok = (lags >= fps * 60 / 160) & (lags <= fps * 60 / 50)
    out["pulse_strength"] = round(float(ac[ok].max() / max(ac[0], 1e-12)), 3)
    half = m.SR // 2
    w = np.sqrt(np.mean(x[: len(x) // half * half].reshape(-1, half) ** 2, axis=1))
    db = 20 * np.log10(np.maximum(w, 1e-9))
    out["quiet_share"] = round(float(np.mean(db < db.max() - 20)), 3)
    med = float(np.median(db))
    out["start_db"] = round(float(db[:4].mean()) - med, 1)
    out["end_db"] = round(float(db[-4:].mean()) - med, 1)
    tenths = out["loudness_by_tenth_db"]
    out["swing_db"] = round(max(tenths) - min(tenths), 1)
    out["crest_db"] = round(out["true_peak"] - out["lufs"], 1)
    mid, side = (st[:, 0] + st[:, 1]) / 2, (st[:, 0] - st[:, 1]) / 2
    out["side_mid"] = round(float(np.mean(side ** 2) / max(np.mean(mid ** 2), 1e-12)), 3)
    out["lra_lu"] = _lra(path)
    out.pop("profile", None)
    return out


KEYS = ["seconds", "lufs", "lra_lu", "swing_db", "crest_db", "pulse_bpm", "pulse_strength", "key", "centroid_hz",
        "onsets_per_s", "percussive", "bass_percussive", "bands", "quiet_share", "side_mid", "start_db", "end_db"]


def pair(a: dict, b: dict) -> list[str]:
    rows = []
    for k in KEYS:
        va, vb = a[k], b[k]
        if isinstance(va, (int, float)) and isinstance(vb, (int, float)):
            ch = f"{vb - va:+.3g}" + (f" ({(vb - va) / va:+.0%})" if va else "")
        else:
            ch = "same" if va == vb else "differs"
        rows.append(f"{k:15} {va!s:>28} {vb!s:>28}  {ch}")
    return rows


if __name__ == "__main__":
    if sys.argv[1:2] == ["--pair"]:
        print("\n".join(pair(traits(sys.argv[2]), traits(sys.argv[3]))))
    else:
        for f in sys.argv[1:]:
            print(json.dumps(traits(f)), flush=True)
