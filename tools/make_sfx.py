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


# 종류별 목표 음량(dB, 가장 큰 60ms 구간 기준). 자주 나는 소리일수록 작게
LEVEL = {"step": -29, "click": -23, "pick": -22, "shot": -19, "h": -19, "hit": -19, "hit_h": -17, "crit": -17, "dash": -20, "spawn": -20,
         "skq": -17, "ske": -17, "heal": -19, "boom": -16, "ko": -15, "hyper": -15, "win": -15, "lose": -16, "round": -17, "go": -17, "tier": -15, "pin": -20, "vs": -14, "tick": -22, "dodge": -22, "charge": -21, "kick": -16, "goal": -14, "cheer": -18, "heart": -17, "whistle": -20, "step_ok": -18}


def loud(x, n=int(0.06 * SR)):
    p = np.convolve((x ** 2).mean(1), np.ones(n) / n, "same")
    return np.sqrt(p.max())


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
    base_ = name.rsplit("_", 1)[0]
    key = "tier" if base_.startswith("tier") else "pin" if base_.startswith("pin") else "h" if base_.startswith("h_") else ("shot" if base_.startswith("shot") else base_)
    st *= 10 ** ((LEVEL[key] + 4) / 20.0) / (loud(st) + 1e-9)
    pk = np.abs(st).max()
    if pk > 0.95:                                        # 뾰족한 부분만 부드럽게 눌러 음량을 맞춤
        k = 0.6
        a = np.abs(st)
        st = np.where(a > k, np.sign(st) * (k + (0.95 - k) * np.tanh((a - k) / (0.95 - k))), st)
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
        "h_assassin": mix((0, whoosh(0.09, 2500, 13000), 1.0), (0.035, bell(2637, 0.14, 28), 0.25), (0.07, whoosh(0.08, 3000, 14000), 0.7)),
        "h_medic": mix((0, sweep(0.12, 300, 1100, 20) * np.exp(-T(0.12) * 24), 0.8), (0.03, bell(1568, 0.18, 18), 0.3), (0, noise(0.05, 4000, 12000, 70), 0.3)),
        "h_grenadier": mix((0, thump(0.2, 420, 90, 18), 1.0), (0, noise(0.05, 500, 2500, 60), 0.5), (0.05, whoosh(0.18, 800, 4000), 0.3)),
        "h_guardian": mix((0, thump(0.2, 260, 70, 18), 0.9), (0.005, bell(523, 0.34, 11), 0.45), (0.005, noise(0.05, 1500, 8000, 70), 0.5)),
        "h_artillery": mix((0, boom(0.45, 40), 1), (0.03, whoosh(0.2, 600, 3000), 0.3)),
        "h_vanguard": mix((0, whoosh(0.14, 500, 5000), 0.9), (0.08, thump(0.14, 260, 80, 24), 0.9), (0.08, bell(880, 0.12, 30), 0.3)),
        "h_trapper": mix((0, noise(0.015, 2000, 9000, 120), 0.8), (0.03, bell(392, 0.14, 24), 0.5), (0.03, thump(0.14, 320, 100, 26), 0.8), (0.07, noise(0.015, 2500, 9000, 120), 0.5)),
        "h_storm": zap(),
        "h_scout": mix((0, gun(165, 0.8, 0.14), 1), (0.06, gun(185, 0.6, 0.12), 0.6)),
        "h_bruiser": mix((0, whoosh(0.1, 200, 2500), 0.7), (0.05, thump(0.16, 300, 75, 22), 1.0), (0.05, noise(0.05, 700, 5000, 70), 0.7)),
        "h_toxic": mix((0, sweep(0.14, 250, 600, 8) * np.exp(-T(0.14) * 20), 0.7), (0.03, noise(0.2, 500, 3000, 18), 0.35), (0.08, sweep(0.07, 400, 900, 20) * np.exp(-T(0.07) * 40), 0.4)),
        "h_frost": mix((0, whoosh(0.1, 3000, 12000), 0.5), (0.01, bell(2093, 0.22, 16), 0.5), (0.04, bell(2637, 0.18, 20), 0.3)),
        "h_warden": mix((0, thump(0.24, 240, 52, 15), 1.0), (0.005, bell(196, 0.3, 12), 0.6), (0, noise(0.04, 1200, 7000, 90), 0.5)),
        "h_ember": mix((0, noise(0.24, 200, 2600, 11), 0.9), (0, thump(0.14, 200, 70, 24), 0.5), (0.02, whoosh(0.18, 1500, 7000), 0.3)),
        "h_zeropang": mix((0, whoosh(0.1, 1500, 11000), 0.8), (0.02, sweep(0.14, 1760, 440, 16) * np.exp(-T(0.14) * 22), 0.45)),
        "h_voltrix": mix((0, zap(0.14), 0.6), (0, sweep(0.14, 440, 1760, 14) * np.exp(-T(0.14) * 20), 0.5)),
        "h_mocobomb": mix((0, sweep(0.16, 220, 660, 10) * np.exp(-T(0.16) * 16), 0.8), (0.02, thump(0.14, 260, 90, 26), 0.6)),
        "h_crashno": mix((0, whoosh(0.16, 100, 1500), 0.8), (0.1, thump(0.3, 180, 40, 12), 1.2), (0.1, noise(0.16, 200, 2500, 22), 0.7)),
        "h_reaper": mix((0, whoosh(0.16, 300, 6000), 0.9), (0.07, bell(220, 0.3, 12), 0.5), (0.07, thump(0.14, 240, 70, 24), 0.6)),
        "h_yokai": mix((0, whoosh(0.14, 1200, 9000), 0.7), (0.01, sweep(0.14, 660, 1320, 14) * np.exp(-T(0.14) * 24), 0.4)),
        "h_trickster": mix((0, noise(0.02, 3000, 11000, 110), 0.7), (0.04, noise(0.02, 2500, 9000, 110), 0.5), (0.02, bell(1319, 0.16, 22), 0.3)),
        "h_alea": mix((0, bell(2093, 0.12, 30), 0.4), (0.05, bell(2637, 0.16, 24), 0.4), (0, noise(0.03, 2000, 9000, 90), 0.5)),
        "h_akani": mix((0, whoosh(0.14, 150, 2000), 0.8), (0.08, thump(0.26, 200, 48, 14), 1.2), (0.08, noise(0.1, 300, 2500, 35), 0.5)),
        "h_aoni": mix((0, whoosh(0.09, 400, 4000), 0.7), (0.04, thump(0.15, 340, 90, 24), 1.0), (0.04, bell(1047, 0.14, 26), 0.25)),
        "h_shironi": mix((0, whoosh(0.13, 2500, 12000), 0.6), (0.02, bell(1760, 0.22, 16), 0.4), (0.05, bell(2093, 0.18, 20), 0.3)),
        "h_midorini": mix((0, sweep(0.16, 200, 520, 8) * np.exp(-T(0.16) * 18), 0.8), (0.04, noise(0.18, 300, 2200, 18), 0.35)),
        "h_soul_master": mix((0, sweep(0.22, 880, 330, 8) * np.exp(-T(0.22) * 14), 0.5), (0.01, bell(440, 0.3, 11), 0.45), (0, whoosh(0.12, 800, 5000), 0.3)),
        "h_magma": mix((0, boom(0.34, 45), 0.9), (0.02, noise(0.2, 150, 2000, 14), 0.6)),
        "hit": mix((0, thump(0.11, 380, 110, 36), 1.0), (0, noise(0.06, 900, 6000, 70), 0.7)),
        "hit_h": mix((0, thump(0.22, 260, 60, 18), 1.2), (0, noise(0.1, 700, 5000, 40), 0.8), (0.02, noise(0.12, 100, 900, 24), 0.5)),
        "crit": mix((0, thump(0.14, 400, 90, 26), 0.9), (0, noise(0.05, 2000, 11000, 80), 0.6), (0.01, bell(1760, 0.3, 11), 0.45)),
        "ko": mix((0, boom(0.6, 38), 0.9), (0, sweep(0.5, 900, 120, 6) * np.exp(-T(0.5) * 6), 0.35), (0.12, chord([784, 587, 392], 0.07, 0.3, 9), 0.5)),
        "skq": mix((0, whoosh(0.3, 500, 8000), 0.7), (0, sweep(0.3, 220, 900, 8) * np.exp(-T(0.3) * 8), 0.5), (0.14, thump(0.2, 300, 70, 16), 0.7), (0.14, bell(1175, 0.35, 9), 0.3)),
        "ske": mix((0, whoosh(0.34, 250, 5000), 0.7), (0, sweep(0.34, 600, 180, 5) * np.exp(-T(0.34) * 7), 0.5), (0.1, chord([440, 659, 880], 0.04, 0.4, 7), 0.5)),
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



