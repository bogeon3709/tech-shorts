"""거꾸로 흐르는 운하 → 폭포 (1장): 텅 빈 호수의 거대한 진흙 구덩이로 운하 물이 거꾸로 쏟아져 50m 폭포가 됨.
바지선 한 척이 물살에 밀려와 끝에서 기울어 떨어짐. 카메라: 운하 위에서 물길을 따라 폭포 끝을 넘어 아래에서 올려다봄. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []
HH = 50.0


def build(s):
    P.reset(s); P.look(exposure=0.4, bloom=0.35)
    rnd = random.Random(17); M = P.steel_set()
    P.day_sky(elev=28, rot=120, strength=0.13, haze=1.3); P.sun(direction=Vector((0.55, 0.42, -0.5)).normalized(), energy=5.0, angle=0.8, color=(1, 0.92, 0.8))
    n, size = 560, 1100.0; xs = np.linspace(-size / 2, size / 2, n); X, Y = np.meshgrid(xs, xs); a = P.fbm(n, 8, 7, 6); b = P.fbm(n, 7, 11, 24)
    calm = np.clip((np.abs(X) - 26) / 45, 0, 1); edge = Y + (46 * a + 14 * b) * calm + 0.0016 * X ** 2 * np.sign(1)     # y>0 땅, y<0 구덩이
    cliff = np.clip((edge + 26) / 26, 0, 1); cliff = cliff ** 0.55
    H = -HH - 6 + (HH + 6) * cliff + 5 * a + 5.0 * b * (1 - cliff * 0.8) - 12 * np.clip((-edge - 80) / 200, 0, 1)
    ch = np.clip(1 - np.abs(X) / 27, 0, 1); H = np.where(ch > 0, H - 9 * np.minimum(1, ch * 2.6) * cliff, H + 1.6 * np.exp(-((np.abs(X) - 34) / 8) ** 2) * cliff)
    gt = P.NT("mudland"); tc = gt.n("ShaderNodeTexCoord").outputs["Object"]; sp_ = gt.n("ShaderNodeSeparateXYZ"); gt.l(tc, sp_.inputs[0]); n1 = P.noise(gt, tc, 0.035, 8.0); n2 = P.noise(gt, tc, 0.5, 9.0, 0.65)
    strat = gt.mr(gt.math("SINE", gt.math("ADD", gt.math("MULTIPLY", sp_.outputs["Z"], 0.75), gt.math("MULTIPLY", n1, 9))), -0.3, 0.6)
    mud = P.mixc(gt, strat, (0.17, 0.1, 0.055), (0.33, 0.21, 0.12)); top = P.mixc(gt, n2, (0.07, 0.11, 0.03), (0.17, 0.18, 0.07)); c = P.mixc(gt, gt.mr(gt.math("ADD", sp_.outputs["Z"], gt.math("MULTIPLY", n2, 3)), -1.0, 1.0), mud, top)
    pb = gt.n("ShaderNodeBsdfPrincipled", Roughness=0.62); gt.l(c, pb.inputs["Base Color"]); bp = gt.n("ShaderNodeBump", Strength=0.9, Distance=0.9); gt.l(n2, bp.inputs["Height"]); gt.l(bp.outputs[0], pb.inputs["Normal"]); gt.l(pb.outputs[0], gt.out.inputs[0])
    P.heightfield(H.astype(np.float32), size, mat=gt.m, name="land")
    fs = 14000.0; fn = 220; fx = np.linspace(-fs / 2, fs / 2, fn); FX, FY = np.meshgrid(fx, fx); FR = np.hypot(FX, FY + 300); P.heightfield((np.clip((FR - 900) * 0.12, 0, 46) - 62 + 26 * P.fbm(fn, 6, 2, 7)).astype(np.float32), fs, mat=gt.m, name="far")
    pr = P.tree_protos(9); P.forest(H, size, 6500, pr, rnd, lambda x, y, z: z > -1.2 and y > 12 and abs(x) > 44 and not (20 < x < 95 and y < 170), 12, 23)
    # 운하 물 (흐름 줄무늬) + 폭포 판
    cw = P.fallwater("canal", 0.16, 0.16, (0.2, 0.2, 0.12)); cn = cw.t.nodes; cn["mp"].inputs["Scale"].default_value = (0.2, 0.03, 0.2)
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=40, y_subdivisions=200, size=1, location=(0, 277, -3.2)); can = bpy.context.object; can.scale = (58, 560, 1); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); can.data.materials.append(cw.m)
    fw = P.fallwater("fall", 0.16, 0.022, (0.36, 0.29, 0.18)); m1, m2 = 150, 110; V = []; F_ = []
    for j in range(m2 + 1):
        u = j / m2
        for i in range(m1 + 1):
            x = (i / m1 - 0.5) * (46 + 10 * u); y = -2 - 26 * u ** 0.55 * (1 + 0.08 * math.sin(i * 0.4)) + 0.7 * math.sin(i * 0.9) * u; z = -3.0 - (HH + 4) * (u ** 1.35)
            if u < 0.04: y = -2
            V.append((x, y, z))
    for j in range(m2):
        for i in range(m1): k = j * (m1 + 1) + i; F_.append((k, k + 1, k + m1 + 2, k + m1 + 1))
    me = bpy.data.meshes.new("fall"); me.from_pydata(V, [], F_); [setattr(p, "use_smooth", True) for p in me.polygons]; me.materials.append(fw.m); fo = bpy.data.objects.new("fall", me); bpy.context.collection.objects.link(fo)
    tx = bpy.data.textures.new("fn", "CLOUDS"); tx.noise_scale = 5; e = L.empty("fe"); d = fo.modifiers.new("d", "DISPLACE"); d.texture = tx; d.strength = 3.0; d.texture_coords = "OBJECT"; d.texture_coords_object = e
    wm = P.calm_water("pool", (0.2, 0.15, 0.08), 0.2, 0.7, 0.1, 0.6); pool, R, T = P.polar(120, 240, 1, 420, wm.m, "pool", 1.7); pool.location = (0, -60, -HH - 3.5)
    wh = L.principled("wh", (0.95, 0.94, 0.9), rough=0.5); sp = P.spray(4000, wh, rnd, 0.035, 0.17)
    mist = P.cloud_volume("mist", density=0.022, scale=1.8, aniso=0.45); mv = L.sphere(1, loc=(0, -52, -HH + 5), mat=mist.m, seg=16); mv.scale = (46, 27, 21)
    bg = P.barge(M, "bg", 46, 11, 0); bg2 = P.barge(M, "bg2", 46, 11, 2)
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=24); cam.data.clip_end = 9000; P.portrait_lens(cam, s, 0.7)

    def update(f):
        cn["mp"].inputs["Location"].default_value = (0, f * 0.028, 0); fw.t.nodes["mp"].inputs["Location"].default_value = (0, 0, f * 0.036); e.location = (0, 0, -f * 1.3); mist.t.nodes["mp"].inputs["Location"].default_value = (0, 0, f * 0.008)
        P.set_polar(pool, R, T, 1.6 * np.exp(-R / 70) * np.sin(R * 0.32 - f * 0.25 + np.sin(4 * T)) + 0.3 * np.sin(R * 0.15 - f * 0.1)); wm.t.nodes["mp"].inputs["Location"].default_value = (0, f * 0.05, 0)
        y = 175 - f * 0.40; tip = sm((8 - y) / 40); y2 = max(y, -34 - max(0, -34 - y) * 0.2)
        bg.location = (3 + 3 * math.sin(f * 0.02), y2, -1.6 - 34 * tip ** 2.2); bg.rotation_euler = (1.05 * tip, 0.08 * math.sin(f * 0.07), 0.12 * math.sin(f * 0.013))
        bg2.location = (-7, 330 - f * 0.4, -1.6); bg2.rotation_euler = (0, 0.05 * math.sin(f * 0.06), 0.1)
        for o, a_, b_, c_, d_ in sp:
            u = (f * 0.02 * (0.6 + c_) + b_) % 1
            if d_ < 0.35: o.location = ((a_ - 0.5) * 48, -3 - 27 * u ** 0.6 - 3 * c_, -3 - HH * u ** 1.5)
            else: o.location = ((a_ - 0.5) * 66 * (1 + 0.4 * u), -38 - 34 * c_ * u, -HH - 3 + (4 + 20 * d_) * 4 * u * (1 - u))
        t = f / 719.0; k = sm((t - 0.36) / 0.3)
        c1 = Vector((34 - 10 * t, 116 - 70 * sm(t * 1.8), 26)); g1 = Vector((0, -30, -14)); c2 = Vector((66 - 26 * t, -150 + 12 * t, -36 + 9 * t)); g2 = Vector((0, -14, -21))
        m = c1.lerp(c2, k) + Vector((52 * math.sin(math.pi * k), 0, 14 * math.sin(math.pi * k))); L.aim(cam, m, g1.lerp(g2, k))
    return P.at720(update, s)
