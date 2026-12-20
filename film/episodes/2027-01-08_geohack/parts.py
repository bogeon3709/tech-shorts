"""지구 개조 롱폼 공통 부품: 핵 편 parts(하늘·바다·지형·연기)를 불러 쓰고, 얼음 재질·구름·비·비행기·배를 더함."""
import math, random, sys, importlib.util
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
_spec = importlib.util.spec_from_file_location("nk_parts", HERE.parent / "2026-12-24_nuke" / "parts.py")
NP = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(NP)
from film import lib3d as L
import bpy
import numpy as np
from mathutils import Vector

sm = NP.sm; reset = NP.reset; look = NP.look; NT = NP.NT; sun = NP.sun; point = NP.point
portrait_lens = NP.portrait_lens; day_sky = NP.day_sky; ocean = NP.ocean; heightfield = NP.heightfield
set_heights = NP.set_heights; fbm = NP.fbm; smoke_volume = NP.smoke_volume; fireball_mat = NP.fireball_mat
emit_alpha = NP.emit_alpha; earth = NP.earth; space_world = NP.space_world


def ice_mat(name="ice", tint=(0.75, 0.9, 1.0), pulp=0.0, k=1.0):
    """푸르스름한 얼음: 반투명(서브서피스) + 금 간 무늬 범프. pulp>0 이면 나무 펄프가 섞인 누런 파이크리트."""
    nt = NT(name)
    tc = nt.n("ShaderNodeTexCoord")
    vo = nt.n("ShaderNodeTexVoronoi", Scale=6.0 * k); vo.feature = "DISTANCE_TO_EDGE"; nt.l(tc.outputs["Object"], vo.inputs["Vector"])
    nz = nt.n("ShaderNodeTexNoise", Scale=14.0 * k, Detail=8.0); nt.l(tc.outputs["Object"], nz.inputs["Vector"])
    crack = nt.mr(vo.outputs["Distance"], 0.0, 0.015, 0.6, 0.0)
    col = nt.n("ShaderNodeMix", _data_type="RGBA"); nt.l(nz.outputs["Fac"], col.inputs[0])
    base = tuple(c * (1 - pulp) + p * pulp for c, p in zip(tint, (0.62, 0.5, 0.34)))
    col.inputs[6].default_value = (*base, 1); col.inputs[7].default_value = (*[min(1, c * 1.15) for c in base], 1)
    wh = nt.n("ShaderNodeMix", _data_type="RGBA"); nt.l(crack, wh.inputs[0]); nt.l(col.outputs[2], wh.inputs[6]); wh.inputs[7].default_value = (0.95, 0.98, 1.0, 1)
    pb = nt.n("ShaderNodeBsdfPrincipled", Roughness=0.18 + 0.4 * pulp)
    nt.l(wh.outputs[2], pb.inputs["Base Color"])
    pb.inputs["Subsurface Weight"].default_value = 0.6 * (1 - pulp) + 0.15
    pb.inputs["Subsurface Radius"].default_value = (0.4, 0.8, 1.4)
    try:
        pb.inputs["Subsurface Scale"].default_value = 0.5 / k
    except Exception:
        pass
    pb.inputs["Coat Weight"].default_value = 0.4 * (1 - pulp)
    bp = nt.n("ShaderNodeBump", Strength=0.35, Distance=0.05 / k); nt.l(nt.math("ADD", crack, nt.math("MULTIPLY", nz.outputs["Fac"], 0.4)), bp.inputs["Height"])
    nt.l(bp.outputs[0], pb.inputs["Normal"])
    nt.l(pb.outputs[0], nt.out.inputs[0])
    return nt


