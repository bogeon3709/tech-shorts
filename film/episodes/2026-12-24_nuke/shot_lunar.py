"""달 표면에서 본 핵폭발 (1장): 회색 구덩이 투성이 달 표면, 낮은 태양에 긴 그림자, 검은 하늘에 푸른 지구가 떠 있음.
200 에 지평선 앞쪽에서 하얀 섬광 → 반구 모양 빛나는 먼지 껍질이 부풀고, 빛나는 파편 수백 개가 포물선을 그리며
사방으로 날아감(공기가 없어 버섯구름 없이 퍼지기만 함). 바닥 먼지가 둥글게 번짐. 카메라: 땅 가까이서 천천히 전진. 0~719."""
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
T0 = 200
SITE = Vector((60, 700, 0))


def build(s):
    PT.reset(s)
    PT.look(exposure=0.0, bloom=0.7)
    PT.space_world(star_strength=0.25)
    F = 720   # 장면 시간표는 720프레임 기준 — 실제 프레임 수(s["frames"])로 늘이고 줄임
    rnd = random.Random(11)
    # 지형 (1 = 1m), 3km, 구덩이 여러 개 + 잔 요철
    n, size = 700, 3000.0
    xs = np.linspace(-size / 2, size / 2, n)
    X, Y = np.meshgrid(xs, xs)
    Y = Y + 1000
    H = 6.0 * PT.fbm(n, 7, seed=4, base=3) * 2
    rng = np.random.default_rng(5)
    for k in range(260):
        cx, cy = rng.uniform(-1500, 1500), rng.uniform(-500, 2500)
        R = float(np.exp(rng.uniform(np.log(4), np.log(160))))
        if abs(cx - SITE.x) < 120 and abs(cy - SITE.y) < 120:
            continue
        r = np.sqrt((X - cx) ** 2 + (Y - cy) ** 2)
        m = r < R * 3
        H[m] += PT.crater_profile(r[m], R, R * 0.2, R * 0.05)
    H -= H[n // 2 - 300, n // 2]   # 카메라 근처 0
    reg = PT.moon_mat("regolith", scale=260.0)
    ter, _ = PT.heightfield(H.astype(np.float32), size, loc=(0, 1000, 0), mat=reg, name="ground")
    sub = ter.modifiers.new("s", "SUBSURF"); sub.levels = 0; sub.render_levels = 1
    # 낮은 태양 (오른쪽 뒤에서)
    PT.sun(direction=(-0.75, 0.55, -0.22), energy=5.0, angle=0.5)
    # 지구 (과장: 크게)
    eg, _ = PT.earth(60.0, loc=(-900, 2600, 520), sun_dir=(-0.75, 0.55, -0.22), lights=0.5, atmo=2.0)
    eg.rotation_euler = (0.3, 0.2, 2.6)
    # 섬광·먼지 껍질·파편
    sz = float(H[int((SITE.y - 1000 + size / 2) / size * (n - 1)), int((SITE.x + size / 2) / size * (n - 1))])
    site = Vector((SITE.x, SITE.y, sz + 12))
    flash = PT.point("flash", site + Vector((0, 0, 40)), 0, (1.0, 0.95, 0.9), r=5)
    fb = PT.fireball_mat("lfb", 0.0)
    core = L.sphere(1.0, loc=site, mat=fb.m, name="core", seg=48); core.scale = (0.001,) * 3; core.visible_shadow = False
    pl = PT.plasma_volume("ldust", inner=(1.0, 0.93, 0.8), outer=(0.75, 0.68, 0.58), streaks=10.0)
    dome = L.sphere(1.0, loc=site, mat=pl.m, name="dome", seg=32); dome.scale = (0.001,) * 3; dome.visible_shadow = False
    hot = L.glow("hot", (1.0, 0.7, 0.4), 0.0)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1.0)
    proto = bpy.context.object; proto.data.materials.append(hot); proto.hide_render = True
    bits = []
    for k in range(380):
        o = bpy.data.objects.new("bit", proto.data); bpy.context.collection.objects.link(o)
        a = rnd.uniform(0, 2 * math.pi); el = math.radians(rnd.uniform(15, 75))
        v = rnd.uniform(25, 75)
        vel = Vector((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el))) * v
        o.scale = (rnd.uniform(0.8, 2.4),) * 3
        o.visible_shadow = False
        bits.append((o, vel))
    cam = L.camera((0, -300, 2.2), (60, 700, 60), lens=32, fstop=8, focus=900)
    cam.data.clip_end = 20000
    PT.portrait_lens(cam, s, 0.62)

    def update(f):
        t = f / max(1, F - 1)
        p = Vector((-12 + 14 * t, -300 + 140 * t, 7.0 + 2.0 * t))
        dd = f - T0
        up = 40 + 140 * sm(dd / 400) if dd > 0 else 40
        L.aim(cam, p, Vector((20 + 30 * t, 700, up)))
        if dd < 0:
            core.scale = (0.001,) * 3; dome.scale = (0.001,) * 3; flash.data.energy = 0
            for o, vel in bits:
                o.hide_render = True
            return
        sp = math.exp(-dd / 8.0)
        flash.data.energy = 4e9 * sp + 1.5e7 * math.exp(-dd / 120)
        core.scale = (6 + 30 * sm(dd / 25),) * 3
        core.hide_render = dd > 80
        fb.t.nodes["em"].inputs["Strength"].default_value = 80 * sp + 8 * math.exp(-dd / 30)
        fb.t.nodes["nz"].inputs["W"].default_value = dd * 0.03
        rd = 20 + 380 * (1 - math.exp(-dd / 130.0))
        dome.scale = (rd, rd, rd * 0.9)
        pl.t.nodes["k"].inputs[1].default_value = (3.0 * math.exp(-dd / 18) + 0.35 * math.exp(-dd / 300)) * 400 / rd / 40
        pl.t.nodes["nz"].inputs["W"].default_value = dd * 0.003
        pl.t.nodes["cr"].inputs[0].default_value = 0.8 * sm(dd / 120)
        tt = dd / 30.0   # 초
        hot.node_tree.nodes["Emission"].inputs["Strength"].default_value = 40 * math.exp(-dd / 90) + 2
        for o, vel in bits:
            q = site + vel * tt + Vector((0, 0, -0.5 * 1.62 * tt * tt))
            o.hide_render = q.z < site.z - 5
            o.location = q
    return lambda f: update(f * 719.0 / max(1, s["frames"] - 1))
