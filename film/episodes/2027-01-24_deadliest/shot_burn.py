"""무엇이든 태우는 액체 (훅·2장). 기본: 유리컵·모래·석면판에 노르스름한 액체가 떨어지자(70/200/330) 흰보랏빛 불꽃이 폭발하듯 솟음. ash: 잿더미가 다시 타오름 / water: 불에 물을 붓자(240) 크게 터짐. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def build(s):
    md = "ash" if s.get("ash") else "water" if s.get("water") else "all"; P.reset(s); P.look(exposure=0.05, bloom=0.35); P.dark_world((0.006, 0.007, 0.01)); M = P.smats(); rnd = random.Random(5); L.box(12, 8, 0.2, loc=(0, 2, -0.1), mat=P.concrete("tb", (0.13, 0.13, 0.135), 1.5, 0.4).m); L.box(14, 0.2, 7, loc=(0, 5.5, 3), mat=P.concrete("wl", (0.1, 0.11, 0.12), 0.6, 0.3).m)
    sand = P.blob_mesh("sg", L.principled("sand", (0.62, 0.45, 0.25), rough=0.9), 1); ash = P.blob_mesh("ag", L.principled("ash", (0.3, 0.29, 0.28), rough=1), 1); X = dict(all=(-0.95, 0.0, 0.95), ash=(0,), water=(0,))[md]
    def pile(me, x, n, R, h, lo, hi):
        L.lathe([(0, h), (R * 0.35, h * 0.72), (R * 0.75, h * 0.25), (R, 0)], mat=me.materials[0], loc=(x, 0, 0), steps=48)
        for _ in range(n): a = rnd.uniform(0, 6.28); r = R * 1.12 * math.sqrt(rnd.random()); z = max(0, h * (1 - r / R)); q = rnd.uniform(lo, hi); P.inst(me, (x + r * math.cos(a), r * math.sin(a), z + q * 0.3), (q, q * rnd.uniform(0.6, 1), q * rnd.uniform(0.4, 0.9)), (rnd.uniform(0, 3), 0, rnd.uniform(0, 3)))
    gl = L.principled("gl", (0.9, 0.97, 1), rough=0.02, transm=1.0, ior=1.3); gls = None
    if md == "all":
        gls = L.lathe([(0, 0.01), (0.15, 0.01), (0.19, 0.44), (0.2, 0.44), (0.165, 0.0), (0, 0)], mat=gl, loc=(X[0], 0, 0), steps=72); gls.visible_shadow = False; pile(sand, X[1], 900, 0.3, 0.2, 0.006, 0.016); bd = L.box(0.5, 0.42, 0.12, loc=(X[2], 0, 0.06), mat=L.add_bump(L.principled("asb", (0.5, 0.52, 0.5), rough=1), "noise", 30, 0.8, 0.01), bevel=0.015); [L.box(0.5, 0.42, 0.016, loc=(X[2] + rnd.uniform(-0.02, 0.02), rnd.uniform(-0.02, 0.02), 0.13 + k * 0.018), mat=bd.data.materials[0], bevel=0.004) for k in range(4)]
    else: pile(ash, 0, 1500, 0.42, 0.2, 0.008, 0.035)
    FL, fm = P.flames(34 * len(X) if md == "all" else 60, 1.25, P.VIOLET); lt = [P.point(f"f{k}", (x, -0.15, 0.55), 0, (0.95, 0.65, 0.9), 0.15) for k, x in enumerate(X)]; em = P.spray(420, L.glow("em", (1, 0.62, 0.35), 9), rnd, 0.0035, 0.009, 1); dm = L.principled("clf", (0.75, 0.85, 0.3), rough=0.03, transm=0.4, coat=1, emit=(0.7, 0.9, 0.2), estr=0.3); DR = [[L.sphere(0.024, mat=dm, seg=24) for _ in range(3)] for _ in X]; tb = [L.cyl(0.03, 0.9, loc=(x, 0, 1.95), mat=M["steel"], verts=28) for x in X] if md != "water" else []; T = dict(all=(70, 200, 330), ash=(110,), water=(-200,))[md]; W = None
    if md == "water": W = P.spray(700, L.principled("wt", (0.8, 0.93, 1), rough=0.03, transm=0.7, ior=1.33), rnd, 0.012, 0.035, 2); sv = P.fume("stm", (0.9, 0.92, 0.95), 0.5, 2.0, 0.25); sb = L.sphere(1, mat=sv.m, seg=18); sb.visible_shadow = False; bl = P.point("blast", (0, -0.3, 0.9), 0, (1, 0.85, 0.7), 0.3)
    L.area("k", (-3, -3.5, 3.5), (0, 0, 0.3), 90, 1.4, (0.75, 0.85, 1)); L.area("r", (3, 2.5, 2.2), (0, 0, 0.3), 80, 1.4, (1, 0.7, 0.5)); cam = L.camera((0, 0, 0), (0, 0, 0), lens=38); P.portrait_lens(cam, s, 0.72 if md != "all" else 0.6)

    def update(f):
        c_ = bpy.context.scene.cycles; c_.transparent_max_bounces = 40; c_.transmission_bounces = 6; t = f / 719.0; e = sm(t); fm.t.nodes["tm"].outputs[0].default_value = f * 0.05; bo = 0.0
        if md == "water": bo = math.exp(-max(0, f - 262) / 26.0) * (f > 256); q = max(0.0, f - 262)
        for k, x in enumerate(X):
            on = sm((f - T[k]) / 14); a = on * (0.75 + 0.25 * math.sin(f * 0.9 + k * 2) * math.sin(f * 0.37 + k)) * (1.35 - 0.35 * sm((f - T[k]) / 90)); a *= (1 + 2.0 * bo) if md == "water" else 1; lt[k].data.energy = 60 * a
            for i, o in enumerate(DR[k]): u = (f - (T[k] - 26 + i * 40)) / 26.0; o.hide_render = not 0 <= u <= 1 or md == "water"; o.location = (x, 0, 1.5 - 1.3 * u * u)
            m = len(FL) // len(X)
            for i in range(m): o, r1, r2, r3 = FL[k * m + i]; rr = (0.24 if md == "all" else 0.34) * math.sqrt(r1); th = r2 * 6.28; h = (0.3 + 0.55 * r3) * (1.25 - rr * 1.8) * a * (0.85 + 0.15 * math.sin(f * 0.5 + i)); o.hide_render = a < 0.03; o.location = (x + rr * math.cos(th), rr * math.sin(th), 0.03); o.scale = (0.17 + 0.16 * r3, 0.17 + 0.16 * r3, max(0.01, h))
        for i, (o, a, b, c, d) in enumerate(em):
            k = i % len(X); u = (f * 0.016 * (0.6 + a) + b) % 1; on = f > T[k] + 6; th = 6.28 * c; v = 0.45 + 0.8 * d + (1.6 * bo if md == "water" else 0); o.hide_render = not on or u > 0.9; o.location = (X[k] + v * 0.55 * u * math.cos(th), v * 0.55 * u * math.sin(th), 0.12 + 1.5 * v * u - 0.5 * u * u)
        if gls: ml = sm((f - 95) / 240); gls.scale = (1 + 0.28 * ml, 1 + 0.28 * ml, 1 - 0.75 * ml)
        if W:
            for i, (o, a, b, c, d) in enumerate(W):
                u = (f - 200 - 50 * b) / 34.0
                if q <= 0: o.hide_render = not 0 <= u <= 1; o.location = (0.8 - 0.8 * u + (a - 0.5) * 0.12, (c - 0.5) * 0.14, 1.75 - 1.6 * u * u + 0.12 * u)
                else: r = q / 24.0 * (0.8 + 0.5 * a); th = 6.28 * c; ph = 0.25 + 1.1 * d; sp = 3.4 * (0.4 + a); o.hide_render = False; o.location = (sp * r * math.cos(ph) * math.cos(th), sp * r * math.cos(ph) * math.sin(th), max(0.01, 0.2 + sp * r * math.sin(ph) - 1.9 * r * r))
            bl.data.energy = 1300 * bo; w = 1 - math.exp(-q / 40.0); sb.hide_render = q <= 1; sb.location = (0, 0, 0.5 + 0.8 * w); sb.scale = (0.2 + 1.5 * w, 0.2 + 1.5 * w, 0.2 + 1.3 * w); sv.t.nodes["dens"].inputs[1].default_value = 0.5 * (1 - 0.7 * sm(q / 260)); sv.t.nodes["mp"].inputs["Location"].default_value = (0, 0, -f * 0.01)
        sh = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * 0.05 * bo
        if md == "all": x = -0.95 + 1.9 * sm((f - 120) / 330); L.aim(cam, Vector((x * 0.75 - 0.2, -2.5 - 0.7 * sm((f - 420) / 260), 0.72 + 0.2 * e)), Vector((x * 0.85 * (1 - 0.8 * sm((f - 450) / 230)), 0, 0.38)))
        else: a = -1.95 + 0.7 * e; R = 2.5 - 0.5 * e + (1.2 * sm((f - 258) / 30) if md == "water" else 0); L.aim(cam, Vector((R * math.cos(a), R * math.sin(a), 0.75)) + sh, Vector((0, 0, 0.42)))
    return P.at720(update, s)
