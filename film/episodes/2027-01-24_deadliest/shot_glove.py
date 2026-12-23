"""장갑 위 두 방울 (훅·3장): 어두운 실험대, 라텍스 장갑 낀 손등 위로 은빛 도는 맑은 방울 두 개가 톡톡 떨어짐(120, 260). soak: 장갑을 잘라 본 확대 단면 — 방울 속 알갱이들이 고무 층을 그대로 지나 살갗으로 스며듦. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def build(s):
    sk = s.get("soak"); P.reset(s); P.look(exposure=0.1, bloom=0.4); M = P.smats(); rnd = random.Random(3)
    if sk:
        P.dark_world((0.01, 0.012, 0.018)); lat = L.add_bump(L.principled("lat", (0.85, 0.76, 0.55), rough=0.4, coat=0.3, sss=0.2), "noise", 3, 0.4, 0.05); L.box(12, 4, 0.7, loc=(0, 2, 0.35), mat=lat, bevel=0.03); fl = P.flesh("fl", (0.7, 0.3, 0.22), (0.85, 0.48, 0.36), 0.9, 0.5, 0.1, 0.45, 0.3); L.box(12, 4, 2.6, loc=(0, 2, -1.42), mat=fl.m, bevel=0.03); L.box(12, 4, 0.3, loc=(0, 1.99, -0.27), mat=L.add_bump(L.principled("epi", (0.82, 0.55, 0.42), rough=0.5), "noise", 4, 0.5, 0.05)); [L.curve_tube([(-6, 0.0, z), (-3, -0.03, z + 0.25 * rnd.uniform(-1, 1)), (0, 0, z + 0.3 * rnd.uniform(-1, 1)), (3, -0.03, z + 0.25 * rnd.uniform(-1, 1)), (6, 0, z)], radius=0.07, mat=L.principled(f"ves{z}", c, rough=0.3, coat=0.5)) for z, c in ((-1.4, (0.7, 0.05, 0.04)), (-2.0, (0.12, 0.12, 0.45)))]
        dm = L.principled("dmm", (0.75, 0.82, 0.88), rough=0.03, transm=0.75, ior=1.3, coat=1); dp = L.sphere(1, loc=(0, 0.6, 0.72), mat=dm, seg=96); ml = L.principled("mol", (0.75, 0.8, 0.86), metal=1, rough=0.12, emit=(0.5, 0.75, 1), estr=0.35); me = P.blob_mesh("ml", ml, 2); sm_ = P.blob_mesh("ms", L.principled("mc", (0.12, 0.13, 0.15), rough=0.3, coat=0.5), 2); MO = []
        for _ in range(300): g = L.empty("m"); P.inst(me, (0, 0, 0), 0.055, parent=g); [P.inst(sm_, (x, 0, 0), 0.032, parent=g) for x in (-0.075, 0.075)]; MO.append((g, rnd.gauss(0, 0.62), rnd.uniform(0, 0.9), rnd.random(), rnd.uniform(0.6, 1.3), rnd.uniform(0, 6)))
        L.area("k", (-4, -6, 5), (0, 0, 0), 520, 3, (1, 0.95, 0.88)); L.area("r", (4, -3, 1), (0, 0, -0.5), 180, 2.5, (0.5, 0.7, 1)); cam = L.camera((0, 0, 0), (0, 0, 0), lens=42); P.portrait_lens(cam, s, 0.7)

        def update(f):
            t = f / 719.0; e = sm(t); k = 1 - 0.72 * sm((f - 80) / 600); dp.scale = (1.25 * (0.8 + 0.2 * k), 0.95, 0.72 * k)
            for g, x, y, d, v, ph in MO: u = max(0.0, (f - 60 - 330 * d) * 0.0052 * v); z = 0.72 + 0.35 * k * d if u <= 0 else 0.72 - 2.6 * min(1, u) ** 0.9; q = 0.07 * math.sin(f * 0.13 + ph); g.location = (x * (1 + 0.55 * min(1, u)) + q, -0.02 - 0.06 * y, max(-1.45, z) + 0.05 * math.cos(f * 0.11 + ph)); g.hide_render = u <= 0; g.rotation_euler = (f * 0.03 * v + ph, f * 0.02 + ph, ph); [setattr(c, "hide_render", u <= 0) for c in g.children]
            L.aim(cam, Vector((-1.8 + 2.2 * e, -7.6 + 1.6 * e, 1.7 - 1.3 * e)), Vector((0, 0.2, 0.35 - 0.75 * e)))
        return P.at720(update, s)
    L.world("studio_small_09", 0.25, 0.7, bg=(0.008, 0.012, 0.016)); gm = P.flesh("latex", (0.86, 0.8, 0.62), (0.9, 0.85, 0.7), 1.6, 0.3, 0.02, 0.42, 0.35).m; E = lambda c, r, z=(1, 1, 1): dict(type="ELLIPSOID", co=c, r=r, size=z); els = [E((x, y, 0), 0.5, (1, 1, 0.62)) for x in (-0.3, 0, 0.3) for y in (-0.45, -0.1, 0.25)]
    FN = [(-0.45, 0.45, 1.25, 0.215, 0.17), (-0.15, 0.55, 1.5, 0.225, 0.05), (0.16, 0.53, 1.38, 0.22, -0.05), (0.44, 0.4, 1.1, 0.19, -0.18)]
    for x, y, ln, r, sp in FN: els += [E((x - math.sin(sp) * ln * u, y + math.cos(sp) * ln * u, 0.04 + 0.12 * math.sin(u * 2.6)), r * (1 - 0.12 * u)) for u in np.linspace(0, 1, 10)]
    els += [E((-0.55 - 0.42 * u, -0.35 + 0.65 * u, -0.05), 0.29 * (1 - 0.12 * u)) for u in np.linspace(0, 1, 8)] + [E((0.02 * k, -0.7 - 0.16 * k, 0), 0.42, (1, 1, 0.8)) for k in range(5)]; h = L.metaball_mesh("hand", els, resolution=0.03, threshold=0.5, mat=gm); L.torus(0.36, 0.03, loc=(0.06, -1.36, 0), rot=(math.pi / 2, 0, 0), mat=gm, seg=64).scale = (1, 0.82, 1); L.lathe([(0.42, 0), (0.55, 1.6)], mat=P.cloth("ct", (0.8, 0.82, 0.84)), loc=(0.07, -1.3, 0), rot=(math.pi / 2, 0, 0), steps=56); L.box(14, 10, 0.2, loc=(0, 0, -0.62), mat=L.principled("bn", (0.03, 0.04, 0.05), rough=0.2, coat=0.5)); HV = [v.co.copy() for v in h.data.vertices]; top = lambda x, y: Vector((x, y, max(v.z for v in HV if abs(v.x - x) < 0.05 and abs(v.y - y) < 0.05)))
    dm = L.principled("dmm", (0.72, 0.78, 0.84), rough=0.04, metal=0.9, coat=1); T = (120, 260); PT = [top(-0.12, 0.05), top(0.16, -0.14)]; DR = [L.sphere(1, mat=dm, seg=64) for _ in PT]; sp_ = [P.spray(26, dm, rnd, 0.008, 0.02, 2) for _ in PT]; pip = L.lathe([(0.02, 0), (0.028, 0.35), (0.06, 0.6), (0.06, 1.8)], mat=L.principled("pip", (0.9, 0.95, 1), rough=0.03, transm=0.8, ior=1.2), steps=40); L.area("k", (-2.5, -2.5, 3.5), (0, 0, 0), 130, 1.4, (1, 0.95, 0.86)); L.area("r", (3, 2.5, 1.6), (0, 0, 0), 150, 1.4, (0.45, 0.7, 1)); cam = L.camera((0, 0, 0), (0, 0, 0), lens=55, fstop=3.2, focus=3); P.portrait_lens(cam, s, 0.7)

    def update(f):
        c_ = bpy.context.scene.cycles; c_.transmission_bounces = 6; c_.max_bounces = 8; t = f / 719.0; e = sm(t); x = PT[0].lerp(PT[1], sm((f - 160) / 70)); pip.location = Vector((x[0], x[1], 1.25 + 1.4 * sm((f - 330) / 120)))
        for i, (o, p) in enumerate(zip(DR, PT)):
            u = (f - T[i]) / 16.0; g = sm((f - T[i] + 60) / 55)
            if u < 0: o.location = Vector((p[0], p[1], 1.25 - 0.05 * g)); o.scale = (0.045 * g + 0.001,) * 3
            elif u < 1: o.location = Vector((p[0], p[1], 1.2 - (1.2 - p[2]) * u * u)); o.scale = (0.043, 0.043, 0.055)
            else: q = f - T[i] - 16; w = math.exp(-q / 22.0) * math.cos(q * 0.45); o.location = Vector(p) + Vector((0, 0, 0.012)); o.scale = (0.098 * (1 + 0.3 * w), 0.098 * (1 + 0.3 * w), 0.05 * (1 - 0.35 * w))
            for (b, a1, b1, c1, d1) in sp_[i]: v = (f - T[i] - 16) / 24.0; b.hide_render = v <= 0 or v > 0.9; th = b1 * 6.28; b.location = Vector(p) + Vector((0.4 * v * (0.4 + a1) * math.cos(th), 0.4 * v * (0.4 + a1) * math.sin(th), 0.02 + 0.8 * (0.3 + c1) * v - 1.4 * v * v))
        a = -1.95 + 0.85 * e; R = 3.6 - 1.5 * e; tg = Vector((0.02, -0.02 + 0.12 * (1 - e), 0.32)); cp = tg + Vector((R * math.cos(a), R * math.sin(a), 1.35 - 0.6 * e)); L.aim(cam, cp, tg); cam.data.dof.focus_distance = (cp - tg).length
    return P.at720(update, s)
