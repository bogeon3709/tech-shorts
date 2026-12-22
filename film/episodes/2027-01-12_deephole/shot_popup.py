"""다시 떠오른 바지선 (1장 끝): 며칠 뒤 잔잔해진 짠물 호수. 물속에서 바지선들이 하나씩 물을 가르며 튀어 오름.
오른쪽엔 물에 잠긴 집의 벽돌 굴뚝만 남아 있음. 노을빛. 카메라: 수면 가까이에서 옆으로 흐름. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def build(s):
    P.reset(s); P.look(exposure=0.4, bloom=0.45)
    rnd = random.Random(41); M = P.steel_set()
    P.day_sky(elev=10, rot=330, strength=0.14, haze=1.8); P.sun(direction=Vector((0.75, -0.5, -0.28)).normalized(), energy=4.6, angle=1.0, color=(1, 0.8, 0.58))
    wm = P.calm_water("w", (0.03, 0.075, 0.075), 0.3, 0.4, 0.04, 0.28)
    n = 300; size = 420.0; xs = np.linspace(-size / 2, size / 2, n); X, Y = np.meshgrid(xs, xs); wat, idx = P.heightfield(np.zeros((n, n), np.float32), size, (0, 90, 0), wm.m, "near"); L.box(9000, 9000, 0.1, loc=(0, 0, -0.9), mat=wm.m)
    m = 240; sz = 2400.0; x2 = np.linspace(-sz / 2, sz / 2, m); _, Y2 = np.meshgrid(x2, x2); nz = P.fbm(m, 6, 6, 5); H = np.clip((Y2 - 380 - 200 * nz) * 0.08, -20, 9).astype(np.float32); P.heightfield(H, sz, mat=P.ground_mat("g", (0.08, 0.11, 0.035), (0.17, 0.15, 0.07), 0.04).m)
    pr = P.tree_protos(4); P.forest(H, sz, 11000, pr, rnd, lambda x, y, z: z > 1 and y < 950, 13, 27)
    br = P.NT("brick"); tc = br.n("ShaderNodeTexCoord"); b = br.n("ShaderNodeTexBrick", Scale=1.5); sq = br.n("ShaderNodeSeparateXYZ"); br.l(tc.outputs["Object"], sq.inputs[0]); cq = br.n("ShaderNodeCombineXYZ"); br.l(br.math("ADD", sq.outputs["X"], sq.outputs["Y"]), cq.inputs[0]); br.l(sq.outputs["Z"], cq.inputs[1]); br.l(cq.outputs[0], b.inputs["Vector"]); b.inputs["Color1"].default_value = (0.36, 0.11, 0.07, 1); b.inputs["Color2"].default_value = (0.26, 0.08, 0.05, 1); b.inputs["Mortar"].default_value = (0.5, 0.46, 0.4, 1)
    pb = br.n("ShaderNodeBsdfPrincipled", Roughness=0.85); br.l(b.outputs[0], pb.inputs["Base Color"]); br.l(pb.outputs[0], br.out.inputs[0]); L.box(3.2, 2.2, 13, loc=(30, 8, 3.2), rot=(0.03, -0.05, 0.3), mat=br.m); L.box(3.9, 2.9, 0.8, loc=(29.6, 8, 9.7), rot=(0.03, -0.05, 0.3), mat=br.m)
    B = []
    for k, (x, y, r, t0) in enumerate(((-8, 34, 1.2, 60), (-52, 86, 0.6, 170), (34, 92, 1.9, 270), (-18, 142, 1.45, 370), (62, 150, 0.9, 450), (-92, 160, 1.7, 520))): B.append((P.barge(M, f"b{k}", 46, 10.5, k), x, y, r, t0))
    wh = L.principled("wh", (0.96, 0.95, 0.92), rough=0.4); sp = P.spray(3000, wh, rnd, 0.03, 0.15)
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=26); cam.data.clip_end = 9000; P.portrait_lens(cam, s, 0.7)

    def update(f):
        Z = 0.12 * np.sin(X * 0.22 + f * 0.05) * np.sin(Y * 0.17 - f * 0.04)
        for g, x, y, r, t0 in B:
            d = f - t0
            if d < 0: h, pit = -30, 0.0
            else: h = -30 + 30.8 * min(1, d / 26.0) ** 1.4 if d < 26 else 0.8 + 6.5 * math.exp(-(d - 26) / 46) * abs(math.sin((d - 26) * 0.075 + 0.35)) * (1 if d < 200 else 0.3); pit = 0.5 * math.exp(-d / 60) * math.cos(d * 0.06)
            g.location = (x, y, h); g.rotation_euler = (pit, 0.14 * math.exp(-max(d, 0) / 110) * math.sin(d * 0.09), r)
            if d > 14:
                R = np.hypot(X - x, Y + 90 - y); w = d * 0.55; Z += 1.5 * math.exp(-d / 130) * np.exp(-((R - w) / 13) ** 2) * np.sin((R - w) * 0.42)
        P.set_heights(wat, idx, Z.astype(np.float32)); wm.t.nodes["mp"].inputs["Location"].default_value = (f * 0.008, f * 0.01, 0)
        for i, (o, a, b_, c, e) in enumerate(sp):
            g, x, y, r, t0 = B[i % 6] if i % 3 else B[0]; u = (f - t0 - 18 - 16 * b_) / (46 + 34 * c)
            if not 0 < u < 1: o.location = (0, 0, -99); continue
            along = (e - 0.5) * 46; side = (1 if a > 0.5 else -1) * (5 + 14 * u * abs(a - 0.5) * 2); o.location = (x + math.cos(r + 1.571) * along + math.cos(r) * side, y + math.sin(r + 1.571) * along + math.sin(r) * side, 19 * (0.3 + c) * 4 * u * (1 - u) * 0.6)
        t = f / 719.0; L.aim(cam, Vector((-16 + 30 * t, -34 + 8 * t, 6.5 + 7 * sm(t))), Vector((2 + 6 * t, 60, 5)))
    return P.at720(update, s)
