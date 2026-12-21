"""슬로모션 총알 시험: 밝은 스튜디오(하얀 곡면 배경, 큰 소프트박스), 받침대 두 개 위에 투명한 푸른 얼음 덩어리와 누런 파이크리트 덩어리.
0~330: 총알이 왼쪽에서 날아와(60~110) 얼음을 맞히자 산산조각 — 조각 216개가 사방으로 튀고 하얀 얼음 가루가 퍼짐.
360~719: 카메라가 파이크리트로 옮겨감 — 총알이 맞자(470) 불꽃과 작은 부스러기만 튀고 총알은 위로 튕겨 나감. 덩어리는 멀쩡(움푹 자국만).
카메라: 얼음 덩어리 옆 낮게 → 파이크리트 쪽으로 미끄러지듯. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm
from film import lib3d as L
from mathutils import Vector, Euler
import bpy

ANCHORS = []
HIT1, HIT2 = 110, 470
A = Vector((0, 0, 1.0))          # 얼음 덩어리 중심
B = Vector((1.2, 0, 1.0))        # 파이크리트 중심
S = 0.3


def build(s):
    P.reset(s)
    P.look(exposure=-0.4, bloom=0.5)
    bpy.context.scene.cycles.transmission_bounces = 8
    F = 720
    rnd = random.Random(5)
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.62, 0.72, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
    # 곡면 배경 (하얀 → 푸른 그라데이션)
    bg = P.NT("cyc")
    tc = bg.n("ShaderNodeTexCoord"); sep = bg.n("ShaderNodeSeparateXYZ"); bg.l(tc.outputs["Generated"], sep.inputs[0])
    cr = bg.n("ShaderNodeMix", _data_type="RGBA"); bg.l(sep.outputs["Z"], cr.inputs[0])
    cr.inputs[6].default_value = (0.45, 0.58, 0.72, 1); cr.inputs[7].default_value = (0.03, 0.09, 0.2, 1)
    pb = bg.n("ShaderNodeBsdfPrincipled", Roughness=0.6); bg.l(cr.outputs[2], pb.inputs["Base Color"]); bg.l(pb.outputs[0], bg.out.inputs[0])
    L.box(30, 0.1, 14, loc=(0, 6, 7), mat=bg.m, name="wall")
    L.box(30, 14, 0.1, loc=(0, 0, -0.05), mat=L.principled("floor", (0.7, 0.72, 0.75), rough=0.35), name="floor")
    # 받침대
    ped = L.principled("ped", (0.08, 0.09, 0.1), metal=0.6, rough=0.3)
    for c in (A, B):
        L.cyl(0.22, c.z - S / 2, loc=(c.x, c.y, (c.z - S / 2) / 2), mat=ped, name="ped", verts=48)
    ice = L.principled("ice", (0.75, 0.9, 1.0), rough=0.04)
    ib = ice.node_tree.nodes["Principled BSDF"]; ib.inputs["Transmission Weight"].default_value = 1.0; ib.inputs["IOR"].default_value = 1.31
    L.add_bump(ice, "noise", 40.0, 0.08, 0.004)
    pyk = L.principled("pyk", (0.3, 0.22, 0.13), rough=0.65)
    pb2 = pyk.node_tree.nodes["Principled BSDF"]; pb2.inputs["Subsurface Weight"].default_value = 0.15
    L.add_bump(pyk, "noise", 60.0, 0.4, 0.003)
    # 얼음: 6x6x6 조각
    n = 6; d = S / n
    shards = []
    for i in range(n):
        for j in range(n):
            for k in range(n):
                p = A + Vector(((i + 0.5) * d - S / 2, (j + 0.5) * d - S / 2, (k + 0.5) * d - S / 2))
                o = L.box(d * rnd.uniform(0.9, 1.0), d * rnd.uniform(0.9, 1.0), d * rnd.uniform(0.9, 1.0), loc=p, mat=ice, name="shard")
                rel = (p - A)
                v = (rel.normalized() * rnd.uniform(0.6, 1.6) + Vector((1.2 * (1 - (i / n)), 0, 0.3))) * rnd.uniform(0.6, 1.2)
                spin = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * 8
                shards.append((o, p, v, spin))
    pk = L.box(S, S, S, loc=B, mat=pyk, name="pykrete", bevel=0.01)
    solid = L.box(S, S, S, loc=A, mat=ice, name="iceblock", bevel=0.004)
    dent = L.sphere(0.03, loc=B + Vector((-S / 2, 0, 0.02)), mat=L.principled("dent", (0.3, 0.26, 0.2), rough=0.8), name="dent", seg=16)
    dent.scale = (0.3, 1, 1); dent.hide_render = True
    # 총알
    brass = L.principled("brass", (0.8, 0.55, 0.25), metal=1.0, rough=0.2)
    bul = L.cyl(0.0045, 0.03, rot=(0, math.pi / 2, 0), mat=brass, name="bullet", verts=24)
    tip = L.sphere(0.0045, mat=brass, name="tip", seg=16); tip.parent = bul; tip.location = (0, 0, 0.015)
    trail = L.cyl(0.0015, 0.6, rot=(0, math.pi / 2, 0), mat=L.glow("trail", (1.0, 0.9, 0.7), 3.0), name="trail", verts=8)
    # 얼음 가루 + 불꽃
    powder = P.cloud_volume("powder", density=0.0, scale=4.0, dark=0.0, aniso=0.3)
    pv = L.sphere(1.0, loc=A, mat=powder.m, name="powder", seg=24); pv.scale = (0.3, 0.3, 0.3)
    sparks = []
    spm = L.glow("spark", (1.0, 0.6, 0.2), 30.0)
    for k in range(80):
        o = L.sphere(0.003, mat=spm, name="spark", seg=8); o.hide_render = True
        dv = Vector((-rnd.uniform(0.3, 1.0), rnd.uniform(-1, 1), rnd.uniform(-0.5, 1.2))).normalized() * rnd.uniform(0.6, 2.0)
        sparks.append((o, dv))
    chips = []
    for k in range(30):
        o = L.box(0.012, 0.01, 0.008, mat=pyk, name="chip"); o.hide_render = True
        dv = Vector((-rnd.uniform(0.3, 1.0), rnd.uniform(-1, 1), rnd.uniform(-0.2, 1.0))) * rnd.uniform(0.3, 0.9)
        chips.append((o, dv))
    # 조명: 큰 소프트박스 두 개 + 뒤 테두리
    L.area("key", (-1.5, -2.5, 2.6), (0.6, 0, 1.0), 450, 2.5, (1.0, 0.97, 0.92)).visible_camera = False
    L.area("fill", (2.5, -2.0, 1.6), (0.6, 0, 1.0), 300, 2.0, (0.8, 0.9, 1.0)).visible_camera = False
    L.area("rim", (0.6, 3.0, 2.2), (0.6, 0, 1.0), 600, 1.5, (0.7, 0.85, 1.0)).visible_camera = False
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=60, fstop=2.8, focus=1.2)
    cam.data.clip_start = 0.01
    P.portrait_lens(cam, s, 0.75)

    def bullet_at(f, hit, target, ric):
        x0 = target.x - S / 2
        if f < hit:
            u = (f - (hit - 50)) / 50.0
            p = Vector((x0 - 1.6 * (1 - u), 0, target.z + 0.02))
            return p, Vector((1, 0, 0)), u >= 0
        if not ric:
            return None, None, False
        dt = (f - hit) / 30.0
        p = Vector((x0 - 0.02 - 0.5 * dt, 0.1 * dt, target.z + 0.02 + 0.9 * dt))
        return p, Vector((-0.5, 0.1, 0.9)).normalized(), dt < 1.5

    def update(f):
        t = f / (F - 1)
        # 총알 1 (얼음)
        if f < HIT1 + 1:
            p, dv, vis = bullet_at(f, HIT1, A, False)
        else:
            p, dv, vis = bullet_at(f, HIT2, B, True)
            if f < HIT2 - 50:
                vis = False
        bul.hide_render = not vis or p is None; trail.hide_render = bul.hide_render
        if vis and p is not None:
            bul.location = p; trail.location = p - dv * 0.32
            bul.rotation_euler = dv.to_track_quat("Z", "Y").to_euler(); trail.rotation_euler = bul.rotation_euler
        # 얼음 깨짐
        dt = max(0.0, (f - HIT1) / 90.0)
        solid.hide_render = f >= HIT1
        for o, p0, v, spin in shards:
            o.hide_render = f < HIT1
            if f < HIT1:
                o.location = p0; o.rotation_euler = (0, 0, 0)
            else:
                pos = p0 + v * dt * 1.0 + Vector((0, 0, -2.0 * dt * dt))
                if pos.z < 0.02:
                    pos.z = 0.02
                o.location = pos; o.rotation_euler = Euler(spin * dt)
        powder.t.nodes["dens"].inputs[1].default_value = 3.0 * math.exp(-max(0, f - HIT1) / 60) * (f >= HIT1)
        g = 1 + 2.5 * sm((f - HIT1) / 90)
        pv.scale = (0.18 * g, 0.18 * g, 0.16 * g)
        powder.t.nodes["mp"].inputs["Location"].default_value = (f * 0.002, 0, f * 0.001)
        # 파이크리트: 불꽃 + 부스러기
        e = max(0.0, (f - HIT2) / 40.0)
        hp = B + Vector((-S / 2 - 0.005, 0, 0.02))
        for o, dv in sparks:
            o.hide_render = not (HIT2 <= f < HIT2 + 40)
            o.location = hp + dv * e * 0.5 + Vector((0, 0, -0.6 * e * e))
            o.scale = (1 + 4 * e,) * 3
        spm.node_tree.nodes["Emission"].inputs["Strength"].default_value = 30 * math.exp(-e * 2)
        for o, dv in chips:
            o.hide_render = f < HIT2
            pos = hp + dv * e * 0.6 + Vector((0, 0, -1.2 * e * e))
            pos.z = max(pos.z, 0.005 if pos.x < B.x - 0.24 or abs(pos.y) > 0.24 else B.z + S / 2)
            o.location = pos; o.rotation_euler = (e * 5, e * 3, 0)
        dent.hide_render = f < HIT2
        # 카메라
        k = sm((t - 0.4) / 0.2)
        c1 = Vector((-0.55, -1.0, 1.05)) + Vector((0.05 * t, 0.15 * t, 0.0))
        tg1 = A + Vector((-0.05, 0, 0))
        c2 = Vector((0.65, -0.9, 1.08)) + Vector((0.1 * (t - 0.6), 0.1 * (t - 0.6), 0))
        tg2 = B + Vector((-0.1, 0, 0.05))
        cp = c1.lerp(c2, k); tg = tg1.lerp(tg2, k)
        L.aim(cam, cp, tg)
        cam.data.dof.focus_distance = (cp - tg).length
    return lambda f: update(f * 719.0 / max(1, s["frames"] - 1))
