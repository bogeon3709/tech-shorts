"""소용돌이 (훅·1장): 한낮의 호수가 거대한 소용돌이가 되어 빨려 들어감. 짐배와 예인선이 나선을 그리며 끌려가고,
왼쪽 섬 가장자리의 나무들이 무너져 쏟아짐. 카메라: 짐배 옆 수면에서 → 하늘로 솟아 구멍 바로 위. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def surf(r, th, f):
    z = -78.0 / (1 + (r / 42.0) ** 1.75) - 9.0 / (1 + (r / 170.0) ** 2)
    a = th + 3.2 * np.log(np.maximum(r, 1.0)) + f * 0.028
    amp = 3.2 * np.exp(-((r - 90) / 90.0) ** 2) + 0.35
    return z + amp * (0.6 * np.sin(3 * a) + 0.4 * np.sin(7 * a + 1.0))


def build(s):
    P.reset(s); P.look(exposure=0.45, bloom=0.3)
    rnd = random.Random(5); M = P.steel_set()
    P.day_sky(elev=38, rot=215, strength=0.13, haze=1.0)
    P.sun(direction=Vector((-0.5, 0.55, -0.62)).normalized(), energy=5.0, angle=0.8, color=(1, 0.95, 0.86))
    wm = P.swirl_mat(); wat, R, T = P.polar(210, 420, 5.0, 2600.0, wm.m, "lake", 2.6)
    L.cyl(9, 60, loc=(0, 0, -108), mat=L.principled("hole", (0.004, 0.004, 0.003), rough=1), name="hole")
    # 육지: 바깥 호숫가 + 섬(왼쪽 가까이)
    n, size = 420, 3600.0; xs = np.linspace(-size / 2, size / 2, n); X, Y = np.meshgrid(xs, xs); nz = P.fbm(n, 7, 3, 5)
    rr = np.sqrt(X ** 2 + Y ** 2)
    isl = 11 - 0.0011 * ((X + 330) ** 2 + ((Y - 150) * 0.62) ** 2) * (1 + 1.5 * nz) ; isl = np.clip(isl, -14, 9)
    shore = np.clip((rr - 1050 - 500 * nz) * 0.05, -14, 10)
    H = (np.maximum(isl, shore) + 5 * nz * (np.maximum(isl, shore) > 0)).astype(np.float32)
    H = np.where(H < -1.5, -400, H).astype(np.float32)
    gm = P.ground_mat("land", (0.09, 0.13, 0.035), (0.2, 0.18, 0.08), 0.03, 0.5, 0.6); P.heightfield(H, size, mat=gm.m, name="land")
    pr = P.tree_protos(3)
    trees = P.forest(H, size, 9500, pr, rnd, lambda x, y, z: z > 2.2, 14, 27)
    fall = []
    for o in trees:
        x, y, z = o.location; r = math.hypot(x, y)
        if r < 330 and x < 0: fall.append((o, Vector(o.location), r, 230 + (r - 190) * 2.6 + rnd.uniform(-40, 40), rnd.uniform(-1, 1)))
    house = L.principled("hs", (0.8, 0.76, 0.68), rough=0.7); roof = L.principled("rf", (0.35, 0.1, 0.06), rough=0.7)
    for k in range(7):
        a = 0.4 * k; p = (-345 + (k % 3) * 26 - 20, 118 + (k // 3) * 34, 10)
        L.box(16, 12, 9, loc=p, rot=(0, 0, a), mat=house); L.box(18, 14, 1.6, loc=(p[0], p[1], 14), rot=(0, 0, a), mat=roof)
    boats = [(P.barge(M, f"b{k}", k=k), 95 + k * 27, k * 1.15, rnd.uniform(0.8, 1.2)) for k in range(8)] + [(P.tug(M), 150, 2.4, 1.0)]
    logs = [(P.inst(pr[k % 3], (0, 0, 0), rnd.uniform(10, 18)), rnd.uniform(50, 230), rnd.uniform(0, 6.28), rnd.uniform(0, 6)) for k in range(46)]
    wh = L.principled("foam", (0.95, 0.95, 0.9), rough=0.5); sp = P.spray(2600, wh, rnd, 0.08, 0.34)
    mist = P.cloud_volume("mist", density=0.012, scale=2.2, aniso=0.3); mv = L.sphere(1, loc=(0, 0, -50), mat=mist.m, seg=16); mv.scale = (46, 46, 40)
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=26); cam.data.clip_end = 20000; P.portrait_lens(cam, s, 0.7)

    def ride(r0, a0, v, f, floor=16.0):
        r = max(floor, r0 * math.exp(-f * 0.0022 * v * (1 + 40 / r0))); a = a0 - f * 0.0125 * v * (150 / max(40, r)) ** 0.55
        h = lambda q: float(surf(np.float64(q), np.float64(a), f))
        return Vector((math.cos(a) * r, math.sin(a) * r, h(r))), a, math.atan2(h(r + 8) - h(r - 8), 16), r

    def update(f):
        P.set_polar(wat, R, T, surf(R, T, f)); wm.t.nodes["rot"].outputs[0].default_value = f * 0.028
        mist.t.nodes["mp"].inputs["Location"].default_value = (0, 0, f * 0.006)
        first = None
        for i, (g, r0, a0, v) in enumerate(boats):
            p, a, sl, r = ride(r0, a0, v, f)
            g.location = p + Vector((0, 0, 1.2)); g.rotation_euler = (0.06 * math.sin(f * 0.05 + i), -sl, a - 0.12)
            if r < 30: g.location.z -= (30 - r) * 3
            if i == 3: first = p
        for o, r0, a0, tw in logs:
            p, a, sl, r = ride(r0, a0, 1.0, f, 12); o.location = p; o.rotation_euler = (1.45, 0.2 * math.sin(tw + f * 0.04), a + tw)
        for o, p0, r, t0, j in fall:
            u = P.sm((f - t0) / 110)
            o.location = p0 + Vector((-p0.x, -p0.y, 0)).normalized() * 75 * u + Vector((0, 0, -24 * u)); o.rotation_euler = (1.3 * u * j, 1.3 * u, o.rotation_euler.z)
        for o, a, b, c, d in sp:
            u = (f * 0.011 * (0.6 + c) + b) % 1.0; th = a * 6.283 - f * 0.05; r = 16 + 44 * d + 10 * u
            o.location = (math.cos(th) * r, math.sin(th) * r, float(surf(np.float64(r), np.float64(th), f)) + 26 * u * (1 - u) * (0.4 + c))
        t = f / 719.0
        # 0~230: 수면 가까이 짐배 뒤 / 230~719: 솟구쳐 돌며 내려다봄
        a = -0.9 + 0.35 * t; c1 = Vector((math.cos(a) * 150, math.sin(a) * 150, 17 + 12 * t)); g1 = Vector((-12, 18, -22))
        b = -0.75 + 1.1 * t; q = sm((t - 0.3) / 0.7); c2 = Vector((math.cos(b) * (235 - 125 * q), math.sin(b) * (235 - 125 * q), 70 + 130 * q)); g2 = Vector((-25 * (1 - q), 15 * (1 - q), -25))
        k = sm((t - 0.27) / 0.16); L.aim(cam, c1.lerp(c2, k), g1.lerp(g2, k))
    return P.at720(update, s)
