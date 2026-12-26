"""효과음 합성 (스테레오 44.1kHz, 저음·타격·잔향 겹치기) → game/assets/sfx/<이름>.ogg   python tools/make_sfx.py"""
import os, subprocess, wave
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "game", "assets", "sfx")
SR = 44100
R = np.random.default_rng(3)


def T(d):
    return np.arange(int(d * SR)) / SR


def sweep(d, f0, f1, curve=18.0):                 # 빠르게 f0 → f1
    t = T(d)
    f = f1 + (f0 - f1) * np.exp(-t * curve)
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def band(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    g = 1 / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4)
    return np.fft.irfft(X * g, len(x))


def noise(d, lo, hi, dec):
    n = band(R.uniform(-1, 1, int(d * SR)), lo, hi)
    return n / (np.abs(n).max() + 1e-9) * np.exp(-T(d) * dec)


def thump(d, f0, f1, dec):
    return np.tanh(1.8 * sweep(d, f0, f1, 30)) * np.exp(-T(d) * dec)


def bell(f, d, dec=7.0):
    t = T(d)
    return (np.sin(2 * np.pi * f * t) + 0.45 * np.sin(2 * np.pi * f * 2.01 * t) * np.exp(-t * 6) + 0.2 * np.sin(2 * np.pi * f * 3.98 * t) * np.exp(-t * 14)) * np.exp(-t * dec)


def mix(*parts):                                  # (시작초, 소리, 볼륨)
    n = max(int(a * SR) + len(s) for a, s, v in parts)
    out = np.zeros(n)
    for a, s, v in parts:
        i = int(a * SR); out[i:i + len(s)] += s * v
    return out


