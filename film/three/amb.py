"""컷 표에 맞춘 현장 소리(직접 합성). python film/three/amb.py EP → voice/amb.flac"""
import json, sys, subprocess, wave
import numpy as np
from pathlib import Path
EP = sys.argv[1]; D = Path(__file__).resolve().parents[1] / "episodes" / EP; SR = 44100
J = json.loads((D / "cuts.json").read_text())["cuts"]; dur = (J[-1]["f"] + J[-1]["n"]) / 30; N = int(dur * SR) + SR
rng = np.random.default_rng(4); out = np.zeros((2, N))
def band(n, lo, hi):
    x = rng.normal(size=n); F = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1 / SR); F *= 1 / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4); y = np.fft.irfft(F, n); return y / (y.std() + 1e-9)
st = lambda n, lo, hi: np.stack([band(n, lo, hi), band(n, lo, hi)])
def slow(n, hz, d=.4): return 1 + d * np.interp(np.arange(n) / SR, np.arange(0, n / SR + 1 / hz, 1 / hz), rng.uniform(-1, 1, len(np.arange(0, n / SR + 1 / hz, 1 / hz))))
def tone(n, f, h=((1, 1),)): p = 2 * np.pi * np.cumsum(np.broadcast_to(f, n)) / SR; return sum(a * np.sin(k * p + k) for k, a in h)
def hits(n, ts, fn):
    x = np.zeros(n)
    for t0 in ts:
        h = fn(); s = int(t0 * SR)
        if 0 <= s < n: e = min(n, s + len(h)); x[s:e] += h[:e - s]
    return x
