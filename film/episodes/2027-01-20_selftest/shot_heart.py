"""뛰는 심장 (훅·2장). tube: 위쪽 큰 혈관으로 가느다란 관이 내려와 심장 안으로 들어감 (심장이 비침). 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def build(s):
    tb = s.get("tube"); P.reset(s); P.look(exposure=0.2, bloom=0.6); P.dark_world((0.012, 0.004, 0.006)); rnd = random.Random(2); L.area("key", (-3.5, -4, 3.5), (0, 0, 0), 420, 2.0, (1, 0.86, 0.78)); L.area("rim", (3.5, 3.5, 1.5), (0, 0, 0), 520, 2.0, (0.45, 0.6, 1)); L.area("fill", (2, -4, -2.5), (0, 0, 0), 90, 3.0, (1, 0.4, 0.3))
    gh = P.holo("gh", (1.0, 0.22, 0.16), 1.5, 1.3) if tb else None; g, beat, hm = P.heart("heart", gh)
    if tb:
        pts = [(-0.46, 0.05, 2.6), (-0.47, 0.05, 1.9), (-0.52, 0.02, 0.9), (-0.55, 0.0, 0.35), (-0.45, -0.06, 0.02), (-0.2, -0.12, -0.12)]; q = L.curve_tube([Vector(p) for p in pts], radius=0.05, mat=L.principled("cat", (0.95, 0.78, 0.35), rough=0.3, emit=(1, 0.7, 0.2), estr=1.6)); q.data.bevel_factor_mapping_end = "SPLINE"; tip = L.sphere(0.075, mat=L.glow("tip", (1, 0.85, 0.45), 9), seg=24); tl = P.point("tl", (0, 0, 0), 14, (1, 0.7, 0.35), 0.05); V = [Vector(p) for p in pts]
    fl = P.spray(130, L.principled("mo", (1, 0.5, 0.4), rough=0.5, emit=(1, 0.35, 0.25), estr=1.2), rnd, 0.005, 0.014, 1); cam = L.camera((0, 0, 0), (0, 0, 0), lens=48, fstop=2.8, focus=5); P.portrait_lens(cam, s, 0.72)

    def update(f):
        t = f / 719.0; e = sm(t); k = beat(f); g.rotation_euler = (0.06, 0.1, -0.35 + 0.6 * t)
        if tb:
            u = 0.12 + 0.88 * sm(f / 560); q.data.bevel_factor_end = u; bpy.context.view_layer.update(); sp = q.data.splines[0]; bp = [Vector(p) for p in __import__("mathutils").geometry.interpolate_bezier(*[Vector((0, 0, 0))] * 4, 2)] if 0 else None
            x = u * (len(V) - 1); i = min(len(V) - 2, int(x)); w = x - i; p0, p1 = V[max(0, i - 1)], V[i]; p2, p3 = V[i + 1], V[min(len(V) - 1, i + 2)]; pt = 0.5 * ((2 * p1) + (p2 - p0) * w + (2 * p0 - 5 * p1 + 4 * p2 - p3) * w * w + (3 * p1 - p0 - 3 * p2 + p3) * w ** 3); q.rotation_euler = g.rotation_euler; m = g.rotation_euler.to_matrix(); tip.location = m @ pt; tl.location = tip.location + Vector((0, -0.2, 0)); tl.data.energy = 14 + 8 * math.sin(f * 0.3)
        else: hm.t.nodes["pb"].inputs["Emission Strength"].default_value = 0
        for i, (o, a, b, c, d) in enumerate(fl): o.location = ((a - 0.5) * 6, (b - 0.5) * 5, ((c + f * 0.0006 * (0.5 + d)) % 1 - 0.5) * 5)
        a = -1.9 + 0.55 * t; R = (5.6 - 1.7 * e) if not tb else (6.4 - 2.1 * e); tg = Vector((0.03, 0, 0.0 if not tb else 0.55 - 0.35 * e)); cp = tg + Vector((R * math.cos(a), R * math.sin(a), 0.6 - 0.4 * e)); L.aim(cam, cp, tg); cam.data.dof.focus_distance = R - 0.7
    return P.at720(update, s)
