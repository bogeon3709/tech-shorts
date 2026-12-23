"""1929년 밤 수술실 (2장): 흰 타일 방, 수술등 하나. 하얀 옷의 간호사가 수술대에 끈으로 묶여 누워 있고, 의사가 등을 돌린 채 자기 팔에 관을 넣음. stop: 복도 쪽 문에 상사 그림자가 서서 손을 내저음. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def build(s):
    sp_ = s.get("stop"); P.reset(s); P.look(exposure=0.3, bloom=0.5); P.dark_world((0.004, 0.006, 0.012)); M = P.smats(); wm = P.panel("tile", (0.5, 0.56, 0.55), 5.0); fm = P.panel("ftile", (0.2, 0.22, 0.22), 2.0); wh = P.cloth("wh2", (0.8, 0.82, 0.84)); st = M["steel"]
    L.box(7, 7, 0.1, loc=(0, 0, -0.05), mat=fm); L.box(7, 0.1, 3.4, loc=(0, 3.4, 1.7), mat=wm); L.box(0.1, 7, 3.4, loc=(-3.4, 0, 1.7), mat=wm); L.box(0.1, 7, 3.4, loc=(3.4, 0, 1.7), mat=wm); L.box(7, 7, 0.1, loc=(0, 0, 3.4), mat=wm)
    gw = L.glow("win", (0.25, 0.42, 0.8), 0.8); L.box(1.5, 0.04, 1.5, loc=(-1.7, 3.33, 1.9), mat=gw); P.struts([((-2.45 + k * 0.5, 3.29, 1.15), (-2.45 + k * 0.5, 3.29, 2.65)) for k in range(4)] + [((-2.45, 3.29, 1.15 + k * 0.5), (-0.95, 3.29, 1.15 + k * 0.5)) for k in range(4)], 0.025, L.principled("fr", (0.6, 0.6, 0.58), rough=0.5)); L.area("moon", (-1.7, 3.2, 1.9), (0, 0, 0.8), 150, 1.4, (0.45, 0.62, 1))
    L.box(0.72, 2.0, 0.09, loc=(0, 0.3, 0.86), mat=st, bevel=0.02); L.box(0.68, 1.95, 0.07, loc=(0, 0.3, 0.93), mat=wh, bevel=0.03); L.cyl(0.09, 0.85, loc=(0, 0.3, 0.42), mat=st, verts=32); L.cyl(0.32, 0.05, loc=(0, 0.3, 0.03), mat=st, verts=48); lz = 2.45; L.lathe([(0, 0.24), (0.12, 0.22), (0.42, 0.06), (0.45, 0.0), (0.42, 0.02), (0.1, 0.18), (0, 0.19)], mat=L.principled("shade", (0.05, 0.16, 0.12), rough=0.3, metal=0.4), loc=(0, 0.0, lz), steps=64); L.cyl(0.018, 0.75, loc=(0, 0, lz + 0.6), mat=st, verts=12); L.sphere(0.1, loc=(0, 0, lz + 0.03), mat=L.glow("bulb", (1, 0.86, 0.62), 22), seg=24); lt = P.spot((0, 0, lz - 0.02), (0, 0, 0), 700, 118, (1, 0.86, 0.66), 0.1, 0.7)
    ns, nj = P.figure(wh, M["skin"], "cap", wh, None, M["boot"], None, "nurse", 0.92); ns.location = (0, 0.42, 1.09); ns.rotation_euler = (-math.pi / 2, 0, math.pi); P.pose(nj, sl=(0, -0.18, 0), sr=(0, 0.18, 0), neck=(-0.12, 0, 0.25)); bl = L.principled("belt", (0.22, 0.1, 0.04), rough=0.6); [L.curve_tube([(-0.37, y, 0.93), (-0.33, y, 1.08), (-0.2, y, z - 0.02), (0, y, z), (0.2, y, z - 0.02), (0.33, y, 1.08), (0.37, y, 0.93)], radius=0.02, flat=(0.075, 0.012), mat=bl) for y, z in ((0.85, 1.225), (0.42, 1.225), (-0.12, 1.205))]
    P.point("fill", (1.5, -2.5, 2.2), 45, (0.7, 0.8, 1), 0.6)
    dr, dj = P.figure(wh, M["skin"], "cap", wh, None, M["boot"], None, "doc"); dr.location = (-1.05, -0.35, 0.95); dr.rotation_euler = (0, 0, 0.55); P.pose(dj, sl=(-0.75, 0, 0.0), el=(-0.75, 0, -0.3), sr=(-0.6, 0, -0.35), er=(-1.35, 0, -0.75), neck=(-0.45, 0, 0.35), hl=(0, -0.05, 0), hr=(0, 0.05, 0))
    bpy.context.view_layer.update(); el = dj["el"].matrix_world @ Vector((0, -0.05, -0.02)); hnd = dj["er"].matrix_world @ Vector((0, -0.03, -0.38)); L.curve_tube([el, el.lerp(hnd, 0.5) + Vector((0, 0, 0.04)), hnd, hnd + Vector((0.05, -0.12, -0.2)), hnd + Vector((-0.1, -0.05, -0.55)), hnd + Vector((0.05, 0.05, -0.75))], radius=0.008, mat=L.principled("cat", (0.95, 0.6, 0.15), rough=0.35, emit=(1, 0.5, 0.1), estr=0.5))
    L.box(0.55, 0.4, 0.03, loc=(-1.6, 0.5, 0.95), mat=st, bevel=0.01); P.struts([((-1.6 + a, 0.5 + b, 0), (-1.6 + a, 0.5 + b, 0.95)) for a in (-0.25, 0.25) for b in (-0.17, 0.17)], 0.012, st); [L.cyl(0.04, 0.14, loc=(-1.75 + k * 0.12, 0.55, 1.04), mat=L.principled(f"btl{k}", ((0.4, 0.2, 0.05), (0.1, 0.25, 0.3), (0.7, 0.7, 0.7))[k], rough=0.08, coat=0.5), verts=28, bevel=0.01) for k in range(3)]
    if sp_: L.box(1.2, 0.03, 2.35, loc=(1.6, 3.34, 1.17), mat=L.glow("door", (1, 0.75, 0.45), 1.6)); L.area("dl", (1.6, 3.2, 1.3), (0.4, 0, 0.6), 160, 1.1, (1, 0.75, 0.48)); bs, bj = P.figure(L.principled("blk", (0.02, 0.02, 0.025), rough=0.8), M["skin"], "hair", L.principled("gh", (0.3, 0.3, 0.3), rough=0.7), None, M["boot"], None, "boss", 1.12); bs.location = (1.55, 2.6, 0.98)
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=30, fstop=3.5, focus=3); P.portrait_lens(cam, s, 0.68)

    def update(f):
        t = f / 719.0; e = sm(t); lt.data.energy = 700 * (1 + 0.03 * math.sin(f * 0.7)); nj["neck"].rotation_euler.z = 0.25 + 0.35 * math.sin(f * 0.03); dj["er"].rotation_euler.x = -1.35 + 0.05 * math.sin(f * 0.06)
        if sp_:
            P.pose(bj, sl=(0, -0.12, 0), sr=(-1.35 + 0.1 * math.sin(f * 0.09), 0, 0.35 * math.sin(f * 0.09)), er=(-0.35, 0, 0), neck=(0, 0, 0.12 * math.sin(f * 0.1))); cp = Vector((-0.9 + 0.5 * e, -2.9 + 0.9 * e, 1.75)); tg = Vector((1.05, 1.5, 1.2))
        else: a = -2.35 + 0.85 * e; cp = Vector((-0.2 + 3.1 * math.cos(a), 0.2 + 3.0 * math.sin(a), 1.95 - 0.35 * e)); tg = Vector((-0.4, 0.05, 1.12))
        L.aim(cam, cp, tg); cam.data.dof.focus_distance = (cp - (tg if not sp_ else Vector((1.55, 2.6, 1.4)))).length
    return P.at720(update, s)
