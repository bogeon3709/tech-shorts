"""틈 확대 (크기 과장): 원판 표면이 오른쪽→왼쪽으로 빠르게 흐르고, 세라믹 슬라이더가 그 위에 얇은 틈을 두고 떠 있음.
틈 뒤에서 빛이 새어 나와 '날고 있음'을 보여 줌. 130~ 거대한 먼지 알갱이가 표면을 타고 다가와 170 충돌 →
슬라이더가 튕기고 불꽃, 표면에 빛나는 긁힘 자국이 생겨 흘러감. 0~299. 단위는 임의(그림용)."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from film import lib3d as L
from mathutils import Vector
import bpy

ANCHORS = ["a_gap", "a_dust", "a_slider", "a_scratch"]
HIT = 170
SPEED = 0.16  # 표면 흐름 (단위/프레임)


def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def surface_mat():
    m = bpy.data.materials.new("surf"); m.use_nodes = True
    nt = m.node_tree; pb = nt.nodes["Principled BSDF"]
    pb.inputs["Base Color"].default_value = (0.55, 0.56, 0.6, 1); pb.inputs["Metallic"].default_value = 1.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.name = "flow"
    mp.inputs["Scale"].default_value = (0.05, 3.0, 1.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 6.0; nz.inputs["Detail"].default_value = 8.0
    nt.links.new(mp.outputs[0], nz.inputs["Vector"])
    rr = nt.nodes.new("ShaderNodeMapRange"); rr.inputs[3].default_value = 0.08; rr.inputs[4].default_value = 0.22
    nt.links.new(nz.outputs["Fac"], rr.inputs[0]); nt.links.new(rr.outputs[0], pb.inputs["Roughness"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.12; bump.inputs["Distance"].default_value = 0.01
    nt.links.new(nz.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs[0], pb.inputs["Normal"])
    return m


_ry = {}


def rnd_y(o):
    if o.name not in _ry:
        _ry[o.name] = random.Random(o.name).uniform(-1.0, 1.0)
    return _ry[o.name]


def build(s):
    L.reset(1080, 1920)
    L.world("studio_small_09", strength=0.08, rot=2.2, bg=(0.003, 0.004, 0.007))
    rnd0 = random.Random(11)
    sm_ = surface_mat()
    L.box(120, 60, 0.4, loc=(0, 10, -0.2), mat=sm_, name="surface")
    cer = L.add_bump(L.principled("cer", (0.035, 0.034, 0.036), rough=0.22, metal=0.3, coat=0.5, coat_rough=0.15), "noise", 60, 0.25, 0.003)
    gold = L.principled("gold", (1.0, 0.72, 0.32), rough=0.18, metal=1.0)
    steel = L.principled("st", (0.72, 0.73, 0.76), rough=0.2, metal=1.0)
    sl = L.empty("slider", loc=(0, 0, 0.0))
    GAP = 0.06
    # 슬라이더 몸통 + 바닥 레일(공기 받는 면)
    L.box(3.0, 2.4, 0.9, loc=(0, 0, GAP + 0.12 + 0.45), bevel=0.04, mat=cer, parent=sl, name="body")
    for y in (-0.85, 0.85):
        L.box(2.6, 0.45, 0.12, loc=(0.1, y, GAP + 0.06), bevel=0.02, mat=cer, parent=sl, name="rail")
    L.box(0.35, 0.6, 0.12, loc=(-1.25, 0, GAP + 0.06), bevel=0.02, mat=cer, parent=sl, name="pad")
    # 읽기·쓰기 소자 (뒤끝의 작은 금속 띠)
    for k in range(6):
        L.box(0.03, 0.22, 0.16, loc=(-1.52, -0.9 + k * 0.36, GAP + 0.75), bevel=0.01, mat=gold, parent=sl, name=f"pad{k}")
    L.box(0.06, 0.4, 0.5, loc=(-1.52, 0, GAP + 0.35), mat=L.principled("rw", (0.95, 0.75, 0.4), rough=0.2, metal=1.0), parent=sl, name="rw")
    # 위쪽 짐벌·서스펜션 판
    L.box(5.5, 1.2, 0.06, loc=(1.5, 0, GAP + 1.25), mat=steel, parent=sl, name="flex")
    L.box(14, 2.0, 0.08, loc=(8.5, 0, GAP + 1.45), rot=(0, math.radians(-3), 0), mat=steel, parent=sl, name="susp")
    # 틈 뒤에서 새는 빛
    L.area("gapback", (0, 6, GAP * 0.5), (0, 0, GAP * 0.5), 400, 1.5, (0.55, 0.85, 1.0), size_y=0.05)
    L.area("key", (-2, -9, 6), (0, 0, 0.5), 2200, 6, (0.9, 0.93, 1.0))
    L.area("rim", (8, 5, 3), (0, 0, 0.5), 1400, 4, (1.0, 0.65, 0.4))
    L.area("blue", (-8, 4, 2), (0, 0, 0.5), 900, 4, (0.4, 0.6, 1.0))
    bk = L.glow("bokeh", (0.5, 0.75, 1.0), 6.0)
    bk2 = L.glow("bokeh2", (1.0, 0.7, 0.4), 5.0)
    for k in range(14):
        L.sphere(0.9, loc=(-40 + k * 8 + rnd0.uniform(-3, 3), 45 + rnd0.uniform(0, 20), rnd0.uniform(2, 10)), mat=(bk if k % 3 else bk2), name=f"bk{k}", seg=12)
    # 먼지: 울퉁불퉁한 바위 (틈보다 훨씬 큼)
    dust = L.sphere(1.1, loc=(30, 0.3, 1.1), mat=L.add_bump(L.principled("dust", (0.13, 0.11, 0.09), rough=0.95), "noise", 5, 1.2, 0.08), name="dust", seg=48)
    dsp = dust.modifiers.new("dsp", "DISPLACE")
    tex = bpy.data.textures.new("dt", "VORONOI"); tex.noise_scale = 0.35
    dsp.texture = tex; dsp.strength = 0.45
    # 긁힘 자국 (빛나는 홈) — 충돌 뒤 생겨 표면과 같이 흘러감
    scr_m = L.glow("scr", (1.0, 0.45, 0.12), 0.0)
    scr = L.box(1.0, 0.3, 0.03, loc=(0, 0, 0.005), mat=scr_m, name="scratch")
    # 불꽃
    rnd = random.Random(5)
    spk_m = L.glow("spk", (1.0, 0.55, 0.15), 0.0)
    sparks = []
    for k in range(70):
        o = L.cyl(0.018, 1.0, verts=8, mat=spk_m, name=f"spk{k}")
        o.location = (0, 0, -5)
        sparks.append((o, Vector((rnd.uniform(-0.5, 2.5), rnd.uniform(-1.2, 1.2), rnd.uniform(0.6, 1.6))) * 0.06, rnd.uniform(0, 6)))
    debris = []
    dm = L.add_bump(L.principled("deb", (0.3, 0.25, 0.2), rough=0.9), "noise", 10, 0.6, 0.03)
    for k in range(18):
        o = L.sphere(rnd.uniform(0.08, 0.2), mat=dm, name=f"deb{k}", seg=10)
        o.scale = (1, rnd.uniform(0.5, 1), rnd.uniform(0.4, 0.9)); o.location = (0, 0, -5)
        debris.append((o, Vector((rnd.uniform(-0.2, 1.4), rnd.uniform(-1.4, 0.6), rnd.uniform(0.5, 1.5))) * 0.07, rnd.uniform(0, 3)))
    # 공기 흐름 줄 (원판이 끌고 가는 공기)
    air_m = L.glow("air", (0.45, 0.85, 1.0), 2.5)
    airs = []
    for k in range(34):
        o = L.cyl(0.012, 1.0, rot=(0, math.radians(90), 0), verts=8, mat=air_m, name=f"air{k}")
        airs.append((o, rnd.uniform(-1.1, 1.1), rnd.uniform(0.012, 0.05), rnd.uniform(0, 30), rnd.uniform(0.6, 1.6)))
    L.empty("a_gap", loc=(0.8, -1.2, GAP * 0.5)); L.empty("a_slider", loc=(0, 0, 1.0))
    a_d = L.empty("a_dust"); a_d.parent = dust
    a_s = L.empty("a_scratch", loc=(-3, 0, 0))
    cam = L.camera((5.5, -7.5, 0.45), (0.6, 0, 0.3), lens=32, fstop=2.8, focus=9.0)
    N = s["frames"]

    def update(f):
        sm_.node_tree.nodes["flow"].inputs["Location"].default_value = (f * SPEED * 0.05, 0, 0)
        # 먼지: 오른쪽에서 표면과 같은 속도로 굴러 옴
        dx = 2.45 + (HIT - f) * SPEED
        if f <= HIT:
            dust.location = (dx, 0.2, 1.05)
            dust.rotation_euler = (0, f * SPEED / 1.1, 0)
            dust.scale = (1, 1, 1)
        else:
            # 부딪힌 뒤 깨지며 옆·위로 튕겨 나가 작아짐
            t = f - HIT
            dust.location = (2.45 + t * 0.05, 0.2 - t * 0.09, 1.05 + 0.08 * t - 0.0025 * t * t)
            dust.rotation_euler = (t * 0.05, HIT * SPEED / 1.1 + t * 0.12, t * 0.03)
            sc = max(0.001, 1 - t / 60.0); dust.scale = (sc, sc, sc)
        if f < 100:
            dust.location = (60, 0, 1.0)
        # 슬라이더: 평소엔 아주 미세하게 떨림, 충돌 때 튕기고 기울어 내려앉음
        jit = 0.004 * math.sin(f * 2.3) + 0.003 * math.sin(f * 5.1)
        if f < HIT:
            sl.location = (0, 0, jit); sl.rotation_euler = (0, 0, 0)
        else:
            t = f - HIT
            bounce = 0.35 * math.exp(-t / 10.0) * abs(math.sin(t * 0.45))
            settle = -0.07 * sm(t / 25.0)  # 바닥에 닿음 (틈 0)
            sl.location = (0, 0, bounce + settle + 0.012 * math.sin(t * 3.1) * math.exp(-t / 40))
            sl.rotation_euler = (0.03 * math.sin(t * 0.7) * math.exp(-t / 30), math.radians(-6) * math.exp(-t / 14) * math.sin(t * 0.5) - math.radians(1.2) * sm(t / 25), 0)
        # 긁힘: 접촉점(-1.5)에서 시작해 뒤(왼쪽)로 길어짐
        if f < HIT + 6:
            scr.scale = (0.001, 1, 1); scr_m.node_tree.nodes["Emission"].inputs[1].default_value = 0
        else:
            t = f - HIT - 6
            ln = min(40.0, t * SPEED)
            scr.location = (-1.5 - ln / 2, 0, 0.005)
            scr.scale = (max(0.001, ln), 1, 1)
            scr_m.node_tree.nodes["Emission"].inputs[1].default_value = 25 * (0.6 + 0.4 * math.exp(-t / 30))
        a_s.location = (-1.5 - min(6.0, max(0, (f - HIT - 6) * SPEED) * 0.5), 0, 0)
        # 불꽃
        for o, v, ph in sparks:
            t = f - HIT - ph * 0.6
            if 0 <= t < 30 and f >= HIT:
                p = Vector((1.55, rnd_y(o), 0.08)) + v * t * 8 + Vector((-SPEED * t * 0.5, 0, -0.004 * t * t))
                vel = v * 8 + Vector((-SPEED * 0.5, 0, -0.008 * t))
                o.location = p
                o.rotation_mode = "QUATERNION"
                o.rotation_quaternion = vel.to_track_quat("Z", "Y")
                c = max(0.001, 1 - t / 30); o.scale = (c, c, max(0.05, vel.length * 2.2))
            else:
                o.location = (0, 0, -5)
        spk_m.node_tree.nodes["Emission"].inputs[1].default_value = 80.0
        for o, v, ph in debris:
            t = f - HIT - ph
            if 0 <= t < 60:
                o.location = Vector((2.0, 0.0, 0.6)) + v * t * 6 + Vector((0, 0, -0.0035 * t * t))
                o.rotation_euler = (t * 0.2 + ph, t * 0.13, ph)
            else:
                o.location = (0, 0, -5)
        # 공기 줄: 오른쪽 → 왼쪽으로 빠르게, 틈 아래로 빨려 들어감 (충돌 뒤엔 흐트러짐)
        for o, y, z, ph, sp in airs:
            x = 7 - ((f * 0.28 * sp + ph) % 14)
            zz = z if abs(x) < 1.6 else z + 0.25 * min(1, (abs(x) - 1.6) / 3)
            if f > HIT:
                zz += 0.3 * math.sin(f * 0.7 + ph) * math.exp(-(f - HIT) / 25)
            o.location = (x, y, zz)
            o.scale = (1, 1, 0.5 + 0.5 * sp)
        # 카메라: 옆에서 낮게, 천천히 틈 쪽으로 / 충돌 때 흔들림
        u = f / (N - 1); e = sm(u)
        p = Vector((-3.2 + 4.4 * e, -6.8 + 0.8 * e, 0.75 + 0.1 * e))
        if HIT <= f < HIT + 20:
            k = math.exp(-(f - HIT) / 6)
            p += Vector((0.08 * math.sin(f * 3.7), 0, 0.06 * math.sin(f * 4.3))) * k
        tgt = Vector((3.2 - 2.4 * e, 0, 0.5))
        L.aim(cam, p, tgt); cam.data.dof.focus_distance = (p - tgt).length
    return update
