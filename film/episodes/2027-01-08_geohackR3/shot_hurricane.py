"""허리케인 (4장): 아주 높은 하늘에서 내려다본 거대한 소용돌이 구름 — 하얀 나선 팔이 천천히 돌고 가운데엔 뻥 뚫린 눈.
카메라가 눈 쪽으로 내려가며 다가가면(200~) 눈을 둘러싼 거대한 구름 벽(경기장처럼)이 솟아 보이고, 아래로 어두운 바다.
작은 수송기 한 대가 눈 벽 쪽으로 날아 들어감(400~). 번개가 벽 속에서 번쩍. 단위 1 = 1km. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm
from film import lib3d as L
from mathutils import Vector
import bpy

ANCHORS = []
EYE = 14.0


def spiral_mat(name="spiral", R=300.0):
    nt = P.NT(name)
    tc = nt.n("ShaderNodeTexCoord")
    sp = nt.n("ShaderNodeSeparateXYZ"); nt.l(tc.outputs["Object"], sp.inputs[0])
    ang = nt.n("ShaderNodeMath", _operation="ARCTAN2"); nt.l(sp.outputs["Y"], ang.inputs[0]); nt.l(sp.outputs["X"], ang.inputs[1])
    ln = nt.n("ShaderNodeVectorMath", _operation="LENGTH"); nt.l(tc.outputs["Object"], ln.inputs[0])
    lg = nt.math("LOGARITHM", nt.math("ADD", nt.math("DIVIDE", ln.outputs["Value"], R), 0.02), 2.718)
    rot = nt.n("ShaderNodeValue", "rot"); rot.outputs[0].default_value = 0.0
    arg = nt.math("ADD", nt.math("ADD", nt.math("MULTIPLY", ang.outputs[0], 3.0), nt.math("MULTIPLY", lg, 6.0)), rot.outputs[0])
    sn = nt.math("SINE", arg)
    nz = nt.n("ShaderNodeTexNoise", Scale=6.0 / R, Detail=12.0, Roughness=0.62); nt.l(tc.outputs["Object"], nz.inputs["Vector"])
    v = nt.math("ADD", nt.math("MULTIPLY", sn, 0.35), nt.math("MULTIPLY", nz.outputs["Fac"], 1.0))
    radial = nt.mr(ln.outputs["Value"], R, R * 0.35, 0.0, 1.0)
    eye = nt.mr(ln.outputs["Value"], EYE * 1.1, EYE * 2.0, 0.0, 1.0)
    a = nt.math("MULTIPLY", nt.math("MULTIPLY", nt.mr(v, 0.35, 0.65, 0.0, 1.0, "SMOOTHSTEP"), radial), eye)
    pb = nt.n("ShaderNodeBsdfPrincipled", Roughness=0.9); pb.inputs["Base Color"].default_value = (0.92, 0.93, 0.95, 1)
    bp = nt.n("ShaderNodeBump", Strength=0.8, Distance=0.5); nt.l(nz.outputs["Fac"], bp.inputs["Height"]); nt.l(bp.outputs[0], pb.inputs["Normal"])
    tr = nt.n("ShaderNodeBsdfTransparent")
    mx = nt.n("ShaderNodeMixShader"); nt.l(a, mx.inputs[0]); nt.l(tr.outputs[0], mx.inputs[1]); nt.l(pb.outputs[0], mx.inputs[2])
    nt.l(mx.outputs[0], nt.out.inputs[0])
    return nt


def build(s):
    P.reset(s)
    P.look(exposure=0.0, bloom=0.6)
    bpy.context.scene.cycles.volume_bounces = 1
    F = 720
    rnd = random.Random(73)
    w, _ = P.day_sky(elev=35, rot=220, strength=0.12, haze=0.6)
    P.sun(direction=Vector((-0.3, 0.25, -0.92)).normalized(), energy=5.5, angle=0.6, color=(1.0, 0.96, 0.9))
    sea = L.principled("sea", (0.003, 0.02, 0.04), rough=0.15)
    L.box(4000, 4000, 0.01, loc=(0, 0, 0), mat=sea, name="sea")
    # 나선 구름 층 세 겹 (높이 조금씩 다르게)
    layers = []
    for k, (z, sc) in enumerate(((9.0, 1.0), (11.5, 0.9), (13.5, 0.75))):
        nt = spiral_mat(f"sp{k}", 300 * sc)
        o = L.cyl(300 * sc, 0.01, loc=(0, 0, z), mat=nt.m, name="spiral", verts=128)
        layers.append((o, nt, 0.6 + 0.25 * k))
    # 눈 벽 (부피, 경기장 모양): 고리 따라 구름 덩어리 24개
    wall = []
    for k in range(24):
        a = 2 * math.pi * k / 24
        cv = P.cloud_volume(f"ew{k}", density=0.5, scale=1.5, dark=0.1, aniso=0.3)
        o = L.sphere(1.0, loc=(math.cos(a) * (EYE + 8), math.sin(a) * (EYE + 8), 7), mat=cv.m, name="ew", seg=16)
        o.scale = (11, 11, 8)
        wall.append((o, cv, a))
    low = P.cloud_volume("low", density=0.25, scale=2.0, dark=0.0, aniso=0.4)
    lw = L.cyl(EYE * 0.9, 1.0, loc=(0, 0, 1.0), mat=low.m, name="lowcloud", verts=48)
    plane, props = P.plane_c130(name="hp", scale=0.001 * 3)
    bolt = P.point("bolt", (EYE + 6, 0, 6), 0, (0.8, 0.85, 1.0), r=2)
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=24)
    cam.data.clip_start = 0.005; cam.data.clip_end = 20000
    P.portrait_lens(cam, s, 0.72)

    def update(f):
        t = f / (F - 1)
        for o, nt, spd in layers:
            o.rotation_euler.z = f * 0.0012 * spd
        for o, cv, a0 in wall:
            a = a0 + f * 0.002
            o.location = (math.cos(a) * (EYE + 8), math.sin(a) * (EYE + 8), 7)
            cv.t.nodes["mp"].inputs["Location"].default_value = (f * 0.002, 0, -f * 0.001)
        u = sm(t / 0.75)
        # 비행기: 눈 바깥에서 벽 쪽으로
        pa = math.radians(-60) + f * 0.0015
        pr = EYE + 1.0 + 6 * (1 - sm((f - 380) / 300))
        pp = Vector((math.cos(pa) * pr, math.sin(pa) * pr, 3.0))
        plane.location = pp
        plane.rotation_euler = (0, 0.3, pa + math.pi)
        fl = 1.0 if any(0 <= f - tb < 5 for tb in (430, 437, 590, 660)) else 0.0
        bolt.data.energy = 8e5 * fl
        # 카메라: 200km 위 → 눈 안쪽 높이 6km 로 내려가며 둘레를 돎
        alt = 220 * (1 - u) + 5.5 * u
        rr = 60 * (1 - u) + (EYE - 4) * u
        a = math.radians(200) + 0.6 * t
        cp = Vector((math.cos(a) * rr, math.sin(a) * rr, alt))
        tg = Vector((0, 0, 0)).lerp(pp + Vector((0, 0, 2)), sm((t - 0.55) / 0.3))
        L.aim(cam, cp, tg)
    return lambda f: update(f * 719.0 / max(1, s["frames"] - 1))
