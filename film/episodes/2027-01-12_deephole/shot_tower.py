"""콜라 시추탑 (3장): 북극 눈벌판, 60m 넘는 높은 탑 건물(판을 덧댄 시추탑)과 낮은 건물들, 눈보라. 낮은 해.
카메라: 눈밭 위에서 다가가며 탑을 올려다봄 → 하늘에서 돌아봄. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def snowland(size=1600.0, n=420, amp=9, flat=70, seed=5):
    xs = np.linspace(-size / 2, size / 2, n); X, Y = np.meshgrid(xs, xs); r = np.hypot(X, Y); H = (amp * P.fbm(n, 7, seed, 6) * np.clip((r - flat) / 60, 0.06, 1)).astype(np.float32)
    nt = P.NT("snow"); tc = nt.n("ShaderNodeTexCoord").outputs["Object"]; n1 = P.noise(nt, tc, 0.07, 8.0); n2 = P.noise(nt, tc, 1.2, 8.0)
    c = P.mixc(nt, nt.mr(n1, 0.6, 0.68), (0.86, 0.9, 0.96), (0.2, 0.18, 0.16)); pb = nt.n("ShaderNodeBsdfPrincipled", Roughness=0.7); nt.l(c, pb.inputs["Base Color"]); bp = nt.n("ShaderNodeBump", Strength=0.6, Distance=0.25); nt.l(n2, bp.inputs["Height"]); nt.l(bp.outputs[0], pb.inputs["Normal"]); nt.l(pb.outputs[0], nt.out.inputs[0])
    P.heightfield(H, size, mat=nt.m, name="snow"); fs = 24000.0; fn = 260; fx = np.linspace(-fs / 2, fs / 2, fn); FX, FY = np.meshgrid(fx, fx); FR = np.hypot(FX, FY)
    P.heightfield((np.clip(P.fbm(fn, 7, 8, 9) + 0.12, 0, None) * 1500 * np.clip((FR - 1800) / 3500, 0, 1) - 14).astype(np.float32), fs, mat=nt.m, name="far"); return H


def panel(name, a, b, k=0.9):
    nt = P.NT(name); tc = nt.n("ShaderNodeTexCoord").outputs["Object"]; sp = nt.n("ShaderNodeSeparateXYZ"); nt.l(tc, sp.inputs[0]); n1 = P.noise(nt, tc, 0.25, 9.0, 0.7)
    ln = nt.math("MAXIMUM", nt.mr(nt.math("ABSOLUTE", nt.math("SINE", nt.math("MULTIPLY", sp.outputs["Z"], k))), 0.06, 0.0), nt.mr(nt.math("ABSOLUTE", nt.math("SINE", nt.math("MULTIPLY", nt.math("ADD", sp.outputs["X"], sp.outputs["Y"]), k * 1.3))), 0.06, 0.0))
    c = P.mixc(nt, nt.math("MULTIPLY", ln, 0.7), P.mixc(nt, nt.mr(n1, 0.5, 0.72), a, b), (0.05, 0.05, 0.05)); pb = nt.n("ShaderNodeBsdfPrincipled", Roughness=0.6, Metallic=0.15); nt.l(c, pb.inputs["Base Color"]); bp = nt.n("ShaderNodeBump", Strength=0.5, Distance=0.1); nt.l(nt.math("ADD", n1, ln), bp.inputs["Height"]); nt.l(bp.outputs[0], pb.inputs["Normal"]); nt.l(pb.outputs[0], nt.out.inputs[0]); return nt.m


def build(s):
    P.reset(s); P.look(exposure=0.1, bloom=0.5); rnd = random.Random(6); M = P.steel_set(); H = snowland()
    P.day_sky(elev=7, rot=300, strength=0.13, haze=1.6); P.sun(direction=Vector((0.82, -0.42, -0.24)).normalized(), energy=4.2, angle=0.9, color=(1, 0.8, 0.6))
    wl = panel("wall", (0.6, 0.64, 0.66), (0.34, 0.22, 0.15)); bl = panel("blue", (0.14, 0.27, 0.4), (0.3, 0.19, 0.12)); sn = L.principled("sn", (0.9, 0.93, 0.98), rough=0.7); win = L.glow("win", (1, 0.72, 0.36), 5)
    def tap(w0, w1, z0, z1, m, xy=(0, 0)): v = [(sx * w + xy[0], sy * w + xy[1], z) for z, w in ((z0, w0), (z1, w1)) for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1))]; me = bpy.data.meshes.new("t"); me.from_pydata(v, [], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)]); me.materials.append(m); o = bpy.data.objects.new("t", me); bpy.context.collection.objects.link(o)
    tap(13, 12, 0, 20, bl); tap(11, 6.2, 20, 58, wl); tap(6.4, 6.0, 58, 66, bl); L.box(13, 13, 0.7, loc=(0, 0, 66.3), mat=sn); L.box(26.5, 26.5, 0.6, loc=(0, 0, 20.2), mat=sn)
    P.struts([((0, 0, 66), (0, 0, 78))], 0.18, M["red"], "mast"); L.sphere(0.5, loc=(0, 0, 78), mat=L.glow("red", (1, 0.05, 0.02), 60), seg=12)
    for (x, y, sx, sy, h, m) in ((34, 6, 34, 22, 12, wl), (-36, 14, 30, 18, 9, bl), (28, -26, 16, 12, 7, bl), (-30, -20, 14, 22, 8, wl), (66, 26, 26, 16, 8, bl)): L.box(sx, sy, h, loc=(x, y, h / 2), mat=m); L.box(sx + 1, sy + 1, 0.8, loc=(x, y, h + 0.3), mat=sn); [L.box(1.6, 0.15, 1.5, loc=(x - sx / 2 + 3 + k * 3.6, y - sy / 2 - 0.05, h * 0.55), mat=win) for k in range(int(sx / 3.7))]
    for k in range(5): L.box(1.5, 0.15, 1.8, loc=(-7 + k * 3.5, -12.9, 9), mat=win)
    for x in (50, 54): L.cyl(1.3, 26, loc=(x, 10, 13), mat=M["steel"], verts=20)
    for k in range(26): L.cyl(0.2, 24, loc=(-14 + (k % 9) * 0.45, -40, 0.4 + (k // 9) * 0.42), rot=(0, math.pi / 2, 0.05), mat=M["dark"], verts=10)
    t1 = P.truck(M, "t1", "red"); t1.location = (12, -34, 0.2); t1.rotation_euler = (0, 0, 1.2); t2 = P.truck(M, "t2", "yel"); t2.location = (-20, -46, 0.2); t2.rotation_euler = (0, 0, -1.4)
    fl = P.snowflakes(900, 16, rnd); cam = L.camera((0, 0, 0), (0, 0, 0), lens=25); cam.data.clip_end = 40000; P.portrait_lens(cam, s, 0.7)

    def update(f):
        t = f / 719.0; k = sm((t - 0.35) / 0.45); a = -1.95 + 0.9 * t; c1 = Vector((-44 + 14 * t, -104 + 46 * t, 4 + 3 * t)); c2 = Vector((math.cos(a) * 118, math.sin(a) * 118, 62)); cp = c1.lerp(c2, k); L.aim(cam, cp, Vector((2, 0, 27 + 3 * k))); P.move_flakes(fl, 16, f, cp, (0.16, 0.05), 0.045)
    return P.at720(update, s)
