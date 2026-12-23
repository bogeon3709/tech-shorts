"""썰매에 앉은 사람 클로즈업 (1장). wind=false: 끈을 조이고 이를 문 채 기다림. wind=true: 폭풍 같은 바람에 옷이 펄럭이고 배경이 줄무늬로 흐름. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def build(s):
    wd = s.get("wind"); P.reset(s); P.look(exposure=0.15, bloom=0.4); M = P.smats(); rnd = random.Random(3); D = P.desert(M, 14.0 if wd else 1.0); g, J, seat = P.sled(M); r, RJ = P.rider(M, seat)
    for o, nt in J: nt.t.nodes["st"].inputs[1].default_value = 5; o.hide_render = not wd
    fl = P.point("f", (-3, 0, 1.8), 700 if wd else 0, (1, 0.5, 0.2), 0.5); P.point("fill", (2.5, -2.0, 1.4), 60, (1, 0.9, 0.8), 0.6); ST = P.spray(500 if wd else 60, L.principled("st2", (0.95, 0.85, 0.7), rough=1, emit=(1, 0.8, 0.6), estr=0.4), rnd, 0.004, 0.01, 1)
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=42, fstop=3.2, focus=2); cam.data.clip_end = 9000; P.portrait_lens(cam, s, 0.72)

    def update(f):
        t = f / 719.0; e = sm(t); P.scroll(D, f * 3.7 if wd else 0); b = 0.5 * math.sin(f * 2.7) + 0.5 * math.sin(f * 1.63)
        RJ["neck"].rotation_euler = ((0.12 + 0.05 * b, 0.05 * math.sin(f * 2.1), 0.03 * b) if wd else (-0.05 + 0.03 * math.sin(f * 0.03), 0, 0.25 * math.sin(f * 0.008))); br = 1 + 0.012 * math.sin(f * 0.09); r.scale = (br, br, 1); r.rotation_euler = ((-0.03 + 0.012 * b) if wd else 0, 0, math.pi / 2)
        for n in ("el", "er"): RJ[n].rotation_euler.x = -1.15 + (0.04 * b if wd else 0)
        for i, (o, a, b_, c, d) in enumerate(ST): u = (f * (0.09 if wd else 0.002) * (0.6 + a) + b_) % 1; o.location = (4 - 9 * u, (c - 0.5) * 4, 2.6 * d); o.scale = (0.16 if wd else 0.005, 0.0035, 0.0035)
        hd = Vector((-0.3, 0, 1.36)); a = (-0.62 + 0.5 * e) if wd else (-1.1 + 0.75 * e); R = 2.1 - (0.55 if wd else 0.8) * e; cp = hd + Vector((R * math.cos(a), R * math.sin(a), 0.12 - 0.16 * e)); sh = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * (0.008 if wd else 0.0); [setattr(o, 'hide_render', (Vector(o.location) - cp).length < 1.05) for o, *_ in ST]; L.aim(cam, cp + sh, hd + Vector((0.05, 0, -0.06 - 0.12 * (1 - e)))); cam.data.dof.focus_distance = (cp - hd).length - 0.1
    return P.at720(update, s)
