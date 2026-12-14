"""끝없는 대기 줄 → 키워서 받는 미래: 어두운 유리 바닥 위, 푸른빛 작은 사람 6천 명이 지평선까지 구불구불 줄을 섬
(신장을 기다리는 사람들). 카메라가 줄 맨 앞 바닥 높이에서 하늘로 솟구치며 줄의 끝없음을 보여 줌 0~200.
200~319 줄 옆으로 유리 배양 캡슐 줄이 앞에서부터 차례로 분홍빛(안에 신장)으로 켜지며 지평선까지 이어짐."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as PT
from film import lib3d as L
from mathutils import Vector
import bpy, bmesh

ANCHORS = ["a_head", "a_pod"]


def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def path(u):
    """u 0~1 → 줄 경로 (앞 0 에서 멀리 지평선 쪽 +y)."""
    y = u * 1500.0
    x = 8.0 * math.sin(u * 40.0) * (0.3 + 3 * u) + 30.0 * math.sin(u * 7.0) * u
    return Vector((x, y, 0.0))


def build(s):
    L.reset(1080, 1920)
    PT.setup_look(exposure=0.0, bloom=0.8)
    L.world("studio_small_09", strength=0.02, rot=0.0, bg=(0.004, 0.006, 0.014))
    rnd = random.Random(6)
    fl = L.principled("floor", (0.01, 0.012, 0.018), rough=0.12, coat=1.0)
    L.add_bump(fl, "noise", 0.6, 0.1, 0.002)
    L.box(3000, 3400, 0.1, loc=(0, 1500, -0.05), mat=fl, name="floor")
    # 사람 메시 (몸통 캡슐 + 머리)
    pm = bpy.data.meshes.new("person"); bm = bmesh.new()
    r = bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=0.17, radius2=0.2, depth=0.95); bmesh.ops.translate(bm, verts=r["verts"], vec=(0, 0, 0.62))
    r = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.12); bmesh.ops.translate(bm, verts=r["verts"], vec=(0, 0, 1.25))
    for sx in (-1, 1):
        r = bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.07, radius2=0.08, depth=0.6); bmesh.ops.translate(bm, verts=r["verts"], vec=(sx * 0.09, 0, 0.12))
    bm.to_mesh(pm); bm.free()
    for p in pm.polygons: p.use_smooth = True
    m = bpy.data.materials.new("ppl"); m.use_nodes = True; nt = m.node_tree; pb = nt.nodes["Principled BSDF"]
    pb.inputs["Base Color"].default_value = (0.25, 0.4, 0.7, 1); pb.inputs["Roughness"].default_value = 0.3
    ae = nt.nodes.new("ShaderNodeAttribute"); ae.attribute_type = "OBJECT"; ae.attribute_name = "em"
    pb.inputs["Emission Color"].default_value = (0.35, 0.6, 1.0, 1); nt.links.new(ae.outputs["Fac"], pb.inputs["Emission Strength"])
    pm.materials.append(m)
    P = []
    NP = 6000
    for k in range(NP):
        u = (k // 2) / (NP // 2)
        c = path(u); c2 = path(min(1, u + 0.0005))
        side = (c2 - c).normalized().cross(Vector((0, 0, 1)))
        o = bpy.data.objects.new("p", pm); bpy.context.collection.objects.link(o)
        o.location = c + side * ((k % 2) - 0.5) * 0.7 + side * rnd.uniform(-0.08, 0.08) + (c2 - c).normalized() * rnd.uniform(-0.1, 0.1)
        o.rotation_euler = (0, 0, math.atan2(c2.y - c.y, c2.x - c.x) - math.pi / 2 + rnd.uniform(-0.4, 0.4))
        sc = rnd.uniform(0.9, 1.1); o.scale = (sc, sc, sc)
        o["em"] = rnd.uniform(0.15, 0.5)
        P.append((o, u))
    # 줄 맨 앞: 빈 자리 문 (빛 기둥)
    L.empty("a_head", loc=(0, 0.0, 1.3))
    # 배양 캡슐 (줄 옆, 앞에서부터 멀리)
    glass = L.principled("pod", (0.8, 0.9, 1.0), rough=0.05, transm=1.0, ior=1.3)
    ring = L.principled("podring", (0.6, 0.62, 0.66), metal=1.0, rough=0.25)
    pods = []
    kme = bpy.data.meshes.new("kid"); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=1.0)
    for v in bm.verts:
        v.co.x *= 0.12; v.co.y *= 0.08; v.co.z *= 0.2; v.co.y += 0.05 * (v.co.z / 0.2) ** 2
    bm.to_mesh(kme); bm.free()
    def cylmesh(name, r, h, z):
        me_ = bpy.data.meshes.new(name); bm_ = bmesh.new()
        rr = bmesh.ops.create_cone(bm_, cap_ends=True, segments=32, radius1=r, radius2=r, depth=h); bmesh.ops.translate(bm_, verts=rr["verts"], vec=(0, 0, z))
        bm_.to_mesh(me_); bm_.free()
        for p_ in me_.polygons: p_.use_smooth = True
        return me_
    gme = cylmesh("pg", 0.32, 1.5, 0.85); gme.materials.append(glass)
    rme = cylmesh("pr", 0.36, 0.12, 0.06); rme.materials.append(ring)
    tme = cylmesh("pt", 0.36, 0.08, 1.64); tme.materials.append(ring)
    lme = cylmesh("pl", 0.29, 1.38, 0.85)
    for p in kme.polygons: p.use_smooth = True
    kbase = L.principled("kidb", (0.45, 0.06, 0.07), rough=0.3, coat=1.0, sss=0.5, sss_radius=(1, 0.2, 0.1))
    kme.materials.append(kbase); lme.materials.append(kbase)
    for k in range(50):
        u = 0.004 + k * 0.0017
        c = path(u); c2 = path(min(1, u + 0.0005))
        side = (c2 - c).normalized().cross(Vector((0, 0, 1)))
        for sgn in (-1, 1):
            loc = c + side * sgn * 2.4
            km = L.principled(f"kid{k}{sgn}", (0.45, 0.06, 0.07), rough=0.3, coat=1.0, sss=0.5, sss_radius=(1, 0.2, 0.1), emit=(1.0, 0.25, 0.35), estr=0.0)
            lq = L.glow(f"liq{k}{sgn}", (1.0, 0.35, 0.5), 0.0)
            for me_, mat in ((gme, None), (rme, None), (tme, None), (kme, km), (lme, lq)):
                o = bpy.data.objects.new("pod", me_); bpy.context.collection.objects.link(o); o.location = loc
                if me_ is kme: o.location = loc + Vector((0, 0, 0.85))
                if mat is not None:
                    o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = mat
                if me_ is gme: pg = o
            pods.append((pg, km, lq, k / 50))
    L.empty("a_pod", loc=tuple(pods[2][0].location + Vector((0, 0, 0.9))))
    # 지평선 안개빛
    L.area("moon", (-20, 40, 40), (0, 60, 0), 40000, 20, (0.5, 0.6, 1.0)); bpy.data.objects["moon"].visible_camera = False; bpy.data.objects["moon"].visible_glossy = False
    cam = L.camera((1.6, -3.5, 1.4), (0, 8, 1.0), lens=32, fstop=4.0, focus=6)
    N = s["frames"]

    def update(f):
        for pg, km, lq, u in pods:
            on = sm((f - 205 - u * 90) / 15)
            km.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 3.0 * on
            lq.node_tree.nodes["Emission"].inputs[1].default_value = 0.35 * on
        t = f / (N - 1)
        rise = sm(f / 200.0)
        p = Vector((1.6 + 6 * rise, -3.5 - 10 * rise, 1.4 + 38 * rise))
        tgt = Vector((0, 6 + 34 * rise, 1.0 - 0.5 * rise))
        if f > 200:
            k = sm((f - 200) / 119)
            p = p + Vector((-4 * k, 6 * k, -8 * k)); tgt = tgt + Vector((0, 10 * k, 0))
        L.aim(cam, p, tgt); cam.data.dof.focus_distance = (p - tgt).length
    return update
