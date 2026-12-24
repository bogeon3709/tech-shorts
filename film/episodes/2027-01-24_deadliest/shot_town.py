"""1889년 독일 옛 도시 (훅·1장): 뾰족지붕 집들과 첨탑, 언덕. 공장 굴뚝 옆에서 누런 안개가 새어 나와 골목을 타고 번짐. flee: 거리에서 사람들이 안개를 피해 달아남. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def roof_house(w, d, h, r, wm, rm, dk, parent, rnd):
    L.box(w, d, h, loc=(0, 0, h / 2), mat=wm, parent=parent); me = bpy.data.meshes.new("rf"); o_ = 0.35; me.from_pydata([(-w / 2 - o_, -d / 2 - o_, h - 0.1), (w / 2 + o_, -d / 2 - o_, h - 0.1), (w / 2 + o_, d / 2 + o_, h - 0.1), (-w / 2 - o_, d / 2 + o_, h - 0.1), (0, -d / 2 - o_, h + r), (0, d / 2 + o_, h + r)], [], [(0, 1, 4), (2, 3, 5), (1, 2, 5, 4), (3, 0, 4, 5), (0, 3, 2, 1)]); me.materials.append(rm); o = bpy.data.objects.new("rf", me); bpy.context.collection.objects.link(o); o.parent = parent
    n = max(2, int(w / 1.6))
    for z in np.arange(1.7, h - 0.6, 2.5):
        for k in range(n):
            x = (k + 0.5) / n * w - w / 2
            for sy in (-1, 1): L.box(0.75, 0.06, 1.15, loc=(x, sy * (d / 2 + 0.02), z), mat=rnd.choice(dk), parent=parent)
    for sy in (-1, 1): P.struts([((-w / 2, sy * (d / 2 + 0.03), z), (w / 2, sy * (d / 2 + 0.03), z)) for z in np.arange(2.8, h + 0.1, 2.5)] + [((x, sy * (d / 2 + 0.03), 0), (x, sy * (d / 2 + 0.03), h)) for x in np.linspace(-w / 2, w / 2, n + 1)], 0.075, BEAM[0], "bm", parent, 0)


BEAM = [None]


def build(s):
    fl = s.get("flee"); P.reset(s); P.look(exposure=0.45, bloom=0.4); M = P.smats(); rnd = random.Random(11); P.day_sky(elev=9, rot=70, strength=0.11, haze=1.6); P.sun(direction=Vector((-0.75, 0.5, -0.42) if not fl else (-0.32, 0.85, -0.5)).normalized(), energy=4.6, angle=1.0, color=(1, 0.74, 0.5)); BEAM[0] = L.principled("beam", (0.1, 0.05, 0.025), rough=0.8)
    wm = [P.concrete(f"pl{k}", c, 0.5, 0.25).m for k, c in enumerate(((0.62, 0.54, 0.4), (0.56, 0.4, 0.28), (0.5, 0.5, 0.42), (0.6, 0.48, 0.44)))]; rm = [L.add_bump(L.principled(f"rf{k}", c, rough=0.8), "noise", 3, 0.6, 0.1) for k, c in enumerate(((0.36, 0.1, 0.05), (0.28, 0.08, 0.05), (0.2, 0.1, 0.08)))]; dk = [L.principled("wn", (0.02, 0.025, 0.03), rough=0.1, coat=0.6), L.principled("wn2", (0.4, 0.25, 0.1), rough=0.4, emit=(1, 0.6, 0.25), estr=0.9)]; G = P.concrete("cob", (0.3, 0.27, 0.23), 1.6, 0.9).m; L.box(900, 900, 0.1, loc=(0, 0, -0.05), mat=G)
    pr = []
    for k in range(9): g = L.empty(f"h{k}", (0, 0, -500)); roof_house(rnd.uniform(6, 9), rnd.uniform(8, 11), rnd.choice((6, 8.2, 8.2, 10.6)), rnd.uniform(4, 6), rnd.choice(wm), rnd.choice(rm), dk, g, rnd); pr.append(g)
    def put(g, x, y, a):
        q = L.empty("h", (x, y, 0)); q.rotation_euler = (0, 0, a)
        for c in g.children: o = bpy.data.objects.new("i", c.data); bpy.context.collection.objects.link(o); o.parent = q; o.matrix_local = c.matrix_local.copy(); [o.modifiers.new(m.name, m.type) for m in ()]
    for ix in range(-7, 8):
        for iy in range(-2, 13):
            x, y = ix * 11.5 + (iy % 2) * 3, iy * 14.0
            if abs(x) < 5.5 or (abs(x) < 14 and 38 < y < 66): continue
            put(rnd.choice(pr), x + rnd.uniform(-0.8, 0.8), y + rnd.uniform(-1, 1), (math.pi / 2 if abs(x) < 14 else rnd.choice((0, math.pi / 2))) + rnd.uniform(-0.06, 0.06))
    st = P.concrete("stone", (0.42, 0.24, 0.18), 0.4, 0.4).m; L.box(9, 9, 34, loc=(0, 92, 17), mat=st); L.box(14, 34, 16, loc=(0, 112, 8), mat=st); L.lathe([(5.2, 0), (4.4, 8), (0.15, 34)], mat=st, loc=(0, 92, 33), steps=8); [L.lathe([(0.9, 0), (0.05, 7)], mat=st, loc=(x, 92 + y, 33), steps=6) for x in (-4, 4) for y in (-4, 4)]
    fc = L.empty("fac", (-9.5, 24, 0)) if not fl else L.empty("fac", (0, 60, 0)); L.box(9, 13, 7, loc=(0, 0, 3.5), mat=P.concrete("brick", (0.38, 0.14, 0.09), 1.0, 0.5).m, parent=fc); L.lathe([(1.1, 0), (0.8, 17), (0.95, 17.2), (0.95, 18), (0.6, 18)], mat=P.concrete("brick2", (0.36, 0.13, 0.08), 1.0, 0.5).m, parent=fc, loc=(-2.5, 3, 0), steps=32); L.box(3, 0.1, 3.2, loc=(2, -6.52, 1.6), mat=L.glow("door", (0.8, 0.8, 0.15), 1.2), parent=fc)
    n = 160; size = 1800.0; xs = np.linspace(-size / 2, size / 2, n); X, Y = np.meshgrid(xs, xs); H = (120 * np.abs(P.fbm(n, 5, 3, 5)) + 25) * np.clip((np.hypot(X, Y - 80) - 230) / 240, 0, 1) - 0.5; P.heightfield(H.astype(np.float32), size, mat=P.ground_mat("hill", (0.06, 0.11, 0.04), (0.1, 0.13, 0.05), 0.02, 0.6, 2).m, name="hill")
    vm = P.fume("fume", (0.66, 0.72, 0.08), 0.055 if fl else 0.05, 0.9, 0.3); PF = [(L.sphere(1, mat=vm.m, seg=18), rnd.uniform(-1, 1), rnd.uniform(0.8, 1.25)) for _ in range(2 if fl else 4)]; vm.m.cycles.volume_step_rate = 40.0; [setattr(o, "visible_shadow", False) for o, *_ in PF]; F = []
    if fl:
        cs = [P.cloth(f"cl{k}", c) for k, c in enumerate(((0.05, 0.05, 0.06), (0.16, 0.09, 0.05), (0.07, 0.09, 0.14), (0.2, 0.18, 0.15)))]; hr = L.principled("hr", (0.05, 0.03, 0.02), rough=0.7)
        for k in range(15): g, J = P.figure(cs[k % 4], M["skin"], "hair", hr, None, M["boot"], None, f"p{k}", rnd.uniform(0.95, 1.1)); L.cyl(0.115, 0.14, loc=(0, 0.01, 0.35), mat=cs[0], parent=J["neck"], verts=28, bevel=0.02) if k % 2 else None; F.append((g, J, rnd.uniform(-3.4, 3.4), 3 + k * 2.0 + rnd.uniform(-0.6, 0.6), rnd.uniform(0, 6), rnd.uniform(0.9, 1.15)))
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=26); cam.data.clip_end = 5000; P.portrait_lens(cam, s, 0.72)

    def update(f):
        t = f / 719.0; e = sm(t); vm.t.nodes["mp"].inputs["Location"].default_value = (f * 0.004, -f * 0.003, 0)
        for i, (o, j, q) in enumerate(PF):
            if fl: y = 60 - 40 * t + 14 * i; o.location = (1.5 * j, y, 3.2); o.scale = (7, 9, 4.4 * q)
            else: u = sm((f - 30 - i * 45) / 330); o.hide_render = u < 0.02; a = -1.3 + i * 0.75; o.location = (-9.5 + (6 + 17 * u) * math.cos(a) * (0.3 + u), 20 + (6 + 22 * u) * math.sin(a) * (0.3 + u) + 5 * u, 3 + 3.5 * u); o.scale = (2 + 13 * u * q, 2 + 14 * u * q, 1.5 + 4.6 * u)
        for g, J, x, y0, ph, v in F: p = ph + f * 0.115 * v; y = y0 - f * 0.026 * v; P.walk(J, p, 0.95); g.location = (x + 0.12 * math.sin(p * 0.5), y, 0.93 + 0.05 * abs(math.cos(p))); g.rotation_euler = (0.2, 0, 0.06 * math.sin(p)); hold = ph < 3.4; P.pose(J, sl=((0.9 * math.sin(p), 0, 0) if not hold else (-1.15, 0, 0.35)), sr=(-0.9 * math.sin(p), 0, 0), el=((-1.2, 0, 0) if not hold else (-2.05, 0, 0.35)), er=(-1.2, 0, 0), neck=(-0.25, 0, 0))
        if fl: L.aim(cam, Vector((-1.7 + 0.8 * e, -6.5 + 0.6 * t, 1.35 + 0.35 * e)), Vector((0.2, 14, 2.4)))
        else: L.aim(cam, Vector((26 - 14 * e, -26 + 12 * e, 27 + 5 * e)), Vector((-3 + 2 * e, 34, 6)))
    return P.at720(update, s)
