"""시추선 (1장 앞): 새벽빛 도는 얕은 호수, 물안개, 노란 시추탑. 200 부터 삐걱이며 기울고 380 부터 물속으로 가라앉음.
작은 보트가 뭍으로 달아남. 카메라: 옆에서 다가가다 기우는 탑을 올려다봄. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def build(s):
    P.reset(s); P.look(exposure=0.35, bloom=0.5)
    rnd = random.Random(8); M = P.steel_set()
    P.day_sky(elev=5, rot=20, strength=0.17, haze=2.2)
    P.sun(direction=Vector((-0.45, -0.85, -0.2)).normalized(), energy=4.0, angle=1.5, color=(1, 0.68, 0.42))
    wm = P.calm_water("w", (0.06, 0.07, 0.05), 0.35, 0.32, 0.04, 0.25)
    wat, R, T = P.polar(170, 300, 1.0, 5000, wm.m, "lake", 3.2)
    n, size = 300, 2400.0; xs = np.linspace(-size / 2, size / 2, n); X, Y = np.meshgrid(xs, xs); nz = P.fbm(n, 6, 5, 5)
    H = np.clip((Y - 330 - 160 * nz) * 0.09, -20, 9).astype(np.float32) + (4 * nz * (Y > 330)).astype(np.float32)
    P.heightfield(H, size, mat=P.ground_mat("g", (0.08, 0.11, 0.035), (0.17, 0.15, 0.07), 0.04, 0.5, 0.5).m, name="shore")
    pr = P.tree_protos(4); P.forest(H, size, 14000, pr, rnd, lambda x, y, z: z > 1 and y < 900, 13, 26)
    hs = L.principled("hs", (0.85, 0.8, 0.7), rough=0.7); rf = L.principled("rf", (0.4, 0.12, 0.07), rough=0.7)
    for k in range(4): L.box(17, 12, 8, loc=(-150 + k * 62, 372, 8), mat=hs); L.box(19, 14, 1.8, loc=(-150 + k * 62, 372, 12.5), mat=rf)
    g = P.rig(M)
    lamps = [P.point(f"l{k}", (0, 0, 0), 2500, (1, 0.75, 0.4), 0.4) for k in range(3)]
    for l, z, y in zip(lamps, (15, 34, 54), (7, 7, 7)): l.parent = g; l.location = (-3, y, z)
    bt = P.tug(M, "boat"); bt.scale = (0.5,) * 3
    wake = L.principled("fm", (0.92, 0.92, 0.88), rough=0.6); sp = P.spray(2600, wake, rnd, 0.03, 0.15)
    fog = P.cloud_volume("fog", density=0.004, scale=1.4, aniso=0.55); fv = L.box(2, 2, 2, loc=(0, 200, 5), mat=fog.m); fv.scale = (420, 230, 9)
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=30); cam.data.clip_end = 20000; P.portrait_lens(cam, s, 0.7)

    def update(f):
        wm.t.nodes["mp"].inputs["Location"].default_value = (f * 0.006, f * 0.012, 0); fog.t.nodes["mp"].inputs["Location"].default_value = (f * 0.0012, 0, 0)
        k = sm((f - 200) / 260); d = sm((f - 400) / 440)
        jit = 0.006 * math.sin(f * 1.7) * (1 if 190 < f < 420 else 0)
        g.rotation_euler = (0.62 * k ** 1.6 + jit, 0.16 * k, 0); g.location = (0, 6 * k, -1.5 * k - 66 * d ** 1.3)
        dip = 9.0 * sm((f - 330) / 200)
        a = T + 2.4 * np.log(np.maximum(R, 1)) + f * 0.04
        P.set_polar(wat, R, T, -dip / (1 + (R / 26.0) ** 2) + 0.5 * k * np.exp(-((R - 34) / 26) ** 2) * np.sin(R * 0.5 - f * 0.22) + dip * 0.05 * np.sin(3 * a) * np.exp(-R / 60))
        bt.location = (-26 - f * 0.05, 14 + max(0, f - 120) * 0.42, 0.4 + 0.15 * math.sin(f * 0.2)); bt.rotation_euler = (0.05, 0, 0.12)
        for o, a_, b, c, e in sp:
            if f < 200: o.location = (0, 0, -999); continue
            u = (f * 0.02 * (0.6 + c) + b) % 1.0; th = a_ * 6.283; rr = 15 + 13 * e + 9 * u
            o.location = (math.cos(th) * rr * 0.75, math.sin(th) * rr + 4, -dip * 0.5 + (2 + 15 * c * k) * 4 * u * (1 - u) * k - 0.3)
        t = f / 719.0
        cp = Vector((78 - 26 * sm(t * 1.4), -92 + 32 * t, 9 - 3.5 * sm(t))); L.aim(cam, cp, Vector((0, 8, 25 - 9 * d)))
    return P.at720(update, s)
