"""병원 복도 (2장): 길고 어두운 복도, 천장 등이 띄엄띄엄. 흰 가운 의사가 팔에 노란 관을 매단 채 비틀거리며 카메라 쪽으로 걸어옴. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def build(s):
    P.reset(s); P.look(exposure=0.35, bloom=0.6); P.dark_world((0.002, 0.003, 0.006)); M = P.smats(); wh = P.cloth("wh2", (0.8, 0.82, 0.84)); up = L.add_bump(L.principled("up", (0.55, 0.53, 0.45), rough=0.8), "noise", 5, 0.2, 0.02); lo = P.panel("low", (0.12, 0.26, 0.22), 3.0); fl = L.principled("floor", (0.1, 0.09, 0.075), rough=0.13); L.add_bump(fl, "noise", 3, 0.05, 0.01)
    L.box(2.8, 44, 0.1, loc=(0, 18, -0.05), mat=fl); L.box(2.8, 44, 0.1, loc=(0, 18, 3.05), mat=up)
    for sx in (-1, 1):
        L.box(0.1, 44, 1.9, loc=(sx * 1.4, 18, 2.15), mat=up); L.box(0.12, 44, 1.2, loc=(sx * 1.4, 18, 0.6), mat=lo); L.box(0.05, 44, 0.06, loc=(sx * 1.33, 18, 1.22), mat=M["dark"])
        for k in range(8): L.box(0.08, 1.0, 2.1, loc=(sx * 1.36, 1.5 + k * 4.4 + (sx > 0) * 1.6, 1.05), mat=L.principled(f"door{k}{sx}", (0.3, 0.17, 0.08), rough=0.45), bevel=0.02); L.sphere(0.035, loc=(sx * 1.29, 1.12 + k * 4.4 + (sx > 0) * 1.6, 1.05), mat=M["steel"], seg=16)
    LT = []
    for k in range(9): y = 0.5 + k * 4.2; L.lathe([(0, 0.12), (0.2, 0.05), (0.24, 0)], mat=M["dark"], loc=(0, y, 2.78), steps=40); b = L.sphere(0.075, loc=(0, y, 2.77), mat=L.glow(f"b{k}", (1, 0.8, 0.5), 14), seg=20); LT.append((P.point(f"p{k}", (0, y, 2.62), 42, (1, 0.78, 0.5), 0.08), b, k))
    L.box(2.0, 0.05, 2.4, loc=(0, 38.8, 1.3), mat=L.glow("end", (0.5, 0.7, 1), 1.0)); g, J = P.figure(wh, M["skin"], "cap", wh, None, M["boot"], None, "doc"); cm = L.principled("cat", (0.95, 0.6, 0.15), rough=0.35, emit=(1, 0.5, 0.1), estr=0.9); st = {}
    tb = P.tether(lambda u, f: tuple(st["a"].lerp(st["b"], min(1, u * 2)) + Vector((0, -0.03 * math.sin(math.pi * min(1, 2 * u)), 0.0)) + (Vector((0.05 * math.sin(f * 0.13 + u * 5) * (u - 0.5) * 2, 0.03 * math.sin(f * 0.1), -1.15 * (u - 0.5))) if u > 0.5 else Vector((0, 0, 0)))), cm, 0.0085, 40, "cat"); cam = L.camera((0, 0, 0), (0, 0, 0), lens=36, fstop=2.8, focus=4); P.portrait_lens(cam, s, 0.72)

    def update(f):
        t = f / 719.0; e = sm(t); ph = f * 0.075; y = 12.5 - 8.2 * t; P.walk(J, ph, 0.42); g.location = (0.09 * math.sin(ph * 0.5), y, 0.95 - 0.02 + 0.022 * abs(math.cos(ph))); g.rotation_euler = (-0.05, 0.05 * math.sin(ph), 0.06 * math.sin(ph)); P.pose(J, sl=(-0.55, -0.1, 0.1), el=(-0.95, 0, -0.1), sr=(-0.5, 0.05, -0.35), er=(-1.25, 0, -0.65), neck=(-0.28, 0, 0.2 + 0.05 * math.sin(ph))); bpy.context.view_layer.update(); st["a"] = J["el"].matrix_world @ Vector((0, -0.05, 0.0)); st["b"] = J["er"].matrix_world @ Vector((0, -0.05, -0.36)); tb(f)
        for l, b, k in LT: q = 1.0 if k != 2 else (0.15 if math.sin(f * 0.9) * math.sin(f * 0.23) > 0.25 else 1.0); l.data.energy = 42 * q; b.scale = (q, q, q)
        cp = Vector((-0.55 + 0.5 * e, -0.2 + 0.2 * e, 1.15 + 0.25 * e)); tg = Vector((0, y, 1.2)); L.aim(cam, cp, tg); cam.data.dof.focus_distance = (cp - tg).length
    return P.at720(update, s)
