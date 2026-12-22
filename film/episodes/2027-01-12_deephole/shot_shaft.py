"""12km 하강 (3장): 구멍 속을 드릴과 함께 끝없이 내려감. 벽 색이 회색 → 분홍 화강암 → 검붉게 → 뜨겁게 빛남. 불꽃 파편.
"plastic": true 면 맨 밑바닥: 벽이 물러져 드릴을 조여 들어옴(구멍이 메워짐). 0~719. 단위: 구멍 반지름 1."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def build(s):
    P.reset(s); P.look(exposure=0.7, bloom=0.8); rnd = random.Random(77); M = P.steel_set(); pl = s.get("plastic")
    w = P.NT("wd", "world"); bg = w.n("ShaderNodeBackground"); bg.inputs[0].default_value = (0.03, 0.035, 0.045, 1); w.l(bg.outputs[0], w.out.inputs[0])
    nt = P.NT("rock"); tc = nt.n("ShaderNodeTexCoord"); mp = nt.n("ShaderNodeMapping", "mp"); nt.l(tc.outputs["Object"], mp.inputs[0]); v = mp.outputs[0]; n1 = P.noise(nt, v, 1.1, 8.0, 0.62); n2 = P.noise(nt, v, 7.0, 8.0, 0.7); sp = nt.n("ShaderNodeSeparateXYZ"); nt.l(v, sp.inputs[0])
    band = nt.mr(nt.math("SINE", nt.math("ADD", nt.math("MULTIPLY", sp.outputs["Z"], 1.1), nt.math("MULTIPLY", n1, 7))), -0.4, 0.7)
    A = nt.n("ShaderNodeRGB", "ca"); B = nt.n("ShaderNodeRGB", "cb"); c = P.mixc(nt, band, A.outputs[0], B.outputs[0]); c = P.mixc(nt, nt.mr(n2, 0.5, 0.75, 0, 0.7), c, (0.05, 0.04, 0.04))
    pb = nt.n("ShaderNodeBsdfPrincipled", Roughness=0.62); nt.l(c, pb.inputs["Base Color"]); ht = nt.n("ShaderNodeValue", "hot"); vo = nt.n("ShaderNodeTexVoronoi", Scale=2.4, _feature="DISTANCE_TO_EDGE"); nt.l(nt.n("ShaderNodeVectorMath", _operation="ADD").outputs[0], vo.inputs["Vector"]); ad = [x for x in nt.t.nodes if x.type == "VECT_MATH"][-1]; nt.l(v, ad.inputs[0]); nt.l(nt.n("ShaderNodeVectorMath", "sc", _operation="SCALE").outputs[0], ad.inputs[1]); sc = nt.t.nodes["sc"]; cc = nt.n("ShaderNodeCombineXYZ"); nt.l(n2, cc.inputs[0]); nt.l(n1, cc.inputs[1]); nt.l(cc.outputs[0], sc.inputs[0]); sc.inputs["Scale"].default_value = 0.7
    ck = nt.mr(vo.outputs["Distance"], 0.0, 0.1, 1.0, 0.0); gl = nt.math("ADD", nt.math("MULTIPLY", nt.math("MULTIPLY", nt.math("POWER", ck, 2.5), nt.mr(n1, 0.42, 0.62, 0.0, 1.0)), 7.0), nt.mr(n1, 0.45, 0.75, 0.0, 1.4)); em = nt.math("MULTIPLY", gl, ht.outputs[0]); pb.inputs["Emission Color"].default_value = (1, 0.2, 0.025, 1); nt.l(em, pb.inputs["Emission Strength"])
    bp = nt.n("ShaderNodeBump", Strength=0.9, Distance=0.14); nt.l(nt.math("ADD", n1, nt.math("MULTIPLY", n2, 0.35)), bp.inputs["Height"]); nt.l(bp.outputs[0], pb.inputs["Normal"]); nt.l(pb.outputs[0], nt.out.inputs[0])
    nz, na = 260, 160; zz = np.linspace(8, -22, nz); th = np.linspace(0, 2 * np.pi, na, endpoint=False); Z, T = np.meshgrid(zz, th, indexing="ij"); i = np.arange(nz - 1)[:, None] * na; j = np.arange(na)[None, :]; F_ = np.stack([i + j, i + (j + 1) % na, i + na + (j + 1) % na, i + na + j], -1).reshape(-1, 4)
    me = bpy.data.meshes.new("wall"); me.from_pydata(np.stack([np.cos(T), np.sin(T), Z], -1).reshape(-1, 3).tolist(), [], F_.tolist()); [setattr(p, "use_smooth", True) for p in me.polygons]; me.materials.append(nt.m); wl = bpy.data.objects.new("wall", me); bpy.context.collection.objects.link(wl); bot = L.cyl(1.6, 0.4, loc=(0, 0, -9.6), mat=nt.m, verts=64)
    g = L.empty("drill"); st = P.rusty("dst", (0.5, 0.5, 0.52), 0.22, 3, 0.9); L.cyl(0.2, 24, loc=(0, 0, 11.2), mat=st, parent=g, verts=40)
    for k in range(6): L.cyl(0.27, 0.7, loc=(0, 0, 1.2 + k * 3.4), mat=st, parent=g, verts=40, bevel=0.05)
    L.cyl(0.42, 1.5, loc=(0, 0, -0.4), mat=st, parent=g, verts=48, bevel=0.08); cone = L.principled("cone", (0.75, 0.55, 0.2), metal=1, rough=0.25); C = []
    for k in range(3):
        a = k * 2.094; e = L.empty("ce"); e.parent = g; e.location = (0.36 * math.cos(a), 0.36 * math.sin(a), -1.45); e.rotation_euler = (0, 0.75, a); q = L.empty("cs"); q.parent = e; L.lathe([(0.0, 0.34), (0.16, 0.3), (0.34, 0.0), (0.36, -0.12), (0.0, -0.16)], mat=cone, parent=q, steps=40)
        for r_, z_, m_ in ((0.35, -0.03, 16), (0.27, 0.11, 13), (0.18, 0.25, 9)): [L.sphere(0.05, loc=(r_ * math.cos(b * 6.283 / m_), r_ * math.sin(b * 6.283 / m_), z_), mat=st, parent=q, seg=10) for b in range(m_)]
        C.append(q); L.box(0.2, 0.26, 0.8, loc=(0.4 * math.cos(a), 0.4 * math.sin(a), -1.05), rot=(0, 0, a), mat=st, parent=g, bevel=0.05)
    sm_ = L.principled("spk", (1, 0.5, 0.1), emit=(1, 0.5, 0.12), estr=35); sp = P.spray(320, sm_, rnd, 0.006, 0.02); ch = P.spray(420, L.principled("chip", (0.3, 0.26, 0.24), rough=0.9), rnd, 0.006, 0.026)
    k1 = P.point("k1", (0, 0, 0), 60, (0.8, 0.9, 1.0), 0.25); k2 = P.point("k2", (0, 0, 0), 40, (1, 0.6, 0.25), 0.2); cam = L.camera((0, 0, 0), (0, 0, 0), lens=17); P.portrait_lens(cam, s, 0.75)
    pal = [(0, (0.32, 0.3, 0.27), (0.17, 0.16, 0.15)), (0.25, (0.26, 0.31, 0.29), (0.13, 0.17, 0.17)), (0.5, (0.52, 0.3, 0.25), (0.3, 0.2, 0.18)), (0.75, (0.34, 0.15, 0.11), (0.16, 0.08, 0.07)), (1.01, (0.2, 0.06, 0.035), (0.1, 0.03, 0.02))]

    def update(f):
        t = f / 719.0; dep = 1.0 if pl else t
        for (t0, a0, b0), (t1, a1, b1) in zip(pal, pal[1:]):
            if t0 <= min(dep, 1.0) < t1 or (t1 > 1 and dep >= t0): u = min(1, (dep - t0) / (t1 - t0)); A.outputs[0].default_value = (*[x + (y - x) * u for x, y in zip(a0, a1)], 1); B.outputs[0].default_value = (*[x + (y - x) * u for x, y in zip(b0, b1)], 1)
        ht.outputs[0].default_value = (0.32 if pl else 0.42) * sm((dep - 0.62) / 0.38); sq = sm((t - 0.12) / 0.75) if pl else 0
        spd = 0.0 if pl else 1.0; off = -(f * 0.055 + 0.00004 * f * f) * spd; mp.inputs["Location"].default_value = (0, 0, off)
        up = 10.0 * sm((t - 0.08) / 0.5) if pl else 0; cu = 0.0
        R = 1.05 + 0.07 * np.sin(3 * T + 1.7 * (Z + off)) + 0.05 * np.sin(5 * T - 2.3 * (Z + off)) + 0.04 * np.sin(9 * T + 5 * (Z + off))
        if pl: cz = np.clip((-0.6 + 0.8 * sq - Z) / 2.2, 0, 1); R = R * (1 - 0.94 * cz * min(1, sq * 1.6)) + 0.05 * np.sin(4 * T + Z * 2 + f * 0.03) * sq
        co = np.stack([R * np.cos(T), R * np.sin(T), Z], -1).astype(np.float32); me.vertices.foreach_set("co", co.ravel()); me.update()
        g.location = (0.02 * math.sin(f * 1.1), 0.02 * math.cos(f * 1.3), up); g.rotation_euler = (0, 0, f * (0.16 if not pl else 0.05)); [setattr(q, "rotation_euler", (0, 0, -f * 0.42)) for q in C]
        for i, (o, a, b, c_, d) in enumerate(sp): u = (f * 0.03 * (0.6 + c_) + b) % 1; r = 0.3 + 0.68 * u; q = a * 6.283 + f * 0.1; o.location = (r * math.cos(q), r * math.sin(q), -1.7 + up + (0.5 + 2.6 * d) * u - 0.8 * u * u); o.hide_render = bool(pl and f > 120)
        for o, a, b, c_, d in ch: u = (f * 0.012 * (0.6 + c_) + b) % 1; r = 0.5 + 0.45 * d; q = a * 6.283 + f * 0.03; o.location = (r * math.cos(q), r * math.sin(q), -1.8 + up + 9 * u); o.hide_render = bool(pl) or u > 0.42
        up = cu if pl else up; k1.location = (0.55, -0.55, up + 1.4); k1.data.energy = 60 * (1 - 0.5 * sm(dep)); k2.location = (-0.5, 0.4, up - 1.2); k2.data.energy = 60; bot.location.z = -2.05 if not pl else -9
        a = 0.6 + 1.1 * t; z = up + 2.6 - (0.9 * sm(t) if not pl else -0.3); L.aim(cam, Vector((0.72 * math.cos(a), 0.72 * math.sin(a), z)), Vector((-0.05, 0, up - 1.35)))
    return P.at720(update, s)