def cloud_volume(name="cloud", density=1.2, scale=1.6, color=(0.95, 0.95, 0.97), dark=0.0, aniso=0.5):
    """뭉게구름 부피 (물체 좌표 −1~1 안, 위가 둥글고 아래가 평평). 'dens' 농도, 'mp' 흐름, 'dk' 아래쪽 어두움."""
    nt = NT(name)
    tc = nt.n("ShaderNodeTexCoord")
    mp = nt.n("ShaderNodeMapping", "mp"); nt.l(tc.outputs["Object"], mp.inputs[0])
    nz = nt.n("ShaderNodeTexNoise", "nz", Scale=scale, Detail=6.0, Roughness=0.6); nt.l(mp.outputs[0], nz.inputs["Vector"])
    ln = nt.n("ShaderNodeVectorMath", _operation="LENGTH"); nt.l(tc.outputs["Object"], ln.inputs[0])
    sep = nt.n("ShaderNodeSeparateXYZ"); nt.l(tc.outputs["Object"], sep.inputs[0])
    flat = nt.mr(sep.outputs["Z"], -0.75, -0.55, 0.0, 1.0)
    edge = nt.math("SUBTRACT", nt.math("ADD", nt.math("MULTIPLY", nz.outputs["Fac"], 1.2), 0.05), ln.outputs["Value"])
    d = nt.math("MULTIPLY", nt.mr(edge, 0.0, 0.05, 0.0, 1.0, "SMOOTHSTEP"), flat)
    dens = nt.n("ShaderNodeMath", "dens", _operation="MULTIPLY"); dens.inputs[1].default_value = density; nt.l(d, dens.inputs[0])
    pv = nt.n("ShaderNodeVolumePrincipled", Color=(*color, 1)); pv.inputs["Anisotropy"].default_value = aniso
    low = nt.mr(sep.outputs["Z"], 0.2, -0.6, 0.0, 1.0)
    dk = nt.n("ShaderNodeMath", "dk", _operation="MULTIPLY"); dk.inputs[1].default_value = dark; nt.l(low, dk.inputs[0])
    ab = nt.n("ShaderNodeMix", _data_type="RGBA"); nt.l(dk.outputs[0], ab.inputs[0])
    ab.inputs[6].default_value = (0.0, 0.0, 0.0, 1); ab.inputs[7].default_value = (0.3, 0.32, 0.36, 1)
    nt.l(ab.outputs[2], pv.inputs["Absorption Color"])
    nt.l(dens.outputs[0], pv.inputs["Density"])
    try:
        nt.m.cycles.volume_step_rate = 4.0
    except Exception:
        pass
    nt.l(pv.outputs[0], nt.out.inputs["Volume"])
    return nt


def rain(n, box, center, rnd, color=(0.7, 0.75, 0.8), strength=0.4, length=0.6, width=0.006, tilt=(0.15, 0.0)):
    """빗줄기: 가늘고 긴 상자 n 개 (발광 조금). 반환 리스트 (obj, 기준 위치, 속도)."""
    m = L.glow("rain", color, strength)
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    proto = bpy.context.object; proto.data.materials.append(m); proto.hide_render = True
    out = []
    for k in range(n):
        o = bpy.data.objects.new("r", proto.data); bpy.context.collection.objects.link(o)
        o.scale = (width, width, length); o.visible_shadow = False
        o.rotation_euler = (tilt[1], tilt[0], 0)
        p = Vector((center[0] + rnd.uniform(-box[0], box[0]), center[1] + rnd.uniform(-box[1], box[1]), center[2] + rnd.uniform(0, box[2])))
        out.append((o, p, rnd.uniform(0.8, 1.2)))
    return out, proto