tt = lambda d: np.arange(int(d * SR)) / SR
boom = lambda: np.sin(2 * np.pi * 42 * tt(1.6) * np.exp(-tt(1.6) * .5)) * np.exp(-tt(1.6) * 2.6) * 1.0 + band(len(tt(1.6)), 30, 400) * np.exp(-tt(1.6) * 5) * .35
clink = lambda: sum(np.sin(2 * np.pi * f * tt(.5)) * np.exp(-tt(.5) * r) for f, r in ((1900 * rng.uniform(.8, 1.3), 14), (3300 * rng.uniform(.8, 1.2), 20), (5200, 30))) * .3
glass = lambda: sum(np.sin(2 * np.pi * rng.uniform(2500, 9000) * tt(.35)) * np.exp(-tt(.35) * rng.uniform(12, 40)) * rng.uniform(.1, .3) for _ in range(6))
chuff = lambda: band(len(tt(.30)), 180, 1800) * np.exp(-tt(.30) * 11) * np.minimum(1, tt(.30) / .02)
def snd(id, n, d):
    sc, sh = id.split("-", 1); t = np.arange(n) / SR
    jet = lambda a, w=1850: a * (.55 * st(n, 40, 200) + .40 * st(n, 150, 1000) + .10 * st(n, 1200, 6500) + .02 * tone(n, w, ((1, 1), (1.5, .5), (2.01, .3)))) * slow(n, 1.5, .15)
    wind = lambda a: a * st(n, 180, 900) * slow(n, .7, .5); sea = lambda a: a * st(n, 180, 2600) * slow(n, .45, .5)
    prop = lambda a, f=47: a * (np.tanh(1.3 * (tone(n, f, ((1, 1), (2, .7), (3, .45), (4, .3), (6, .15))) + tone(n, f * 1.018, ((1, .8), (2, .6), (3, .3))))) * .5 + .30 * st(n, 80, 700))
    if sc == "ekrano":
        if sh == "sat": return .10 * st(n, 1500, 5000) * slow(n, 6, .5) + .10 * hits(n, np.arange(.2, d, .8), lambda: np.sin(2 * np.pi * 1150 * tt(.09)) * np.hanning(len(tt(.09))))
        if sh == "moor": return sea(.16) + wind(.05)
        if sh in ("wreck", "sink"): return sea(.42) + wind(.30) + .05 * hits(n, np.arange(.6, d, 2.1), lambda: np.sin(2 * np.pi * 78 * tt(1.4)) * np.hanning(len(tt(1.4))) * 2)
        if sh == "crash": return jet(.55) * np.interp(t, [0, 1.8, 4.5], [1, .9, .35]) + sea(.3) + 1.6 * hits(n, [1.75], boom) + st(n, 200, 5000) * .5 * np.interp(t, [0, 1.75, 2.0, 4.5], [0, 0, 1, .4])
        if sh == "pass": return jet(1.0) / (1 + (np.abs(118 * (t - 3.15)) / 55) ** 1.5) + sea(.2)
        if sh in ("hide", "rush"): return jet(.8) * np.linspace(.12, .7, n) + sea(.35)
        if sh == "cruise": return jet(.34, 1500) + sea(.2)
        return jet(.75 if sh in ("engines", "takeoff", "face") else .5) + sea(.2)
    if sc == "car":
        if sh == "hero": return wind(.28)
        if sh == "fix": return wind(.12) + .05 * hits(n, np.arange(.1, d, .31), lambda: np.sin(2 * np.pi * 4300 * tt(.06)) * np.hanning(len(tt(.06)))) + .5 * hits(n, [.5, .9, 1.7], clink)
        if sh == "intake": f = np.linspace(300, 2100, n); return .12 * tone(n, f, ((1, 1), (1.5, .4), (2.02, .3))) + jet(.45) * np.linspace(.1, 1, n)
        if sh == "approach": return jet(.9) * np.interp(t, [0, 2.6, 3.4, d + .1], [.05, .30, 1, .7])
        if sh == "brake": return jet(.35) * np.linspace(1, .2, n) + wind(.4)
        if sh == "trail": return jet(.5) * np.linspace(.8, .1, n) + wind(.2)
        if sh in ("boom", "mach"): return jet(.8) + 1.5 * hits(n, [.02], boom)
        return jet(.85)
    if sc == "nuke":
        if sh in ("chutes", "drop"): return wind(.55)
        if sh in ("cut", "core", "crew"): return prop(.22) + .05 * tone(n, 100, ((1, 1), (2, .6), (3, .4)))
        if sh == "door": return prop(.4, 58) + wind(.35)
        return prop(.8 if sh == "props" else .5, 58 if sh == "soviet" else 47) + wind(.12)
    if sc == "ramp": return (wind(.2) if sh == "grave" else .07 * tone(n, 100, ((1, 1), (2, .8), (3, .5), (6, .2))) + .10 * st(n, 80, 500) + .05 * tone(n, np.linspace(190, 230, n), ((1, 1), (2, .5))) + .4 * hits(n, [1.1, 3.2], clink))
    if sc == "train":
        if sh == "steam": return .9 * hits(n, np.arange(.05, d, .19), chuff) * np.interp(t, [0, 3.6, 5.6], [.25, .9, .5]) + .10 * st(n, 1500, 7000)
        if sh == "stand": return wind(.12) + .05 * st(n, 300, 1500) * slow(n, 4, .8)
        clack = hits(n, np.concatenate([np.arange(.1, d, .40), np.arange(.17, d, .40)]), lambda: band(len(tt(.07)), 300, 2200) * np.exp(-tt(.07) * 55))
        return prop(.42, 66) * (np.interp(t, [0, 2.2, d + .1], [.1, .5, 1]) if sh == "open" else 1) + .22 * clack + wind(.15)
    if sc == "hall":
        cr = .06 * st(n, 250, 1400) * slow(n, 5, .8)
        if sh in ("build", "cutup"): return .30 * st(n, 2500, 9000) * (slow(n, 30, .9) ** 3) * .3 + .5 * hits(n, np.arange(.3, d, .72), clink) + .05 * st(n, 80, 400)
        if sh in ("crowd",): return cr * 2.4 + .05 * st(n, 80, 300)
        if sh == "arrive": return cr * 1.4 + prop(.7, 60) * np.linspace(.15, 1, n)
        if sh == "coach": return prop(.18, 22) + cr * .6
        if sh == "desk": return .05 * st(n, 100, 600) + .22 * hits(n, [1.2, 3.1, 4.9], clink)
        return .05 * st(n, 80, 400) + .35 * hits(n, np.arange(.8, d, 1.4), clink)
    if sc == "crawl":
        m = {"wide": .5, "above": .35, "ball": .25, "tip": .15, "far": .3, "road": .4, "lean": .1}.get(sh, 1)
        return m * (.55 * st(n, 35, 130) + .22 * np.tanh(2 * tone(n, 31, ((1, 1), (2, .8), (4, .4)))) + .30 * st(n, 700, 5000) * (np.abs(slow(n, 14, 1)) - .6).clip(0) * (1.4 if sh in ("shoe", "crush", "front", "walk") else .5)) + wind(.10 if m > .2 else .3) + .035 * m * tone(n, 620 + 60 * np.sin(2 * np.pi * .4 * t), ((1, 1), (2.7, .4))) * (np.sin(2 * np.pi * .23 * t) > .55)
    if id == "misc-frame": return .02 * st(n, 100, 500) + 1.3 * hits(n, [.93], boom) + .5 * hits(n, [1.63], lambda: band(len(tt(.2)), 100, 900) * np.exp(-tt(.2) * 25)) + .6 * hits(n, np.concatenate([[1.63, 1.65, 1.70], 1.63 + rng.uniform(.05, .8, 14)]), glass)
    if id == "misc-abyss": return .30 * st(n, 30, 160) * slow(n, .5, .4) + .06 * hits(n, rng.uniform(0, d, 26), lambda: np.sin(2 * np.pi * np.cumsum(np.linspace(300, 700, len(tt(.08)))) / SR) * np.hanning(len(tt(.08))) * 1.4)
    return np.zeros((2, n))
fd = int(.10 * SR)
for c in J:
    a = int(c["f"] / 30 * SR); n = int((c["n"] / 30) * SR) + fd; full = int((c["off"] + c["n"]) / 30 * SR) + fd + SR // 10
    x = np.broadcast_to(snd(c["id"], full, full / SR), (2, full)).copy()[:, int(c["off"] / 30 * SR):][:, :n]
    g = np.ones(x.shape[1]); g[:fd] = np.linspace(0, 1, fd); g[-fd:] = np.linspace(1, 0, fd); e = min(N, a + x.shape[1]); out[:, a:e] += (x * g)[:, :e - a]
out = np.tanh(out * .9) * .8; out = out[:, :int(dur * SR)]
w = wave.open("/tmp/amb.wav", "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out.T * 32767).astype("<i2").tobytes()); w.close()
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", "/tmp/amb.wav", str(D / "voice" / "amb.flac")], check=True); print("현장 소리", round(dur, 1), "초, 크기", round(float(np.sqrt((out ** 2).mean())), 3))
