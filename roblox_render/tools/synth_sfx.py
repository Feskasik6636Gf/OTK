"""Synthesised sound effects + dark ambient bed for the 'stomach' video (numpy only).
python tools/synth_sfx.py            -> writes sfx/<name>.wav (mono 48k) and merges gains into sfx/pack.json
python tools/synth_sfx.py --music videos/stomach/audio/music.wav 69.5"""
import json, os, sys, wave
import numpy as np

SR = 48000
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
rng = np.random.default_rng(7)


def t_(d):
    return np.arange(int(d * SR)) / SR


def env(n, a=0.005, r=0.1, power=1.0):
    e = np.ones(n)
    na, nr = max(1, int(a * SR)), max(1, int(r * SR))
    e[:na] = np.linspace(0, 1, na)
    e[-nr:] = np.linspace(1, 0, nr) ** power
    return e


def decay(d, k=6.0):
    return np.exp(-k * t_(d) / d)


def bp(x, lo, hi):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(X, len(x))


def noise(d):
    return rng.standard_normal(int(d * SR))


def norm(x, peak=0.9):
    return x / max(np.abs(x).max(), 1e-9) * peak


def sine(f, d, ph=0.0):
    f = np.broadcast_to(f, t_(d).shape) if np.isscalar(f) else f
    return np.sin(2 * np.pi * np.cumsum(f) / SR + ph)


def save(name, x):
    x = np.clip(norm(x), -1, 1)
    p = os.path.join(ROOT, "sfx", name + ".wav")
    with wave.open(p, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype("<i2").tobytes())


def rumble():
    d = 2.2; n = int(d * SR)
    x = bp(noise(d), 18, 90) * (0.6 + 0.4 * np.sin(2 * np.pi * 5.5 * t_(d)))
    x += 0.5 * sine(np.full(n, 38.0) + 3 * np.sin(2 * np.pi * 0.7 * t_(d)), d)
    return x * env(n, 0.25, 0.7)


def growl():
    d = 1.5; n = int(d * SR); t = t_(d)
    f = 70 + 25 * np.sin(2 * np.pi * 2.2 * t) + 30 * np.sin(2 * np.pi * 0.6 * t)
    x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.4 + sine(f * 2, d) * 0.3
    x = bp(x, 40, 500) + bp(noise(d), 60, 260) * (0.5 + 0.5 * np.sin(2 * np.pi * 9 * t)) * 0.6
    return x * env(n, 0.2, 0.5)


def creak():
    d = 1.0; n = int(d * SR); t = t_(d)
    f = 240 + 120 * np.sin(2 * np.pi * 3.1 * t) + 90 * rng.standard_normal(1)[0] * t
    x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (0.5 + 0.5 * np.sin(2 * np.pi * 23 * t))
    return bp(x, 150, 1800) * env(n, 0.05, 0.4)


def drip():
    d = 0.35; t = t_(d)
    f = 1500 * np.exp(-9 * t) + 380
    return sine(f, d) * decay(d, 9) * (1 + 0.4 * np.sin(2 * np.pi * 3 * t))


def splash():
    d = 0.8; n = int(d * SR)
    x = bp(noise(d), 300, 6500) * decay(d, 5)
    x += 0.4 * bp(noise(d), 80, 400) * decay(d, 3)
    return x * env(n, 0.004, 0.2)


def gulp():
    d = 0.5; t = t_(d)
    f = 320 * np.exp(-6 * t) + 70
    x = sine(f, d) * decay(d, 6) + 0.3 * bp(noise(d), 100, 900) * decay(d, 14)
    return x


