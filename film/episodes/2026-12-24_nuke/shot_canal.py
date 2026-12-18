"""핵폭탄 운하 (3장): 하늘 높이에서 내려다본 좁은 땅(초록 밀림 언덕) — 양쪽은 대서양·태평양처럼 넓은 바다. 땅을 가로지르는
한 줄을 따라 120 부터 핵폭발이 차례로(25프레임 간격) 번쩍 — 불덩이와 흙먼지가 솟고, 지나간 자리마다 구덩이가 이어져
바닷물이 차오르며 두 바다를 잇는 물길이 생김. 카메라: 높은 곳에서 천천히 돌며 내려옴. 0~719."""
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
T0, DT, NB = 120, 26, 7


def build(s):
    PT.reset(s)
    PT.look(exposure=0.0, bloom=0.6)
    F = 720   # 장면 시간표는 720프레임 기준 — 실제 프레임 수(s["frames"])로 늘이고 줄임
    rnd = random.Random(31)
    w, _ = PT.day_sky(elev=40, rot=120, strength=0.06, haze=1.2)
    sdir = Vector((0.55, 0.65, -0.42)).normalized()
    PT.sun(direction=sdir, energy=5.0, angle=1.0, color=(1.0, 0.96, 0.9))
    n, size = 560, 22000.0
    xs = np.linspace(-size / 2, size / 2, n)
    X, Y = np.meshgrid(xs, xs)
    # 굽이진 땅줄기 (x 방향으로 뻗음, 폭 ~3.4km)
    cy = 500 * np.sin(X / 2600.0)
    band = 1700 + 5000 * np.clip((np.abs(X) - 3500) / 5000, 0, 1) ** 1.5 - np.abs(Y - cy) + 350 * PT.fbm(n, 5, seed=2, base=5)
    land = np.clip(band / 500, -1, 1)
    hills = (np.clip(PT.fbm(n, 8, seed=6, base=8) + 0.3, 0, None) * 900) * np.clip(band / 700, 0, 1)
    base = np.where(land > 0, 6 + hills * land, -60 * np.clip(-band / 600, 0, 1) - 4).astype(np.float32)
    edge = np.maximum(np.abs(X), np.abs(Y))
    base = np.where(edge > 8000, np.minimum(base, base - 300 * np.clip((edge - 8000) / 1500, 0, 1) - 0), base).astype(np.float32)
    base = np.where(edge > 9500, np.minimum(base, -30.0), base).astype(np.float32)
    ys = np.linspace(-1750, 1750, NB)
    craters = []
    for k, yc in enumerate(ys):
        r = np.sqrt(X ** 2 + (Y - yc) ** 2)
        craters.append((r / 340.0).astype(np.float32))
    # 재질: 밀림 초록 + 비탈 흙 + 해변
    nt = PT.NT("jungle")
    geo = nt.n("ShaderNodeNewGeometry"); tc = nt.n("ShaderNodeTexCoord")
    sepz = nt.n("ShaderNodeSeparateXYZ"); nt.l(geo.outputs["Normal"], sepz.inputs[0])
    sepp = nt.n("ShaderNodeSeparateXYZ"); nt.l(geo.outputs["Position"], sepp.inputs[0])
    nz = nt.n("ShaderNodeTexNoise", Scale=0.003, Detail=8.0); nt.l(tc.outputs["Object"], nz.inputs["Vector"])
    g1 = nt.n("ShaderNodeMix", _data_type="RGBA"); nt.l(nz.outputs["Fac"], g1.inputs[0])
    g1.inputs[6].default_value = (0.02, 0.07, 0.015, 1); g1.inputs[7].default_value = (0.07, 0.14, 0.03, 1)
    slope = nt.mr(sepz.outputs["Z"], 0.85, 0.65)
    low = nt.mr(sepp.outputs["Z"], 14.0, 3.0)
    dirt = nt.n("ShaderNodeMix", _data_type="RGBA"); nt.l(nt.math("MAXIMUM", slope, low), dirt.inputs[0])
    nt.l(g1.outputs[2], dirt.inputs[6]); dirt.inputs[7].default_value = (0.32, 0.24, 0.15, 1)
    pb = nt.n("ShaderNodeBsdfPrincipled", Roughness=0.9); nt.l(dirt.outputs[2], pb.inputs["Base Color"])
    nb = nt.n("ShaderNodeTexNoise", Scale=0.08, Detail=4.0); nt.l(tc.outputs["Object"], nb.inputs["Vector"])
    bp = nt.n("ShaderNodeBump", Strength=0.6, Distance=1.0); nt.l(nb.outputs["Fac"], bp.inputs["Height"]); nt.l(bp.outputs[0], pb.inputs["Normal"])
    nt.l(pb.outputs[0], nt.out.inputs[0])
    ter, idx = PT.heightfield(base, size, mat=nt.m, name="isthmus")
    sea, wvc = PT.ocean(size=400000, loc=(0, 0, 0), sub=600)
    sm_ = sea.data.materials[0]; sb = sm_.node_tree.nodes["Principled BSDF"]
    sb.inputs["Base Color"].default_value = (0.01, 0.05, 0.08, 1); sea.modifiers["wv"].strength = 1.5
    # 폭발: 불덩이 + 흙먼지 (차례로)
    blasts = []
    for k, yc in enumerate(ys):
        fb = PT.fireball_mat(f"cfb{k}", 0.0)
        core = L.sphere(1.0, loc=(0, yc, 40), mat=fb.m, name="core", seg=32); core.hide_render = True; core.visible_shadow = False
        dust = PT.smoke_volume(f"cd{k}", color=(0.75, 0.62, 0.48), density=0.35, scale=2.4, glow=(1.0, 0.45, 0.15), aniso=-0.1)
        dust.m.cycles.volume_step_rate = 20.0
        dv = L.sphere(1.0, loc=(0, yc, 0), mat=dust.m, name="dv", seg=16); dv.hide_render = True
        lt = PT.point(f"bl{k}", (0, yc, 200), 0, (1.0, 0.85, 0.65), r=40)
        blasts.append((T0 + k * DT, yc, fb, core, dust, dv, lt))
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=30)
    cam.data.clip_end = 200000
    PT.portrait_lens(cam, s, 0.7)
    state = {"n": -1}

    def update(f):
        t = f / max(1, F - 1)
        a = math.radians(-58 + 40 * t)
        rad = 9000 - 2500 * sm(t)
        p = Vector((math.cos(a) * rad, math.sin(a) * rad, 5200 - 1500 * sm(t)))
        L.aim(cam, p, Vector((0, 0, 200)))
        wvc.location = (f * 0.6, f * 0.4, 0)
        nb_done = sum(1 for (tb, *_r) in blasts if f >= tb + 6)
        if nb_done != state["n"]:
            H = base.copy()
            for x in craters[:nb_done]:
                inner = np.clip(H, 0, None) * x ** 4 - 90 * (1 - x ** 2)
                rim = 30 * np.exp(-((x - 1.0) / 0.25) ** 2)
                H = np.where(x < 1, np.minimum(H, inner), H + rim * (H > 0))
            PT.set_heights(ter, idx, H)
            state["n"] = nb_done
        for tb, yc, fb, core, dust, dv, lt in blasts:
            d = f - tb
            if d < 0 or d > 330:
                core.hide_render = True; dv.hide_render = True; lt.data.energy = 0; continue
            sp = math.exp(-d / 7.0)
            core.hide_render = d > 60
            rc = 60 + 260 * sm(d / 20)
            core.scale = (rc,) * 3; core.location = (0, yc, 60 + 300 * sm(d / 50))
            fb.t.nodes["em"].inputs["Strength"].default_value = 60 * sp + 6 * math.exp(-d / 25)
            fb.t.nodes["nz"].inputs["W"].default_value = d * 0.03
            lt.data.energy = 3e10 * sp + 2e8 * math.exp(-d / 30)
            dv.hide_render = d < 4
            g = 1 - math.exp(-d / 60.0)
            rr = 150 + 650 * g
            dv.location = (0, yc, 250 + 700 * g); dv.scale = (rr, rr, rr * 0.9 + 300 * g)
            dust.t.nodes["dens"].inputs[1].default_value = 0.35 * (1 - sm((d - 150) / 180))
            dust.t.nodes["gl"].inputs[1].default_value = 8.0 * math.exp(-d / 25)
            dust.t.nodes["mp"].inputs["Location"].default_value = (0, 0, -d * 0.005)
    return lambda f: update(f * 719.0 / max(1, s["frames"] - 1))
