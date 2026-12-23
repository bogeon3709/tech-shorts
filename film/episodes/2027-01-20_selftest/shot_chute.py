"""큰 낙하산 (4장): 파란 하늘과 구름 사이, 주황·흰 낙하산이 확 펴지고(~90) 천천히 사막으로 내려옴. limp: 축 늘어진 사람. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def build(s):
    lm = s.get("limp"); P.reset(s); P.look(exposure=0.1, bloom=0.4); M = P.smats(); rnd = random.Random(8); P.day_sky(elev=32, rot=60, strength=0.12, haze=0.8); P.sun(direction=Vector((0.4, 0.55, -0.55)).normalized(), energy=5.0, angle=0.6, color=(1, 0.95, 0.86)); n = 300; fs = 16000.0; x = np.linspace(-fs / 2, fs / 2, n); X, Y = np.meshgrid(x, x); H = 900 * np.maximum(0, P.fbm(n, 8, 8, 7)) ** 1.1; P.heightfield(H.astype(np.float32), fs, loc=(0, 0, -900), mat=P.ground_mat("des", (0.56, 0.4, 0.26), (0.36, 0.23, 0.15), 0.004, 0.6, 10).m, name="des")
    r, J = P.jumper(M); m1 = L.principled("c1", (0.95, 0.36, 0.05), rough=0.65); m2 = L.principled("c2", (0.92, 0.92, 0.88), rough=0.65); [setattr([q for q in m.node_tree.nodes if q.type == "BSDF_PRINCIPLED"][0].inputs["Emission Strength"], "default_value", 0.12) or setattr([q for q in m.node_tree.nodes if q.type == "BSDF_PRINCIPLED"][0].inputs["Emission Color"], "default_value", c) for m, c in ((m1, (1, 0.35, 0.04, 1)), (m2, (0.9, 0.9, 0.85, 1)))]
    N, K, Q = 28, 14, 5; me = bpy.data.meshes.new("can"); fc = [((g * Q + j) * (K + 1) + i, (g * Q + j + 1) % (N * Q) * (K + 1) + i, (g * Q + j + 1) % (N * Q) * (K + 1) + i + 1, (g * Q + j) * (K + 1) + i + 1) for g in range(N) for j in range(Q) for i in range(K)]; me.from_pydata([(0, 0, 0)] * (N * Q * (K + 1)), [], fc); me.materials.append(m1); me.materials.append(m2)
    for q, p in enumerate(me.polygons): p.use_smooth = True; p.material_index = (q // (Q * K)) % 2
    can = bpy.data.objects.new("can", me); bpy.context.collection.objects.link(can); ln = L.principled("ln", (0.85, 0.84, 0.78), rough=0.8); cu = bpy.data.curves.new("ln", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.012; cu.bevel_resolution = 1; SP = []
    for g in range(N): sp = cu.splines.new("POLY"); sp.points.add(1); SP.append(sp)
    lo = bpy.data.objects.new("ln", cu); bpy.context.collection.objects.link(lo); cu.materials.append(ln); cl = P.cloud_volume("cl", density=0.05, scale=1.5); [setattr(L.sphere(1, loc=(rnd.uniform(-1100, 1100), rnd.uniform(500, 2400), rnd.uniform(-420, 120)), mat=cl.m, seg=16), "scale", (rnd.uniform(130, 260), rnd.uniform(110, 200), rnd.uniform(50, 90))) for _ in range(9)]; cam = L.camera((0, 0, 0), (0, 0, 0), lens=28); cam.data.clip_end = 30000; P.portrait_lens(cam, s, 0.7)

    def update(f):
        t = f / 719.0; e = sm(t); op = 1 - math.exp(-max(0, f - 12) / 26.0) * math.cos(f * 0.06); op = max(0.1, min(1.12, op)); br = 1 + 0.03 * math.sin(f * 0.05); R = 4.3 * op * br; h = 2.7 * (1.35 - 0.35 * op); z0 = 8.2; co = np.zeros((N * Q, K + 1, 3), np.float32)
        for a_ in range(N * Q):
            u = (a_ % Q) / Q; th = a_ * 6.28319 / (N * Q); pf = math.sin(math.pi * u)
            for i in range(K + 1): q = i / K; a = 0.06 + 1.52 * q; rr = R * math.sin(a) * (1 + 0.05 * pf * q); co[a_, i] = (rr * math.cos(th), rr * math.sin(th), z0 + h * math.cos(a) + 0.12 * pf * q * math.sin(a) - 0.07 * (1 - pf) * (i == K) + 0.03 * math.sin(f * 0.2 + th * 5) * q)
        me.vertices.foreach_set("co", co.ravel()); me.update(); sw = 0.1 * math.sin(f * 0.022); can.rotation_euler = lo.rotation_euler = (0.04 * math.sin(f * 0.017), sw, 0.0)
        for g, sp in enumerate(SP): p = co[g * Q, K]; sp.points[0].co = (*p, 1); x = 0.16 if p[0] > 0 else -0.16; sp.points[1].co = (x, 0.05, 0.62, 1)
        r.rotation_euler = (0.03 * math.sin(f * 0.03), sw * 1.3, 0.3 * math.sin(f * 0.01)); w = math.sin(f * 0.04)
        if lm: P.pose(J, sl=(-0.12 + 0.05 * w, 0.1, 0), sr=(-0.12 - 0.05 * w, -0.1, 0), el=(-0.12, 0, 0), er=(-0.12, 0, 0), hl=(-0.2 + 0.05 * w, 0.06, 0), hr=(-0.12 - 0.05 * w, -0.06, 0), kl=(0.35, 0, 0), kr=(0.45, 0, 0), neck=(-0.75, 0, 0.35))
        else: P.pose(J, sl=(-2.75, 0.25, 0), sr=(-2.75, -0.25, 0), el=(-0.35, 0, 0), er=(-0.35, 0, 0), hl=(-0.35 + 0.05 * w, 0.06, 0), hr=(-0.25 - 0.05 * w, -0.06, 0), kl=(0.5, 0, 0), kr=(0.4, 0, 0), neck=(-0.2, 0, 0.15 * w))
        a = -1.9 + 0.75 * e; D = 8.2 + 6.5 * sm(f / 420) if not lm else 5.2 + 5 * e; tz = 2.0 + 2.6 * sm(f / 300) if not lm else 1.0 + 2.6 * e; L.aim(cam, Vector((D * math.cos(a), D * math.sin(a), -0.6 + 2.6 * e)), Vector((0, 0, tz)))
    return P.at720(update, s)
