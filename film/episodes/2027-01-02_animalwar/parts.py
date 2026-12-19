"""동물 무기 롱폼 공통 부품. 핵 편(2026-12-24_nuke/parts.py)의 하늘·지형·노드 도우미를 그대로 가져와 쓰고, 동물(비둘기·박쥐·고양이·돌고래)을 더함."""
import math, random, sys, importlib.util
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
_spec = importlib.util.spec_from_file_location("nuke_parts", HERE.parent / "2026-12-24_nuke" / "parts.py")
NP = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(NP)
from film import lib3d as L
import bpy
import numpy as np
from mathutils import Vector, Euler

sm = NP.sm; reset = NP.reset; look = NP.look; NT = NP.NT; emit_alpha = NP.emit_alpha; night_sky = NP.night_sky; day_sky = NP.day_sky
sun = NP.sun; point = NP.point; fbm = NP.fbm; heightfield = NP.heightfield; set_heights = NP.set_heights; ocean = NP.ocean
smoke_volume = NP.smoke_volume; fireball_mat = NP.fireball_mat; person = NP.person; portrait_lens = NP.portrait_lens; _cap = NP._cap
space_world = NP.space_world


def mb(name, els, res=0.01, thr=0.6, mat=None):
    return L.metaball_mesh(name, els, resolution=res, threshold=thr, mat=mat)


