"""블렌더 3D 장면 (bpy). 장면마다 build(v, N, marks) → (update(frame), anchors 이름 목록).

화면은 1080x1920 세로. 위쪽 자막(~300px), 왼쪽 아래 진행자(1350~) 자리를 비워 두고
물체는 화면 가운데 위쪽(세로 40~65%)에 오게 카메라를 잡는다.
"""
import math
import os
import random
from pathlib import Path

import bpy
from mathutils import Euler, Vector

HDRI_DIR = Path(__file__).resolve().parents[2] / "assets" / "hdri"

# ---------------------------------------------------------------- 공통 도구
COL = {
    "teal": (0.05, 0.85, 0.75), "orange": (1.0, 0.45, 0.08), "purple": (0.55, 0.25, 1.0),
    "yellow": (1.0, 0.8, 0.1), "green": (0.15, 1.0, 0.35), "red": (1.0, 0.12, 0.15),
    "blue": (0.1, 0.45, 1.0), "white": (1, 1, 1), "gold": (1.0, 0.62, 0.18), "pink": (1.0, 0.25, 0.6),
}


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def ease_out(x):
    x = min(1.0, max(0.0, x))
    return 1 - (1 - x) ** 3


def seg(f, a, b):
    """프레임 f 가 a→b 사이 어디쯤인지 0~1 (부드럽게)."""
    return ease((f - a) / max(1, b - a))


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    bg.inputs[0].default_value = (0.004, 0.005, 0.012, 1)
    bg.inputs[1].default_value = 1.0
    # 실사 조명: 스튜디오 HDRI 로 물체를 비추고, 카메라에 보이는 배경은 어둡게 유지
    hdri = HDRI_DIR / f"{os.environ.get('B3D_HDRI', 'studio_small_09')}.hdr"
    if hdri.exists():
        env = nt.nodes.new("ShaderNodeTexEnvironment")
        env.image = bpy.data.images.load(str(hdri))
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Rotation"].default_value = (0, 0, float(os.environ.get("B3D_HDRI_ROT", "0.6")))
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nt.links.new(tc.outputs["Generated"], mp.inputs[0])
        nt.links.new(mp.outputs[0], env.inputs[0])
        lb = nt.nodes.new("ShaderNodeBackground")
        lb.inputs[1].default_value = float(os.environ.get("B3D_HDRI_STRENGTH", "0.5"))
        nt.links.new(env.outputs[0], lb.inputs[0])
        lp = nt.nodes.new("ShaderNodeLightPath")
        mx = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0])
        nt.links.new(lb.outputs[0], mx.inputs[1])
        nt.links.new(bg.outputs[0], mx.inputs[2])
        out = nt.nodes["World Output"]
        nt.links.new(mx.outputs[0], out.inputs[0])
    try:
        sc.view_settings.view_transform = "Standard"
        sc.view_settings.look = "Medium High Contrast"
    except Exception:
        pass
    return sc


