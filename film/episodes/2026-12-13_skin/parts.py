"""로봇 피부 편 공통: 살아 있는 피부 재질(분홍, 속비침 SSS, 촉촉한 코팅, 모공 결), 금속 재질."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import bpy
from film import lib3d as L


def skin_mat(name="skin", tint=(0.86, 0.5, 0.48), wet=0.7):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; pb = nt.nodes["Principled BSDF"]
    pb.inputs["Base Color"].default_value = (*tint, 1)
    pb.inputs["Subsurface Weight"].default_value = 1.0
    pb.inputs["Subsurface Radius"].default_value = (1.0, 0.35, 0.25)
    pb.inputs["Subsurface Scale"].default_value = 0.012
    pb.inputs["Roughness"].default_value = 0.45
    pb.inputs["Coat Weight"].default_value = wet
    pb.inputs["Coat Roughness"].default_value = 0.08
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vor = nt.nodes.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 260.0
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 40.0; nz.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"]); nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    mx = nt.nodes.new("ShaderNodeMath"); mx.operation = "MULTIPLY_ADD"; mx.inputs[1].default_value = 0.6
    nt.links.new(vor.outputs["Distance"], mx.inputs[0]); nt.links.new(nz.outputs["Fac"], mx.inputs[2])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.25; bump.inputs["Distance"].default_value = 0.002
    nt.links.new(mx.outputs[0], bump.inputs["Height"]); nt.links.new(bump.outputs[0], pb.inputs["Normal"])
    # 색 얼룩 (살결 붉은 기운)
    nz2 = nt.nodes.new("ShaderNodeTexNoise"); nz2.inputs["Scale"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], nz2.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (tint[0] * 0.92, tint[1] * 0.85, tint[2] * 0.85, 1); cr.color_ramp.elements[1].color = (min(1, tint[0] * 1.05), tint[1] * 1.08, tint[2] * 1.05, 1)
    nt.links.new(nz2.outputs["Fac"], cr.inputs[0]); nt.links.new(cr.outputs[0], pb.inputs["Base Color"])
    return m


def metal(name="metal", col=(0.55, 0.57, 0.6), rough=0.25):
    return L.add_bump(L.principled(name, col, rough=rough, metal=1.0), "noise", 120, 0.15, 0.0004)


def setup_look(bloom=True):
    c = bpy.context.scene.cycles
    c.max_bounces = 6; c.glossy_bounces = 3; c.diffuse_bounces = 2; c.transmission_bounces = 3; c.transparent_max_bounces = 4
    try:
        bpy.context.scene.view_settings.look = "AgX - Punchy"
    except Exception:
        pass
    if bloom:
        L.bloom(threshold=1.2, strength=0.4, size=0.5)