def voice(f0, d, vowel=(700, 1200, 2600), vib=5.5, att=0.02, rel=0.08, glide=1.0):
    """합창/목소리 느낌: 톱니파를 모음 공명으로 거름"""
    t = T(d)
    f = f0 * glide ** (t / d) * (1 + 0.008 * np.sin(2 * np.pi * vib * t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = sum(np.sin(ph * k) / k for k in range(1, 18))
    y = sum(band(x, v * 0.82, v * 1.2) * g for v, g in zip(vowel, (1.0, 0.7, 0.35)))
    e = np.minimum(1, t / att) * np.minimum(1, (d - t) / rel)
    return y / (np.abs(y).max() + 1e-9) * e


def choir(notes, d, att=0.12):
    return mix(*[(0, voice(f * k, d, (600, 1000, 2500), 5 + i * 0.3, att, d * 0.5), 0.25) for i, f in enumerate(notes) for k in (0.997, 1.004)])


def brass(notes, d, att=0.03):
    t = T(d); out = np.zeros(len(t))
    for f in notes:
        ph = 2 * np.pi * f * t
        e = np.minimum(1, t / att) * np.exp(-t * 2.2)
        out += np.tanh(sum(np.sin(ph * k) / k ** (1.0 + 0.6 * np.exp(-t * 8)) for k in range(1, 9)) * 0.8) * e
    return out / max(1, len(notes))


def metal(f, d, dec=6.0):
    t = T(d)
    return sum(np.sin(2 * np.pi * f * r * t + r) * np.exp(-t * dec * (0.6 + 0.35 * i)) / (1 + i * 0.5) for i, r in enumerate((1, 1.47, 2.09, 2.56, 3.39, 4.21))) * 0.5


def swell(d, lo, hi):                                # 거꾸로 부풀어 오르는 바람
    return noise(d, lo, hi, 0) * (T(d) / d) ** 2.5


def tiers():
    """티어카드 등장음 12개: 아래 티어는 짧고 투박하게, 위로 갈수록 길고 웅장하게"""
    dr = lambda at, v=1.0: (at, thump(0.5, 150, 42, 8), v)
    return [
        mix((0, thump(0.2, 260, 80, 18), 1), (0.01, metal(196, 0.5, 11), 0.5), (0, noise(0.05, 500, 3000, 60), 0.5)),
        mix((0, whoosh(0.16, 2000, 11000), 0.6), (0.09, metal(523, 0.7, 7), 0.55), (0.09, thump(0.14, 260, 90, 24), 0.7)),
        mix((0, thump(0.18, 280, 80, 18), 0.8), (0.02, chord([784, 988, 1175], 0.06, 0.6, 6), 0.8), (0.05, noise(0.2, 5000, 14000, 18), 0.2)),
        mix((0, whoosh(0.2, 1500, 9000), 0.5), (0.1, chord([880, 1319, 1760, 2217], 0.05, 0.7, 5), 0.8), (0.1, thump(0.24, 240, 65, 14), 0.8)),
        mix((0, noise(0.06, 5000, 15000, 60), 0.7), (0.04, chord([1175, 1480, 1760, 2349, 2960], 0.045, 0.8, 5), 0.7), (0.04, thump(0.3, 220, 55, 12), 0.9), (0.2, noise(0.4, 6000, 15000, 9), 0.18)),
        mix((0, swell(0.28, 200, 3000), 0.6), (0.27, metal(98, 1.1, 3), 0.7), (0.27, choir([196, 233, 294], 0.95), 0.5), dr(0.27)),
        mix(dr(0), dr(0.14, 0.8), dr(0.28, 1.2), (0.28, brass([147, 220, 294], 0.9), 0.7), (0.28, noise(0.3, 300, 4000, 12), 0.4)),
        mix((0, swell(0.3, 150, 2500), 0.7), (0.28, boom(0.8, 40), 1.0), (0.3, brass([165, 247, 330, 415], 0.9), 0.65), (0.3, noise(0.6, 400, 5000, 6), 0.25)),
        mix((0, swell(0.34, 300, 6000), 0.6), dr(0.32, 1.2), (0.32, brass([175, 262, 349, 440], 1.1), 0.6), (0.32, choir([349, 440, 523], 1.2), 0.45), (0.45, chord([1397, 1760, 2093], 0.08, 0.7, 4), 0.25)),
        mix((0, swell(0.4, 800, 9000), 0.5), (0.36, choir([294, 370, 440, 587], 1.4), 0.6), (0.36, metal(147, 1.4, 2.4), 0.45), dr(0.36, 1.2), (0.4, chord([1175, 1480, 1760, 2349], 0.09, 0.9, 3.5), 0.35)),
        mix((0, sweep(0.5, 60, 300, -3) * T(0.5) * 2, 0.5), (0, swell(0.5, 200, 10000), 0.6), (0.48, thump(1.2, 130, 28, 3), 1.4), (0.48, choir([220, 330, 440, 554], 1.6), 0.6), (0.52, chord([1760, 2217, 2637, 3520], 0.1, 1.0, 3), 0.3), (0.48, noise(0.5, 200, 3000, 8), 0.4)),
        mix(dr(0), dr(0.16, 0.9), (0, swell(0.42, 200, 9000), 0.6), dr(0.42, 1.5), (0.42, brass([262, 330, 392, 523], 0.45), 0.6), (0.66, brass([294, 370, 440, 587], 0.4), 0.6), (0.9, brass([330, 415, 494, 659], 1.4), 0.75),
            (0.9, choir([330, 494, 659, 831], 1.5), 0.5), dr(0.9, 1.5), (0.9, chord([1319, 1661, 1976, 2637, 3322], 0.07, 1.1, 3), 0.4), (0.9, noise(0.9, 5000, 15000, 5), 0.18)),
    ]


AH, OH, EE, UU = (750, 1200, 2600), (450, 850, 2500), (300, 2300, 3000), (330, 750, 2300)


def pins():
    """핀 23개 (netplay.PINS 순서)"""
    ha = lambda f, d=0.09: voice(f, d, AH, 5, 0.01, 0.05)
    return [
        chord([784, 1175], 0.07, 0.35, 11),                                                                    # 따봉
        chord([392, 294], 0.1, 0.35, 11),                                                                      # 역따봉
        mix((0, thump(0.16, 140, 60, 20), 1), (0.17, thump(0.2, 130, 55, 18), 0.9), (0.02, bell(1319, 0.4, 8), 0.25)),   # 하트
        mix(*[(i * 0.11, ha(420 - i * 18), 0.8) for i in range(4)]),                                           # ㅋㅋ
        mix((0, voice(520, 0.34, UU, 7, 0.03, 0.1, 0.7), 0.9), (0.36, voice(470, 0.42, UU, 7, 0.03, 0.2, 0.62), 0.9)),    # ㅠㅠ
        mix((0, voice(140, 0.4, OH, 24, 0.02, 0.1, 1.25), 1.0), (0, noise(0.3, 200, 1500, 9), 0.4)),           # 빡침
        mix((0, bell(784, 0.18, 12), 0.6), (0.16, chord([784, 988, 1175], 0.0, 0.6, 5), 0.5)),                 # GG
        chord([880, 1109, 1319], 0.05, 0.35, 9),                                                               # 활짝
        mix((0, sweep(0.09, 900, 2100, 14) * np.exp(-T(0.09) * 16), 0.7), (0.1, bell(2349, 0.25, 14), 0.4)),   # 윙크
        mix(*[(i * 0.13, sweep(0.14, 900 - i * 130, 620 - i * 130, 12) * np.exp(-T(0.14) * 10), 0.7) for i in range(4)]),   # 멘붕
        mix((0, thump(0.1, 220, 110, 30), 0.8), (0.1, bell(587, 0.25, 12), 0.5), (0.2, bell(880, 0.35, 9), 0.5)),   # 쿨
        mix((0, voice(150, 0.5, OH, 14, 0.2, 0.15, 0.85), 0.8), (0.55, voice(260, 0.35, UU, 5, 0.1, 0.2, 0.7), 0.5)),   # 졸림
        chord([659, 831, 988, 1319], 0.08, 0.6, 5),                                                            # 사랑
        voice(330, 0.32, OH, 5, 0.02, 0.1, 1.9),                                                               # 놀람
        mix((0, voice(110, 0.5, AH, 30, 0.02, 0.15, 1.3), 1.0), (0.04, thump(0.3, 150, 50, 10), 0.8)),         # 분노
        mix((0, sweep(0.12, 1500, 700, 12) * np.exp(-T(0.12) * 18), 0.7), (0.17, sweep(0.12, 1300, 600, 12) * np.exp(-T(0.12) * 18), 0.6), (0.36, voice(440, 0.3, UU, 7, 0.03, 0.15, 0.7), 0.5)),   # 눈물
        mix((0, voice(260, 0.13, AH, 5, 0.01, 0.05), 0.8), (0.16, voice(330, 0.3, AH, 6, 0.02, 0.12, 1.1), 0.9)),   # 우쭐
        chord([1319, 1760, 2093, 2637], 0.05, 0.5, 7),                                                         # 별눈
        mix((0, metal(110, 0.8, 4), 0.7), (0.05, choir([110, 131], 0.8, 0.05), 0.6)),                          # 해골
        mix((0, brass([392, 494], 0.16), 0.6), (0.17, brass([523, 659, 784], 0.6), 0.7)),                      # 왕관
        mix((0, noise(0.6, 200, 3500, 5), 0.9), (0.02, whoosh(0.3, 800, 6000), 0.6), (0, thump(0.3, 170, 50, 10), 0.6)),   # 불타오른다
        mix((0, thump(0.08, 420, 180, 40), 0.9), (0.02, bell(988, 0.3, 10), 0.5)),                             # ㅇㅈ
        mix((0, bell(659, 0.12, 18), 0.6), (0.1, bell(659, 0.12, 18), 0.6), (0.2, bell(988, 0.45, 7), 0.7)),   # ㄱㄱ
    ]


def extra():
    for i, x in enumerate(tiers()):
        save("tier%d_1" % i, x, 0.12 + 0.02 * i)
    for i, x in enumerate(pins()):
        save("pin%d_1" % i, x, 0.12)
    crowd = lambda d: noise(d, 300, 2600, 0) * np.minimum(1, T(d) / 0.12) * np.exp(-T(d) * 1.4) * (1 + 0.25 * np.sin(2 * np.pi * 7 * T(d)))
    for n, x in {
        "vs": mix((0, whoosh(0.16, 800, 9000), 0.6), (0.12, thump(0.6, 190, 38, 7), 1.4), (0.12, metal(131, 0.9, 5), 0.5), (0.12, noise(0.12, 500, 6000, 30), 0.7)),
        "tick": mix((0, bell(1047, 0.12, 30), 0.7), (0, thump(0.05, 300, 150, 60), 0.4)),
        "dodge": mix((0, whoosh(0.13, 1800, 11000), 0.8), (0.05, bell(1976, 0.2, 18), 0.35)),
        "charge": chord([988, 1480], 0.04, 0.22, 16),
        "kick": mix((0, thump(0.16, 320, 75, 20), 1.2), (0, noise(0.04, 800, 6000, 80), 0.8), (0.03, whoosh(0.2, 500, 4000), 0.4)),
        "goal": mix((0, crowd(1.8), 1.0), (0, brass([392, 494, 587, 784], 0.9), 0.5), (0, thump(0.5, 160, 45, 8), 0.9), (0.2, chord([1175, 1568, 1976], 0.1, 0.8, 4), 0.3)),
        "whistle": (lambda t: np.sin(2 * np.pi * (2350 + 60 * np.sign(np.sin(2 * np.pi * 34 * t))) * t) * np.minimum(1, t / 0.02) * np.minimum(1, (0.42 - t) / 0.05) * 0.6)(T(0.42)),
        "cheer": crowd(2.6),
        "heart": mix((0.0, thump(0.16, 95, 42, 22), 1.0), (0.17, thump(0.15, 80, 38, 24), 0.7)),
        "step_ok": chord([784, 988, 1319, 1568], 0.06, 0.5, 7),
    }.items():
        if os.environ.get("ONLY") and n != os.environ["ONLY"]:
            continue
        save(n + "_1", x, 0.16)


HERO2 = "grabber:gear nebulloid:shard psyker:shard rewinder:bomb bunnyhop:bomb sacrifice:dagger shockworld:glove nytrom:bolt despair:flask chunram:wave reguard:gear okinawa:wave perfect_face:shard infinity_detector:bolt mogger:gear oblivion:flask red_dragon_apocalypse:flame cheater:bullet nebula:shard warigari:bolt marionettist:dagger sheep_eat_human:glove corrupted_toxic:flask coco:gear inferno:flame charger:wave yoin:bullet full_rage:bullet tokyo_madness:wave villain:bolt alphamale:glove shield_counter:axe death_creator:dagger hitman:shell avantgarde:flask eclipse:wave slasher:axe ragdoller:bomb nonbreath:wave bibimmyeon:flask memory_patcher:bolt saptipus:shell marcus:dagger excusemesir:shard void_worm:claw lane_devil:claw greek_gifter:bomb obsidian:shard bad_idol:wave chaos_rand:gear death_deal:bullet dragunov:shell kimoi:flask hunter:dagger worms:claw owl:claw baduk:gear samul:drum kite:wave"


def heroes2():
    """2차 56명의 평타 소리: 무기 종류별 뼈대에 캐릭터마다 다른 음높이와 양념"""
    penta = [392, 440, 523, 587, 659, 784, 880, 1047, 1175, 1319]
    for i, e in enumerate(HERO2.split()):
        n, k = e.split(":")
        f = penta[(i * 7) % 10]; q = 0.85 + 0.05 * (i % 7)
        x = {
            "bullet": lambda: mix((0, gun(110 + i, 1.0, 0.18), 1), (0.05, noise(0.02, 2500, 8000, 100), 0.2)),
            "shell": lambda: mix((0, gun(52 + i % 9, 0.9, 0.34), 1), (0.1, noise(0.03, 1500, 6000, 90), 0.25)),
            "dagger": lambda: mix((0, whoosh(0.09, 2200, 12000), 0.9), (0.03, bell(f * 2, 0.13, 28), 0.3)),
            "axe": lambda: mix((0, whoosh(0.15, 300, 5000), 0.9), (0.08, thump(0.16, 230, 65, 22), 0.9), (0.08, metal(f, 0.2, 20), 0.3)),
            "wave": lambda: mix((0, whoosh(0.15, 500, 6500), 0.9), (0.02, bell(f, 0.24, 14), 0.35), (0.04, thump(0.12, 260, 90, 28), 0.5)),
            "glove": lambda: mix((0, whoosh(0.1, 250, 3000), 0.6), (0.05, thump(0.18, 300, 70, 20), 1.1), (0.05, noise(0.05, 800, 5000, 70), 0.6)),
            "gear": lambda: mix((0, thump(0.12, 340, 120, 28), 0.7), (0.01, metal(f, 0.22, 18), 0.45), (0.05, noise(0.02, 2500, 9000, 110), 0.4)),
            "bomb": lambda: mix((0, thump(0.18, 420, 95, 20), 1.0), (0.04, whoosh(0.18, 700, 4500), 0.35), (0.02, bell(f, 0.12, 24), 0.2)),
            "flask": lambda: mix((0, sweep(0.14, 260, 680, 9) * np.exp(-T(0.14) * 20), 0.8), (0.03, noise(0.16, 500, 3000, 20), 0.3), (0.07, sweep(0.08, f * 0.7, f * 1.4, 18) * np.exp(-T(0.08) * 36), 0.4)),
            "flame": lambda: mix((0, noise(0.24, 220, 2800, 12), 0.9), (0, thump(0.15, 210, 65, 22), 0.6), (0.02, whoosh(0.17, 1300, 7000), 0.3)),
            "shard": lambda: mix((0, whoosh(0.1, 2800, 12000), 0.5), (0.01, bell(f * 2, 0.2, 17), 0.45), (0.05, bell(f * 3, 0.15, 24), 0.2)),
            "bolt": lambda: mix((0, zap(0.16), 0.6), (0.02, sweep(0.12, f, f * 2.2, 14) * np.exp(-T(0.12) * 22), 0.4)),
            "drum": lambda: mix((0, thump(0.26, 190, 72, 13), 1.2), (0, noise(0.02, 1800, 7000, 120), 0.35), (0.0, bell(f * 0.5, 0.12, 26), 0.25)),
            "claw": lambda: mix(*[(j * 0.03, whoosh(0.08, 1800 + 500 * j, 10000), 0.7) for j in range(3)], (0.06, thump(0.12, 300, 95, 28), 0.6)),
        }[k]()
        for v, p in enumerate((0.94, 1.0, 1.07)):
            save("h_%s_%d" % (n, v), x, 0.1, p * q)


import sys
if "heroes2" in sys.argv:
    heroes2()
    sys.exit()
if "extra" not in sys.argv:
    make(); heroes2()
extra()
