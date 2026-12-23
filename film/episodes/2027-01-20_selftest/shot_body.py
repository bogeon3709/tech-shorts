"""팔에서 심장까지 (2장): 비치는 푸른 사람 몸, 붉은 심장이 뜀. 팔꿈치에서 노란 관이 혈관을 따라 어깨를 지나 심장까지 65cm 올라감. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def build(s):
    P.reset(s); P.look(exposure=0.1, bloom=0.8); P.dark_world((0.001, 0.004, 0.01)); H = P.holo("body", (0.16, 0.5, 1.0), 0.75, 2.0); g, J = P.figure(H.m, H.m, "none", glove=H.m, boots=H.m); P.pose(J, sr=(0, -1.15, 0), er=(-0.35, -0.2, 0), sl=(0, 0.3, 0), el=(-0.2, 0, 0), hl=(0, -0.06, 0), hr=(0, 0.06, 0)); bpy.context.view_layer.update(); W = lambda n, z=0.0, y=0.0: J[n].matrix_world @ Vector((0, y, z))
    vm = P.holo("vein", (1.0, 0.1, 0.06), 1.1, 0.4); el, sh, wr = W("er", 0.02), W("sr", 0.0), W("er", -0.25); hc = Vector((0.035, -0.02, 0.33))
    arm = [wr, el, el.lerp(sh, 0.5) + Vector((0, -0.02, -0.02)), sh + Vector((-0.02, -0.01, -0.03)), Vector((0.1, -0.03, 0.47)), Vector((0.02, -0.02, 0.44)), Vector((0.0, -0.02, 0.36))]; L.curve_tube(arm, radius=0.011, mat=vm.m)
    for pts in ([(-0.02, -0.02, 0.3), (-0.02, 0.02, 0.0), (-0.09, 0, -0.1), (-0.11, 0, -0.5), (-0.12, 0, -0.85)], [(0.0, -0.02, 0.3), (0.02, 0.02, 0.0), (0.09, 0, -0.1), (0.11, 0, -0.5), (0.12, 0, -0.85)], [(0.0, -0.02, 0.44), (-0.1, -0.03, 0.47), (-0.2, 0, 0.45), tuple(W("el", 0.0)), tuple(W("el", -0.25))], [(0.03, -0.02, 0.44), (0.035, -0.02, 0.6), (0.04, 0, 0.75)], [(-0.02, -0.02, 0.44), (-0.03, -0.02, 0.6), (-0.04, 0, 0.75)]): L.curve_tube([Vector(p) for p in pts], radius=0.0075, mat=vm.m)
    ht, beat, _ = P.heart("ht"); hr = L.empty("hroot", hc); ht.parent = hr; hr.scale = (0.062,) * 3; P.point("hl", (0.05, -0.35, 0.45), 2.2, (1, 0.5, 0.4), 0.05); P.point("hl2", (-0.2, -0.3, 0.3), 1.2, (0.6, 0.7, 1), 0.05)
    path = arm[1:]; q = L.curve_tube(path, radius=0.0062, mat=L.glow("cat", (1.0, 0.72, 0.2), 7)); q.data.bevel_factor_mapping_end = "SPLINE"; tip = L.sphere(0.012, mat=L.glow("tip", (1, 0.9, 0.6), 22), seg=20); ex = L.curve_tube([el, el + Vector((0.05, -0.1, -0.06)), el + Vector((0.1, -0.13, -0.25)), el + Vector((0.06, -0.1, -0.5))], radius=0.0062, mat=L.principled("ex", (0.8, 0.5, 0.15), rough=0.4, emit=(1, 0.6, 0.2), estr=0.8))
    rg = [L.torus(0.62, 0.0022, loc=(0, 0, 0), mat=L.glow("ring", (0.2, 0.6, 1), 2.2), seg=120) for _ in range(3)]; cam = L.camera((0, 0, 0), (0, 0, 0), lens=40); P.portrait_lens(cam, s, 0.62); V = [Vector(p) for p in path]

    def update(f):
        t = f / 719.0; beat(f); u = 0.02 + 0.98 * sm((f - 60) / 560); q.data.bevel_factor_end = u; x = u * (len(V) - 1); i = min(len(V) - 2, int(x)); w = x - i; p0, p1, p2, p3 = V[max(0, i - 1)], V[i], V[i + 1], V[min(len(V) - 1, i + 2)]; pt = 0.5 * ((2 * p1) + (p2 - p0) * w + (2 * p0 - 5 * p1 + 4 * p2 - p3) * w * w + (3 * p1 - p0 - 3 * p2 + p3) * w ** 3); tip.location = pt; k = 1 + 0.25 * math.sin(f * 0.25); tip.scale = (k, k, k)
        for i, o in enumerate(rg): o.location = (0, 0, -0.9 + 1.7 * ((f * 0.0022 + i / 3) % 1))
        e = sm(t); a = -1.9 + 0.65 * e; R = 2.5 - 1.05 * e; tg = Vector((0.16, 0, 0.22)).lerp(pt.lerp(hc, 0.5), 0.35 + 0.65 * e); L.aim(cam, tg + Vector((R * math.cos(a), R * math.sin(a), 0.22)), tg)
    return P.at720(update, s)
