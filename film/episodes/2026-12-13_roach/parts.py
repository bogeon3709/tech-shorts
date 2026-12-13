"""사이보그 바퀴벌레 편 공통: 마다가스카르 바퀴벌레(일반 생물 모형, 단위 1 = 1cm, 몸길이 약 6, +X 가 머리 쪽)와
전자 배낭(초록 회로기판·칩·배터리·LED·꽁무니로 가는 전선), 선택: 배 위 얇은 태양전지 필름. 걸음은 삼각 보행."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import bpy
from mathutils import Vector
from film import lib3d as L


def setup_look(bloom=True):
    c = bpy.context.scene.cycles
    c.max_bounces = 6; c.glossy_bounces = 3; c.diffuse_bounces = 2; c.transmission_bounces = 3; c.transparent_max_bounces = 6
    try:
        bpy.context.scene.view_settings.look = "AgX - Punchy"
    except Exception:
        pass
    if bloom:
        L.bloom(threshold=1.1, strength=0.5, size=0.5)


def chitin(name="chitin", col=(0.11, 0.045, 0.02)):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; pb = nt.nodes["Principled BSDF"]
    pb.inputs["Base Color"].default_value = (*col, 1)
    pb.inputs["Roughness"].default_value = 0.35
    pb.inputs["Coat Weight"].default_value = 1.0; pb.inputs["Coat Roughness"].default_value = 0.06
    pb.inputs["Subsurface Weight"].default_value = 0.15; pb.inputs["Subsurface Radius"].default_value = (0.6, 0.25, 0.1)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 18; nz.inputs["Detail"].default_value = 8
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (col[0] * 0.6, col[1] * 0.6, col[2] * 0.6, 1); cr.color_ramp.elements[1].color = (col[0] * 1.8, col[1] * 1.6, col[2] * 1.4, 1)
    nt.links.new(nz.outputs["Fac"], cr.inputs[0]); nt.links.new(cr.outputs[0], pb.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.2; bp.inputs["Distance"].default_value = 0.01
    vor = nt.nodes.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 60
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    nt.links.new(vor.outputs["Distance"], bp.inputs["Height"]); nt.links.new(bp.outputs[0], pb.inputs["Normal"])
    return m


def tapered(pts, r0, r1, name, mat, parent=None):
    return L.tapered_tube(pts, r0, r1, name=name, mat=mat, parent=parent)


def make_roach(name="roach", pack=True, solar=False, seed=1):
    rnd = random.Random(seed)
    ch = chitin(name + "_ch")
    chl = chitin(name + "_chl", col=(0.32, 0.17, 0.08))
    root = L.empty(name)
    body = L.empty(name + "_body", parent=root, loc=(0, 0, 0.55))
    # 머리방패(앞가슴등판)
    pro = L.sphere(1.0, loc=(1.9, 0, 0.05), mat=ch, parent=body, name=name + "_pro", seg=64); pro.scale = (0.85, 1.15, 0.45)
    rim = L.sphere(1.0, loc=(2.05, 0, 0.0), mat=chl, parent=body, name=name + "_rim", seg=48); rim.scale = (0.7, 1.08, 0.3)
    head = L.sphere(0.42, loc=(2.55, 0, -0.18), mat=ch, parent=body, name=name + "_head", seg=32); head.scale = (0.8, 1.0, 0.8)
    eyes = L.principled(name + "_eye", (0.02, 0.02, 0.02), rough=0.1, coat=1.0)
    for sy in (-1, 1):
        L.sphere(0.12, loc=(2.72, sy * 0.25, -0.08), mat=eyes, parent=body, name=f"{name}_eye{sy}", seg=16)
    # 가운데·뒷가슴 + 배 마디 (겹친 판)
    segs = []
    for k in range(9):
        x = 1.15 - k * 0.42
        w = 1.12 - 0.04 * k - (0.05 * max(0, k - 5) ** 1.6)
        o = L.sphere(1.0, loc=(x, 0, 0.0 - 0.01 * k), mat=ch, parent=body, name=f"{name}_seg{k}", seg=48)
        o.scale = (0.3, max(0.25, w), 0.44 - 0.012 * k)
        o.rotation_euler = (0, math.radians(-8), 0)
        segs.append(o)
    core = L.sphere(1.0, loc=(-0.5, 0, -0.06), mat=L.principled(name + "_core", (0.03, 0.012, 0.006), rough=0.5), parent=body, name=name + "_core", seg=48)
    core.scale = (1.9, 0.9, 0.36)
    # 꼬리 감각기(미모)
    cerci = []
    for sy in (-1, 1):
        c = tapered([(-2.3, sy * 0.25, 0.0), (-2.6, sy * 0.4, 0.05)], 0.05, 0.015, f"{name}_cerc{sy}", ch, parent=body)
        cerci.append(c)
    # 더듬이
    ants = []
    for sy in (-1, 1):
        a = L.empty(f"{name}_ant{sy}", loc=(2.85, sy * 0.18, -0.05), parent=body)
        pts = [(0, 0, 0), (0.8, sy * 0.4, 0.3), (1.8, sy * 1.0, 0.45), (2.8, sy * 1.7, 0.3)]
        tapered(pts, 0.035, 0.008, f"{name}_antt{sy}", ch, parent=a)
        ants.append((a, sy))
    # 다리 6개: 어깨 empty → 넓적다리 → 종아리(가시)
    legs = []
    for i, x in enumerate((1.5, 0.9, 0.2)):
        for sy in (-1, 1):
            hip = L.empty(f"{name}_hip{i}{sy}", loc=(x, sy * 0.55, -0.15), parent=body)
            ln1 = 0.7 + 0.15 * i; ln2 = 0.85 + 0.3 * i
            fwd = (0.5 - 0.5 * i)
            knee = Vector((fwd * 0.5 - 0.15 * i, sy * ln1, 0.25))
            foot = knee + Vector((fwd * 0.5 - 0.35 * i, sy * ln2 * 0.5, -0.78))
            tapered([(0, 0, 0), tuple(knee)], 0.1, 0.07, f"{name}_fem{i}{sy}", ch, parent=hip)
            tapered([tuple(knee), tuple(foot)], 0.06, 0.025, f"{name}_tib{i}{sy}", chl, parent=hip)
            for q in range(4):
                t = 0.2 + q * 0.2
                p = knee.lerp(foot, t)
                tapered([tuple(p), tuple(p + Vector((0, sy * 0.12, 0.06)))], 0.015, 0.002, f"{name}_sp{i}{sy}{q}", chl, parent=hip)
            legs.append((hip, i, sy))
    out = {"root": root, "body": body, "legs": legs, "ants": ants, "cerci": cerci, "segs": segs}
    if pack:
        pcb = L.add_bump(L.principled(name + "_pcb", (0.02, 0.22, 0.08), rough=0.3, coat=0.8, coat_rough=0.1), "lines", 40, 0.2, 0.002)
        chip = L.principled(name + "_chip", (0.015, 0.015, 0.018), rough=0.35)
        gold = L.principled(name + "_gold", (1.0, 0.75, 0.35), rough=0.2, metal=1.0)
        silver = L.principled(name + "_ag", (0.8, 0.8, 0.82), rough=0.2, metal=1.0)
        pk = L.empty(name + "_pack", loc=(1.2, 0, 0.55), parent=body)
        L.box(1.5, 1.05, 0.07, loc=(0, 0, 0), bevel=0.02, mat=pcb, parent=pk, name=name + "_board")
        L.box(0.42, 0.42, 0.1, loc=(0.25, 0.15, 0.08), bevel=0.01, mat=chip, parent=pk, name=name + "_mcu")
        L.box(0.25, 0.3, 0.08, loc=(-0.3, -0.25, 0.07), bevel=0.01, mat=chip, parent=pk, name=name + "_rf")
        L.box(0.7, 0.55, 0.16, loc=(-0.25, 0.2, -0.12), bevel=0.04, mat=silver, parent=pk, name=name + "_batt")
        for q in range(8):
            L.box(0.05, 0.03, 0.02, loc=(0.06 + 0.06 * (q % 4), -0.08 + (0.46 if q > 3 else 0.0), 0.06), mat=gold, parent=pk, name=f"{name}_pin{q}")
        L.curve_tube([(-0.6, 0.45, 0.04), (-0.3, 0.52, 0.09), (0.3, 0.52, 0.06), (0.65, 0.4, 0.04)], radius=0.012, name=name + "_ant_wire", mat=gold, parent=pk)
        led_m = L.glow(name + "_led", (0.2, 1.0, 0.4), 0.0)
        L.box(0.08, 0.06, 0.05, loc=(0.55, -0.35, 0.06), mat=led_m, parent=pk, name=name + "_led")
        # 꽁무니로 가는 전선 두 가닥 + 신호 빛
        sig = L.glow(name + "_sig", (0.3, 0.8, 1.0), 0.0)
        wires = []
        for sy in (-1, 1):
            w = L.curve_tube([(1.0, sy * 0.3, 0.55), (0.0, sy * 0.4, 0.56), (-1.2, sy * 0.38, 0.44), (-2.2, sy * 0.26, 0.15)], radius=0.022, name=f"{name}_wire{sy}", mat=L.principled(f"{name}_wm{sy}", (0.8, 0.1, 0.05) if sy < 0 else (0.05, 0.1, 0.8), rough=0.4), parent=body)
            s = L.curve_tube([(1.0, sy * 0.3, 0.57), (0.0, sy * 0.4, 0.58), (-1.2, sy * 0.38, 0.46), (-2.2, sy * 0.26, 0.17)], radius=0.03, name=f"{name}_sigw{sy}", mat=sig, parent=body)
            wires.append(s)
        out.update({"pack": pk, "led": led_m, "sig": sig, "sigw": wires})
    if solar:
        sol = bpy.data.materials.new(name + "_sol"); sol.use_nodes = True
        sp = sol.node_tree.nodes["Principled BSDF"]; sp.inputs["Base Color"].default_value = (0.05, 0.08, 0.25, 1)
        sp.inputs["Metallic"].default_value = 0.6; sp.inputs["Roughness"].default_value = 0.15
        sp.inputs["Thin Film Thickness"].default_value = 420; sp.inputs["Thin Film IOR"].default_value = 1.7
        for k in range(3, 8):
            o = segs[k]
            f_ = L.sphere(1.0, loc=tuple(o.location + Vector((0, 0, 0.02))), mat=sol, parent=body, name=f"{name}_sol{k}", seg=32)
            f_.scale = (o.scale.x * 0.9, o.scale.y * 0.75, o.scale.z * 1.04)
    return out


def gait(R, t, amp=1.0, turn=0.0):
    """삼각 보행: t = 걸음 위상(라디안). turn: 왼쪽(+)/오른쪽(-) 회전 성분."""
    for hip, i, sy in R["legs"]:
        group = (i + (0 if sy > 0 else 1)) % 2
        ph = t + (math.pi if group else 0.0)
        sw = math.sin(ph) * 0.45 * amp + turn * sy * 0.2
        lift = max(0.0, math.cos(ph)) * 0.35 * amp
        hip.rotation_euler = (sy * -lift, 0, sw * sy * -1 + 0.0)
    for a, sy in R["ants"]:
        a.rotation_euler = (0.08 * math.sin(t * 0.7 + sy), 0.06 * math.sin(t * 1.3), sy * 0.1 * math.sin(t * 0.5))
    R["body"].location.z = 0.55 + 0.03 * math.sin(t * 2)
    R["body"].rotation_euler = (0.03 * math.sin(t), 0, 0.02 * math.sin(t))
