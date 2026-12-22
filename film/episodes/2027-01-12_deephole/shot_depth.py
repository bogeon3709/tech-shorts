"""에베레스트보다 깊게 (3장): 잘라 낸 땅속 단면에 눈 덮인 에베레스트산을 통째로 넣은 비교 모형. 옆에 가느다란 구멍이 산보다 더 아래까지 빛나며 내려감.
카메라: 땅 위 시추탑 모형에서 구멍을 따라 아래로 → 물러나 산과 구멍을 한눈에. 0~719. 단위 1 = 1km."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def build(s):
    P.reset(s); P.look(exposure=0.0, bloom=0.7); rnd = random.Random(61); M = P.steel_set()
    P.day_sky(elev=30, rot=140, strength=0.12, haze=0.8); P.sun(direction=Vector((0.55, 0.72, -0.5)).normalized(), energy=4.4, angle=1.2, color=(1, 0.95, 0.88))
    nt = P.NT("cut"); tc = nt.n("ShaderNodeTexCoord").outputs["Object"]; sp = nt.n("ShaderNodeSeparateXYZ"); nt.l(tc, sp.inputs[0]); n1 = P.noise(nt, tc, 0.3, 7.0); n2 = P.noise(nt, tc, 3.0, 9.0, 0.66); h = nt.math("ADD", sp.outputs["Z"], nt.math("MULTIPLY", n1, 3.0)); r = nt.n("ShaderNodeValToRGB"); nt.l(nt.mr(h, -7.5, 9.0), r.inputs[0]); e = r.color_ramp.elements; cs = [(0.0, (0.5, 0.12, 0.05)), (0.22, (0.33, 0.13, 0.09)), (0.42, (0.46, 0.27, 0.21)), (0.62, (0.36, 0.3, 0.27)), (0.8, (0.28, 0.31, 0.3)), (1.0, (0.4, 0.36, 0.3))]
    e[0].color = (*cs[0][1], 1); e[1].color = (*cs[-1][1], 1); [setattr(e.new(p), "color", (*c, 1)) for p, c in cs[1:-1]]
    band = nt.mr(nt.math("SINE", nt.math("MULTIPLY", h, 5.2)), 0.2, 0.9, 0.0, 0.45); c = P.mixc(nt, band, P.mixc(nt, nt.mr(n2, 0.4, 0.75, 0, 0.6), r.outputs[0], (0.09, 0.07, 0.06)), (0.13, 0.1, 0.09)); pb = nt.n("ShaderNodeBsdfPrincipled", Roughness=0.8); nt.l(c, pb.inputs["Base Color"]); bp = nt.n("ShaderNodeBump", Strength=0.8, Distance=0.12); nt.l(n2, bp.inputs["Height"]); nt.l(bp.outputs[0], pb.inputs["Normal"]); nt.l(pb.outputs[0], nt.out.inputs[0])
    blk = L.box(70, 12, 17, loc=(0, 6, -8.5), mat=nt.m)
    if s.get("portrait"): L.box(70, 12, 40, loc=(0, 6, -36.99), mat=P.ground_mat("deep", (0.34, 0.09, 0.045), (0.2, 0.05, 0.03), 0.3, 0.8, 0.2).m)
    for sx, sy, sz, loc in ((14.6, 9.6, 9.5, (3.2, 3.4, -4.6)), (0.62, 2, 12.4, (-6.6, 0, -6.06))): o = L.box(sx, sy, sz, loc=loc); o.hide_render = True; m = blk.modifiers.new("b", "BOOLEAN"); m.object = o; m.operation = "DIFFERENCE"; m.solver = "EXACT"
    L.box(70, 12, 0.12, loc=(0, 6, 0.05), mat=L.principled("sn", (0.88, 0.92, 0.97), rough=0.7))
    n = 420; xs = np.linspace(-6.9, 6.9, n); X, Y = np.meshgrid(xs, xs); a = P.fbm(n, 9, 13, 5); b = P.fbm(n, 8, 23, 11); th = np.arctan2(Y, X + 1e-6); rr = np.hypot(X, Y * 1.25); ridge = np.abs(np.sin(1.5 * th + 0.6 + 1.6 * a)); H = 8.85 * np.clip(1 - rr / 6.6, 0, 1) ** 1.12 * (0.74 + 0.26 * ridge) + (2.2 * a + 1.7 * np.abs(b)) * np.clip(rr / 2.5, 0, 1) * np.clip((6.6 - rr) / 2, 0, 1); H = np.maximum(H * 8.85 / H.max(), 0)
    mt = P.NT("mt"); g = mt.n("ShaderNodeNewGeometry"); sn = mt.n("ShaderNodeSeparateXYZ"); mt.l(g.outputs["Normal"], sn.inputs[0]); t2 = mt.n("ShaderNodeTexCoord").outputs["Object"]; nz = P.noise(mt, t2, 1.6, 10.0, 0.7); c2 = P.mixc(mt, mt.mr(mt.math("ADD", sn.outputs["Z"], mt.math("MULTIPLY", nz, 0.5)), 0.74, 0.92), P.mixc(mt, nz, (0.12, 0.12, 0.14), (0.3, 0.28, 0.27)), (0.93, 0.96, 1.0)); p2 = mt.n("ShaderNodeBsdfPrincipled", Roughness=0.75); mt.l(c2, p2.inputs["Base Color"]); b2 = mt.n("ShaderNodeBump", Strength=0.9, Distance=0.12); mt.l(nz, b2.inputs["Height"]); mt.l(b2.outputs[0], p2.inputs["Normal"]); mt.l(p2.outputs[0], mt.out.inputs[0])
    mo, _ = P.heightfield(H.astype(np.float32), 13.8, (3.2, 4.2, -9.33), mt.m, "everest"); mo.scale = (1, 0.62, 1); [P.point("ml", (x, -1.5, -3), 900, (0.8, 0.9, 1), 1.0) for x in (-1, 7)]
    bar = L.cyl(0.14, 1, mat=L.glow("bar", (1, 0.34, 0.07), 7), verts=24); tip = P.point("tip", (0, 0, 0), 260, (1, 0.45, 0.12), 0.3)
    tw = L.empty("tw"); tw.location = (-6.6, 0.7, 0.1); L.lathe([(0.62, 0), (0.56, 0.6), (0.5, 0.6), (0.28, 2.2), (0.28, 2.5), (0, 2.5)], mat=L.principled("tw", (0.2, 0.35, 0.5), rough=0.6), parent=tw, steps=4); pr = [L.box(rnd.uniform(0.5, 1), 0.5, 0.35, loc=(-6.6 + d, 0.9, 0.28), mat=M["white"]) for d in (-1.8, 1.4, 2.6)]
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=36); cam.data.clip_end = 5000; P.portrait_lens(cam, s, 0.62)

    def update(f):
        t = f / 719.0; d = 12.0 * sm(t / 0.62); bar.scale = (1, 1, max(0.05, d)); bar.location = (-6.6, 0.25, -d / 2); tip.location = (-6.6, -0.35, -d); k = sm((t - 0.3) / 0.45)
        L.aim(cam, Vector((-8.5, -9.5, 1.5 - d * 0.75)).lerp(Vector((-1.5 + 2 * t, -25.5, -4.6)), k), Vector((-6.3, 0, 0.6 - d * 0.9)).lerp(Vector((-0.6, 0, -5.9)), k))
    return P.at720(update, s)
