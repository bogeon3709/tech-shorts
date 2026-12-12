"""거울 속 빛길: 어두운 진공 속 커다란 거울 6장(무지갯빛 다층 코팅, 금속 테두리)이 엇갈려 떠 있고, 보랏빛 극자외선 빔이
거울과 거울 사이를 튕기며 나아감(빔 머리가 밝게 빛나며 전진). 끝에서 회로 무늬가 있는 마스크를 거쳐 아래 웨이퍼로 내려감.
카메라는 빔 머리를 따라감. 0~299."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import bpy
from mathutils import Vector
from film import lib3d as L

ANCHORS = ["a_m1", "a_mask", "a_wafer", "a_head"]
PTS = [(-6, -2, 6), (-2, 2, 5), (2, -2, 6.5), (5, 2, 4.5), (1.5, 0.5, 2.5), (-2, -1.5, 3.5), (1.2, 1.0, 0.8), (0, 0, -3)]


def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def mirror_mat(name, th):
    m = bpy.data.materials.new(name); m.use_nodes = True
    pb = m.node_tree.nodes["Principled BSDF"]
    pb.inputs["Base Color"].default_value = (0.8, 0.78, 0.76, 1); pb.inputs["Metallic"].default_value = 1.0
    pb.inputs["Roughness"].default_value = 0.04
    pb.inputs["Thin Film Thickness"].default_value = th; pb.inputs["Thin Film IOR"].default_value = 1.7
    return m


def build(s):
    L.reset(1080, 1920)
    _c = bpy.context.scene.cycles
    _c.max_bounces = 5; _c.glossy_bounces = 3; _c.diffuse_bounces = 2; _c.transmission_bounces = 2; _c.transparent_max_bounces = 4
    L.world("studio_small_09", strength=0.03, rot=1.8, bg=(0.002, 0.002, 0.005))
    try:
        bpy.context.scene.view_settings.look = "AgX - Punchy"
    except Exception:
        pass
    L.bloom(threshold=0.9, strength=0.8, size=0.6)
    frame = L.add_bump(L.principled("frame", (0.45, 0.47, 0.5), rough=0.3, metal=1.0), "noise", 20, 0.15, 0.003)
    pts = [Vector(p) for p in PTS]
    mirrors = []
    for k in range(1, 6):
        a, b, c = pts[k - 1], pts[k], pts[k + 1]
        n = ((a - b).normalized() + (c - b).normalized()).normalized()
        r = 1.3 + 0.3 * (k % 2)
        o = L.cyl(r, 0.25, loc=tuple(b - n * 0.13), verts=128, bevel=0.05, mat=mirror_mat(f"mir{k}", 380 + 60 * k), name=f"mirror{k}")
        o.rotation_mode = "QUATERNION"; o.rotation_quaternion = n.to_track_quat("Z", "Y")
        rim = L.cyl(r + 0.1, 0.18, loc=tuple(b - n * 0.13), verts=128, bevel=0.04, mat=frame, name=f"rim{k}")
        back = L.cyl(r - 0.05, 0.02, loc=tuple(b - n * 0.27), verts=128, mat=mirror_mat(f"mb{k}", 300 + 70 * k), name=f"mback{k}")
        back.rotation_mode = "QUATERNION"; back.rotation_quaternion = n.to_track_quat("Z", "Y")
        rim.rotation_mode = "QUATERNION"; rim.rotation_quaternion = o.rotation_quaternion
        # 거울 뒤 받침대
        mirrors.append(o)
    # 마스크 (회로 무늬 판) — 6번 점 근처, 위쪽에 가로로
    mk = bpy.data.materials.new("mask"); mk.use_nodes = True
    nt = mk.node_tree; pb = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick"); br.inputs["Scale"].default_value = 9.0
    br.inputs["Color1"].default_value = (0.8, 0.8, 0.82, 1); br.inputs["Color2"].default_value = (0.06, 0.06, 0.08, 1)
    br.inputs["Mortar"].default_value = (0.9, 0.85, 0.6, 1); br.inputs["Mortar Size"].default_value = 0.04
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"]); nt.links.new(br.outputs["Color"], pb.inputs["Base Color"])
    pb.inputs["Metallic"].default_value = 0.9; pb.inputs["Roughness"].default_value = 0.15
    a, b, c = pts[5], pts[6], pts[7]
    n = ((a - b).normalized() + (c - b).normalized()).normalized()
    mko = L.box(2.6, 2.6, 0.1, loc=tuple(b - n * 0.06), bevel=0.02, mat=mk, name="mask")
    mko.rotation_mode = "QUATERNION"; mko.rotation_quaternion = n.to_track_quat("Z", "Y")
    mkf = L.box(3.0, 3.0, 0.08, loc=tuple(b - n * 0.16), bevel=0.02, mat=frame, name="maskframe")
    mkf.rotation_mode = "QUATERNION"; mkf.rotation_quaternion = mko.rotation_quaternion
    # 웨이퍼 (무지갯빛 칩 격자) — 아래
    wf = bpy.data.materials.new("wafer"); wf.use_nodes = True
    nt = wf.node_tree; pb = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick"); br.inputs["Scale"].default_value = 2.2; br.offset = 0.0
    br.inputs["Brick Width"].default_value = 0.5; br.inputs["Row Height"].default_value = 0.5
    br.inputs["Color1"].default_value = (0.25, 0.22, 0.35, 1); br.inputs["Color2"].default_value = (0.2, 0.28, 0.32, 1)
    br.inputs["Mortar"].default_value = (0.7, 0.72, 0.75, 1); br.inputs["Mortar Size"].default_value = 0.008
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"]); nt.links.new(br.outputs["Color"], pb.inputs["Base Color"])
    pb.inputs["Metallic"].default_value = 0.9; pb.inputs["Roughness"].default_value = 0.08
    pb.inputs["Thin Film Thickness"].default_value = 600; pb.inputs["Thin Film IOR"].default_value = 1.5
    L.cyl(3.0, 0.06, loc=(0, 0, -3.0), verts=128, mat=wf, name="wafer")
    L.box(7.5, 7.5, 0.4, loc=(0, 0, -3.25), bevel=0.05, mat=frame, name="stage")
    # 빔: 점들을 잇는 관, 끝이 점점 늘어남
    beam_m = L.glow("beam", (0.7, 0.45, 1.0), 40.0)
    glow_m = L.glow("beamg", (0.55, 0.3, 1.0), 3.0)
    beam = L.curve_tube([tuple(p) for p in pts], radius=0.035, name="beam", mat=beam_m)
    halo = L.curve_tube([tuple(p) for p in pts], radius=0.09, name="halo", mat=glow_m)
    for c in (beam, halo):
        for bp in c.data.splines[0].bezier_points:
            bp.handle_left_type = bp.handle_right_type = "VECTOR"
    head_m = L.glow("head", (0.85, 0.7, 1.0), 60.0)
    head = L.sphere(0.18, mat=head_m, name="head", seg=24)
    hl = bpy.data.lights.new("hl", "POINT"); hl.color = (0.65, 0.45, 1.0); hl.energy = 400; hl.shadow_soft_size = 0.2
    hlo = bpy.data.objects.new("hl", hl); bpy.context.collection.objects.link(hlo)
    # 웨이퍼에 닿는 빛 띠
    slit_m = L.glow("slit", (0.7, 0.45, 1.0), 0.0)
    slit = L.box(5.0, 0.18, 0.02, loc=(0, 0, -2.95), mat=slit_m, name="slit")
    L.empty("a_m1", loc=tuple(pts[1])); L.empty("a_mask", loc=(0, 0, 0.6)); L.empty("a_wafer", loc=(0, 0, -3.0))
    ah = L.empty("a_head")
    L.area("key", (4, -8, 9), (0, 0, 2), 300, 6, (0.6, 0.7, 1.0))
    L.area("rim", (-8, 6, 3), (0, 0, 2), 200, 5, (1.0, 0.6, 0.4))
    bpy.data.objects["key"].visible_camera = False; bpy.data.objects["rim"].visible_camera = False
    cam = L.camera((-9, -9, 8), (0, 0, 3), lens=26, fstop=5.6, focus=6)
    # 길이 누적
    seg = [(pts[i + 1] - pts[i]).length for i in range(len(pts) - 1)]
    tot = sum(seg)
    N = s["frames"]

    def at(t):
        d = t * tot
        for i, l in enumerate(seg):
            if d <= l:
                return pts[i].lerp(pts[i + 1], d / l)
            d -= l
        return pts[-1]

    def update(f):
        t = sm(min(1.0, f / 340.0))
        beam.data.bevel_factor_end = max(0.001, t); halo.data.bevel_factor_end = max(0.001, t)
        hp = at(t)
        head.location = hp; hlo.location = hp; ah.location = hp
        landed = f >= 336
        slit_m.node_tree.nodes["Emission"].inputs[1].default_value = 20.0 if landed else 0.0
        slit.location.y = -2.2 + 4.4 * ((f - 336) / 84.0) if landed else -2.2
        # 카메라: 빔 머리를 비스듬히 뒤따라감
        u = f / (N - 1); e = sm(u)
        back = at(max(0.0, t - 0.1))
        side = Vector((-1.6, -2.6, 1.4)) * (1.0 + 0.6 * math.sin(u * 3.1))
        p = back + side
        if f > 290:
            k2 = sm((f - 290) / 110)
            p = p.lerp(Vector((-4.5, -6.0, 2.5)), k2)
        tgt = at(min(1.0, t + 0.05)).lerp(Vector((0, 0, -2.6)), sm((f - 310) / 100))
        L.aim(cam, p, tgt); cam.data.dof.focus_distance = (p - tgt).length
    return update
