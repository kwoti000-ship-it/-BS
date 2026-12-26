"""BGM 합성 (직접 만든 곡): menu.ogg(몽환) · battle.ogg(경쾌).  python tools/make_bgm.py"""
import os, subprocess, wave
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "game", "assets", "bgm")
SR = 44100
hz = lambda m: 440.0 * 2 ** ((m - 69) / 12)


def env(n, a, r):
    e = np.ones(n); na, nr = min(n, int(a * SR)), min(n, int(r * SR))
    e[:na] = np.linspace(0, 1, na); e[n - nr:] *= np.linspace(1, 0, nr)
    return e


def put(buf, at, sig):                     # 끝이 넘치면 앞으로 감아서 이음새 없이 반복
    i = int(at * SR) % len(buf)
    idx = (np.arange(len(sig)) + i) % len(buf)
    np.add.at(buf, idx, sig)


def tone(m, dur, vol, shape="sine", a=0.01, r=0.1, decay=0.0):
    n = int(dur * SR); t = np.arange(n) / SR; f = hz(m)
    if shape == "pad":
        s = sum(np.sin(2 * np.pi * f * d * t) for d in (0.996, 1.0, 1.004)) / 3 + 0.25 * np.sin(4 * np.pi * f * t)
    elif shape == "bell":
        s = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 9)
    elif shape == "bass":
        s = np.tanh(2.2 * np.sin(2 * np.pi * f * t))
    else:
        s = sum(np.sin(2 * np.pi * f * k * t) / k for k in (1, 2, 3, 4)) * 0.6
    if decay:
        s = s * np.exp(-t * decay)
    return s * env(n, a, r) * vol


def drum(kind, rng):
    if kind == "kick":
        t = np.arange(int(0.18 * SR)) / SR
        return np.sin(2 * np.pi * (48 * t + 70 * (1 - np.exp(-t * 30)) / 30)) * np.exp(-t * 18) * 0.85
    d = 0.14 if kind == "snare" else 0.04
    t = np.arange(int(d * SR)) / SR
    n = rng.uniform(-1, 1, len(t))
    n = np.diff(n, prepend=0)
    return n * np.exp(-t * (26 if kind == "snare" else 110)) * (0.32 if kind == "snare" else 0.14)


def save(name, buf):                        # 반복 이음새를 지키는 원형 잔향 · 스테레오
    n = len(buf); st = np.zeros((n, 2))
    F = np.fft.rfft(buf); f = np.fft.rfftfreq(n, 1 / SR)
    soft = np.fft.irfft(F / (1 + (f / 4200.0) ** 4) / (1 + (220.0 / np.maximum(f, 1)) ** 4), n)
    for ch, ds in enumerate(((0.031, 0.089, 0.157, 0.263, 0.389), (0.043, 0.103, 0.181, 0.297, 0.431))):
        st[:, ch] = buf
        for k, d in enumerate(ds):
            st[:, ch] += np.roll(soft, int(d * SR)) * 0.3 * 0.72 ** k
    st = np.tanh(st * 1.15)
    st *= 10 ** ({"menu": -16.0, "battle": -19.0}[name] / 20.0) / (np.sqrt((st ** 2).mean()) + 1e-9)    # 전투곡은 효과음 밑에 깔리게
    st = np.clip(st, -0.95, 0.95)
    os.makedirs(OUT, exist_ok=True)
    w = os.path.join(OUT, name + ".wav")
    with wave.open(w, "wb") as fh:
        fh.setnchannels(2); fh.setsampwidth(2); fh.setframerate(SR); fh.writeframes((st * 32767).astype("<i2").tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", w, "-c:a", "libvorbis", "-q:a", "4", os.path.join(OUT, name + ".ogg")], check=True)
    os.remove(w)


def menu():
    beat = 60 / 76; bar = beat * 4
    chords = [(53, 57, 60, 64), (52, 55, 59, 62), (50, 53, 57, 60), (48, 52, 55, 59)] * 2
    buf = np.zeros(int(bar * 8 * SR))
    mel = [76, 0, 79, 81, 0, 79, 76, 0, 74, 0, 76, 72, 0, 0, 71, 0]
    for i, c in enumerate(chords):
        at = i * bar
        for m in c:
            put(buf, at, tone(m, bar + 0.8, 0.11, "pad", 0.9, 0.9))
        put(buf, at, tone(c[0] - 12, bar, 0.2, "sine", 0.05, 0.5))
        for k in range(8):
            put(buf, at + k * beat / 2, tone(c[(0, 1, 2, 3, 2, 1, 2, 3)[k]] + 12, 0.9, 0.07, "bell", 0.004, 0.2, 4))
        for k in range(4):
            m = mel[(i * 4 + k) % len(mel)]
            if m and i >= 2:
                put(buf, at + k * beat, tone(m, 1.4, 0.1, "bell", 0.004, 0.3, 2.6))
    save("menu", buf)


def battle():
    beat = 60 / 128; bar = beat * 4
    rng = np.random.default_rng(7)
    roots = [45, 45, 41, 43, 45, 45, 48, 43]
    buf = np.zeros(int(bar * 16 * SR))
    riff = [0, 7, 12, 7, 10, 7, 3, 5]
    for i in range(16):
        at = i * bar; r = roots[i % 8]; third = 3 if r == 45 else 4
        for k in range(8):
            put(buf, at + k * beat / 2, tone(r - 12 + (12 if k % 2 else 0), beat / 2 * 0.85, 0.24, "bass", 0.005, 0.05))
            put(buf, at + k * beat / 2, drum("hat", rng))
            if i >= 4:
                put(buf, at + k * beat / 2, tone(r + 24 + riff[(k + i) % 8], 0.2, 0.07, "lead", 0.004, 0.06, 7))
        for k in range(4):
            put(buf, at + k * beat, drum("kick", rng))
            if k % 2:
                put(buf, at + k * beat, drum("snare", rng))
        for m in (r + 12, r + 12 + third, r + 19):
            put(buf, at, tone(m, bar, 0.05, "pad", 0.05, 0.3))
        for k in range(16):
            put(buf, at + k * beat / 4, drum("hat", rng) * (0.45 if k % 2 else 0.2))
        if i % 4 == 3:
            for k in range(6):
                put(buf, at + 2.5 * beat + k * beat / 4, drum("snare", rng) * (0.4 + k * 0.12))
        if i >= 4:
            for k, m in enumerate((0, 0, 7, 3)):
                put(buf, at + (k + 0.5) * beat, tone(r + 24 + m, beat * 0.4, 0.06, "pad", 0.005, 0.1))
        if i >= 8:
            for k, m in enumerate((12, 15, 19, 17) if i % 2 == 0 else (15, 14, 12, 10)):
                put(buf, at + k * beat, tone(r + 24 + m, beat * 0.9, 0.09, "lead", 0.02, 0.15))
    save("battle", buf)


menu(); battle()
