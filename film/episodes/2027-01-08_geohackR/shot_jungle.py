"""정글 보급로 (3장): 짙은 초록 정글 언덕 사이 붉은 흙길, 군용 트럭 행렬(표식 없음)이 지나감.
비구름이 몰려와(150~) 장대비가 쏟아지고 번개가 번쩍. 길은 점점 반짝이는 진흙탕이 되고 웅덩이가 생기며,
앞 트럭은 바퀴가 빠져 기울고 멈춤(450~). 안개가 깔림. 카메라: 길 옆 낮게 트럭을 따라가다 멈춘 트럭으로 다가감. 0~719."""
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
RAIN = 150


def road_y(x):
    return 18 * math.sin(x / 60.0) + 8 * math.sin(x / 23.0)


def build(s):
    P.reset(s)
    P.look(exposure=0.3, bloom=0.6)
    bpy.context.scene.cycles.volume_bounces = 1
    F = 720
    rnd = random.Random(33)
    w, _ = P.day_sky(elev=30, rot=150, strength=0.12, haze=1.5)
    sunl = P.sun(direction=Vector((0.4, 0.4, -0.8)).normalized(), energy=4.5, angle=1.5, color=(1.0, 0.95, 0.85))
    n, size = 360, 900.0
    xs = np.linspace(-size / 2, size / 2, n); X, Y = np.meshgrid(xs, xs)
    ry = 18 * np.sin(X / 60.0) + 8 * np.sin(X / 23.0)
    dist = np.abs(Y - ry)
    hills = 60 * np.clip(P.fbm(n, 7, seed=21, base=4) + 0.3, 0, None) + 10 * P.fbm(n, 5, seed=4, base=14)
    flat = np.clip((dist - 5) / 25, 0, 1)
    H = (hills * flat + (1 - flat) * (hills.mean() * 0 + 0.0) - 0.3 * (dist < 4)).astype(np.float32)
    H = (H * flat + (1 - flat) * 0.0).astype(np.float32)
    # 땅 재질: 길(붉은 흙 → 젖은 진흙), 나머지 짙은 풀
    gm = P.NT("ground")
    geo = gm.n("ShaderNodeNewGeometry"); tc = gm.n("ShaderNodeTexCoord")
    sp = gm.n("ShaderNodeSeparateXYZ"); gm.l(geo.outputs["Position"], sp.inputs[0])
    roadk = gm.mr(sp.outputs["Z"], 0.6, 0.05, 0.0, 1.0)
    nz = gm.n("ShaderNodeTexNoise", Scale=0.6, Detail=8.0); gm.l(tc.outputs["Object"], nz.inputs["Vector"])
    wet = gm.n("ShaderNodeValue", "wet"); wet.outputs[0].default_value = 0.0
    dirt = gm.n("ShaderNodeMix", _data_type="RGBA"); gm.l(wet.outputs[0], dirt.inputs[0])
    dirt.inputs[6].default_value = (0.42, 0.2, 0.09, 1); dirt.inputs[7].default_value = (0.12, 0.06, 0.03, 1)
    grass = gm.n("ShaderNodeMix", _data_type="RGBA"); gm.l(nz.outputs["Fac"], grass.inputs[0])
    grass.inputs[6].default_value = (0.02, 0.06, 0.015, 1); grass.inputs[7].default_value = (0.05, 0.12, 0.03, 1)
    col = gm.n("ShaderNodeMix", _data_type="RGBA"); gm.l(roadk, col.inputs[0]); gm.l(grass.outputs[2], col.inputs[6]); gm.l(dirt.outputs[2], col.inputs[7])
    puddle = gm.math("MULTIPLY", gm.math("MULTIPLY", roadk, gm.mr(nz.outputs["Fac"], 0.55, 0.62, 0.0, 1.0)), wet.outputs[0])
    rough = gm.mr(gm.math("MAXIMUM", gm.math("MULTIPLY", wet.outputs[0], gm.math("MULTIPLY", roadk, 0.6)), puddle), 0.0, 1.0, 0.85, 0.03)
    pb = gm.n("ShaderNodeBsdfPrincipled"); gm.l(col.outputs[2], pb.inputs["Base Color"]); gm.l(rough, pb.inputs["Roughness"])
    bp = gm.n("ShaderNodeBump", Strength=0.5, Distance=0.2); gm.l(nz.outputs["Fac"], bp.inputs["Height"]); gm.l(bp.outputs[0], pb.inputs["Normal"])
    gm.l(pb.outputs[0], gm.out.inputs[0])
    ter, _ = P.heightfield(H, size, mat=gm.m, name="jungle")
    # 나무: 둥근 수관 덩어리 (인스턴스)
    leafs = [L.principled(f"leaf{k}", c, rough=0.7) for k, c in enumerate(((0.02, 0.08, 0.02), (0.035, 0.1, 0.025), (0.015, 0.06, 0.02)))]
    protos = []
    for k, lm in enumerate(leafs):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1.0)
        o = bpy.context.object; o.data.materials.append(lm); o.hide_render = True
        for pl in o.data.polygons: pl.use_smooth = True
        tx = bpy.data.textures.new(f"cn{k}", "CLOUDS"); tx.noise_scale = 0.5
        dm = o.modifiers.new("d", "DISPLACE"); dm.texture = tx; dm.strength = 0.35
        protos.append(o)
    trunk = L.principled("trunk", (0.08, 0.06, 0.04), rough=0.9)
    tproto = L.cyl(1.0, 1.0, mat=trunk, name="tproto", verts=8); tproto.hide_render = True
    cnt = 0
    for k in range(30000):
        x, y = rnd.uniform(-430, 430), rnd.uniform(-430, 430)
        if abs(y - road_y(x)) < 9:
            continue
        ix = int((x / size + 0.5) * (n - 1)); iy = int((y / size + 0.5) * (n - 1))
        z = float(H[iy, ix])
        pr = protos[k % 3]
        o = bpy.data.objects.new("c", pr.data); bpy.context.collection.objects.link(o)
        o.modifiers.new("d", "DISPLACE").texture = pr.modifiers["d"].texture
        o.modifiers["d"].strength = 0.35
        r = rnd.uniform(3, 7)
        hz = rnd.uniform(9, 18)
        o.location = (x, y, z + hz); o.scale = (r, r, r * 0.7)
        tk = bpy.data.objects.new("tk", tproto.data); bpy.context.collection.objects.link(tk)
        tk.location = (x, y, z + hz / 2); tk.scale = (0.35, 0.35, hz)
        cnt += 1
        if cnt > 7000:
            break
    # 트럭 4대
    olive = L.principled("olive", (0.13, 0.15, 0.08), rough=0.6)
    canvas = L.principled("canvas", (0.2, 0.2, 0.12), rough=0.85)
    tire = L.principled("tire", (0.02, 0.02, 0.02), rough=0.8)
    trucks = []
    for k in range(4):
        root = L.empty(f"tr{k}")
        L.box(2.3, 2.2, 1.8, loc=(0, 2.4, 1.5), mat=olive, name="cab").parent = root
        L.box(2.4, 4.4, 2.2, loc=(0, -1.2, 1.9), mat=canvas, name="bed", bevel=0.2).parent = root
        L.box(2.4, 7.6, 0.4, loc=(0, 0.2, 0.75), mat=olive, name="chassis").parent = root
        for (wx, wy) in ((-1.1, 2.6), (1.1, 2.6), (-1.1, -1.0), (1.1, -1.0), (-1.1, -2.6), (1.1, -2.6)):
            L.cyl(0.5, 0.35, loc=(wx, wy, 0.5), rot=(0, math.pi / 2, 0), mat=tire, name="wheel", verts=20).parent = root
        hl = P.point(f"hl{k}", (0, 4.0, 1.4), 0, (1.0, 0.85, 0.6), r=0.15); hl.parent = root
        trucks.append((root, hl, -160 + k * 14))
    # 비 + 안개 + 번개
    drops, rp = P.rain(5000, (40, 40, 40), (0, 0, 0), rnd, color=(0.75, 0.8, 0.85), strength=0.5, length=0.9, width=0.012, tilt=(0.18, 0.0))
    fog = P.cloud_volume("fog", density=0.0, scale=0.8, dark=0.0, aniso=0.3)
    fv = L.box(900, 900, 50, loc=(0, 0, 20), mat=fog.m, name="fog"); fv.visible_shadow = False
    fog_nodes = fog.t.nodes
    bolt = P.point("bolt", (120, 200, 300), 0, (0.8, 0.85, 1.0), r=30)
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=30, fstop=4.0, focus=15)
    cam.data.clip_end = 5000
    P.portrait_lens(cam, s, 0.72)

    def truck_x(k0, f):
        stop = 450
        ff = min(f, stop) if k0 == -118 else f
        sp_ = 0.12 if f < 300 else 0.12 - 0.08 * sm((f - 300) / 150)
        return k0 + ff * sp_ * (1.0 if k0 != -118 else 1.0)

    def update(f):
        t = f / (F - 1)
        rr = sm((f - RAIN) / 90)
        gm.t.nodes["wet"].outputs[0].default_value = sm((f - RAIN - 40) / 260)
        sunl.data.energy = 4.5 * (1 - 0.85 * rr)
        w.node_tree.nodes["bg"].inputs[1].default_value = 0.12 * (1 - 0.88 * rr)
        fog_nodes["dens"].inputs[1].default_value = 0.05 * rr
        fog_nodes["mp"].inputs["Location"].default_value = (f * 0.002, 0, 0)
        fl = 0.0
        for tb in (330, 345, 560):
            if 0 <= f - tb < 6:
                fl = 1.0
        bolt.data.energy = 4e8 * fl
        lead = None
        for k, (root, hl, k0) in enumerate(trucks):
            stuck = (k == 3)
            sp_ = 0.12 * (1 - 0.65 * sm((f - 280) / 170))
            x = k0 + 0.12 * min(f, 280) + sp_ * max(0, f - 280) if not stuck else k0 + 0.12 * min(f, 280) + 0.06 * max(0, min(f, 450) - 280)
            if stuck:
                lead = x
            y = road_y(x)
            dy = road_y(x + 1) - y
            sink = 0.5 * sm((f - 420) / 60) if stuck else 0.12 * gm.t.nodes["wet"].outputs[0].default_value
            root.location = (x, y, -sink)
            root.rotation_euler = (0.0, (0.12 * sm((f - 430) / 40)) if stuck else 0.0, math.atan2(dy, 1) - math.pi / 2)
            hl.data.energy = 300 * rr
        cpos = Vector((lead - 14 + 6 * sm(t), road_y(lead - 14) - 9 + 2 * sm(t), 2.2 - 0.6 * sm(t)))
        tg = Vector((lead, road_y(lead), 1.4))
        L.aim(cam, cpos, tg)
        cam.data.dof.focus_distance = (cpos - tg).length
        for i, (o, p, v) in enumerate(drops):
            z = (p.z - f * 0.9 * v) % 40.0
            ox, oy = p.x * 0.5, p.y * 0.5
            if abs(ox) < 3 and abs(oy) < 3:
                ox += 3 if ox >= 0 else -3
            o.location = (cpos.x + ox + 0.18 * (40 - z) * 0.3, cpos.y + oy, z - 2)
            o.hide_render = rr < 0.02 or ((i * 37) % 100) / 100.0 > rr
    return lambda f: update(f * 719.0 / max(1, s["frames"] - 1))
