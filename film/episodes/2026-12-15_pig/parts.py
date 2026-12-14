"""돼지 신장 편 공통: 콩팥(유전자 편집 돼지 신장) 메시·재질. 단위 m (신장 길이 약 12cm)."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import bpy
import bmesh
from mathutils import Vector
from film import lib3d as L

A, B, C = 0.056, 0.037, 0.025   # 반길이 x, 반폭 y, 반두께 z
HILUM = Vector((0.0, B * 0.55, 0.0))


def setup_look(exposure=0.0, bloom=0.5):
    c = bpy.context.scene.cycles
    c.max_bounces = 8; c.glossy_bounces = 4; c.diffuse_bounces = 3; c.transmission_bounces = 6; c.volume_bounces = 1
    try:
        bpy.context.scene.view_settings.look = "AgX - Punchy"
    except Exception:
        pass
    bpy.context.scene.view_settings.exposure = exposure
    if bloom:
        L.bloom(threshold=1.0, strength=bloom, size=0.5)


def kidney_mesh(name="kidney", seed=2):
    rnd = random.Random(seed)
    me = bpy.data.meshes.new(name)
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=160, v_segments=96, radius=1.0)
    for v in bm.verts:
        x, y, z = v.co.x * A, v.co.y * B, v.co.z * C
        # 강낭콩 모양: 양 끝이 +y 로 휨 → 가운데 +y 쪽 오목
        y += 0.42 * B * (x / A) ** 2
        # 신장문(hilum) 움푹
        if y > 0:
            d = math.exp(-(x / (0.38 * A)) ** 2) * math.exp(-(z / (0.75 * C)) ** 2)
            y -= 0.55 * B * d * min(1.0, y / B + 0.3)
        # 아래쪽(-z) 살짝 납작
        if z < 0:
            z *= 0.85
        # 위·아래 끝(극) 조금 둥글고 큰 쪽/작은 쪽
        x *= 1.0 + 0.04 * math.copysign(1, x)
        v.co = Vector((x, y, z))
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    o.modifiers.new("s", "SUBSURF").levels = 1
    return o


def kidney_mat(name="kmat"):
    """회색빛 차가운 신장 → 피가 돌며 분홍·붉게 (값 노드 'flood' 0~1). 표면 혈관 무늬 + 젖은 코트."""
    m = L.principled(name, (0.55, 0.45, 0.47), rough=0.4, coat=1.0, coat_rough=0.06, sss=0.3, sss_radius=(1.0, 0.2, 0.1))
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Subsurface Scale"].default_value = 0.004
    nt = m.node_tree; N = nt.nodes; Lk = nt.links.new
    tc = N.new("ShaderNodeTexCoord")
    # 신장문에서 거리
    sub = N.new("ShaderNodeVectorMath"); sub.operation = "SUBTRACT"; sub.inputs[1].default_value = tuple(HILUM)
    Lk(tc.outputs["Object"], sub.inputs[0])
    ln = N.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"; Lk(sub.outputs[0], ln.inputs[0])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 60; nz.inputs["Detail"].default_value = 6
    Lk(tc.outputs["Object"], nz.inputs["Vector"])
    mad = N.new("ShaderNodeMath"); mad.operation = "MULTIPLY_ADD"; mad.inputs[1].default_value = 0.03
    Lk(nz.outputs["Fac"], mad.inputs[0]); Lk(ln.outputs["Value"], mad.inputs[2])
    fl = N.new("ShaderNodeValue"); fl.name = "flood"; fl.outputs[0].default_value = 0.0
    fm = N.new("ShaderNodeMath"); fm.operation = "MULTIPLY"; fm.inputs[1].default_value = 0.11
    Lk(fl.outputs[0], fm.inputs[0])
    sb = N.new("ShaderNodeMath"); sb.operation = "SUBTRACT"
    Lk(fm.outputs[0], sb.inputs[0]); Lk(mad.outputs[0], sb.inputs[1])
    mk = N.new("ShaderNodeMapRange"); mk.inputs["From Min"].default_value = -0.004; mk.inputs["From Max"].default_value = 0.01
    Lk(sb.outputs[0], mk.inputs["Value"])
    # 혈관 무늬
    vn = N.new("ShaderNodeTexNoise"); vn.inputs["Scale"].default_value = 18; vn.inputs["Detail"].default_value = 3; vn.inputs["Distortion"].default_value = 1.5
    Lk(tc.outputs["Object"], vn.inputs["Vector"])
    vw = N.new("ShaderNodeTexWave"); vw.wave_type = "BANDS"; vw.inputs["Scale"].default_value = 5; vw.inputs["Distortion"].default_value = 18; vw.inputs["Detail"].default_value = 4
    Lk(vn.outputs["Color"], vw.inputs["Vector"])
    vr = N.new("ShaderNodeValToRGB"); vr.color_ramp.elements[0].position = 0.0; vr.color_ramp.elements[1].position = 0.035
    Lk(vw.outputs["Fac"], vr.inputs["Fac"])
    pale = N.new("ShaderNodeMix"); pale.data_type = "RGBA"
    pale.inputs[6].default_value = (0.5, 0.4, 0.42, 1); pale.inputs[7].default_value = (0.56, 0.46, 0.47, 1)
    Lk(vr.outputs["Color"], pale.inputs[0])
    live = N.new("ShaderNodeMix"); live.data_type = "RGBA"
    live.inputs[6].default_value = (0.16, 0.015, 0.02, 1); live.inputs[7].default_value = (0.3, 0.04, 0.04, 1)
    Lk(vr.outputs["Color"], live.inputs[0])
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"
    Lk(mk.outputs[0], mx.inputs[0]); Lk(pale.outputs[2], mx.inputs[6]); Lk(live.outputs[2], mx.inputs[7])
    Lk(mx.outputs[2], b.inputs["Base Color"])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.08; bp.inputs["Distance"].default_value = 0.0004
    fine = N.new("ShaderNodeTexNoise"); fine.inputs["Scale"].default_value = 900; fine.inputs["Detail"].default_value = 4
    Lk(tc.outputs["Object"], fine.inputs["Vector"])
    hsum = N.new("ShaderNodeMath"); hsum.operation = "ADD"
    Lk(vr.outputs["Color"], hsum.inputs[0]); Lk(fine.outputs["Fac"], hsum.inputs[1])
    Lk(hsum.outputs[0], bp.inputs["Height"]); Lk(bp.outputs[0], b.inputs["Normal"])
    return m


def droplets(o, n, seed=5, r=(0.0006, 0.0018)):
    rnd = random.Random(seed)
    w = L.principled("water", (1, 1, 1), rough=0.0, transm=1.0, ior=1.33)
    me = o.data
    vs = [v for v in me.vertices if v.normal.z > -0.2]
    out = []
    for k in range(n):
        v = rnd.choice(vs); rr = rnd.uniform(*r)
        s = L.sphere(rr, loc=tuple(v.co + v.normal * rr * 0.4), scale=(1, 1, 0.6), mat=w, name=f"drop{k}", seg=16, parent=o)
        s.rotation_mode = "QUATERNION"; s.rotation_quaternion = v.normal.to_track_quat("Z", "Y")
        out.append(s)
    return out