def material(name, color=(0.8, 0.8, 0.8), metal=0.0, rough=0.4, emit=None, estr=0.0,
             transm=0.0, coat=0.0, ior=1.45, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    b.inputs["IOR"].default_value = ior
    if transm:
        b.inputs["Transmission Weight"].default_value = transm
    if coat:
        b.inputs["Coat Weight"].default_value = coat
    if emit is not None:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = estr
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
    return m


def emission(name, color, strength=4.0, light=False):
    """빛나는 재질. light=False 면 주변을 비추는 계산을 빼서 렌더가 훨씬 빠름 (작은 LED·아이콘·점)."""
    m = bpy.data.materials.new(name)
    if not light:
        try:
            m.cycles.emission_sampling = "NONE"
        except Exception:
            pass
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs[0].default_value = (*color, 1)
    e.inputs[1].default_value = strength
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(e.outputs[0], o.inputs[0])
    return m


def set_strength(m, s):
    for n in m.node_tree.nodes:
        if n.type == "EMISSION":
            n.inputs[1].default_value = s
        elif n.type == "BSDF_PRINCIPLED":
            n.inputs["Emission Strength"].default_value = s


def _finish(ob, mat=None, parent=None):
    if mat is not None:
        ob.data.materials.append(mat)
    if parent is not None:
        ob.parent = parent
    return ob


def rbox(sx, sy, sz, bevel=0.0, loc=(0, 0, 0), mat=None, parent=None, seg_n=6, name="box"):
    """둥근 모서리 상자. sx,sy,sz = 실제 크기."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    ob = bpy.context.object
    ob.name = name
    ob.scale = (sx, sy, sz)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel > 0:
        md = ob.modifiers.new("bevel", "BEVEL")
        md.width = bevel
        md.segments = seg_n
        md.limit_method = "NONE"
    bpy.ops.object.shade_smooth()
    return _finish(ob, mat, parent)


def cyl(r, depth, loc=(0, 0, 0), mat=None, parent=None, rot=(0, 0, 0), verts=48, bevel=0.0, name="cyl"):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, location=loc, rotation=rot, vertices=verts)
    ob = bpy.context.object
    ob.name = name
    if bevel > 0:
        md = ob.modifiers.new("bevel", "BEVEL")
        md.width = bevel
        md.segments = 4
        md.limit_method = "ANGLE"
    bpy.ops.object.shade_smooth()
    return _finish(ob, mat, parent)


def sphere(r, loc=(0, 0, 0), mat=None, parent=None, scale=(1, 1, 1), name="sph", seg_n=48):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=seg_n, ring_count=seg_n // 2)
    ob = bpy.context.object
    ob.name = name
    ob.scale = scale
    bpy.ops.object.shade_smooth()
    return _finish(ob, mat, parent)


def torus(R, r, loc=(0, 0, 0), mat=None, parent=None, rot=(0, 0, 0), name="tor"):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=loc, rotation=rot,
                                     major_segments=96, minor_segments=16)
    ob = bpy.context.object
    ob.name = name
    bpy.ops.object.shade_smooth()
    return _finish(ob, mat, parent)


def empty(name, loc=(0, 0, 0), parent=None):
    ob = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    if parent is not None:
        ob.parent = parent
    return ob


def area_light(loc, energy, color=(1, 1, 1), size=2.0, target=(0, 0, 0)):
    bpy.ops.object.light_add(type="AREA", location=loc)
    L = bpy.context.object
    L.data.energy = energy
    L.data.color = color
    L.data.size = size
    d = Vector(target) - Vector(loc)
    L.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return L


def point_light(loc, energy, color=(1, 1, 1), radius=0.1):
    bpy.ops.object.light_add(type="POINT", location=loc)
    L = bpy.context.object
    L.data.energy = energy
    L.data.color = color
    L.data.shadow_soft_size = radius
    return L


def studio(key=900, rim1="teal", rim2="purple", rim=600):
    area_light((3, -4, 5), key, (1, 0.96, 0.92), 3.5)
    area_light((-5, 2, 2), rim, COL[rim1], 3)
    area_light((5, 3, 1.5), rim, COL[rim2], 3)


def camera(lens=50, dof=None, fstop=2.8):
    bpy.ops.object.camera_add()
    cam = bpy.context.object
    cam.data.lens = lens
    cam.data.sensor_width = 36
    cam.data.shift_y = -0.06  # 물체가 화면 위쪽(자막 아래)으로 오도록
    cam.data.clip_start = 0.01
    if dof is not None:
        cam.data.dof.use_dof = True
        cam.data.dof.aperture_fstop = fstop
        cam.data.dof.focus_object = dof
    bpy.context.scene.camera = cam
    return cam


def look(cam, pos, target=(0, 0, 0), roll=0.0):
    cam.location = Vector(pos)
    d = Vector(target) - Vector(pos)
    q = d.to_track_quat("-Z", "Y")
    cam.rotation_euler = q.to_euler()
    if roll:
        cam.rotation_euler.rotate_axis("Z", roll)


def orbit(t, r, h, a0, a1, target=(0, 0, 0)):
    a = math.radians(a0 + (a1 - a0) * t)
    return (target[0] + r * math.sin(a), target[1] - r * math.cos(a), target[2] + h)


def floor(z=-1.0, dark=0.003, rough=0.1):
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, z))
    ob = bpy.context.object
    fm = material("floor", (dark, dark, dark * 1.4), metal=0.0, rough=rough)
    nt = fm.node_tree
    nt.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.12
    # 가운데서 멀어질수록 검게 → 바닥 끝 경계선이 안 보이게
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ln = nt.nodes.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"
    nt.links.new(tc.outputs["Object"], ln.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 1.2
    mr.inputs["From Max"].default_value = 4.0
    nt.links.new(ln.outputs["Value"], mr.inputs["Value"])
    blk = nt.nodes.new("ShaderNodeEmission"); blk.inputs[0].default_value = (0.004, 0.005, 0.012, 1); blk.inputs[1].default_value = 1.0
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(mr.outputs["Result"], mx.inputs[0])
    nt.links.new(nt.nodes["Principled BSDF"].outputs[0], mx.inputs[1])
    nt.links.new(blk.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], nt.nodes["Material Output"].inputs[0])
    ob.data.materials.append(fm)
    return ob


def mark_f(marks, i, N, fps=30):
    """i번째 대사가 시작하는 프레임 (없으면 비례 위치)."""
    if marks and i < len(marks):
        return int(marks[i] * fps)
    return int(N * min(1.0, i / max(1, len(marks or [1]) - 1 or 1)))


# ---------------------------------------------------------------- 기기 모형
SCREEN_IMG = None


def screen_mat(name="screen", hue=(0.05, 0.3, 1.0), hue2=(0.6, 0.15, 1.0), strength=0.55):
    """그라데이션 + 잔물결 무늬가 있는 빛나는 화면."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 2.2
    noise.inputs["Detail"].default_value = 3
    nt.links.new(tc.outputs["Generated"], noise.inputs[0])
    mix_in = nt.nodes.new("ShaderNodeMath")
    mix_in.operation = "MULTIPLY_ADD"
    nt.links.new(sep.outputs[1], mix_in.inputs[0])
    mix_in.inputs[1].default_value = 0.8
    nt.links.new(noise.outputs[0], mix_in.inputs[2])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.3
    ramp.color_ramp.elements[0].color = (*hue, 1)
    ramp.color_ramp.elements[1].position = 1.0
    ramp.color_ramp.elements[1].color = (*hue2, 1)
    nt.links.new(mix_in.outputs[0], ramp.inputs[0])
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs[1].default_value = strength
    nt.links.new(ramp.outputs[0], em.inputs[0])
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs[1].default_value = 0.05
    add = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(em.outputs[0], add.inputs[0])
    nt.links.new(gl.outputs[0], add.inputs[1])
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(add.outputs[0], o.inputs[0])
    return m


def mk_phone(parent=None, color=(0.03, 0.03, 0.04), screen=True, back=False):
    """세로 휴대폰 (가로 0.72 x 세로 1.5 x 두께 0.08), 원점 = 중심, 화면은 -Y 쪽을 봄."""
    root = empty("phone", parent=parent)
    frame = material("frame", (0.55, 0.56, 0.6), metal=1.0, rough=0.22)
    body = rbox(0.72, 0.08, 1.5, 0.1, mat=frame, parent=root, seg_n=10, name="body")
    glass = material("glass", (0.01, 0.01, 0.012), rough=0.03, coat=1.0)
    rbox(0.69, 0.01, 1.47, 0.095, loc=(0, -0.038, 0), mat=glass, parent=root, seg_n=10)
    if screen:
        rbox(0.655, 0.004, 1.43, 0.08, loc=(0, -0.0445, 0), mat=screen_mat(), parent=root, seg_n=8, name="screen")
        rbox(0.17, 0.006, 0.05, 0.025, loc=(0, -0.047, 0.64), mat=material("di", (0, 0, 0), rough=0.3), parent=root)
        # 앱 아이콘 (일반적인 색 네모, 로고 없음) + 아래 독
        rnd = random.Random(11)
        pal = [(0.95, 0.35, 0.3), (0.3, 0.75, 0.4), (0.25, 0.55, 0.95), (0.98, 0.75, 0.2), (0.7, 0.4, 0.95),
               (0.2, 0.8, 0.85), (0.95, 0.5, 0.7), (0.9, 0.9, 0.92)]
        icm = [emission(f"ic{k}", c, 0.55) for k, c in enumerate(pal)]
        for r in range(5):
            for c in range(4):
                rbox(0.115, 0.004, 0.115, 0.03, loc=(-0.225 + c * 0.15, -0.0475, 0.45 - r * 0.17), mat=icm[rnd.randrange(len(icm))], parent=root, seg_n=4)
        rbox(0.6, 0.004, 0.17, 0.05, loc=(0, -0.0472, -0.56), mat=material("dock", (0.6, 0.65, 0.8), rough=0.4, alpha=0.5), parent=root, seg_n=4)
        for c in range(4):
            rbox(0.115, 0.004, 0.115, 0.03, loc=(-0.225 + c * 0.15, -0.0485, -0.56), mat=icm[(c * 3) % len(icm)], parent=root, seg_n=4)
    # 뒷면 카메라
    back_m = material("back", color, rough=0.35, coat=0.5)
    rbox(0.69, 0.01, 1.47, 0.095, loc=(0, 0.038, 0), mat=back_m, parent=root, seg_n=10)
    bump = rbox(0.3, 0.02, 0.3, 0.06, loc=(-0.17, 0.05, 0.5), mat=back_m, parent=root)
    lens_m = material("lens", (0.0, 0.0, 0.0), rough=0.02, coat=1.0)
    ring = material("ring", (0.6, 0.6, 0.65), metal=1, rough=0.2)
    for (dx, dz) in ((-0.07, 0.07), (-0.07, -0.07), (0.07, 0.0)):
        cyl(0.052, 0.03, loc=(-0.17 + dx, 0.065, 0.5 + dz), rot=(math.pi / 2, 0, 0), mat=ring, parent=root)
        cyl(0.04, 0.034, loc=(-0.17 + dx, 0.066, 0.5 + dz), rot=(math.pi / 2, 0, 0), mat=lens_m, parent=root)
    return root


def mk_earbuds(parent=None):
    root = empty("earbuds", parent=parent)
    w = material("white", (0.9, 0.9, 0.92), rough=0.18, coat=0.7)
    grill = material("grill", (0.05, 0.05, 0.06), rough=0.6)
    for side in (-1, 1):
        b = empty("bud", loc=(side * 0.28, 0, 0), parent=root)
        b.rotation_euler = (0, side * 0.25, 0)
        sphere(0.16, loc=(0, 0, 0.18), mat=w, parent=b, scale=(1, 0.9, 1))
        cyl(0.055, 0.5, loc=(0, 0, -0.1), mat=w, parent=b, bevel=0.03)
        sphere(0.07, loc=(0, -0.11, 0.22), mat=grill, parent=b, scale=(1, 0.5, 1))
        # 실리콘 이어팁 (귀에 들어가는 쪽)
        tip = material("tip", (0.72, 0.74, 0.78), rough=0.55, transm=0.3)
        sphere(0.085, loc=(side * -0.09, -0.06, 0.25), mat=tip, parent=b, scale=(1, 0.8, 0.8))
        # 마이크 구멍 (줄기 끝) + 압력 센서 띠
        cyl(0.03, 0.02, loc=(0, 0, -0.355), mat=grill, parent=b)
        rbox(0.02, 0.004, 0.12, 0.002, loc=(0, -0.056, 0.0), mat=material("sens", (0.55, 0.56, 0.6), metal=1, rough=0.4), parent=b)
    return root


def mk_card(parent=None, coil=None):
    root = empty("card", parent=parent)
    rbox(1.4, 0.02, 0.88, 0.06, mat=material("cardm", (0.08, 0.15, 0.5), rough=0.3, coat=0.8), parent=root, name="cardbody")
    rbox(0.2, 0.025, 0.16, 0.02, loc=(-0.42, -0.002, 0.08), mat=material("chipg", (1, 0.7, 0.3), metal=1, rough=0.25), parent=root)
    if coil is not None:
        for k in range(4):
            s = 1 - k * 0.06
            t = rbox(1.28 * s, 0.004, 0.76 * s, 0.0, loc=(0, -0.016, 0), mat=coil, parent=root)
            t.modifiers.new("wf", "WIREFRAME").thickness = 0.012
    return root


def mk_chip(parent=None, size=1.0, label_glow=None):
    root = empty("chip", parent=parent)
    rbox(size, size, 0.08 * size, 0.02, mat=material("sub", (0.02, 0.15, 0.06), rough=0.5), parent=root)
    rbox(size * 0.72, size * 0.72, 0.06 * size, 0.01, loc=(0, 0, 0.06 * size),
         mat=material("lid", (0.7, 0.72, 0.75), metal=1, rough=0.28), parent=root, name="lid")
    pin = material("pin", (1, 0.72, 0.3), metal=1, rough=0.25)
    n = 9
    for i in range(n):
        p = -size * 0.42 + i * size * 0.84 / (n - 1)
        for (x, y, sx, sy) in ((p, -size * 0.53, 0.04, 0.08), (p, size * 0.53, 0.04, 0.08),
                               (-size * 0.53, p, 0.08, 0.04), (size * 0.53, p, 0.08, 0.04)):
            rbox(sx * size, sy * size, 0.02 * size, 0, loc=(x, y, -0.01), mat=pin, parent=root)
    return root


def mk_watch(parent=None):
    root = empty("watch", parent=parent)
    rbox(0.46, 0.12, 0.54, 0.12, mat=material("wb", (0.1, 0.1, 0.11), metal=1, rough=0.25), parent=root, seg_n=10)
    rbox(0.4, 0.01, 0.48, 0.1, loc=(0, -0.062, 0), mat=screen_mat("ws", (0.0, 0.7, 0.5), (0.1, 0.3, 1)), parent=root, seg_n=10)
    band = material("band", (0.12, 0.12, 0.14), rough=0.7)
    rbox(0.34, 0.06, 0.7, 0.05, loc=(0, 0.04, 0.6), mat=band, parent=root)
    rbox(0.34, 0.06, 0.7, 0.05, loc=(0, 0.04, -0.6), mat=band, parent=root)
    cyl(0.04, 0.06, loc=(0.25, 0, 0.12), rot=(0, math.pi / 2, 0), mat=material("crown", (0.8, 0.8, 0.85), metal=1, rough=0.2), parent=root)
    return root


def mk_laptop(parent=None):
    root = empty("laptop", parent=parent)
    al = material("al", (0.5, 0.52, 0.56), metal=1, rough=0.3)
    rbox(1.6, 1.1, 0.05, 0.03, loc=(0, 0, -0.5), mat=al, parent=root)
    lid = empty("lid", loc=(0, 0.55, -0.48), parent=root)
    lid.rotation_euler = (math.radians(-12), 0, 0)
    rbox(1.6, 0.04, 1.05, 0.03, loc=(0, 0, 0.53), mat=al, parent=lid)
    rbox(1.48, 0.01, 0.94, 0.02, loc=(0, -0.025, 0.53), mat=screen_mat("ls"), parent=lid)
    keys = material("keys", (0.04, 0.04, 0.05), rough=0.5)
    for r in range(5):
        for c in range(13):
            rbox(0.09, 0.09, 0.02, 0.01, loc=(-0.6 + c * 0.1, 0.42 - r * 0.1 - 0.05, -0.47), mat=keys, parent=root)
    return root


def mk_router(parent=None):
    root = empty("router", parent=parent)
    rbox(1.2, 0.7, 0.18, 0.06, loc=(0, 0, -0.3), mat=material("rb", (0.92, 0.92, 0.94), rough=0.25, coat=0.6), parent=root)
    led = emission("led", COL["teal"], 8)
    for i in range(5):
        cyl(0.012, 0.01, loc=(-0.3 + i * 0.15, -0.352, -0.28), rot=(math.pi / 2, 0, 0), mat=led, parent=root)
    ant = material("ant", (0.1, 0.1, 0.11), rough=0.4)
    for x in (-0.45, -0.15, 0.15, 0.45):
        a = cyl(0.03, 0.8, loc=(x, 0.3, 0.2), mat=ant, parent=root, bevel=0.02)
        a.rotation_euler = (math.radians(-8), math.radians(x * 12), 0)
    return root


def mk_tower(parent=None):
    root = empty("tower", parent=parent)
    st = material("steel", (0.6, 0.62, 0.66), metal=1, rough=0.35)
    cyl(0.06, 2.4, loc=(0, 0, 0), mat=st, parent=root)
    for a in range(3):
        ang = a * 2 * math.pi / 3
        p = rbox(0.18, 0.06, 0.5, 0.02, loc=(0.16 * math.cos(ang), 0.16 * math.sin(ang), 0.95), mat=material("pan", (0.9, 0.9, 0.92), rough=0.3), parent=root)
        p.rotation_euler = (0, 0, ang + math.pi / 2)
    return root


def mk_battery(parent=None):
    root = empty("battery", parent=parent)
    rbox(0.6, 0.06, 1.1, 0.03, mat=material("bat", (0.05, 0.05, 0.06), rough=0.4), parent=root)
    rbox(0.5, 0.065, 0.3, 0.01, loc=(0, -0.001, 0.2), mat=material("batl", (0.95, 0.6, 0.1), rough=0.4), parent=root)
    return root


def mk_lens(parent=None):
    root = empty("lens", parent=parent)
    ring = material("lr", (0.12, 0.12, 0.13), metal=1, rough=0.3)
    gl = material("lg", (0.9, 0.95, 1.0), rough=0.0, transm=1.0, ior=1.6)
    for i in range(6):
        cyl(0.42 - i * 0.03, 0.05, loc=(0, 0, -0.35 + i * 0.14), mat=gl, parent=root)
        torus(0.43 - i * 0.03, 0.02, loc=(0, 0, -0.35 + i * 0.14), mat=ring, parent=root)
    return root



def mk_gpu(parent=None, parts=False):
    """그래픽카드 (길이 2.6 x 높이 1.1 x 두께 0.5). parts=True 면 층별 empty 를 돌려줌."""
    root = empty("gpu", parent=parent)
    P = {k: empty(f"gp_{k}", parent=root) for k in ("shroud", "sink", "pcb", "back")}
    shroud_m = material("shroud", (0.05, 0.05, 0.06), metal=0.8, rough=0.35)
    accent = material("accent", (0.6, 0.62, 0.66), metal=1, rough=0.2)
    rbox(2.6, 0.12, 1.1, 0.06, loc=(0, -0.2, 0), mat=shroud_m, parent=P["shroud"], name="shroudbody")
    rbox(2.5, 0.02, 0.05, 0.01, loc=(0, -0.27, 0.5), mat=emission("rgb", COL["teal"], 6), parent=P["shroud"])
    fans = []
    blade_m = material("blade", (0.08, 0.08, 0.09), rough=0.4)
    for k, x in enumerate((-0.85, 0, 0.85)):
        f_ = empty(f"fan{k}", loc=(x, -0.29, 0), parent=P["shroud"])
        f_.rotation_euler = (math.pi / 2, 0, 0)
        torus(0.4, 0.025, mat=accent, parent=f_)
        cyl(0.11, 0.06, mat=material("hub", (0.12, 0.12, 0.13), metal=0.5, rough=0.3), parent=f_)
        spin = empty(f"spin{k}", parent=f_)
        for b in range(9):
            bl = rbox(0.3, 0.1, 0.012, 0.01, loc=(0.24, 0, 0), mat=blade_m, parent=spin)
            pivot = empty(f"bp{k}{b}", parent=spin)
            bl.parent = pivot
            pivot.rotation_euler = (0, 0, b * 2 * math.pi / 9)
            bl.rotation_euler = (math.radians(25), 0, 0)
        fans.append(spin)
    fin_m = material("fin", (0.75, 0.76, 0.8), metal=1, rough=0.25)
    for i in range(34):
        rbox(0.012, 0.22, 0.9, 0, loc=(-1.22 + i * 0.074, 0, 0), mat=fin_m, parent=P["sink"])
    pipe_m = material("pipe", (0.85, 0.5, 0.3), metal=1, rough=0.2)
    for z in (-0.25, 0, 0.25):
        c = cyl(0.03, 2.4, loc=(0, 0.02, z), rot=(0, math.pi / 2, 0), mat=pipe_m, parent=P["sink"], verts=16)
    rbox(2.5, 0.04, 1.0, 0.01, loc=(0, 0.2, 0), mat=material("pcbg", (0.02, 0.03, 0.025), rough=0.5), parent=P["pcb"])
    rbox(0.42, 0.06, 0.42, 0.01, loc=(0, 0.16, 0.05), mat=material("die", (0.25, 0.27, 0.35), metal=1, rough=0.15), parent=P["pcb"], name="gpudie")
    vr = material("vram", (0.03, 0.03, 0.035), rough=0.4)
    for a in range(8):
        ang = a * math.pi / 4
        rbox(0.16, 0.05, 0.11, 0.005, loc=(0.42 * math.cos(ang), 0.17, 0.05 + 0.36 * math.sin(ang)), mat=vr, parent=P["pcb"])
    gold = material("gold", (1, 0.7, 0.3), metal=1, rough=0.25)
    for i in range(30):
        rbox(0.025, 0.045, 0.08, 0, loc=(-0.6 + i * 0.03, 0.2, -0.54), mat=gold, parent=P["pcb"])
    rbox(2.55, 0.03, 1.05, 0.03, loc=(0, 0.25, 0), mat=material("bp", (0.15, 0.15, 0.17), metal=1, rough=0.35), parent=P["back"])
    root["fans"] = [f.name for f in fans]
    return (root, P, fans) if parts else root


OBJECTS_EXTRA = {"gpu": mk_gpu}

OBJECTS = {"phone": mk_phone, "earbuds": mk_earbuds, "card": mk_card, "chip": mk_chip, "watch": mk_watch,
           "laptop": mk_laptop, "router": mk_router, "tower": mk_tower, "battery": mk_battery, "lens": mk_lens, "gpu": mk_gpu}


# ---------------------------------------------------------------- 장면 1: 분해도 (층이 위아래로 벌어짐)
def oled_mat(name="oled", strength=3.0, scale=60.0):
    """빨강·초록·파랑 점이 줄지어 있는 화면 층."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale * 3, scale, 1)
    nt.links.new(tc.outputs["UV"], mp.inputs[0])
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(mp.outputs[0], sep.inputs[0])
    fx = nt.nodes.new("ShaderNodeMath"); fx.operation = "FRACT"
    nt.links.new(sep.outputs[0], fx.inputs[0])
    fy = nt.nodes.new("ShaderNodeMath"); fy.operation = "FRACT"
    nt.links.new(sep.outputs[1], fy.inputs[0])
    # 세로 막대 모양 점 (fy 0.15~0.85)
    gy = nt.nodes.new("ShaderNodeMath"); gy.operation = "PINGPONG"; gy.inputs[1].default_value = 0.5
    nt.links.new(fy.outputs[0], gy.inputs[0])
    gy2 = nt.nodes.new("ShaderNodeMath"); gy2.operation = "GREATER_THAN"; gy2.inputs[1].default_value = 0.12
    nt.links.new(gy.outputs[0], gy2.inputs[0])
    gx = nt.nodes.new("ShaderNodeMath"); gx.operation = "PINGPONG"; gx.inputs[1].default_value = 0.5
    nt.links.new(fx.outputs[0], gx.inputs[0])
    gx2 = nt.nodes.new("ShaderNodeMath"); gx2.operation = "GREATER_THAN"; gx2.inputs[1].default_value = 0.12
    nt.links.new(gx.outputs[0], gx2.inputs[0])
    mask = nt.nodes.new("ShaderNodeMath"); mask.operation = "MULTIPLY"
    nt.links.new(gy2.outputs[0], mask.inputs[0]); nt.links.new(gx2.outputs[0], mask.inputs[1])
    # 열 번호 → R,G,B
    flx = nt.nodes.new("ShaderNodeMath"); flx.operation = "FLOOR"
    nt.links.new(sep.outputs[0], flx.inputs[0])
    md = nt.nodes.new("ShaderNodeMath"); md.operation = "FLOORED_MODULO"; md.inputs[1].default_value = 3
    nt.links.new(flx.outputs[0], md.inputs[0])
    dv = nt.nodes.new("ShaderNodeMath"); dv.operation = "DIVIDE"; dv.inputs[1].default_value = 2.0
    nt.links.new(md.outputs[0], dv.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.interpolation = "CONSTANT"
    cr.elements[0].position = 0.0; cr.elements[0].color = (1, 0.05, 0.05, 1)
    cr.elements[1].position = 0.4; cr.elements[1].color = (0.05, 1, 0.15, 1)
    e3 = cr.elements.new(0.9); e3.color = (0.08, 0.2, 1, 1)
    nt.links.new(dv.outputs[0], ramp.inputs[0])
    mul = nt.nodes.new("ShaderNodeMixRGB"); mul.blend_type = "MULTIPLY"; mul.inputs[0].default_value = 1
    nt.links.new(ramp.outputs[0], mul.inputs[1]); nt.links.new(mask.outputs[0], mul.inputs[2])
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs[1].default_value = strength
    nt.links.new(mul.outputs[0], em.inputs[0])
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(em.outputs[0], o.inputs[0])
    return m


def grid_mat(name, color, strength=6.0, n=24.0):
    """빛나는 전선 격자 (투명 바탕)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for k in list(nt.nodes):
        nt.nodes.remove(k)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (n * 0.5, n, 1)
    nt.links.new(tc.outputs["UV"], mp.inputs[0])
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(mp.outputs[0], sep.inputs[0])
    outs = []
    for ax in (0, 1):
        fr = nt.nodes.new("ShaderNodeMath"); fr.operation = "FRACT"; nt.links.new(sep.outputs[ax], fr.inputs[0])
        pp = nt.nodes.new("ShaderNodeMath"); pp.operation = "PINGPONG"; pp.inputs[1].default_value = 0.5
        nt.links.new(fr.outputs[0], pp.inputs[0])
        lt = nt.nodes.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = 0.06
        nt.links.new(pp.outputs[0], lt.inputs[0]); outs.append(lt)
    mx = nt.nodes.new("ShaderNodeMath"); mx.operation = "MAXIMUM"
    nt.links.new(outs[0].outputs[0], mx.inputs[0]); nt.links.new(outs[1].outputs[0], mx.inputs[1])
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (*color, 1); em.inputs[1].default_value = strength
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(mx.outputs[0], mix.inputs[0]); nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2])
    o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(mix.outputs[0], o.inputs[0])
    return m