def plane_c130(mat_body=None, mat_glass=None, name="c130", scale=1.0):
    """4발 프로펠러 수송기 (C-130 느낌, 상표·표식 없음). 원점 = 동체 중심, +y 앞. 길이 약 30m. 반환 (root, props)."""
    body = mat_body or L.principled(name + "_b", (0.35, 0.38, 0.33), metal=0.4, rough=0.5)
    glass = mat_glass or L.principled(name + "_g", (0.02, 0.03, 0.04), metal=0.2, rough=0.05)
    root = L.empty(name)
    parts = []
    parts.append(L.cyl(2.2, 24, loc=(0, 0, 0), rot=(math.pi / 2, 0, 0), mat=body, name="fus", verts=32))
    nose = L.sphere(2.2, loc=(0, 12, 0), mat=body, name="nose", seg=32); nose.scale = (1, 1.6, 0.95); parts.append(nose)
    parts.append(L.box(3.0, 0.6, 0.9, loc=(0, 13.8, 0.9), mat=glass, name="cockpit"))
    tail = L.box(2.6, 8, 2.2, loc=(0, -14, 0.9), rot=(-0.22, 0, 0), mat=body, name="tailcone"); parts.append(tail)
    parts.append(L.box(40, 4.2, 0.45, loc=(0, 1.5, 1.8), mat=body, name="wing"))
    parts.append(L.box(0.5, 4.5, 7, loc=(0, -17, 4.5), rot=(-0.25, 0, 0), mat=body, name="fin"))
    parts.append(L.box(15, 3, 0.35, loc=(0, -17.5, 1.6), mat=body, name="hstab"))
    props = []
    pm = L.principled(name + "_p", (0.05, 0.05, 0.05), rough=0.4)
    for x in (-13, -6.5, 6.5, 13):
        parts.append(L.cyl(0.9, 5, loc=(x, 3.5, 1.5), rot=(math.pi / 2, 0, 0), mat=body, name="nac", verts=20))
        hub = L.empty("hub", loc=(x, 6.2, 1.5))
        for k in range(4):
            b = L.box(0.35, 0.08, 2.1, loc=(0, 0, 1.05), mat=pm, name="blade"); b.parent = hub
            b.rotation_euler = (0, 0, 0)
            b.location = (math.sin(k * math.pi / 2) * 1.05, 0, math.cos(k * math.pi / 2) * 1.05)
            b.rotation_euler = (0, k * math.pi / 2, 0)
        disc = L.cyl(2.2, 0.02, loc=(0, 0, 0), rot=(math.pi / 2, 0, 0), mat=L.principled(name + "_pd", (0.1, 0.1, 0.1), rough=0.5), name="pdisc", verts=32)
        disc.parent = hub; disc.hide_render = True
        props.append(hub); parts.append(hub)
    for p in parts:
        p.parent = root
    root.scale = (scale,) * 3
    return root, props


def fighter(mat=None, name="ftr", scale=1.0):
    """2차대전 단발 전투기 실루엣 (원점 중심, +y 앞, 길이 약 9m)."""
    m = mat or L.principled(name + "_m", (0.25, 0.28, 0.3), metal=0.5, rough=0.4)
    root = L.empty(name)
    ps = [L.cyl(0.55, 8, loc=(0, 0, 0), rot=(math.pi / 2, 0, 0), mat=m, name="f", verts=16),
          L.box(11, 1.6, 0.18, loc=(0, 0.8, -0.2), mat=m, name="w"),
          L.box(3.6, 1.0, 0.12, loc=(0, -3.6, 0.1), mat=m, name="h"),
          L.box(0.12, 1.2, 1.4, loc=(0, -3.7, 0.7), mat=m, name="v")]
    for p in ps:
        p.parent = root
    root.scale = (scale,) * 3
    return root


def cargo_ship(mat=None, name="ship", L_=140.0):
    """2차대전 화물선 (원점 = 수면 위 중심, +y 앞)."""
    hull = mat or L.principled(name + "_h", (0.03, 0.03, 0.035), metal=0.5, rough=0.5)
    sup = L.principled(name + "_s", (0.55, 0.55, 0.52), rough=0.6)
    root = L.empty(name)
    ps = [L.box(L_ * 0.13, L_, 14, loc=(0, 0, -2), mat=hull, name="hull"),
          L.box(L_ * 0.11, L_ * 0.18, 10, loc=(0, -L_ * 0.12, 10), mat=sup, name="bridge"),
          L.cyl(2.5, 10, loc=(0, -L_ * 0.25, 16), mat=hull, name="stack", verts=16)]
    bow = L.box(L_ * 0.13, L_ * 0.14, 14, loc=(0, L_ * 0.55, -2), rot=(0, 0, math.pi / 4), mat=hull, name="bow"); bow.scale = (0.7, 0.7, 1)
    ps.append(bow)
    for k in range(4):
        ps.append(L.box(L_ * 0.1, L_ * 0.1, 4, loc=(0, L_ * (0.32 - k * 0.14), 7), mat=L.principled(f"{name}c{k}", (0.3 + 0.1 * (k % 2), 0.22, 0.15), rough=0.7), name="cargo"))
    for p in ps:
        p.parent = root
    return root


