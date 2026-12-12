"""제로클릭 편 공통: 일반 스마트폰 (특정 제품·로고 아님), 화면 재질(켜짐·메시지·감염), 어두운 책상."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import bpy
from mathutils import Vector
from film import lib3d as L


def screen_mat(name="screen"):
    """화면: 'on'(밝기), 'red'(감염 0~1), 'glitch'(줄무늬 흔들림) 값으로 조절. 평소엔 푸른 잠금화면 그라데이션."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    pb = nt.nodes.new("ShaderNodeBsdfPrincipled")
    pb.inputs["Base Color"].default_value = (0.005, 0.005, 0.007, 1)
    pb.inputs["Roughness"].default_value = 0.05
    pb.inputs["Coat Weight"].default_value = 1.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    # 평소 화면: 아래→위 남색~보라 그라데이션
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.05, 0.12, 0.45, 1)
    ramp.color_ramp.elements[1].color = (0.35, 0.15, 0.55, 1)
    nt.links.new(sep.outputs["Y"], ramp.inputs[0])
    # 감염: 빨강 + 가로 줄무늬 노이즈
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 3.0
    noise.inputs["Detail"].default_value = 2.0
    mapn = nt.nodes.new("ShaderNodeMapping")
    mapn.inputs["Scale"].default_value = (0.4, 18.0, 1.0)
    nt.links.new(tc.outputs["Generated"], mapn.inputs["Vector"])
    nt.links.new(mapn.outputs["Vector"], noise.inputs["Vector"])
    gl = nt.nodes.new("ShaderNodeValue"); gl.name = "glitch"
    nt.links.new(gl.outputs[0], mapn.inputs["Location"]) if False else None
    loc = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(gl.outputs[0], loc.inputs["X"])
    nt.links.new(loc.outputs[0], mapn.inputs["Location"])
    redc = nt.nodes.new("ShaderNodeMix"); redc.data_type = "RGBA"
    redc.inputs[6].default_value = (0.25, 0.0, 0.0, 1)
    redc.inputs[7].default_value = (1.0, 0.05, 0.03, 1)
    nt.links.new(noise.outputs["Fac"], redc.inputs[0])
    red = nt.nodes.new("ShaderNodeValue"); red.name = "red"
    mixc = nt.nodes.new("ShaderNodeMix"); mixc.data_type = "RGBA"
    nt.links.new(red.outputs[0], mixc.inputs[0])
    nt.links.new(ramp.outputs[0], mixc.inputs[6])
    nt.links.new(redc.outputs[2], mixc.inputs[7])
    on = nt.nodes.new("ShaderNodeValue"); on.name = "on"
    st = nt.nodes.new("ShaderNodeMath"); st.operation = "MULTIPLY"; st.inputs[1].default_value = 3.0
    nt.links.new(on.outputs[0], st.inputs[0])
    nt.links.new(mixc.outputs[2], pb.inputs["Emission Color"])
    nt.links.new(st.outputs[0], pb.inputs["Emission Strength"])
    nt.links.new(pb.outputs[0], out.inputs["Surface"])
    return m


def set_screen(m, on=None, red=None, glitch=None):
    nt = m.node_tree.nodes
    if on is not None:
        nt["on"].outputs[0].default_value = on
    if red is not None:
        nt["red"].outputs[0].default_value = red
    if glitch is not None:
        nt["glitch"].outputs[0].default_value = glitch


def phone(name="phone", loc=(0, 0, 0), scr=None):
    """폰: 가로 0.072 x 세로 0.15 x 두께 0.008 (m). 화면은 +Z. 뒤 카메라 섬 (-Z 쪽). 반환 dict."""
    r = L.empty(name, loc=loc)
    frame = L.add_bump(L.principled(name + "_frame", (0.55, 0.56, 0.6), rough=0.22, metal=1.0), "lines", 400, 0.05, 0.0002)
    back = L.add_bump(L.principled(name + "_back", (0.06, 0.07, 0.09), rough=0.28, coat=0.8, coat_rough=0.05), "noise", 900, 0.04, 0.0001)
    L.rrect(0.072, 0.15, 0.009, 0.008, loc=(0, 0, 0), mat=frame, parent=r, name=name + "_body", edge=0.0025)
    L.rrect(0.0715, 0.1495, 0.0088, 0.0006, loc=(0, 0, -0.0042), mat=back, parent=r, name=name + "_backglass", edge=0.0003)
    s = scr or screen_mat(name + "_scr")
    L.rrect(0.068, 0.146, 0.008, 0.0006, loc=(0, 0, 0.0042), mat=s, parent=r, name=name + "_screen", edge=0.0003)
    # 뒤 카메라 섬 + 렌즈 2개 + 작은 불빛
    lensm = L.principled(name + "_lens", (0.01, 0.01, 0.015), rough=0.05, coat=1.0, coat_rough=0.0)
    L.rrect(0.028, 0.03, 0.006, 0.0018, loc=(-0.016, 0.052, -0.0052), mat=back, parent=r, name=name + "_isl", edge=0.0008)
    for i, y in enumerate((0.059, 0.045)):
        L.cyl(0.0055, 0.0016, loc=(-0.016, y, -0.0064), mat=frame, parent=r, name=f"{name}_ring{i}", verts=48)
        L.cyl(0.0042, 0.0018, loc=(-0.016, y, -0.0066), mat=lensm, parent=r, name=f"{name}_lens{i}", verts=48)
    spy = L.glow(name + "_spy", (1.0, 0.08, 0.05), 0.0)
    L.cyl(0.0019, 0.0012, loc=(-0.006, 0.052, -0.0066), mat=spy, parent=r, name=name + "_spyled", verts=16)
    # 앞 카메라 구멍
    L.cyl(0.0018, 0.0004, loc=(0, 0.067, 0.0046), mat=lensm, parent=r, name=name + "_front", verts=24)
    return {"root": r, "screen": s, "spy": spy}


def bubble_mat(name="bubble"):
    m = L.glow(name, (0.25, 0.85, 0.45), 0.0)
    return m


def desk(M=None, size=(3, 2), z=0.0):
    wood = L.add_bump(L.principled("desk", (0.12, 0.08, 0.055), rough=0.35, coat=0.4, coat_rough=0.12), "lines", 25, 0.3, 0.0006)
    L.box(size[0], size[1], 0.04, loc=(0, 0, z - 0.02), mat=wood, name="desk")
    return wood
