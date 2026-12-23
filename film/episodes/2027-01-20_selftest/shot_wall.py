"""벽돌 벽 충돌 (1장): 이름 없는 옛날 승용차가 느린 화면으로 벽돌 벽을 들이받음(140). 벽돌이 터져 날고 앞쪽이 구겨지며 유리가 부서짐. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def build(s):
    P.reset(s); P.look(exposure=0.1, bloom=0.4); M = P.smats(); rnd = random.Random(6); P.day_sky(elev=28, rot=60, strength=0.1, haze=0.8); P.sun(direction=Vector((0.35, 0.6, -0.5)).normalized(), energy=5.2, angle=0.6, color=(1, 0.93, 0.82)); L.box(400, 400, 0.1, loc=(0, 0, -0.05), mat=P.ground_mat("asp", (0.09, 0.09, 0.095), (0.05, 0.05, 0.055), 1.5, 0.6, 0.02).m); [L.box(2.2, 0.14, 0.004, loc=(x, 2.6, 0.004), mat=M["white"]) for x in range(-40, 41, 5)]
    bk = [L.box(0.122, 0.248, 0.0812, mat=P.flesh(f"bk{k}", c, tuple(v * 0.6 for v in c), 9, 0.5, 0.01, 0.9, 0.0).m, bevel=0.006) for k, c in enumerate(((0.42, 0.13, 0.08), (0.5, 0.18, 0.1), (0.34, 0.1, 0.07)))]; [setattr(o, "hide_render", True) for o in bk]; BR = []
    for z in range(30):
        for y in range(28):
            for l in range(2): o = P.inst(bk[rnd.randrange(3)].data, (0, 0, 0)); p = Vector((0.06 + l * 0.125, (y - 13.5) * 0.25 + (z % 2) * 0.125, 0.04 + z * 0.082)); d = math.hypot(p.y, (p.z - 0.75) * 1.1) + rnd.uniform(-0.2, 0.2) + 0.16 * math.sin(p.y * 5 + p.z * 4); BR.append((o, p, d, Vector((rnd.uniform(2.0, 6.5), rnd.uniform(-0.6, 0.6) + p.y * 1.3, rnd.uniform(-0.4, 2.6) + (p.z - 0.6) * 1.0)), Vector((rnd.uniform(-5, 5), rnd.uniform(-5, 5), rnd.uniform(-5, 5)))))
    car = L.empty("car"); pt = L.principled("paint", (0.03, 0.22, 0.3), rough=0.22, coat=1.0, coat_rough=0.03, metal=0.35); ch = M["steel"]; n = 60; NW = 26
    def hull(x): return (0.86 - 0.05 * abs(x) ** 2 * 0.12)
    top = lambda x: 0.86 - 0.05 * (abs(x) / 2.2) ** 3 - 0.03 * (x > 0.5) * (x - 0.5)
    vs = []; xs = np.linspace(-2.25, 2.2, n)
    for x in xs:
        en = 1 - 0.18 * (abs(x) / 2.25) ** 6; w = 0.88 * en
        for j in range(NW): a = j / (NW - 1) * math.pi; c_, s_ = math.cos(a), math.sin(a); q = 0.28; y = w * math.copysign(abs(c_) ** q, c_); z = 0.34 + (top(x) - 0.34) * abs(s_) ** q; vs.append((x, y, z))
    me = bpy.data.meshes.new("hull"); fc = [(i * NW + j, i * NW + j + 1, (i + 1) * NW + j + 1, (i + 1) * NW + j) for i in range(n - 1) for j in range(NW - 1)] + [tuple(range(NW)), tuple((n - 1) * NW + k for k in reversed(range(NW)))]; me.from_pydata(vs, [], fc); [setattr(p, "use_smooth", len(p.vertices) == 4) for p in me.polygons]; me.materials.append(pt); hu = bpy.data.objects.new("hull", me); bpy.context.collection.objects.link(hu); hu.parent = car; V0 = np.array(vs, np.float32)
    cb = L.empty("cab", (0, 0, 0), car); gm = L.principled("glass", (0.03, 0.05, 0.06), rough=0.04, metal=0.5); prof = [(-1.5, 0.84), (-1.05, 1.32), (0.15, 1.36), (0.78, 0.85)]
    def slab(p, w, mt): me = bpy.data.meshes.new("s"); k = len(p); me.from_pydata([(x, -w, z) for x, z in p] + [(x, w, z) for x, z in p], [], [tuple(range(k)), tuple(reversed(range(k, 2 * k)))] + [(i, i + k, (i + 1) % k + k, (i + 1) % k) for i in range(k)]); me.materials.append(mt); o = bpy.data.objects.new("s", me); bpy.context.collection.objects.link(o); o.parent = cb; b = o.modifiers.new("b", "BEVEL"); b.width = 0.05; b.segments = 3; return o
    slab([(-1.42, 0.86), (-1.02, 1.28), (0.12, 1.32), (0.7, 0.86)], 0.76, gm); slab([(-1.1, 1.29), (-1.0, 1.36), (0.08, 1.4), (0.2, 1.32)], 0.74, pt); P.struts([((a, y, 0.85), (b, y * 0.97, 1.33)) for a, b in ((-1.46, -1.06), (-0.35, -0.38), (0.74, 0.14)) for y in (-0.765, 0.765)], 0.03, pt, "pil", cb)
    WH = []
    for x in (-1.35, 1.35):
        for y in (-0.8, 0.8): w = L.empty("w", (x, y, 0.33), car); L.torus(0.235, 0.095, rot=(math.pi / 2, 0, 0), mat=M["dark"], parent=w, seg=56); L.cyl(0.17, 0.12, rot=(math.pi / 2, 0, 0), mat=ch, parent=w, verts=40, bevel=0.03); [L.sphere(0.018, loc=(0.1 * math.cos(k * 1.257), math.copysign(0.065, y), 0.1 * math.sin(k * 1.257)), mat=M["dark"], parent=w, seg=10) for k in range(5)]; WH.append(w)
    fr = L.empty("front", (2.2, 0, 0), car); L.box(0.12, 1.7, 0.12, loc=(0.05, 0, 0.42), mat=ch, parent=fr, bevel=0.05); L.box(0.12, 1.7, 0.12, loc=(-4.5, 0, 0.45), mat=ch, parent=car, bevel=0.05).location = (-2.3, 0, 0.45); [L.cyl(0.095, 0.06, loc=(0.0, y, 0.66), rot=(0, math.pi / 2, 0), mat=L.glow("hl", (1, 0.9, 0.7), 5), parent=fr, verts=36) for y in (-0.62, 0.62)]; [L.torus(0.1, 0.014, loc=(0.03, y, 0.66), rot=(0, math.pi / 2, 0), mat=ch, parent=fr, seg=36) for y in (-0.62, 0.62)]; [L.box(0.03, 0.85, 0.02, loc=(0.02, 0, 0.56 + k * 0.045), mat=ch, parent=fr) for k in range(5)]
    gs = P.spray(900, L.principled("gsh", (0.8, 0.92, 0.95), rough=0.05, transm=0.5, coat=1), rnd, 0.006, 0.02, 1); du = P.spray(1500, L.principled("bd", (0.5, 0.2, 0.13), rough=1), rnd, 0.008, 0.035, 1); dv = P.cloud_volume("dust", density=0.35, scale=2.2, color=(0.85, 0.66, 0.55), aniso=0.2); ds = L.sphere(1, mat=dv.m, seg=16); cam = L.camera((0, 0, 0), (0, 0, 0), lens=32); P.portrait_lens(cam, s, 0.7)

    def update(f):
        t = f / 719.0; e = sm(t); T0 = 140.0; q = max(0.0, f - T0); pen = 1.35 * (1 - math.exp(-q / 75.0)); x = -2.28 + (pen if f > T0 else -(T0 - f) * 0.03); cr = 0.75 * (1 - math.exp(-q / 60.0)); car.location = (x, 0, 0); car.rotation_euler = (0, 0.1 * math.sin(math.pi * min(1, q / 420.0)), 0.02 * sm(q / 300)); nose = 2.2; V = V0.copy(); k = np.clip((V[:, 0] - 0.55) / 1.65, 0, 1); V[:, 0] -= cr * k ** 1.3; V[:, 2] += cr * 0.42 * k * (1 - k) * 2.4 * np.clip((V[:, 2] - 0.4) / 0.4, 0, 1) + cr * 0.05 * k * np.sin(V[:, 0] * 21 + V[:, 1] * 6); V[:, 1] *= 1 + 0.12 * cr * k + 0.05 * cr * k * np.sin(V[:, 0] * 17); me.vertices.foreach_set("co", V.ravel()); me.update(); fr.location.x = 2.2 - cr; fr.rotation_euler = (0, 0.25 * cr, 0.06 * cr); [setattr(w, "rotation_euler", (0, 0, 0)) or w.rotation_euler.__setitem__(1, (x + 5) * 3) for w in WH]; WH[2].location.x = WH[3].location.x = 1.35 - 0.35 * cr
        tt = q / 95.0
        for o, p, d, v, w in BR:
            u = max(0.0, tt - d * 0.32); hit = d < 1.55
            if u <= 0 or not hit: o.location = p + (Vector((0.05 * min(1, tt) * math.exp(-(d - 1.5) * 1.2), 0, 0)) if tt > 0 else Vector((0, 0, 0))); o.rotation_euler = (0, 0, 0); o.location.z -= 0
            else: z = p.z + v.z * u - 2.6 * u * u; g_ = z < 0.04; o.location = (p.x + v.x * u * (1 / (1 + 0.25 * u)) + pen * 0.4 * math.exp(-u), p.y + v.y * u * 0.55, max(0.04, z)); o.rotation_euler = tuple(a * min(u, 1.6) for a in w) if not g_ else tuple(a * min(u, 1.6) for a in w)
        for i, (o, a, b, c, dd) in enumerate(gs): u = max(0.0, tt - 0.12 - 0.15 * a); o.hide_render = u <= 0; o.location = (x + 0.45 + 2.6 * (0.4 + a) * u, (b - 0.5) * 1.5 + (b - 0.5) * 1.2 * u, max(0.01, 0.95 + 0.35 * c + (1.6 * dd - 0.2) * u - 2.4 * u * u))
        for i, (o, a, b, c, dd) in enumerate(du): u = max(0.0, tt - 0.1 * a); th = 6.283 * b; rr = 1.2 * math.sqrt(c); o.hide_render = u <= 0; o.location = (0.1 + (3.6 * a + 0.6) * u / (1 + 0.4 * u) - 1.4 * (dd > 0.75) * u, rr * math.cos(th) * (1 + 0.8 * u), max(0.01, 0.75 + rr * math.sin(th) * 0.6 + (2.2 * dd - 0.2) * u - 2.0 * u * u))
        w = 1 - math.exp(-tt * 0.9); ds.hide_render = tt <= 0.02; ds.location = (0.6 + 0.9 * w, 0, 0.7 + 0.5 * w); ds.scale = (0.4 + 2.2 * w, 0.8 + 2.0 * w, 0.4 + 1.3 * w); dv.t.nodes["dens"].inputs[1].default_value = 0.35 * (1 - 0.6 * w); dv.t.nodes["mp"].inputs["Location"].default_value = (-f * 0.004, 0, 0); sh = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * 0.05 * math.exp(-q / 30.0) * (q > 0); a = -1.95 + 0.75 * e; R = 5.2 - 0.5 * e; L.aim(cam, Vector((-0.4 + R * math.cos(a), R * math.sin(a), 1.25 + 0.35 * e)) + sh, Vector((-0.35 + 0.25 * e, 0, 0.8)))
    return P.at720(update, s)
