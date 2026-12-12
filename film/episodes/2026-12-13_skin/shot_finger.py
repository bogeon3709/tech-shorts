"""로봇 손가락 (2022 연구): 0~149 분홍빛 배양액이 든 유리 원통 속, 금속 손가락 둘레의 헐렁한 피부막이 쪼그라들며
딱 달라붙음. 150~299 원통이 내려가고 피부 입은 손가락이 마디마다 굽혔다 폄. 300~389 초근접: 피부의 베인 자국에
콜라겐 패치가 덮이고 상처가 아묾. 0~389."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as PT
from film import lib3d as L
from mathutils import Vector
import bpy

ANCHORS = ["a_tip", "a_wound", "a_tube"]


def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def build(s):
    L.reset(1080, 1920)
    PT.setup_look()
    L.world("studio_small_09", strength=0.05, rot=1.5, bg=(0.003, 0.003, 0.005))
    steel = PT.metal("steel", (0.62, 0.63, 0.67), 0.2)
    dark = PT.metal("dk", (0.07, 0.07, 0.08), 0.35)
    sk = PT.skin_mat("skin", tint=(0.92, 0.55, 0.52), wet=1.0)
    L.box(8, 8, 0.2, loc=(0, 0, -0.1), mat=dark, name="base")
    # 손가락: 마디 3개 (위로 섬)
    segs = []
    parent = None
    lens = [1.1, 0.8, 0.6]
    z0 = 0.4
    root = L.empty("root", loc=(0, 0, z0))
    L.cyl(0.42, 0.4, loc=(0, 0, 0.2), verts=48, bevel=0.03, mat=steel, name="mount")
    par = root
    skins = []
    for i, ln in enumerate(lens):
        j = L.empty(f"j{i}", loc=(0, 0, 0 if i == 0 else lens[i - 1]), parent=par)
        r = 0.24 - 0.03 * i
        L.cyl(r * 0.85, ln - 0.06, loc=(0, 0, ln / 2), verts=48, bevel=0.03, mat=steel, parent=j, name=f"bone{i}")
        L.sphere(r * 0.9, loc=(0, 0, 0), mat=steel, parent=j, name=f"knuckle{i}", seg=32)
        sko = L.cyl(r, ln + 0.02, loc=(0, 0, ln / 2), verts=96, bevel=0.06, mat=sk, parent=j, name=f"skin{i}")
        sko.modifiers.new("sub", "SUBSURF").levels = 1
        skins.append((sko, r))
        segs.append(j); par = j
    tipcap = L.sphere(0.17, loc=(0, 0, lens[-1]), mat=sk, parent=segs[-1], name="tipskin", seg=48)
    # 상처 (베인 자국) + 콜라겐 패치 — 두 번째 마디 앞쪽
    wound_m = L.principled("wound", (0.45, 0.04, 0.05), rough=0.3, coat=1.0)
    wound = L.box(0.035, 0.03, 0.35, loc=(0, -0.212, 0.4), mat=wound_m, parent=segs[1], name="wound")
    patch_m = bpy.data.materials.new("patch"); patch_m.use_nodes = True
    pp = patch_m.node_tree.nodes["Principled BSDF"]; pp.inputs["Base Color"].default_value = (0.95, 0.9, 0.85, 1)
    pp.inputs["Transmission Weight"].default_value = 0.6; pp.inputs["Roughness"].default_value = 0.3; pp.inputs["Alpha"].default_value = 0.0
    patch = L.box(0.22, 0.015, 0.45, loc=(0, -0.232, 0.4), mat=patch_m, parent=segs[1], name="patch")
    # 유리 원통 + 배양액
    tube = L.empty("tube")
    glass = bpy.data.materials.new("glass"); glass.use_nodes = True
    gp = glass.node_tree.nodes["Principled BSDF"]; gp.inputs["Transmission Weight"].default_value = 1.0; gp.inputs["Roughness"].default_value = 0.02
    L.cyl(0.62, 3.2, loc=(0, 0, 1.9), verts=96, mat=glass, parent=tube, name="glass")
    med = bpy.data.materials.new("medium"); med.use_nodes = True
    nt = med.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    o_ = nt.nodes.new("ShaderNodeOutputMaterial"); tr = nt.nodes.new("ShaderNodeBsdfTransparent"); em = nt.nodes.new("ShaderNodeEmission")
    tr.inputs[0].default_value = (1.0, 0.75, 0.8, 1); em.inputs[0].default_value = (1.0, 0.45, 0.55, 1); em.inputs[1].default_value = 0.35
    mx = nt.nodes.new("ShaderNodeAddShader"); nt.links.new(tr.outputs[0], mx.inputs[0]); nt.links.new(em.outputs[0], mx.inputs[1]); nt.links.new(mx.outputs[0], o_.inputs[0])
    liquid = L.cyl(0.58, 2.9, loc=(0, 0, 1.75), verts=96, mat=med, parent=tube, name="liquid")
    L.empty("a_tip", loc=(0, -0.2, z0 + sum(lens))); L.empty("a_tube", loc=(0.62, 0, 2.6))
    aw = L.empty("a_wound"); aw.parent = segs[1]; aw.location = (0, -0.22, 0.4)
    L.area("key", (-2.5, -3.5, 3.5), (0, 0, 1.5), 120, 2, (1.0, 0.88, 0.8))
    L.area("rim", (2.8, 2.0, 2.0), (0, 0, 1.5), 90, 1.5, (0.55, 0.7, 1.0))
    L.area("back", (0, 4, 2), (0, 0, 1.5), 40, 3, (1.0, 0.5, 0.55))
    for n in ("key", "rim", "back"):
        bpy.data.objects[n].visible_camera = False
    cam = L.camera((2.2, -5.5, 2.0), (0, 0, 1.4), lens=50, fstop=4.0, focus=6)
    N = s["frames"]

    def update(f):
        # 피부 쪼그라듦: 헐렁(1.7배·반투명 느낌) → 딱 맞음
        shrink = sm(f / 140.0)
        for sko, r in skins:
            k = 1.7 - 0.7 * shrink
            sko.scale = (k, k, 1.0 + 0.04 * (1 - shrink))
        tc = 1.6 - 0.6 * shrink
        tipcap.scale = (tc, tc, tc)
        # 원통: 150~200 아래로 사라짐
        tz = -4.0 * sm((f - 150) / 50)
        tube.location = (0, 0, tz)
        # 굽힘
        if 200 <= f < 300:
            b = math.sin((f - 200) / 100 * math.pi * 2) * 0.5 + 0.5
            b = sm(b)
        else:
            b = 0.0
        for i, j in enumerate(segs):
            j.rotation_euler = (math.radians(-38 * b * (1 + 0.2 * i)), 0, 0)
        # 상처와 아묾 (300~)
        if f >= 300:
            u = (f - 300) / 89.0
            pp.inputs["Alpha"].default_value = 0.6 * sm((u - 0.15) * 3) * (1 - sm((u - 0.6) / 0.4))
            wound.scale = (max(0.02, 1 - sm((u - 0.3) / 0.6)), 1, 1)
        else:
            pp.inputs["Alpha"].default_value = 0.0
            wound.scale = (1, 1, 1) if f >= 250 else (0.001, 0.001, 0.001)
        # 카메라
        if f < 300:
            u = f / 299.0; e = sm(u)
            p = Vector((2.2 - 0.8 * e, -5.5 + 1.2 * e, 2.0 + 0.2 * e))
            L.aim(cam, p, Vector((0, 0, 1.4 + 0.2 * e)))
            cam.data.lens = 50
            cam.data.dof.focus_distance = (p - Vector((0, 0, 1.5))).length
        else:
            u = (f - 300) / 89.0
            wp = aw.matrix_world.translation
            p = wp + Vector((0.45 - 0.15 * u, -1.9 + 0.3 * u, 0.3))
            L.aim(cam, p, wp)
            cam.data.lens = 60
            cam.data.dof.focus_distance = (p - wp).length
    return update
