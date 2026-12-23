"""풍선 (4장): 새벽 사막에서 커다란 은빛 풍선이 작은 곤돌라를 매달고 떠오름. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def build(s):
    P.reset(s); P.look(exposure=0.2, bloom=0.5); M = P.smats(); rnd = random.Random(4); P.day_sky(elev=5, rot=75, strength=0.16, haze=1.3); P.sun(direction=Vector((-0.95, 0.2, -0.13)).normalized(), energy=4.2, angle=0.8, color=(1, 0.6, 0.32)); m = P.ground_mat("sand", (0.5, 0.33, 0.2), (0.34, 0.21, 0.13), 0.09, 0.8, 0.25); L.box(3000, 3000, 0.1, loc=(0, 0, -0.05), mat=m.m); n = 200; fs = 7000.0; x = np.linspace(-fs / 2, fs / 2, n); X, Y = np.meshgrid(x, x); H = 460 * np.abs(P.fbm(n, 6, 8, 9)) * np.clip((np.hypot(X, Y) - 1300) / 900, 0, 1) - 6; P.heightfield(H.astype(np.float32), fs, mat=P.ground_mat("mtn", (0.3, 0.2, 0.18), (0.18, 0.12, 0.12), 0.006, 0.6, 8).m, name="mtn")
    g = P.balloon(11.0, 1.25); G = P.gondola(M); r, J = P.jumper(M); r.parent = G; r.location = (0, 0.55, 1.13); r.scale = (1.05,) * 3; P.pose(J, sl=(-0.2, 0.15, 0), sr=(-0.2, -0.15, 0)); bm = P.blob_mesh("bush", L.add_bump(L.principled("bush", (0.12, 0.13, 0.06), rough=1), "noise", 5, 1.0, 0.3), 3)
    for _ in range(260): a = rnd.uniform(0, 6.28); d = rnd.uniform(9, 160); q = rnd.uniform(0.2, 0.7); P.inst(bm, (d * math.cos(a), d * math.sin(a), 0), (q, q, q * 0.6))
    for k, (x, y, q) in enumerate(((9, 6, 0.4), (-11, 9, 2.4), (14, 14, 0.9))): t = P.S_.D.truck(P.S_.D.steel_set(), f"t{k}", ("white", "yel", "red")[k]); t.location = (x, y, 0); t.rotation_euler = (0, 0, q)
    crew = [P.figure(M["suit"], M["skin"], "cap", M["dark"], None, M["boot"], None, f"c{k}") for k in range(6)]
    for k, (c, j) in enumerate(crew): a = -2.4 + k * 0.55; c.location = (5.2 * math.cos(a) + 0.5, 5.2 * math.sin(a) + 1.5, 0.92); c.rotation_euler = (0, 0, a - math.pi / 2); P.pose(j, neck=(0.45, 0, 0), sl=(0, 0.12, 0), sr=((-2.7, 0, -0.2) if k % 2 else (0, -0.12, 0)))
    ds = P.spray(300, L.principled("dst", (0.7, 0.5, 0.33), rough=1), rnd, 0.01, 0.03, 1); cam = L.camera((0, 0, 0), (0, 0, 0), lens=24); cam.data.clip_end = 9000; P.portrait_lens(cam, s, 0.75)

    def update(f):
        t = f / 719.0; e = sm(t); z = 0.15 + 26 * (max(0, f - 60) / 660.0) ** 1.7; sw = 0.03 * math.sin(f * 0.02); G.location = (0.25 * math.sin(f * 0.012), 0, z); G.rotation_euler = (0, sw, 0.0); g.location = (G.location.x, 0.65, z + 7.5); g.rotation_euler = (0, sw * 1.2, f * 0.0012)
        for o, a, b, c, d in ds: u = (f * 0.006 * (0.5 + a) + b) % 1; o.location = ((c - 0.5) * 14 + 2 * u, (d - 0.5) * 12, 0.1 + 1.6 * u * a)
        L.aim(cam, Vector((-7.5 + 3.5 * e, -13.5 + 1.5 * e, 1.4)), Vector((0, 1, 6.5 + z * 0.95)))
    return P.at720(update, s)
