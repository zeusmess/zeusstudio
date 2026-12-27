"""Split one take per character into the numbered VO files of an episode.
Each take holds several lines separated by long pauses; we cut on the N-1 longest
silences, trim, add a short fade, and write page5/assets/vo/ep01/NN.wav.
Usage: python3 split_vo.py <take.mp3> <first_id> [<id> ...]
"""
import subprocess
import sys
import numpy as np
from pathlib import Path

SR = 44100
OUT = Path(__file__).resolve().parents[1] / "assets/vo/ep01"


def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)


def silences(x, thresh=0.02, min_len=0.25):
    win = int(0.02 * SR)
    env = np.sqrt(np.convolve(x ** 2, np.ones(win) / win, mode="same"))
    quiet = env < thresh
    out, start = [], None
    for i, q in enumerate(quiet[::win]):
        t = i * win
        if q and start is None:
            start = t
        elif not q and start is not None:
            if t - start > min_len * SR:
                out.append((start, t))
            start = None
    return env, out


def trim(seg, env_thresh=0.015):
    a = np.abs(seg)
    idx = np.where(a > env_thresh)[0]
    if len(idx) == 0:
        return seg
    s, e = max(0, idx[0] - int(0.05 * SR)), min(len(seg), idx[-1] + int(0.12 * SR))
    seg = seg[s:e].copy()
    f = int(0.02 * SR)
    seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
    return seg


def write(path, x):
    import wave
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())


def split(take, ids):
    x = load(take)
    _, sil = silences(x)
    inner = [s for s in sil if s[0] > 0.3 * SR and s[1] < len(x) - 0.3 * SR]
    cuts = sorted(sorted(inner, key=lambda s: s[1] - s[0], reverse=True)[: len(ids) - 1])
    bounds = [0] + [int((a + b) / 2) for a, b in cuts] + [len(x)]
    for i, fid in enumerate(ids):
        seg = trim(x[bounds[i]:bounds[i + 1]])
        write(OUT / f"{fid}.wav", seg)
        print(f"{fid}: {len(seg) / SR:.2f}s")


if __name__ == "__main__":
    split(sys.argv[1], sys.argv[2:])
