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
    M["magnet"] = principled("magnet", (0.32, 0.33, 0.36), rough=0.35, metal=1.0)
    M["black"] = principled("blk", (0.01, 0.01, 0.012), rough=0.4)
    return M


# ---------------------------------------------------------------- 이어폰 (줄기형, 실리콘 이어팁) — 일반적인 모양, 특정 제품 아님
# 실제 비율 (mm): 머리 약 22 x 18 x 20, 줄기 길이 약 21 · 폭 7.5, 이어팁 지름 약 12.  1 단위 = 11 mm
def surface_hit(ob, origin, direction):
    """물체 안쪽 점에서 바깥 방향으로 쏴서 겉면 위치·법선을 찾음 (부품을 겉면에 딱 붙이기)."""
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    mw = ob.matrix_world
    inv = mw.inverted()
    o = inv @ Vector(origin)
    far = o + Vector(direction).normalized() * 10
    ok, loc, nor, _ = ev.ray_cast(far, (o - far).normalized())
    if not ok:
        return Vector(origin), Vector(direction).normalized()
    return mw @ loc, (mw.to_3x3() @ nor).normalized()


def extreme(ob, axis):
    """물체 꼭짓점 중 axis 방향으로 가장 먼 점."""
    me = ob.data
    best, bp = -1e9, Vector()
    for v in me.vertices:
        d = v.co.dot(axis)
        if d > best:
            best, bp = d, v.co.copy()
    return ob.matrix_world @ bp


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
