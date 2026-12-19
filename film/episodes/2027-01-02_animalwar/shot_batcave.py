"""박쥐 동굴 (박쥐 폭탄 장): 해 질 녘 사막 언덕의 거대한 동굴 입구(깊은 검은 구멍). 하늘은 주황→보라. 동굴에서 박쥐 수천 마리가
소용돌이치며 솟구쳐 연기 기둥처럼 하늘로 흘러감. 몇 마리는 카메라 바로 앞을 휙 지나감(날개막·털 보임). 카메라: 동굴 가장자리 낮은 곳에서
천천히 올려다보며 옆으로 흐름. 0~719."""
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
NB = 4200


def build(s):
    P.reset(s)
    P.look(exposure=0.6, bloom=0.4)
    F = 720
    rnd = random.Random(9)
    w, _ = P.day_sky(elev=1.5, rot=250, strength=0.09, haze=2.5)
    sdir = Vector((0.9, -0.3, -0.06)).normalized()
    P.sun(direction=sdir, energy=2.2, angle=2.0, color=(1.0, 0.55, 0.3))
    # 언덕 + 동굴 구멍
    n, size = 420, 900.0
    xs = np.linspace(-size / 2, size / 2, n); X, Y = np.meshgrid(xs, xs)
    H = 25 * P.fbm(n, 7, seed=3, base=3) * 2 + 0.04 * Y
    r = np.sqrt((X / 1.4) ** 2 + (Y - 40) ** 2)
    H = np.where(r < 22, H - 60 * np.clip((22 - r) / 6, 0, 1), H)
    H += 3 * np.exp(-((r - 24) / 4) ** 2)
    rock = P.NT("rock")
    tc = rock.n("ShaderNodeTexCoord"); geo = rock.n("ShaderNodeNewGeometry")
    sz = rock.n("ShaderNodeSeparateXYZ"); rock.l(geo.outputs["Normal"], sz.inputs[0])
    nz = rock.n("ShaderNodeTexNoise", Scale=0.05, Detail=10.0, Roughness=0.65); rock.l(tc.outputs["Object"], nz.inputs["Vector"])
    c = rock.n("ShaderNodeMix", _data_type="RGBA"); rock.l(nz.outputs["Fac"], c.inputs[0])
    c.inputs[6].default_value = (0.42, 0.33, 0.24, 1); c.inputs[7].default_value = (0.25, 0.2, 0.15, 1)
    veg = rock.n("ShaderNodeMix", _data_type="RGBA"); rock.l(rock.mr(sz.outputs["Z"], 0.9, 0.98), veg.inputs[0]); rock.l(c.outputs[2], veg.inputs[6]); veg.inputs[7].default_value = (0.2, 0.2, 0.1, 1)
    pb = rock.n("ShaderNodeBsdfPrincipled", Roughness=0.95); rock.l(veg.outputs[2], pb.inputs["Base Color"])
    nb = rock.n("ShaderNodeTexNoise", Scale=1.5, Detail=8.0); rock.l(tc.outputs["Object"], nb.inputs["Vector"])
    bp = rock.n("ShaderNodeBump", Strength=0.6, Distance=0.3); rock.l(nb.outputs["Fac"], bp.inputs["Height"]); rock.l(bp.outputs[0], pb.inputs["Normal"])
    rock.l(pb.outputs[0], rock.out.inputs[0])
    P.heightfield(H.astype(np.float32), size, mat=rock.m, name="hills")
    P.heightfield((40 * P.fbm(160, 6, seed=8) + 10).astype(np.float32), 20000, loc=(0, 0, -30), mat=rock.m, name="far")
    # 덤불 (작은 어두운 덩어리)
    bush = L.principled("bush", (0.08, 0.09, 0.04), rough=0.9)
    for k in range(140):
        x, y = rnd.uniform(-200, 200), rnd.uniform(-150, 250)
        if (x / 1.4) ** 2 + (y - 40) ** 2 < 30 ** 2:
            continue
        i = int((y + size / 2) / size * (n - 1)); j = int((x + size / 2) / size * (n - 1))
        L.sphere(rnd.uniform(0.6, 1.6), loc=(x, y, float(H[i, j]) + 0.3), scale=(1, 1, 0.6), mat=bush, name="bush", seg=8)
    # 박쥐 (날갯짓 6장 돌려 씀)
    BM = P.bat_mats()
    protos = []
    for k in range(6):
        o = P.bat_proto(BM, k / 6.0, f"batp{k}")
        o.hide_render = True; o.hide_viewport = True
        protos.append(o.data)
    bats = []
    for k in range(NB):
        o = bpy.data.objects.new("bat", protos[0]); bpy.context.collection.objects.link(o)
        o.visible_shadow = False
        sc = rnd.uniform(2.0, 3.0)
        o.scale = (sc, sc, sc)
        bats.append((o, rnd.random(), rnd.uniform(0.6, 1.4), rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.randrange(6), rnd.uniform(0.7, 1.3)))
    close = []
    for k in range(14):
        o = bpy.data.objects.new("batc", protos[0]); bpy.context.collection.objects.link(o)
        close.append((o, rnd.uniform(0, 720), rnd.uniform(-1, 1), rnd.randrange(6)))
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=24, fstop=4, focus=60)
    cam.data.clip_end = 40000
    P.portrait_lens(cam, s, 0.7)
    mouth = Vector((0, 40, -20))

    def path(u, a, b, sp):
        """u 0~1: 동굴 속 → 입구에서 소용돌이 → 하늘 멀리 (+x 쪽으로 흘러감)."""
        z = -25 + 200 * u ** 1.15
        rad = 3 + 16 * u + 4 * a * (0.3 + u)
        ang = u * 14 * sp + b * 6
        drift = Vector((140 * u ** 2, 60 * u ** 2, 0))
        return mouth + Vector((math.cos(ang) * rad, math.sin(ang) * rad * 0.8, z)) + drift

    def update(f):
        t = f / (F - 1)
        grow = sm(f / 90.0)   # 처음엔 몇 마리 → 곧 강물처럼
        for i, (o, off, sp, a, b, ph, spd) in enumerate(bats):
            if i > NB * (0.15 + 0.85 * grow):
                o.hide_render = True; continue
            o.hide_render = False
            u = (off + f * 0.0022 * spd) % 1.0
            p = path(u, a, b, sp)
            q = path(min(1.0, u + 0.004), a, b, sp)
            d = (q - p).normalized()
            o.location = p
            o.rotation_euler = d.to_track_quat("Y", "Z").to_euler()
            o.data = protos[(int(f) + ph) % 6]
        cp = Vector((-30 + 12 * t, -8 + 4 * t, 3 + 3 * t))
        tg = Vector((6 + 22 * t, 40 + 10 * t, 12 + 28 * sm(t)))
        L.aim(cam, cp, tg)
        # 카메라 앞을 지나가는 박쥐
        fwd = (tg - cp).normalized(); right = fwd.cross(Vector((0, 0, 1))).normalized()
        for o, t0, side, ph in close:
            k = (f - t0) % 160
            if k > 40:
                o.hide_render = True; continue
            o.hide_render = False
            u = k / 40.0
            o.location = cp + fwd * (3.0 + 2 * abs(side)) + right * (-3 + 6 * u) * (1 if side > 0 else -1) + Vector((0, 0, 0.6 * side + 0.4 * math.sin(u * 6)))
            d = right * (1 if side > 0 else -1)
            o.rotation_euler = d.to_track_quat("Y", "Z").to_euler()
            o.scale = (1.0, 1.0, 1.0)
            o.data = protos[(int(f) + ph) % 6]
    return lambda f: update(f * 719.0 / max(1, s["frames"] - 1))
