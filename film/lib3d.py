"""새 방식(film) 공용 3D 도구: 사실적인 재질·조명·기기 모형.

모든 장면 스크립트가 이걸 불러 쓴다. 단위는 cm 정도 (이어폰 머리 지름 약 2).
"""
import math
import os
import random
from pathlib import Path

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

ROOT = Path(__file__).resolve().parents[1]
HDRI = ROOT / "assets" / "hdri"


# ---------------------------------------------------------------- 장면·렌더 기본
def reset(w=1080, h=1920):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    try:
        sc.view_settings.view_transform = "AgX"
        sc.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        try:
            sc.view_settings.look = "Medium High Contrast"
        except Exception:
            pass
    return sc


def world(hdri="studio_small_09", strength=1.0, rot=0.0, bg=(0.012, 0.014, 0.02), bg_strength=1.0):
    """HDRI 로 물체를 비추고, 카메라에 보이는 배경은 단색(어둡게)."""
    sc = bpy.context.scene
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputWorld")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0, 0, rot)
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(str(HDRI / f"{hdri}.hdr"))
    nt.links.new(tc.outputs["Generated"], mp.inputs[0])
    nt.links.new(mp.outputs[0], env.inputs[0])
    lit = nt.nodes.new("ShaderNodeBackground")
    lit.inputs[1].default_value = strength
    nt.links.new(env.outputs[0], lit.inputs[0])
    bgn = nt.nodes.new("ShaderNodeBackground")
    bgn.inputs[0].default_value = (*bg, 1)
    bgn.inputs[1].default_value = bg_strength
    lp = nt.nodes.new("ShaderNodeLightPath")
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0])
    nt.links.new(lit.outputs[0], mx.inputs[1])
    nt.links.new(bgn.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    return w


def render_setup(samples=64, transparent=False, res=100, motion_blur=False):
    sc = bpy.context.scene
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.01
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
        sc.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    except Exception:
        pass
    sc.cycles.max_bounces = 10
    sc.cycles.glossy_bounces = 6
    sc.cycles.transmission_bounces = 8
    sc.cycles.diffuse_bounces = 3
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.render.film_transparent = transparent
    sc.render.resolution_percentage = res
    sc.render.use_motion_blur = motion_blur
    sc.render.use_persistent_data = True
    if transparent:
        sc.render.image_settings.file_format = "PNG"
        sc.render.image_settings.color_mode = "RGBA"
        sc.render.image_settings.compression = 40
    else:
        sc.render.image_settings.file_format = "JPEG"
        sc.render.image_settings.quality = 94


def area(name, loc, target, energy, size=1.0, color=(1, 1, 1), shape="RECTANGLE", size_y=None):
    bpy.ops.object.light_add(type="AREA", location=loc)
    L = bpy.context.object
    L.name = name
    L.data.energy = energy
    L.data.color = color
    L.data.shape = shape
    L.data.size = size
    if size_y:
        L.data.size_y = size_y
    d = Vector(target) - Vector(loc)
    L.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return L


def camera(loc, target, lens=85, fstop=None, focus=None, sensor=36):
    bpy.ops.object.camera_add(location=loc)
    cam = bpy.context.object
    cam.data.lens = lens
    cam.data.sensor_width = sensor
    cam.data.clip_start = 0.01
    aim(cam, loc, target)
    if fstop:
        cam.data.dof.use_dof = True
        cam.data.dof.aperture_fstop = fstop
        if isinstance(focus, (int, float)):
            cam.data.dof.focus_distance = focus
        elif focus is not None:
            cam.data.dof.focus_object = focus
    bpy.context.scene.camera = cam
    return cam


def aim(ob, loc, target, roll=0.0):
    ob.location = loc
    d = Vector(target) - Vector(loc)
    q = d.to_track_quat("-Z", "Y")
    ob.rotation_euler = q.to_euler()
    if roll:
        ob.rotation_euler.rotate_axis("Z", roll)


def empty(name, loc=(0, 0, 0), parent=None):
    ob = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    if parent is not None:
        ob.parent = parent
    return ob


def link(ob, parent=None, mat=None, smooth=True):
    if mat is not None:
        ob.data.materials.clear()
        ob.data.materials.append(mat)
    if parent is not None:
        ob.parent = parent
    if smooth and ob.type == "MESH":
        for p in ob.data.polygons:
            p.use_smooth = True
    return ob


# ---------------------------------------------------------------- 재질
def principled(name, color=(0.8, 0.8, 0.8), rough=0.4, metal=0.0, coat=0.0, coat_rough=0.05, sss=0.0, sss_radius=(1, 0.6, 0.4),
               transm=0.0, ior=1.45, spec=0.5, alpha=1.0, emit=None, estr=0.0, aniso=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["IOR"].default_value = ior
    b.inputs["Specular IOR Level"].default_value = spec
    if coat:
        b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = coat_rough
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = sss_radius
        b.inputs["Subsurface Scale"].default_value = 0.08
    if transm:
        b.inputs["Transmission Weight"].default_value = transm
    if aniso:
        b.inputs["Anisotropic"].default_value = aniso
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
    if emit is not None:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = estr
    return m


def _bsdf(m):
    return m.node_tree.nodes["Principled BSDF"]


def add_bump(m, kind="noise", scale=60.0, strength=0.15, distance=0.02, detail=6.0):
    """미세한 표면 결 (플라스틱 결·금속 헤어라인·실리콘 결)."""
    nt = m.node_tree
    b = _bsdf(m)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    if kind == "noise":
        tx = nt.nodes.new("ShaderNodeTexNoise")
        tx.inputs["Scale"].default_value = scale
        tx.inputs["Detail"].default_value = detail
        nt.links.new(tc.outputs["Object"], tx.inputs["Vector"])
        h = tx.outputs["Fac"]
    elif kind == "dots":  # 철망 구멍
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (scale, scale, scale)
        nt.links.new(tc.outputs["Object"], mp.inputs[0])
        vo = nt.nodes.new("ShaderNodeTexVoronoi")
        vo.feature = "DISTANCE_TO_EDGE" if hasattr(vo, "feature") else vo.feature
        vo.inputs["Randomness"].default_value = 0.0
        nt.links.new(mp.outputs[0], vo.inputs["Vector"])
        h = vo.outputs["Distance"]
    else:  # lines: 헤어라인
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (scale * 0.02, scale, 1)
        nt.links.new(tc.outputs["Object"], mp.inputs[0])
        tx = nt.nodes.new("ShaderNodeTexNoise")
        tx.inputs["Scale"].default_value = 40
        nt.links.new(mp.outputs[0], tx.inputs["Vector"])
        h = tx.outputs["Fac"]
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = strength
    bp.inputs["Distance"].default_value = distance
    nt.links.new(h, bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def mesh_mat(name, scale=180.0):
    """검은 철망 (스피커·마이크 구멍 덮개): 작은 구멍이 촘촘한 금속."""
    m = principled(name, (0.015, 0.015, 0.017), rough=0.45, metal=0.85)
    nt = m.node_tree
    b = _bsdf(m)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale, scale, scale)
    nt.links.new(tc.outputs["Object"], mp.inputs[0])
    vo = nt.nodes.new("ShaderNodeTexVoronoi")
    vo.inputs["Randomness"].default_value = 0.0
    nt.links.new(mp.outputs[0], vo.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeMapRange")
    ramp.inputs["From Min"].default_value = 0.18
    ramp.inputs["From Max"].default_value = 0.32
    nt.links.new(vo.outputs["Distance"], ramp.inputs["Value"])
    # 구멍(가운데) = 더 어둡고 거칠게
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs[6].default_value = (0.0, 0.0, 0.0, 1)
    mix.inputs[7].default_value = (0.05, 0.05, 0.055, 1)
    nt.links.new(ramp.outputs[0], mix.inputs[0])
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.6
    bp.inputs["Distance"].default_value = 0.01
    nt.links.new(ramp.outputs[0], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def glow(name, color, strength=8.0):
    m = bpy.data.materials.new(name)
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


# ---------------------------------------------------------------- 기본 모양
def cyl(r, depth, loc=(0, 0, 0), rot=(0, 0, 0), verts=64, bevel=0.0, mat=None, parent=None, name="cyl", seg=4):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, location=loc, rotation=rot, vertices=verts)
    ob = bpy.context.object
    ob.name = name
    if bevel:
        bm_ = ob.modifiers.new("bv", "BEVEL")
        bm_.width = bevel
        bm_.segments = seg
        bm_.limit_method = "ANGLE"
    return link(ob, parent, mat)


def box(sx, sy, sz, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0.0, mat=None, parent=None, name="box", seg=3):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    ob = bpy.context.object
    ob.name = name
    ob.scale = (sx, sy, sz)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        bm_ = ob.modifiers.new("bv", "BEVEL")
        bm_.width = bevel
        bm_.segments = seg
    return link(ob, parent, mat, smooth=bevel > 0)


def sphere(r, loc=(0, 0, 0), scale=(1, 1, 1), mat=None, parent=None, name="sph", seg=64):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=seg, ring_count=seg // 2)
    ob = bpy.context.object
    ob.name = name
    ob.scale = scale
    return link(ob, parent, mat)


def torus(R, r, loc=(0, 0, 0), rot=(0, 0, 0), mat=None, parent=None, name="tor", seg=96):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=loc, rotation=rot, major_segments=seg, minor_segments=24)
    ob = bpy.context.object
    ob.name = name
    return link(ob, parent, mat)


def lathe(profile, name="lathe", mat=None, parent=None, steps=96, loc=(0, 0, 0), rot=(0, 0, 0), thickness=0.0):
    """(반지름, 높이) 점들을 Z축으로 한 바퀴 돌린 모양."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    vs = [bm.verts.new((r, 0, z)) for r, z in profile]
    for a, b in zip(vs, vs[1:]):
        bm.edges.new((a, b))
    geom = list(bm.verts) + list(bm.edges)
    bmesh.ops.spin(bm, geom=geom, cent=(0, 0, 0), axis=(0, 0, 1), angle=math.tau, steps=steps, use_duplicate=False)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = rot
    if thickness:
        so = ob.modifiers.new("so", "SOLIDIFY")
        so.thickness = thickness
    sub = ob.modifiers.new("sub", "SUBSURF")
    sub.levels = 1
    sub.render_levels = 2
    return link(ob, parent, mat)


def metaball_mesh(name, elements, resolution=0.025, threshold=0.6, mat=None, parent=None):
    """메타볼(부드럽게 붙는 덩어리)로 유기적인 모양을 만든 뒤 메시로 바꿈."""
    mb = bpy.data.metaballs.new(name + "_mb")
    mb.resolution = resolution
    mb.render_resolution = resolution
    mb.threshold = threshold
    for el in elements:
        e = mb.elements.new(type=el.get("type", "BALL"))
        e.co = el["co"]
        e.radius = el.get("r", 1.0)
        e.stiffness = el.get("stiff", 2.0)
        if "size" in el:
            e.size_x, e.size_y, e.size_z = el["size"]
        if "rot" in el:
            e.rotation = Euler(el["rot"]).to_quaternion()
    ob = bpy.data.objects.new(name + "_tmp", mb)
    bpy.context.scene.collection.objects.link(ob)
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(ev)
    bpy.data.objects.remove(ob)
    out = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(out)
    sm = out.modifiers.new("cs", "CORRECTIVE_SMOOTH")
    sm.iterations = 8
    sm.use_only_smooth = True
    return link(out, parent, mat)


def curve_tube(points, radius=0.02, name="tube", mat=None, parent=None, flat=None):
    """점을 잇는 부드러운 관 (전선·연성 기판). flat=(폭, 두께) 면 납작한 띠."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(points) - 1)
    for bp, p in zip(sp.bezier_points, points):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    if flat:
        prof = bpy.data.curves.new(name + "_p", "CURVE")
        ps = prof.splines.new("POLY")
        w, t = flat
        ps.points.add(3)
        for k, (x, y) in enumerate(((-w / 2, -t / 2), (w / 2, -t / 2), (w / 2, t / 2), (-w / 2, t / 2))):
            ps.points[k].co = (x, y, 0, 1)
        ps.use_cyclic_u = True
        pob = bpy.data.objects.new(name + "_prof", prof)
        bpy.context.scene.collection.objects.link(pob)
        pob.hide_render = pob.hide_viewport = True
        cu.bevel_mode = "OBJECT"
        cu.bevel_object = pob
    else:
        cu.bevel_depth = radius
        cu.bevel_resolution = 6
    cu.resolution_u = 24
    ob = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(ob)
    if mat is not None:
        cu.materials.append(mat)
    if parent is not None:
        ob.parent = parent
    return ob


# ---------------------------------------------------------------- 재질 모음 (이어폰)
def earbud_materials():
    M = {}
    M["shell"] = add_bump(principled("shell", (0.9, 0.9, 0.885), rough=0.22, coat=0.6, coat_rough=0.08, sss=0.08,
                                     sss_radius=(1.0, 0.9, 0.8), spec=0.5), "noise", 220, 0.03, 0.002)
    M["shell_matte"] = principled("shell_m", (0.86, 0.86, 0.85), rough=0.45, sss=0.05)
    M["silicone"] = add_bump(principled("silicone", (0.78, 0.79, 0.8), rough=0.42, sss=0.6, sss_radius=(1.2, 1.0, 0.9),
                                        spec=0.35, coat=0.15, coat_rough=0.3), "noise", 90, 0.05, 0.004)
    M["mesh"] = mesh_mat("mesh", 220)
    M["chrome"] = add_bump(principled("chrome", (0.86, 0.86, 0.88), rough=0.12, metal=1.0), "lines", 300, 0.05, 0.002)
    M["darkmetal"] = principled("darkm", (0.08, 0.08, 0.09), rough=0.3, metal=1.0)
    M["gold"] = principled("gold", (1.0, 0.72, 0.38), rough=0.22, metal=1.0)
    M["copper"] = principled("copper", (0.95, 0.55, 0.35), rough=0.25, metal=1.0)
    M["pcb"] = add_bump(principled("pcb", (0.012, 0.014, 0.016), rough=0.32, coat=0.5, coat_rough=0.15), "noise", 400, 0.02, 0.001)
    M["chip"] = principled("chip", (0.025, 0.025, 0.028), rough=0.5, spec=0.4)
    M["chip_top"] = add_bump(principled("chipt", (0.035, 0.035, 0.04), rough=0.38), "noise", 600, 0.04, 0.001)
    M["ceramic"] = principled("ceramic", (0.62, 0.52, 0.38), rough=0.5)
    M["flex"] = principled("flex", (0.95, 0.5, 0.08), rough=0.3, transm=0.25, sss=0.2, sss_radius=(1, 0.5, 0.2), coat=0.4)
    M["diaphragm"] = add_bump(principled("diaph", (0.55, 0.57, 0.6), rough=0.25, metal=0.6, coat=0.5), "noise", 50, 0.08, 0.004)
    M["magnet"] = principled("magnet", (0.62, 0.63, 0.66), rough=0.3, metal=1.0)
    M["black"] = principled("blk", (0.01, 0.01, 0.012), rough=0.4)
    return M


# ---------------------------------------------------------------- 이어폰 (줄기형, 실리콘 이어팁) — 일반적인 모양, 특정 제품 아님
# 실제 비율 (mm): 머리 약 22 x 18 x 20, 줄기 길이 약 21 · 폭 7.5, 이어팁 지름 약 12.  1 단위 = 11 mm
def surface_hit(ob, origin, direction):
    """물체 안쪽 점에서 바깥 방향으로 쏴서 겉면 위치·법선을 찾음 (부품을 겉면에 딱 붙이기)."""
    # 좌표는 모두 이어폰 root 기준 (껍데기는 root 안에서 변환 없음)
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    o = Vector(origin)
    far = o + Vector(direction).normalized() * 10
    ok, loc, nor, _ = ev.ray_cast(far, (o - far).normalized())
    if not ok:
        return Vector(origin), Vector(direction).normalized()
    return loc, nor.normalized()


def extreme(ob, axis):
    """물체 꼭짓점 중 axis 방향으로 가장 먼 점."""
    me = ob.data
    best, bp = -1e9, Vector()
    for v in me.vertices:
        d = v.co.dot(axis)
        if d > best:
            best, bp = d, v.co.copy()
    return bp


def make_earbud(M, parent=None, name="bud", tip=True):
    """원점 = 머리 중심. 귀 안쪽(노즐·이어팁)은 -Y, 바깥면은 +Y, 줄기는 아래(-Z)."""
    root = empty(name, parent=parent)
    stem_rot = (0, math.radians(84), math.radians(-4))
    shell = metaball_mesh(name + "_shell", [
        {"type": "ELLIPSOID", "co": (0, 0.05, 0), "r": 1.35, "size": (1.0, 0.8, 0.92), "stiff": 2.0},
        {"type": "ELLIPSOID", "co": (0.12, -0.55, 0.1), "r": 0.7, "size": (0.9, 1.0, 0.9), "stiff": 1.6},
        {"type": "CAPSULE", "co": (-0.08, 0.12, -1.6), "r": 0.5, "size": (1.0, 1, 1), "rot": stem_rot, "stiff": 2.0},
    ], resolution=0.025, threshold=0.6, mat=M["shell"], parent=root)
    # 줄기를 약간 납작한 타원으로 (앞뒤로 눌림)
    for v in shell.data.vertices:
        if v.co.z < -0.75:
            k = min(1.0, (-0.75 - v.co.z) / 0.5)
            v.co.y = 0.12 + (v.co.y - 0.12) * (1 - 0.2 * k)
    bpy.context.view_layer.update()
    # 노즐: 귀 쪽으로 튀어나온 짧은 관
    noz_dir = Vector((0.25, -1.0, 0.12)).normalized()
    p_noz, _ = surface_hit(shell, (0.12, -0.3, 0.1), noz_dir)
    q_noz = noz_dir.to_track_quat("Z", "Y").to_euler()
    cyl(0.26, 0.34, loc=p_noz + noz_dir * 0.05, rot=q_noz, mat=M["shell"], parent=root, bevel=0.05, name=name + "_nozzle")
    cyl(0.205, 0.02, loc=p_noz + noz_dir * 0.22, rot=q_noz, mat=M["mesh"], parent=root, name=name + "_nozmesh")
    if tip:  # 실리콘 이어팁: 종 모양 (속관 + 바깥 치마)
        base = p_noz + noz_dir * 0.08
        lathe([(0.2, 0.0), (0.2, 0.46), (0.23, 0.5)], name + "_tipcore", M["silicone"], root, thickness=0.035,
              loc=base, rot=q_noz)
        lathe([(0.23, 0.5), (0.36, 0.49), (0.5, 0.4), (0.57, 0.24), (0.56, 0.08), (0.5, -0.02)], name + "_tip",
              M["silicone"], root, thickness=0.04, loc=base, rot=q_noz)
    # 바깥면 마이크 (검은 철망, 겉면에 붙임)
    out_dir = Vector((0.1, 1.0, 0.45)).normalized()
    p_out, n_out = surface_hit(shell, (0, 0, 0.1), out_dir)
    g = cyl(0.17, 0.03, loc=p_out - n_out * 0.005, rot=n_out.to_track_quat("Z", "Y").to_euler(), mat=M["mesh"], parent=root, name=name + "_outmic")
    g.scale = (1.0, 0.6, 1.0)
    # 위쪽 작은 통풍구
    v_dir = Vector((-0.3, 0.1, 1.0)).normalized()
    p_v, n_v = surface_hit(shell, (0, 0, 0), v_dir)
    cyl(0.06, 0.03, loc=p_v - n_v * 0.005, rot=n_v.to_track_quat("Z", "Y").to_euler(), mat=M["mesh"], parent=root, name=name + "_vent")
    # 줄기 끝 금속 마개 (실제 끝점에 맞춤)
    axis = Euler(stem_rot).to_matrix() @ Vector((1, 0, 0))
    tip_pt = extreme(shell, axis)
    q = (-axis).to_track_quat("Z", "Y").to_euler()
    cap = cyl(0.27, 0.09, loc=tip_pt - axis * 0.035, rot=q, mat=M["chrome"], parent=root, bevel=0.03, name=name + "_cap")
    cap.scale = (1.0, 0.82, 1.0)
    cm = cyl(0.08, 0.02, loc=tip_pt + axis * 0.012, rot=q, mat=M["mesh"], parent=root, name=name + "_capmic")
    # 줄기 앞면 압력 센서 홈 (겉면에 붙임)
    c_st = Vector((-0.08, 0.12, -1.6)) + axis * 0.2
    p_g, n_g = surface_hit(shell, c_st, (0, -1, 0))
    gr = box(0.075, 0.6, 0.012, loc=p_g - n_g * 0.002, mat=M["shell_matte"], parent=root, bevel=0.005, name=name + "_groove")
    gr.rotation_euler = n_g.to_track_quat("Z", "Y").to_euler()
    root["axis"] = tuple(axis)
    return root


# ---------------------------------------------------------------- 이어폰 속 부품 (분해도용). 각 부품은 원점 중심, XY 평면에 누운 원판 모양
def part_tip(M, parent):
    r = empty("p_tip", parent=parent)
    lathe([(0.2, 0.0), (0.2, 0.46), (0.23, 0.5)], "tipcore", M["silicone"], r, thickness=0.035, loc=(0, 0, -0.25))
    lathe([(0.23, 0.5), (0.36, 0.49), (0.5, 0.4), (0.57, 0.24), (0.56, 0.08), (0.5, -0.02)], "tipskirt", M["silicone"], r,
          thickness=0.04, loc=(0, 0, -0.25))
    return r


def part_filter(M, parent):
    r = empty("p_filter", parent=parent)
    cyl(0.3, 0.05, mat=M["mesh"], parent=r, name="filt")
    torus(0.3, 0.025, mat=M["shell"], parent=r, name="filtring")
    return r


def _mic(M, parent, name, x=0.0, y=0.0):
    """MEMS 마이크: 작은 금속 캔 + 받침 기판 + 소리 구멍."""
    r = empty(name, parent=parent)
    box(0.42, 0.32, 0.03, loc=(x, y, -0.03), mat=M["pcb"], parent=r, bevel=0.01, name=name + "_sub")
    box(0.34, 0.26, 0.11, loc=(x, y, 0.04), mat=M["chrome"], parent=r, bevel=0.012, name=name + "_can")
    cyl(0.025, 0.02, loc=(x + 0.08, y, 0.1), mat=M["black"], parent=r, name=name + "_port")
    for k in range(4):
        box(0.05, 0.04, 0.01, loc=(x - 0.17 + k * 0.0, y - 0.1 + k * 0.067, -0.012), mat=M["gold"], parent=r, name=name + f"_pad{k}")
    return r


def part_inner_mic(M, parent):
    r = empty("p_imic", parent=parent)
    _mic(M, r, "imic")
    curve_tube([(0.2, 0, -0.03), (0.45, 0.05, -0.05), (0.7, 0.0, -0.08)], name="imic_flex", mat=M["flex"], parent=r, flat=(0.16, 0.01))
    return r


def part_driver(M, parent):
    """다이내믹 드라이버(스피커): 바깥 테, 진동판(돔+주름), 구리 보이스코일, 자석."""
    r = empty("p_driver", parent=parent)
    lathe([(0.48, -0.02), (0.5, 0.02), (0.5, 0.08), (0.45, 0.1)], "drv_frame", M["darkmetal"], r, thickness=0.02)
    # 진동판: 가장자리 주름(서라운드) + 가운데 돔
    lathe([(0.45, 0.08), (0.42, 0.11), (0.38, 0.08), (0.34, 0.11), (0.3, 0.09), (0.22, 0.1), (0.12, 0.14), (0.0, 0.16)],
          "drv_diaph", M["diaphragm"], r, thickness=0.006)
    torus(0.2, 0.022, loc=(0, 0, 0.02), mat=M["copper"], parent=r, name="drv_coil")
    cyl(0.33, 0.16, loc=(0, 0, -0.1), mat=M["magnet"], parent=r, bevel=0.02, name="drv_magnet")
    cyl(0.18, 0.05, loc=(0, 0, 0.0), mat=M["chrome"], parent=r, bevel=0.01, name="drv_pole")
    for k in range(6):  # 뒤쪽 공기 구멍
        a = k * math.tau / 6
        cyl(0.03, 0.17, loc=(0.4 * math.cos(a), 0.4 * math.sin(a), -0.05), mat=M["black"], parent=r, name=f"drv_vent{k}", verts=16)
    return r


def part_board(M, parent, seed=3):
    """주 기판: 검은 기판 + 소음 처리 칩(가장 큰 칩) + 작은 부품들 + 금색 패드. 반환 (root, chip 객체)"""
    r = empty("p_board", parent=parent)
    rnd = random.Random(seed)
    # 이어폰 머리 모양에 맞춘 둥근 기판
    me_r = 0.62
    b = cyl(me_r, 0.04, mat=M["pcb"], parent=r, verts=96, bevel=0.01, name="pcb")
    b.scale = (1.0, 0.82, 1.0)
    # 소음 처리 칩 (패키지 + 윗면)
    chip = box(0.36, 0.36, 0.05, loc=(-0.08, 0.02, 0.045), mat=M["chip"], parent=r, bevel=0.012, name="dsp")
    box(0.33, 0.33, 0.004, loc=(-0.08, 0.02, 0.071), mat=M["chip_top"], parent=r, bevel=0.002, name="dsp_top")
    cyl(0.018, 0.004, loc=(-0.22, -0.12, 0.074), mat=M["darkmetal"], parent=r, name="dsp_dot", verts=16)
    # 메모리·전원 칩
    box(0.18, 0.14, 0.04, loc=(0.25, 0.16, 0.04), mat=M["chip"], parent=r, bevel=0.008, name="pmic")
    box(0.14, 0.14, 0.035, loc=(0.27, -0.16, 0.038), mat=M["chip"], parent=r, bevel=0.008, name="mem")
    # 아주 작은 부품 (저항·축전기): 베이지 몸통 + 은색 양끝
    for k in range(38):
        while True:
            x, y = rnd.uniform(-0.5, 0.5), rnd.uniform(-0.4, 0.4)
            if (x / 0.55) ** 2 + (y / 0.45) ** 2 < 1 and not (-0.3 < x < 0.14 and -0.2 < y < 0.24) and not (0.13 < x < 0.38 and -0.26 < y < 0.26):
                break
        rot = rnd.choice((0, math.pi / 2))
        L_, W_ = rnd.choice(((0.06, 0.03), (0.08, 0.04), (0.05, 0.025)))
        body = M["ceramic"] if rnd.random() < 0.6 else M["chip"]
        box(L_ * 0.6, W_, W_, loc=(x, y, 0.02 + W_ / 2), rot=(0, 0, rot), mat=body, parent=r, name=f"cmp{k}")
        for s_ in (-1, 1):
            dx, dy = (s_ * L_ * 0.4, 0) if rot == 0 else (0, s_ * L_ * 0.4)
            box(L_ * 0.2, W_ * 1.02, W_ * 1.02, loc=(x + dx, y + dy, 0.02 + W_ / 2), rot=(0, 0, rot), mat=M["chrome"], parent=r, name=f"cmpe{k}{s_}")
    # 가장자리 금색 패드·시험점
    for k in range(10):
        a = k * math.tau / 10 + 0.2
        cyl(0.03, 0.006, loc=(0.54 * math.cos(a), 0.44 * math.sin(a), 0.022), mat=M["gold"], parent=r, name=f"tp{k}", verts=24)
    # 연성 기판 꼬리
    curve_tube([(0.55, -0.1, 0.0), (0.8, -0.2, -0.05), (0.95, -0.45, -0.12)], name="board_flex", mat=M["flex"], parent=r, flat=(0.22, 0.012))
    return r, chip


def part_battery(M, parent):
    r = empty("p_batt", parent=parent)
    cyl(0.42, 0.22, mat=M["chrome"], parent=r, bevel=0.03, name="cell")
    cyl(0.33, 0.225, mat=M["chrome"], parent=r, name="cell_top")
    torus(0.36, 0.008, loc=(0, 0, 0.112), mat=M["darkmetal"], parent=r, name="cell_ring")
    box(0.12, 0.5, 0.01, loc=(0.3, -0.25, 0.115), mat=M["chrome"], parent=r, name="cell_tab")
    return r


def part_outer_mic(M, parent):
    r = empty("p_omic", parent=parent)
    _mic(M, r, "omic")
    g = cyl(0.2, 0.025, loc=(0, 0, -0.16), mat=M["mesh"], parent=r, name="omic_grill")
    g.scale = (1.0, 0.6, 1.0)
    curve_tube([(-0.2, 0, -0.03), (-0.45, -0.05, -0.05), (-0.7, 0.0, -0.08)], name="omic_flex", mat=M["flex"], parent=r, flat=(0.16, 0.01))
    return r


PART_LIST = [  # (이름, 만드는 함수) 위(귀 쪽)에서 아래(바깥)로
    ("tip", part_tip), ("filter", part_filter), ("imic", part_inner_mic), ("driver", part_driver),
    ("board", part_board), ("battery", part_battery), ("omic", part_outer_mic),
]


# ================================================================ 스마트폰 카메라 모듈 (OIS 편). 1 단위 = 1 mm, 광축 = +Z
def cam_materials():
    M = earbud_materials()
    M["lens_glass"] = principled("lensg", (0.98, 0.99, 1.0), rough=0.0, transm=1.0, ior=1.6, spec=0.6)
    b = _bsdf(M["lens_glass"])
    b.inputs["Thin Film Thickness"].default_value = 420.0   # 반사 방지 코팅: 보랏빛·초록빛 반사
    b.inputs["Thin Film IOR"].default_value = 1.38
    M["lens_inner"] = principled("lensin", (0.9, 0.95, 1.0), rough=0.02, transm=1.0, ior=1.52)
    _bsdf(M["lens_inner"]).inputs["Thin Film Thickness"].default_value = 300.0
    M["barrel"] = add_bump(principled("barrel", (0.018, 0.018, 0.02), rough=0.55, spec=0.35), "noise", 140, 0.06, 0.003)
    M["holder"] = add_bump(principled("holder", (0.04, 0.04, 0.045), rough=0.6), "noise", 90, 0.04, 0.003)
    M["ir"] = principled("ir", (0.55, 0.75, 1.0), rough=0.02, transm=0.92, ior=1.5)
    _bsdf(M["ir"]).inputs["Thin Film Thickness"].default_value = 650.0
    M["die"] = principled("die", (0.05, 0.05, 0.07), rough=0.12, metal=0.8)
    _bsdf(M["die"]).inputs["Thin Film Thickness"].default_value = 520.0   # 센서 화소면 무지갯빛
    _bsdf(M["die"]).inputs["Thin Film IOR"].default_value = 1.9
    M["die_edge"] = principled("diee", (0.3, 0.32, 0.35), rough=0.35, metal=0.7)
    M["can"] = add_bump(principled("can", (0.78, 0.78, 0.8), rough=0.28, metal=1.0), "lines", 260, 0.06, 0.002)
    M["ceramic_dark"] = principled("cerd", (0.09, 0.08, 0.075), rough=0.6)
    M["coil"] = add_bump(principled("coil", (0.95, 0.5, 0.3), rough=0.22, metal=1.0), "lines", 900, 0.25, 0.003)
    M["fr4"] = add_bump(principled("fr4", (0.03, 0.06, 0.05), rough=0.35, coat=0.6, coat_rough=0.1), "noise", 300, 0.02, 0.001)
    M["phone_glass"] = add_bump(principled("pglass", (0.035, 0.045, 0.06), rough=0.42, coat=1.0, coat_rough=0.18, spec=0.5), "noise", 30, 0.02, 0.002)
    M["phone_frame"] = add_bump(principled("pframe", (0.55, 0.56, 0.6), rough=0.22, metal=1.0), "lines", 120, 0.04, 0.002)
    M["bump_glass"] = principled("bglass", (0.02, 0.02, 0.025), rough=0.05, coat=1.0, coat_rough=0.01)
    M["ring"] = principled("ring", (0.62, 0.63, 0.67), rough=0.15, metal=1.0)
    M["flash"] = principled("flash", (1.0, 0.95, 0.8), rough=0.3, transm=0.4, sss=0.4, sss_radius=(1, 0.9, 0.6))
    M["glow_blue"] = glow("gblue", (0.3, 0.55, 1.0), 6.0)
    M["ceramic"] = add_bump(principled("ceramic2", (0.13, 0.095, 0.06), rough=0.5), "noise", 400, 0.05, 0.002)
    return M


def _ring_plate(name, outer, inner, th, z, mat, parent, square=True, verts=64):
    """가운데 둥근 구멍이 뚫린 판 (렌즈 홀더 윗면·차폐 캔 윗면)."""
    if square:
        p = box(outer, outer, th, loc=(0, 0, z), mat=mat, parent=None, bevel=min(0.25, th * 0.4), name=name)
    else:
        p = cyl(outer / 2, th, loc=(0, 0, z), mat=mat, parent=None, name=name, verts=verts)
    hole = cyl(inner, th * 4, loc=(0, 0, z), name=name + "_hole", verts=verts)
    md = p.modifiers.new("hole", "BOOLEAN")
    md.operation = "DIFFERENCE"
    md.object = hole
    md.solver = "EXACT"
    if p.modifiers.get("bv"):  # 구멍 뚫은 뒤 모서리 다듬기
        p.modifiers.move(p.modifiers.find("bv"), len(p.modifiers) - 1)
    hole.hide_render = hole.hide_viewport = True
    p.parent = parent
    hole.parent = p
    hole.location = (0, 0, 0)
    return p


def cam_lens(M, parent):
    """렌즈 통: 검은 통 + 맨 앞 유리(코팅) + 안쪽 여러 장의 렌즈 (위에서 보면 겹겹이 보임)."""
    r = empty("p_lens", parent=parent)
    lathe([(2.5, 0.0), (2.5, 2.6), (2.35, 2.75), (2.0, 3.0), (1.75, 3.05), (1.72, 2.9)], "barrel", M["barrel"], r, thickness=0.25)
    for k in range(5):  # 통 둘레 홈
        torus(2.52, 0.04, loc=(0, 0, 0.4 + k * 0.42), mat=M["barrel"], parent=r, name=f"groove{k}")
    # 맨 앞 렌즈 (볼록)
    lathe([(0.0, 2.98), (0.6, 2.95), (1.15, 2.86), (1.6, 2.72), (1.7, 2.6), (1.7, 2.45), (0.0, 2.55)], "front", M["lens_glass"], r, steps=96)
    # 안쪽 렌즈들 + 검은 간격 고리
    for k, (z, rr) in enumerate(((2.0, 1.85), (1.45, 2.0), (0.9, 2.15), (0.4, 2.25))):
        lathe([(0.0, z + 0.14), (rr * 0.6, z + 0.1), (rr, z), (rr, z - 0.1), (0.0, z - 0.04)], f"el{k}", M["lens_inner"], r, steps=64)
        torus(rr + 0.05, 0.06, loc=(0, 0, z - 0.05), mat=M["black"], parent=r, name=f"spacer{k}")
    return r


def cam_carrier(M, parent):
    """렌즈 받침(캐리어) + 옆면 자석 4개. 렌즈 통이 이 안에 꽂힘."""
    r = empty("p_carrier", parent=parent)
    _ring_plate("carrier", 7.0, 2.6, 1.6, 0.0, M["holder"], r)
    for k in range(4):
        a = k * math.pi / 2
        mg = box(4.4, 0.75, 1.3, loc=(math.cos(a) * 3.85, math.sin(a) * 3.85, 0.0), rot=(0, 0, a + math.pi / 2), mat=M["magnet"], parent=r, bevel=0.06, name=f"magnet{k}")
        # 자석 극 표시: 반쪽만 살짝 다른 색 (N/S)
        box(2.15, 0.02, 1.25, loc=(math.cos(a) * 4.24 - math.sin(a) * 1.08, math.sin(a) * 4.24 + math.cos(a) * 1.08, 0.0),
            rot=(0, 0, a + math.pi / 2), mat=M["darkmetal"], parent=r, name=f"pole{k}")
    # 모서리 스프링 선 (렌즈를 매다는 가는 선)
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        curve_tube([(math.cos(a) * 4.3, math.sin(a) * 4.3, 0.75), (math.cos(a) * 4.6, math.sin(a) * 4.6, -0.5), (math.cos(a) * 4.7, math.sin(a) * 4.7, -1.8)],
                   radius=0.035, name=f"wire{k}", mat=M["chrome"], parent=r)
    return r


def cam_coils(M, parent):
    """코일 판: 초록 기판 사각 틀 + 구리 코일 4개 + 코일 안 홀 센서 2개."""
    r = empty("p_coils", parent=parent)
    _ring_plate("coilboard", 10.0, 3.0, 0.35, 0.0, M["fr4"], r)
    for k in range(4):
        a = k * math.pi / 2
        c = empty(f"coil{k}", loc=(math.cos(a) * 3.85, math.sin(a) * 3.85, 0.28), parent=r)
        c.rotation_euler = (0, 0, a + math.pi / 2)
        for j in range(8):  # 납작한 경주로 모양으로 감긴 구리선 (두 겹)
            for lay in (0, 1):
                t_ = torus(1.0, 0.075, mat=M["coil"], parent=c, name=f"coil{k}_{j}_{lay}", seg=72)
                t_.scale = (2.05 - j * 0.12, 0.95 - j * 0.085, 1.0)
                t_.location.z = lay * 0.14
            t_.location.z = 0.0
        # 아래 금색 패드
        box(0.5, 0.3, 0.02, loc=(math.cos(a) * 4.7, math.sin(a) * 4.7, 0.19), rot=(0, 0, a), mat=M["gold"], parent=r, name=f"cpad{k}")
    hall = []
    for k in (0, 1):  # 코일 가운데 작은 검은 칩 = 홀 센서 (X, Y)
        a = k * math.pi / 2
        h = box(0.7, 0.55, 0.35, loc=(math.cos(a) * 3.85, math.sin(a) * 3.85, 0.4), rot=(0, 0, a), mat=M["chip"], parent=r, bevel=0.03, name=f"hall{k}")
        hall.append(h)
    return r


def cam_filter(M, parent):
    r = empty("p_filter", parent=parent)
    box(6.4, 5.4, 0.25, mat=M["ir"], parent=r, bevel=0.04, name="irglass")
    _f = box(7.4, 6.4, 0.3, loc=(0, 0, -0.05), mat=M["holder"], parent=r, bevel=0.05, name="irframe")
    hole = box(6.0, 5.0, 2.0, name="irframe_hole")
    md = _f.modifiers.new("h", "BOOLEAN"); md.operation = "DIFFERENCE"; md.object = hole; md.solver = "EXACT"
    hole.hide_render = hole.hide_viewport = True
    return r


def cam_sensor(M, parent):
    """이미지 센서: 세라믹 받침 + 무지갯빛 화소면 + 금선 연결 + 기판."""
    r = empty("p_sensor", parent=parent)
    box(8.4, 7.4, 0.5, loc=(0, 0, -0.25), mat=M["ceramic_dark"], parent=r, bevel=0.06, name="pkg")
    box(6.2, 4.8, 0.12, loc=(0, 0, 0.06), mat=M["die_edge"], parent=r, bevel=0.02, name="die_base")
    box(5.4, 4.0, 0.02, loc=(0, 0, 0.13), mat=M["die"], parent=r, name="die")
    for side in (-1, 1):  # 금선 (양쪽)
        for k in range(18):
            y = -2.2 + k * 4.4 / 17
            x0 = side * 3.0
            curve_tube([(x0, y, 0.12), (x0 + side * 0.35, y, 0.45), (x0 + side * 0.75, y, 0.02)], radius=0.018, name=f"bond{side}{k}", mat=M["gold"], parent=r)
            box(0.18, 0.12, 0.02, loc=(x0 + side * 0.78, y, 0.01), mat=M["gold"], parent=r, name=f"bpad{side}{k}")
    return r


def cam_board(M, parent):
    """맨 아래 기판 + 연성 기판 꼬리 + 커넥터."""
    r = empty("p_board", parent=parent)
    box(10.6, 10.6, 0.6, mat=M["fr4"], parent=r, bevel=0.08, name="mb")
    rnd = random.Random(7)
    for k in range(14):
        x, y = rnd.uniform(-4.7, 4.7), rnd.choice((-1, 1)) * rnd.uniform(4.45, 4.8)
        if rnd.random() < 0.5:
            x, y = y, x
        box(0.4, 0.2, 0.2, loc=(x, y, 0.4), rot=(0, 0, rnd.choice((0, math.pi / 2))), mat=M["ceramic"], parent=r, name=f"mcmp{k}")
    curve_tube([(0, 5.2, 0.0), (0, 8, -0.4), (0, 11.5, -1.2), (0, 14, -1.4)], name="cam_flex", mat=M["flex"], parent=r, flat=(4.2, 0.12))
    box(4.6, 2.2, 0.7, loc=(0, 14.6, -1.2), mat=M["darkmetal"], parent=r, bevel=0.08, name="conn")
    return r


def cam_can(M, parent):
    """금속 차폐 덮개 (윗면에 렌즈 구멍)."""
    r = empty("p_can", parent=parent)
    _ring_plate("can_top", 10.4, 2.85, 0.25, 2.8, M["can"], r)
    for k in range(4):
        a = k * math.pi / 2
        box(10.4, 0.2, 5.6, loc=(math.cos(a) * 5.1, math.sin(a) * 5.1, 0.12), rot=(0, 0, a + math.pi / 2), mat=M["can"], parent=r, bevel=0.06, name=f"canw{k}")
    return r


CAM_PARTS = [  # 위(빛 들어오는 쪽) → 아래
    ("can", cam_can), ("lens", cam_lens), ("carrier", cam_carrier), ("coils", cam_coils),
    ("filter", cam_filter), ("sensor", cam_sensor), ("board", cam_board),
]
CAM_Z = {"can": 3.3, "lens": 3.1, "carrier": 4.3, "coils": 2.75, "filter": 1.85, "sensor": 1.05, "board": 0.3}  # 조립 상태 높이


def make_cam_module(M, parent=None, skip=()):
    """조립된 카메라 모듈. 반환 {이름: holder}"""
    hs = {}
    for nm, fn in CAM_PARTS:
        if nm in skip:
            continue
        h = empty("cm_" + nm, loc=(0, 0, CAM_Z[nm]), parent=parent)
        fn(M, h)
        hs[nm] = h
    return hs


def rrect(w, h, r, th, loc=(0, 0, 0), mat=None, parent=None, name="rrect", edge=0.0, seg=12):
    """둥근 모서리 직사각형 판 (폰 몸체·카메라 섬). edge = 위아래 모서리 둥글기."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    pts = []
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for k in range(seg + 1):
            a = math.radians(a0 + 90 * k / seg)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    bot = [bm.verts.new((x, y, -th / 2)) for x, y in pts]
    top = [bm.verts.new((x, y, th / 2)) for x, y in pts]
    bm.faces.new(bot[::-1])
    bm.faces.new(top)
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((bot[i], bot[j], top[j], top[i]))
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    if edge:
        bv = ob.modifiers.new("bv", "BEVEL")
        bv.width = edge
        bv.segments = 5
        bv.limit_method = "ANGLE"
        bv.angle_limit = math.radians(60)
    ob.modifiers.new("wn", "WEIGHTED_NORMAL")
    ob = link(ob, parent, mat)
    return ob


# ---------------------------------------------------------------- 일반적인 스마트폰 (특정 제품 아님). 1 단위 = 1 cm
def make_phone(M, parent=None):
    r = empty("phone", parent=parent)
    W_, H_, T_ = 7.4, 15.4, 0.78
    rrect(W_, H_, 0.95, T_, mat=M["phone_frame"], parent=r, name="ph_frame", edge=0.2)
    rrect(W_ - 0.1, H_ - 0.1, 0.9, 0.03, loc=(0, 0, -T_ / 2 - 0.006), mat=M["phone_glass"], parent=r, name="ph_back", edge=0.012)
    rrect(W_ - 0.1, H_ - 0.1, 0.9, 0.03, loc=(0, 0, T_ / 2 + 0.006), mat=M["bump_glass"], parent=r, name="ph_front", edge=0.012)
    # 뒷면 카메라 섬 (뒷면 = -Z)
    bx, by = -1.75, 5.25
    rrect(3.3, 3.3, 0.8, 0.16, loc=(bx, by, -T_ / 2 - 0.08), mat=M["phone_glass"], parent=r, name="ph_bump", edge=0.06)
    for k, (dx, dy) in enumerate(((-0.72, 0.72), (-0.72, -0.72), (0.75, 0.0))):
        cx, cy = bx + dx, by + dy
        z = -T_ / 2 - 0.16
        cyl(0.62, 0.14, loc=(cx, cy, z - 0.05), mat=M["ring"], parent=r, bevel=0.03, name=f"ph_ring{k}")
        cyl(0.52, 0.02, loc=(cx, cy, z - 0.12), mat=M["bump_glass"], parent=r, name=f"ph_glass{k}")
        lens = sphere(0.36, loc=(cx, cy, z - 0.07), scale=(1, 1, 0.35), mat=M["lens_glass"], parent=r, name=f"ph_lens{k}")
        cyl(0.4, 0.02, loc=(cx, cy, z - 0.06), mat=M["black"], parent=r, name=f"ph_dark{k}")
        torus(0.3, 0.025, loc=(cx, cy, z - 0.1), mat=M["darkmetal"], parent=r, name=f"ph_in{k}")
    cyl(0.17, 0.04, loc=(bx + 0.75, by + 1.05, -T_ / 2 - 0.17), mat=M["flash"], parent=r, name="ph_flash")
    # 옆 버튼
    for k, (yy, ll) in enumerate(((3.0, 1.6), (1.0, 1.0))):
        box(0.08, ll, 0.32, loc=(W_ / 2 + 0.03, yy, 0), mat=M["phone_frame"], parent=r, bevel=0.03, name=f"ph_btn{k}")
    r["cam"] = (bx + 0.75 - 0.0, by, -T_ / 2 - 0.2)
    return r


def glow_add(name, color, strength=2.0):
    """반투명하게 더해지는 빛 (빛줄기·광선): 뒤가 비쳐 보임."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs[0].default_value = (*color, 1)
    e.inputs[1].default_value = strength
    ad = nt.nodes.new("ShaderNodeAddShader")
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(tr.outputs[0], ad.inputs[0])
    nt.links.new(e.outputs[0], ad.inputs[1])
    nt.links.new(ad.outputs[0], o.inputs[0])
    try:
        m.blend_method = "BLEND"
    except Exception:
        pass
    return m


def make_mainboard(M, parent=None, seed=11):
    """폰 주기판 조각 (초접사용): 검은 기판 + 가운데 자이로 칩 + 주변 부품. 반환 (root, 자이로 칩)"""
    r = empty("mainboard", parent=parent)
    rnd = random.Random(seed)
    box(16, 12, 0.5, loc=(0, 0, -0.25), mat=M["pcb"], parent=r, bevel=0.05, name="mbd")
    # 자이로 칩 (LGA 패키지 3 x 2.5 x 0.9 mm): 몸통 + 윗면 + 1번 핀 점
    g = box(3.0, 2.5, 0.8, loc=(0, 0, 0.42), mat=M["chip"], parent=r, bevel=0.06, name="gyro")
    box(2.9, 2.4, 0.01, loc=(0, 0, 0.825), mat=M["chip_top"], parent=r, name="gyro_top")
    cyl(0.12, 0.012, loc=(-1.15, -0.9, 0.83), mat=M["darkmetal"], parent=r, name="gyro_dot", verts=24)
    for k in range(7):  # 아래 금색 패드가 살짝 보임
        for sgn in (-1, 1):
            box(0.22, 0.32, 0.03, loc=(-1.2 + k * 0.4, sgn * 1.3, 0.02), mat=M["gold"], parent=r, name=f"gp{k}{sgn}")
    # 주변 부품: 다른 칩·저항·축전기·차폐 캔 조각
    box(4.2, 3.6, 0.9, loc=(-5.6, 2.8, 0.45), mat=M["can"], parent=r, bevel=0.08, name="shield")
    box(2.4, 2.4, 0.6, loc=(5.0, -2.6, 0.3), mat=M["chip"], parent=r, bevel=0.05, name="ic2")
    box(1.6, 1.2, 0.5, loc=(4.6, 3.0, 0.25), mat=M["chip"], parent=r, bevel=0.05, name="ic3")
    for k in range(70):
        while True:
            x, y = rnd.uniform(-7.5, 7.5), rnd.uniform(-5.6, 5.6)
            if abs(x) > 2.2 or abs(y) > 1.9:
                if not (-7.8 < x < -3.4 and 0.9 < y < 4.7) and not (3.6 < x < 6.3 and -3.9 < y < -1.3):
                    break
        rot = rnd.choice((0, math.pi / 2))
        L_, W_ = rnd.choice(((0.6, 0.3), (0.4, 0.2), (1.0, 0.5)))
        body = M["ceramic"] if rnd.random() < 0.6 else M["chip"]
        box(L_ * 0.6, W_, W_, loc=(x, y, W_ / 2), rot=(0, 0, rot), mat=body, parent=r, name=f"mc{k}")
        for s_ in (-1, 1):
            dx, dy = (s_ * L_ * 0.4, 0) if rot == 0 else (0, s_ * L_ * 0.4)
            box(L_ * 0.2, W_ * 1.02, W_ * 1.02, loc=(x + dx, y + dy, W_ / 2), rot=(0, 0, rot), mat=M["chrome"], parent=r, name=f"mce{k}{s_}")
    trace = principled("trace", (0.03, 0.034, 0.04), rough=0.25, coat=0.6, coat_rough=0.1)
    for k in range(46):  # 기판 위 배선 (살짝 솟은 선)
        x, y = rnd.uniform(-7.5, 7.5), rnd.uniform(-5.6, 5.6)
        if abs(x) < 2.3 and abs(y) < 2.0:
            continue
        horiz = rnd.random() < 0.5
        ln = rnd.uniform(1.0, 4.0)
        box(ln if horiz else 0.09, 0.09 if horiz else ln, 0.012, loc=(x, y, 0.006), mat=trace, parent=r, name=f"tr{k}")
    for k in range(26):  # 금색 비아·시험점
        x, y = rnd.uniform(-7.5, 7.5), rnd.uniform(-5.6, 5.6)
        if abs(x) > 2 or abs(y) > 1.8:
            cyl(0.12, 0.01, loc=(x, y, 0.005), mat=M["gold"], parent=r, name=f"via{k}", verts=16)
    return r, g


# ---------------------------------------------------------------- 생물(뉴런) 편: 신경세포·다전극 칩·배양 상자. 1 단위 = 약 10 µm (뉴런), 칩·상자는 cm
def pulse_mat(name, base=(0.95, 0.78, 0.62), pulse=(0.36, 0.95, 0.76), sss=0.85, speed_node=None):
    """반투명 세포 재질 + 몸체(원점)에서 바깥으로 퍼지는 전기 신호 빛.
    재질의 'phase' 값(0~)을 프레임마다 바꾸면 신호가 퍼져 나감. 물체마다 Object Info 의 Random 으로 시작점이 다름."""
    m = principled(name, base, rough=0.42, sss=sss, sss_radius=(1.0, 0.5, 0.3), coat=0.25, coat_rough=0.25, spec=0.4, transm=0.15)
    m.node_tree.nodes["Principled BSDF"].inputs["Subsurface Scale"].default_value = 0.06
    nt = m.node_tree
    b = _bsdf(m)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ln = nt.nodes.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"
    nt.links.new(tc.outputs["Object"], ln.inputs[0])
    oi = nt.nodes.new("ShaderNodeObjectInfo")
    ph = nt.nodes.new("ShaderNodeValue"); ph.name = "phase"; ph.outputs[0].default_value = 0.0
    # x = fract(dist * 0.12 - phase + rand)  → 0.9~1 구간이 밝은 띠
    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = "MULTIPLY"; m1.inputs[1].default_value = 0.12
    nt.links.new(ln.outputs["Value"], m1.inputs[0])
    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = "SUBTRACT"
    nt.links.new(m1.outputs[0], m2.inputs[0]); nt.links.new(ph.outputs[0], m2.inputs[1])
    spread = nt.nodes.new("ShaderNodeValue"); spread.name = "spread"; spread.outputs[0].default_value = 1.0
    rs = nt.nodes.new("ShaderNodeMath"); rs.operation = "MULTIPLY"
    nt.links.new(oi.outputs["Random"], rs.inputs[0]); nt.links.new(spread.outputs[0], rs.inputs[1])
    m3 = nt.nodes.new("ShaderNodeMath"); m3.operation = "ADD"
    nt.links.new(m2.outputs[0], m3.inputs[0]); nt.links.new(rs.outputs[0], m3.inputs[1])
    fr_ = nt.nodes.new("ShaderNodeMath"); fr_.operation = "FRACT"
    nt.links.new(m3.outputs[0], fr_.inputs[0])
    band = nt.nodes.new("ShaderNodeMapRange")
    band.interpolation_type = "SMOOTHERSTEP"
    band.inputs["From Min"].default_value = 0.8
    band.inputs["From Max"].default_value = 1.0
    nt.links.new(fr_.outputs[0], band.inputs["Value"])
    gain = nt.nodes.new("ShaderNodeValue"); gain.name = "gain"; gain.outputs[0].default_value = 14.0
    st = nt.nodes.new("ShaderNodeMath"); st.operation = "MULTIPLY"
    nt.links.new(band.outputs[0], st.inputs[0]); nt.links.new(gain.outputs[0], st.inputs[1])
    b.inputs["Emission Color"].default_value = (*pulse, 1)
    nt.links.new(st.outputs[0], b.inputs["Emission Strength"])
    add_bump(m, "noise", 6.0, 0.25, 0.08)
    return m


def set_phase(mats, v, gain=None, spread=None):
    for m in mats:
        if spread is not None and m.node_tree.nodes.get("spread"):
            m.node_tree.nodes["spread"].outputs[0].default_value = spread
        nd = m.node_tree.nodes.get("phase")
        if nd:
            nd.outputs[0].default_value = v
        if gain is not None and m.node_tree.nodes.get("gain"):
            m.node_tree.nodes["gain"].outputs[0].default_value = gain


def tapered_tube(points, r0, r1, name="neurite", mat=None, parent=None):
    """끝으로 갈수록 가늘어지는 부드러운 관 (가지돌기·축삭)."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    spl = cu.splines.new("BEZIER")
    spl.bezier_points.add(len(points) - 1)
    n = len(points)
    for k, (bp, p) in enumerate(zip(spl.bezier_points, points)):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = "AUTO"
        bp.radius = r0 + (r1 - r0) * (k / max(1, n - 1)) ** 0.8
    cu.bevel_depth = 1.0
    cu.bevel_resolution = 4
    cu.resolution_u = 10
    cu.use_fill_caps = True
    ob = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(ob)
    if mat is not None:
        cu.materials.append(mat)
    if parent is not None:
        ob.parent = parent
    return ob


def make_neuron(rnd, loc, mat, parent=None, name="nr", size=1.0, n_dend=6, reach=9.0, flat=0.25, axon=True):
    """신경세포 하나: 메타볼 몸체(가지 시작 부분이 매끈하게 붙음) + 가늘어지는 가지돌기·가지 + 긴 축삭.
    원점 = 몸체 가운데 (신호 빛이 여기서 퍼짐). 반환 (root, [관 물체들])"""
    root = empty(name, loc=loc, parent=parent)
    els = [{"co": (0, 0, 0), "r": 1.9 * size, "stiff": 2.0, "type": "ELLIPSOID", "size": (1.0, 0.88, 0.6)}]
    tubes = []
    a0 = rnd.uniform(0, math.tau)
    dirs = []
    for k in range(n_dend + (1 if axon else 0)):
        a = a0 + k * math.tau / (n_dend + 1) + rnd.uniform(-0.35, 0.35)
        dirs.append(a)
    for k, a in enumerate(dirs):
        is_ax = axon and k == len(dirs) - 1
        d = Vector((math.cos(a), math.sin(a), 0))
        els.append({"co": tuple(d * 1.5 * size), "r": 0.6 * size, "stiff": 1.4})
        L_ = (reach * (2.2 if is_ax else rnd.uniform(0.55, 1.0))) * size
        steps = 9 if is_ax else 6
        p = d * 1.6 * size
        pts = [tuple(p)]
        ang = a
        for s in range(steps):
            ang += rnd.uniform(-0.32, 0.32)
            p = p + Vector((math.cos(ang), math.sin(ang), 0)) * (L_ / steps)
            p.z = -0.35 * size + flat * math.sin(s * 1.3 + k) * size  # 바닥(칩)에 붙어 기어감
            pts.append(tuple(p))
        r0 = (0.2 if is_ax else 0.26) * size
        tubes.append(tapered_tube(pts, r0, 0.035 * size, name=f"{name}_d{k}", mat=mat, parent=root))
        # 곁가지
        for b_ in range(0 if is_ax else rnd.randint(1, 2)):
            j = rnd.randint(2, len(pts) - 2)
            q = Vector(pts[j])
            ang2 = ang + rnd.choice((-1, 1)) * rnd.uniform(0.6, 1.1)
            bpts = [tuple(q)]
            for s in range(4):
                ang2 += rnd.uniform(-0.3, 0.3)
                q = q + Vector((math.cos(ang2), math.sin(ang2), 0)) * (L_ * 0.12)
                q.z = -0.38 * size
                bpts.append(tuple(q))
            tubes.append(tapered_tube(bpts, 0.13 * size, 0.03 * size, name=f"{name}_b{k}{b_}", mat=mat, parent=root))
    soma = metaball_mesh(name + "_soma", els, resolution=0.08 * size, threshold=0.6, mat=mat, parent=root)
    # 몸체 안 핵 (살짝 비쳐 보임)
    sphere(0.6 * size, loc=(0.15 * size, 0.05 * size, 0.1 * size), scale=(1, 0.9, 0.7), mat=mat, parent=root, name=name + "_nuc", seg=24)
    return root, tubes + [soma]


def bio_materials():
    M = {}
    M["sub"] = add_bump(principled("substrate", (0.035, 0.04, 0.05), rough=0.25, coat=0.8, coat_rough=0.04, spec=0.6), "noise", 30, 0.04, 0.01)
    M["gold"] = add_bump(principled("pad_gold", (1.0, 0.76, 0.42), rough=0.22, metal=1.0), "noise", 80, 0.1, 0.004)
    M["trace"] = principled("trace", (0.75, 0.6, 0.4), rough=0.3, metal=1.0)
    M["glass"] = principled("glass", (0.95, 0.97, 1.0), rough=0.02, transm=1.0, ior=1.5)
    M["medium"] = principled("medium", (1.0, 0.55, 0.62), rough=0.2, transm=1.0, ior=1.33)  # 분홍 배양액
    M["shell"] = add_bump(principled("shell", (0.88, 0.89, 0.9), rough=0.35, coat=0.3, coat_rough=0.2), "noise", 120, 0.03, 0.002)
    M["dark"] = principled("dark", (0.02, 0.022, 0.026), rough=0.35, metal=0.3)
    M["metal"] = add_bump(principled("metal", (0.75, 0.76, 0.78), rough=0.28, metal=1.0), "lines", 200, 0.06, 0.003)
    M["pcb"] = add_bump(principled("pcb", (0.02, 0.06, 0.05), rough=0.3, coat=0.7, coat_rough=0.08), "noise", 90, 0.05, 0.003)
    M["tube"] = principled("tubing", (0.92, 0.92, 0.95), rough=0.08, transm=0.85, ior=1.4)
    M["led"] = glow("led", (0.36, 0.95, 0.76), 6.0)
    M["pink_glow"] = glow("pinkglow", (1.0, 0.45, 0.55), 3.0)
    return M


def make_electrode_grid(M, n=8, pitch=3.0, pad=1.1, parent=None, z=0.0, traces=True):
    """다전극 배열(MEA): 금색 정사각 패드 n×n + 바깥으로 나가는 가는 배선. 반환 {(i,j): 패드}"""
    r = empty("mea", parent=parent)
    pads = {}
    half = (n - 1) * pitch / 2
    for i in range(n):
        for j in range(n):
            x, y = -half + i * pitch, -half + j * pitch
            pads[(i, j)] = box(pad, pad, 0.06, loc=(x, y, z + 0.03), mat=M["gold"], parent=r, bevel=0.02, name=f"pad{i}_{j}")
            if traces:
                # 가장 가까운 바깥쪽으로 배선
                if abs(x) >= abs(y):
                    ex = math.copysign(half + pitch * 2.0, x)
                    box(abs(ex - x), 0.12, 0.02, loc=((ex + x) / 2, y + 0.4, z + 0.01), mat=M["trace"], parent=r, name=f"tr{i}_{j}")
                else:
                    ey = math.copysign(half + pitch * 2.0, y)
                    box(0.12, abs(ey - y), 0.02, loc=(x + 0.4, (ey + y) / 2, z + 0.01), mat=M["trace"], parent=r, name=f"tr{i}_{j}")
    return r, pads


def bloom(threshold=1.0, strength=0.6, size=0.5, kind="BLOOM"):
    """합성 단계에서 밝은 부분 번짐(빛 번짐). Blender 5 합성 노드 그룹 사용. 실패해도 렌더는 계속."""
    sc = bpy.context.scene
    try:
        ct = bpy.data.node_groups.new("bloom_comp", "CompositorNodeTree")
        ct.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        sc.compositing_node_group = ct
        try:
            sc.render.compositor_device = "CPU"
        except Exception:
            pass
        rl = ct.nodes.new("CompositorNodeRLayers")
        gl = ct.nodes.new("CompositorNodeGlare")
        go = ct.nodes.new("NodeGroupOutput")

        def setin(name, val, alt=None):
            for key in (name, alt):
                if key and key in gl.inputs:
                    try:
                        gl.inputs[key].default_value = val
                        return True
                    except Exception:
                        pass
            return False

        if "Type" in gl.inputs:
            try:
                gl.inputs["Type"].default_value = "Bloom" if kind == "BLOOM" else "Fog Glow"
            except Exception:
                pass
        else:
            try:
                gl.glare_type = kind
            except Exception:
                pass
        setin("Threshold", threshold)
        setin("Strength", strength)
        setin("Size", size)
        ct.links.new(rl.outputs["Image"], gl.inputs["Image"])
        ct.links.new(gl.outputs[0], go.inputs[0])
        return True
    except Exception as ex:
        print("[bloom] skip:", ex)
        return False
