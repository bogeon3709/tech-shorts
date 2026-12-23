"""금빛 상장 메달 (2·3장): 어두운 무대, 메달이 천천히 돌며 빛을 튕기고 금가루가 떨어짐. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def build(s):
    P.reset(s); P.look(exposure=0.1, bloom=0.9); L.world("studio_small_09", 0.55, 0.4, bg=(0.006, 0.008, 0.016)); rnd = random.Random(1); g = P.coin(); L.area("k", (-3, -4, 3), (0, 0, 0), 260, 1.2, (1, 0.9, 0.7)); L.area("r", (3, 2, 2.5), (0, 0, 0), 300, 1.0, (0.6, 0.75, 1)); L.cyl(6, 0.05, loc=(0, 0, -1.35), mat=L.principled("fl", (0.006, 0.007, 0.012), rough=0.12, metal=0.4), verts=96); fl = P.spray(420, L.principled("gd", (1, 0.7, 0.25), metal=1, rough=0.15, emit=(1, 0.6, 0.15), estr=0.5), rnd, 0.006, 0.02, 1); cam = L.camera((0, 0, 0), (0, 0, 0), lens=55, fstop=2.2, focus=5); P.portrait_lens(cam, s, 0.7)

    def update(f):
        t = f / 719.0; e = sm(t); a = -1.35 + 1.75 * (1 - (1 - t) ** 2); g.rotation_euler = (math.pi / 2, 0, a); g.location = (0, 0, 0.04 * math.sin(f * 0.02))
        for o, x, y, z, d in fl: o.location = ((x - 0.5) * 7 + 0.1 * math.sin(f * 0.03 + d * 9), (y - 0.5) * 6, 2.6 - 4 * ((z + f * 0.0014 * (0.6 + d)) % 1)); o.scale = (0.016, 0.003 + 0.013 * abs(math.sin(f * 0.1 + d * 20)), 0.012); o.hide_render = o.location.y < -2.4
        L.aim(cam, Vector((-0.9 + 1.2 * e, -6.2 + 1.9 * e, 0.5 - 0.3 * e)), Vector((0, 0, -0.03))); cam.data.dof.focus_distance = 6.0 - 1.9 * e
    return P.at720(update, s)