def layer_obj(kind, color, parent):
    """분해도의 한 층 (가로 0.72 x 세로 1.5 판, XY 평면에 누움)."""
    W_, H_ = 0.72, 1.5
    c = COL.get(color, COL["teal"]) if isinstance(color, str) else (color or (0.08, 0.08, 0.1))
    if kind == "glass":
        return rbox(W_, H_, 0.025, 0.08, mat=material("lg", (0.75, 0.9, 1.0), rough=0.05, alpha=0.35, coat=1.0), parent=parent, seg_n=4)
    if kind in ("touch", "grid"):
        bpy.ops.mesh.primitive_plane_add(size=1)
        ob = bpy.context.object
        ob.scale = (W_ * 0.96, H_ * 0.96, 1)
        bpy.ops.object.transform_apply(scale=True)
        return _finish(ob, grid_mat("grid", COL.get(color, COL["gold"]) if color else COL["gold"]), parent)
    if kind in ("oled", "screen", "lcd"):
        bpy.ops.mesh.primitive_plane_add(size=1)
        ob = bpy.context.object
        ob.scale = (W_ * 0.96, H_ * 0.96, 1)
        bpy.ops.object.transform_apply(scale=True)
        return _finish(ob, oled_mat(), parent)
    if kind == "frame":
        ob = rbox(W_, H_, 0.06, 0.1, mat=material("fr", (0.6, 0.6, 0.65), metal=1, rough=0.22), parent=parent, seg_n=8)
        ins = rbox(W_ - 0.06, H_ - 0.06, 0.08, 0.07, mat=material("in", (0.02, 0.02, 0.02)), parent=parent)
        ins.location.z = 0.005
        return ob
    if kind == "battery":
        root = empty("batL", parent=parent)
        rbox(0.6, 0.9, 0.05, 0.03, loc=(0, -0.2, 0), mat=material("bat", (0.05, 0.05, 0.06), rough=0.4), parent=root)
        rbox(0.5, 0.25, 0.052, 0.01, loc=(0, -0.05, 0), mat=material("batl", (0.95, 0.55, 0.1), rough=0.45), parent=root)
        return root
    if kind == "board":
        root = empty("boardL", parent=parent)
        rbox(0.6, 0.5, 0.02, 0.02, loc=(0, 0.45, 0), mat=material("pcb", (0.02, 0.12, 0.05), rough=0.45), parent=root)
        lid = material("lid", (0.7, 0.72, 0.75), metal=1, rough=0.28)
        for (x, y, s) in ((-0.12, 0.47, 0.18), (0.14, 0.52, 0.12), (0.14, 0.36, 0.08), (-0.18, 0.3, 0.07)):
            rbox(s, s, 0.03, 0.005, loc=(x, y, 0.02), mat=lid, parent=root)
        tr = emission("trace", COL.get(color, COL["teal"]) if color else COL["teal"], 3)
        for i in range(10):
            rbox(0.5, 0.004, 0.002, 0, loc=(0, 0.25 + i * 0.045, 0.011), mat=tr, parent=root)
        return root
    if kind == "camera":
        root = empty("camL", parent=parent)
        ring = material("ring", (0.6, 0.6, 0.65), metal=1, rough=0.2)
        lens_m = material("lens", (0.0, 0.0, 0.0), rough=0.02, coat=1.0)
        for (dx, dy) in ((-0.07, 0.07), (-0.07, -0.07), (0.07, 0.0)):
            cyl(0.06, 0.08, loc=(-0.17 + dx, 0.5 + dy, 0), mat=ring, parent=root)
            cyl(0.045, 0.085, loc=(-0.17 + dx, 0.5 + dy, 0), mat=lens_m, parent=root)
        return root
    if kind == "coil":
        root = empty("coilL", parent=parent)
        cm = material("coil", (1, 0.55, 0.25), metal=1, rough=0.25, emit=(1, 0.4, 0.1), estr=0.6)
        for k in range(6):
            torus(0.26 - k * 0.03, 0.008, loc=(0, -0.05, 0), mat=cm, parent=root)
        return root
    # back (뒷판)
    return rbox(W_, H_, 0.03, 0.09, mat=material("bk", c, rough=0.35, coat=0.6), parent=parent, seg_n=8)


