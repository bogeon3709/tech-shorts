"""머리 두 개 달린 개 쇼츠 공통 부품: 머리 이식 편 parts(홀로그램·원숭이)를 불러 쓰고, 개·강아지 형상을 더함."""
import math, random, sys, importlib.util
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
_spec = importlib.util.spec_from_file_location("hs_parts", HERE.parent / "2027-01-06_headswap" / "parts.py")
HP = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(HP)
from film import lib3d as L
import bpy
from mathutils import Vector

AP = HP.AP
sm = HP.sm; reset = HP.reset; look = HP.look; NT = HP.NT; emit_alpha = HP.emit_alpha; point = HP.point; sun = HP.sun
mb = HP.mb; _cap = HP._cap; portrait_lens = HP.portrait_lens; holo = HP.holo


def dog_body(mat, name="dbody"):
    """셰퍼드 같은 큰 개 몸통 (머리 없음). +y 가 앞. 목 끝 ≈ (0, 0.46, 0.78)."""
    return mb(name, [dict(type="ELLIPSOID", co=(0, 0.0, 0.55), r=0.42, size=(0.55, 1.15, 0.6)),
                     dict(type="ELLIPSOID", co=(0, 0.24, 0.53), r=0.32, size=(0.75, 0.85, 1.0)),
                     dict(type="ELLIPSOID", co=(0, -0.27, 0.56), r=0.28, size=(0.75, 0.85, 0.85)),
                     _cap((0, 0.28, 0.6), (0, 0.44, 0.76), 0.14),
                     _cap((-0.1, 0.3, 0.46), (-0.1, 0.33, 0.06), 0.07), _cap((0.1, 0.3, 0.46), (0.1, 0.33, 0.06), 0.07),
                     _cap((-0.1, -0.28, 0.5), (-0.11, -0.4, 0.27), 0.09), _cap((0.1, -0.28, 0.5), (0.11, -0.4, 0.27), 0.09),
                     _cap((-0.11, -0.4, 0.27), (-0.1, -0.32, 0.06), 0.06), _cap((0.11, -0.4, 0.27), (0.1, -0.32, 0.06), 0.06),
                     _cap((-0.1, 0.33, 0.04), (-0.1, 0.4, 0.03), 0.06), _cap((0.1, 0.33, 0.04), (0.1, 0.4, 0.03), 0.06),
                     _cap((-0.1, -0.32, 0.04), (-0.1, -0.26, 0.03), 0.06), _cap((0.1, -0.32, 0.04), (0.1, -0.26, 0.03), 0.06),
                     _cap((0, -0.42, 0.62), (0, -0.66, 0.42), 0.05)],
              res=0.008, thr=0.6, mat=mat)


def dog_head(mat, eye_mat, name="dhead", k=1.0, floppy=False):
    """개 머리 (원점 = 목 이음 자리, +y 가 얼굴 앞). 아래턱은 따로 → 하품. 반환 (머리, 아래턱 회전축, 눈 2개)."""
    ear = (_cap((-0.08 * k, 0.0, 0.1 * k), (-0.1 * k, 0.01 * k, 0.02 * k), 0.04 * k),
           _cap((0.08 * k, 0.0, 0.1 * k), (0.1 * k, 0.01 * k, 0.02 * k), 0.04 * k)) if floppy else \
          (_cap((-0.055 * k, -0.02 * k, 0.13 * k), (-0.07 * k, -0.03 * k, 0.2 * k), 0.045 * k),
           _cap((0.055 * k, -0.02 * k, 0.13 * k), (0.07 * k, -0.03 * k, 0.2 * k), 0.045 * k))
    h = mb(name, [dict(type="ELLIPSOID", co=(0, 0.0, 0.08 * k), r=0.16 * k, size=(0.85, 1.0, 0.85)),
                  _cap((0, 0.06 * k, 0.06 * k), (0, 0.18 * k, 0.035 * k), 0.075 * k),
                  _cap((0, -0.02 * k, 0.0), (0, -0.05 * k, -0.1 * k), 0.12 * k), *ear],
           res=0.004 * k, thr=0.6, mat=mat)
    hinge = L.empty(name + "_hinge", loc=(0, 0.06 * k, 0.02 * k)); hinge.parent = h
    jaw = mb(name + "_jaw", [_cap((0, 0.0, 0.0), (0, 0.11 * k, -0.005 * k), 0.045 * k)], res=0.004 * k, thr=0.6, mat=mat)
    jaw.parent = hinge
    eyes = []
    for sx in (-1, 1):
        e = L.sphere(0.012 * k, loc=(sx * 0.045 * k, 0.1 * k, 0.1 * k), mat=eye_mat, name="eye", seg=14); e.parent = h
        eyes.append(e)
    return h, hinge, eyes