def sizzle():
    d = 1.1; n = int(d * SR)
    x = bp(noise(d), 3500, 14000) * (0.5 + 0.5 * (rng.random(n // 240).repeat(240)[:n] > 0.55))
    return x * env(n, 0.02, 0.5)


def scream_kid():
    d = 0.9; n = int(d * SR); t = t_(d)
    f = 820 + 180 * np.sin(2 * np.pi * 6 * t) + 160 * np.sin(2 * np.pi * 0.9 * t)
    x = sine(f, d) + 0.5 * sine(2 * f, d) + 0.25 * sine(3 * f, d)
    x += 0.35 * bp(noise(d), 1500, 5000)
    return bp(x, 400, 5500) * env(n, 0.03, 0.35)


def bubble():
    d = 0.22; t = t_(d)
    return sine(300 + 1800 * t / d, d) * decay(d, 7)


def squeak():
    d = 0.3; t = t_(d)
    f = 1700 + 800 * np.sin(2 * np.pi * 9 * t) + 600 * t / d
    return sine(f, d) * env(int(d * SR), 0.01, 0.1)


def grunt():
    d = 0.3; n = int(d * SR); t = t_(d)
    x = bp(np.sign(sine(110 - 30 * t / d, d)) * 0.6 + noise(d) * 0.3, 90, 900)
    return x * env(n, 0.02, 0.15)


def shiver():
    d = 1.2; n = int(d * SR); t = t_(d)
    return bp(noise(d), 2200, 7000) * (0.5 + 0.5 * np.sin(2 * np.pi * 17 * t)) * env(n, 0.1, 0.4)


def whisper():
    d = 1.5; n = int(d * SR); t = t_(d)
    return bp(noise(d), 1800, 8000) * (0.4 + 0.6 * np.abs(np.sin(2 * np.pi * 2.6 * t))) * env(n, 0.15, 0.5)


def heartbeat():
    d = 0.9; n = int(d * SR); x = np.zeros(n)
    for off, g in ((0.0, 1.0), (0.28, 0.75)):
        k = int(off * SR); m = int(0.22 * SR); tt = np.arange(m) / SR
        x[k:k + m] += g * np.sin(2 * np.pi * (62 - 20 * tt / 0.22) * tt) * np.exp(-tt * 22)
    return x


def echo():
    d = 2.2; n = int(d * SR); x = np.zeros(n)
    ping = sine(np.full(int(0.35 * SR), 760.0), 0.35) * decay(0.35, 6)
    for i, off in enumerate((0.0, 0.34, 0.62, 0.86, 1.06, 1.22)):
        k = int(off * SR)
        x[k:k + len(ping)] += ping[:n - k] * (0.75 ** i)
    return x


def retch():
    d = 1.1; n = int(d * SR); t = t_(d)
    f = 150 - 60 * t / d + 40 * np.sin(2 * np.pi * 7 * t)
    x = bp(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.5 + noise(d) * 0.5, 60, 1400)
    return x * (0.5 + 0.5 * np.sin(2 * np.pi * 6 * t)) * env(n, 0.05, 0.4)


def scratch():
    d = 0.6; n = int(d * SR); t = t_(d)
    return bp(noise(d), 1500, 7000) * (0.5 + 0.5 * np.sin(2 * np.pi * 11 * t)) * env(n, 0.01, 0.2)


def cough():
    d = 0.6; n = int(d * SR)
    x = bp(noise(d), 120, 2600) * decay(d, 8) + sine(np.full(n, 95.0), d) * decay(d, 14) * 0.9
    return x * env(n, 0.004, 0.1)


def crash():
    d = 1.5; n = int(d * SR); x = bp(noise(d), 100, 5000) * decay(d, 4)
    for off in (0.0, 0.18, 0.4, 0.7):
        k = int(off * SR); m = int(0.25 * SR); tt = np.arange(m) / SR
        x[k:k + m] += 1.4 * np.sin(2 * np.pi * (80 - 30 * tt / 0.25) * tt) * np.exp(-tt * 14)
    return x * env(n, 0.002, 0.3)


def choke():
    d = 1.4; n = int(d * SR); t = t_(d)
    f = 210 - 110 * t / d
    x = bp(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.4 + noise(d) * 0.4, 80, 1800)
    return x * (0.4 + 0.6 * np.abs(np.sin(2 * np.pi * 9 * t))) * env(n, 0.05, 0.4)


def yawn():
    d = 1.2; n = int(d * SR); t = t_(d)
    f = 180 + 120 * np.sin(np.pi * t / d)
    x = bp(sine(f, d) + 0.4 * sine(2 * f, d) + 0.3 * noise(d), 100, 2500)
    return x * env(n, 0.25, 0.4)


def squelch():
    d = 0.4; n = int(d * SR); t = t_(d)
    x = bp(noise(d), 80, 1200) * decay(d, 8)
    x *= 0.6 + 0.4 * np.sin(2 * np.pi * 28 * t)
    return x * env(n, 0.004, 0.1)


SFX = dict(rumble=rumble, growl=growl, creak=creak, drip=drip, splash=splash, gulp=gulp, sizzle=sizzle,
           scream_kid=scream_kid, bubble=bubble, squeak=squeak, grunt=grunt, shiver=shiver, whisper=whisper,
           heartbeat=heartbeat, echo=echo, retch=retch, scratch=scratch, cough=cough, crash=crash, choke=choke,
           yawn=yawn, squelch=squelch)
GAIN = dict(rumble=3, growl=1, creak=-2, drip=-3, splash=0, gulp=-1, sizzle=-4, scream_kid=-6, bubble=-5, squeak=-4,
            grunt=-4, shiver=-4, whisper=-1, heartbeat=3, echo=-3, retch=0, scratch=-3, cough=2, crash=1, choke=0,
            yawn=-3, squelch=-1)


def knock():
    d = 0.35; n = int(d * SR); t = t_(d)
    x = sine(np.full(n, 130.0) * (1 - 0.4 * t / d), d) * decay(d, 22) + 0.35 * bp(noise(d), 200, 1800) * decay(d, 40)
    return x


def chain():
    d = 1.0; n = int(d * SR); x = np.zeros(n)
    for off in (0.0, 0.07, 0.15, 0.22, 0.4):
        k = int(off * SR); m = int(0.18 * SR); tt = np.arange(m) / SR
        f = rng.uniform(2200, 4200)
        x[k:k + m] += (sine(np.full(m, f), 0.18) + 0.5 * bp(noise(0.18), 1500, 9000)) * np.exp(-tt * 30)
    return x


def sniff():
    d = 0.5; n = int(d * SR); t = t_(d)
    return bp(noise(d), 800, 5000) * (np.abs(np.sin(2 * np.pi * 5 * t))) * env(n, 0.02, 0.2)


def bell():
    d = 2.4; t = t_(d); x = np.zeros_like(t)
    for f, g in ((220, 1.0), (554, 0.6), (880, 0.45), (1320, 0.25), (1990, 0.15)):
        x += g * np.sin(2 * np.pi * f * t) * np.exp(-t * (1.4 + f / 700))
    return x * env(len(t), 0.002, 0.3)


def grind():
    d = 1.6; n = int(d * SR); t = t_(d)
    x = bp(noise(d), 60, 900) * (0.6 + 0.4 * np.sin(2 * np.pi * 7 * t)) + 0.4 * bp(noise(d), 1200, 4000) * (0.5 + 0.5 * np.sin(2 * np.pi * 13 * t))
    return x * env(n, 0.15, 0.4)


def hiss():
    d = 1.0; n = int(d * SR)
    return bp(noise(d), 4000, 15000) * env(n, 0.05, 0.5)


SFX.update(knock=knock, chain=chain, sniff=sniff, bell=bell, grind=grind, hiss=hiss)
GAIN.update(knock=2, chain=-1, sniff=-3, bell=-2, grind=0, hiss=-4)


def music(path, dur, root=1.0, pulse_end=1.0):
    """Dark ambient bed: detuned drones, slow swell, a heartbeat pulse that quickens near the end."""
    n = int(dur * SR); t = np.arange(n) / SR
    L = np.zeros(n); R = np.zeros(n)
    for f, g in ((55.0 * root, 0.5), (82.4 * root, 0.35), (110.0 * root, 0.25), (130.8 * root, 0.18), (164.8 * root, 0.12)):
        for det, pan in ((-0.4, 0.3), (0.0, 0.5), (0.5, 0.7)):
            ph = rng.random() * 6.28
            x = np.sin(2 * np.pi * (f + det) * t + ph + 0.4 * np.sin(2 * np.pi * 0.11 * t)) * g
            L += x * (1 - pan); R += x * pan
    sw = 0.55 + 0.45 * np.sin(2 * np.pi * t / 17.0 - 1.2)
    L *= sw; R *= sw
    # high eerie shimmer
    sh = bp(noise(dur), 2500, 7000) * 0.025 * (0.5 + 0.5 * np.sin(2 * np.pi * t / 9.0))
    L += sh; R += sh[::-1]
    # heartbeat pulse
    hb = np.zeros(n); tt = 0.0
    while tt < dur - 0.6:
        period = 1.15 - 0.55 * max(0.0, (tt - 40) / 29)
        for off, g in ((0.0, 1.0), (0.26, 0.7)):
            k = int((tt + off) * SR); m = int(0.25 * SR)
            if k + m < n:
                q = np.arange(m) / SR
                hb[k:k + m] += g * np.sin(2 * np.pi * (58 - 18 * q / 0.25) * q) * np.exp(-q * 18)
        tt += period
    L += hb * 0.9; R += hb * 0.9
    out = np.stack([L, R], axis=1)
    out *= np.minimum(1, t / 2.0)[:, None] * np.minimum(1, (dur - t) / 2.5)[:, None]
    out = out / np.abs(out).max() * 0.8
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((out * 32767).astype("<i2").tobytes())
    print("music ->", path)


if __name__ == "__main__":
    if "--music" in sys.argv:
        i = sys.argv.index("--music")
        music(os.path.join(ROOT, sys.argv[i + 1]) if not os.path.isabs(sys.argv[i + 1]) else sys.argv[i + 1], float(sys.argv[i + 2]),
              float(sys.argv[i + 3]) if len(sys.argv) > i + 3 else 1.0)
        sys.exit(0)
    for k, fn in SFX.items():
        save(k, fn())
    pj = os.path.join(ROOT, "sfx", "pack.json")
    pack = json.load(open(pj)) if os.path.exists(pj) else {}
    for k, g in GAIN.items():
        pack.setdefault(k, {})["gain"] = g
    json.dump(pack, open(pj, "w"), indent=2)
    print("wrote", len(SFX), "sounds")
