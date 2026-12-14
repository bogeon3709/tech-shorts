"""돼지 DNA 수술: 어두운 공간을 가로지르는 거대한 유리구슬 이중나선. 카메라가 나선을 따라 날아감.
0~90 나선 위 69개 편집 지점에 빛 고리가 차례로 켜짐 → 90~170 붉은 구간 3곳이 '싹둑' 잘려 조각나 흩어짐 →
170~250 금빛 사람 유전자 7구간이 날아와 끼워짐 → 250~359 홈에 숨은 녹색 바이러스 입자 59개가 꺼지며 쪼그라듦."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as PT
from film import lib3d as L
from mathutils import Vector, Euler
import bpy, bmesh

ANCHORS = ["a_cut", "a_gold", "a_virus"]


def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def build(s):
    L.reset(1080, 1920)
    PT.setup_look(exposure=0.0, bloom=0.7)
    L.world("studio_small_09", strength=0.05, rot=0.0, bg=(0.002, 0.003, 0.008))
    rnd = random.Random(4)
    R, PITCH, BP = 0.22, 1.0, 22
    dx = PITCH / BP
    X0, X1 = -4.5, 4.5
    nbp = int((X1 - X0) / dx)
    bead = L.principled("bead", (0.55, 0.7, 1.0), rough=0.05, coat=1.0, transm=0.6, ior=1.5)
    cols = [(0.3, 0.6, 1.0), (0.4, 1.0, 0.75), (1.0, 0.55, 0.85), (0.75, 0.6, 1.0)]
    # 오브젝트 속성으로 색·빛 바꾸는 유리 재질
    m = bpy.data.materials.new("rung"); m.use_nodes = True; nt = m.node_tree; pb = nt.nodes["Principled BSDF"]
    pb.inputs["Transmission Weight"].default_value = 0.7; pb.inputs["Roughness"].default_value = 0.05; pb.inputs["Coat Weight"].default_value = 1.0
    at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_type = "OBJECT"; at.attribute_name = "col"
    ae = nt.nodes.new("ShaderNodeAttribute"); ae.attribute_type = "OBJECT"; ae.attribute_name = "em"
    nt.links.new(at.outputs["Color"], pb.inputs["Base Color"]); nt.links.new(at.outputs["Color"], pb.inputs["Emission Color"]); nt.links.new(ae.outputs["Fac"], pb.inputs["Emission Strength"])
    bm_ = bpy.data.meshes.new("bead"); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=1.0); bm.to_mesh(bm_); bm.free()
    for p in bm_.polygons: p.use_smooth = True
    bm_.materials.append(bead)
    rm_ = bpy.data.meshes.new("rod"); bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=1.0, radius2=1.0, depth=1.0); bm.to_mesh(rm_); bm.free()
    for p in rm_.polygons: p.use_smooth = True
    rm_.materials.append(m)
    # 구간: 잘라낼 3곳, 금빛 7곳
    cut_c = [-2.6, 0.2, 2.9]
    gold_c = [-3.6, -1.6, -0.7, 1.1, 1.9, 3.6, 4.1]
    steps = []
    for i in range(nbp):
        x = X0 + i * dx; a = i * 2 * math.pi / BP
        p1 = Vector((x, R * math.cos(a), R * math.sin(a))); p2 = Vector((x, R * math.cos(a + math.pi * 0.8), R * math.sin(a + math.pi * 0.8)))
        b1 = bpy.data.objects.new("b", bm_); b2 = bpy.data.objects.new("b", bm_)
        for b_, p in ((b1, p1), (b2, p2)):
            bpy.context.collection.objects.link(b_); b_.location = p; b_.scale = (0.036,) * 3
        mid = (p1 + p2) / 2
        rods = []
        for q, c in ((p1, rnd.choice(cols)), (p2, rnd.choice(cols))):
            r = bpy.data.objects.new("r", rm_); bpy.context.collection.objects.link(r)
            d = (mid - q); r.location = q + d / 2
            r.rotation_mode = "QUATERNION"; r.rotation_quaternion = d.to_track_quat("Z", "Y")
            r.scale = (0.016, 0.016, d.length * 0.92); r["col"] = c; r["em"] = 0.6
            rods.append((r, c))
        kind = "cut" if any(abs(x - c) < 0.22 for c in cut_c) else ("gold" if any(abs(x - c) < 0.16 for c in gold_c) else "")
        steps.append(dict(x=x, b=(b1, b2), p=(p1, p2), rods=rods, kind=kind, home=[b1.location.copy(), b2.location.copy()] + [r.location.copy() for r, _ in rods],
                          v=[Vector((rnd.uniform(-0.3, 0.3), rnd.uniform(-1, 1), rnd.uniform(-1.2, -0.2))) for _ in range(4)],
                          spin=[Vector((rnd.uniform(-3, 3), rnd.uniform(-3, 3), rnd.uniform(-3, 3))) for _ in range(4)], gin=Vector((rnd.uniform(-0.2, 0.2), rnd.uniform(0.8, 1.6), rnd.uniform(0.5, 1.4))), d=rnd.random()))
    # 69 편집 표시 고리
    rmat = L.glow("ring", (1.0, 0.85, 0.4), 0.0)
    ring_xs = sorted(cut_c + gold_c + [X0 + 0.2 + (X1 - X0 - 0.4) * (k + 0.5) / 59 + rnd.uniform(-0.03, 0.03) for k in range(59)])
    rings = []
    for k, x in enumerate(ring_xs):
        L.torus(R + 0.05, 0.0025, loc=(x, 0, 0), rot=(0, math.radians(90), 0), mat=rmat, name=f"ring{k}", seg=64)
        rings.append(bpy.data.objects[f"ring{k}"] if f"ring{k}" in bpy.data.objects else bpy.context.object)
    rmats = []
    for k, o in enumerate(rings):
        mm = L.glow(f"rg{k}", (1.0, 0.85, 0.4), 0.0); o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(mm); rmats.append((mm, k))
    # 바이러스 입자 59 (가시 공) — 홈 속
    vir_m = L.principled("virus", (0.2, 0.9, 0.4), rough=0.3, emit=(0.2, 1.0, 0.4), estr=3.0)
    vme = bpy.data.meshes.new("vir"); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    for v in bm.verts: v.co *= 1.0
    bm.to_mesh(vme); bm.free(); vme.materials.append(vir_m)
    spike = bpy.data.meshes.new("spk"); bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.12, radius2=0.25, depth=0.5); bm.to_mesh(spike); bm.free(); spike.materials.append(vir_m)
    viruses = []
    for k in range(59):
        x = X0 + 0.3 + (X1 - X0 - 0.6) * (k + rnd.random() * 0.5) / 59
        a = (x - X0) / dx * 2 * math.pi / BP + math.pi * 1.4
        c = Vector((x, R * 0.55 * math.cos(a), R * 0.55 * math.sin(a)))
        vo = bpy.data.objects.new("v", vme); bpy.context.collection.objects.link(vo); vo.location = c; sc = rnd.uniform(0.028, 0.04); vo.scale = (sc,) * 3
        for j in range(14):
            dd = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized()
            sp = bpy.data.objects.new("s", spike); bpy.context.collection.objects.link(sp); sp.parent = vo
            sp.location = dd * 1.15; sp.rotation_mode = "QUATERNION"; sp.rotation_quaternion = dd.to_track_quat("Z", "Y"); sp.scale = (1, 1, 1)
        viruses.append((vo, sc, rnd.random()))
    L.empty("a_cut", loc=(0.2, 0, 0)); L.empty("a_gold", loc=(1.1, 0, 0)); L.empty("a_virus", loc=tuple(viruses[30][0].location))
    # 떠다니는 먼지 보케
    dm = L.glow("dust", (0.5, 0.7, 1.0), 3.0)
    for k in range(120):
        L.sphere(rnd.uniform(0.004, 0.012), loc=(rnd.uniform(-5, 5), rnd.uniform(-2.5, 2.5), rnd.uniform(-2, 2)), mat=dm, name="dust", seg=8)
    L.area("key", (0, -2, 2.5), (0, 0, 0), 300, 3, (0.7, 0.8, 1.0)); L.area("rimw", (0, 3, -1), (0, 0, 0), 200, 3, (1.0, 0.6, 0.4))
    for nm in ("key", "rimw"): bpy.data.objects[nm].visible_camera = False; bpy.data.objects[nm].visible_glossy = False
    cam = L.camera((-3.5, -1.1, 0.35), (-2.8, 0, 0), lens=30, fstop=2.0, focus=1.2)
    N = s["frames"]
    gold = Vector((1.0, 0.72, 0.25)); red = Vector((1.0, 0.12, 0.08))

    def update(f):
        # 편집 고리 켜짐 (왼→오)
        for mm, k in rmats:
            on = sm((f - 5 - k * 1.1) / 6)
            mm.node_tree.nodes["Emission"].inputs[1].default_value = 3.0 * on * (1 - 0.85 * sm((f - 95) / 40))
        for st in steps:
            k = st["kind"]; b1, b2 = st["b"]
            objs = [b1, b2] + [r for r, _ in st["rods"]]
            if k == "cut":
                hot = sm((f - 85) / 10); go = sm((f - 100 - st["d"] * 15) / 60)
                for j, o in enumerate(objs):
                    o.location = st["home"][j] + st["v"][j % 4] * go * 1.6 + Vector((0, 0, -0.8 * go * go))
                    o.rotation_mode = "XYZ" if o in (b1, b2) else "QUATERNION"
                    if o in (b1, b2):
                        o.rotation_euler = Euler(tuple(st["spin"][j % 4] * go))
                for r, c in st["rods"]:
                    cc = Vector(c).lerp(red, hot); r["col"] = tuple(cc); r["em"] = 0.6 + 6 * hot * (1 - go)
                vis = go < 0.98
                for o in objs: o.hide_render = not vis
            elif k == "gold":
                g = sm((f - 165 - st["d"] * 25) / 50)
                for j, o in enumerate(objs):
                    o.location = st["home"][j] + st["gin"] * (1 - g) * 2.0
                    o.hide_render = g < 0.01
                for r, c in st["rods"]:
                    r["col"] = tuple(gold); r["em"] = 1.0 + 5.0 * sm((f - 200) / 20) * (1 - 0.5 * sm((f - 260) / 40))
        for vo, sc, d in viruses:
            off = sm((f - 250 - d * 40) / 35)
            s_ = sc * (1 - 0.75 * off); vo.scale = (s_,) * 3
            vo.rotation_euler = (f * 0.02, f * 0.013, 0)
        vir_m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 3.0 * (1 - sm((f - 255) / 70))
        vir_m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*Vector((0.2, 0.9, 0.4)).lerp(Vector((0.05, 0.06, 0.06)), sm((f - 255) / 70)), 1)
        # 카메라: 나선을 따라 이동, 구간별로 그 지점을 봄
        t = f / (N - 1)
        keys = [(0, -3.4), (85, 0.0), (165, 0.4), (250, 1.4), (359, 2.6)]
        cx = keys[-1][1]
        for (fa, xa), (fb, xb) in zip(keys, keys[1:]):
            if fa <= f <= fb:
                cx = xa + (xb - xa) * sm((f - fa) / (fb - fa)); break
        p = Vector((cx - 0.35, -1.15 + 0.15 * math.sin(f * 0.01), 0.25 + 0.12 * math.sin(f * 0.008)))
        tgt = Vector((cx, 0.0, 0.0))
        L.aim(cam, p, tgt, roll=math.radians(90)); cam.data.dof.focus_distance = (p - tgt).length
    return update