def cone(r1, r2, depth, loc=(0, 0, 0), mat=None, parent=None, verts=48, name="cone"):
    bpy.ops.mesh.primitive_cone_add(radius1=r1, radius2=r2, depth=depth, vertices=verts, location=loc)
    ob = bpy.context.object
    ob.name = name
    bpy.ops.object.shade_smooth()
    return _finish(ob, mat, parent)


def round_layer(kind, color, parent):
    """둥근 기기(이어폰·렌즈)의 한 층: 지름 약 0.84 원판 크기, XY 평면에 누움, 위쪽(+Z)이 귀·바깥 쪽."""
    R = 0.42
    c = COL.get(color, COL["teal"]) if isinstance(color, str) else None
    root = empty(f"rl_{kind}", parent=parent)
    if kind in ("tip", "glass"):  # 실리콘 이어팁: 반투명 돔 + 구멍
        sil = material("sil", (0.78, 0.8, 0.84), rough=0.55, transm=0.35, alpha=0.9)
        sphere(R * 0.95, loc=(0, 0, -0.05), mat=sil, parent=root, scale=(1, 1, 0.55))
        cyl(R * 0.32, 0.3, loc=(0, 0, 0.0), mat=material("hole", (0.02, 0.02, 0.02), rough=0.6), parent=root)
        torus(R * 0.34, 0.03, loc=(0, 0, 0.16), mat=material("mesh", (0.15, 0.15, 0.16), metal=1, rough=0.4), parent=root)
    elif kind in ("driver", "speaker"):  # 스피커 드라이버: 금속 테 + 진동판(원뿔) + 가운데 돔 + 아래 자석
        ring = material("drv_ring", (0.62, 0.63, 0.67), metal=1, rough=0.25)
        torus(R * 0.92, 0.035, loc=(0, 0, 0.04), mat=ring, parent=root)
        cone(R * 0.9, R * 0.3, 0.1, loc=(0, 0, 0.0), mat=material("diaph", c or (0.85, 0.85, 0.9), rough=0.3, coat=0.8), parent=root)
        sphere(R * 0.3, loc=(0, 0, 0.04), mat=material("dome", (0.9, 0.75, 0.45), metal=1, rough=0.2), parent=root, scale=(1, 1, 0.45))
        cyl(R * 0.48, 0.12, loc=(0, 0, -0.1), mat=material("magnet", (0.25, 0.26, 0.3), metal=1, rough=0.35), parent=root)
        torus(R * 0.36, 0.012, loc=(0, 0, -0.04), mat=emission("vcoil", (1, 0.55, 0.2), 3), parent=root)  # 코일
    elif kind == "mic":  # 마이크 판: 작은 마이크 2개 + 철망
        rbox(R * 1.5, R * 0.9, 0.025, 0.04, mat=material("micpcb", (0.03, 0.12, 0.06), rough=0.45), parent=root)
        can = material("can", (0.75, 0.76, 0.8), metal=1, rough=0.25)
        for x in (-0.16, 0.16):
            cyl(0.075, 0.07, loc=(x, 0, 0.045), mat=can, parent=root)
            cyl(0.035, 0.075, loc=(x, 0, 0.05), mat=emission("mich", c or COL["teal"], 4), parent=root)
    elif kind in ("battery", "coin"):  # 동전 모양 배터리
        cyl(R * 0.72, 0.13, mat=material("coin", (0.78, 0.79, 0.82), metal=1, rough=0.2), parent=root, bevel=0.015)
        cyl(R * 0.6, 0.135, mat=material("coin2", (0.6, 0.61, 0.64), metal=1, rough=0.32), parent=root)
        rbox(0.12, 0.025, 0.01, 0, loc=(0, 0, 0.07), mat=emission("plus", (1, 0.6, 0.15), 3), parent=root)
        rbox(0.025, 0.12, 0.01, 0, loc=(0, 0, 0.07), mat=emission("plus2", (1, 0.6, 0.15), 3), parent=root)
    elif kind in ("board", "chip"):  # 둥근 기판 + 칩
        cyl(R * 0.85, 0.025, mat=material("rpcb", (0.02, 0.12, 0.05), rough=0.45), parent=root)
        lid = material("rlid", (0.7, 0.72, 0.75), metal=1, rough=0.28)
        rbox(0.2, 0.2, 0.04, 0.008, loc=(-0.04, 0.03, 0.025), mat=material("rchip", (0.05, 0.05, 0.06), rough=0.3), parent=root)
        for (x, y, sz) in ((0.17, 0.08, 0.07), (0.14, -0.14, 0.09), (-0.18, -0.15, 0.06)):
            rbox(sz, sz, 0.03, 0.005, loc=(x, y, 0.02), mat=lid, parent=root)
        tr = emission("rtrace", c or COL["teal"], 3)
        for k in range(7):
            ang = k * 2 * math.pi / 7
            t_ = rbox(0.18, 0.006, 0.003, 0, loc=(0.2 * math.cos(ang), 0.2 * math.sin(ang), 0.014), mat=tr, parent=root)
            t_.rotation_euler.z = ang
    elif kind in ("touch", "grid", "oled"):  # 터치 센서 링
        torus(R * 0.7, 0.02, mat=emission("tring", c or COL["gold"], 4), parent=root)
        cyl(R * 0.68, 0.01, mat=material("tbase", (0.05, 0.05, 0.06), rough=0.5), parent=root)
    elif kind == "coil":
        cm = material("coil", (1, 0.55, 0.25), metal=1, rough=0.25, emit=(1, 0.4, 0.1), estr=0.6)
        for k in range(6):
            torus(R * 0.85 - k * 0.04, 0.01, mat=cm, parent=root)
    elif kind == "camera":  # 렌즈 한 장
        cyl(R * 0.8, 0.06, mat=material("rlg", (0.9, 0.95, 1.0), rough=0.0, transm=1.0, ior=1.6), parent=root)
        torus(R * 0.82, 0.025, mat=material("rlr", (0.12, 0.12, 0.13), metal=1, rough=0.3), parent=root)
    else:  # shell / frame / back: 바깥 껍데기 (매끈한 흰 반구)
        shell = material("shell", c or (0.92, 0.92, 0.94), rough=0.16, coat=0.8)
        sphere(R, loc=(0, 0, 0.0), mat=shell, parent=root, scale=(1, 1, 0.42))
        cyl(0.05, 0.02, loc=(0.18, 0.12, 0.17), mat=material("grill2", (0.05, 0.05, 0.06), rough=0.6), parent=root)
    return root


