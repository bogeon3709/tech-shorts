"""부푸는 우주복 (1장): 가슴·장갑을 가까이서 — 팔과 몸통이 부풀어 오르고 장갑이 빳빳하게 벌어짐. 뒤쪽 300 이후 밸브에서 하얀 공기가 새어 나오며 조금 줄어듦. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def build(s):
    P.reset(s); P.look(exposure=0.25, bloom=0.45); M = P.mats(); rnd = random.Random(4); sd = Vector((0.6, 0.5, -0.55)).normalized(); E = P.leo(sd, rot=(0.9, 0.2, 2.6)); P.sun(direction=sd, energy=5.0, angle=0.5); P.point("b", (1, -3, -2.5), 130, (0.55, 0.75, 1), 1.5)
    a, S = P.suit(M, "float", "suit", "berkut"); vp = Vector((0.06, -0.24, 0.02)); L.cyl(0.028, 0.05, loc=vp, rot=(math.pi / 2, 0, 0), mat=M["steel"], parent=a, verts=24); [L.sphere(0.012, loc=vp + Vector((0.045 * math.cos(k), 0, 0.045 * math.sin(k))), mat=M["red"], parent=a, seg=12) for k in range(6)]
    gas, nt = P.plume("gas", (0.85, 0.93, 1.0), 0.5, 1.3, 0.22); gas.parent = a; gas.location = vp; gas.rotation_euler = Vector((0.35, -1, 0.25)).to_track_quat("Z", "Y").to_euler(); ice = P.spray(700, L.principled("ice", (0.95, 0.97, 1), rough=0.2, emit=(0.8, 0.9, 1), estr=0.15), rnd, 0.0012, 0.004)
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=36, fstop=5.6, focus=1.6); cam.data.clip_end = 9000; P.portrait_lens(cam, s, 0.72); D_ = Vector((0.35, -1, 0.25)).normalized()

    def update(f):
        t = f / 719.0; on = sm((f - 330) / 60); k = 0.52 * sm(f / 250) - 0.2 * sm((f - 360) / 340); P.puff(S, k + 0.012 * math.sin(f * 0.13)); a.rotation_euler = (0.05 + 0.05 * math.sin(f * 0.012), 0.04 * math.sin(f * 0.01), 0.25 - 0.3 * t); nt.t.nodes["st"].inputs[1].default_value = 0.16 * on * (0.85 + 0.15 * math.sin(f * 0.9)); gas.hide_render = on < 0.02; bpy.context.view_layer.update(); w = a.matrix_world
        for o, x, y, z, q in ice: u = (f * 0.014 * (0.6 + x) + y) % 1; o.hide_render = on < 0.3; o.location = w @ (vp + (D_ + Vector((z - 0.5, q - 0.5, x - 0.5)) * 0.55) * 1.9 * u)
        e = sm(t); cp = Vector((-1.0 + 1.35 * e, -1.75 + 0.25 * e, 0.5 - 0.15 * e)); tg = Vector((-0.12, -0.15, 0.08)).lerp(Vector((0.06, -0.1, 0.06)), e); L.aim(cam, cp, tg); cam.data.dof.focus_distance = (cp - tg).length - 0.15
    return P.at720(update, s)
