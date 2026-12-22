"""부글거리는 진흙 (3장): 강철 통 속, 파이프에서 쏟아지는 회갈색 진흙이 수소 거품으로 끓듯 부글거림. 거품이 부풀다 터짐.
카메라: 통 가장자리에서 진흙 표면으로 낮게. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def build(s):
    P.reset(s); P.look(exposure=-0.35, bloom=0.4); rnd = random.Random(52); M = P.steel_set(); L.world("studio_small_03", 0.55, 0.4, bg=(0.05, 0.06, 0.07))
    mm = P.NT("mud"); tc = mm.n("ShaderNodeTexCoord").outputs["Object"]; n1 = P.noise(mm, tc, 1.3, 8.0); c = P.mixc(mm, n1, (0.12, 0.078, 0.05), (0.22, 0.155, 0.105)); pb = mm.n("ShaderNodeBsdfPrincipled", Roughness=0.16); pb.inputs["Coat Weight"].default_value = 0.6; mm.l(c, pb.inputs["Base Color"]); bp = mm.n("ShaderNodeBump", Strength=0.25, Distance=0.05); mm.l(P.noise(mm, tc, 6, 6.0), bp.inputs["Height"]); mm.l(bp.outputs[0], pb.inputs["Normal"]); mm.l(pb.outputs[0], mm.out.inputs[0])
    n, size = 420, 7.0; xs = np.linspace(-size / 2, size / 2, n); X, Y = np.meshgrid(xs, xs); mud, idx = P.heightfield(np.zeros((n, n), np.float32), size, mat=mm.m)
    st = P.rusty("tank", (0.45, 0.47, 0.5), 0.35, 0.7, 0.8); L.box(7.4, 0.25, 2.4, loc=(0, 3.55, 0.2), mat=st, bevel=0.05); [L.box(0.25, 7.4, 2.4, loc=(x, 0, 0.2), mat=st, bevel=0.05) for x in (-3.6, 3.6)]; L.box(9, 0.5, 0.18, loc=(0, 3.6, 1.45), mat=M["yel"], bevel=0.03)
    [L.sphere(0.07, loc=(-3.3 + k * 0.47, 3.4, 1.15), mat=st, seg=12) for k in range(15)]; pp = L.cyl(0.55, 3.4, loc=(-1.6, 3.0, 2.0), rot=(-0.75, 0, 0), mat=M["red"], verts=48); L.torus(0.56, 0.09, loc=(-1.6, 1.85, 0.95), rot=(0.82, 0, 0), mat=st, seg=48)
    fw = P.fallwater("pour", 1.2, 0.35, (0.2, 0.145, 0.1)); cr = fw.t.nodes; [setattr(q.inputs[7], "default_value", (0.42, 0.34, 0.26, 1)) for q in cr if q.type == "MIX"]; po = P.struts([((-1.6, 1.9, 1.0), (-1.6, 1.62, 0.55)), ((-1.6, 1.62, 0.55), (-1.6, 1.52, -0.1))], 0.36, fw.m, "pour", None, 8)
    bub = P.blob_mesh("bub", mm.m, 4); BB = []
    for k in range(95): r = 3.2 * math.sqrt(rnd.random()); a = rnd.uniform(0, 6.28); q = rnd.uniform(0.06, 0.34) * (1.4 if k % 9 == 0 else 1); BB.append((P.inst(bub, (0, 0, -9), 1), r * math.cos(a) * 1.03, r * math.sin(a) * 0.95, q, rnd.random(), rnd.uniform(60, 120)))
    dr = P.spray(420, mm.m, rnd, 0.008, 0.035, 2); vp = P.cloud_volume("vap", density=0.1, scale=1.6, aniso=0.4); vs = L.sphere(1, loc=(0.3, 0.8, 0.9), mat=vp.m, seg=16); vs.scale = (3.4, 2.6, 1.0)
    L.area("k", (3, -3, 5), (0, 0, 0), 420, 2.5, (1, 0.86, 0.68)); L.area("r", (-4, 3, 4), (0, 0, 0), 300, 2, (0.55, 0.75, 1)); cam = L.camera((0, 0, 0), (0, 0, 0), lens=30, fstop=2.8, focus=3); P.portrait_lens(cam, s, 0.7)

    def update(f):
        Z = 0.05 * np.sin(X * 2.2 + f * 0.05) * np.sin(Y * 1.9 - f * 0.043) + 0.09 * np.exp(-((X + 1.6) ** 2 + (Y - 1.5) ** 2) / 0.6) * np.sin(f * 0.3)
        for i, (o, x, y, q, ph, T_) in enumerate(BB):
            u = (f / T_ + ph) % 1.0
            if u < 0.72: g = sm(u / 0.72); o.location = (x, y, -q * 0.75 + q * 0.85 * g); o.scale = (q * (0.6 + 0.4 * g),) * 2 + (q * g + 0.001,)
            else: o.location = (x, y, -9)
            d2 = (X - x) ** 2 + (Y - y) ** 2
            if u >= 0.72: v = (u - 0.72) / 0.28; w_ = 0.9 * v * q * 3; Z += q * 0.42 * (1 - v) * np.exp(-((np.sqrt(d2) - q * 0.75 - w_) / (q * 0.24)) ** 2) - q * 0.4 * max(0, 1 - v * 2.2) * np.exp(-d2 / (q * q * 0.45))
            else: Z += 0.16 * q * sm(u) * np.exp(-((np.sqrt(d2) - q * 1.05) / (q * 0.3)) ** 2)
        P.set_heights(mud, idx, Z.astype(np.float32)); fw.t.nodes["mp"].inputs["Location"].default_value = (0, 0, f * 0.06); vp.t.nodes["mp"].inputs["Location"].default_value = (f * 0.002, 0, -f * 0.005)
        for i, (o, a, b, c, d) in enumerate(dr):
            _, x, y, q, ph, T_ = BB[i % 95]; u = ((f / T_ + ph) % 1.0 - 0.72) / 0.28; o.hide_render = not 0 < u < 1; k = a * 6.283; o.location = (x + math.cos(k) * (q + 0.5 * u * c), y + math.sin(k) * (q + 0.5 * u * c), (0.3 + 1.5 * d) * q * 4 * u * (1 - u) * 1.6)
        t = f / 719.0; cp = Vector((1.9 - 1.3 * t, -3.3 + 0.7 * sm(t), 1.35 - 0.55 * sm(t))); tg = Vector((-0.3, 0.5, 0.05)); L.aim(cam, cp, tg); cam.data.dof.focus_distance = (cp - tg).length * 0.85
    return P.at720(update, s)
