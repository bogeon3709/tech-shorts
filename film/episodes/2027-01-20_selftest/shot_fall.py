"""자유 낙하 (훅·4장). 기본: 사람이 배를 아래로 하고 떨어짐, 작은 안정 낙하산이 뒤에 달림, 구름이 다가옴 / spin: 팔다리를 벌린 채 접시처럼 미친 듯이 돎. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def build(s):
    sp = s.get("spin"); P.reset(s); P.look(exposure=0.1, bloom=0.5); M = P.smats(); rnd = random.Random(3); E = P.high_sky(alt=90, rot=(0.3, 1.0, 0.6) if sp else (1.5, 0.2, 2.2), cover=0.08); r, J = P.jumper(M); R = L.empty("R"); r.parent = R; r.rotation_euler = (math.pi / 2, 0, 0); r.location = (0, 0.15, 0); ST = P.spray(170, L.principled("ice", (0.95, 0.97, 1), rough=0.4, emit=(0.8, 0.9, 1), estr=0.7), rnd, 0.004, 0.012, 1); wb = L.principled("ln", (0.8, 0.78, 0.7), rough=0.8)
    if not sp:
        ch = L.empty("ch"); m = L.principled("chute", (0.9, 0.42, 0.08), rough=0.7, emit=(1, 0.4, 0.05), estr=0.05); m2 = L.principled("chute2", (0.88, 0.88, 0.85), rough=0.7); 
        for k in range(12):
            vs = [((0.12 + 0.95 * math.sin(i / 10 * 1.5)) * math.cos((k + j) * math.pi / 6), (0.12 + 0.95 * math.sin(i / 10 * 1.5)) * math.sin((k + j) * math.pi / 6), 0.8 * math.cos(i / 10 * 1.5)) for i in range(11) for j in (0, 0.5, 1)]; me = bpy.data.meshes.new("g"); me.from_pydata(vs, [], [(i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3) for i in range(10) for j in range(2)]); [setattr(p, "use_smooth", True) for p in me.polygons]; me.materials.append(m if k % 2 else m2); o = bpy.data.objects.new("g", me); bpy.context.collection.objects.link(o); o.parent = ch
        P.struts([((1.07 * math.cos(k * math.pi / 6), 1.07 * math.sin(k * math.pi / 6), 0.05), (0, 0, -2.6)) for k in range(12)] + [((0, 0, -2.6), (0, 0, -5.2))], 0.007, wb, "ln", ch)
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=26); cam.data.clip_end = 20000; P.portrait_lens(cam, s, 0.72)

    def update(f):
        t = f / 719.0; e = sm(t); b = math.sin(f * 0.9) * 0.5 + math.sin(f * 0.53) * 0.5
        if sp:
            an = f * 0.105 + 0.00003 * f * f; R.rotation_euler = (0.18 * math.sin(f * 0.02), 0.15 * math.cos(f * 0.017), an); P.pose(J, sl=(0, 1.45, 0), sr=(0, -1.45, 0), el=(0.1, 0.2, 0), er=(0.1, -0.2, 0), hl=(0.1, 0.42, 0), hr=(0.1, -0.42, 0), kl=(0.25, 0, 0), kr=(0.25, 0, 0), neck=(0.35, 0, 0)); E.rotation_euler = (0.3, 1.0 + 0.02 * t, 0.6); a = -1.3 + 0.5 * t; L.aim(cam, Vector((2.9 * math.cos(a), 2.9 * math.sin(a), 2.5 - 0.7 * e)), Vector((0, 0, -0.25)), 0.25 * math.sin(f * 0.02))
        else:
            R.rotation_euler = (-0.15 + 0.03 * b, 0.05 * math.sin(f * 0.05), 0.25 * math.sin(f * 0.012)); P.pose(J, sl=(-0.5 + 0.03 * b, 1.0, 0), sr=(-0.5 - 0.03 * b, -1.0, 0), el=(-0.7, 0, 0), er=(-0.7, 0, 0), hl=(0.25, 0.22, 0), hr=(0.25, -0.22, 0), kl=(0.75 + 0.04 * b, 0, 0), kr=(0.75 - 0.04 * b, 0, 0), neck=(0.45, 0, 0)); ch.location = (0.12 * math.sin(f * 0.07), 0.3 + 0.12 * math.cos(f * 0.06), 5.6); ch.rotation_euler = (0.06 * math.sin(f * 0.07), 0.05 * math.cos(f * 0.05), f * 0.01); E.rotation_euler = (1.5 + 0.03 * t, 0.2, 2.2); a = -2.3 + 1.5 * e; h = 2.6 - 1.7 * e; L.aim(cam, Vector((3.6 * math.cos(a), 3.6 * math.sin(a), h)) + Vector((0.01 * b, 0, 0.01 * b)), Vector((0, 0, 0.15 + 0.7 * e)), 0.1 * math.sin(f * 0.015))
        for o, x, y, z, d in ST: o.location = ((x - 0.5) * 8, (y - 0.5) * 8, ((z + f * 0.03 * (0.8 + 0.4 * d)) % 1 - 0.5) * 9); o.scale = (0.0028, 0.0028, 0.13 + 0.15 * d)
    return P.at720(update, s)
