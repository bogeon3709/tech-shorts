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
    fireS = lambda a: a * (.45 * st(n, 60, 500) * slow(n, 3, .5) + .10 * st(n, 1500, 7000)) + a * .9 * hits(n, rng.uniform(0, d, int(d * 14)), lambda: band(len(tt(.03)), 900, 6000) * np.exp(-tt(.03) * 160) * rng.uniform(.2, 1))
    birds = lambda a: a * hits(n, rng.uniform(0, d, int(d * 1.6) + 1), lambda: (lambda q, f0: np.sin(2 * np.pi * np.cumsum(f0 + 500 * np.sin(2 * np.pi * 17 * q)) / SR) * np.hanning(len(q)))(tt(.16), rng.uniform(2100, 3900)))
    rumb = lambda a: a * st(n, 22, 95) * slow(n, 2, .4)
    growl = lambda a, t0, L=1.1: a * hits(n, [t0], lambda: (lambda q: np.tanh(2.2 * (np.sin(2 * np.pi * np.cumsum(np.linspace(78, 46, len(q)) * (1 + .05 * np.sin(2 * np.pi * 23 * q))) / SR) + .5 * band(len(q), 60, 420))) * np.hanning(len(q)) ** .6)(tt(L)))
    step = lambda a, p: a * hits(n, np.arange(.35, d, p), lambda: np.sin(2 * np.pi * 48 * tt(.45)) * np.exp(-tt(.45) * 9) + .25 * band(len(tt(.45)), 100, 900) * np.exp(-tt(.45) * 16))
    water = lambda a: a * st(n, 500, 3200) * slow(n, 1.7, .5)
    if sc == "creek":
        if sh in ("valley", "bloom", "drink", "calm", "alt", "newday", "ptero"): return birds(.045) + water(.07) + wind(.05)
        if sh in ("star", "starup", "eye", "rexalive", "silent"): return birds(.02) + wind(.09) + growl(.10, .5)
        if sh in ("hero", "rexin", "altrex", "endrex"): return step(.35, .95) + wind(.10) + growl(.28, 1.9 if sh != "rexin" else .6) + birds(.02)
        if sh == "rexwalk": return step(.38, .67) + wind(.08) + birds(.02)
        if sh == "flash": return wind(.10) + rumb(.25) * np.interp(t, [0, .5, 1.6], [0, 0, 1])
        if sh in ("quake", "quake2", "rexfell", "slosh"): return rumb(.75) * np.interp(t, [0, .45, .9], [.1, .2, 1]) + .22 * st(n, 90, 900) * slow(n, 6, .6) + (growl(.35, 1.0) if sh in ("quake", "rexfell") else 0) + (water(.35) if sh == "slosh" else 0)
        if sh in ("surge", "surge2"): return (.7 * st(n, 60, 700) + .35 * st(n, 700, 5000)) * np.linspace(.35, 1, n) * slow(n, 2, .3) + rumb(.3)
        if sh.startswith("glass"): return .10 * st(n, 2500, 9000) + .30 * hits(n, rng.uniform(0, d, int(d * 34)), lambda: glass() * rng.uniform(.1, .7)) + rumb(.18) + (water(.2) if sh == "glassriver" else 0)
        if sh.startswith("red"): return rumb(.35) + .22 * st(n, 140, 900) * slow(n, 1.2, .4) + fireS(.10) + (growl(.22, .5) + growl(.16, 1.9) if sh in ("red1", "redpant") else 0)
        if sh in ("fire", "fire2", "trikefall", "rexfall", "feet"): return fireS(.75) + rumb(.15) + (.9 * hits(n, [2.3], boom) if sh in ("rexfall", "trikefall") else 0)
        if sh == "scorch": return fireS(.6) * np.interp(t, [0, .5, 1], [0, .2, 1]) + 1.2 * hits(n, [.05], boom) + rumb(.4)
        if sh == "gale": return wind(.9) + .3 * st(n, 700, 3500) * slow(n, 1.4, .5) + rumb(.2)
        if sh == "acid": return .22 * st(n, 900, 7000) + water(.12) + rumb(.10)
        if sh in ("ember", "survive", "shadow", "sunfade"): return wind(.16) + fireS(.10) + rumb(.10)
        return wind(.26) + .03 * st(n, 1500, 5000) * slow(n, .6, .5) + (step(.2, 1.7) if sh in ("night", "rexlast") else 0)
    if sc == "space":
        dr = .10 * tone(n, 41, ((1, 1), (1.5, .5), (2.02, .35))) * slow(n, .4, .3) + rumb(.12)
        if sh == "pass": return dr + jet(.75, 300) * np.exp(-((t - 1.9) / .7) ** 2) + rumb(.4)
        if sh == "chase": return dr + rumb(.35) + wind(.12)
        if sh == "entry": return dr + (.5 * st(n, 80, 1200) + .15 * st(n, 1500, 6000)) * np.linspace(.1, 1, n)
        if sh == "blast": return dr + 1.6 * hits(n, [.03], boom) + rumb(.7) * np.exp(-t * .4)
        if sh in ("ejecta", "shell"): return dr + rumb(.35) + .08 * st(n, 1200, 6000) * slow(n, 5, .7)
        if sh == "waves": return dr + water(.12) + rumb(.2)
        return dr
    if sc == "gulf":
        if sh in ("scale", "scale2"): return sea(.14) + wind(.10)
        if sh == "fall": return sea(.12) + (.7 * st(n, 60, 900) + .2 * st(n, 1200, 6000)) * np.linspace(.08, 1, n) ** 1.5
        if sh == "hit": return sea(.12) + 1.9 * hits(n, [.38, .7], boom) + rumb(.9) * np.interp(t, [0, .35, .5, 5], [0, 0, 1, .5])
        if sh in ("wall", "wall2", "under", "tower", "coast"): return (.55 * st(n, 40, 500) + .28 * st(n, 500, 4000)) * slow(n, 1.2, .3) + rumb(.3)
        if sh in ("sulfur", "sulfur2", "vapor"): return rumb(.7) + .35 * st(n, 90, 900) * slow(n, 2, .4)
        return rumb(.65) + .20 * st(n, 100, 800) * slow(n, 2.5, .5) + (1.0 * hits(n, np.arange(.4, d, 1.1), boom) if sh in ("ripple", "rise", "fallback") else 0)
    if sc == "under":
        if sh == "down": return fireS(.7) * np.interp(t, [0, 1.2, 2.6], [1, .6, .12]) + rumb(.12)
        if sh in ("burrow", "mouse"): return fireS(.07) + rumb(.08) + .10 * hits(n, np.arange(.2, d, .27), lambda: band(len(tt(.10)), 700, 2600) * np.hanning(len(tt(.10))) * .35)
        if sh == "heat": return fireS(.45) + rumb(.12)
        if sh in ("seeds", "sprout"): return birds(.02) + wind(.06)
        return .28 * st(n, 40, 260) * slow(n, .7, .4) + .07 * hits(n, rng.uniform(0, d, int(d * 7)), lambda: np.sin(2 * np.pi * np.cumsum(np.linspace(300, 800, len(tt(.07)))) / SR) * np.hanning(len(tt(.07)))) + (rumb(.5) * np.linspace(.2, 1, n) if sh == "bury" else 0)
    if sc == "now":
        if sh.startswith("slab"): return wind(.07) + .16 * st(n, 1800, 7000) * np.abs(np.sin(2 * np.pi * .67 * t)) ** 3
        if sh.startswith("dig"): return wind(.18) + birds(.012)
        if sh in ("gill", "bead"): return .07 * tone(n, 52, ((1, 1), (2, .4))) + .10 * hits(n, rng.uniform(0, d, int(d * 5)), glass)
        if sh in ("rig", "pull"): return sea(.22) + .10 * st(n, 40, 300) + (.10 * tone(n, 92, ((1, 1), (2, .6), (3, .4))) if sh == "pull" else 0)
        if sh in ("core", "corepan", "coal"): return .05 * st(n, 90, 500) + .20 * hits(n, [.9], clink)
        if sh.startswith("pigeon"): return .07 * st(n, 70, 700) * slow(n, .5, .4) + .10 * hits(n, np.arange(.6, d, 1.5), lambda: (lambda q: np.sin(2 * np.pi * np.cumsum(330 + 45 * np.sin(2 * np.pi * 4 * q)) / SR) * np.hanning(len(q)) * (.6 + .4 * np.sin(2 * np.pi * 26 * q)))(tt(.8)))
        if sh.startswith("hen"): return wind(.05) + birds(.015) + .16 * hits(n, np.concatenate([np.arange(.3, d, 1.3), np.arange(.55, d, 1.3)]), lambda: (lambda q: np.tanh(2 * np.sin(2 * np.pi * np.cumsum(np.linspace(620, 430, len(q))) / SR)) * np.hanning(len(q)))(tt(.13)))
        if sh == "drum": return .10 * st(n, 2500, 9000) * slow(n, 9, .6) + .03 * st(n, 200, 1200)
        return wind(.10) + .10 * hits(n, rng.uniform(0, d, int(d * 1.2) + 1), lambda: (lambda q: np.sin(2 * np.pi * np.cumsum(np.linspace(1500, 2300, len(q))) / SR) * np.hanning(len(q)))(tt(.11)))
    if sc == "pomp":
        peb = lambda k, a=.22: a * hits(n, rng.uniform(0, d, int(d * k)), lambda: band(len(tt(.03)), 700, 4200) * np.exp(-tt(.03) * 150) * rng.uniform(.15, 1)) + a * .42 * st(n, 900, 5200) * slow(n, 3, .3)
        crowd_ = lambda a: a * st(n, 250, 1300) * slow(n, 4, .8) + a * .5 * hits(n, np.arange(.2, d, .55), lambda: band(len(tt(.05)), 150, 900) * np.exp(-tt(.05) * 60))
        if sh in ("street", "walk", "ruts", "shops", "carefree", "mount", "noon"): return crowd_(.10) + birds(.02) + wind(.03) + (.08 * hits(n, np.arange(.1, d, .33), lambda: band(len(tt(.08)), 200, 1500) * np.exp(-tt(.08) * 40)) if sh == "ruts" else 0)
        if sh == "shiver": return crowd_(.08) + rumb(.8) * np.interp(t, [0, .3, .7, 2.6, 3.4], [0, .2, 1, .8, .1])
        if sh == "scaf": return crowd_(.05) + birds(.02) + .35 * hits(n, np.arange(.3, d, .62), lambda: band(len(tt(.07)), 500, 2600) * np.exp(-tt(.07) * 55))
        if sh in ("col", "colup"): return rumb(.55) + .10 * st(n, 80, 500) * slow(n, 1, .3) + crowd_(.08)
        if sh == "block": return peb(60) + rumb(.12) + 1.4 * hits(n, [1.0], boom)
        if sh in ("rain1", "wind", "rain2", "rain3", "depth", "pillow", "fork", "flee", "dark", "load", "dusk"):
            return peb({"rain1": 26, "wind": 40, "rain2": 48}.get(sh, 60), .16 if sh in ("rain1",) else .22) + rumb(.16) + (.10 * hits(n, np.arange(.15, d, .34), lambda: band(len(tt(.09)), 200, 1800) * np.exp(-tt(.09) * 30)) if sh in ("flee", "rain2", "rain3", "fork") else 0) + (wind(.18) if sh == "wind" else 0)
        if sh == "crash": return peb(60) + rumb(.2) + 1.3 * hits(n, [.62, .95, 1.25], boom) + .8 * hits(n, rng.uniform(.6, 2.6, 60), lambda: band(len(tt(.09)), 400, 3600) * np.exp(-tt(.09) * 45) * rng.uniform(.2, 1))
        if sh in ("dawn", "ease", "level", "climb", "hope", "hush"): return wind(.10) + rumb(.07) + (peb(10, .10) if sh in ("dawn", "ease") else 0) + (.10 * hits(n, np.arange(.4, d, .9), lambda: band(len(tt(.16)), 600, 4000) * np.exp(-tt(.16) * 22)) if sh in ("level", "climb", "hope") else 0)
        if sh in ("front", "surge", "hooksurge", "overwall"): return (.75 * st(n, 28, 240) + .30 * st(n, 240, 2200)) * np.linspace(.22, 1, n) * slow(n, 1.6, .25) + rumb(.4)
        if sh.startswith("inside"): return .55 * st(n, 60, 700) * slow(n, 1.1, .4) + .22 * st(n, 900, 5000) * slow(n, 1.7, .5) + rumb(.2)
        if sh == "plain": return wind(.22)
        if sh in ("green", "green2"): return birds(.035) + wind(.08)
        return wind(.08) + birds(.02) + (crowd_(.03) if sh in ("ruin", "ruinwide") else 0)
    if sc == "vesu":
        if sh in ("town", "bay", "vine", "quiet"): return wind(.13) + birds(.012)
        if sh == "burst": return wind(.08) + 2.0 * hits(n, [.30, .52], boom) + (rumb(1.0) + .30 * st(n, 80, 900)) * np.interp(t, [0, .3, .45, 5], [0, 0, 1, .6])
        if sh in ("rise", "spread"): return rumb(.7) + .24 * st(n, 60, 600) * slow(n, 1.2, .3)
        if sh in ("mis", "boy", "pine"): return sea(.09) + wind(.05) + rumb(.12)
        if sh.startswith("ship"): return sea(.24) + rumb(.18) + .10 * hits(n, np.arange(.3, d, 1.4), lambda: band(len(tt(.5)), 300, 2000) * np.hanning(len(tt(.5)))) + (.16 * hits(n, rng.uniform(0, d, int(d * 30)), lambda: band(len(tt(.05)), 700, 4000) * np.exp(-tt(.05) * 90)) if sh == "ship3" else 0)
        if sh in ("modern", "crater"): return wind(.16) + birds(.008)
        if sh.startswith("modnight"): return .07 * st(n, 70, 600) * slow(n, .5, .4) + sea(.05)
        if sh == "end": return wind(.18) + rumb(.18) * np.linspace(1, .1, n)
        return rumb(.8) + .30 * st(n, 60, 800) * slow(n, 1.4, .35) + (.7 * hits(n, rng.uniform(.2, d, 2), boom) if sh.startswith(("tall", "fail", "pdc")) else 0)
    if sc == "house":
        if sh.startswith("burnt"): return .05 * st(n, 80, 400) + .05 * hits(n, rng.uniform(0, d, int(d * 3)), lambda: band(len(tt(.05)), 900, 5000) * np.exp(-tt(.05) * 90))
        if sh in ("bakery", "put", "loaves"): return fireS(.24) + .04 * st(n, 200, 900)
        if sh == "jars": return rumb(.75) * np.interp(t, [0, .3, .6, 2.6, 3.4], [0, .2, 1, .8, .1]) + .5 * hits(n, rng.uniform(.4, 2.9, 26), lambda: band(len(tt(.06)), 1500, 5200) * np.exp(-tt(.06) * 80) * rng.uniform(.3, 1))
        if sh == "pum1": return wind(.35) + rumb(.12)
        if sh == "float": return .55 * hits(n, [.25, .63, 1.01, 1.39, 1.77], lambda: (lambda q: np.sin(2 * np.pi * np.cumsum(np.linspace(900, 420, len(q))) / SR) * np.exp(-q * 22) + .4 * band(len(q), 600, 3000) * np.exp(-q * 30))(tt(.28)))
        if sh == "letter": return .035 * st(n, 80, 400) + .05 * st(n, 2500, 8000) * (np.abs(slow(n, 5, 1)) - .8).clip(0) * 3
        if sh in ("coins", "earring"): return .05 * st(n, 100, 500) + .12 * st(n, 2500, 8000) * np.abs(np.sin(2 * np.pi * .41 * t)) ** 3 + .16 * hits(n, [.7, 2.1], clink)
        out_ = .30 if sh in ("cut", "push") else .13
        return out_ * (.35 * st(n, 500, 3200) * slow(n, 3, .3) + hits(n, rng.uniform(0, d, int(d * 40)), lambda: band(len(tt(.03)), 500, 3000) * np.exp(-tt(.03) * 140) * rng.uniform(.1, .7))) + rumb(.12) + (.6 * hits(n, np.arange(.5, d, 1.01), lambda: band(len(tt(.2)), 60, 500) * np.exp(-tt(.2) * 22)) if sh == "push" else 0)
    if sc == "cast":
        if sh in ("dig", "dig2"): return wind(.08) + birds(.02) + .40 * hits(n, np.arange(.55, d, 1.745), lambda: band(len(tt(.14)), 200, 2600) * np.exp(-tt(.14) * 30))
        if sh == "sec": return wind(.08) + birds(.02)
        if sh == "names": return wind(.10) + birds(.03)
        if sh == "fresco": return .05 * st(n, 90, 500) + .14 * st(n, 1800, 7000) * np.abs(np.sin(2 * np.pi * .6 * t)) ** 3
        if sh in ("pour",): return .05 * st(n, 90, 500) + .22 * st(n, 300, 1800) * slow(n, 5, .4)
        if sh == "clear": return .05 * st(n, 90, 500) + .30 * hits(n, rng.uniform(.2, d, int(d * 9)), lambda: band(len(tt(.10)), 300, 2600) * np.exp(-tt(.10) * 40) * rng.uniform(.2, 1))
        if sh == "dna": return .035 * tone(n, 110, ((1, 1), (1.5, .5), (2.01, .4))) * slow(n, .5, .3) + .04 * st(n, 200, 900)
        return .045 * tone(n, 55, ((1, 1), (1.5, .4))) * slow(n, .4, .3) + .05 * st(n, 80, 420)
    if sc == "dance":
        crowd_ = lambda a: a * st(n, 250, 1300) * slow(n, 4, .8) + a * .5 * hits(n, np.arange(.2, d, .55), lambda: band(len(tt(.05)), 150, 900) * np.exp(-tt(.05) * 60))
        stp = lambda k, a: a * hits(n, rng.uniform(0, d, int(d * k)), lambda: band(len(tt(.07)), 120, 1500) * np.exp(-tt(.07) * 60) * rng.uniform(.3, 1))
        drum = .55 * hits(n, np.arange(.1, d, .62), lambda: np.sin(2 * np.pi * 95 * tt(.25)) * np.exp(-tt(.25) * 16) + .25 * band(len(tt(.25)), 200, 1500) * np.exp(-tt(.25) * 40))
        if sh in ("first", "feet"): return wind(.07) + birds(.02) + stp(2.6, .5)
        if sh == "nights": return wind(.09) + fireS(.05) + stp(2.6, .5)
        if sh == "city": return wind(.10) + birds(.02) + crowd_(.02)
        if sh == "stage": return drum + stp(14, .3) + crowd_(.05)
        if sh in ("shoes", "empty"): return wind(.17)
        if sh == "last": return wind(.08) + fireS(.05) + stp(14, .25)
        return stp(45 if sh == "mass" else 24, .30) + crowd_(.08) + wind(.05)
    if sc == "nyos":
        crowd_ = lambda a: a * st(n, 250, 1300) * slow(n, 4, .8)
        ins = lambda a: a * st(n, 3800, 5600) * (.55 + .45 * np.sign(np.sin(2 * np.pi * 17 * t)) * .5) * slow(n, 1.5, .25)
        lap = lambda a: a * st(n, 180, 1500) * (.5 + .5 * np.sin(2 * np.pi * .42 * t)) ** 2 + a * .4 * st(n, 80, 400)
        jet_ = lambda a: a * (.6 * st(n, 700, 7000) + .5 * st(n, 200, 900)) * slow(n, 6, .25)
        flow = lambda a: a * (.8 * st(n, 28, 220) * slow(n, 1.3, .3) + .26 * st(n, 220, 1800) * slow(n, 1.8, .35))
        if sh in ("market", "before"): return crowd_(.13) + birds(.03) + wind(.05)
        if sh == "evening": return fireS(.22) + ins(.03) + crowd_(.03)
        if sh in ("nightv", "hear", "witness", "dark"): return ins(.055) + wind(.05) + (rumb(.35) * np.linspace(.3, 1, n) if sh != "nightv" else 0) + (lap(.10) if sh == "witness" else 0)
        if sh in ("lakenight", "night2"): return lap(.12) + ins(.03) + wind(.04)
        if sh == "ripple": return lap(.10) + rumb(.75) * np.interp(t, [0, .5, 1.5, 9], [0, .3, 1, 1])
        if sh == "rise": return ins(.02) + rumb(.55) + flow(.5) * np.linspace(.3, 1, n)
        if sh == "jet": return jet_(.34) + rumb(.7)
        if sh == "wave": return (.9 * st(n, 40, 500) + .35 * st(n, 500, 4000)) * np.interp(t, [0, 2.6, 4, 9], [.12, .8, .9, .5]) + rumb(.3)
        if sh in ("spill", "roll", "chase", "down", "hookgas", "thick"): return flow(.85) + wind(.06)
        if sh == "lamp": return ins(.02) + flow(.25) + .05 * st(n, 300, 2000) * np.interp(t, [0, 3, 3.3, 9], [1, 1, 0, 0])
        if sh in ("drown", "morn2"): return flow(.30)
        if sh in ("hookv", "huts", "still", "morn", "wake", "noon", "lost", "none", "none2", "cows", "low", "hush"): return wind(.10)
        if sh in ("high", "far", "count", "road", "redlake", "calm", "monoun", "mroad", "again"): return wind(.15)
        if sh == "herd": return wind(.08) + birds(.03) + .10 * hits(n, [.6, 1.5, 2.6], clink)
        if sh == "heli": return .55 * hits(n, np.arange(.02, d, .088), lambda: band(len(tt(.08)), 40, 420) * np.exp(-tt(.08) * 42)) + .10 * st(n, 300, 2400)
        if sh in ("camp", "level", "boat", "bottle", "live", "shore", "same", "raft"): return lap(.20) + wind(.05) + (.18 * st(n, 3000, 9000) * np.interp(t, [0, 1.3, 1.8, 9], [0, 0, 1, .7]) if sh == "bottle" else 0) + (birds(.02) if sh in ("live", "shore") else 0)
        if sh in ("fount", "watch"): return jet_(.22) + lap(.08)
        if sh in ("fhigh", "three", "safe", "back", "dam"): return jet_(.08) + wind(.09) + birds(.015)
        return wind(.12) + birds(.025)
    if sc == "deep":
        uw = lambda a: a * st(n, 40, 300) * slow(n, .7, .3)
        bb = lambda a, k: a * hits(n, rng.uniform(0, d, int(d * k)), lambda: (lambda q, f0: np.sin(2 * np.pi * np.cumsum(np.linspace(f0, f0 * 1.7, len(q))) / SR) * np.exp(-q * 38))(tt(.09), rng.uniform(260, 900)) * rng.uniform(.2, 1))
        fizz = lambda a: a * st(n, 3500, 11000) * slow(n, 9, .2)
        if sh in ("soda", "cap", "straw"): return fizz(.07) + bb(.05, 14)
        if sh == "pop": return fizz(.05) + .8 * hits(n, [.75], lambda: band(len(tt(.10)), 300, 3500) * np.exp(-tt(.10) * 40)) + .34 * st(n, 1500, 9000) * np.interp(t, [0, .75, .85, 3, 9], [0, 0, 1, .5, .3])
        if sh in ("co2", "three", "thousand"): return .04 * tone(n, 82, ((1, 1), (1.5, .4))) * slow(n, .5, .3)
        if sh == "heavy": return .05 * st(n, 150, 900) * slow(n, 1, .3)
        if sh in ("volc", "magma", "rise"): return rumb(.55) + .10 * st(n, 60, 500) * slow(n, 2, .5)
        if sh in ("start", "chain"): return uw(.3) + bb(.16, 40) + rumb(.4) * np.linspace(.3, 1, n)
        if sh == "burst": return rumb(.8) + .45 * st(n, 150, 2200) * slow(n, 3, .3)
        if sh == "slide": return uw(.22) + .5 * hits(n, rng.uniform(.6, min(d, 4), 26), lambda: band(len(tt(.22)), 60, 900) * np.exp(-tt(.22) * 18) * rng.uniform(.3, 1))
        if sh in ("lower", "pump", "self", "drain"): return uw(.22) + bb(.12, 26 if sh != "lower" else 5) + (.08 * st(n, 700, 6000) if sh in ("self", "drain") else 0)
        if sh in ("kivu", "kivu2"): return .10 * st(n, 180, 1200) * (.5 + .5 * np.sin(2 * np.pi * .4 * t)) ** 2 + .03 * st(n, 90, 500)
        return uw(.24) + bb(.07, 6)
    return np.zeros((2, n))
fd = int(.10 * SR)
for c in J:
    a = int(c["f"] / 30 * SR); n = int((c["n"] / 30) * SR) + fd; full = int((c["off"] + c["n"]) / 30 * SR) + fd + SR // 10
    x = np.broadcast_to(snd(c["id"], full, full / SR), (2, full)).copy()[:, int(c["off"] / 30 * SR):][:, :n]
    g = np.ones(x.shape[1]); g[:fd] = np.linspace(0, 1, fd); g[-fd:] = np.linspace(1, 0, fd); e = min(N, a + x.shape[1]); out[:, a:e] += (x * g)[:, :e - a]
out = np.tanh(out * .9) * .8; out = out[:, :int(dur * SR)]
w = wave.open("/tmp/amb.wav", "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out.T * 32767).astype("<i2").tobytes()); w.close()
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", "/tmp/amb.wav", str(D / "voice" / "amb.flac")], check=True); print("현장 소리", round(dur, 1), "초, 크기", round(float(np.sqrt((out ** 2).mean())), 3))
