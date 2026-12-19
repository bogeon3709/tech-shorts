"""기뢰 찾는 돌고래 (돌고래 장): 짙푸른 바닷속, 위에서 빛줄기가 내려옴. 모래 물결 바닥에 뿔 달린 둥근 기뢰가 반쯤 묻혀 있고 사슬이 닻에
이어짐. 돌고래가 멀리서 헤엄쳐 와 기뢰 둘레를 돌며 머리에서 초음파 고리(빛나는 동심원)를 쏘고, 기뢰가 그 소리에 빛나는 윤곽으로 드러남.
돌고래가 표시 부표(주황)를 내려놓고 위로 솟아 떠남. 카메라: 돌고래 옆을 따라가다 기뢰 쪽으로 돎. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm
from film import lib3d as L
from mathutils import Vector
import bpy
import numpy as np

ANCHORS = []
MINE = Vector((0, 0, 0.55))


def build(s):
    P.reset(s)
    P.look(exposure=0.8, bloom=0.4)
    F = 720
    c = bpy.context.scene.cycles; c.volume_bounces = 0
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True
    t_ = w.node_tree
    bg = t_.nodes["Background"]; bg.inputs[0].default_value = (0.05, 0.35, 0.5, 1); bg.inputs[1].default_value = 0.45
    # 물 (부피): 푸른 흡수 + 약한 산란
    water = P.NT("water")
    pv = water.n("ShaderNodeVolumePrincipled", Color=(0.3, 0.7, 0.9, 1), Density=0.045)
    pv.inputs["Absorption Color"].default_value = (0.2, 0.6, 0.75, 1); pv.inputs["Anisotropy"].default_value = 0.6
    water.l(pv.outputs[0], water.out.inputs["Volume"])
    water.m.cycles.volume_step_rate = 12.0
    box = L.box(800, 800, 300, loc=(0, 0, 148), mat=water.m, name="water"); box.visible_shadow = False
    # 수면 (위에서 빛 굴절 무늬)
    surf = L.principled("surf", (0.6, 0.8, 0.9), rough=0.05)
    sb = surf.node_tree.nodes["Principled BSDF"]; sb.inputs["Transmission Weight"].default_value = 1.0; sb.inputs["IOR"].default_value = 1.33
    L.add_bump(surf, "noise", 0.4, 0.8, 0.3)
    sun = P.sun(direction=(0.15, 0.1, -1), energy=4.0, angle=0.6, color=(0.9, 1.0, 1.0))
    # 모래 바닥 (물결 무늬)
    n, size = 360, 400.0
    xs = np.linspace(-size / 2, size / 2, n); X, Y = np.meshgrid(xs, xs)
    H = 0.08 * np.sin(X * 2.2 + 0.4 * np.sin(Y * 0.5)) + 1.2 * P.fbm(n, 6, seed=4) + 0.2 * np.exp(-((np.sqrt(X ** 2 + Y ** 2) - 1.5) / 0.6) ** 2)
    sand = L.add_bump(L.principled("sand", (0.28, 0.26, 0.2), rough=0.9), "noise", 15, 0.4, 0.02)
    H = H * 0.6
    P.heightfield(H.astype(np.float32), size, mat=sand, name="seabed")
    # 바위 몇 개
    rock = L.add_bump(L.principled("rock", (0.15, 0.17, 0.15), rough=0.9), "noise", 3, 0.8, 0.1)
    rnd = random.Random(8)
    for k in range(18):
        L.sphere(rnd.uniform(0.4, 1.4), loc=(rnd.uniform(-25, 25), rnd.uniform(-10, 30), 0), scale=(1, 1.2, 0.6), mat=rock, name="rock", seg=12)
    # 기뢰 (녹슨 구 + 뿔) + 사슬
    rust = L.add_bump(L.principled("rust", (0.18, 0.08, 0.04), metal=0.6, rough=0.8), "noise", 12, 1.0, 0.01)
    mine = L.sphere(0.55, loc=MINE, mat=rust, name="mine", seg=32)
    horns = []
    for k in range(10):
        th = math.acos(1 - 2 * (k + 0.5) / 10); ph = k * 2.4
        d = Vector((math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)))
        if d.z < -0.5:
            continue
        L.cyl(0.04, 0.2, loc=MINE + d * 0.6, rot=d.to_track_quat("Z", "Y").to_euler(), mat=rust, name="horn", verts=10)
    # 소리에 드러나는 윤곽
    outline = P.emit_alpha("outline", (0.4, 1.0, 0.9), 0.0, lambda nt: nt.math("POWER", nt.n("ShaderNodeLayerWeight", Blend=0.3).outputs["Facing"], 2.0))
    shell = L.sphere(0.72, loc=MINE, mat=outline.m, name="echo", seg=32); shell.visible_shadow = False
    # 돌고래
    dm = P.dolphin_mat()
    dol, tail = P.dolphin(dm, "dolphin")
    # 초음파 고리
    ring_m = P.emit_alpha("sonar", (0.5, 1.0, 1.0), 0.0)
    rings = []
    for k in range(4):
        o = L.torus(1.0, 0.012, mat=ring_m.m, name="sonar"); o.visible_shadow = False; rings.append((o, k))
    # 표시 부표
    buoy = L.empty("buoy")
    L.sphere(0.18, mat=L.principled("orange", (1.0, 0.3, 0.02), rough=0.4), parent=buoy, name="float", seg=16)
    L.cyl(0.08, 0.25, loc=(0, 0, -0.25), mat=L.principled("weight", (0.2, 0.2, 0.2), metal=0.8, rough=0.4), parent=buoy, name="weight", verts=12)
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=28, fstop=4, focus=5)
    cam.data.clip_end = 5000
    P.portrait_lens(cam, s, 0.7)

    def dol_pos(f):
        t = f / (F - 1)
        if t < 0.35:   # 멀리서 다가옴
            u = t / 0.35
            return Vector((-22 + 18 * u, -14 + 10 * u, 6 - 3.5 * u))
        if t < 0.75:   # 기뢰 둘레 돎
            u = (t - 0.35) / 0.4
            a = math.radians(-140 + 300 * u)
            return MINE + Vector((math.cos(a) * 3.2, math.sin(a) * 3.2, 1.9 + 0.3 * math.sin(u * 6)))
        u = (t - 0.75) / 0.25
        a = math.radians(160)
        base = MINE + Vector((math.cos(a) * 3.2, math.sin(a) * 3.2, 1.9))
        return base + Vector((-4 * u, 6 * u, 10 * u * u))

    def update(f):
        t = f / (F - 1)
        p = dol_pos(f); q = dol_pos(min(F - 1, f + 2))
        d = (q - p)
        d = d.normalized() if d.length > 1e-6 else Vector((0, 1, 0))
        dol.location = p
        dol.rotation_euler = d.to_track_quat("Y", "Z").to_euler()
        tail.rotation_euler = (0.45 * math.sin(f * 0.25), 0, 0)
        # 초음파 (둘레를 도는 동안)
        son = sm((t - 0.38) / 0.05) * (1 - sm((t - 0.74) / 0.04))
        ring_m.t.nodes["em"].inputs["Strength"].default_value = 1.4 * son * 1.0
        head = p + d * 1.4
        to_mine = (MINE - head).normalized()
        for o, k in rings:
            u = ((f * 0.025) + k / 4.0) % 1.0
            o.location = head + to_mine * (u * (MINE - head).length)
            o.rotation_euler = to_mine.to_track_quat("Z", "Y").to_euler()
            o.scale = (0.15 + 0.75 * u,) * 3
        outline.t.nodes["em"].inputs["Strength"].default_value = 4.0 * son * (0.6 + 0.4 * math.sin(f * 0.4)) + 1.5 * sm((t - 0.74) / 0.05)
        # 부표: 0.74 에 돌고래 입에서 떨어져 기뢰 옆에 내려앉음
        if t < 0.74:
            buoy.location = head + Vector((0, 0, -0.1))
            for ch in buoy.children: ch.hide_render = t < 0.6
        else:
            u = sm((t - 0.74) / 0.12)
            st = dol_pos((0.74) * (F - 1)) + Vector((0, 0, -0.1))
            buoy.location = st.lerp(MINE + Vector((1.1, 0.4, 0.9)), u)
            for ch in buoy.children: ch.hide_render = False
        # 카메라
        if t < 0.35:
            cp = p + Vector((3.0, -2.5, 0.6)); tg = p + d * 1.0
        else:
            a = math.radians(-60 + 80 * (t - 0.35) / 0.65)
            cp = MINE + Vector((math.cos(a) * 7.5, math.sin(a) * 7.5, 2.8)); tg = MINE.lerp(p, 0.45)
        e = sm((t - 0.3) / 0.1)
        cp0 = p + Vector((3.0, -2.5, 0.6)); tg0 = p + d * 1.0
        a = math.radians(-60 + 80 * max(0, t - 0.35) / 0.65)
        cp1 = MINE + Vector((math.cos(a) * 7.5, math.sin(a) * 7.5, 2.8)); tg1 = MINE.lerp(p, 0.45)
        cpp = cp0.lerp(cp1, e); tgg = tg0.lerp(tg1, e)
        e2 = sm((t - 0.78) / 0.15)
        tgg = tgg.lerp(p, e2); cpp = cpp.lerp(p + Vector((4.0, -5.0, -1.0)), e2 * 0.6)
        L.aim(cam, cpp, tgg)
        cam.data.dof.focus_distance = (cpp - tgg).length
    return lambda f: update(f * 719.0 / max(1, s["frames"] - 1))
