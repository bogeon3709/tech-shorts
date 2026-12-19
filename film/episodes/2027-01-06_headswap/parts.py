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
    """붉은털원숭이 머리 (~0.12m): 둥근 머리 + 튀어나온 주둥이 + 눈두덩 + 귀. +y 가 얼굴 앞. 반환 (객체, 눈 2개)."""
    o = mb(name, [dict(type="ELLIPSOID", co=(0, 0, 0.06), r=0.075, size=(0.95, 1.0, 0.95)),
                  dict(type="ELLIPSOID", co=(0, 0.06, 0.03), r=0.05, size=(0.9, 0.9, 0.75)),     # 주둥이
                  _cap((-0.035, 0.055, 0.075), (0.035, 0.055, 0.075), 0.022),                     # 눈두덩
                  dict(type="ELLIPSOID", co=(-0.072, 0.0, 0.07), r=0.025, size=(0.4, 0.9, 1.1)),
                  dict(type="ELLIPSOID", co=(0.072, 0.0, 0.07), r=0.025, size=(0.4, 0.9, 1.1)),
                  _cap((0, -0.01, 0.0), (0, -0.02, -0.06), 0.045)],                               # 목
           res=0.004, thr=0.6, mat=mat)
    eyes = []
    for s in (-1, 1):
        e = L.sphere(0.012, loc=(s * 0.025, 0.07, 0.065), mat=eye_mat, name="eye", seg=16); e.parent = o
        eyes.append(e)
    return o, eyes


def monkey_body(mat, name="mbody"):
    """앉은 원숭이 몸통 (머리 없음, 목 아래). 목 끝 = (0,0,0.32)."""
    return mb(name, [dict(type="ELLIPSOID", co=(0, 0, 0.2), r=0.13, size=(0.75, 0.6, 1.0)),
                     _cap((0, 0, 0.27), (0, 0.0, 0.33), 0.05),
                     _cap((-0.09, 0.0, 0.27), (-0.12, 0.06, 0.1), 0.035), _cap((0.09, 0.0, 0.27), (0.12, 0.06, 0.1), 0.035),
                     _cap((-0.12, 0.06, 0.1), (-0.1, 0.12, 0.02), 0.03), _cap((0.12, 0.06, 0.1), (0.1, 0.12, 0.02), 0.03),
                     _cap((-0.06, 0.02, 0.08), (-0.08, 0.14, 0.03), 0.045), _cap((0.06, 0.02, 0.08), (0.08, 0.14, 0.03), 0.045),
                     _cap((0, -0.08, 0.06), (0, -0.2, 0.02), 0.02)],
              res=0.006, thr=0.6, mat=mat)
