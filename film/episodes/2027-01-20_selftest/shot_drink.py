"""세균 국물 (훅·3장): 실험대 위 배양 접시들과 비커 속 뿌연 액체가 소용돌이침(~330) → 장갑 없는 손이 비커를 들어 카메라 쪽으로 기울임. fail: 접시만 훑음. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def build(s):
    fa = s.get("fail"); P.reset(s); P.look(exposure=0.15, bloom=0.4); L.world("studio_small_09", 0.35, 1.0, bg=(0.012, 0.02, 0.026)); M = P.smats(); rnd = random.Random(5); L.box(8, 5, 0.1, loc=(0, 0.8, -0.05), mat=L.add_bump(L.principled("bench", (0.035, 0.045, 0.05), rough=0.18, coat=0.5), "noise", 20, 0.05, 0.005)); gl = L.principled("gls", (0.96, 0.99, 1), rough=0.01, transm=1.0, ior=1.3); ag = L.principled("agar", (0.55, 0.16, 0.07), rough=0.2, transm=0.15, coat=0.6); cl = [L.principled(f"col{k}", c, rough=0.4, coat=0.5) for k, c in enumerate(((0.75, 0.72, 0.5), (0.6, 0.65, 0.35), (0.85, 0.8, 0.65)))]; me = [P.blob_mesh(f"cb{k}", m, 2) for k, m in enumerate(cl)]
    for k in range(13):
        x, y = (k % 5 - 2) * 0.62 + rnd.uniform(-0.06, 0.06), 0.55 + (k // 5) * 0.62 + rnd.uniform(-0.05, 0.05)
        if not fa and k == 2: continue
        L.lathe([(0, 0.012), (0.255, 0.012), (0.255, 0.085), (0.268, 0.085), (0.268, 0), (0, 0)], mat=gl, loc=(x, y, 0), steps=72); L.cyl(0.25, 0.035, loc=(x, y, 0.031), mat=ag, verts=72)
        for _ in range(46): a = rnd.uniform(0, 6.28); r = 0.225 * math.sqrt(rnd.random()); q = rnd.uniform(0.005, 0.02); P.inst(rnd.choice(me), (x + r * math.cos(a), y + r * math.sin(a), 0.05), (q, q, q * 0.45))
    bk = L.empty("bk"); L.lathe([(0, 0.0), (0.2, 0.0), (0.215, 0.015), (0.215, 0.56), (0.235, 0.585), (0.228, 0.59), (0.203, 0.56), (0.203, 0.02), (0, 0.016)], mat=gl, parent=bk, steps=96).visible_shadow = False; [L.box(0.05, 0.004, 0.006, loc=(-0.06, -0.213, 0.12 + k * 0.08), mat=L.principled("mk", (0.9, 0.9, 0.9), rough=0.6), parent=bk) for k in range(5)]
    lq = P.NT("broth"); tc = lq.n("ShaderNodeTexCoord").outputs["Object"]; mp = lq.n("ShaderNodeMapping", "mp"); lq.l(tc, mp.inputs[0]); sw = lq.n("ShaderNodeTexNoise", "sw", Scale=7.0, Detail=5.0, Distortion=2.5); lq.l(mp.outputs[0], sw.inputs["Vector"]); pb = lq.n("ShaderNodeBsdfPrincipled", Roughness=0.12); lq.l(P.mixc(lq, lq.mr(sw.outputs["Fac"], 0.35, 0.68), (0.32, 0.2, 0.05), (0.78, 0.68, 0.36)), pb.inputs["Base Color"]); pb.inputs["Subsurface Weight"].default_value = 0.25; pb.inputs["Coat Weight"].default_value = 0.6; lq.l(pb.outputs[0], lq.out.inputs[0])
    n = 56; rows = 12; vs = [(0, 0, 0)] * (rows * n + 2); fc = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(rows - 1) for j in range(n)]; ml = bpy.data.meshes.new("lq"); ml.from_pydata(vs, [], fc); [setattr(p, "use_smooth", True) for p in ml.polygons]; ml.materials.append(lq.m); lo = bpy.data.objects.new("lq", ml); bpy.context.collection.objects.link(lo); lo.parent = bk
    hand = L.empty("hand", (0, 0, 0), bk); sk = M["skin"]; wr = Vector((0.5, 0.2, 0.2)); pm = L.sphere(1, loc=(0.29, 0.11, 0.27), mat=sk, parent=hand, seg=40); pm.scale = (0.085, 0.13, 0.15); pm.rotation_euler = (0, 0.2, 0.5)
    for k in range(4): z = 0.375 - k * 0.068; [L.curve_tube([(0.31, 0.03, z), (0.255, -0.13, z + 0.005), (0.1, -0.245, z), (-0.06, -0.255 + 0.01 * k, z - 0.004)], radius=0.031 - 0.002 * (k == 3), mat=sk, parent=hand)]; L.sphere(0.031, loc=(-0.06, -0.255 + 0.01 * k, z - 0.004), mat=sk, parent=hand, seg=20)
    L.curve_tube([(0.28, 0.17, 0.33), (0.16, 0.255, 0.4), (-0.02, 0.265, 0.42)], radius=0.036, mat=sk, parent=hand); L.sphere(0.036, loc=(-0.02, 0.265, 0.42), mat=sk, parent=hand, seg=20); L.curve_tube([(0.3, 0.12, 0.24), (0.5, 0.28, 0.12), (0.95, 0.62, -0.1)], radius=0.075, mat=sk, parent=hand); L.curve_tube([(0.62, 0.38, 0.05), (1.4, 0.95, -0.35)], radius=0.125, mat=P.cloth("coat", (0.8, 0.82, 0.84)), parent=hand)
    if fa: bk.location = (0, 0, -50)
    L.area("k", (-1.8, -1.6, 2.6), (0, 0.3, 0.2), 60, 1.0, (1, 0.95, 0.86)); L.area("b", (1.5, 3, 1.6), (0, 0.5, 0.2), 90, 1.4, (0.5, 0.8, 1)); L.area("bk", (0, 1.8, 0.9), (0, 0, 0.3), 22, 0.7, (1, 0.9, 0.6)); cam = L.camera((0, 0, 0), (0, 0, 0), lens=48, fstop=2.8, focus=2); P.portrait_lens(cam, s, 0.75)

    def update(f):
        c_ = bpy.context.scene.cycles; c_.transmission_bounces = 8; c_.max_bounces = 9; c_.glossy_bounces = 3; t = f / 719.0; e = sm(t); up = sm((f - 330) / 110); tl = 1.15 * sm((f - 430) / 230); hand.location = Vector((1.6, 1.0, 0.1)) * (1 - sm((f - 210) / 110)); bk.location = (0, 0, 0.75 * up) if not fa else (0, 0, -50); bk.rotation_euler = (tl, 0, 0); lv = 0.36; lq.t.nodes["mp"].inputs["Rotation"].default_value = (0, 0, f * 0.02 + 0.0); lq.t.nodes["mp"].inputs["Location"].default_value = (0, 0, f * 0.0009)
        co = []; sl = math.tan(min(1.15, tl))
        for i in range(rows):
            for j in range(n):
                a = j * 6.28319 / n; r = 0.201; x, y = r * math.cos(a), r * math.sin(a); top = min(0.575, max(0.03, lv - 0.12 * sm(tl) - y * sl * 0.92 + (0.012 * math.sin(3 * a + f * 0.12)) * (1 - 0.6 * sm(tl)) + (0.018 if tl == 0 else 0) * 1))
                if i < 6: co.append((x, y, 0.021 + (top - 0.021) * i / 5))
                else: q = 1 - (i - 6) / 5.0; xx, yy = x * q, y * q; vz = -0.05 * (1 - q) ** 2 * (1 - sm(tl)); co.append((xx, yy, min(0.575, max(0.03, lv - 0.12 * sm(tl) - yy * sl * 0.92 + vz + 0.008 * math.sin(7 * q + 3 * a + f * 0.12)))))
        co += [(0, 0, 0.021)] * 2; ml.vertices.foreach_set("co", np.array(co, np.float32).ravel()); ml.update()
        if fa: cp = Vector((-1.5 + 2.2 * e, -0.9, 0.85 - 0.2 * e)); tg = Vector((-0.5 + 1.0 * e, 0.85, 0.02))
        else: cp = Vector((-0.75 + 0.75 * e, -2.0 + 0.15 * e, 0.6 + 0.62 * up)); tg = Vector((0.06, 0, 0.3 + 0.75 * up))
        L.aim(cam, cp, tg); cam.data.dof.focus_distance = (cp - tg).length - (0.15 if not fa else 0)
    return P.at720(update, s)
