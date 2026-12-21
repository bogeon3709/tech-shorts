"""캐나다 산속 호수의 시험용 얼음 배: 눈 덮인 바위산에 둘러싸인 맑은 청록 호수, 물가엔 전나무 숲.
호수 가운데 길이 18m 얼음 덩어리 배(나무 지붕 창고 + 냉동기)가 떠 있음. 시간이 빨리 흘러(해가 몇 번 뜨고 짐)
얼음이 줄어들며 낮아지고, 끝(600~)엔 지붕이 기울며 물속으로 가라앉음 → 물결만 남음.
카메라: 물 위 낮게 천천히 돌며 다가감. 0~719."""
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


def build(s):
    P.reset(s)
    P.look(exposure=0.0, bloom=0.4)
    F = 720
    rnd = random.Random(19)
    w, _ = P.day_sky(elev=30, rot=140, strength=0.1, haze=0.8)
    sky = w.node_tree.nodes["Sky Texture"] if "Sky Texture" in w.node_tree.nodes else None
    sunl = P.sun(direction=Vector((-0.5, 0.6, -0.6)).normalized(), energy=5.0, angle=0.8, color=(1.0, 0.95, 0.88))
    # 산: 호수 둘레로 솟는 지형
    n, size = 420, 3200.0
    xs = np.linspace(-size / 2, size / 2, n); X, Y = np.meshgrid(xs, xs)
    R = np.sqrt(X ** 2 + (Y * 1.4) ** 2)
    ridge = np.clip((R - 520) / 1000, 0, 1) ** 1.4
    H = (ridge * (900 + 900 * P.fbm(n, 9, seed=3, base=6)) + 18 * P.fbm(n, 6, seed=9, base=12) - 6).astype(np.float32)
    rock = P.NT("rock")
    geo = rock.n("ShaderNodeNewGeometry"); tc = rock.n("ShaderNodeTexCoord")
    sz = rock.n("ShaderNodeSeparateXYZ"); rock.l(geo.outputs["Normal"], sz.inputs[0])
    sp = rock.n("ShaderNodeSeparateXYZ"); rock.l(geo.outputs["Position"], sp.inputs[0])
    nz = rock.n("ShaderNodeTexNoise", Scale=0.02, Detail=10.0); rock.l(tc.outputs["Object"], nz.inputs["Vector"])
    snow = rock.math("MULTIPLY", rock.mr(sp.outputs["Z"], 420, 560), rock.mr(sz.outputs["Z"], 0.55, 0.8))
    forest = rock.math("MULTIPLY", rock.mr(sp.outputs["Z"], 200, 120), rock.mr(sz.outputs["Z"], 0.6, 0.85))
    c1 = rock.n("ShaderNodeMix", _data_type="RGBA"); rock.l(nz.outputs["Fac"], c1.inputs[0])
    c1.inputs[6].default_value = (0.18, 0.17, 0.16, 1); c1.inputs[7].default_value = (0.32, 0.3, 0.28, 1)
    c2 = rock.n("ShaderNodeMix", _data_type="RGBA"); rock.l(forest, c2.inputs[0]); rock.l(c1.outputs[2], c2.inputs[6]); c2.inputs[7].default_value = (0.03, 0.08, 0.04, 1)
    c3 = rock.n("ShaderNodeMix", _data_type="RGBA"); rock.l(snow, c3.inputs[0]); rock.l(c2.outputs[2], c3.inputs[6]); c3.inputs[7].default_value = (0.9, 0.92, 0.95, 1)
    pb = rock.n("ShaderNodeBsdfPrincipled", Roughness=0.85); rock.l(c3.outputs[2], pb.inputs["Base Color"])
    nb = rock.n("ShaderNodeTexNoise", Scale=0.15, Detail=8.0); rock.l(tc.outputs["Object"], nb.inputs["Vector"])
    bp = rock.n("ShaderNodeBump", Strength=0.6, Distance=2.0); rock.l(nb.outputs["Fac"], bp.inputs["Height"]); rock.l(bp.outputs[0], pb.inputs["Normal"])
    rock.l(pb.outputs[0], rock.out.inputs[0])
    ter, _ = P.heightfield(H, size, mat=rock.m, name="mountains")
    # 호수 물
    wm = L.principled("lake", (0.01, 0.06, 0.06), rough=0.04)
    L.add_bump(wm, "noise", 0.6, 0.12, 0.08)
    lake = L.box(3200, 3200, 0.05, loc=(0, 0, 0), mat=wm, name="lake")
    # 전나무 (물가 숲)
    bark = L.principled("bark", (0.04, 0.03, 0.02), rough=0.9)
    leaf = L.principled("fir", (0.02, 0.07, 0.035), rough=0.8)
    bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=1.0, depth=1.0)
    cone = bpy.context.object; cone.data.materials.append(leaf); cone.hide_render = True
    placed = 0
    for k in range(40000):
        x, y = rnd.uniform(-1500, 1500), rnd.uniform(-1150, 1150)
        ix = int((x / size + 0.5) * (n - 1)); iy = int((y / size + 0.5) * (n - 1))
        z = H[iy, ix]
        if z < 2 or z > 150:
            continue
        h = rnd.uniform(10, 24)
        o = bpy.data.objects.new("t", cone.data); bpy.context.collection.objects.link(o)
        o.location = (x, y, z + h * 0.35); o.scale = (h * 0.2, h * 0.2, h)
        placed += 1
        if placed > 7000:
            break
    # 시험용 배: 얼음 덩어리 + 나무 지붕 창고 + 냉동기
    ice = P.ice_mat("pice", tint=(0.55, 0.7, 0.8), pulp=0.25, k=0.15)
    boat = L.empty("boat", loc=(0, 0, 0))
    blk = L.box(9, 18, 6, loc=(0, 0, -1.5), mat=ice.m, name="block", bevel=0.6); blk.parent = boat
    wood = L.principled("wood", (0.25, 0.15, 0.08), rough=0.7)
    L.add_bump(wood, "wave", 8.0, 0.3, 0.01)
    roof = L.empty("roof", loc=(0, 0, 1.5)); roof.parent = boat
    for sgn in (-1, 1):
        L.box(5.4, 18.6, 0.25, loc=(sgn * 2.4, 0, 2.2), rot=(0, sgn * 0.5, 0), mat=wood, name="roofp").parent = roof
        for k in range(5):
            L.box(0.25, 0.25, 2.2, loc=(sgn * 4.2, -8 + k * 4, 0.9), mat=wood, name="post").parent = roof
    L.box(9.2, 0.3, 2.3, loc=(0, 9.1, 0.95), mat=wood, name="endwall").parent = roof
    L.box(2.0, 2.0, 1.4, loc=(2.5, -6, 0.6), mat=L.principled("motor", (0.2, 0.3, 0.22), metal=0.6, rough=0.4), name="motor").parent = roof
    ripple = []
    rm = L.glow("ripple", (0.6, 0.8, 0.9), 0.0)
    for k in range(5):
        r = L.torus(10, 0.05, loc=(0, 0, 0.05), mat=rm, name="rip", seg=96); r.hide_render = True
        ripple.append(r)
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=26)
    cam.data.clip_end = 20000
    P.portrait_lens(cam, s, 0.72)

    def update(f):
        t = f / (F - 1)
        # 해: 하루가 약 200프레임 (뜨고 짐)
        az = 2 * math.pi * f / 240.0
        d = Vector((math.cos(az) * 0.6, math.sin(az) * 0.6, -0.8)).normalized()
        sunl.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        # 녹음: 0.3 → 높이·크기 줄고 가라앉음
        mlt = sm(t / 0.85)
        blk.scale = (1 - 0.35 * mlt, 1 - 0.25 * mlt, 1 - 0.55 * mlt)
        sink = sm((t - 0.8) / 0.18)
        boat.location = (0, 0, -1.0 * mlt - 9.0 * sink)
        boat.rotation_euler = (0.35 * sink, 0.15 * sink, 0)
        for k, r in enumerate(ripple):
            e = (f - 590 - k * 14) / 80.0
            r.hide_render = not (0 <= e < 1)
            r.scale = (0.8 + 3.0 * e,) * 3
            rm.node_tree.nodes["Emission"].inputs["Strength"].default_value = 0.25 * (1 - max(0, min(1, e)))
        a = math.radians(200 + 60 * t)
        rr = 120 - 55 * sm(t)
        cp = Vector((math.cos(a) * rr, math.sin(a) * rr, 5 + 8 * (1 - sm(t))))
        tg = Vector((0, 0, 40 - 36 * sm(t)))
        L.aim(cam, cp, tg)
    return lambda f: update(f * 719.0 / max(1, s["frames"] - 1))
