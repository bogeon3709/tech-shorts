"""땅 꺼짐 (2장): 한낮 카라쿰 사막의 시추탑과 트럭·천막. 120 부터 땅이 원 모양으로 무너져 시추탑이 통째로 떨어지고
모래먼지가 치솟음. 520 에 불을 붙이자 불길이 폭발하듯 솟음. 카메라: 모래 언덕에서 낮게 → 솟아올라 구덩이 속. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def build(s):
    P.reset(s); P.look(exposure=0.0, bloom=0.4); rnd = random.Random(14); M = P.steel_set()
    w, _ = P.day_sky(elev=36, rot=60, strength=0.12, haze=1.6); P.sun(direction=Vector((0.55, 0.45, -0.5)).normalized(), energy=5.0, angle=0.7, color=(1, 0.93, 0.8))
    n, size = 440, 340.0; xs = np.linspace(-size / 2, size / 2, n); X, Y = np.meshgrid(xs, xs); r = np.hypot(X, Y); a = P.fbm(n, 8, 5, 8); b = P.fbm(n, 6, 9, 40); th = np.arctan2(Y, X)
    base = (3.5 * a * np.clip((r - 26) / 30, 0, 1)).astype(np.float32); R0 = 34 + 6 * a + 1.8 * np.sin(5 * th) + 2 * b; wall = np.clip((R0 - r) / 6.5, 0, 1); pitH = -30 * wall ** 0.55 + 8 * b * wall + 5 * wall * a
    m = P.ground_mat("sand", (0.6, 0.29, 0.12), (0.42, 0.19, 0.075), 0.1, 0.8, 0.25); ter, idx = P.heightfield(base, size, mat=m.m)
    fn = 260; fs = 9000.0; fx = np.linspace(-fs / 2, fs / 2, fn); FX, FY = np.meshgrid(fx, fx); FH = 95 * np.abs(P.fbm(fn, 6, 3, 22)) * np.clip((np.hypot(FX, FY) - 250) / 900, 0, 1) - 1; FH = np.where((np.abs(FX) < 175) & (np.abs(FY) < 175), -60, FH - 3); P.heightfield(FH.astype(np.float32), fs, mat=m.m, name="dunes")
    dk = L.empty("dk"); P.derrick(42, 10, 2.8, 9, M["red"], dk, 0.2); L.box(14, 14, 1.6, loc=(0, 0, 0.8), mat=M["steel"], parent=dk, bevel=0.15); L.box(5, 8, 3.4, loc=(9, 0, 1.8), mat=M["yel"], parent=dk, bevel=0.2); L.cyl(0.25, 42, loc=(0, 0, 21), mat=M["dark"], parent=dk, verts=10); L.box(3.2, 3.2, 1.2, loc=(0, 0, 42.5), mat=M["yel"], parent=dk)
    obj = []
    for k, (x, y, q) in enumerate(((17, -14, 0.4), (-16, 12, 2.2), (-20, -12, 1.1))): g = P.truck(M, f"t{k}", ("white", "yel", "red")[k]); obj.append((g, x, y, q, rnd.uniform(-1, 1)))
    for k in range(9): g = L.empty(f"dr{k}"); L.cyl(0.35, 1.0, loc=(0, 0, 0.5), mat=M["red"] if k % 2 else M["steel"], parent=g, verts=18); obj.append((g, rnd.uniform(8, 24) * rnd.choice((-1, 1)), rnd.uniform(-20, 20), 0, rnd.uniform(-1, 1)))
    tent = L.principled("tent", (0.55, 0.52, 0.4), rough=0.9)
    for k in range(3): L.box(9, 6, 3.4, loc=(-52 - k * 3, 28 - k * 14, 1.7), rot=(0, 0, 0.2), mat=tent, bevel=0.7)
    for k in range(3): g = P.truck(M, f"far{k}", ("white", "red", "yel")[k]); g.location = (50 + k * 7, 30 + k * 9, 0.4); g.rotation_euler = (0, 0, 0.9)
    clod = L.principled("clod", (0.5, 0.33, 0.2), rough=0.95); sp = P.spray(2600, clod, rnd, 0.04, 0.24, 1)
    du = P.cloud_volume("dust", density=0.05, scale=2.0, color=(0.95, 0.72, 0.48), aniso=0.1); [setattr(q.inputs[6], 'default_value', (0.95, 0.7, 0.45, 1)) for q in du.t.nodes if q.type == 'MIX']; pv = [q for q in du.t.nodes if q.type == 'PRINCIPLED_VOLUME'][0]; pv.inputs['Color'].default_value = (1.0, 0.55, 0.26, 1); pv.inputs['Emission Color'].default_value = (1.0, 0.36, 0.13, 1); du.l(du.math('MULTIPLY', du.t.nodes['dens'].outputs[0], 0.36), pv.inputs['Emission Strength']); dv = L.sphere(1, loc=(0, 0, 0), mat=du.m, seg=20); dv.hide_render = True
    fm = P.flame_mat("fl", 2.6); me = P.flame_mesh(fm.m); fl = []
    for k in range(230):
        rr = 31 * math.sqrt(rnd.random()); t = rnd.uniform(0, 6.283); x, y = rr * math.cos(t), rr * math.sin(t); z = float(pitH[int((y / size + 0.5) * (n - 1)), int((x / size + 0.5) * (n - 1))])
        o = P.inst(me, (x, y, z), 1, (0, 0, rnd.uniform(0, 3))); o.visible_shadow = False; o.visible_diffuse = False; fl.append((o, rnd.uniform(3, 7.5) * (1.8 if rr < 14 else 1), rr))
    lt = P.point("fire", (0, 0, -10), 0, (1, 0.42, 0.12), 5)
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=27); cam.data.clip_end = 20000; P.portrait_lens(cam, s, 0.7)

    def update(f):
        k = np.clip((f - 110 - (r * 1.1)) / 62.0, 0, 1); k = k * k; P.set_heights(ter, idx, (base * (1 - wall * k) + pitH * k).astype(np.float32))
        q = max(0.0, f - 122) / 24.0; fall = min(31.0, 0.5 * 5.5 * q * q); tip = 0.85 * sm((f - 122) / 170); dk.location = (3 * tip, -4 * tip, -fall); dk.rotation_euler = (0.5 * tip, tip, 0.2 * tip)
        for g, x, y, r_, j in obj:
            d = max(0.0, f - 118 - math.hypot(x, y) * 1.4) / 24.0; h = min(29.0, 0.5 * 6 * d * d); g.location = (x * (1 - 0.25 * min(1, d / 3)), y * (1 - 0.25 * min(1, d / 3)), -h + 0.1); g.rotation_euler = (j * min(1.6, d * 0.5), 0.5 * j * min(1.6, d * 0.5), r_)
        g_ = 1 - math.exp(-max(0, f - 130) / 95.0); fade = 1 - sm((f - 270) / 150); dv.hide_render = g_ < 0.02 or fade < 0.03; dv.scale = (24 + 34 * g_, 24 + 34 * g_, 6 + 40 * g_); dv.location = (0, 0, -8 + 20 * g_); du.t.nodes["dens"].inputs[1].default_value = 0.075 * fade; du.t.nodes["mp"].inputs["Location"].default_value = (f * 0.002, 0, -f * 0.006)
        for o, a_, b_, c, d_ in sp:
            tt = (f - 122 - 60 * b_) / 24.0; o.hide_render = tt < 0 or tt > 4.6; th_ = a_ * 6.283; rr = 34 * math.sqrt(d_) + 3 * tt; o.location = (rr * math.cos(th_), rr * math.sin(th_), (5 + 14 * c) * tt - 4.9 * tt * tt)
        i = sm((f - 520) / 26); burst = 1 + 2.6 * math.exp(-max(0, f - 526) / 40.0) * i; fm.t.nodes["tm"].outputs[0].default_value = f * 0.045
        for o, h, rr in fl: u = sm((f - 520 - rr * 0.8) / 14); o.scale = (h * u * 0.9, h * u * 0.9, h * u * burst); o.hide_render = u < 0.01
        lt.data.energy = 16000 * i * burst; w.node_tree.nodes["bg"].inputs[1].default_value = 0.12
        t = f / 719.0; c = sm((f - 250) / 250); L.aim(cam, Vector((-46 + 8 * t, -60 + 14 * c, 5 + 41 * c)) + Vector((0, 0, 0.35 * math.sin(f * 1.9) if 115 < f < 230 else 0)), Vector((0, 0, 17 - 29 * c)))
    return P.at720(update, s)
