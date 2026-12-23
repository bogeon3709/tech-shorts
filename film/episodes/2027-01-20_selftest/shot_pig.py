"""새끼 돼지 (3장): 짚 위의 건강한 새끼 돼지가 고개를 갸웃거리고 꼬리를 흔듦 (멀쩡함). 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def build(s):
    P.reset(s); P.look(exposure=0.15, bloom=0.3); P.dark_world((0.05, 0.045, 0.04), 1.0); rnd = random.Random(9); sk = P.flesh("pig", (0.86, 0.47, 0.4), (0.92, 0.58, 0.5), 5, 0.25, 0.01, 0.5, 0.15).m; dk = L.principled("eye", (0.01, 0.008, 0.008), rough=0.03, coat=1); hf = L.principled("hoof", (0.2, 0.12, 0.1), rough=0.5); cap = lambda a, b, r: dict(type="CAPSULE", co=tuple((Vector(a) + Vector(b)) / 2), r=r, size=((Vector(b) - Vector(a)).length / 2, 1, 1), rot=(Vector(b) - Vector(a)).to_track_quat("X", "Z"))
    E = lambda c, r, z: dict(type="ELLIPSOID", co=c, r=r, size=z); b = L.metaball_mesh("body", [E((0, 0, 0.36), 0.42, (0.95, 0.52, 0.55)), E((-0.2, 0, 0.36), 0.3, (0.8, 0.72, 0.72)), E((0.2, 0, 0.37), 0.28, (0.8, 0.7, 0.72))] + [E((x, y, 0.16), 0.17, (0.42, 0.42, 1.1)) for x in (-0.24, 0.22) for y in (-0.1, 0.1)], resolution=0.012, threshold=0.6, mat=sk); [L.cyl(0.036, 0.05, loc=(x, y, 0.03), mat=hf, verts=20, bevel=0.01) for x in (-0.24, 0.22) for y in (-0.1, 0.1)]
    h = L.empty("head", (0.4, 0, 0.46)); hb = L.metaball_mesh("hd", [E((0, 0, 0), 0.24, (0.9, 0.82, 0.85)), E((0.12, 0, -0.03), 0.16, (0.95, 0.62, 0.62)), E((0.03, -0.07, -0.05), 0.12, (0.9, 0.7, 0.8)), E((0.03, 0.07, -0.05), 0.12, (0.9, 0.7, 0.8))], resolution=0.009, threshold=0.6, mat=sk); hb.parent = h; sn = L.cyl(0.05, 0.03, loc=(0.205, 0, -0.03), rot=(0, math.pi / 2, 0), mat=P.flesh("sn", (0.85, 0.35, 0.32), (0.9, 0.45, 0.4), 8, 0.2, 0.01, 0.3, 0.6).m, parent=h, verts=40, bevel=0.012); sn.scale = (0.85, 1.1, 1); [setattr(L.sphere(1, loc=(0.222, y, -0.03), mat=dk, parent=h, seg=16), "scale", (0.003, 0.009, 0.013)) for y in (-0.02, 0.02)]; [L.sphere(0.0165, loc=(0.092, y, 0.045), mat=dk, parent=h, seg=24) for y in (-0.082, 0.082)]; ea = []
    for y in (-1, 1): q = L.empty("ear", (-0.02, y * 0.09, 0.1), h); m = L.sphere(1, loc=(0.03, y * 0.01, 0.055), mat=sk, parent=q, seg=28); m.scale = (0.022, 0.05, 0.085); q.rotation_euler = (-y * 0.35, 0.5, 0); ea.append(q)
    tl = L.curve_tube([(-0.42 - 0.018 * k, 0.03 * math.sin(k * 0.95), 0.44 + 0.03 * math.cos(k * 0.95) + 0.004 * k) for k in range(12)], radius=0.011, mat=sk); st = L.principled("straw", (0.72, 0.5, 0.17), rough=0.8); o = L.cyl(0.0045, 0.34, mat=st, verts=6); o.hide_render = True
    for _ in range(2600): r = 2.6 * math.sqrt(rnd.random()); a = rnd.uniform(0, 6.283); P.inst(o.data, (r * math.cos(a), r * math.sin(a), rnd.uniform(0, 0.035)), 1, (math.pi / 2 + rnd.uniform(-0.18, 0.18), 0, rnd.uniform(0, 3.14)))
    L.box(9, 9, 0.05, loc=(0, 0, -0.03), mat=L.principled("gd", (0.2, 0.13, 0.06), rough=1)); wd = L.add_bump(L.principled("wood", (0.24, 0.13, 0.06), rough=0.7), "noise", 6, 0.5, 0.01); [L.box(6, 0.05, 0.2, loc=(0, 1.7, 0.2 + k * 0.28), mat=wd, bevel=0.01) for k in range(5)]; [L.box(0.12, 0.12, 1.6, loc=(x, 1.78, 0.75), mat=wd, bevel=0.01) for x in (-2, 0.1, 2.1)]; L.area("k", (1.5, -2.2, 2.2), (0, 0, 0.3), 110, 1.1, (1, 0.9, 0.74)); L.area("r", (-2, 1.5, 1.8), (0, 0, 0.3), 90, 1.0, (0.65, 0.8, 1)); cam = L.camera((0, 0, 0), (0, 0, 0), lens=50, fstop=2.4, focus=2); P.portrait_lens(cam, s, 0.72)

    def update(f):
        t = f / 719.0; e = sm(t); h.rotation_euler = (0.22 * math.sin(f * 0.02), 0.08 * math.sin(f * 0.035), -0.5 + 0.35 * math.sin(f * 0.017)); [setattr(q, "rotation_euler", (-y * 0.35, 0.5 + 0.25 * max(0, math.sin(f * 0.09 + y)) ** 6, 0)) for q, y in zip(ea, (-1, 1))]; tl.rotation_euler = (0, 0, 0.09 * math.sin(f * 0.16)); b.scale = (1, 1 + 0.012 * math.sin(f * 0.09), 1); a = -0.95 + 0.4 * e; R = 2.2 - 0.6 * e; tg = Vector((0.16, 0, 0.36)); cp = tg + Vector((R * math.cos(a), R * math.sin(a), 0.32 - 0.12 * e)); L.aim(cam, cp, tg); cam.data.dof.focus_distance = R - 0.28
    return P.at720(update, s)
