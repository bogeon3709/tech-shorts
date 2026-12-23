"""부푸는 손 (4장): 성층권, 까만 하늘과 푸른 지평선 앞에서 오른손 장갑이 두 배로 부풀어 오름 (메타볼). 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def build(s):
    P.reset(s); P.look(exposure=0.15, bloom=0.4); M = P.smats(); P.high_sky(rot=(0.4, 0.6, 1.0)); lt = L.add_bump(L.principled("lth", (0.34, 0.15, 0.06), rough=0.42, coat=0.3), "noise", 11, 0.16, 0.02); su = P.cloth("gs", (0.16, 0.2, 0.09)); U = 0.1   # 1 단위 = 10cm 로 만들고 축소
    H = L.empty("hand"); mb = bpy.data.metaballs.new("gl"); mb.resolution = 0.05; mb.render_resolution = 0.028; mb.threshold = 0.5; mo = bpy.data.objects.new("gl", mb); bpy.context.collection.objects.link(mo); mo.parent = H; mb.materials.append(lt); E = []
    def el(p, r): e = mb.elements.new(); e.co = p; e.radius = r; return e
    PALM = [((x * 0.24, 0, z), 0.42) for x in (-1, 0, 1) for z in (-0.42, -0.12, 0.2)]
    FN = [(-0.36, 0.42, 0.92, -0.2), (-0.12, 0.47, 1.08, -0.06), (0.12, 0.45, 1.0, 0.06), (0.35, 0.36, 0.78, 0.2)]; pe = [(el(p, r), p, r) for p, r in PALM]; fe = [[(el((0, 0, 0), 0.2), i / 8) for i in range(9)] for _ in FN]; te = [(el((0, 0, 0), 0.22), i / 6) for i in range(7)]
    mo.scale = (U, U, U); L.torus(0.05, 0.009, loc=(0, 0, -0.074), mat=M["steel"], parent=H, seg=64); [setattr(L.torus(0.05 + 0.003 * math.sin(k * 2), 0.014, loc=(0, 0.002 * k, -0.098 - k * 0.022), mat=su, parent=H, seg=56), "scale", (1, 0.92, 1)) for k in range(12)]; L.cyl(0.05, 0.3, loc=(0, 0.01, -0.23), mat=su, parent=H, verts=48)
    L.area("k", (-0.5, -0.7, 0.5), (0, 0, 0), 9, 0.4, (1, 0.93, 0.85)); cam = L.camera((0, 0, 0), (0, 0, 0), lens=50, fstop=5.6, focus=0.5); cam.data.clip_start = 0.01; cam.data.clip_end = 20000; P.portrait_lens(cam, s, 0.72)

    def update(f):
        t = f / 719.0; e = sm(t); k = sm((f - 60) / 480); w = 0.03 * math.sin(f * 0.2) * k; cl = 1 - k
        for q, p, r in pe: q.co = (p[0] * (1 + 0.28 * k), p[1], p[2] * (1 + 0.1 * k)); q.radius = r * (1 + 0.62 * k + w)
        for (x, r0, ln, sp), els in zip(FN, fe):
            for q, u in els: z = ln * u; bend = 0.34 * cl * (1 + 0.4 * math.sin(f * 0.05 + x * 9)) * z * z; a = sp * (1 + 1.4 * k); q.co = (x * (1 + 0.32 * k) + z * math.sin(a), -bend, 0.42 + 0.05 * k + z * math.cos(a)); q.radius = r0 * 0.56 * (1 + 0.62 * k + w) * (1 - 0.16 * u)
        for q, u in te: q.co = (-0.36 - 0.12 * k - 0.52 * u, -0.1 - 0.1 * u * cl, -0.2 + 0.42 * u); q.radius = 0.3 * (1 + 0.6 * k + w) * (1 - 0.14 * u)
        H.rotation_euler = (0.08 * math.sin(f * 0.02), 0.06 * math.sin(f * 0.017), -0.55 + 0.8 * e); H.location = (0.004 * math.sin(f * 0.11), 0, 0.003 * math.sin(f * 0.13)); R = 0.78 - 0.12 * e; L.aim(cam, Vector((-0.12 + 0.16 * e, -R, 0.07)), Vector((0, 0, 0.03))); cam.data.dof.focus_distance = R - 0.04
    return P.at720(update, s)
