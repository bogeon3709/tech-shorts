"""나사 모양 세균 (훅·3장): 어둑한 초록 액체 속, 꼬인 몸의 세균들이 꼬리를 돌리며 헤엄침. drill: 큰 한 마리가 분홍 점막을 돌며 파고듦 / die: 약 알갱이가 쏟아지고 세균들이 부서져 사라짐. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def build(s):
    dl, di = s.get("drill"), s.get("die"); P.reset(s); P.look(exposure=0.15, bloom=0.6); P.dark_world((0.006, 0.022, 0.018) if not dl else (0.03, 0.008, 0.008)); rnd = random.Random(21)
    bm = P.flesh("bug", (0.22, 0.42, 0.08), (0.62, 0.72, 0.16), 2.4, 0.5, 0.05, 0.35, 0.6, (0.4, 0.9, 0.1), 0.07); A, F = P.bug_mesh(bm.m, L.principled("fl", (0.7, 0.85, 0.4), rough=0.35, emit=(0.5, 0.9, 0.2), estr=0.15)); BG = []
    for k in range(46 if not dl else 16):
        g = L.empty("b"); P.inst(A, (0, 0, 0), 1, parent=g); P.inst(F, (0, 0, 0), 1, parent=g); d = Vector((rnd.uniform(-1, 1), rnd.uniform(-0.5, 0.5), rnd.uniform(-0.5, 0.5))).normalized() if not dl else Vector((rnd.uniform(-0.4, 0.4), rnd.uniform(-0.4, 0.4), -1)).normalized(); q = rnd.uniform(0.45, 0.8); g.scale = (q, q, q)
        p = Vector((rnd.uniform(-9, 9), rnd.uniform(1.5, 16), rnd.uniform(-5, 5))) if not dl else Vector((rnd.choice((-1, 1)) * rnd.uniform(2.2, 9), rnd.uniform(-0.5, 10), rnd.uniform(-0.4, 3.5))); BG.append((g, p, d, rnd.uniform(0.6, 1.4), rnd.uniform(0, 6), q))
    big = L.empty("big"); P.inst(A, (0, 0, 0), 1, parent=big); P.inst(F, (0, 0, 0), 1, parent=big); dst = P.spray(500, L.principled("mo", (0.7, 0.9, 0.5), rough=0.5, emit=(0.5, 0.9, 0.3), estr=0.6), rnd, 0.008, 0.028, 1); fr = []
    if dl:
        n = 260; X, Y = np.meshgrid(np.linspace(-13, 13, n), np.linspace(-13, 13, n)); fb = P.fbm(n, 6, 3, 7); hump = np.abs(np.sin(X * 0.55 + 2.2 * P.fbm(n, 4, 9, 3))) ** 0.7; H0 = 0.9 * hump + 0.5 * fb - 1.2; wl = P.flesh("muc", (0.7, 0.16, 0.13), (0.88, 0.4, 0.32), 0.7, 0.5, 0.12, 0.22, 1.0, (1, 0.12, 0.05), 0.05); ter, idx = P.heightfield(H0.astype(np.float32), 26, loc=(0, 5, 0), mat=wl.m); r = np.hypot(X - 0.2, Y + 4.4); goo = P.spray(260, wl.m, rnd, 0.02, 0.1, 2)
    if di: pm = L.principled("gr", (0.95, 0.96, 1.0), rough=0.4, emit=(0.6, 0.8, 1), estr=0.9); fr = P.spray(700, pm, rnd, 0.03, 0.1, 2); sh = P.spray(900, bm.m, rnd, 0.03, 0.12, 2)
    L.area("k", (-5, -5, 6), (0, 3, 0), 700, 3, (1, 0.96, 0.85)); L.area("r", (6, 9, 3), (0, 3, 0), 1100, 3, (0.35, 0.8, 0.7) if not dl else (1, 0.5, 0.4)); L.area("u", (2, -2, -7 if not dl else 5), (0, 3, 0), 200, 4, (0.3, 0.7, 0.4)); cam = L.camera((0, 0, 0), (0, 1, 0), lens=34, fstop=2.0, focus=6); P.portrait_lens(cam, s, 0.75)

    def update(f):
        t = f / 719.0; e = sm(t); dead = lambda j: sm((f - 170 - 60 * j) / 120) if di else 0.0
        for i, (g, p, d, v, ph, q) in enumerate(BG):
            w = p + d * ((f * 0.011 * v + 4) % 8 - 4) * (1 if not dl else 0.35) + Vector((0, 0, 0.12 * math.sin(f * 0.05 + ph))); g.location = w; g.rotation_euler = d.to_track_quat("X", "Z").to_euler(); g.rotation_euler.rotate_axis("X", f * 0.16 * v + ph); k = 1 - dead(ph); g.scale = (q * k + 0.001,) * 3; g.hide_render = k < 0.03 or w.y < 1.0 and not dl
        if dl:
            u = sm((f - 40) / 560); big.location = (0.2, 0.6, 2.5 - 2.6 * u); d = Vector((0.12, 0.1, -1)); big.scale = (1.15,) * 3; hole = -1.5 * sm((f - 170) / 260) * np.exp(-(r / 0.62) ** 2) + 0.55 * sm((f - 150) / 200) * np.exp(-((r - 1.15) / 0.42) ** 2); P.set_heights(ter, idx, (H0 + hole + 0.05 * np.sin(r * 5 - f * 0.12) * np.exp(-r * 0.4)).astype(np.float32))
            for o, a, b, c, dd in goo: q = (f * 0.014 * (0.6 + a) + b) % 1; th = 6.283 * c + f * 0.03; rr = 0.5 + 1.5 * q * (0.4 + dd); o.location = (0.2 + rr * math.cos(th), 0.6 + rr * math.sin(th), 0.1 + 2.2 * q * (0.4 + a) - 2.0 * q * q); o.hide_render = f < 160 + 150 * a
        else: d = Vector((1, 0.12, 0.1)); big.location = (-2.6 + 4.0 * t, 1.0, -0.1 + 0.15 * math.sin(f * 0.03)); k = 1.1 * (1 - dead(2.0)); big.scale = (k + 0.001,) * 3; big.hide_render = k < 0.03
        big.rotation_euler = d.to_track_quat("X", "Z").to_euler(); big.rotation_euler.rotate_axis("X", f * 0.15)
        for o, a, b, c, dd in dst: o.location = ((a - 0.5) * 16, -2 + b * 12, ((c + f * 0.0005 * (0.5 + dd)) % 1 - 0.5) * 9)
        for o, a, b, c, dd in fr: u = max(0.0, f - 60 - 90 * a) * 0.018; o.location = ((b - 0.5) * 13, -1.5 + 11 * c, 6.5 - u * (1.2 + dd) - 0.3 * math.sin(u + a * 9)); o.hide_render = u <= 0
        if di:
            for i, (o, a, b, c, dd) in enumerate(sh):
                j = i % (len(BG) + 1); src = big.location if j == len(BG) else BG[j][0].location; ph = 2.0 if j == len(BG) else BG[j][4]; u = max(0.0, (f - 190 - 60 * ph) / 240.0); o.hide_render = u <= 0 or u > 1; o.location = Vector(src) + Vector((a - 0.5, b - 0.5, c - 0.5)) * (0.9 + 3.4 * u); q = (0.03 + 0.08 * dd) * (1 - u) + 0.001; o.scale = (q, q, q)
        cp = Vector((-1.4 + 1.8 * e, -5.6 + 1.2 * e, 0.7 - 0.3 * e)) if not dl else Vector((-2.6 + 2.0 * e, -5.0 + 1.0 * e, 2.5 - 0.3 * e)); tg = Vector((-0.5 + 1.0 * e, 1.0, 0.0)) if not dl else Vector((0.2, 0.6, 0.75 - 0.25 * e)); L.aim(cam, cp, tg); cam.data.dof.focus_distance = (cp - Vector(big.location)).length - 0.3
    return P.at720(update, s)
