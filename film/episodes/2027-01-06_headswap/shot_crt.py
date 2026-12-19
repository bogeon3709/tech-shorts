"""1970년대 모니터 (본편): 어둠 속 둥근 브라운관 화면 초접사. 초록 뇌파(위)와 심장 박동(아래)이 빛 잔상을 남기며 흘러감. 유리 표면의 주사선·반사,
주변의 다이얼·스위치. 200 무렵 뇌파가 갑자기 크게 출렁(깨어남), 600 부터 박동이 느려지다 680 에 일직선(멈춤). 카메라: 화면 쪽으로 아주 천천히 다가가며 옆으로 흐름. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm
from film import lib3d as L
from mathutils import Vector
import bpy

ANCHORS = []
N = 160


def build(s):
    P.reset(s)
    P.look(exposure=0.2, bloom=0.8)
    F = 720
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.0, 0.0, 0.0, 1)
    case = L.add_bump(L.principled("case", (0.55, 0.52, 0.45), rough=0.5), "noise", 30, 0.3, 0.002)
    dark = L.principled("bezel", (0.03, 0.03, 0.03), rough=0.4)
    L.box(0.7, 0.5, 0.55, loc=(0, -0.25, 0), mat=case, name="case", bevel=0.03)
    L.box(0.5, 0.02, 0.4, loc=(0, 0.005, 0.03), mat=dark, name="bezel", bevel=0.01)
    # 화면 유리 (살짝 볼록) + 주사선 발광 바탕
    scr = P.NT("glass")
    tc = scr.n("ShaderNodeTexCoord"); sep = scr.n("ShaderNodeSeparateXYZ"); scr.l(tc.outputs["Object"], sep.inputs[0])
    sn = scr.n("ShaderNodeMath", _operation="SINE"); scr.l(scr.math("MULTIPLY", sep.outputs["Z"], 900.0), sn.inputs[0])
    em = scr.n("ShaderNodeEmission", Color=(0.05, 0.25, 0.1, 1)); scr.l(scr.mr(sn.outputs[0], -1, 1, 0.08, 0.2), em.inputs["Strength"])
    gl = scr.n("ShaderNodeBsdfGlossy", Roughness=0.05); ad = scr.n("ShaderNodeAddShader"); scr.l(em.outputs[0], ad.inputs[0]); scr.l(gl.outputs[0], ad.inputs[1]); scr.l(ad.outputs[0], scr.out.inputs[0])
    sph = L.sphere(1.0, loc=(0, -0.9, 0.03), mat=scr.m, name="screen", seg=64); sph.scale = (0.24, 0.92, 0.19)
    # 파형 두 줄 (점들을 이은 관, 매 프레임 갱신)
    tr_m = L.glow("trace", (0.3, 1.0, 0.45), 18.0)
    curves = []
    for k in range(2):
        cd = bpy.data.curves.new(f"wave{k}", "CURVE"); cd.dimensions = "3D"; cd.bevel_depth = 0.0016
        sp = cd.splines.new("POLY"); sp.points.add(N - 1)
        o = bpy.data.objects.new(f"wave{k}", cd); bpy.context.collection.objects.link(o); cd.materials.append(tr_m)
        curves.append(sp)
    # 다이얼·스위치
    knob = L.principled("knob", (0.05, 0.05, 0.05), rough=0.35)
    chrome = L.principled("chrome", (0.8, 0.8, 0.8), metal=1.0, rough=0.15)
    for k in range(4):
        L.cyl(0.025, 0.03, loc=(-0.18 + k * 0.12, 0.02, -0.22), rot=(math.pi / 2, 0, 0), mat=knob, name="knob", verts=20)
        L.cyl(0.004, 0.035, loc=(-0.18 + k * 0.12, 0.03, -0.205), rot=(math.pi / 2, 0, 0), mat=chrome, name="pointer", verts=8)
    lamp = L.glow("pilot", (1.0, 0.2, 0.1), 8.0)
    L.sphere(0.008, loc=(0.24, 0.02, -0.22), mat=lamp, name="pilot", seg=10)
    rim = L.area("rim", (0.8, 0.6, 0.6), (0, 0, 0), 30, 0.6, (0.6, 0.7, 1.0)); rim.visible_camera = False; rim.visible_glossy = False
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=60, fstop=2.4, focus=0.5)
    cam.data.clip_start = 0.005
    P.portrait_lens(cam, s, 0.8)

    def eeg(x, f):
        wake = sm((f - 200) / 15)
        amp = 0.01 + 0.035 * wake * (0.7 + 0.3 * math.sin(f * 0.05))
        return amp * (math.sin(x * 60 + f * 0.4) * 0.6 + math.sin(x * 137 + f * 0.9) * 0.3 + math.sin(x * 313 - f * 1.3) * 0.2)

    def ecg(x, f):
        slow = 1.0 + 2.0 * sm((f - 600) / 80)
        if f > 680:
            return 0.0
        ph = ((x * 4.0 + f * 0.035 / slow) % 1.0)
        return 0.06 * math.exp(-((ph - 0.5) / 0.015) ** 2) - 0.015 * math.exp(-((ph - 0.56) / 0.03) ** 2) + 0.012 * math.exp(-((ph - 0.75) / 0.05) ** 2)

    def update(f):
        t = f / (F - 1)
        for k, spl in enumerate(curves):
            for i in range(N):
                x = -0.2 + 0.4 * i / (N - 1)
                y = (eeg(x, f) + 0.09) if k == 0 else (ecg(x, f) - 0.07)
                spl.points[i].co = (x, 0.03, y + 0.03, 1)
        lamp.node_tree.nodes["Emission"].inputs["Strength"].default_value = 8.0 if (int(f) // 15) % 2 == 0 else 1.0
        cp = Vector((0.18 - 0.25 * t, 0.75 - 0.2 * sm(t), 0.08 - 0.04 * t))
        tg = Vector((0.02 - 0.04 * t, 0.0, 0.03))
        L.aim(cam, cp, tg)
        cam.data.dof.focus_distance = (cp - tg).length
    return lambda f: update(f * 719.0 / max(1, s["frames"] - 1))
