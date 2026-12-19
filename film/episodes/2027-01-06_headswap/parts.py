"""머리 이식 쇼츠 공통 부품: 동물 무기 편 parts(→ 핵 편 parts)를 불러 쓰고, 홀로그램 재질·원숭이·사람 형상을 더함."""
import math, random, sys, importlib.util
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
_spec = importlib.util.spec_from_file_location("aw_parts", HERE.parent / "2027-01-02_animalwar" / "parts.py")
AP = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(AP)
from film import lib3d as L
import bpy
from mathutils import Vector

sm = AP.sm; reset = AP.reset; look = AP.look; NT = AP.NT; emit_alpha = AP.emit_alpha; point = AP.point; sun = AP.sun
mb = AP.mb; _cap = AP._cap; portrait_lens = AP.portrait_lens; fbm = AP.fbm


def holo(name, color, strength=2.0, scan=True):
    """홀로그램: 가장자리 빛 + 가로 주사선. 'em' 세기, 'sc' 주사선 위치(W)."""
    def alpha(nt):
        lw = nt.n("ShaderNodeLayerWeight", Blend=0.5)
        a = nt.math("POWER", lw.outputs["Facing"], 1.5)
        if not scan:
            return a
        tc = nt.n("ShaderNodeTexCoord")
        sep = nt.n("ShaderNodeSeparateXYZ"); nt.l(tc.outputs["Object"], sep.inputs[0])
        w = nt.n("ShaderNodeMath", "sc", _operation="ADD"); nt.l(sep.outputs["Z"], w.inputs[0]); w.inputs[1].default_value = 0.0
        sn = nt.n("ShaderNodeMath", _operation="SINE"); nt.l(nt.math("MULTIPLY", w.outputs[0], 160.0), sn.inputs[0])
        lines = nt.mr(sn.outputs[0], 0.6, 1.0, 0.0, 0.6)
        return nt.math("ADD", nt.math("MULTIPLY", a, 0.85), nt.math("MULTIPLY", lines, 0.25))
    return emit_alpha(name, color, strength, alpha)


def monkey_head(mat, eye_mat, name="mhead"):
    """붉은털원숭이 머리: 둥근 머리 + 튀어나온 주둥이 + 눈두덩 + 귀. +y 가 얼굴 앞. 반환 (객체, 눈 2개)."""
    o = mb(name, [dict(type="ELLIPSOID", co=(0, 0, 0.065), r=0.12, size=(0.95, 0.95, 0.95)),
                  dict(type="ELLIPSOID", co=(0, 0.06, 0.03), r=0.085, size=(0.85, 0.85, 0.7)),     # 주둥이
                  _cap((-0.032, 0.058, 0.08), (0.032, 0.058, 0.08), 0.04),                         # 눈두덩
                  dict(type="ELLIPSOID", co=(-0.07, 0.0, 0.075), r=0.05, size=(0.35, 0.8, 1.0)),
                  dict(type="ELLIPSOID", co=(0.07, 0.0, 0.075), r=0.05, size=(0.35, 0.8, 1.0)),
                  _cap((0, -0.005, 0.0), (0, -0.01, -0.05), 0.075)],
           res=0.0035, thr=0.6, mat=mat)
    eyes = []
    for s_ in (-1, 1):
        e = L.sphere(0.011, loc=(s_ * 0.024, 0.074, 0.066), mat=eye_mat, name="eye", seg=16); e.parent = o
        eyes.append(e)
    return o, eyes


def monkey_body(mat, name="mbody"):
    """웅크려 앉은 원숭이 몸통 (머리 없음). 목 끝 = (0,0,0.33)."""
    return mb(name, [dict(type="ELLIPSOID", co=(0, -0.01, 0.19), r=0.24, size=(0.72, 0.6, 1.0)),
                     dict(type="ELLIPSOID", co=(0, 0.0, 0.08), r=0.2, size=(0.85, 0.7, 0.55)),
                     _cap((-0.09, 0.0, 0.28), (0.09, 0.0, 0.28), 0.08),
                     _cap((0, 0, 0.27), (0, 0.0, 0.335), 0.08),
                     _cap((-0.1, 0.01, 0.27), (-0.13, 0.07, 0.13), 0.06), _cap((0.1, 0.01, 0.27), (0.13, 0.07, 0.13), 0.06),
                     _cap((-0.13, 0.07, 0.13), (-0.08, 0.14, 0.05), 0.05), _cap((0.13, 0.07, 0.13), (0.08, 0.14, 0.05), 0.05),
                     _cap((-0.07, 0.02, 0.07), (-0.11, 0.15, 0.04), 0.07), _cap((0.07, 0.02, 0.07), (0.11, 0.15, 0.04), 0.07),
                     _cap((0, -0.08, 0.05), (0.05, -0.22, 0.015), 0.03)],
              res=0.005, thr=0.6, mat=mat)
