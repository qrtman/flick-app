"""Measure pitch and tone of the meme voice vs the narrator, print the settings that match them.

Usage:  <python with numpy> match_voice.py <meme.wav> <huss_pitch> <vo1.mp3> [vo2.mp3 ...]
Prints the narrator pitch factor and a firequalizer gain_entry string.
"""
import subprocess
import sys

import numpy as np

SR = 44100
BANDS = [125 * 2 ** (i / 3) for i in range(0, 20)]  # 125 Hz .. ~10 kHz, 1/3 octave


def load(path, chain=""):
    af = ["-af", chain] if chain else []
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", path, *af, "-ac", "1",
                                   "-ar", str(SR), "-f", "f32le", "-"])
    return np.frombuffer(raw, dtype=np.float32)


def pitched(p):
    return f"aresample={SR},asetrate={int(SR * p)},aresample={SR},atempo={1 / p:.4f}"


def frames(x, n=2048, hop=512):
    idx = np.arange(0, len(x) - n, hop)
    return np.stack([x[i:i + n] for i in idx]) * np.hanning(n)


def voiced(fr):
    rms = np.sqrt((fr ** 2).mean(1))
    return fr[rms > rms.max() * 0.15]


def f0(fr):
    out = []
    for w in fr:
        ac = np.fft.irfft(np.abs(np.fft.rfft(w, 4096)) ** 2)[:1024]
        lo, hi = SR // 500, SR // 70  # 70-500 Hz
        k = lo + np.argmax(ac[lo:hi])
        if ac[k] > 0.35 * ac[0]:
            out.append(SR / k)
    return float(np.median(out)) if out else float("nan")


def band_db(fr):
    spec = (np.abs(np.fft.rfft(fr, axis=1)) ** 2).mean(0)
    freqs = np.fft.rfftfreq(fr.shape[1], 1 / SR)
    db = []
    for c in BANDS:
        m = (freqs >= c / 2 ** (1 / 6)) & (freqs < c * 2 ** (1 / 6))
        db.append(10 * np.log10(spec[m].mean() + 1e-12))
    db = np.array(db)
    return db - db.mean()


def main():
    meme, huss_pitch, vos = sys.argv[1], float(sys.argv[2]), sys.argv[3:]
    target = voiced(frames(load(meme, pitched(huss_pitch))))
    vo_raw = voiced(frames(np.concatenate([load(v) for v in vos])))
    f_t, f_v = f0(target), f0(vo_raw)
    p = f_t / f_v
    vo = voiced(frames(np.concatenate([load(v, pitched(p)) for v in vos])))
    diff = np.clip(band_db(target) - band_db(vo), -12, 12)
    diff = np.convolve(np.pad(diff, 1, mode="edge"), [0.25, 0.5, 0.25], "valid")  # smooth
    print(f"meme voice F0 (as heard) {f_t:.0f} Hz | narrator F0 {f_v:.0f} Hz | VO_PITCH = {p:.2f}")
    print("EQ = \"" + ";".join(f"entry({c:.0f},{g:.1f})" for c, g in zip(BANDS, diff)) + "\"")


if __name__ == "__main__":
    main()
