"""제미니 조종석 (2장): 어두운 조종석 안, 두 개의 반달 창으로 지구와 해가 휙휙 돌아감. 계기판 빨간 불, 장갑 낀 손이 조종간을 쥠. 물건이 바깥으로 날아가 붙음. 0~719. "slow": true 면 회전이 멎어 감."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def build(s):
    P.reset(s); P.look(exposure=0.55, bloom=0.7); M = P.mats(); rnd = random.Random(33); sd0 = Vector((0.6, 0.4, -0.5)).normalized(); E = P.leo(sd0, rot=(0.6, 0.9, 1.2)); C = L.empty("cabin"); su = P.sun(direction=sd0, energy=5.0, angle=0.5)
    wm = P.panel("cab", (0.16, 0.18, 0.2), 1.8); bx = lambda *a, **k: L.box(*a, parent=C, **k)
    # 앞벽: 창 두 개를 뺀 판 (불리언)
    wl = bx(2.7, 0.14, 1.9, loc=(0, 1.35, 0.25), mat=wm, rot=(-0.3, 0, 0))
    for sx in (-1, 1):
        q = L.cyl(0.36, 0.6, loc=(sx * 0.52, 1.32, 0.5), rot=(math.pi / 2 - 0.3, 0, 0), verts=48, parent=C); q.scale = (1.12, 0.86, 1); q.hide_render = True; m = wl.modifiers.new("b", "BOOLEAN"); m.object = q; m.operation = "DIFFERENCE"; m.solver = "EXACT"; o = L.torus(0.36, 0.035, loc=(sx * 0.52, 1.275, 0.49), rot=(math.pi / 2 - 0.3, 0, 0), mat=M["steel"], parent=C, seg=64); o.scale = (1.12, 0.86, 1)
    bx(0.1, 2.6, 2.4, loc=(-1.32, 0.3, 0.1), mat=wm); bx(0.1, 2.6, 2.4, loc=(1.32, 0.3, 0.1), mat=wm); bx(2.7, 2.6, 0.1, loc=(0, 0.3, 1.18), mat=wm); bx(2.6, 0.5, 0.75, loc=(0, 1.12, -0.42), mat=M["dark"], rot=(-0.35, 0, 0), bevel=0.04); L_ = []
    for k in range(120):
        x = -1.15 + (k % 24) * 0.1; z = -0.68 + (k // 24) * 0.11; c = rnd.random(); p = Vector((x, 0.845 + (z + 0.42) * 0.36, z))
        if c < 0.55: o = L.cyl(0.018, 0.06, loc=p, rot=(math.pi / 2, 0, 0), mat=M["steel"], parent=C, verts=12)
        elif c < 0.8: o = bx(0.06, 0.02, 0.05, loc=p, mat=L.glow(f"lt{k}", rnd.choice(((1, 0.05, 0.02), (1, 0.55, 0.08), (0.1, 1, 0.3), (0.9, 0.95, 1))), rnd.uniform(2, 9))); L_.append(o)
        else: o = bx(0.07, 0.03, 0.07, loc=p, mat=M["grey"], bevel=0.008)
    for sx in (-1, 1): L.torus(0.15, 0.02, loc=(sx * 0.3, 0.83, -0.38), rot=(math.pi / 2 - 0.35, 0, 0), mat=M["steel"], parent=C, seg=48); b = L.sphere(0.13, loc=(sx * 0.3, 0.87, -0.38), mat=L.principled(f"ball{sx}", (0.08, 0.08, 0.09), rough=0.2, emit=(0.4, 0.45, 0.5), estr=0.25), parent=C, seg=40); L_.append(b)
    L.cyl(0.03, 0.34, loc=(0, 0.42, -0.42), rot=(0.2, 0, 0), mat=M["dark"], parent=C, verts=20); L.sphere(0.055, loc=(0, 0.39, -0.24), mat=M["dark"], parent=C, seg=24); m = M["suit"]; P.limb((0.75, -0.55, -0.55), (0.12, 0.3, -0.27), 0.12, 0.075, m, C, 9); [P.limb((0.09, 0.33, -0.25 + 0.028 * j), (-0.045, 0.4, -0.25 + 0.028 * j), 0.022, 0.018, M["dark"], C, 3) for j in range(4)]
    P.limb((-0.8, -0.5, -0.6), (-0.62, 0.35, -0.42), 0.12, 0.08, m, C, 8); al = P.point("al", (0, 0.35, 0.6), 7, (1, 0.05, 0.03), 0.1); fi = P.point("fi", (0.1, -0.5, 0.75), 4, (0.6, 0.75, 1), 0.3); fi.data.energy = 9; [setattr(l, "parent", C) for l in (al, fi)]; pp = [(bx(0.12, 0.002, 0.16, loc=(0, 0, 0), mat=M["suit"]), rnd.random(), rnd.random(), rnd.random()) for _ in range(5)]
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=19); cam.data.clip_end = 9000; cam.parent = C; P.portrait_lens(cam, s, 0.8); slow = s.get("slow")

    def update(f):
        t = f / 719.0; w = (0.085 * (1 - sm(t * 1.15)) if slow else 0.05 + 0.05 * sm(t)); ph = sum((0.085 * (1 - sm(k / 719 * 1.15))) for k in range(0, int(f), 6)) * 6 if slow else 0.05 * f + 0.05 * f * t * 0.45; C.rotation_mode = "AXIS_ANGLE"; C.rotation_axis_angle = (ph + 0.6, *Vector((0.86, 0.42, 0.3)).normalized()); al.data.energy = 15 * max(0, math.sin(f * 0.2)) ** 2 * (0.3 if slow and t > 0.75 else 1)
        k_ = w / 0.1; j = Vector((math.sin(f * 1.7), math.cos(f * 2.1), math.sin(f * 2.6))) * 0.006 * k_; cam.location = Vector((0.0, -0.95, 0.12)) + j; cam.rotation_euler = (math.pi / 2 - 0.04 + j.x * 2, 0.10 * k_ * math.sin(f * 0.05), j.y)
        for i, (o, a, b, c) in enumerate(pp): u = f * 0.004; o.location = (-0.8 + 1.6 * a + 0.3 * math.sin(u * 3 + i), 0.2 + 0.4 * b, 0.1 + 0.55 * c + 0.12 * math.sin(u * 4 + 2 * i)); o.rotation_euler = (f * 0.02 * (a + 0.4), f * 0.03 * (b - 0.5), f * 0.02 * c)
    return P.at720(update, s)
