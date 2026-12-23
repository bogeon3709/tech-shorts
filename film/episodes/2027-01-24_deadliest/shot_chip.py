"""반도체 세정 (2장): 어두운 둥근 진공 방, 웨이퍼가 놓인 판과 노즐판, 보랏빛 플라스마. 벽에 쌓인 때가 가스에 닿아 사라지며 벽이 거울처럼 깨끗해짐. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def build(s):
    P.reset(s); P.look(exposure=0.1, bloom=0.7); L.world("studio_small_09", 0.12, 0.6, bg=(0.004, 0.004, 0.008)); M = P.smats(); rnd = random.Random(2); nt = P.NT("dirty"); tc = nt.n("ShaderNodeTexCoord").outputs["Object"]; a = P.noise(nt, tc, 2.2, 8.0); th = nt.n("ShaderNodeValue", "th"); k = nt.mr(nt.math("SUBTRACT", a, th.outputs[0]), 0.0, 0.05); pb = nt.n("ShaderNodeBsdfPrincipled"); nt.l(P.mixc(nt, k, (0.75, 0.77, 0.8), (0.07, 0.045, 0.03)), pb.inputs["Base Color"]); nt.l(nt.math("SUBTRACT", 1.0, k), pb.inputs["Metallic"]); nt.l(nt.mr(k, 0, 1, 0.12, 0.9), pb.inputs["Roughness"]); ed = nt.math("MULTIPLY", nt.mr(nt.math("ABSOLUTE", nt.math("SUBTRACT", nt.math("SUBTRACT", a, th.outputs[0]), 0.02)), 0.02, 0.0), 5.0); pb.inputs["Emission Color"].default_value = (0.6, 0.3, 1, 1); nt.l(ed, pb.inputs["Emission Strength"]); nt.l(pb.outputs[0], nt.out.inputs[0])
    n = 96; me = bpy.data.meshes.new("wall"); A = np.linspace(math.radians(-20), math.radians(200), n); me.from_pydata([(2.0 * math.cos(t), 2.0 * math.sin(t), z) for z in (0, 1.7) for t in A], [], [(i, n + i, n + i + 1, i + 1) for i in range(n - 1)]); [setattr(p, "use_smooth", True) for p in me.polygons]; me.materials.append(nt.m); o = bpy.data.objects.new("wall", me); bpy.context.collection.objects.link(o); L.cyl(2.0, 0.1, loc=(0, 0, -0.05), mat=nt.m, verts=96); L.cyl(1.25, 0.16, loc=(0, 0, 0.16), mat=M["steel"], verts=96, bevel=0.03); L.cyl(0.25, 0.3, loc=(0, 0, 0.0), mat=M["dark"], verts=40); wf = L.principled("wafer", (0.12, 0.16, 0.32), metal=0.85, rough=0.12, coat=1); L.cyl(1.1, 0.012, loc=(0, 0, 0.25), mat=wf, verts=128); gd = L.principled("grid", (0.55, 0.4, 0.75), metal=1, rough=0.2)
    for i in range(-8, 9):
        for j in range(-8, 9):
            if math.hypot(i + 0.5 * (abs(i) == 8), j) * 0.125 < 0.95: L.box(0.112, 0.112, 0.003, loc=(i * 0.125, j * 0.125, 0.2575), mat=gd if (i * 3 + j * 5) % 7 else wf)
    L.cyl(1.35, 0.14, loc=(0, 0, 1.45), mat=M["steel"], verts=96, bevel=0.03); hl = L.principled("hole", (0.01, 0.01, 0.012), rough=0.5); [L.cyl(0.02, 0.01, loc=(1.2 * math.sqrt(q) * math.cos(q * 700), 1.2 * math.sqrt(q) * math.sin(q * 700), 1.377), mat=hl, verts=10) for q in np.linspace(0.01, 1, 150)]
    pv = P.fume("pls", (0.55, 0.2, 1.0), 0.16, 2.0, 6.0); d = L.cyl(1.3, 0.75, loc=(0, 0, 0.9), mat=pv.m, verts=64); d.visible_shadow = False; lt = P.point("pl", (0, 0, 0.85), 70, (0.6, 0.3, 1), 0.5); gs = P.spray(420, L.glow("gas", (0.8, 0.6, 1), 5), rnd, 0.006, 0.013, 1); L.area("k", (-2.5, -4, 3.5), (0, 0, 0.5), 70, 1.5, (0.8, 0.9, 1)); cam = L.camera((0, 0, 0), (0, 0, 0), lens=30); P.portrait_lens(cam, s, 0.65)

    def update(f):
        t = f / 719.0; e = sm(t); nt.t.nodes["th"].outputs[0].default_value = 0.2 + 0.62 * sm((f - 60) / 520); lt.data.energy = 70 * (1 + 0.12 * math.sin(f * 0.6)); pv.t.nodes["mp"].inputs["Location"].default_value = (0.3 * math.sin(f * 0.01), f * 0.004, -f * 0.006)
        for o_, a_, b, c, d_ in gs: u = (f * 0.006 * (0.6 + a_) + b) % 1; r = 0.25 + 1.7 * u ** 1.3; h = c * 6.28 + u * 0.8; o_.location = (r * math.cos(h), r * math.sin(h), 1.35 - 1.0 * d_ * math.sin(u * 2.4) + 0.05 * math.sin(f * 0.05 + a_ * 9))
        a_ = -1.9 + 0.7 * e; L.aim(cam, Vector((3.7 * math.cos(a_), 3.7 * math.sin(a_), 1.25 - 0.2 * e)), Vector((0, 0.35, 0.72)))
    return P.at720(update, s)
