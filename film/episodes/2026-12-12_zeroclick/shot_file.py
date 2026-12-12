"""가짜 그림 파일: 공중에 뜬 사진 카드(산 풍경 그림)가 천천히 돌다가 60~ 금이 가고 140~ 두 조각으로 갈라지며
안에서 붉은 빛나는 '장치'(가시 달린 결정체)가 드러나 커짐. 0~239."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from film import lib3d as L
from mathutils import Vector
import bpy

ANCHORS = ["a_card", "a_core"]


def sm(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def picture_mat(obj):
    """사진 느낌: 하늘 그라데이션 + 산 실루엣(노이즈 띠) + 해."""
    m = bpy.data.materials.new("pic_" + obj.name); m.use_nodes = True
    nt = m.node_tree; pb = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); tc.object = obj
    mp0 = nt.nodes.new("ShaderNodeMapping"); mp0.inputs["Scale"].default_value = (1 / 0.42, 1 / 0.56, 1); mp0.inputs["Location"].default_value = (0.5, 0.5, 0)
    nt.links.new(tc.outputs["Object"], mp0.inputs["Vector"])
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(mp0.outputs[0], sep.inputs[0])
    sky = nt.nodes.new("ShaderNodeValToRGB")
    sky.color_ramp.elements[0].color = (0.9, 0.45, 0.2, 1); sky.color_ramp.elements[1].color = (0.15, 0.3, 0.75, 1)
    nt.links.new(sep.outputs["Y"], sky.inputs[0])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.5; nz.inputs["Detail"].default_value = 4
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1, 0, 1)
    nt.links.new(mp0.outputs[0], mp.inputs["Vector"]); nt.links.new(mp.outputs[0], nz.inputs["Vector"])
    h = nt.nodes.new("ShaderNodeMath"); h.operation = "MULTIPLY_ADD"; h.inputs[1].default_value = 0.35; h.inputs[2].default_value = 0.2
    nt.links.new(nz.outputs["Fac"], h.inputs[0])
    gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "LESS_THAN"
    nt.links.new(sep.outputs["Y"], gt.inputs[0]); nt.links.new(h.outputs[0], gt.inputs[1])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs[7].default_value = (0.04, 0.08, 0.06, 1)
    nt.links.new(gt.outputs[0], mix.inputs[0]); nt.links.new(sky.outputs[0], mix.inputs[6])
    nt.links.new(mix.outputs[2], pb.inputs["Base Color"])
    nt.links.new(mix.outputs[2], pb.inputs["Emission Color"])
    pb.inputs["Emission Strength"].default_value = 0.6
    pb.inputs["Roughness"].default_value = 0.3
    return m


def build(s):
    L.reset(1080, 1920)
    L.world("studio_small_09", strength=0.05, rot=0.4, bg=(0.004, 0.003, 0.006))
    root = L.empty("card", loc=(0, 0, 0))
    edge = L.principled("cardedge", (0.92, 0.92, 0.9), rough=0.4)
    halves = []
    for i, sx in enumerate((-1, 1)):
        h = L.empty(f"half{i}", loc=(0, 0, 0), parent=root)
        pm = picture_mat(h)
        L.box(0.22, 0.6, 0.012, loc=(sx * 0.11, 0, 0), mat=edge, parent=h, name=f"hb{i}")
        p = L.box(0.21, 0.56, 0.002, loc=(sx * 0.105, 0, 0.0065), mat=pm, parent=h, name=f"hp{i}")
        # 그림 좌표가 두 조각에 이어지게
        p.data.texture_mesh = None if False else None
        halves.append(h)
    core_m = L.glow("core", (1.0, 0.06, 0.04), 0.0)
    core = L.empty("core", loc=(0, 0, 0))
    rnd = random.Random(3)
    L.sphere(0.05, loc=(0, 0, 0), mat=core_m, parent=core, name="coreball", seg=32)
    dark = L.principled("spikem", (0.03, 0.02, 0.02), rough=0.25, metal=1.0)
    for k in range(14):
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized()
        L.tapered_tube([tuple(d * 0.04), tuple(d * rnd.uniform(0.1, 0.16))], 0.012, 0.001, name=f"sp{k}", mat=dark, parent=core)
    crack = L.glow("crk", (1.0, 0.15, 0.05), 0.0)
    pts = [(0, 0.3, 0.008)]
    y = 0.3
    while y > -0.3:
        y -= 0.05; pts.append((rnd.uniform(-0.015, 0.015), y, 0.008))
    cr = L.curve_tube(pts, radius=0.0025, name="crackline", mat=crack, parent=root)
    L.empty("a_card", loc=(0, 0.33, 0)); L.empty("a_core", loc=(0, 0, 0))
    L.area("key", (-0.8, -0.6, 1.0), (0, 0, 0), 60, 0.8, (0.85, 0.9, 1.0))
    L.area("rim", (0.8, 0.6, -0.4), (0, 0, 0), 40, 0.6, (0.5, 0.6, 1.0))
    cam = L.camera((0, -1.5, 0.15), (0, 0, 0), lens=50, fstop=4.0, focus=1.5)
    cam.rotation_euler = (math.radians(84), 0, 0)
    N = s["frames"]

    def update(f):
        root.rotation_euler = (math.radians(80), 0, math.radians(-20 + f * 0.12) + 0.04 * math.sin(f * 0.05))
        root.location.z = 0.01 * math.sin(f * 0.06)
        c = sm((f - 60) / 50)
        cr.data.bevel_factor_end = max(0.001, c)
        cr.scale = (1, 1, 1) if f < 150 else (0.001, 0.001, 0.001)
        crack.node_tree.nodes["Emission"].inputs[1].default_value = 25 * c * (0.75 + 0.25 * math.sin(f * 1.3))
        sp = sm((f - 140) / 40)
        for i, h in enumerate(halves):
            sx = -1 if i == 0 else 1
            h.location = (sx * 0.12 * sp, 0, -0.03 * sp)
            h.rotation_euler = (0, sx * math.radians(-25) * sp, sx * math.radians(6) * sp)
        cs = 0.001 + sm((f - 135) / 45) * (1 + 0.06 * math.sin(f * 0.5))
        core.scale = (cs, cs, cs)
        core.location = root.location
        core.rotation_euler = (f * 0.02, f * 0.013, 0)
        core_m.node_tree.nodes["Emission"].inputs[1].default_value = 2.5 * sm((f - 135) / 30)
        u = f / (N - 1); e = u * u * (3 - 2 * u)
        cam.location = (0.03 * math.sin(u * 3), -1.75 + 0.3 * e, 0.15 - 0.05 * e)
    return update
