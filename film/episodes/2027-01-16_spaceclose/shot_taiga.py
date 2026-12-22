"""눈 덮인 숲 (1장 끝): 밤의 침엽수림, 그을린 공 모양 캡슐과 나뭇가지에 걸린 낙하산, 모닥불 앞 두 사람. 눈이 내림. 420 부터 새벽이 밝아 오며 스키 자국이 보임. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
import bmesh
ANCHORS = []


def pine(seed):
    rnd = random.Random(seed); bm = bmesh.new(); bmesh.ops.create_cone(bm, segments=7, radius1=0.022, radius2=0.004, depth=1.0, cap_ends=True); [setattr(v.co, "z", v.co.z + 0.5) for v in bm.verts]; nb = len(bm.faces); idx = []
    for k in range(15):
        z = 0.14 + 0.055 * k; r = 0.21 * (1 - (z - 0.1) / 0.95) + 0.012; n = 11
        for snow, dz, sc in ((0, 0, 1.0), (1, 0.011, 0.86)):
            c = bm.verts.new((0, 0, z + 0.075 + dz)); ring = [bm.verts.new((r * sc * (1 if i % 2 else 0.6) * math.cos(i * 6.283 / (2 * n) + k) * rnd.uniform(0.85, 1.12), r * sc * (1 if i % 2 else 0.6) * math.sin(i * 6.283 / (2 * n) + k) * rnd.uniform(0.85, 1.12), z - 0.018 * (i % 2) + dz)) for i in range(2 * n)]
            for i in range(2 * n): bm.faces.new((c, ring[i], ring[(i + 1) % (2 * n)])); idx.append(1 + snow)
    me = bpy.data.meshes.new("pine"); bm.to_mesh(me); bm.free(); me.materials.append(L.principled("bk", (0.07, 0.05, 0.04), rough=0.95)); me.materials.append(L.principled("nd", (0.018, 0.05, 0.03), rough=0.85)); me.materials.append(L.principled("sn", (0.82, 0.87, 0.95), rough=0.8))
    for i, p in enumerate(me.polygons): p.material_index = 0 if i < nb else idx[i - nb]
    return me


def build(s):
    P.reset(s); P.look(exposure=0.8, bloom=0.6); M = P.mats(); rnd = random.Random(15); w, _ = P.day_sky(elev=4, rot=30, strength=0.02, haze=1.2); su = P.sun(direction=Vector((-0.55, -0.7, -0.24)).normalized(), energy=0.35, angle=1.5, color=(0.6, 0.72, 1.0))
    n, size = 300, 240.0; H = (3.0 * P.fbm(n, 7, 5, 7)).astype(np.float32); xs = np.linspace(-size / 2, size / 2, n); X, Y = np.meshgrid(xs, xs); H *= np.clip((np.hypot(X, Y) - 5) / 12, 0.08, 1).astype(np.float32); sn = L.add_bump(L.principled("snow", (0.84, 0.89, 0.97), rough=0.7), "noise", 2.2, 0.45, 0.06); P.heightfield(H, size, mat=sn)
    pr = [pine(k) for k in range(4)]; z_ = lambda x, y: float(H[int((y / size + 0.5) * (n - 1)), int((x / size + 0.5) * (n - 1))])
    for k in range(1500):
        x, y = rnd.uniform(-115, 115), rnd.uniform(-60, 115); r = math.hypot(x, y)
        if r < 10.5 or (abs(x - 2) < 6 and y < 0): continue
        P.inst(pr[k % 4], (x, y, z_(x, y) - 0.2), rnd.uniform(11, 21), (rnd.uniform(-0.03, 0.03), rnd.uniform(-0.03, 0.03), rnd.uniform(0, 6)))
    c = L.empty("cap", loc=(3.4, 2.6, 0.75)); c.rotation_euler = (0.35, 0.3, 0.6); L.sphere(1.18, mat=P.rusty("char", (0.17, 0.14, 0.12), 0.65, 1.8, 0.2), parent=c, seg=72); L.cyl(0.46, 0.06, loc=(0, -1.13, 0.1), rot=(math.pi / 2, 0, 0), mat=M["dark"], parent=c, verts=48); L.torus(0.47, 0.05, loc=(0, -1.13, 0.1), rot=(math.pi / 2, 0, 0), mat=M["steel"], parent=c, seg=48); L.sphere(1.6, loc=(3.4, 2.6, -0.62), scale=(1.35, 1.3, 0.55), mat=sn, seg=48)
    ob = L.principled("para", (0.85, 0.26, 0.05), rough=0.8); vs, fs = [], []
    for i in range(27):
        for j in range(19): u, v = i / 26, j / 18; vs.append((5.2 + 6.0 * u + 0.25 * math.sin(v * 9), 6.0 + 1.6 * v + 0.35 * math.sin(u * 17), 8.6 - 6.2 * v * (0.55 + 0.45 * math.sin(3.14 * u)) + 0.4 * math.sin(u * 12 + v * 4)))
    fs = [(i * 19 + j, (i + 1) * 19 + j, (i + 1) * 19 + j + 1, i * 19 + j + 1) for i in range(26) for j in range(18)]; me = bpy.data.meshes.new("pa"); me.from_pydata(vs, [], fs); me.materials.append(ob); [setattr(p, "use_smooth", True) for p in me.polygons]; bpy.context.collection.objects.link(bpy.data.objects.new("pa", me)); P.struts([((3.6, 2.8, 1.9), vs[k * 19 * 3 + 18]) for k in range(9)], 0.012, M["white"], "lines")
    bk = L.principled("log", (0.13, 0.08, 0.05), rough=0.9); [L.cyl(0.07, 1.3, loc=(-0.2, 0, 0.14 + 0.02 * k), rot=(1.45, 0, k * 1.05), mat=bk, verts=10) for k in range(6)]; fm = P.flame_mat("fl", 3.0); fe = P.flame_mesh(fm.m); fl = [P.inst(fe, (-0.2 + rnd.uniform(-0.28, 0.28), rnd.uniform(-0.28, 0.28), 0.1), rnd.uniform(0.35, 0.75), (0, 0, k)) for k in range(11)]; [setattr(o, "visible_shadow", False) for o in fl]; fp = P.point("fire", (-0.2, 0, 0.75), 330, (1, 0.42, 0.12), 0.25)
    for x, y, r_, b in ((-1.75, 0.75, 1.95, "orange"), (0.9, 1.35, -0.5, "orange")): a, _ = P.suit(M, "stand", b, "berkut"); a.location = (x, y, 1.12); a.rotation_euler = (0.06, 0, r_ + 0.2)
    sp = P.spray(150, L.principled("em", (1, 0.4, 0.1), emit=(1, 0.4, 0.08), estr=20), rnd, 0.004, 0.012); sk = L.principled("track", (0.42, 0.5, 0.62), rough=0.9); [L.curve_tube([(1.4 + d + 0.6 * math.sin(k * 0.35), -14 + k * 0.9, z_(1.4 + d, -14 + k * 0.9) + 0.012) for k in range(14)], radius=0.045, mat=sk) for d in (0, 0.3)]
    fk = P.snowflakes(1100, 9, rnd); cam = L.camera((0, 0, 0), (0, 0, 0), lens=26); cam.data.clip_end = 2000; P.portrait_lens(cam, s, 0.7)

    def update(f):
        t = f / 719.0; d = sm((f - 380) / 260); w.node_tree.nodes["bg"].inputs[1].default_value = 0.012 + 0.13 * d; su.data.energy = 0.35 + 3.2 * d; su.data.color = (0.6 + 0.4 * d, 0.72 + 0.08 * d, 1 - 0.38 * d); fm.t.nodes["tm"].outputs[0].default_value = f * 0.045; fp.data.energy = 330 * (0.85 + 0.12 * math.sin(f * 0.4) + 0.08 * math.sin(f * 0.93)) * (1 - 0.4 * d)
        for o, a, b, c_, e in sp: u = (f * 0.012 * (0.5 + c_) + b) % 1; o.location = (-0.2 + 0.5 * (a - 0.5) + 0.5 * math.sin(u * 6 + a * 9) * u, 0.5 * (e - 0.5) * (1 + 2 * u), 0.4 + 3.4 * u)
        a = -1.9 + 0.55 * t; r = 9.0 - 2.0 * sm(t); cp = Vector((r * math.cos(a) + 0.8, r * math.sin(a), 1.7 + 0.9 * t)); L.aim(cam, cp, Vector((1.0, 1.2, 1.9))); P.move_flakes(fk, 9, f, cp, (0.012, 0.006), 0.022)
    return P.at720(update, s)