# 물체별 분해도 모양: (모양, 가로, 세로)  rect = 납작한 판(휴대폰 비율 0.72x1.5 를 늘이고 줄임), round = 둥근 부품
EXPLODE_SHAPE = {"phone": ("rect", 0.72, 1.5), "watch": ("rect", 0.62, 0.72), "card": ("rect", 1.4, 0.88), "chip": ("rect", 1.0, 1.0),
                 "router": ("rect", 1.3, 0.8), "battery": ("rect", 0.6, 1.1), "laptop": ("rect", 1.6, 1.05), "tower": ("rect", 0.72, 1.5),
                 "gpu": ("rect", 1.8, 0.8), "earbuds": ("round", 0.84, 0.84), "lens": ("round", 0.84, 0.84)}
ROUND_ONLY = {"tip", "driver", "speaker", "mic", "coin"}
DEFAULT_LAYERS = {
    "earbuds": [{"label": "이어팁", "kind": "tip"}, {"label": "드라이버", "kind": "driver"}, {"label": "칩·기판", "kind": "board"},
                {"label": "배터리", "kind": "coin"}, {"label": "마이크", "kind": "mic"}, {"label": "껍데기", "kind": "shell"}],
    "watch": [{"label": "유리", "kind": "glass"}, {"label": "화면", "kind": "oled"}, {"label": "기판", "kind": "board"},
              {"label": "배터리", "kind": "battery"}, {"label": "센서", "kind": "back"}],
    "card": [{"label": "겉면", "kind": "back"}, {"label": "안테나", "kind": "coil"}, {"label": "칩", "kind": "board"}],
}


