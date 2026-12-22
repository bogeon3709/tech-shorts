"""머리부터 (1장): 좁은 통로 안쪽에서 바깥을 봄. 둥근 입구 너머 지구, 부푼 우주복이 머리부터 비집고 들어옴. 지구 그림자가 덮여 어두워짐(500~). 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def build(s):
    P.reset(s); P.look(exposure=0.45, bloom=0.45); M = P.mats(); sd = Vector((0.35, -0.75, -0.55)).normalized(); E = P.leo(sd, rot=(1.2, 0.1, 0.8)); su = P.sun(direction=sd, energy=5.0, angle=0.5)
    for k in range(17): o = L.torus(0.74, 0.115, loc=(0, 0.1 + k * 0.17, 0), rot=(math.pi / 2, 0, 0), mat=M["orange"] if k % 3 == 0 else M["suit"], seg=72)
    L.torus(0.6, 0.07, loc=(0, 3.0, 0), rot=(math.pi / 2, 0, 0), mat=M["steel"], seg=72); [L.cyl(0.03, 0.09, loc=(0.6 * math.cos(a), 2.94, 0.6 * math.sin(a)), rot=(math.pi / 2, 0, 0), mat=M["steel"], verts=10) for a in np.linspace(0, 6.28, 12, endpoint=False)]
    P.struts([((sx * 0.6, 0.2, -0.12), (sx * 0.6, 2.8, -0.12)) for sx in (-1, 1)], 0.02, M["steel"], "r"); L.curve_tube([(0.5 - 0.02 * k, 0.1 + 0.24 * k, -0.45 + 0.05 * math.sin(k)) for k in range(12)], radius=0.02, mat=L.principled("t", (0.85, 0.7, 0.4), rough=0.7))
    a, S = P.suit(M, "reach", "suit", "berkut"); P.puff(S, 0.3); lp = [P.point("in", (0.45, 0.9, 0.5), 34, (1, 0.8, 0.55), 0.08), P.point("in2", (-0.45, 1.8, 0.45), 30, (1, 0.8, 0.55), 0.08)]; [L.sphere(0.035, loc=l.location, mat=L.glow("b", (1, 0.8, 0.5), 25), seg=12) for l in lp]
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=20); cam.data.clip_end = 9000; P.portrait_lens(cam, s, 0.75)

    def update(f):
        t = f / 719.0; k = t + 0.028 * math.sin(f * 0.075); y = 4.4 - 2.95 * sm(k); a.location = (0.03 * math.sin(f * 0.09), y, -0.03 + 0.03 * math.sin(f * 0.07)); a.rotation_euler = Vector((0, -1, 0)).to_track_quat("Z", "Y").to_euler(); a.rotation_euler.rotate_axis("Z", math.pi + 0.3 * math.sin(f * 0.03)); P.puff(S, 0.34 - 0.2 * sm(t))
        su.data.energy = 5.0 * (1 - 0.93 * sm((f - 430) / 180)); L.aim(cam, Vector((0.12 * math.sin(f * 0.01), 0.0, 0.05)), Vector((0, 3, 0)))
    return P.at720(update, s)
