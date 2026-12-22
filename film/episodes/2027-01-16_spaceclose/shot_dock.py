"""첫 도킹 (2장): 제미니가 상대 우주선에 천천히 다가가 맞물림(330). 푸른 지구 위, 은빛 반사. "spin": true 면 이미 떨어진 제미니가 홀로 미친 듯이 돌며 옆 분사기에서 계속 불을 뿜음. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def build(s):
    sp_ = s.get("spin"); both = s.get("both"); P.reset(s); P.look(exposure=0.15, bloom=0.5); M = P.mats(); sd = Vector((0.6, 0.55, -0.5)).normalized(); E = P.leo(sd, rot=(1.1, 0.5, 0.4)); P.sun(direction=sd, energy=5.0, angle=0.5); P.point("b", (3, -8, -9), 2600, (0.55, 0.75, 1), 5)
    R = L.empty("pair"); g = P.gemini(M); g.parent = R; ag = P.agena(M); ag.parent = R; pl, nt = P.jet("th", (0.7, 0.85, 1.0), 1.8, 5.5, 1.1); pl.parent = g; pl.location = (1.62, 0, -2.0); pl.rotation_euler = Vector((1, 0.12, 0.1)).to_track_quat("Z", "Y").to_euler(); tl = P.point("tl", (2.4, 0, -2.0), 60, (0.7, 0.85, 1), 0.2); tl.parent = g; cam = L.camera((0, 0, 0), (0, 0, 0), lens=30); cam.data.clip_end = 9000; P.portrait_lens(cam, s, 0.66)

    def update(f):
        t = f / 719.0; E.rotation_euler = (1.1 + 0.04 * t, 0.5 + 0.05 * t, 0.4)
        if sp_ or both:
            on = 1.0; nt.t.nodes["st"].inputs[1].default_value = 1.3 * (0.88 + 0.12 * math.sin(f * 1.7)); ang = 0.012 * f if both else 0.6 + 0.035 * f + 0.00004 * f * f; ax = Vector((0.3, 0.82, 0.48)).normalized() if not both else Vector((0.35, 0.85, 0.4)).normalized(); R.rotation_mode = "AXIS_ANGLE"; R.rotation_axis_angle = (ang, *ax)
            if both: g.location = (0, 0, -3.1); ag.location = (0, 0, 0)
            else: g.location = (0.2, 0, -0.4); ag.location = (0, 0, 0); [setattr(c, 'hide_render', True) for c in ag.children_recursive]
            r = 13.5 if both else 9.5; a = -1.35 + 0.5 * t; L.aim(cam, Vector((r * math.cos(a), r * math.sin(a), 3.2 - 1.2 * t)), Vector((0, 0, 0.2)))
        else:
            pl.hide_render = True; tl.data.energy = 0; d = 7.5 * (1 - sm(f / 330)) ** 1.0; g.location = (0.25 * (1 - sm(f / 300)), 0, -3.1 - d); ag.location = (0, 0, 0); R.rotation_euler = (0, math.radians(78), 0.25); e = sm(t); L.aim(cam, Vector((-7.5 + 5 * e, -9.5 + 0.8 * e, 4.4 - 2.2 * e)), Vector((-2.4 + 1.6 * e, 0, -0.2)))
    return P.at720(update, s)