def scene_explode(v, N, marks):
    reset()
    obj = v.get("object") or "phone"
    shape, SW, SH = EXPLODE_SHAPE.get(obj, ("rect", 0.72, 1.5))
    layers = (v.get("layers") or DEFAULT_LAYERS.get(obj) or [{"label": "유리", "kind": "glass"}, {"label": "터치", "kind": "touch"},
                                  {"label": "화면", "kind": "oled"}, {"label": "배터리", "kind": "battery"},
                                  {"label": "뒷판", "kind": "back"}])[:6]
    n = len(layers)
    root = empty("root")
    root.rotation_euler = (0, 0, math.radians(-30))
    objs, anchors = [], []
    for i, L in enumerate(layers):
        holder = empty(f"L{i}", parent=root)
        kind = L.get("kind", "back")
        if shape == "round" or kind in ROUND_ONLY:
            inner = empty(f"S{i}", parent=holder)
            if shape != "round":  # 납작한 기기 속 둥근 부품(스피커 등): 판 크기에 맞춰 작게
                inner.scale = [min(SW, SH) / 0.84 * 0.8] * 3
            round_layer(kind, L.get("color"), inner)
            a = empty(f"a{i}", loc=(0.3, 0.3, 0.05), parent=holder)
        else:
            inner = empty(f"S{i}", parent=holder)
            inner.scale = (SW / 0.72, SH / 1.5, 1)
            layer_obj(kind, L.get("color"), inner)
            a = empty(f"a{i}", loc=(SW * 0.53, SH * 0.4, 0), parent=holder)  # 라벨 붙는 곳 (판 오른쪽 위 모서리)
        objs.append(holder)
        anchors.append(a.name)
    studio(key=700, rim=500)
    cam = camera(lens=50, dof=objs[n // 2], fstop=5.6)
    gap = 0.42 if shape == "rect" else 0.4
    closed = 0.035 if shape == "rect" else 0.13
    size = max(SW, SH)
    f_open = mark_f(marks, 1, N) if len(marks or []) > 2 else int(N * 0.25)

    def update(f):
        t = f / max(1, N - 1)
        o = seg(f, 8, max(f_open, 20))
        for i, h in enumerate(objs):
            h.location = (0, 0, (n - 1 - i - (n - 1) / 2) * (closed + (gap - closed) * o))
        root.rotation_euler.z = math.radians(-34 + 20 * t)
        dist = (3.9 if shape == "rect" else 3.5) * (0.75 + 0.25 * size / 1.5) + 1.0 * o - 0.25 * t
        el = math.radians(40 - 14 * o)
        look(cam, (0, -dist * math.cos(el), dist * math.sin(el)), (0, 0, 0))
    return update, anchors


# ---------------------------------------------------------------- 장면 2: 초접사 (화면 점·센서·칩 속으로 들어감)
def scene_macro(v, N, marks):
    reset()
    mode = v.get("mode", "oled")
    cam = camera(lens=50)
    anchors = []
    if mode in ("oled", "lcd", "screen"):
        # 실제 기둥 모양 빛 점 (빨강·초록·파랑)
        root = empty("px")
        base = rbox(6, 6, 0.04, 0, loc=(0, 0, -0.03), mat=material("base", (0.01, 0.01, 0.012), rough=0.5))
        cols = [emission("r", (1, 0.03, 0.03), 2.2), emission("g", (0.03, 1, 0.1), 1.8), emission("b", (0.05, 0.15, 1), 3.0)]
        lit = v.get("lit")  # 0/1/2 만 켜기 (없으면 다 켬)
        dim = emission("dim", (0.08, 0.08, 0.1), 0.3)
        pitch, rows, colsn = 0.3, 12, 9
        for r in range(rows):
            for c in range(colsn):
                for k in range(3):
                    x = (c - colsn / 2) * pitch + (k - 1) * 0.085
                    y = (r - rows / 2) * pitch
                    m = cols[k] if (lit is None or lit == k or (r, c) != (rows // 2, colsn // 2) and lit is None) else dim
                    if lit is not None and k != lit:
                        m = dim
                    rbox(0.06, 0.2, 0.05, 0.02, loc=(x, y, 0.0), mat=m, parent=root)
        anchors.append(empty("a0", loc=(0, 0, 0.05)).name)
        target, start, end = (0, 0, 0), (0, -7.5, 9), (0.05, -0.55, 0.55)
    elif mode == "sensor":
        root = empty("sensor")
        rbox(6, 6, 0.04, 0, loc=(0, 0, -0.03), mat=material("base", (0.02, 0.02, 0.02), rough=0.5))
        bayer = [emission("r", (0.9, 0.05, 0.05), 0.55), emission("g", (0.05, 0.9, 0.15), 0.45), emission("b", (0.05, 0.2, 1), 0.8)]
        lensm = material("ml", (0.9, 0.95, 1), rough=0.02, transm=1.0, ior=1.5)
        pitch = 0.28
        for r in range(-8, 9):
            for c in range(-6, 7):
                k = (r % 2) + (c % 2)
                k = 1 if k == 1 else (0 if r % 2 == 0 else 2)
                rbox(0.24, 0.24, 0.04, 0.01, loc=(c * pitch, r * pitch, 0), mat=bayer[k], parent=root)
                sphere(0.13, loc=(c * pitch, r * pitch, 0.04), mat=lensm, parent=root, scale=(1, 1, 0.6), seg_n=16)
        anchors.append(empty("a0", loc=(0, 0, 0.1)).name)
        target, start, end = (0, 0, 0), (0, -6.5, 8), (0.1, -0.9, 0.9)
        area_light((0, -2, 5), 250, (1, 1, 1), 4)
    else:  # chip: 칩 속 회로
        root = empty("die")
        rbox(6, 6, 0.05, 0, loc=(0, 0, -0.03), mat=material("si", (0.05, 0.04, 0.1), metal=0.6, rough=0.25))
        rnd = random.Random(7)
        cols = [emission("t1", COL["teal"], 4), emission("t2", COL["gold"], 4), emission("t3", COL["purple"], 4)]
        blk = material("blk", (0.3, 0.32, 0.4), metal=1, rough=0.3)
        for i in range(70):
            x, y = rnd.uniform(-2.6, 2.6), rnd.uniform(-2.6, 2.6)
            if rnd.random() < 0.5:
                rbox(rnd.uniform(0.4, 2.2), 0.025, 0.02, 0, loc=(x, y, 0.0), mat=cols[i % 3], parent=root)
            else:
                rbox(0.025, rnd.uniform(0.4, 2.2), 0.02, 0, loc=(x, y, 0.0), mat=cols[i % 3], parent=root)
        for i in range(22):
            s = rnd.uniform(0.15, 0.5)
            rbox(s, s * rnd.uniform(0.6, 1.4), 0.06, 0.01, loc=(rnd.uniform(-2.4, 2.4), rnd.uniform(-2.4, 2.4), 0.02), mat=blk, parent=root)
        anchors.append(empty("a0", loc=(0, 0, 0.05)).name)
        target, start, end = (0, 0, 0), (0, -6.5, 7.5), (0.2, -1.3, 1.1)
    studio(key=300, rim=200)

    def update(f):
        t = ease_out(f / max(1, N - 1))
        p = Vector(start).lerp(Vector(end), t)
        look(cam, p, target, roll=math.radians(-8 * t))
        cam.data.lens = 50 + 10 * t
    return update, anchors


# ---------------------------------------------------------------- 장면 3: 주인공 물체 (돌아가는 받침 위)
def scene_hero(v, N, marks):
    reset()
    kind = v.get("object", "phone")
    mk = OBJECTS.get(kind, mk_phone)
    holder = empty("hold")
    obj = mk(parent=holder)
    if kind in ("chip",):
        holder.rotation_euler = (math.radians(70), 0, 0)
    floor(z=-1.0)
    # 받침 둥근 빛
    ringm = emission("ring", COL.get(v.get("color", "teal"), COL["teal"]), 6)
    torus(1.05, 0.012, loc=(0, 0, -0.98), mat=ringm)
    studio(key=900, rim1=v.get("rim1", "teal"), rim2=v.get("rim2", "purple"), rim=900)
    cam = camera(lens=60, dof=holder, fstop=5.6)
    a = empty("a0", loc=(0, 0, 0.9))

    def update(f):
        t = f / max(1, N - 1)
        intro = ease_out(min(1, f / 24))
        holder.rotation_euler.z = math.radians(-35 + 70 * t) + (1 - intro) * math.radians(-60)
        holder.location.z = 0.05 * math.sin(t * math.pi * 2)
        dist = {"phone": 5.6, "laptop": 6.0, "router": 5.2, "tower": 6.5, "lens": 4.6}.get(kind, 3.9)
        look(cam, orbit(t, dist - 0.5 * t, 0.5 + 0.3 * t, -12, 12), (0, 0, -0.1))
    return update, [a.name]


# ---------------------------------------------------------------- 장면 3b: 조립 단계 (뼈대 선 → 회색 모형 → 색 → 완성)
BUILD_MODES = {2: ["wire", "final"], 3: ["wire", "clay", "final"], 4: ["wire", "clay", "color", "final"],
               5: ["wire", "clay", "color", "color", "final"]}


def build_modes(n):
    return BUILD_MODES.get(max(2, min(5, n)))


def _base_color(m):
    try:
        for nd in m.node_tree.nodes:
            if nd.type == "BSDF_PRINCIPLED":
                return tuple(nd.inputs["Base Color"].default_value)[:3], False
            if nd.type == "EMISSION":
                return tuple(nd.inputs[0].default_value)[:3], True
    except Exception:
        pass
    return (0.6, 0.6, 0.62), False


def scene_build(v, N, marks):
    reset()
    kind = v.get("object", "phone")
    steps = (v.get("steps") or ["뼈대", "모형", "색", "완성"])[:5]
    modes = build_modes(len(steps))
    holder = empty("hold")
    OBJECTS.get(kind, mk_phone)(parent=holder)
    if kind == "chip":
        holder.rotation_euler = (math.radians(70), 0, 0)
    floor(z=-1.0)
    col = COL.get(v.get("color", "teal"), COL["teal"])
    # 바닥 설계 격자 (뼈대·모형 단계에서만)
    bpy.ops.mesh.primitive_plane_add(size=5, location=(0, 0, -0.985))
    grid = _finish(bpy.context.object, grid_mat("bgrid", col, 1.2, 60.0))
    ringm = emission("ring", col, 6)
    torus(1.05, 0.012, loc=(0, 0, -0.98), mat=ringm)
    meshes = [o for o in holder.children_recursive if o.type == "MESH"]
    wire = emission("wire", col, 2.2)
    clay = material("clay", (0.5, 0.51, 0.54), rough=0.65)
    flat = {}
    orig = {}
    for o in meshes:
        orig[o.name] = [sl.material for sl in o.material_slots]
        mods = o.modifiers.new("wf", "WIREFRAME")
        mods.thickness = 0.0022
        mods.use_replace = True
        mods.show_render = False
        mods.show_viewport = False
        fm = []
        for m in orig[o.name]:
            if m is None:
                fm.append(clay)
                continue
            if m.name not in flat:
                c, is_em = _base_color(m)
                flat[m.name] = emission(f"fe_{m.name}", c, 1.5) if is_em else material(f"fl_{m.name}", c, rough=0.85)
            fm.append(flat[m.name])
        o["flat"] = 0
        flat[o.name + "#list"] = fm
    studio(key=900, rim1=v.get("rim1", "teal"), rim2=v.get("rim2", "purple"), rim=900)
    cam = camera(lens=60, dof=holder, fstop=5.6)
    a = empty("a0", loc=(0, 0, 0.9))
    state = {"mode": None}

    def apply(mode):
        if state["mode"] == mode:
            return
        state["mode"] = mode
        for o in meshes:
            o.modifiers["wf"].show_render = mode == "wire"
            o.modifiers["wf"].show_viewport = mode == "wire"
            for k, sl in enumerate(o.material_slots):
                sl.material = {"wire": wire, "clay": clay, "color": flat[o.name + "#list"][k], "final": orig[o.name][k]}[mode]
        grid.hide_render = mode not in ("wire", "clay")
        set_strength(ringm, 6 if mode == "final" else 2)

    def update(f):
        t = f / max(1, N - 1)
        k = min(len(modes) - 1, int(t * len(modes)))
        apply(modes[k])
        intro = ease_out(min(1, f / 24))
        holder.rotation_euler.z = math.radians(-50 + 140 * t) + (1 - intro) * math.radians(-60)
        dist = {"phone": 5.6, "laptop": 6.0, "router": 5.2, "tower": 6.5, "lens": 4.6, "gpu": 6.2}.get(kind, 3.9)
        look(cam, orbit(t, dist - 0.4 * t, 0.7 - 0.2 * t, -18, 18), (0, 0, -0.1))
    return update, [a.name]


# ---------------------------------------------------------------- 장면 4: 신호 (A → B 로 빛 고리·빛 알갱이가 날아감)
def scene_signal(v, N, marks):
    reset()
    fa, fb = v.get("from", "phone"), v.get("to", "card")
    A = empty("A", loc=(0, 0, 0.85))
    B = empty("B", loc=(0, 0, -0.9))
    OBJECTS.get(fa, mk_phone)(parent=A)
    OBJECTS.get(fb, mk_card)(parent=B)
    A.rotation_euler = (0, 0, math.radians(20))
    B.rotation_euler = (math.radians(-60) if fb == "card" else 0, 0, math.radians(-20))
    scale_of = {"tower": 0.45, "laptop": 0.5, "router": 0.6, "card": 0.65, "earbuds": 0.9, "phone": 0.68, "watch": 0.8}
    A.scale = [scale_of.get(fa, 0.85)] * 3
    B.scale = [scale_of.get(fb, 0.85)] * 3
    col = COL.get(v.get("color", "teal"), COL["teal"])
    rings = []
    for k in range(5):
        m = emission(f"wave{k}", col, 0)
        r = torus(0.25, 0.014, mat=m, rot=(0, math.pi / 2, 0))
        rings.append((r, m))
    dots = []
    dm = emission("dot", (1, 1, 1), 12)
    for k in range(14):
        dots.append(sphere(0.022, mat=dm, seg_n=12))
    studio(key=600, rim=700)
    cam = camera(lens=45)
    pa, pb = Vector(A.location), Vector(B.location)

    def update(f):
        t = f / max(1, N - 1)
        go = seg(f, 10, 40)
        d = pb - pa
        for k, (r, m) in enumerate(rings):
            ph = ((f / 40.0) + k / len(rings)) % 1.0
            r.location = pa.lerp(pb, ph)
            s = 0.6 + ph * 1.6
            r.scale = (s, s, s)
            r.rotation_euler = Vector((0, 0, 0))
            r.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
            set_strength(m, go * 7 * math.sin(ph * math.pi))
        for k, o in enumerate(dots):
            ph = ((f / 28.0) + k / len(dots)) % 1.0
            off = Vector((0, math.sin(k * 2.1) * 0.12, math.cos(k * 1.7) * 0.12))
            o.location = pa.lerp(pb, ph) + off * math.sin(ph * math.pi)
            o.scale = [go * (0.5 + math.sin(ph * math.pi))] * 3
        look(cam, orbit(t, 6.4 - 0.5 * t, 0.6, -14, 14), (0, 0, 0.25))
    return update, ["A", "B"]


WORLD = {"서울": (127.0, 37.6), "도쿄": (139.7, 35.7), "베이징": (116.4, 39.9), "싱가포르": (103.8, 1.35), "뉴욕": (-74.0, 40.7),
         "LA": (-118.2, 34.1), "샌프란시스코": (-122.4, 37.8), "런던": (-0.1, 51.5), "파리": (2.35, 48.9), "시드니": (151.2, -33.9),
         "타이베이": (121.5, 25.0), "두바이": (55.3, 25.2), "하와이": (-157.9, 21.3), "시애틀": (-122.3, 47.6), "프랑크푸르트": (8.7, 50.1)}


# ---------------------------------------------------------------- 장면 5: 지구 (점으로 된 지구 + 빛 줄기)
def scene_globe(v, N, marks):
    reset()
    root = empty("globe")
    sphere(1.0, mat=material("core", (0.0, 0.01, 0.03), rough=0.6), parent=root, seg_n=64)
    # 점: 노이즈로 땅 모양 흉내 (실제 지도 아님)
    land = emission("land", (0.2, 0.75, 1.0), 2.5)
    sea = emission("sea", (0.05, 0.1, 0.25), 0.6)
    rnd = random.Random(3)
    import mathutils.noise as mn
    gl = HDRI_DIR.parent / "geo" / "globe_land.json"
    mask = None
    if gl.exists():  # 실제 대륙 모양 (Natural Earth)
        import json as _json
        gj = _json.loads(gl.read_text())
        n_pts, mask = gj["n"], gj["land"]
    else:
        n_pts = 1400
    for i in range(n_pts):
        y = 1 - 2 * (i + 0.5) / n_pts
        r = math.sqrt(1 - y * y)
        th = math.pi * (3 - math.sqrt(5)) * i
        p = Vector((math.cos(th) * r, math.sin(th) * r, y))
        is_land = (mask[i] == "1") if mask else mn.noise(p * 1.6 + Vector((3.1, 1.2, 0.4))) > 0.08
        if not is_land and rnd.random() < 0.6:
            continue
        o = sphere((0.019 if mask else 0.012) if is_land else 0.007, loc=p * 1.005, mat=land if is_land else sea, parent=root, seg_n=8)
    atm = material("atm", (0.1, 0.4, 1.0), rough=0.3, emit=(0.1, 0.4, 1.0), estr=0.15, alpha=0.08)
    sphere(1.06, mat=atm, parent=root, seg_n=48)
    # 빛 줄기 (호)
    arcm = emission("arc", COL.get(v.get("color", "orange"), COL["orange"]), 12)
    arcs = []
    pairs = [((0.3, 0.6), (2.0, -0.2)), ((1.2, 0.3), (2.6, 0.5)), ((-0.4, -0.2), (1.0, 0.7)), ((2.2, 0.1), (3.4, -0.4))]
    route = v.get("from") in WORLD and v.get("to") in WORLD
    if route:
        (lo1, la1), (lo2, la2) = WORLD[v["from"]], WORLD[v["to"]]
        pairs = [((math.radians(lo1), math.radians(la1)), (math.radians(lo2), math.radians(la2)))]
    for (lo1, la1), (lo2, la2) in pairs:
        p1 = Vector((math.cos(la1) * math.cos(lo1), math.cos(la1) * math.sin(lo1), math.sin(la1)))
        p2 = Vector((math.cos(la2) * math.cos(lo2), math.cos(la2) * math.sin(lo2), math.sin(la2)))
        pts = []
        for k in range(24):
            u = k / 23
            q = p1.slerp(p2, u) if hasattr(p1, "slerp") else p1.lerp(p2, u).normalized()
            q = q.normalized() * (1.0 + 0.35 * math.sin(u * math.pi))
            pts.append(q)
        segs = []
        for k in range(23):
            a_, b_ = pts[k], pts[k + 1]
            mid = (a_ + b_) / 2
            ln = (b_ - a_).length
            c = cyl(0.03 if route else 0.014, ln, loc=mid, mat=arcm, parent=root, verts=8)
            c.rotation_euler = (b_ - a_).to_track_quat("Z", "Y").to_euler()
            segs.append(c)
        arcs.append(segs)
    names = []
    rz0 = math.radians(-40)
    if route:
        (lo1, la1), (lo2, la2) = pairs[0]
        for nm, lo, la in (("A", lo1, la1), ("B", lo2, la2)):
            p = Vector((math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)))
            empty(nm, loc=p * 1.02, parent=root)
            sphere(0.035, loc=p * 1.01, mat=emission("pin" + nm, (1, 1, 1), 20), parent=root, seg_n=12)
            names.append(nm)
        mlo = math.atan2(math.sin(lo1) + math.sin(lo2), math.cos(lo1) + math.cos(lo2))
        rz0 = -math.pi / 2 - mlo - math.radians(15)
    studio(key=200, rim=600, rim1="blue", rim2="purple")
    cam = camera(lens=50)
    root.rotation_euler = (math.radians(20), 0, 0)

    def update(f):
        t = f / max(1, N - 1)
        root.rotation_euler.z = rz0 + math.radians((30 if route else 50) * t)
        for j, segs in enumerate(arcs):
            g = seg(f, 8, int(N * 0.75)) if route else seg(f, 6 + j * 8, 30 + j * 8)
            k_on = int(len(segs) * g)
            for k, c in enumerate(segs):
                c.hide_render = k >= k_on
        look(cam, (0, -5.6 + 0.5 * t, 0.7), (0, 0, 0.2)) if route else look(cam, (0, -6.2 + 0.7 * t, 1.0), (0, 0, 0.1))
    return update, (names if route else [empty("a0", loc=(0, 0, 1.1)).name])


# ---------------------------------------------------------------- 장면 6: 기판 (칩들 사이로 빛이 흐름)
def scene_board(v, N, marks):
    reset()
    root = empty("pcb")
    rbox(4.4, 3.2, 0.06, 0.04, mat=material("pcb", (0.01, 0.07, 0.03), rough=0.4, coat=0.4), parent=root)
    labels = (v.get("labels") or ["AP", "메모리", "모뎀"])[:3]
    pos = [(-0.9, 0.2), (0.9, 0.55), (0.8, -0.7)]
    sizes = [1.0, 0.6, 0.55]
    anchors = []
    for i, (lb, (x, y), s) in enumerate(zip(labels, pos, sizes)):
        h = empty(f"c{i}", loc=(x, y, 0.04), parent=root)
        mk_chip(parent=h, size=s)
        anchors.append(empty(f"a{i}", loc=(x, y, 0.25), parent=root).name)
    tr = material("tr", (0.6, 0.45, 0.2), metal=1, rough=0.3)
    pulse_m = emission("pulse", COL.get(v.get("color", "teal"), COL["teal"]), 14)
    paths = []
    for k in range(9):
        yk = -1.3 + k * 0.32
        pts = [Vector((-2.1, yk, 0.035)), Vector((-0.4, yk, 0.035)), Vector((0.1, yk * 0.5 + 0.1, 0.035)), Vector((2.1, yk * 0.5 + 0.1, 0.035))]
        for a_, b_ in zip(pts, pts[1:]):
            c = cyl(0.008, (b_ - a_).length, loc=(a_ + b_) / 2, mat=tr, parent=root, verts=8)
            c.rotation_euler = (b_ - a_).to_track_quat("Z", "Y").to_euler()
        paths.append(pts)
    pulses = [sphere(0.03, mat=pulse_m, parent=root, seg_n=12) for _ in paths for _ in range(2)]
    studio(key=500, rim=600)
    cam = camera(lens=45, dof=root, fstop=8)
    root.rotation_euler = (0, 0, math.radians(-15))

    def along(pts, u):
        L = [(b - a).length for a, b in zip(pts, pts[1:])]
        d = u * sum(L)
        for (a, b), l in zip(zip(pts, pts[1:]), L):
            if d <= l:
                return a.lerp(b, d / l)
            d -= l
        return pts[-1]

    def update(f):
        t = f / max(1, N - 1)
        go = seg(f, 6, 24)
        for k, pts in enumerate(paths):
            for j in range(2):
                o = pulses[k * 2 + j]
                u = ((f / 45.0) + k * 0.13 + j * 0.5) % 1.0
                o.location = along(pts, u)
                o.scale = [go] * 3
        look(cam, orbit(t, 5.6 - 0.8 * t, 4.6 - 0.8 * t, -10, 10), (0, -0.1, 0))
    return update, anchors


# ---------------------------------------------------------------- 장면 7: 그래픽카드 (팬 회전 / 분해)
def scene_gpu(v, N, marks):
    reset()
    mode = v.get("mode", "spin")
    hold = empty("hold")
    root, P, fans = mk_gpu(parent=hold, parts=True)
    hold.rotation_euler = (0, 0, math.radians(-30))
    floor(z=-0.9) if mode == "spin" else None
    studio(key=900, rim1=v.get("rim1", "teal"), rim2="purple", rim=900)
    cam = camera(lens=50, dof=hold, fstop=6.3)
    names = []
    order = ["shroud", "sink", "pcb", "back"]
    if mode == "explode":
        for k, key in enumerate(order):
            a = empty(f"a{k}", loc=(1.0, 0, 0.55), parent=P[key])
            names.append(a.name)
    else:
        names.append(empty("a0", loc=(0, -0.3, 0.6), parent=hold).name)
    f_open = mark_f(marks, 1, N) if len(marks or []) > 2 else int(N * 0.3)

    def update(f):
        t = f / max(1, N - 1)
        spd = 0.35 if mode == "spin" else 0.25
        for fn in fans:
            fn.rotation_euler.z = f * spd
        if mode == "explode":
            o = seg(f, 6, max(f_open, 24))
            for k, key in enumerate(order):
                P[key].location.y = (k - 1.5) * 0.55 * o
            hold.rotation_euler = (0, 0, math.radians(-62 + 14 * t))
            look(cam, orbit(t, 5.8 + 0.8 * o, 1.6, -8, 8), (0, 0, 0))
        else:
            intro = ease_out(min(1, f / 24))
            hold.rotation_euler = (0, 0, math.radians(-40 + 45 * t) - (1 - intro) * 0.8)
            look(cam, orbit(t, 7.4 - 0.8 * t, 1.0 - 0.3 * t, -10, 10), (0, 0, -0.05))
    return update, names


# ---------------------------------------------------------------- 장면 8: 노트북 (열림 / 속 보기)
def scene_laptop(v, N, marks):
    reset()
    mode = v.get("mode", "open")
    hold = empty("hold")
    anchors = []
    if mode == "inside":
        base_m = material("al", (0.5, 0.52, 0.56), metal=1, rough=0.3)
        rbox(2.2, 1.5, 0.05, 0.04, loc=(0, 0, -0.04), mat=base_m, parent=hold)
        cover = rbox(2.2, 1.5, 0.03, 0.04, loc=(0, 0, 0.06), mat=base_m, parent=hold, name="cover")
        bat = material("bat", (0.05, 0.05, 0.06), rough=0.4)
        for x in (-0.55, 0.0, 0.55):
            rbox(0.48, 0.55, 0.05, 0.02, loc=(x, -0.38, 0.02), mat=bat, parent=hold)
        rbox(1.4, 0.55, 0.015, 0.01, loc=(0.1, 0.33, 0.005), mat=material("pcb", (0.02, 0.1, 0.05), rough=0.45), parent=hold)
        mk_chip(parent=empty("cp", loc=(0.05, 0.33, 0.03), parent=hold), size=0.26)
        fanroot = empty("fanL", loc=(-0.78, 0.33, 0.03), parent=hold)
        torus(0.22, 0.015, mat=material("fr", (0.2, 0.2, 0.22), metal=1, rough=0.3), parent=fanroot)
        spin = empty("spinL", parent=fanroot)
        for b in range(11):
            pv = empty(f"lb{b}", parent=spin)
            pv.rotation_euler = (0, 0, b * 2 * math.pi / 11)
            bl = rbox(0.17, 0.05, 0.01, 0.005, loc=(0.11, 0, 0), mat=material("bl", (0.1, 0.1, 0.11)), parent=pv)
        pipe = material("pipe", (0.85, 0.5, 0.3), metal=1, rough=0.2)
        c = cyl(0.025, 0.85, loc=(-0.38, 0.36, 0.03), rot=(0, math.pi / 2, 0), mat=pipe, parent=hold, verts=16)
        labels = ["a0", "a1", "a2"]
        for nm, pos in zip(labels, ((0.0, -0.38, 0.08), (-0.78, 0.33, 0.08), (0.05, 0.33, 0.1))):
            anchors.append(empty(nm, loc=pos, parent=hold).name)
        studio(key=800, rim=600)
        cam = camera(lens=50, dof=hold, fstop=7)
        hold.rotation_euler = (0, 0, math.radians(-20))

        def update(f):
            t = f / max(1, N - 1)
            o = seg(f, 6, 30)
            cover.location = (0, 0.25 * o, 0.06 + 1.6 * o)
            cover.rotation_euler = (math.radians(-35 * o), 0, 0)
            cover.hide_render = o > 0.97
            spin.rotation_euler.z = f * 0.4
            look(cam, orbit(t, 3.0 - 0.3 * t, 3.6 - 0.4 * t, -12, 12), (0, 0, 0))
        return update, anchors
    mk_laptop(parent=hold)
    lid = bpy.data.objects["lid"]
    floor(z=-0.53)
    studio(key=900, rim=800, rim1=v.get("rim1", "blue"), rim2="purple")
    cam = camera(lens=50, dof=hold, fstop=6)
    a = empty("a0", loc=(0, 0.5, 0.6), parent=hold)

    def update(f):
        t = f / max(1, N - 1)
        o = seg(f, 4, 36)
        lid.rotation_euler = (math.radians(-98 + 86 * o), 0, 0)
        hold.rotation_euler = (0, 0, math.radians(-25 + 30 * t))
        look(cam, orbit(t, 4.6 - 0.6 * t, 1.3, -6, 6), (0, 0.1, -0.15))
    return update, [a.name]


# ---------------------------------------------------------------- 장면 9: 반도체 웨이퍼
def scene_wafer(v, N, marks):
    reset()
    wm = bpy.data.materials.new("wafer")
    wm.use_nodes = True
    nt = wm.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Metallic"].default_value = 0.75
    b.inputs["Roughness"].default_value = 0.28
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.inputs["Scale"].default_value = 14
    br.inputs["Mortar Size"].default_value = 0.03
    br.offset = 0.0
    br.inputs["Color1"].default_value = (0.35, 0.3, 0.75, 1)
    br.inputs["Color2"].default_value = (0.2, 0.55, 0.7, 1)
    br.inputs["Mortar"].default_value = (0.8, 0.8, 0.85, 1)
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    w = cyl(1.5, 0.03, mat=wm, verts=128, name="wafer")
    area_light((-4, 2, 3), 250, COL["teal"], 14)
    area_light((4, 2, 3), 250, COL["pink"], 14)
    area_light((0, -3, 5), 120, (1, 1, 1), 14)
    cam = camera(lens=50, dof=w, fstop=4)
    a = empty("a0", loc=(0.3, 0, 0.05))

    def update(f):
        t = f / max(1, N - 1)
        w.rotation_euler.z = 0.5 * t
        look(cam, orbit(t, 2.2 - 0.9 * t, 3.6 - 1.9 * t, -15, 25), (0.15 * t, 0, 0))
    return update, [a.name]


# ---------------------------------------------------------------- 장면 10: 한국 지도 위 경로 (거리 느낌)
KOREA = [(126.1, 37.75), (126.65, 37.05), (126.15, 36.6), (126.5, 36.0), (126.4, 35.3), (126.25, 34.6), (126.9, 34.35),
         (127.6, 34.6), (128.4, 34.85), (129.0, 35.05), (129.4, 35.5), (129.55, 36.1), (129.4, 36.9), (129.05, 37.65),
         (128.6, 38.3), (128.35, 38.62), (127.6, 38.3), (127.0, 38.05), (126.6, 37.8)]
JEJU = [(126.15, 33.3), (126.5, 33.2), (126.95, 33.4), (126.6, 33.55), (126.25, 33.5)]
CITIES = {"서울": (126.98, 37.57), "부산": (129.07, 35.18), "대전": (127.38, 36.35), "대구": (128.6, 35.87),
          "광주": (126.85, 35.16), "인천": (126.7, 37.46), "강릉": (128.9, 37.75), "제주": (126.53, 33.5),
          "울산": (129.31, 35.54), "수원": (127.03, 37.26), "전주": (127.15, 35.82), "목포": (126.39, 34.81)}


def _kxy(lon, lat):
    return ((lon - 127.7) * 0.81, (lat - 36.0))


def _prism(pts, h, mat, name):
    import bmesh
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    vs = [bm.verts.new((x, y, 0)) for x, y in pts]
    f = bm.faces.new(vs)
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v_ in r["geom"]:
        if isinstance(v_, bmesh.types.BMVert):
            v_.co.z = h
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(mat)
    return ob


def dots_mat(name, color, strength=2.5, scale=40.0, base=(0.02, 0.04, 0.08)):
    """점무늬로 빛나는 땅."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for k in list(nt.nodes):
        nt.nodes.remove(k)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = scale
    vor.inputs["Randomness"].default_value = 0.0
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    lt = nt.nodes.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = 0.22
    nt.links.new(vor.outputs["Distance"], lt.inputs[0])
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (*color, 1); em.inputs[1].default_value = strength
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled"); bs.inputs["Base Color"].default_value = (*base, 1); bs.inputs["Roughness"].default_value = 0.4
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lt.outputs[0], mx.inputs[0]); nt.links.new(bs.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
    o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(mx.outputs[0], o.inputs[0])
    return m


def scene_route(v, N, marks):
    reset()
    a_name, b_name = v.get("from", "서울"), v.get("to", "부산")
    A = Vector((*_kxy(*CITIES.get(a_name, CITIES["서울"])), 0.12))
    B = Vector((*_kxy(*CITIES.get(b_name, CITIES["부산"])), 0.12))
    c_ = COL.get(v.get("color", "teal"), COL["teal"])
    land = material("land", (0.02, 0.06, 0.09), rough=0.45, emit=c_, estr=0.07)
    edge = emission("edge", c_, 6)
    geo = HDRI_DIR.parent / "geo" / "korea_region.json"
    shapes = []
    if geo.exists():  # 실제 해안선 (Natural Earth, 공개 자료)
        import json as _json
        g = _json.loads(geo.read_text())
        other = material("other", (0.015, 0.03, 0.05), rough=0.5, emit=c_, estr=0.02)
        for iso, polys in g.items():
            for k, ring in enumerate(polys):
                shapes.append((ring, f"{iso}{k}", land if iso == "KOR" else other, iso == "KOR"))
    else:
        shapes = [(KOREA, "korea", land, True), (JEJU, "jeju", land, True)]
    for poly, nm, mat_, edge_on in shapes:
        P2 = [_kxy(*p) for p in poly]
        if len(P2) > 2 and P2[0] == P2[-1]:
            P2 = P2[:-1]
        try:
            _prism(P2, 0.08 if edge_on else 0.04, mat_, nm)
        except Exception:
            continue
        if not edge_on:
            continue
        for (x1, y1), (x2, y2) in zip(P2, P2[1:] + P2[:1]):
            a_, b_ = Vector((x1, y1, 0.085)), Vector((x2, y2, 0.085))
            c = cyl(0.012, (b_ - a_).length, loc=(a_ + b_) / 2, mat=edge, verts=8)
            c.rotation_euler = (b_ - a_).to_track_quat("Z", "Y").to_euler()
    bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, -0.01))
    sea = bpy.context.object
    sea.data.materials.append(grid_mat("sea", (0.08, 0.2, 0.45), 0.35, 240))
    pin = emission("pin", (1, 1, 1), 10)
    for nm, (lon, lat) in CITIES.items():
        if nm in (a_name, b_name):
            continue
        x, y = _kxy(lon, lat)
        sphere(0.025, loc=(x, y, 0.1), mat=emission("cdot", (0.5, 0.7, 1), 3), seg_n=10)
    ring_m = emission("ringAB", COL["orange"], 8)
    for P_ in (A, B):
        sphere(0.05, loc=P_, mat=pin, seg_n=16)
        torus(0.11, 0.012, loc=(P_.x, P_.y, 0.1), mat=ring_m)
    ea, eb = empty("A", loc=A), empty("B", loc=B)
    # 경로: 살짝 휘어 올라가는 빛 선
    pts = []
    for k in range(41):
        u = k / 40
        q = A.lerp(B, u)
        q.z = 0.12 + 0.35 * math.sin(u * math.pi)
        pts.append(q)
    lm = emission("route", COL["orange"], 14)
    segs = []
    for a_, b_ in zip(pts, pts[1:]):
        c = cyl(0.016, (b_ - a_).length, loc=(a_ + b_) / 2, mat=lm, verts=8)
        c.rotation_euler = (b_ - a_).to_track_quat("Z", "Y").to_euler()
        segs.append(c)
    head = sphere(0.06, mat=emission("head", (1, 0.9, 0.6), 30), seg_n=16)
    hd = empty("H")
    studio(key=200, rim=300, rim1="blue", rim2="purple")
    cam = camera(lens=40)
    f0, f1 = 8, max(20, int(N * 0.8))

    def update(f):
        u = seg(f, f0, f1)
        k_on = int(len(segs) * u)
        for k, c in enumerate(segs):
            c.hide_render = k >= k_on
        hp = pts[min(len(pts) - 1, int(u * (len(pts) - 1)))]
        head.location = hp
        hd.location = hp
        d = (B - A).normalized()
        mid = A.lerp(B, 0.5)
        # 처음엔 전체 지도를 보다가, 선 머리를 따라 비스듬히 날아감
        t = f / max(1, N - 1)
        follow = ease(min(1, max(0, t * 1.8 - 0.25)))
        wide = Vector((0.2, -5.6, 6.8))
        chase = hp - d * 2.6 + Vector((0.9, 0, 2.4))
        look(cam, wide.lerp(chase, follow * 0.6), Vector((0.1, -0.2, 0)).lerp(hp, follow * 0.8))
    return update, ["A", "B", "H"]



# ---------------------------------------------------------------- 장면 11: 데이터센터 (서버 줄 사이를 카메라가 지나감)
def scene_server(v, N, marks):
    reset()
    rack_m = material("rack", (0.03, 0.03, 0.035), metal=0.7, rough=0.35)
    face_m = material("face", (0.08, 0.08, 0.09), metal=0.5, rough=0.4)
    leds = [emission("lg", (0.1, 1, 0.4), 6), emission("lb", (0.2, 0.5, 1), 6), emission("lo", COL["orange"], 6)]
    rnd = random.Random(5)
    blink = []
    for side in (-1, 1):
        for k in range(9):
            y = k * 1.0
            rbox(0.9, 0.95, 2.3, 0.02, loc=(side * 1.1, y, 1.15), mat=rack_m)
            for u in range(14):
                z = 0.2 + u * 0.15
                rbox(0.04, 0.9, 0.12, 0.005, loc=(side * 0.64, y, z), mat=face_m)
                for q in range(3):
                    led = sphere(0.012, loc=(side * 0.615, y - 0.35 + q * 0.05 + rnd.random() * 0.4, z), mat=leds[rnd.randrange(3)], seg_n=8)
                    blink.append((led, rnd.random() * 6.28, 0.2 + rnd.random() * 0.6))
    bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 4, 0))
    fl = bpy.context.object
    fl.data.materials.append(material("fl", (0.02, 0.02, 0.025), rough=0.15))
    for k in range(9):
        rbox(0.08, 0.6, 0.02, 0.01, loc=(0, k * 1.0, 2.6), mat=emission("ceil", (0.7, 0.85, 1), 4, light=True))
    studio(key=150, rim=200, rim1="blue", rim2="teal")
    cam = camera(lens=24)
    a = empty("a0", loc=(0, 4, 1.4))

    def update(f):
        t = f / max(1, N - 1)
        for led, ph, sp_ in blink:
            led.hide_render = math.sin(f * sp_ + ph) < -0.3
        look(cam, (0.0, -1.2 + 2.2 * t, 1.25), (0.0, 8, 1.1 - 0.1 * t), roll=math.radians(2 * math.sin(t * 3)))
    return update, [a.name]


SCENES = {"x_server": scene_server, "x_route": scene_route, "x_gpu": scene_gpu, "x_laptop": scene_laptop, "x_wafer": scene_wafer, "x_explode": scene_explode, "x_macro": scene_macro, "x_hero": scene_hero,
          "x_signal": scene_signal, "x_build": scene_build, "x_globe": scene_globe, "x_board": scene_board}
