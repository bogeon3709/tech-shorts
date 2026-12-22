"""바다로 (2장): 낙하산에 매달린 제미니 캡슐이 한낮 바다에 내려앉아 물기둥을 일으킴(400). 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def build(s):
    P.reset(s); P.look(exposure=0.25, bloom=0.35); M = P.mats(); rnd = random.Random(2); P.day_sky(elev=26, rot=70, strength=0.12, haze=1.2); P.sun(direction=Vector((-0.6, 0.5, -0.45)).normalized(), energy=5.0, angle=0.7, color=(1, 0.93, 0.82)); wm = P.calm_water("sea", (0.008, 0.06, 0.1), 0.3, 0.6, 0.05, 0.4); wat, R, T = P.polar(170, 280, 0.5, 6000, wm.m, "sea", 3.4)
    for k in range(9): cv = P.cloud_volume(f"c{k}", density=0.004, scale=1.4, aniso=0.0); a = 0.3 + k * 0.33; o = L.sphere(1, loc=(3200 * math.cos(a), 3200 * math.sin(a), 620 + 160 * (k % 3)), mat=cv.m, seg=16); o.scale = (720, 560, 260)
    g = L.empty("g"); c = P.gemini(M); c.parent = g; ob, wh = L.principled("po", (0.88, 0.2, 0.04), rough=0.7, emit=(0.9, 0.2, 0.03), estr=0.45), L.principled("pw", (0.9, 0.9, 0.88), rough=0.7, emit=(0.8, 0.8, 0.78), estr=0.3); N = 32; rg = 13
    for i in range(N):
        a0, a1 = i * 6.2832 / N, (i + 1) * 6.2832 / N; v, fc = [], []
        for j in range(rg + 1):
            p = 0.12 + (math.pi * 0.56 - 0.12) * j / rg
            for m_ in range(5): a = a0 + (a1 - a0) * m_ / 4; b = 1 + 0.05 * math.sin(math.pi * m_ / 4); v.append((8.2 * math.sin(p) * math.cos(a) * b, 8.2 * math.sin(p) * math.sin(a) * b, 24 + 6.4 * math.cos(p)))
        fc = [(j * 5 + m_, j * 5 + m_ + 1, (j + 1) * 5 + m_ + 1, (j + 1) * 5 + m_) for j in range(rg) for m_ in range(4)]; me = bpy.data.meshes.new("gore"); me.from_pydata(v, [], fc); me.materials.append(ob if i % 2 else wh); [setattr(q, "use_smooth", True) for q in me.polygons]; o = bpy.data.objects.new("gore", me); bpy.context.collection.objects.link(o); o.parent = g
    P.struts([((0, 0, 3.0), (8.05 * math.cos(k * 6.2832 / N), 8.05 * math.sin(k * 6.2832 / N), 22.8)) for k in range(N)], 0.02, wh, "ln", g, 1); sp = P.spray(3200, L.principled("w", (0.94, 0.96, 0.98), rough=0.3), rnd, 0.02, 0.12); cam = L.camera((0, 0, 0), (0, 0, 0), lens=26); cam.data.clip_end = 20000; P.portrait_lens(cam, s, 0.7); T0 = 400

    def update(f):
        d = f - T0; z = 2.0 + max(0, -d) * 0.085 if d < 0 else 2.0 - 1.5 * math.exp(-d / 30) * math.sin(min(d * 0.1, 3.14)) + 0.25 * math.sin(d * 0.05); g.location = (0, 0, z); g.rotation_euler = (0.07 * math.sin(f * 0.03), 0.06 * math.sin(f * 0.024) + 0.25 * sm(d / 200), 0.2)
        Z = 0.35 * np.sin(R * 0.09 + 3 * np.sin(T * 2) - f * 0.03) + 0.16 * np.sin(R * 0.31 + 5 * T - f * 0.05)
        if d > 0: q = d * 0.32; Z += 2.4 * math.exp(-d / 75) * np.exp(-((R - q - 1.5) / 3.2) ** 2) - 1.6 * math.exp(-d / 25) * np.exp(-(R / 2.6) ** 2)
        P.set_polar(wat, R, T, Z); wm.t.nodes["mp"].inputs["Location"].default_value = (f * 0.01, f * 0.006, 0)
        for o, a, b, c_, e in sp: u = d / (36.0 + 90 * c_); o.hide_render = not 0 < u < 1; th = a * 6.283; r = 1.6 + (3 + 9 * b) * u; o.location = (r * math.cos(th), r * math.sin(th), (3 + 15 * c_ * (1 - 0.6 * b)) * 4 * u * (1 - u) * 0.75 + 0.1)
        t = f / 719.0; L.aim(cam, Vector((-20 + 7 * t, -26 + 8 * t, 3.0 + 1.6 * t)), Vector((0, 0, z + 9 - 5.5 * sm((f - 330) / 130))))
    return P.at720(update, s)
