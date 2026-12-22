"""첫 우주유영 (1장): 푸른 지구 위, 공 모양 우주선과 부풀린 통로. 하얀 우주복이 줄 하나에 매달려 떠 있음.
"puffed": true 면 우주복이 풍선처럼 부푼 채 통로 입구에서 버둥댐. 카메라: 우주선 뒤에서 돌아 나와 사람 쪽으로. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def ship(M):
    g = L.empty("vosk"); L.sphere(1.18, mat=M["silver"], parent=g, seg=72); L.lathe([(0.95, -0.7), (1.2, -1.0), (1.22, -1.7), (0.7, -2.6), (0.4, -2.7)], mat=M["white"], parent=g, steps=64); L.lathe([(0.35, -2.65), (0.55, -3.1)], mat=M["steel"], parent=g, steps=48)
    [L.sphere(0.2, loc=(1.18 * math.cos(a), 1.18 * math.sin(a), -0.95), mat=M["green"], parent=g, seg=24) for a in np.linspace(0, 6.28, 14, endpoint=False)]; P.struts([((0, 1.0, 0.5), (0, 2.3, 1.6)), ((-0.8, 0.5, -1), (-2.2, 0.8, -1.6)), ((0.7, 0.9, -1), (1.5, 2.3, -1.4))], 0.018, M["steel"], "an", g); [L.cyl(0.24, 0.05, loc=(1.15 * math.cos(a), 1.15 * math.sin(a), 0.25), rot=(0, math.pi / 2, a), mat=M["glass"], parent=g, verts=40) for a in (2.2, 4.4)]
    al = L.empty("lock", parent=g); al.rotation_euler = (0, math.radians(62), 0)      # 부풀린 통로
    for k in range(9): L.torus(0.53, 0.1, loc=(0, 0, 1.2 + k * 0.17), mat=M["orange"] if k % 2 == 0 else M["suit"], parent=al, seg=56)
    L.torus(0.42, 0.07, loc=(0, 0, 2.72), mat=M["steel"], parent=al, seg=56); L.cyl(0.4, 0.05, loc=(0, 0, 1.5), mat=M["dark"], parent=al, verts=40); return g, al


def build(s):
    P.reset(s); P.look(exposure=0.15, bloom=0.4); M = P.mats(); pf = s.get("puffed"); sd = Vector((0.55, 0.62, -0.5)).normalized(); E = P.leo(sd); P.sun(direction=sd, energy=5.2, angle=0.5); fl = P.point("bounce", (0, -6, -9), 2600, (0.55, 0.75, 1), 5)
    g, al = ship(M); bpy.context.view_layer.update(); mouth = al.matrix_world @ Vector((0, 0, 2.75)); ax = (al.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()
    a, S = P.suit(M, "reach" if pf else "star", "suit", "berkut"); base = Vector((4.9, -2.2, 1.9)); st = {}
    te = P.tether(lambda u, f: tuple(mouth.lerp(st["p"], u) + Vector((0.35 * math.sin(u * 9 + f * 0.02), 0.3 * math.sin(u * 6.5 + 1), 0.35 * math.sin(u * 5 + f * 0.015))) * math.sin(math.pi * u) * (0.45 if pf else 1)), L.principled("tc", (0.85, 0.75, 0.5), rough=0.7), 0.017, 60)
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=32); cam.data.clip_end = 9000; P.portrait_lens(cam, s, 0.68)

    def update(f):
        t = f / 719.0; E.rotation_euler = (0.7 + 0.03 * t, 0.35 + 0.05 * t, 1.9)
        if pf:
            jig = 0.05 * math.sin(f * 0.11); p = mouth + ax * (0.92 + 0.1 * math.sin(f * 0.05)); a.location = p; a.rotation_euler = (-ax).to_track_quat("Z", "X").to_euler(); a.rotation_euler.rotate_axis("Z", 0.35 * math.sin(f * 0.035)); a.rotation_euler.rotate_axis("X", jig); P.puff(S, 0.34 + 0.025 * math.sin(f * 0.09))
        else: p = base + Vector((0.35 * math.sin(f * 0.008), 0.3 * math.cos(f * 0.007), 0.25 * math.sin(f * 0.006))); a.location = p; a.rotation_euler = (0.25 + 0.2 * math.sin(f * 0.006), -0.25 + 0.25 * math.sin(f * 0.005), -0.25 + 0.0007 * f)
        st["p"] = p; te(f); q = sm(t)
        if pf: L.aim(cam, p + Vector((1.5 - 1.6 * q, -2.7 + 0.4 * q, 1.2 - 0.5 * q)), p - ax * 0.35)
        else: L.aim(cam, Vector((-3.6 + 7.2 * q, -7.2 + 1.2 * q, 3.2 - 0.3 * q)), Vector((1.2, 0, 0.4)).lerp(p, q))
    return P.at720(update, s)
