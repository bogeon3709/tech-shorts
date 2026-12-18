"""한밤 미사일 발사 (1장·2장 공용): 태평양 작은 산호섬 발사대. 조명탑 불빛 아래 하얀 미사일(높이 약 20m)과 철골 탑.
110 에 엔진 점화 — 아래서 불꽃과 흰 연기 구름이 사방으로 부풀고, 150 부터 미사일이 솟아오르며 불기둥이 섬·바다를
주황으로 물들임. 카메라: 발사대 옆 낮은 곳에서 올려다보며 미사일을 따라 고개 듦. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as PT
from parts import sm
from film import lib3d as L
from mathutils import Vector
import bpy
import numpy as np

ANCHORS = []
IG, LO = 110, 150


def build(s):
    PT.reset(s)
    PT.look(exposure=0.0, bloom=0.8)
    F = 720   # 장면 시간표는 720프레임 기준 — 실제 프레임 수(s["frames"])로 늘이고 줄임
    rnd = random.Random(3)
    sky = PT.night_sky((0, 1, 0.3))
    sky.t.nodes["stars"].inputs[1].default_value = 2.0
    # 섬 (평평한 산호 모래 + 콘크리트 패드), 바다
    n = 200
    xs = np.linspace(-1, 1, n); X, Y = np.meshgrid(xs, xs)
    rr = np.sqrt((X * 1.0) ** 2 + (Y * 1.6) ** 2)
    Hh = np.clip((0.75 - rr) * 6, -1.2, 1.0) + 0.15 * PT.fbm(n, 5, seed=8)
    sand = L.add_bump(L.principled("coral", (0.5, 0.47, 0.4), rough=0.9), "noise", 20, 0.4, 0.02)
    PT.heightfield(Hh.astype(np.float32), 600, loc=(0, 0, -0.9), mat=sand, name="island")
    oc, wvc = PT.ocean(size=4000, loc=(0, 0, -0.6), sub=600)
    conc = L.add_bump(L.principled("pad", (0.36, 0.36, 0.35), rough=0.8), "noise", 6, 0.5, 0.01)
    L.box(40, 40, 0.8, loc=(0, 0, 0.0), mat=conc, name="pad")
    L.box(8, 8, 1.2, loc=(0, 0, 0.6), mat=conc, name="stand", bevel=0.1)
    # 화염 배출 도랑
    dark = L.principled("pit", (0.03, 0.03, 0.03), rough=0.9)
    L.box(4, 16, 0.2, loc=(0, -10, 0.35), mat=dark, name="trench")
    # 미사일
    white = L.add_bump(L.principled("mwhite", (0.85, 0.86, 0.87), rough=0.35, coat=0.3), "noise", 4, 0.1, 0.001)
    black = L.principled("mblack", (0.03, 0.03, 0.035), rough=0.4)
    alu = L.principled("alu", (0.75, 0.76, 0.78), metal=1.0, rough=0.25)
    rk = L.empty("rocket", loc=(0, 0, 1.2))
    L.lathe([(0.0, 0.0), (1.1, 0.0), (1.22, 0.4), (1.22, 16.5), (1.0, 17.6), (0.55, 19.2), (0.25, 20.4), (0.0, 20.8)], name="body", mat=white, parent=rk, steps=64)
    for z in (4.0, 9.0, 14.0):
        L.cyl(1.235, 0.35, loc=(0, 0, z), mat=black, parent=rk, name="band", verts=64)
    L.lathe([(0.0, -1.4), (0.9, -1.4), (0.55, -0.2), (0.6, 0.0), (0.0, 0.0)], name="nozzle", mat=alu, parent=rk, steps=48)
    # 철골 탑
    steel = L.principled("tower", (0.45, 0.12, 0.08), metal=0.6, rough=0.5)
    tx = 4.2
    for cx in (-1.4, 1.4):
        for cy in (-1.4, 1.4):
            L.box(0.25, 0.25, 26, loc=(tx + cx, cy, 13.4), mat=steel, name="leg")
    for k in range(13):
        z = 1.5 + k * 2.0
        for (a, b) in (((-1.4, -1.4), (1.4, -1.4)), ((-1.4, 1.4), (1.4, 1.4)), ((-1.4, -1.4), (-1.4, 1.4)), ((1.4, -1.4), (1.4, 1.4))):
            pa = Vector((tx + a[0], a[1], z)); pb = Vector((tx + b[0], b[1], z))
            d = pb - pa
            o = L.box(d.length, 0.14, 0.14, loc=(pa + pb) / 2, mat=steel, name="bar")
            o.rotation_euler = (0, 0, math.atan2(d.y, d.x))
            pb2 = pb + Vector((0, 0, 2.0)); d2 = pb2 - pa
            o2 = L.box(d2.length, 0.09, 0.09, loc=(pa + pb2) / 2, mat=steel, name="diag")
            o2.rotation_euler = d2.to_track_quat("X", "Z").to_euler()
    for z in (6, 12, 18):
        L.box(2.4, 0.3, 0.3, loc=(tx - 2.6, 0, z), mat=steel, name="arm")
    # 조명탑 (발사대 비추는 투광등)
    lamps = []
    for (x, y) in ((-30, -24), (28, -30), (-26, 30)):
        L.cyl(0.25, 18, loc=(x, y, 9), mat=steel, name="lpole", verts=8)
        L.box(2.0, 0.5, 1.0, loc=(x, y, 18.5), mat=L.glow("lampg", (1.0, 0.9, 0.75), 25.0), name="lamp")
        a = L.area("flood", (x, y, 18), (0, 0, 8), 2500, 2.0, (1.0, 0.88, 0.72)); a.data.spread = math.radians(40)
        a.visible_camera = False
    # 엔진 불꽃: 불덩이 재질 원뿔 + 화염 빛
    fb = PT.fireball_mat("plume", 30.0)
    plume = L.lathe([(0.0, 0.0), (0.55, 0.0), (0.9, -2.0), (1.2, -6.0), (0.9, -12.0), (0.0, -16.0)], name="plume", mat=fb.m, parent=rk, steps=48, loc=(0, 0, -1.3))
    plume.visible_shadow = False
    fire = PT.point("fire", (0, 0, -2), 0, (1.0, 0.55, 0.2), r=1.5)
    # 연기 구름 (부피) — 발사대 둘레로 퍼짐
    smk = PT.smoke_volume("smoke", color=(0.8, 0.78, 0.74), density=1.5, scale=3.2, glow=(1.0, 0.45, 0.15))
    puffs = []
    for k in range(9):
        a = k * 2 * math.pi / 9 + rnd.uniform(-0.3, 0.3)
        dirv = Vector((math.cos(a), math.sin(a), 0))
        if k == 0:
            dirv = Vector((0, -1, 0))
        o = L.sphere(1.0, mat=smk.m, name="puff", seg=16)
        o.visible_shadow = True
        puffs.append((o, dirv, rnd.uniform(0.7, 1.3), rnd.uniform(0, 10)))
    trail = []
    for k in range(18):
        o = L.sphere(1.0, mat=smk.m, name="trail", seg=12); o.hide_render = True
        trail.append((o, 10 + k * 9.0, rnd.uniform(-1, 1)))
    cam = L.camera((-14, -34, 2.5), (0, 0, 12), lens=30, fstop=5.6, focus=36)
    cam.data.clip_end = 20000
    PT.portrait_lens(cam, s, 0.65)
    base_lens = cam.data.lens

    def update(f):
        t = f / max(1, F - 1)
        wvc.location = (f * 0.03, f * 0.02, f * 0.01)
        lift = max(0.0, f - LO)
        h = 0.5 * 0.055 * lift * lift / 30.0       # 점점 빨라짐
        rk.location = (0, 0, 1.2 + h)
        ig = sm((f - IG) / 12)
        flick = 1.0 + 0.25 * math.sin(f * 2.3) + 0.15 * math.sin(f * 5.1)
        plume.scale = (1.0, 1.0, max(0.001, ig * (0.6 + 0.6 * sm(lift / 60)) * flick))
        plume.hide_render = ig < 0.01
        fb.t.nodes["em"].inputs["Strength"].default_value = 30.0 * ig
        fb.t.nodes["nz"].inputs["W"].default_value = f * 0.15
        fire.location = (0, 0, max(1.0, h - 4))
        fire.data.energy = 1.5e5 * ig * flick
        d = f - IG
        smk.t.nodes["mp"].inputs["Location"].default_value = (0, 0, -f * 0.01)
        smk.t.nodes["gl"].inputs[1].default_value = 6.0 * ig * math.exp(-max(0, h - 10) / 40)
        for o, dv, sp, ph in puffs:
            if d < 0:
                o.hide_render = True; continue
            o.hide_render = False
            g = 1 - math.exp(-d / (70 * sp))
            dist = 3 + 20 * g * sp
            o.location = dv * dist + Vector((0, 0, 1.5 + 3 * g + 0.012 * d))
            r = 4 + 9 * g * sp
            o.scale = (r, r, r * 0.65)
        for o, zz, jx in trail:
            if h < zz:
                o.hide_render = True; continue
            # 미사일이 이 높이를 지난 뒤 경과 시간
            tl = lift - math.sqrt(max(0.0, zz * 30 / (0.5 * 0.055)))
            o.hide_render = False
            r = 2.0 + 0.05 * tl
            o.location = (jx * 0.02 * tl, 0.01 * tl, zz); o.scale = (r, r, 15.0)
        # 카메라: 미사일을 따라 위로
        tz = 12 + max(0.0, h * (0.7 + 0.3 * sm((f - 280) / 200)))
        p = Vector((-22 + 6 * t, -58 - 6 * t, 2.2 + 1.0 * t))
        L.aim(cam, p, Vector((0, 0, tz)))
        cam.data.dof.focus_distance = (p - Vector((0, 0, tz))).length
        cam.data.lens = base_lens * (1 + 2.6 * sm((f - 280) / 380))
    return lambda f: update(f * 719.0 / max(1, s["frames"] - 1))
