"""달에 선 사람 (2장 끝): 회색 달 표면, 까만 하늘에 떠 있는 지구, 하얀 우주복 한 사람과 발자국. 긴 그림자. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def build(s):
    P.reset(s); P.look(exposure=0.2, bloom=0.35); M = P.mats(); rnd = random.Random(20); P.space_world(star_strength=0.25); sd = Vector((0.85, 0.12, -0.26)).normalized(); P.sun(direction=sd, energy=5.5, angle=0.5); n, size = 560, 90.0; H = 1.6 * P.fbm(n, 8, 6, 5); xs = np.linspace(-size / 2, size / 2, n); X, Y = np.meshgrid(xs, xs)
    for k in range(150): x, y = rnd.uniform(-44, 44), rnd.uniform(-44, 44); r = 0.3 + 4.2 * rnd.random() ** 5; q = np.hypot(X - x, Y - y) / r; H += np.where(q < 1, -0.3 * r * (1 - q ** 2) + 0.06 * r, 0.06 * r * np.exp(-((q - 1) * 3) ** 2)) * (1 if math.hypot(x, y) > 3 else 0)
    for k in range(17):
        px, py = 0.16 * (1 if k % 2 else -1) + 0.25 * math.sin(k * 0.3), -0.2 - 0.52 * k; q = np.maximum(np.abs(X - px) / 0.075, np.abs(Y - py) / 0.17); H -= 0.06 * np.clip(1.6 - q, 0, 1)
    H = (H - H[n // 2, n // 2]).astype(np.float32); m = P.ground_mat("reg", (0.34, 0.335, 0.33), (0.2, 0.197, 0.193), 0.5, 0.9, 0.05); P.heightfield(H, size, mat=m.m); H2 = (240 * np.clip(P.fbm(200, 6, 9, 6) + 0.05, 0, None) - 12).astype(np.float32); x2 = np.linspace(-1, 1, 200); XX, YY = np.meshgrid(x2, x2); H2 = np.where(np.hypot(XX, YY) < 0.05, -20, H2 * np.clip((np.hypot(XX, YY) - 0.12) / 0.3, 0, 1) - 2).astype(np.float32); P.heightfield(H2, 4000, (0, 0, -1), m.m, "far")
    rk = P.blob_mesh("rock", m.m, 2); [P.inst(rk, (rnd.uniform(-20, 20), rnd.uniform(-6, 40), 0.0), (rnd.uniform(0.04, 0.35),) * 3, (rnd.random() * 3, rnd.random() * 3, 0)) for _ in range(160)]; P.earth(60, loc=(-330, 900, 300), sun_dir=tuple(sd), rot=(0.4, 0.2, 2.6), lights=0.3); a, _ = P.suit(M, "stand", "suit", "emu"); a.location = (0, 0.3, 1.2); a.rotation_euler = (0.05, 0, 0.5); P.point("f", (-3, -4, 1), 60, (0.75, 0.85, 1), 2); cam = L.camera((0, 0, 0), (0, 0, 0), lens=30); cam.data.clip_end = 9000; P.portrait_lens(cam, s, 0.72)

    def update(f): t = f / 719.0; e = sm(t); a.rotation_euler.z = 0.5 + 0.12 * math.sin(f * 0.006); L.aim(cam, Vector((1.7 - 1.0 * e, -7.6 + 2.8 * e, 0.45 + 0.65 * e)), Vector((-0.5, 0.3, 1.75)))
    return P.at720(update, s)
