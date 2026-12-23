"""로켓 썰매 (훅·1장). mode: launch = 출발대에서 점화(150)·튀어 나감 / run = 전속력, 옆에서 나란히 → 앞으로 / brake = 물을 가르며 급정지, 물벽 폭발. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def build(s):
    m = s.get("mode", "run"); P.reset(s); P.look(exposure=0.1, bloom=0.5); M = P.smats(); rnd = random.Random(7); D = P.desert(M, 1.0 if m == "launch" else 9.0); g, J, seat = P.sled(M); r, RJ = P.rider(M, seat); lt = P.point("fl", (-8, 0, 1.6), 0, (1, 0.5, 0.18), 1.0); c = bpy.context.scene.cycles
    sk = P.cloud_volume("smk", density=0.34, scale=1.8, color=(0.93, 0.9, 0.86), aniso=0.2); pf = []
    for k in range(4 if m == "launch" else 0): o = L.sphere(1, mat=sk.m, seg=16); o.visible_shadow = m == "launch"; pf.append((o, rnd.uniform(0.8, 1.3), rnd.uniform(-1, 1)))
    sk.m.cycles.volume_step_rate = 10.0; W = []; ms = None
    if m == "brake":
        wa = L.principled("wat", (0.85, 0.93, 0.97), rough=0.15, transm=0.35, ior=1.33); W = P.spray(4600, wa, rnd, 0.010, 0.048, 1); tr = P.S_.D.calm_water("tro", (0.12, 0.2, 0.2), 1.2, 0.5, 0.05, 0.1); L.box(600, 1.6, 0.02, loc=(302, 0, -0.33), mat=tr.m)
        ms = P.cloud_volume("mist", density=0.085, scale=2.4, color=(0.97, 0.98, 1.0), aniso=0.3); pv = [q for q in ms.t.nodes if q.type == 'PRINCIPLED_VOLUME'][0]; pv.inputs['Emission Color'].default_value = (0.85, 0.93, 1, 1); ms.l(ms.math('MULTIPLY', ms.t.nodes['dens'].outputs[0], 0.4), pv.inputs['Emission Strength']); mv = [L.sphere(1, mat=ms.m, seg=16) for _ in range(2)]
    dust = P.spray(900 if m == "run" else 300, L.principled("dst", (0.7, 0.55, 0.38), rough=1), rnd, 0.01, 0.045, 1)
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=30 if m != "run" else 26); cam.data.clip_end = 9000; P.portrait_lens(cam, s, 0.7)

    def update(f):
        c.transparent_max_bounces = 40; t = f / 719.0; e = sm(t); q = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)))
        if m == "launch": on = sm((f - 150) / 16); a = max(0.0, f - 165) / 24.0; x = 0.5 * 9 * a * a; P.scroll(D, 0); g.location = (x, 0, 0)
        elif m == "run": on = 1.0; x = 0.0; P.scroll(D, f * 3.7); g.location = (0, 0.008 * math.sin(f * 1.9), 0.012 * abs(math.sin(f * 1.3)))
        else: on = 1 - sm(f / 40); v = 3.2 * (1 - sm((f - 60) / 600)); d = sum(3.2 * (1 - sm((k - 60) / 600)) for k in range(int(f))); x = 0.0; P.scroll(D, d); g.location = (0, 0, 0.02 * v * math.sin(f * 2.1))
        fk = 0.85 + 0.15 * math.sin(f * 2.3)
        for i, (o, nt) in enumerate(J): o.hide_render = on < 0.02; nt.t.nodes["st"].inputs[1].default_value = 5.5 * on * (0.85 + 0.15 * math.sin(f * 1.7 + i * 2)); o.scale = (1, 1, 0.3 + 0.7 * on * (0.9 + 0.1 * math.sin(f * 1.1 + i)))
        lt.location = (x - 8, 0, 1.6); lt.data.energy = 9000 * on * fk; sk.t.nodes["mp"].inputs["Location"].default_value = (f * 0.03, 0, 0)
        for i, (o, sc, j) in enumerate(pf):
            if m == "launch": u = max(0.0, (f - 152 - i * 7) / 120.0); o.hide_render = u <= 0.02; w = 1 - math.exp(-u * 1.6); o.location = (-9.5 - 5.0 * i * w * sc + max(0, i - 4) * x * 0.12 * 0, 2.2 * j * w, 1.0 + 2.2 * w); o.scale = (1 + 5 * w * sc, 1 + 3.6 * w * sc, 0.8 + 3.4 * w)
            else: o.location = (-14 - i * 5.5, 1.1 * j, 1.5 + 0.22 * i); w = 1.6 + 0.42 * i; o.scale = (4.6 * sc, w, w * 0.8)
        for o, a_, b_, c_, d_ in dust:
            u = (f * (0.05 if m == "run" else 0.02) * (0.6 + a_) + b_) % 1; o.hide_render = (m == "launch" and f < 160) or (m == "brake"); o.location = (x - 2 - 26 * u, (c_ - 0.5) * (2.4 + 9 * u), -0.5 + 3.2 * d_ * u); o.scale = (0.02 + 0.1 * a_, 0.02, 0.02)
        if W:
            k = v / 3.2
            for i, (o, a_, b_, c_, d_) in enumerate(W):
                u = (f * 0.03 * (0.7 + 0.6 * a_) + b_) % 1; sd = -1 if i % 2 else 1; th = 0.35 + 1.0 * c_; sp = (5.2 + 7 * d_) * k; tt = u * 1.35; z = -0.2 + sp * math.sin(th) * tt - 4.9 * tt * tt; o.hide_render = z < -0.7 or k < 0.04; o.location = (1.9 - 11 * u * (0.35 + 0.65 * k) - 2.5 * a_, sd * (0.55 + sp * math.cos(th) * tt * 0.75), z)
            for i, o in enumerate(mv): o.location = (-1.6, (3.2 if i else -3.2) * (0.6 + 0.4 * k), 1.5 * k); o.scale = (6.5, 2.6, 0.2 + 3.0 * k); o.hide_render = k < 0.06
            ms.t.nodes["mp"].inputs["Location"].default_value = (f * 0.05, 0, -f * 0.03); lean = 0.55 * sm(f / 60) * (1 - 0.8 * sm((f - 480) / 160)); r.rotation_euler = (0.3 * lean, 0, math.pi / 2); RJ["neck"].rotation_euler = (-1.0 * lean, 0, 0)
        else: r.rotation_euler = (-0.05 * on, 0, math.pi / 2)
        if m == "launch":
            if f < 200: L.aim(cam, Vector((6.6 - 2.2 * sm(f / 190), -5.4 + 0.6 * sm(f / 190), 1.5)) + q * 0.02 * on, Vector((-1.4, 0, 0.9)))
            else: h = sm((f - 200) / 150); L.aim(cam, Vector((4.4 + 6 * h, -4.8 - 6 * h, 1.5 + 0.8 * h)) + q * 0.05 * (1 - h), Vector((min(x, 260) * 0.98 - 1, 0, 0.9)).lerp(Vector((-8, 0, 2)), sm((f - 640) / 160)))
        elif m == "run": a = -2.35 + 1.75 * e; R = 7.6 - 1.4 * e; L.aim(cam, Vector((-1.6 + R * math.cos(a), R * math.sin(a), 1.9 - 0.7 * e)) + q * 0.022, Vector((-1.3 + 0.7 * e, 0, 0.95)))
        else: a = -0.75 - 0.5 * e; R = 8.6 - 2.2 * e; L.aim(cam, Vector((R * math.cos(a), R * math.sin(a), 1.7 + 0.8 * e)) + q * 0.03 * v / 3.2, Vector((-0.6, 0, 0.95)))
    return P.at720(update, s)