def storm_ocean(size=500.0, repeat=8, res=12, wave=3.0, chop=1.6, wind=20.0, name="sea", far=True, seed=1):
    """블렌더 바다(Ocean 수정자) 큰 파도 + 하얀 거품. 원점 중심 (size*repeat) 정사각. 'oc' 수정자 time 으로 움직임.
    far=True 면 멀리 수평선까지 잔잔한 바다 판을 하나 더 깔아 줌."""
    bpy.ops.mesh.primitive_plane_add(size=1.0)
    o = bpy.context.object; o.name = name
    m = o.modifiers.new("oc", "OCEAN")
    m.geometry_mode = "GENERATE"; m.spatial_size = int(size); m.resolution = res
    m.repeat_x = repeat; m.repeat_y = repeat; m.wave_scale = wave; m.choppiness = chop; m.wind_velocity = wind
    m.random_seed = seed
    m.use_foam = True; m.foam_layer_name = "foam"; m.foam_coverage = 0.05
    m.use_normals = True
    m.viewport_resolution = res
    tot = size * repeat
    o.location = (-tot / 2, -tot / 2, 0)
    nt = NT(name + "_m")
    at = nt.n("ShaderNodeAttribute"); at.attribute_name = "foam"
    fm = nt.mr(at.outputs["Fac"], 0.97, 1.0, 0.0, 0.6)
    nz = nt.n("ShaderNodeTexNoise", Scale=0.08, Detail=6.0); tc = nt.n("ShaderNodeTexCoord"); nt.l(tc.outputs["Object"], nz.inputs["Vector"])
    fm2 = nt.math("MULTIPLY", fm, nt.mr(nz.outputs["Fac"], 0.35, 0.65, 0.3, 1.0))
    water = nt.n("ShaderNodeBsdfPrincipled", Roughness=0.05); water.inputs["Base Color"].default_value = (0.004, 0.02, 0.03, 1)
    water.inputs["Transmission Weight"].default_value = 0.0
    water.inputs["Subsurface Weight"].default_value = 0.0
    foam = nt.n("ShaderNodeBsdfPrincipled", Roughness=0.7); foam.inputs["Base Color"].default_value = (0.85, 0.9, 0.93, 1)
    mix = nt.n("ShaderNodeMixShader"); nt.l(fm2, mix.inputs[0]); nt.l(water.outputs[0], mix.inputs[1]); nt.l(foam.outputs[0], mix.inputs[2])
    nt.l(mix.outputs[0], nt.out.inputs[0])
    o.data.materials.append(nt.m)
    bpy.ops.object.shade_smooth()
    farp = None
    if far:
        farp = L.box(200000, 200000, 0.01, loc=(0, 0, -14.0), mat=L.principled(name + "_far", (0.004, 0.02, 0.03), rough=0.08), name=name + "_far")
    return o, m


def ship_hull(length, width, height, mat, name="hull", bow=0.22, stern=0.06, z0=0.0, flare=0.12):
    """배 모양 덩어리 (위에서 보면 뾰족한 뱃머리, 둥근 고물). +y 가 앞. 바닥 z0, 높이 height. 아래로 갈수록 조금 좁아짐(flare)."""
    import bmesh
    n = 48
    pts = []
    for i in range(n + 1):
        u = i / n                       # 0 = 고물, 1 = 뱃머리
        y = -length / 2 + u * length
        if u > 1 - bow:
            w = (1 - u) / bow
            w = math.sqrt(max(0.0, w)) * 0.98 + 0.02
        elif u < stern:
            w = math.sqrt(max(0.0, u / stern)) * 0.6 + 0.4
        else:
            w = 1.0
        pts.append((y, w * width / 2))
    bm = bmesh.new()
    rings = []
    for zf in (0.0, 0.35, 1.0):
        sc = 1.0 - flare * (1 - zf)
        ring = [bm.verts.new((x * sc, y, z0 + zf * height)) for (y, x) in pts] + [bm.verts.new((-x * sc, y, z0 + zf * height)) for (y, x) in reversed(pts)]
        rings.append(ring)
    for a, b in zip(rings[:-1], rings[1:]):
        m = len(a)
        for i in range(m):
            bm.faces.new((a[i], a[(i + 1) % m], b[(i + 1) % m], b[i]))
    bm.faces.new(rings[-1]); bm.faces.new(list(reversed(rings[0])))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    o.data.materials.append(mat)
    return o
