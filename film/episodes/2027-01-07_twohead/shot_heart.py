"""심장 하나, 머리 둘: 어둠 속 커다란 홀로그램 심장(붉은 빛, 쿵쿵 뜀). 위로 뻗은 대동맥이 두 갈래로 나뉘어 하나는 큰 개 머리(주황), 하나는 강아지 머리(파랑)로.
뛸 때마다 빛 덩어리가 핏줄을 타고 두 머리로 올라감. 420~ 강아지 쪽 갈래가 붉게 깜빡이며 흐름이 끊기고, 강아지 머리가 꺼져 감(거부 반응).
카메라: 심장 가까이서 시작해 뒤로 빠지며 위로 올라가 두 머리까지 보여 줌. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm
from film import lib3d as L
from mathutils import Vector
import bpy

ANCHORS = []
FAIL = 420


def build(s):
    P.reset(s)
    P.look(exposure=0.0, bloom=1.0)
    F = 720
    rnd = random.Random(3)
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.004, 0.0, 0.002, 1)
    hm = P.holo("heart", (1.0, 0.12, 0.08), 3.0)
    heart = P.mb("heart", [dict(type="ELLIPSOID", co=(-0.05, 0, 0.0), r=0.22, size=(0.9, 0.8, 1.0)),
                           dict(type="ELLIPSOID", co=(0.08, 0.02, 0.03), r=0.2, size=(0.85, 0.8, 0.95)),
                           dict(type="ELLIPSOID", co=(0.0, 0.0, -0.14), r=0.16, size=(0.8, 0.7, 1.0)),
                           P._cap((0.0, 0.0, -0.18), (0.04, 0.0, -0.3), 0.07),
                           P._cap((0.02, 0.0, 0.12), (0.03, 0.0, 0.28), 0.07),
                           P._cap((-0.08, 0.02, 0.1), (-0.12, 0.03, 0.22), 0.05)],
                 res=0.006, thr=0.6, mat=hm.m)
    core = L.glow("core", (1.0, 0.2, 0.1), 6.0)
    cs = L.sphere(0.06, loc=(0, 0, -0.02), mat=core, name="core", seg=24)
    # 핏줄: 대동맥 → 두 갈래 (큰 개 / 강아지)
    def vessel(name, pts, color):
        vm = P.NT(name)
        tc = vm.n("ShaderNodeTexCoord"); sep = vm.n("ShaderNodeSeparateXYZ"); vm.l(tc.outputs["Generated"], sep.inputs[0])
        wv = vm.n("ShaderNodeMath", "vt", _operation="SUBTRACT"); vm.l(sep.outputs["X"], wv.inputs[0]); wv.inputs[1].default_value = 0.0
        sn = vm.n("ShaderNodeMath", _operation="SINE"); vm.l(vm.math("MULTIPLY", wv.outputs[0], 30.0), sn.inputs[0])
        puls = vm.mr(sn.outputs[0], 0.5, 1.0, 0.15, 1.0)
        em = vm.n("ShaderNodeEmission", "em", Color=(*color, 1)); vk = vm.n("ShaderNodeMath", "vk", _operation="MULTIPLY"); vm.l(puls, vk.inputs[0]); vk.inputs[1].default_value = 10.0
        vm.l(vk.outputs[0], em.inputs["Strength"]); vm.l(em.outputs[0], vm.out.inputs[0])
        o = L.curve_tube(pts, radius=0.035, mat=vm.m, name=name)
        return vm, o
    trunk = [(0.03, 0, 0.25), (0.03, 0, 0.6), (0.03, 0, 0.95)]
    va, _ = vessel("va", trunk, (1.0, 0.1, 0.06))
    vb, _ = vessel("vb", [(0.03, 0, 0.95), (-0.2, 0, 1.3), (-0.45, 0.0, 1.75), (-0.55, 0, 2.15)], (1.0, 0.1, 0.06))
    vp, _ = vessel("vp", [(0.03, 0, 0.95), (0.25, 0, 1.25), (0.45, 0.0, 1.6), (0.52, 0, 1.95)], (1.0, 0.1, 0.06))
    # 두 머리 (홀로그램)
    hb = P.holo("hb", (1.0, 0.45, 0.15), 2.4)
    hp = P.holo("hp", (0.3, 0.75, 1.0), 3.0)
    eye = L.glow("eye", (1.0, 1.0, 1.0), 20.0)
    peye = L.glow("peye", (1.0, 1.0, 1.0), 20.0)
    bh, _, _ = P.dog_head(hb.m, eye, "bigh", 2.6, False); bh.location = (-0.58, 0, 2.12); bh.rotation_euler = (0.15, 0, math.radians(165))
    ph, _, pe = P.dog_head(hp.m, peye, "puph", 2.1, True); ph.location = (0.53, 0, 1.92); ph.rotation_euler = (0.15, 0, math.radians(-165))
    # 아래 받침 고리, 데이터 고리
    ring = L.glow("ring", (1.0, 0.3, 0.25), 4.0)
    rings = [L.torus(0.4 + 0.12 * k, 0.003, loc=(0, 0, -0.45 - 0.02 * k), mat=ring, name="r") for k in range(3)]
    dust = P.dust(300, (1.6, 1.6, 2.6), rnd, color=(1.0, 0.5, 0.4))
    for o in bpy.data.objects:
        if o.type == "MESH":
            o.visible_shadow = False
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=40, fstop=2.4, focus=1.0)
    P.portrait_lens(cam, s, 0.7)

    def update(f):
        t = f / (F - 1)
        fail = sm((f - FAIL) / 80)
        period = 20 + 18 * fail
        ph_ = (f % period) / period
        beat = math.exp(-ph_ * 6) + 0.5 * math.exp(-max(0, ph_ - 0.18) * 8) * (ph_ > 0.18)
        heart.scale = (1 + 0.08 * beat,) * 3
        hm.t.nodes["em"].inputs["Strength"].default_value = 2.5 + 3.5 * beat
        core.node_tree.nodes["Emission"].inputs["Strength"].default_value = 1.5 + 6 * beat
        hm.t.nodes["sc"].inputs[1].default_value = f * 0.0008
        hb.t.nodes["sc"].inputs[1].default_value = f * 0.0008; hp.t.nodes["sc"].inputs[1].default_value = f * 0.0008
        spd = 0.03 * (1 - 0.6 * fail)
        for vm in (va, vb):
            vm.t.nodes["vt"].inputs[1].default_value = f * spd
        vp.t.nodes["vt"].inputs[1].default_value = FAIL * 0.03 + max(0, f - FAIL) * 0.03 * (1 - fail)
        flick = 1.0 if f < FAIL else (1.0 if math.sin(f * 1.3) * math.sin(f * 0.41) > -0.3 else 0.2)
        vp.t.nodes["vk"].inputs[1].default_value = 10.0 * (1 - 0.8 * fail) * flick
        vp.t.nodes["em"].inputs["Color"].default_value = (1.0, 0.1 + 0.0 * fail, 0.06, 1)
        hp.t.nodes["em"].inputs["Strength"].default_value = 3.0 * (1 - 0.8 * fail) * flick
        peye.node_tree.nodes["Emission"].inputs["Strength"].default_value = 20 * (1 - fail)
        for k, r in enumerate(rings):
            r.rotation_euler = (0.2 * math.sin(f * 0.01 + k), 0.2 * math.cos(f * 0.013 + k), 0)
        for o, p, phs in dust:
            o.location = p + Vector((0.03 * math.sin(f * 0.01 + phs), 0.03 * math.cos(f * 0.012 + phs), (f * 0.001 + phs * 0.3) % 2.6 - p.z - 0.5))
        u = sm(t)
        a = math.radians(-20 + 50 * u)
        r = 0.9 + 1.9 * u
        cp = Vector((math.sin(a) * r, -math.cos(a) * r, 0.05 + 1.15 * u))
        tg = Vector((0, 0, 0.0 + 1.05 * u))
        L.aim(cam, cp, tg)
        cam.data.dof.focus_distance = (cp - tg).length
    return lambda f: update(f * 719.0 / max(1, s["frames"] - 1))
