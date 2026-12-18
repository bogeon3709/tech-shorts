"""세단 실험 (3장): 한낮 네바다 사막, 멀리 산맥. 120 부터 사막 땅이 거대한 돔처럼 부풀어 오르고(지름 수백 m),
190 에 터져 흙기둥이 하늘로 치솟으며 아래로는 먼지 해일(밑둥 고리)이 사방으로 퍼짐. 먼지가 걷히는 끝부분엔
지름 약 390m 거대한 구덩이가 드러남. 카메라: 먼 언덕 위에서 천천히 옆으로 흐르며 다가감. 0~719."""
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
T1, T2 = 110, 190


def build(s):
    PT.reset(s)
    PT.look(exposure=0.0, bloom=0.4)
    F = 720   # 장면 시간표는 720프레임 기준 — 실제 프레임 수(s["frames"])로 늘이고 줄임
    rnd = random.Random(13)
    w, sdir = PT.day_sky(elev=32, rot=210, strength=0.06, haze=1.5)
    sdir = Vector((0.55, 0.75, -0.5)).normalized()
    PT.sun(direction=sdir, energy=5.0, angle=1.0, color=(1.0, 0.95, 0.88))
    n, size = 360, 2400.0
    xs = np.linspace(-size / 2, size / 2, n)
    X, Y = np.meshgrid(xs, xs)
    r = np.sqrt(X ** 2 + Y ** 2)
    base = 3.0 * PT.fbm(n, 6, seed=3, base=6) * 2
    edge = np.maximum(np.abs(X), np.abs(Y))
    base = base - 8 * np.clip((edge - 950) / 250, 0, 1)
    crater = PT.crater_profile(r, 195.0, 98.0, 18.0)
    crater = np.where(r < 600, crater, crater * np.clip((800 - r) / 200, 0, 1))
    desert = L.add_bump(L.principled("desert", (0.5, 0.38, 0.26), rough=0.95), "noise", 0.05, 0.25, 0.2)
    tn = desert.node_tree
    ter, idx = PT.heightfield(base.astype(np.float32), size, mat=desert, name="desert")
    # 큰 사막 (먼 곳) + 산맥
    far = 4.0 * PT.fbm(200, 6, seed=9, base=4)
    xf = np.linspace(-1, 1, 200); XF, YF = np.meshgrid(xf, xf)
    rf = np.sqrt(XF ** 2 + YF ** 2)
    mount = np.clip(PT.fbm(200, 7, seed=17, base=3) + 0.3, 0, None) * 1600 * np.clip((rf - 0.55) / 0.3, 0, 1)
    PT.heightfield((far * 3 + mount - 2).astype(np.float32), 30000, loc=(0, 0, -1.5), mat=desert, name="far")
    # 관측 시설 (작은 막사·탑) — 크기 비교용
    shed = L.principled("shed", (0.7, 0.7, 0.68), rough=0.6)
    for k in range(5):
        L.box(rnd.uniform(6, 12), rnd.uniform(5, 9), rnd.uniform(3, 5), loc=(600 + k * 22, -500 + rnd.uniform(-20, 20), 2), mat=shed, name="shed")
    # 먼지 (부피): 기둥 + 밑둥 고리
    dust = PT.smoke_volume("dust", color=(0.88, 0.7, 0.5), density=0.5, scale=2.6, aniso=-0.15)
    col = []
    for k in range(2):
        o = L.sphere(1.0, mat=dust.m, name="col", seg=16); o.hide_render = True
        col.append((o, k * 0.75, rnd.uniform(-1, 1), rnd.uniform(-1, 1)))
    surge = []
    o = L.sphere(1.0, mat=dust.m, name="surge", seg=24); o.hide_render = True
    surge.append((o, 0.0, 1.0))
    # 흙덩이 (돌) 파편
    rock = L.principled("clod", (0.35, 0.28, 0.2), rough=0.9)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1.0)
    proto = bpy.context.object; proto.data.materials.append(rock); proto.hide_render = True
    clods = []
    for k in range(160):
        o = bpy.data.objects.new("clod", proto.data); bpy.context.collection.objects.link(o)
        a = rnd.uniform(0, 2 * math.pi); el = math.radians(rnd.uniform(55, 85)); v = rnd.uniform(60, 120)
        o.scale = (rnd.uniform(2, 6),) * 3
        clods.append((o, Vector((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el))) * v))
    dust.m.cycles.volume_step_rate = 20.0
    cam = L.camera((-1000, -1200, 40), (0, 0, 150), lens=40)
    cam.data.clip_end = 60000
    PT.portrait_lens(cam, s, 0.62)
    state = {"mode": None}

    def update(f):
        t = f / max(1, F - 1)
        p = Vector((-1050 + 600 * t, -1300 + 250 * sm((t - 0.6) / 0.4), 35 + 30 * t + 330 * sm((t - 0.6) / 0.4)))
        up = 150 + 150 * sm((f - T2) / 200) - 320 * sm((f - 480) / 200)
        L.aim(cam, p, Vector((0, 0, up)))
        if f < T2:
            k = sm((f - T1) / (T2 - T1))
            H = base + 110 * k * np.exp(-(r / (170 + 40 * k)) ** 2)
            PT.set_heights(ter, idx, H.astype(np.float32))
        else:
            PT.set_heights(ter, idx, (base + crater).astype(np.float32))
        d = f - T2
        dust.t.nodes["mp"].inputs["Location"].default_value = (0, 0, -f * 0.004)
        for o, h, jx, jy in col:
            if d < 0:
                o.hide_render = True; continue
            o.hide_render = False
            g = 1 - math.exp(-d / 70.0)
            top = 1100 * g
            if h == 0:   # 기둥 몸통
                rr = (160 + 120 * g) * (1 + 0.3 * sm(d / 400))
                o.location = (0, 0, top * 0.42); o.scale = (rr, rr, top * 0.5 + 40)
            else:        # 꼭대기 머리
                rr = (120 + 330 * g) * (1 + 0.3 * sm(d / 400))
                o.location = (jx * 40 * g, jy * 40 * g, top * 0.85); o.scale = (rr, rr, rr * 0.8)
        fade = 1 - sm((d - 240) / 200)
        dust.t.nodes["dens"].inputs[1].default_value = 0.5 * fade
        gone = fade < 0.02
        for o, a, sp in surge:
            if d < 25:
                o.hide_render = True; continue
            o.hide_render = False
            g = 1 - math.exp(-(d - 25) / 140.0)
            dist = 200 + 650 * g
            rr = 120 + 220 * g
            o.location = (0, 0, 0)
            o.scale = (dist, dist, rr)
        if gone:
            for o, *_r in col: o.hide_render = True
            for o, *_r in surge: o.hide_render = True
        tt = max(0.0, d) / 30.0
        for o, vel in clods:
            q = vel * tt + Vector((0, 0, 40 - 0.5 * 9.8 * tt * tt))
            o.location = q
            o.hide_render = d < 0 or q.z < 0
    return lambda f: update(f * 719.0 / max(1, s["frames"] - 1))