def save(name, x, room=0.14, pitch=1.0):
    if pitch != 1.0:
        x = np.interp(np.arange(0, len(x) - 1, pitch), np.arange(len(x)), x)
    x = np.concatenate([x, np.zeros(int(0.16 * SR))])
    x = np.tanh(x * 1.5)
    st = np.stack([x, x], 1)
    for ch, ds in enumerate(((0.023, 0.041, 0.067), (0.029, 0.047, 0.079))):      # 좌우 다른 초기 반사 = 공간감
        for k, d in enumerate(ds):
            i = int(d * SR); st[i:, ch] += band(x, 200, 5000)[:-i] * room * (0.7 ** k) * 2
    fade = int(0.02 * SR); st[-fade:] *= np.linspace(1, 0, fade)[:, None]
    st *= 0.89 / (np.abs(st).max() + 1e-9)
    w = os.path.join(OUT, name + ".wav")
    with wave.open(w, "wb") as f:
        f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((st * 32767).astype("<i2").tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", w, "-c:a", "libvorbis", "-q:a", "4", os.path.join(OUT, name + ".ogg")], check=True)
    os.remove(w)


def whoosh(d, lo, hi):
    t = T(d)
    return noise(d, lo, hi, 0) * np.sin(np.pi * t / d) ** 2


def gun(body_f, crack=1.0, d=0.22):
    return mix((0, noise(0.03, 2500, 12000, 140), 0.8 * crack), (0, thump(d, body_f * 3, body_f, 20), 1.0), (0.004, noise(d, 300, 3500, 24), 0.6))


def boom(d=0.7, f=45):
    return mix((0, noise(0.04, 800, 9000, 90), 0.7), (0, thump(d, 170, f, 6), 1.2), (0.01, noise(d, 60, 900, 7), 0.9), (0.06, noise(d * 0.7, 1500, 6000, 12), 0.15))


def zap(d=0.22):
    t = T(d)
    buzz = np.sign(np.sin(2 * np.pi * np.cumsum(900 * np.exp(-t * 7) + 180 + 260 * np.sin(2 * np.pi * 71 * t)) / SR))
    return mix((0, band(buzz, 300, 7000) * np.exp(-t * 14), 0.6), (0, noise(d, 3000, 14000, 20), 0.7), (0, thump(0.12, 300, 90, 30), 0.5))


def chord(notes, step, d, dec=5.0):
    return mix(*[(i * step, bell(f, d, dec), 0.5) for i, f in enumerate(notes)])


def make():
    os.makedirs(OUT, exist_ok=True)
    base = {
        "shot0": gun(130), "shot1": gun(80, 0.7, 0.3), "shot2": mix((0, bell(1320, 0.14, 30), 0.6), (0, noise(0.06, 3000, 11000, 60), 0.5), (0, thump(0.08, 500, 200, 40), 0.6)),
        "shot3": mix((0, sweep(0.16, 500, 1400, 14) * np.exp(-T(0.16) * 18), 0.6), (0, noise(0.1, 1500, 8000, 35), 0.4)),
        "shot4": mix((0, whoosh(0.14, 700, 6000), 0.9), (0.02, thump(0.1, 300, 110, 30), 0.5)), "shot5": gun(55, 0.9, 0.36),
        # 캐릭터별 평타
        "h_ranger": mix((0, gun(75, 1.2, 0.3), 1), (0.09, noise(0.02, 2000, 7000, 90), 0.25), (0.14, noise(0.02, 1500, 5000, 90), 0.2)),
        "h_tank": mix((0, whoosh(0.13, 150, 1800), 0.8), (0.07, thump(0.24, 220, 55, 16), 1.1), (0.07, noise(0.08, 400, 3000, 50), 0.5)),
        "h_assassin": mix((0, whoosh(0.09, 2500, 13000), 1.0), (0.035, bell(2700, 0.14, 28), 0.25), (0.07, whoosh(0.08, 3000, 14000), 0.7)),
        "h_medic": mix((0, sweep(0.12, 300, 1100, 20) * np.exp(-T(0.12) * 24), 0.8), (0.03, bell(1568, 0.18, 18), 0.3), (0, noise(0.05, 4000, 12000, 70), 0.3)),
        "h_grenadier": mix((0, thump(0.2, 420, 90, 18), 1.0), (0, noise(0.05, 500, 2500, 60), 0.5), (0.05, whoosh(0.18, 800, 4000), 0.3)),
        "h_guardian": mix((0, thump(0.2, 260, 70, 18), 0.9), (0.005, bell(523, 0.34, 11), 0.45), (0.005, noise(0.05, 1500, 8000, 70), 0.5)),
        "h_artillery": mix((0, boom(0.45, 40), 1), (0.03, whoosh(0.2, 600, 3000), 0.3)),
        "h_vanguard": mix((0, whoosh(0.14, 500, 5000), 0.9), (0.08, thump(0.14, 260, 80, 24), 0.9), (0.08, bell(880, 0.12, 30), 0.3)),
        "h_trapper": mix((0, noise(0.015, 2000, 9000, 120), 0.8), (0.03, bell(392, 0.14, 24), 0.5), (0.03, thump(0.14, 320, 100, 26), 0.8), (0.07, noise(0.015, 2500, 9000, 120), 0.5)),
        "h_storm": zap(),
        "hit": mix((0, thump(0.11, 380, 110, 36), 1.0), (0, noise(0.06, 900, 6000, 70), 0.7)),
        "hit_h": mix((0, thump(0.22, 260, 60, 18), 1.2), (0, noise(0.1, 700, 5000, 40), 0.8), (0.02, noise(0.12, 100, 900, 24), 0.5)),
        "crit": mix((0, thump(0.14, 400, 90, 26), 0.9), (0, noise(0.05, 2000, 11000, 80), 0.6), (0.01, bell(1976, 0.3, 11), 0.45)),
        "ko": mix((0, boom(0.6, 38), 0.9), (0, sweep(0.5, 900, 120, 6) * np.exp(-T(0.5) * 6), 0.35), (0.12, chord([784, 587, 392], 0.07, 0.3, 9), 0.5)),
        "skq": mix((0, whoosh(0.3, 500, 8000), 0.7), (0, sweep(0.3, 220, 900, 8) * np.exp(-T(0.3) * 8), 0.5), (0.14, thump(0.2, 300, 70, 16), 0.7), (0.14, bell(1175, 0.35, 9), 0.3)),
        "ske": mix((0, whoosh(0.34, 250, 5000), 0.7), (0, sweep(0.34, 600, 180, 5) * np.exp(-T(0.34) * 7), 0.5), (0.1, chord([440, 659, 988], 0.04, 0.4, 7), 0.5)),
        "dash": mix((0, whoosh(0.24, 600, 9000), 1.0), (0, thump(0.1, 250, 80, 30), 0.4)),
        "hyper": mix((0, chord([523, 659, 784, 1047, 1319], 0.07, 0.6, 5), 0.8), (0, whoosh(0.45, 400, 9000), 0.5), (0.32, boom(0.5, 55), 0.6)),
        "heal": chord([659, 880, 1319], 0.06, 0.5, 7),
        "boom": boom(0.8, 36),
        "click": mix((0, bell(1175, 0.08, 55), 0.7), (0, noise(0.02, 3000, 9000, 200), 0.4)),
        "go": chord([784, 1175, 1568], 0.08, 0.6, 5),
        "win": chord([523, 659, 784, 1047, 784, 1047, 1319], 0.11, 0.9, 3.5),
        "lose": chord([392, 330, 262, 196], 0.17, 0.8, 4),
        "round": chord([659, 880, 1319], 0.12, 0.6, 5),
        "pick": chord([1047, 1568], 0.05, 0.3, 14),
        "spawn": mix((0, sweep(0.3, 200, 900, 7) * np.exp(-T(0.3) * 9), 0.6), (0.08, bell(1319, 0.35, 9), 0.4)),
        "step": mix((0, noise(0.07, 150, 1400, 60), 0.8), (0, thump(0.06, 160, 70, 60), 0.5)),
    }
    for n, x in base.items():
        if n.startswith(("shot", "h_", "hit", "step")):              # 반복돼도 안 질리게 음높이 3가지
            for v, p in enumerate((0.94, 1.0, 1.07)):
                save("%s_%d" % (n, v), x, 0.1, p)
        else:
            save(n + "_1", x, 0.2)


make()
