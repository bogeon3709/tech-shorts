"""아이 방 (주인공·오프닝): 한밤, 달빛 창, 침대 위 펼친 그림책, 빈 흔들의자가 혼자 천천히 흔들림. 협탁 위 스피커 빛 고리가
20~ 푸르게 켜졌다가 70~ 따뜻한 주황으로 바뀌며 소리 고리(투명한 빛 동심원)가 퍼져 나감. 카메라: 문 쪽 낮은 곳에서 천천히
스피커 쪽으로 다가가다 흔들의자 쪽으로 살짝 돎. 0~299."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as PT
from film import lib3d as L
from mathutils import Vector
import bpy

ANCHORS = ["a_speaker", "a_chair", "a_book"]


def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def build(s):
    L.reset(1080, 1920)
    PT.setup_look()
    L.world("studio_small_09", strength=0.01, rot=0.0, bg=(0.002, 0.003, 0.006))
    R = PT.room()
    asp = L.empty("a_speaker", loc=(0, 0, 0.12)); asp.parent = R["speaker"]
    ach = L.empty("a_chair", loc=(0, 0.1, 0.9)); ach.parent = R["chair"]
    abk = L.empty("a_book", loc=(0, 0, 0.02)); abk.parent = R["book"]
    # 소리 고리 (반투명 빛 동심원)
    wm = bpy.data.materials.new("wave"); wm.use_nodes = True
    nt = wm.node_tree
    for n_ in list(nt.nodes): nt.nodes.remove(n_)
    o_ = nt.nodes.new("ShaderNodeOutputMaterial"); tr = nt.nodes.new("ShaderNodeBsdfTransparent"); em = nt.nodes.new("ShaderNodeEmission")
    em.inputs[0].default_value = (1.0, 0.7, 0.4, 1); em.name = "E"; em.inputs[1].default_value = 0.0
    ad = nt.nodes.new("ShaderNodeAddShader"); nt.links.new(tr.outputs[0], ad.inputs[0]); nt.links.new(em.outputs[0], ad.inputs[1]); nt.links.new(ad.outputs[0], o_.inputs[0])
    waves = []
    for k in range(5):
        bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.0025, major_segments=96, location=(-0.35, 1.5, 0.66))
        o = bpy.context.object; o.name = f"wave{k}"; o.data.materials.append(wm)
        waves.append(o)
    warm = bpy.data.lights.new("warm", "POINT"); warm.color = (1.0, 0.6, 0.35); warm.shadow_soft_size = 0.05
    wo = bpy.data.objects.new("warm", warm); bpy.context.collection.objects.link(wo); wo.location = (-0.35, 1.5, 0.72)
    cam = L.camera((1.6, -2.2, 0.9), (-0.3, 1.4, 0.6), lens=30, fstop=2.8, focus=4)
    N = s["frames"]

    def update(f):
        PT.drift(R, f)
        R["chair"].rotation_euler = (math.radians(4.5) * math.sin(f * 0.07), 0, math.radians(-30))
        on = sm((f - 20) / 15)
        warmth = sm((f - 70) / 30)
        col = (0.3 + 0.7 * warmth, 0.6 + 0.05 * warmth, 1.0 - 0.65 * warmth, 1)
        R["ring"].node_tree.nodes["Emission"].inputs[0].default_value = col
        R["ring"].node_tree.nodes["Emission"].inputs[1].default_value = 30 * on * (0.8 + 0.2 * math.sin(f * 0.3))
        warm.energy = 1.5 * on + 2.5 * warmth
        warm.color = col[:3]
        for k, o in enumerate(waves):
            t = ((f - 80 - k * 18) % 90) / 90.0 if f >= 80 + k * 18 else -1
            if t >= 0:
                r = 0.08 + 1.6 * t
                o.scale = (r, r, r)
                o.rotation_euler = (math.radians(90), 0, math.radians(20))
            else:
                o.scale = (0.001,) * 3
        wm.node_tree.nodes["E"].inputs[1].default_value = 1.4 * warmth
        u = f / (N - 1); e = sm(u)
        p = Vector((1.6 - 1.2 * e, -2.2 + 1.6 * e, 0.9 + 0.05 * e))
        tgt = Vector((0.3, 1.3, 0.7)).lerp(Vector((-0.2, 1.45, 0.62)), sm((u - 0.2) / 0.5)).lerp(Vector((0.5, 1.15, 0.75)), sm((u - 0.7) / 0.3))
        L.aim(cam, p, tgt); cam.data.dof.focus_distance = (p - tgt).length
    return update
