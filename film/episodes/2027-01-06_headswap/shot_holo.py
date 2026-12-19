"""홀로그램 원숭이 (훅·본편): 어두운 실험실, 반사되는 검은 바닥 위에 홀로그램 원숭이 — 몸(주황 빛)과 머리(푸른 빛)가 서로 다른 색.
목에서 붉게 빛나는 핏줄 네 가닥이 몸에서 머리로 이어지고, 빛 덩어리가 위로 흘러 올라감. 스캔 고리가 아래위로 훑고, 공중엔 빛 먼지.
300 에 머리의 두 눈이 번쩍 뜨임(밝은 흰빛) → 머리가 천천히 고개를 돌림. 카메라: 몸 옆에서 시작해 머리 앞쪽으로 돌며 다가감. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm
from film import lib3d as L
from mathutils import Vector
import bpy

ANCHORS = []
EYE = 300


def build(s):
    P.reset(s)
    P.look(exposure=0.0, bloom=0.9)
    F = 720
    rnd = random.Random(6)
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.0, 0.002, 0.006, 1)
    # 반사 바닥 + 격자
    fl = P.NT("floor")
    tc = fl.n("ShaderNodeTexCoord")
    br = fl.n("ShaderNodeTexBrick", Scale=4.0); br.inputs["Mortar Size"].default_value = 0.01
    br.inputs["Color1"].default_value = (0.01, 0.012, 0.015, 1); br.inputs["Color2"].default_value = (0.012, 0.014, 0.018, 1); br.inputs["Mortar"].default_value = (0.1, 0.35, 0.5, 1)
    fl.l(tc.outputs["Object"], br.inputs["Vector"])
    pb = fl.n("ShaderNodeBsdfPrincipled", Roughness=0.12, Metallic=0.6); fl.l(br.outputs["Color"], pb.inputs["Base Color"])
    em = fl.n("ShaderNodeEmission", Strength=0.6); fl.l(fl.math("MULTIPLY", br.outputs["Fac"], 1.0), em.inputs["Strength"]); em.inputs["Color"].default_value = (0.1, 0.4, 0.6, 1)
    ad = fl.n("ShaderNodeAddShader"); fl.l(pb.outputs[0], ad.inputs[0]); fl.l(em.outputs[0], ad.inputs[1]); fl.l(ad.outputs[0], fl.out.inputs[0])
    L.box(8, 8, 0.02, loc=(0, 0, -0.01), mat=fl.m, name="floor")
    # 받침 원판 (빛나는 테두리)
    ring = L.glow("pad", (0.3, 0.8, 1.0), 6.0)
    L.cyl(0.32, 0.03, loc=(0, 0, 0.015), mat=L.principled("padm", (0.02, 0.02, 0.025), metal=0.8, rough=0.2), name="pad", verts=64)
    L.torus(0.32, 0.006, loc=(0, 0, 0.032), mat=ring, name="padring")
    # 원숭이: 몸(주황) + 머리(파랑)
    hb = P.holo("hbody", (1.0, 0.45, 0.15), 2.2)
    hh = P.holo("hhead", (0.3, 0.75, 1.0), 2.6)
    eye_m = L.glow("eyes", (1.0, 1.0, 1.0), 0.0)
    body = P.monkey_body(hb.m, "mbody"); body.location = (0, 0, 0.03)
    head_root = L.empty("head_root", loc=(0, 0.005, 0.385))
    head, eyes = P.monkey_head(hh.m, eye_m, "mhead"); head.parent = head_root; head.location = (0, 0, 0)
    for o in (body, head):
        o.visible_shadow = False
    # 목 이음매 (빛나는 고리 = 꿰맨 자리)
    seam = L.glow("seam", (1.0, 0.85, 0.6), 4.0)
    L.torus(0.05, 0.003, loc=(0, 0.0, 0.335), mat=seam, name="seam")
    # 핏줄 네 가닥 (몸 → 머리), 빛 덩어리가 위로 흐름
    vm = P.NT("vessel")
    vtc = vm.n("ShaderNodeTexCoord")
    vsep = vm.n("ShaderNodeSeparateXYZ"); vm.l(vtc.outputs["Object"], vsep.inputs[0])
    wv = vm.n("ShaderNodeMath", "vt", _operation="SUBTRACT"); vm.l(vsep.outputs["Z"], wv.inputs[0]); wv.inputs[1].default_value = 0.0
    sn = vm.n("ShaderNodeMath", _operation="SINE"); vm.l(vm.math("MULTIPLY", wv.outputs[0], 90.0), sn.inputs[0])
    puls = vm.mr(sn.outputs[0], 0.4, 1.0, 0.3, 1.0)
    vem = vm.n("ShaderNodeEmission", Color=(1.0, 0.08, 0.06, 1)); vk = vm.n("ShaderNodeMath", "vk", _operation="MULTIPLY"); vm.l(puls, vk.inputs[0]); vk.inputs[1].default_value = 8.0
    vm.l(vk.outputs[0], vem.inputs["Strength"]); vm.l(vem.outputs[0], vm.out.inputs[0])
    for k, (sx, sy) in enumerate(((-0.02, 0.025), (0.02, 0.025), (-0.03, -0.015), (0.03, -0.015))):
        pts = [(sx * 1.6, sy, 0.25), (sx * 1.3, sy * 1.2, 0.3), (sx, sy, 0.335), (sx * 0.9, sy * 0.8, 0.36), (sx * 0.7, sy * 0.6, 0.385)]
        v = L.curve_tube(pts, radius=0.0045, mat=vm.m, name="vessel"); v.visible_shadow = False
    # 스캔 고리 + 빛 먼지
    scan = L.glow("scan", (0.4, 0.9, 1.0), 5.0)
    sr = L.torus(0.25, 0.002, loc=(0, 0, 0.1), mat=scan, name="scanring")
    dust_m = L.glow("dust", (0.6, 0.85, 1.0), 3.0)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1.0)
    dp = bpy.context.object; dp.data.materials.append(dust_m); dp.hide_render = True
    dust = []
    for k in range(260):
        o = bpy.data.objects.new("d", dp.data); bpy.context.collection.objects.link(o)
        o.scale = (rnd.uniform(0.0008, 0.002),) * 3; o.visible_shadow = False
        dust.append((o, Vector((rnd.uniform(-0.6, 0.6), rnd.uniform(-0.6, 0.6), rnd.uniform(0, 0.8))), rnd.uniform(0, 6)))
    # 주변 장비 실루엣 (선반·모니터 빛)
    rack = L.principled("rack", (0.02, 0.02, 0.025), metal=0.7, rough=0.3)
    for k in range(6):
        a = math.radians(100 + k * 32)
        L.box(0.35, 0.25, 1.6, loc=(math.cos(a) * 2.0, math.sin(a) * 2.0, 0.8), rot=(0, 0, a), mat=rack, name="rack")
        L.box(0.28, 0.01, 0.18, loc=(math.cos(a) * 1.87, math.sin(a) * 1.87, 1.1), rot=(0, 0, a + math.pi / 2), mat=L.glow(f"scr{k}", (0.2, 0.9, 0.5), 1.5), name="screen")
    rim = L.area("rim", (0.6, -0.8, 1.0), (0, 0, 0.3), 4, 0.5, (0.4, 0.7, 1.0)); rim.visible_camera = False
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=50, fstop=2.0, focus=0.8)
    cam.data.clip_start = 0.01
    P.portrait_lens(cam, s, 0.7)

    def update(f):
        t = f / (F - 1)
        vm.t.nodes["vt"].inputs[1].default_value = f * 0.004
        hb.t.nodes["sc"].inputs[1].default_value = f * 0.0006; hh.t.nodes["sc"].inputs[1].default_value = f * 0.0006
        sr.location = (0, 0, 0.05 + 0.45 * (0.5 + 0.5 * math.sin(f * 0.02)))
        for o, p, ph in dust:
            o.location = p + Vector((0.02 * math.sin(f * 0.01 + ph), 0.02 * math.cos(f * 0.013 + ph), (f * 0.0004 + ph * 0.1) % 0.8 - p.z * 0.0))
        e = sm((f - EYE) / 6)
        eye_m.node_tree.nodes["Emission"].inputs["Strength"].default_value = 40 * e * (1 + 0.5 * math.exp(-max(0, f - EYE) / 10))
        for ey in eyes:
            ey.scale = (1, 1, 0.15 + 0.85 * e)
        hh.t.nodes["em"].inputs["Strength"].default_value = 2.6 + 3.0 * math.exp(-max(0, f - EYE) / 20) * (f >= EYE)
        # 눈 뜬 뒤 고개를 천천히 돌림
        turn = sm((f - EYE - 40) / 200)
        head_root.rotation_euler = (0.08 * math.sin(f * 0.02) * turn, 0, 0.6 * turn - 0.25 * sm((f - EYE - 260) / 120))
        a = math.radians(-120 + 110 * sm(t))
        r = 1.1 - 0.55 * sm((t - 0.25) / 0.5)
        z = 0.32 + 0.12 * sm((t - 0.2) / 0.5)
        cp = Vector((math.sin(a) * r, math.cos(a) * r, z + 0.05 * math.sin(f * 0.01)))
        tg = Vector((0, 0.02, 0.22 + 0.18 * sm((t - 0.2) / 0.5)))
        L.aim(cam, cp, tg)
        cam.data.dof.focus_distance = (cp - tg).length
    return lambda f: update(f * 719.0 / max(1, s["frames"] - 1))
