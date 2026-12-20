"""홀로그램 두 머리 개 (훅·본편): 어두운 실험실, 반사되는 검은 바닥 위에 큰 개(주황 빛) + 목 오른쪽에 붙은 강아지 머리·앞다리(푸른 빛).
붉은 핏줄이 큰 개 목에서 강아지 쪽으로 흐름. 220 강아지 눈이 번쩍 뜨이고 260~340 하품(입 벌림). 360~520 큰 개가 고개를 돌려 흔듦(떨쳐 내려 함).
600~680 강아지가 큰 개 귀 쪽으로 달려들어 깨묾. 카메라: 앞쪽 낮게 → 옆으로 돌며 두 머리로 다가감. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm
from film import lib3d as L
from mathutils import Vector
import bpy

ANCHORS = []
EYE = 220


def build(s):
    P.reset(s)
    P.look(exposure=0.0, bloom=0.9)
    F = 720
    rnd = random.Random(7)
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.0, 0.002, 0.006, 1)
    P.lab_floor()
    ring = L.glow("pad", (0.3, 0.8, 1.0), 6.0)
    L.cyl(0.7, 0.03, loc=(0, 0, 0.015), mat=L.principled("padm", (0.02, 0.02, 0.025), metal=0.8, rough=0.2), name="pad", verts=96)
    L.torus(0.7, 0.008, loc=(0, 0, 0.032), mat=ring, name="padring")
    hb = P.holo("hb", (1.0, 0.45, 0.15), 2.2)
    hp = P.holo("hp", (0.3, 0.75, 1.0), 3.4)
    eye_m = L.glow("eyeb", (1.0, 0.9, 0.7), 8.0)
    peye_m = L.glow("eyep", (1.0, 1.0, 1.0), 0.0)
    D = P.two_head_dog(hb, hp, eye_m)
    for e in D["peyes"]:
        e.data.materials.clear(); e.data.materials.append(peye_m)
    # 핏줄 (큰 개 목 → 강아지 목), 빛 덩어리 흐름
    vm = P.NT("vessel")
    vtc = vm.n("ShaderNodeTexCoord")
    vsep = vm.n("ShaderNodeSeparateXYZ"); vm.l(vtc.outputs["Generated"], vsep.inputs[0])
    wv = vm.n("ShaderNodeMath", "vt", _operation="SUBTRACT"); vm.l(vsep.outputs["X"], wv.inputs[0]); wv.inputs[1].default_value = 0.0
    sn = vm.n("ShaderNodeMath", _operation="SINE"); vm.l(vm.math("MULTIPLY", wv.outputs[0], 40.0), sn.inputs[0])
    puls = vm.mr(sn.outputs[0], 0.3, 1.0, 0.3, 1.0)
    vem = vm.n("ShaderNodeEmission", Color=(1.0, 0.08, 0.06, 1)); vk = vm.n("ShaderNodeMath", "vk", _operation="MULTIPLY"); vm.l(puls, vk.inputs[0]); vk.inputs[1].default_value = 9.0
    vm.l(vk.outputs[0], vem.inputs["Strength"]); vm.l(vem.outputs[0], vm.out.inputs[0])
    for k in range(3):
        dz = (k - 1) * 0.025
        pts = [(0.0, 0.36 + k * 0.02, 0.66 + dz), (0.05, 0.4, 0.69 + dz), (0.14, 0.42, 0.72 + dz), (0.2, 0.42, 0.74 + dz * 0.5)]
        v = L.curve_tube(pts, radius=0.006, mat=vm.m, name="vessel"); v.visible_shadow = False
    # 큰 개 심장 (가슴 속 빛 덩어리, 뛰는 박동)
    hm = L.glow("heart", (1.0, 0.1, 0.08), 12.0)
    heart = L.sphere(0.03, loc=(0.0, 0.25, 0.5), mat=hm, name="heart", seg=24); heart.visible_shadow = False
    scan = L.glow("scan", (0.4, 0.9, 1.0), 5.0)
    sr = L.torus(0.55, 0.003, loc=(0, 0, 0.1), mat=scan, name="scanring")
    dust = P.dust(320, (1.2, 1.2, 1.4), rnd)
    rack = L.principled("rack", (0.02, 0.02, 0.025), metal=0.7, rough=0.3)
    for k in range(8):
        a = math.radians(80 + k * 28)
        L.box(0.5, 0.35, 2.2, loc=(math.cos(a) * 3.0, math.sin(a) * 3.0, 1.1), rot=(0, 0, a), mat=rack, name="rack")
        L.box(0.4, 0.01, 0.26, loc=(math.cos(a) * 2.82, math.sin(a) * 2.82, 1.4), rot=(0, 0, a + math.pi / 2), mat=L.glow(f"scr{k}", (0.2, 0.9, 0.5), 1.5), name="screen")
    rim = L.area("rim", (1.0, -1.2, 1.6), (0, 0.2, 0.6), 6, 0.8, (0.4, 0.7, 1.0)); rim.visible_camera = False
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=50, fstop=2.2, focus=1.5)
    cam.data.clip_start = 0.01
    P.portrait_lens(cam, s, 0.7)
    big_root, ph_root, pup_root = D["big_root"], D["ph_root"], D["pup_root"]

    def update(f):
        t = f / (F - 1)
        vm.t.nodes["vt"].inputs[1].default_value = f * 0.01
        hb.t.nodes["sc"].inputs[1].default_value = f * 0.0006; hp.t.nodes["sc"].inputs[1].default_value = f * 0.0006
        beat = math.exp(-((f % 22) / 4.0))
        heart.scale = (1 + 0.35 * beat,) * 3
        hm.node_tree.nodes["Emission"].inputs["Strength"].default_value = 3 + 12 * beat
        sr.location = (0, 0, 0.05 + 1.0 * (0.5 + 0.5 * math.sin(f * 0.02)))
        for o, p, ph in dust:
            o.location = p + Vector((0.03 * math.sin(f * 0.01 + ph), 0.03 * math.cos(f * 0.013 + ph), (f * 0.0006 + ph * 0.2) % 1.4 - p.z))
        # 강아지: 눈 뜸 → 하품 → 깨묾
        e = sm((f - EYE) / 6)
        peye_m.node_tree.nodes["Emission"].inputs["Strength"].default_value = 40 * e * (1 + 0.6 * math.exp(-max(0, f - EYE) / 10))
        for ey in D["peyes"]:
            ey.scale = (1, 1, 0.15 + 0.85 * e)
        hp.t.nodes["em"].inputs["Strength"].default_value = 3.4 + 3.0 * math.exp(-max(0, f - EYE) / 20) * (f >= EYE)
        yawn = sm((f - 260) / 25) * (1 - sm((f - 320) / 25))
        bite = sm((f - 610) / 12) * (1 - sm((f - 660) / 20))
        D["pjaw"].rotation_euler = (0.75 * yawn + 0.5 * bite * (1 - sm((f - 625) / 6)), 0, 0)
        ph_root.rotation_euler = (-0.35 * yawn + 0.1 * math.sin(f * 0.03) * e, 0, 0.9 * bite)
        pup_root.location = (0.2 - 0.05 * bite, 0.42 + 0.03 * bite, 0.74 + 0.05 * bite)
        # 큰 개: 강아지 쪽으로 고개 → 흔들어 떨쳐 내려 함 → 귀 물리면 움찔
        look_ = sm((f - 340) / 30)
        shake = sm((f - 380) / 15) * (1 - sm((f - 520) / 20))
        flinch = sm((f - 625) / 5) * (1 - sm((f - 680) / 30))
        big_root.rotation_euler = (0.1 * flinch, 0.35 * shake * math.sin(f * 0.45), 0.5 * look_ * (1 - shake) - 0.3 * flinch)
        D["bjaw"].rotation_euler = (0.25 * shake * (0.5 + 0.5 * math.sin(f * 0.3)) + 0.35 * flinch, 0, 0)
        # 카메라
        a = math.radians(30 + 55 * sm(t))
        r = 2.4 - 1.2 * sm((t - 0.1) / 0.6)
        cp = Vector((math.sin(a) * r, 0.45 + math.cos(a) * r, 0.75 + 0.15 * sm(t) + 0.03 * math.sin(f * 0.01)))
        tg = Vector((0.08, 0.45, 0.6 + 0.24 * sm((t - 0.1) / 0.6)))
        L.aim(cam, cp, tg)
        cam.data.dof.focus_distance = (cp - tg).length
    return lambda f: update(f * 719.0 / max(1, s["frames"] - 1))