def puppy_part(mat, name="pchest"):
    """강아지 가슴 + 앞다리 두 개 (원점 = 목 아래, 머리는 따로)."""
    return mb(name, [dict(type="ELLIPSOID", co=(0, 0.0, -0.07), r=0.13, size=(0.9, 0.9, 1.1)),
                     _cap((-0.045, 0.03, -0.1), (-0.055, 0.08, -0.28), 0.035), _cap((0.045, 0.03, -0.1), (0.055, 0.08, -0.28), 0.035),
                     _cap((-0.055, 0.08, -0.28), (-0.055, 0.12, -0.29), 0.03), _cap((0.055, 0.08, -0.28), (0.055, 0.12, -0.29), 0.03)],
              res=0.004, thr=0.6, mat=mat)


def lab_floor(name="floor"):
    """반사되는 검은 격자 바닥 (머리 이식 편 홀로그램 장면과 같은 느낌)."""
    fl = NT(name)
    tc = fl.n("ShaderNodeTexCoord")
    br = fl.n("ShaderNodeTexBrick", Scale=3.0); br.inputs["Mortar Size"].default_value = 0.01
    br.inputs["Color1"].default_value = (0.01, 0.012, 0.015, 1); br.inputs["Color2"].default_value = (0.012, 0.014, 0.018, 1); br.inputs["Mortar"].default_value = (0.1, 0.35, 0.5, 1)
    fl.l(tc.outputs["Object"], br.inputs["Vector"])
    pb = fl.n("ShaderNodeBsdfPrincipled", Roughness=0.12, Metallic=0.6); fl.l(br.outputs["Color"], pb.inputs["Base Color"])
    em = fl.n("ShaderNodeEmission", Strength=0.6); fl.l(br.outputs["Fac"], em.inputs["Strength"]); em.inputs["Color"].default_value = (0.1, 0.4, 0.6, 1)
    ad = fl.n("ShaderNodeAddShader"); fl.l(pb.outputs[0], ad.inputs[0]); fl.l(em.outputs[0], ad.inputs[1]); fl.l(ad.outputs[0], fl.out.inputs[0])
    return L.box(12, 12, 0.02, loc=(0, 0, -0.01), mat=fl.m, name=name)


def dust(n, box, rnd, color=(0.6, 0.85, 1.0), size=(0.0008, 0.002)):
    m = L.glow("dust", color, 3.0)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1.0)
    dp = bpy.context.object; dp.data.materials.append(m); dp.hide_render = True
    out = []
    for k in range(n):
        o = bpy.data.objects.new("d", dp.data); bpy.context.collection.objects.link(o)
        o.scale = (rnd.uniform(*size),) * 3; o.visible_shadow = False
        out.append((o, Vector((rnd.uniform(-box[0], box[0]), rnd.uniform(-box[1], box[1]), rnd.uniform(0, box[2]))), rnd.uniform(0, 6)))
    return out


def two_head_dog(hb, hp, eye_m, name="tw"):
    """홀로그램 두 머리 개: 큰 개(주황) + 목 오른쪽에 붙은 강아지(파랑). 반환 dict."""
    body = dog_body(hb.m, name + "body")
    big_root = L.empty(name + "big", loc=(0, 0.47, 0.8))
    big, bjaw, beyes = dog_head(hb.m, eye_m, name + "bh", 1.0, False); big.parent = big_root
    big.rotation_euler = (-0.2, 0, 0)
    pup_root = L.empty(name + "pup", loc=(0.2, 0.42, 0.74))
    pup_root.rotation_euler = (0, -0.5, -0.6)
    pc = puppy_part(hp.m, name + "pc"); pc.parent = pup_root
    ph_root = L.empty(name + "phr", loc=(0, 0.01, 0.0)); ph_root.parent = pup_root
    ph, pjaw, peyes = dog_head(hp.m, eye_m, name + "ph", 0.8, True); ph.parent = ph_root
    seam = L.torus(0.07, 0.003, loc=(0, 0, -0.01), mat=L.glow(name + "seam", (1.0, 0.85, 0.6), 5.0), name="seam")
    seam.parent = pup_root; seam.rotation_euler = (0.3, 0, 0)
    for o in (body, big, ph, pc):
        o.visible_shadow = False
    return dict(body=body, big_root=big_root, big=big, bjaw=bjaw, beyes=beyes, pup_root=pup_root, ph_root=ph_root, pjaw=pjaw, peyes=peyes)


monkey_head = HP.monkey_head
monkey_body = HP.monkey_body
