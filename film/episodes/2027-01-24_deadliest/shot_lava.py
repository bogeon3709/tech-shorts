"""녹은 핵연료 (2장): 발전소 지하 증기 배관 방. 천장 배관과 틈에서 시뻘건 용암이 쏟아져 콘크리트 바닥을 녹이며 퍼지고 쌓임. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def build(s):
    P.reset(s); P.look(exposure=0.15, bloom=0.6); P.dark_world((0.004, 0.003, 0.003)); M = P.smats(); rnd = random.Random(7); cc = P.concrete("cc", (0.26, 0.25, 0.24), 0.8, 0.6).m; L.box(12, 0.3, 5, loc=(0, 5, 2.5), mat=cc); [L.box(0.3, 14, 5, loc=(x, -2, 2.5), mat=cc) for x in (-5, 5)]; L.box(12, 14, 0.3, loc=(0, -2, 4.6), mat=cc); L.box(12, 14, 0.2, loc=(0, -2, -0.14), mat=cc); ru = P.rusty("pip", (0.24, 0.25, 0.25), 0.45); P.struts([((-5, 4.2 - 0.6 * k, 3.7 - 0.3 * (k % 2)), (5, 4.2 - 0.6 * k, 3.7 - 0.3 * (k % 2))) for k in range(4)], 0.17, ru, "pp", None, 6); [L.torus(0.2, 0.045, loc=(x, 4.2 - 0.6 * k, 3.7 - 0.3 * (k % 2)), rot=(0, math.pi / 2, 0), mat=ru, seg=32) for k in range(4) for x in (-3, 0.7, 3.2)]; [L.box(0.7, 0.7, 4.6, loc=(x, 1.2, 2.3), mat=cc, bevel=0.03) for x in (-3.6, 3.6)]
    P0 = [(-0.3, 2.6), (1.7, 1.5), (-1.9, 0.9)]; [L.cyl(0.42, 0.7, loc=(x, y, 4.25), mat=ru, verts=40, bevel=0.03) for x, y in P0]; hm = P.hot("lava", scale=1.3, strength=7.0); n = 260; X, Y = np.meshgrid(np.linspace(-4.8, 4.8, n), np.linspace(-4.8, 4.8, n)); H0 = P.fbm(n, 6, 3, 6); ter, idx = P.heightfield(np.zeros((n, n), np.float32) - 0.3, 9.6, mat=hm.m); sm_ = P.hot("strm", crust=(0.25, 0.05, 0.01), glow=(1, 0.32, 0.05), scale=1.1, strength=11.0); ST = [L.lathe([(0.02, 0), (0.13, 0.02), (0.1, 1.3), (0.15, 2.6), (0.24, 4.0)], mat=sm_.m, loc=(x, y, 0), steps=40) for x, y in P0]
    for o in ST:
        for v in o.data.vertices: a = math.atan2(v.co.y, v.co.x); v.co.x *= 1 + 0.18 * math.sin(3 * a + v.co.z * 4); v.co.y *= 1 + 0.18 * math.sin(2 * a - v.co.z * 5)
    em = P.spray(420, L.glow("em", (1, 0.45, 0.1), 14), rnd, 0.006, 0.018, 1); LT = [P.point(f"l{k}", (x, y - 0.3, 1.0), 0, (1, 0.38, 0.1), 0.4) for k, (x, y) in enumerate(P0)]; vm = P.fume("st", (0.7, 0.5, 0.4), 0.1, 0.8, 0.0); vm.m.cycles.volume_step_rate = 12.0; vb = L.sphere(1, loc=(0, 2.0, 2.6), mat=vm.m, seg=18); vb.scale = (4, 2, 1.6); vb.visible_shadow = False; cam = L.camera((0, 0, 0), (0, 0, 0), lens=27); P.portrait_lens(cam, s, 0.72)

    def update(f):
        t = f / 719.0; e = sm(t); H = np.full((n, n), -0.3, np.float32)
        for k, (x, y) in enumerate(P0): u = sm((f - 10 - 70 * k) / 640); on = sm((f - 6 - 70 * k) / 26); R = 0.25 + 3.4 * u; r = np.hypot((X - x) * 0.9, (Y - y) * 0.8 + 0.15 * R) + 0.55 * H0 * R * 0.5; H = np.maximum(H, (0.12 + 0.75 * u) * np.clip(1 - (r / R) ** 2, 0, 1) ** 0.5 + 0.05 * H0 - 0.1 - 0.3 * (on < 0.5)); ST[k].hide_render = on < 0.05; ST[k].scale = (1, 1, on); ST[k].location.z = 4.0 * (1 - on); ST[k].rotation_euler.z = f * 0.012; LT[k].data.energy = 190 * on * (0.9 + 0.1 * math.sin(f * 0.5 + k))
        H += 0.03 * np.sin(X * 3 + f * 0.03) * (H > 0.02); P.set_heights(ter, idx, H.astype(np.float32)); hm.t.nodes["mp"].inputs["Location"].default_value = (0, f * 0.0012, f * 0.0006); sm_.t.nodes["mp"].inputs["Location"].default_value = (0, 0, f * 0.03); vm.t.nodes["mp"].inputs["Location"].default_value = (f * 0.004, 0, -f * 0.006)
        for i, (o, a, b, c, d) in enumerate(em): k = i % 3; x, y = P0[k]; u = (f * 0.016 * (0.6 + a) + b) % 1; th = 6.28 * c; o.hide_render = f < 30 + 70 * k; o.location = (x + 1.5 * d * u * math.cos(th), y + 1.5 * d * u * math.sin(th), 0.3 + (1.2 + 1.6 * a) * u - 1.6 * u * u)
        L.aim(cam, Vector((2.6 - 3.4 * e, -4.7 + 1.0 * e, 1.35 + 0.5 * e)), Vector((-0.1, 2.2, 1.25 - 0.35 * e)))
    return P.at720(update, s)