# ---------------------------------------------------------------- 비둘기
def pigeon_mats():
    nt = NT("pigeon")
    tc = nt.n("ShaderNodeTexCoord")
    sep = nt.n("ShaderNodeSeparateXYZ"); nt.l(tc.outputs["Object"], sep.inputs[0])
    # 몸 = 청회색, 목(z 0.16~0.26) = 초록·보라 무지개빛, 날개 = 짙은 줄 두 개
    lw = nt.n("ShaderNodeLayerWeight", Blend=0.4)
    irid = nt.n("ShaderNodeValToRGB"); nt.l(lw.outputs["Facing"], irid.inputs[0])
    irid.color_ramp.elements[0].color = (0.05, 0.35, 0.18, 1); irid.color_ramp.elements[1].color = (0.35, 0.08, 0.4, 1)
    neck = nt.math("MULTIPLY", nt.mr(sep.outputs["Z"], 0.15, 0.19), nt.mr(sep.outputs["Z"], 0.26, 0.22))
    body = (0.27, 0.29, 0.34, 1)
    nz = nt.n("ShaderNodeTexNoise", Scale=60.0, Detail=6.0); nt.l(tc.outputs["Object"], nz.inputs["Vector"])
    b1 = nt.n("ShaderNodeMix", _data_type="RGBA"); nt.l(nt.mr(nz.outputs["Fac"], 0.3, 0.7, 0.0, 0.25), b1.inputs[0])
    b1.inputs[6].default_value = body; b1.inputs[7].default_value = (0.5, 0.52, 0.56, 1)
    # 날개 위 검은 줄 (x 바깥쪽, y 뒤쪽)
    stripe = nt.n("ShaderNodeMath", _operation="SINE"); nt.l(nt.math("MULTIPLY", sep.outputs["Y"], 95.0), stripe.inputs[0])
    st = nt.math("MULTIPLY", nt.mr(stripe.outputs[0], 0.7, 0.9), nt.math("MULTIPLY", nt.mr(nt.math("ABSOLUTE", sep.outputs["X"]), 0.055, 0.075), nt.math("MULTIPLY", nt.mr(sep.outputs["Y"], 0.02, -0.02), nt.mr(sep.outputs["Y"], -0.12, -0.08))))
    b2 = nt.n("ShaderNodeMix", _data_type="RGBA"); nt.l(st, b2.inputs[0]); nt.l(b1.outputs[2], b2.inputs[6]); b2.inputs[7].default_value = (0.04, 0.04, 0.05, 1)
    b3 = nt.n("ShaderNodeMix", _data_type="RGBA"); nt.l(neck, b3.inputs[0]); nt.l(b2.outputs[2], b3.inputs[6]); nt.l(irid.outputs[0], b3.inputs[7])
    pb = nt.n("ShaderNodeBsdfPrincipled", Roughness=0.55); nt.l(b3.outputs[2], pb.inputs["Base Color"])
    pb.inputs["Sheen Weight"].default_value = 0.6; pb.inputs["Sheen Roughness"].default_value = 0.4
    nt.l(nt.math("MULTIPLY", neck, 0.6), pb.inputs["Specular IOR Level"])
    # 깃털 결
    mp = nt.n("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.0, 0.55, 1.0); nt.l(tc.outputs["Object"], mp.inputs[0])
    fv = nt.n("ShaderNodeTexVoronoi", Scale=85.0); nt.l(mp.outputs[0], fv.inputs["Vector"])
    edge = nt.mr(fv.outputs["Distance"], 0.25, 0.5)
    bp = nt.n("ShaderNodeBump", Strength=0.35, Distance=0.0015); nt.l(edge, bp.inputs["Height"]); nt.l(bp.outputs[0], pb.inputs["Normal"])
    dk = nt.n("ShaderNodeMix", _data_type="RGBA", _blend_type="MULTIPLY"); nt.l(nt.math("MULTIPLY", edge, 0.35), dk.inputs[0])
    nt.l(b3.outputs[2], dk.inputs[6]); dk.inputs[7].default_value = (0.5, 0.5, 0.55, 1)
    nt.l(dk.outputs[2], pb.inputs["Base Color"])
    nt.l(pb.outputs[0], nt.out.inputs[0])
    beak = L.principled("beak", (0.08, 0.07, 0.07), rough=0.4)
    cere = L.principled("cere", (0.9, 0.88, 0.85), rough=0.7)
    eye = L.principled("eye", (0.9, 0.35, 0.05), rough=0.05, coat=1.0)
    feet = L.principled("feet", (0.6, 0.15, 0.15), rough=0.6)
    return dict(body=nt.m, beak=beak, cere=cere, eye=eye, feet=feet)


def pigeon(loc=(0, 0, 0), rot=0.0, mats=None, name="pigeon", scale=1.0):
    """비둘기(몸 길이 약 0.32m). 반환: (뿌리 빈 객체, 머리 빈 객체 — x축으로 돌리면 쪼기)."""
    M = mats or pigeon_mats()
    root = L.empty(name, loc=loc); root.rotation_euler = (0, 0, rot); root.scale = (scale,) * 3
    tilt = L.empty(name + "_tilt", loc=(0, 0, -0.035)); tilt.parent = root; tilt.rotation_euler = (0.18, 0, 0)   # 몸을 앞으로 세움
    body = mb(name + "_b", [
        dict(type="ELLIPSOID", co=(0, 0.01, 0.11), r=0.12, size=(0.64, 0.9, 0.72)),   # 몸통
        dict(type="ELLIPSOID", co=(0, 0.06, 0.135), r=0.1, size=(0.72, 0.7, 0.85)),     # 불룩한 가슴
        NP._cap((0, -0.05, 0.12), (0, -0.14, 0.1), 0.05),                            # 꼬리 쪽
        dict(type="ELLIPSOID", co=(0, -0.17, 0.097), r=0.07, size=(0.55, 1.4, 0.12)),   # 꼬리깃
        NP._cap((0, 0.085, 0.165), (0, 0.095, 0.225), 0.055),                           # 목
    ] + [dict(type="ELLIPSOID", co=(s * 0.05, -0.04, 0.145), r=0.095, size=(0.22, 1.35, 0.5)) for s in (-1, 1)],  # 접은 날개
        res=0.005, thr=0.6, mat=M["body"])
    body.parent = tilt
    head = L.empty(name + "_head", loc=(0, 0.095, 0.225)); head.parent = tilt
    hd = mb(name + "_h", [dict(co=(0, 0.02, 0.03), r=0.062), dict(type="ELLIPSOID", co=(0, 0.042, 0.026), r=0.05, size=(0.75, 1.0, 0.8))], res=0.004, thr=0.6, mat=M["body"])
    hd.parent = head
    L.lathe([(0.0, 0.0), (0.009, 0.0), (0.006, 0.014), (0.002, 0.026), (0.0, 0.029)], name="beak", mat=M["beak"], parent=head, steps=16,
            loc=(0, 0.068, 0.02), rot=(-math.pi / 2 + 0.35, 0, 0))
    L.sphere(0.009, loc=(0, 0.069, 0.03), scale=(1.1, 0.8, 0.6), mat=M["cere"], parent=head, name="cere", seg=12)
    for s in (-1, 1):
        L.sphere(0.0075, loc=(s * 0.021, 0.05, 0.04), mat=M["eye"], parent=head, name="eye", seg=12)
        for k in (-1, 0, 1):
            L.curve_tube([(s * 0.03, 0.0, 0.03), (s * 0.032 + k * 0.01, 0.02, 0.0), (s * 0.032 + k * 0.02, 0.045, -0.005)], radius=0.004, mat=M["feet"], name="toe", parent=root)
    return root, head


# ---------------------------------------------------------------- 박쥐 (날갯짓 프레임 여러 장)
def bat_mesh(phase, name="bat"):
    """멕시코 자유꼬리박쥐 비슷한 실루엣. phase 0~1 날갯짓. 몸 길이 ~0.1, 날개폭 ~0.3 (단위 m)."""
    a = math.sin(phase * 2 * math.pi)
    verts, faces = [], []
    # 날개: 팔·손가락 뼈를 따라 막 (반쪽씩)
    for s in (-1, 1):
        base = len(verts)
        up = 0.09 * a
        sh = Vector((s * 0.015, 0.01, 0.0))
        el = Vector((s * 0.06, 0.02, up * 0.5))
        wr = Vector((s * 0.1, 0.005, up))
        tips = [Vector((s * 0.16, -0.01, up * 1.3)), Vector((s * 0.14, -0.05, up * 1.1)), Vector((s * 0.1, -0.075, up * 0.8)), Vector((s * 0.05, -0.065, up * 0.35))]
        tail = Vector((s * 0.008, -0.06, 0.0))
        pts = [sh, el, wr] + tips + [tail]
        verts += [tuple(p) for p in pts]
        # 부채꼴 막: 손목에서 끝점들로
        faces += [(base + 0, base + 1, base + 2, base + 6, base + 7) if s > 0 else (base + 7, base + 6, base + 2, base + 1, base + 0)]
        for k in range(3):
            f = (base + 2, base + 3 + k, base + 4 + k)
            faces.append(f if s > 0 else f[::-1])
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    return o


def bat_proto(mats, phase, name):
    """박쥐 한 마리(몸 + 날개막) → 하나의 메시로 합친 객체 (인스턴스용)."""
    wing = bat_mesh(phase, name + "_w")
    sol = wing.modifiers.new("s", "SOLIDIFY"); sol.thickness = 0.002
    sub = wing.modifiers.new("sub", "SUBSURF"); sub.levels = 1; sub.render_levels = 2
    wing.data.materials.append(mats["wing"])
    body = mb(name + "_b", [dict(type="ELLIPSOID", co=(0, -0.01, 0), r=0.03, size=(0.6, 1.4, 0.6)), dict(co=(0, 0.03, 0.004), r=0.018),
                            dict(type="ELLIPSOID", co=(-0.008, 0.035, 0.016), r=0.012, size=(0.5, 0.4, 1.2)), dict(type="ELLIPSOID", co=(0.008, 0.035, 0.016), r=0.012, size=(0.5, 0.4, 1.2))],
              res=0.003, thr=0.6, mat=mats["fur"])
    for o in (wing, body):
        bpy.context.view_layer.objects.active = o
        o.select_set(True)
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = wing
    for m_ in list(wing.modifiers):
        bpy.ops.object.modifier_apply(modifier=m_.name)
    wing.select_set(True); body.select_set(True); bpy.context.view_layer.objects.active = body
    bpy.ops.object.join()
    body.name = name
    return body


def bat_mats():
    wing = L.principled("batwing", (0.08, 0.06, 0.055), rough=0.6, sss=0.0)
    b = wing.node_tree.nodes["Principled BSDF"]
    b.inputs["Transmission Weight"].default_value = 0.0
    try:
        b.inputs["Subsurface Weight"].default_value = 0.3; b.inputs["Subsurface Radius"].default_value = (0.02, 0.005, 0.003)
    except Exception:
        pass
    fur = L.add_bump(L.principled("batfur", (0.16, 0.11, 0.08), rough=0.9), "noise", 400, 0.5, 0.001)
    return dict(wing=wing, fur=fur)


# ---------------------------------------------------------------- 돌고래
def dolphin(mat=None, name="dolphin"):
    """큰돌고래 (길이 약 2.6m, +y 앞). 위 짙은 회색, 배 밝은 회색. 꼬리 휘기는 반환한 꼬리 빈 객체(armature 대신 단순 메시 변형)."""
    prof = [(0.0, -1.3), (0.06, -1.22), (0.12, -1.0), (0.2, -0.7), (0.3, -0.3), (0.36, 0.05), (0.35, 0.35), (0.3, 0.65), (0.24, 0.85), (0.17, 1.0), (0.09, 1.12), (0.06, 1.25), (0.04, 1.32), (0.0, 1.36)]
    o = L.lathe(prof, name=name, mat=mat, steps=48)
    o.rotation_euler = (-math.pi / 2, 0, 0)
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.transform_apply(rotation=True)
    o.select_set(False)
    # 세로로 살짝 납작 + 이마(멜론) 볼록
    for v in o.data.vertices:
        p = v.co
        p.x *= 0.85
        if p.y > 0.9:
            p.z += 0.04 * (1 - abs(p.x) / 0.2) if p.z > 0 else 0
    o.data.update()
    sub = o.modifiers.new("s", "SUBSURF"); sub.levels = 1; sub.render_levels = 2
    bpy.ops.object.shade_smooth()
    fin_m = mat
    # 등지느러미
    me = bpy.data.meshes.new("dfin"); me.from_pydata([(0, -0.2, 0.3), (0, 0.25, 0.3), (0, -0.25, 0.68), (0, -0.05, 0.36)], [], [(0, 1, 3), (3, 1, 2), (0, 3, 2)]); me.update()
    fo = bpy.data.objects.new("dorsal", me); bpy.context.collection.objects.link(fo); fo.parent = o
    s1 = fo.modifiers.new("so", "SOLIDIFY"); s1.thickness = 0.04; s1.offset = 0
    s2 = fo.modifiers.new("sub", "SUBSURF"); s2.levels = 2; s2.render_levels = 2
    me.materials.append(fin_m)
    # 가슴지느러미
    for s in (-1, 1):
        me2 = bpy.data.meshes.new("pfin"); me2.from_pydata([(s * 0.25, 0.5, -0.12), (s * 0.27, 0.3, -0.15), (s * 0.6, 0.15, -0.32)], [], [(0, 1, 2) if s > 0 else (2, 1, 0)]); me2.update()
        po = bpy.data.objects.new("pec", me2); bpy.context.collection.objects.link(po); po.parent = o
        a = po.modifiers.new("so", "SOLIDIFY"); a.thickness = 0.03; a.offset = 0
        b_ = po.modifiers.new("sub", "SUBSURF"); b_.levels = 2; b_.render_levels = 2
        me2.materials.append(fin_m)
    # 꼬리지느러미 (꼬리 빈 객체에)
    tail = L.empty(name + "_tail", loc=(0, -1.25, 0)); tail.parent = o
    me3 = bpy.data.meshes.new("fluke")
    me3.from_pydata([(0, 0.08, 0), (0.42, -0.2, 0), (0.3, -0.28, 0), (0, -0.12, 0), (-0.3, -0.28, 0), (-0.42, -0.2, 0)], [], [(0, 1, 2, 3), (0, 3, 4, 5)]); me3.update()
    fl = bpy.data.objects.new("fluke", me3); bpy.context.collection.objects.link(fl); fl.parent = tail
    a = fl.modifiers.new("so", "SOLIDIFY"); a.thickness = 0.04; a.offset = 0
    b_ = fl.modifiers.new("sub", "SUBSURF"); b_.levels = 2; b_.render_levels = 2
    me3.materials.append(fin_m)
    # 눈
    eye = L.principled("deye", (0.01, 0.01, 0.01), rough=0.05, coat=1.0)
    for s in (-1, 1):
        L.sphere(0.018, loc=(s * 0.16, 0.95, 0.02), mat=eye, parent=o, name="eye", seg=12)
    return o, tail


def dolphin_mat():
    nt = NT("dolphin")
    tc = nt.n("ShaderNodeTexCoord")
    sep = nt.n("ShaderNodeSeparateXYZ"); nt.l(tc.outputs["Object"], sep.inputs[0])
    nz = nt.n("ShaderNodeTexNoise", Scale=3.0, Detail=4.0); nt.l(tc.outputs["Object"], nz.inputs["Vector"])
    k = nt.mr(nt.math("ADD", sep.outputs["Z"], nt.math("MULTIPLY", nz.outputs["Fac"], 0.08)), -0.12, 0.05)
    c = nt.n("ShaderNodeMix", _data_type="RGBA"); nt.l(k, c.inputs[0])
    c.inputs[6].default_value = (0.62, 0.64, 0.66, 1); c.inputs[7].default_value = (0.16, 0.18, 0.21, 1)
    pb = nt.n("ShaderNodeBsdfPrincipled", Roughness=0.28); nt.l(c.outputs[2], pb.inputs["Base Color"])
    pb.inputs["Coat Weight"].default_value = 0.4
    nt.l(pb.outputs[0], nt.out.inputs[0])
    return nt.m


# ---------------------------------------------------------------- 고양이
def _catfur(name, lo, hi):
    nt = NT(name)
    tc = nt.n("ShaderNodeTexCoord")
    sep = nt.n("ShaderNodeSeparateXYZ"); nt.l(tc.outputs["Object"], sep.inputs[0])
    # 회색 등 + 흰 배·가슴·발 (z 낮을수록 흰색), 회색 얼룩 줄무늬
    nz = nt.n("ShaderNodeTexNoise", Scale=9.0, Detail=5.0); nt.l(tc.outputs["Object"], nz.inputs["Vector"])
    belly = nt.mr(nt.math("ADD", sep.outputs["Z"], nt.math("MULTIPLY", nz.outputs["Fac"], 0.05)), lo, hi)
    stripe = nt.n("ShaderNodeTexWave", Scale=6.0, Distortion=6.0, Detail=3.0); nt.l(tc.outputs["Object"], stripe.inputs["Vector"])
    grey = nt.n("ShaderNodeMix", _data_type="RGBA"); nt.l(nt.mr(stripe.outputs["Fac"], 0.3, 0.8, 0.0, 0.6), grey.inputs[0])
    grey.inputs[6].default_value = (0.22, 0.22, 0.23, 1); grey.inputs[7].default_value = (0.05, 0.05, 0.055, 1)
    c = nt.n("ShaderNodeMix", _data_type="RGBA"); nt.l(belly, c.inputs[0]); c.inputs[6].default_value = (0.85, 0.84, 0.8, 1); nt.l(grey.outputs[2], c.inputs[7])
    hb = nt.n("ShaderNodeBsdfHairPrincipled")
    try:
        hb.parametrization = "COLOR"
    except Exception:
        pass
    nt.l(c.outputs[2], hb.inputs["Color"]); hb.inputs["Roughness"].default_value = 0.35
    pb = nt.n("ShaderNodeBsdfPrincipled", Roughness=0.7); nt.l(c.outputs[2], pb.inputs["Base Color"])
    # 털(곡선)은 머리카락 셰이더, 몸 표면은 일반 셰이더
    info = nt.n("ShaderNodeHairInfo")
    mx = nt.n("ShaderNodeMixShader"); nt.l(info.outputs["Is Strand"], mx.inputs[0]); nt.l(pb.outputs[0], mx.inputs[1]); nt.l(hb.outputs[0], mx.inputs[2])
    nt.l(mx.outputs[0], nt.out.inputs[0])
    return nt.m


def cat_mats():
    fur = _catfur("catfur", 0.12, 0.17)
    furd = _catfur("catfur_d", -5.0, -4.9)
    eye = L.principled("cateye", (0.55, 0.6, 0.15), rough=0.02, coat=1.0)
    pupil = L.principled("pupil", (0.0, 0.0, 0.0), rough=0.05)
    nose = L.principled("catnose", (0.6, 0.35, 0.35), rough=0.5)
    return dict(fur=fur, fur_d=furd, eye=eye, pupil=pupil, nose=nose)


def add_fur(o, mat, count=40000, length=0.018, children=6):
    ps = o.modifiers.new("fur", "PARTICLE_SYSTEM").particle_system.settings
    ps.type = "HAIR"; ps.count = count; ps.hair_length = length; ps.use_advanced_hair = False
    ps.child_type = "INTERPOLATED"; ps.rendered_child_count = children
    ps.roughness_2 = 0.03; ps.roughness_endpoint = 0.005
    try:
        ps.root_radius = 1.0; ps.tip_radius = 0.1; ps.radius_scale = 0.0012
    except Exception:
        pass
    return ps


def cat(mats=None, name="cat", fur=True, fur_n=14000):
    """고양이 (몸 길이 ~0.45m, +y 앞). 반환: 뿌리, 다리 4개 [(빈 객체, 앞/뒤, 좌/우)], 꼬리 빈 객체, 머리 빈 객체."""
    M = mats or cat_mats()
    root = L.empty(name)
    body = mb(name + "_b", [
        dict(type="ELLIPSOID", co=(0, -0.02, 0.2), r=0.15, size=(0.6, 1.25, 0.62)),
        dict(type="ELLIPSOID", co=(0, 0.12, 0.215), r=0.1, size=(0.8, 0.9, 0.85)),   # 가슴
        dict(type="ELLIPSOID", co=(0, -0.13, 0.2), r=0.1, size=(0.85, 0.9, 0.85)),   # 엉덩이
        NP._cap((0, 0.16, 0.24), (0, 0.2, 0.28), 0.07),                              # 목
    ], res=0.008, thr=0.6, mat=M["fur"])
    body.parent = root
    head = L.empty(name + "_head", loc=(0, 0.22, 0.3)); head.parent = root
    hd = mb(name + "_h", [dict(type="ELLIPSOID", co=(0, 0.02, 0.0), r=0.09, size=(1.05, 0.95, 0.88)),
                          dict(type="ELLIPSOID", co=(0, 0.075, -0.018), r=0.045, size=(1.0, 0.8, 0.7)),     # 주둥이
                          dict(type="ELLIPSOID", co=(-0.035, 0.0, 0.06), r=0.035, size=(0.7, 0.35, 1.3)),  # 귀
                          dict(type="ELLIPSOID", co=(0.035, 0.0, 0.06), r=0.035, size=(0.7, 0.35, 1.3))], res=0.005, thr=0.6, mat=M["fur"])
    hd.parent = head
    for s in (-1, 1):
        L.sphere(0.013, loc=(s * 0.028, 0.068, 0.012), scale=(1, 0.7, 1), mat=M["eye"], parent=head, name="eye", seg=16)
        L.sphere(0.0135, loc=(s * 0.028, 0.0695, 0.012), scale=(0.25, 0.6, 0.95), mat=M["pupil"], parent=head, name="pupil", seg=12)
        for k in range(3):
            L.curve_tube([(s * 0.025, 0.1, -0.02 + k * 0.004), (s * 0.08, 0.11, -0.025 + k * 0.012)], radius=0.0006, mat=L.principled("whisker", (0.9, 0.9, 0.9), rough=0.3), name="whisker", parent=head)
    L.sphere(0.007, loc=(0, 0.11, -0.005), scale=(1.2, 0.7, 0.8), mat=M["nose"], parent=head, name="nose", seg=10)
    legs = []
    for fy, fb in ((0.11, 1), (-0.13, -1)):
        for s in (-1, 1):
            hip = L.empty("hip", loc=(s * 0.045, fy, 0.2)); hip.parent = root
            lg = mb(name + "_leg", [NP._cap((0, 0, 0), (0, 0.01 * fb, -0.1), 0.038), NP._cap((0, 0.01 * fb, -0.1), (0, 0.0, -0.185), 0.026),
                                    dict(type="ELLIPSOID", co=(0, 0.012, -0.19), r=0.03, size=(0.8, 1.2, 0.5))], res=0.005, thr=0.6, mat=M["fur"])
            lg.parent = hip
            legs.append((hip, fb, s, lg))
    tail = L.empty(name + "_tail", loc=(0, -0.2, 0.24)); tail.parent = root
    tl = mb(name + "_t", [NP._cap((0, 0, 0), (0, -0.12, 0.1), 0.024), NP._cap((0, -0.12, 0.1), (0, -0.16, 0.25), 0.021)], res=0.006, thr=0.6, mat=M["fur_d"])
    tl.parent = tail
    if fur:
        add_fur(body, M["fur"], fur_n, 0.014); add_fur(hd, M["fur"], fur_n // 4, 0.008); add_fur(tl, M["fur_d"], fur_n // 6, 0.016)
        for _, _, _, lg in legs:
            add_fur(lg, M["fur"], fur_n // 10, 0.008)
    return root, legs, tail, head, dict(body=body, head=hd, tail=tl)


def walk(legs, tail, head, root, f, speed=1.0, base_z=0.0):
    """간단한 걸음: 대각선 다리끼리 같이."""
    ph = f * 0.14 * speed
    for hip, fb, s, lg in legs:
        o = 0.0 if (fb > 0) == (s > 0) else math.pi
        hip.rotation_euler = (0.45 * math.sin(ph + o), 0, 0)
    tail.rotation_euler = (0.25 * math.sin(ph * 0.5), 0, 0.3 * math.sin(ph * 0.3))
    head.rotation_euler = (0.04 * math.sin(ph * 2), 0, 0.08 * math.sin(f * 0.02))
    root.location.z = base_z + 0.006 * abs(math.sin(ph))
