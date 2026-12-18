"""원자 호수 (3장 끝): 넓은 카자흐스탄 초원(누런 풀), 낮은 해. 앞쪽 풀밭에 녹슨 기둥 위 노란 방사능 경고판이 서 있고,
카메라가 그 옆을 지나 날아오르면 지름 약 400m 완벽한 원형 호수가 드러남 — 높이 솟은 흙 둑에 둘러싸인 검푸른 물,
옆으로 흐르는 작은 강. 바람에 풀이 흔들림. 0~719."""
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
HERE = Path(__file__).resolve().parent


def build(s):
    PT.reset(s)
    PT.look(exposure=0.0, bloom=0.4)
    F = 720   # 장면 시간표는 720프레임 기준 — 실제 프레임 수(s["frames"])로 늘이고 줄임
    rnd = random.Random(41)
    w, _ = PT.day_sky(elev=14, rot=250, strength=0.05, haze=2.0)
    sdir = Vector((-0.75, 0.45, -0.25)).normalized()
    PT.sun(direction=sdir, energy=4.0, angle=1.5, color=(1.0, 0.85, 0.65))
    n, size = 520, 5000.0
    xs = np.linspace(-size / 2, size / 2, n)
    X, Y = np.meshgrid(xs, xs)
    LC = (0.0, 900.0)
    r = np.sqrt((X - LC[0]) ** 2 + (Y - LC[1]) ** 2)
    x = r / 205.0
    H = 4.0 * PT.fbm(n, 8, seed=7, base=6) * 3
    # 강 (왼쪽에서 와서 호수 옆을 지나감)
    rv = 900 + 260 * np.sin(X / 600.0) - 120
    river = np.exp(-((Y - rv - 0.35 * X) / 22.0) ** 2)
    H -= 7 * river
    inner = -40 * (1 - x ** 2) + 30 * x ** 6
    rim = 34 * np.exp(-((x - 1.05) / 0.32) ** 2) + 8 * np.exp(-((x - 1.5) / 0.6) ** 2)
    H = np.where(x < 1, inner, H + rim)
    nt = PT.NT("steppe")
    geo = nt.n("ShaderNodeNewGeometry"); tc = nt.n("ShaderNodeTexCoord")
    sepz = nt.n("ShaderNodeSeparateXYZ"); nt.l(geo.outputs["Normal"], sepz.inputs[0])
    nz = nt.n("ShaderNodeTexNoise", Scale=0.004, Detail=10.0, Roughness=0.65); nt.l(tc.outputs["Object"], nz.inputs["Vector"])
    g = nt.n("ShaderNodeMix", _data_type="RGBA"); nt.l(nz.outputs["Fac"], g.inputs[0])
    g.inputs[6].default_value = (0.32, 0.27, 0.13, 1); g.inputs[7].default_value = (0.22, 0.22, 0.1, 1)
    slope = nt.mr(sepz.outputs["Z"], 0.93, 0.75)
    m = nt.n("ShaderNodeMix", _data_type="RGBA"); nt.l(slope, m.inputs[0]); nt.l(g.outputs[2], m.inputs[6]); m.inputs[7].default_value = (0.3, 0.25, 0.2, 1)
    pb = nt.n("ShaderNodeBsdfPrincipled", Roughness=0.95); nt.l(m.outputs[2], pb.inputs["Base Color"])
    nb = nt.n("ShaderNodeTexNoise", Scale=0.6, Detail=6.0); nt.l(tc.outputs["Object"], nb.inputs["Vector"])
    bp = nt.n("ShaderNodeBump", Strength=0.5, Distance=0.3); nt.l(nb.outputs["Fac"], bp.inputs["Height"]); nt.l(bp.outputs[0], pb.inputs["Normal"])
    nt.l(pb.outputs[0], nt.out.inputs[0])
    ter, _ = PT.heightfield(H.astype(np.float32), size, mat=nt.m, name="steppe")
    PT.heightfield((6 * PT.fbm(160, 6, seed=3) - 4).astype(np.float32), 60000, loc=(0, 0, -3), mat=nt.m, name="far")
    water = L.principled("lake", (0.01, 0.025, 0.03), rough=0.04)
    wb = water.node_tree.nodes["Principled BSDF"]
    L.add_bump(water, "noise", 0.15, 0.15, 0.05)
    L.cyl(260, 1, loc=(LC[0], LC[1], -14.0), mat=water, name="lake", verts=128)
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, -4.2)); rvw = bpy.context.object; rvw.data.materials.append(water)
    # 풀 (카메라 근처 털)
    grass_m = L.principled("grass", (0.36, 0.3, 0.13), rough=0.7)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0))
    patch = bpy.context.object; patch.name = "patch"
    # 앞쪽 풀밭: 지형 위에 붙은 작은 판 (높이는 근처 지형 높이로)
    ii = int((0 + size / 2) / size * (n - 1))
    z0 = float(H[int((-300 + size / 2) / size * (n - 1)), ii])
    patch.location = (0, -250, z0 + 0.05); patch.scale = (70, 70, 1)
    patch.data.materials.append(grass_m)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    ps = patch.modifiers.new("hair", "PARTICLE_SYSTEM").particle_system.settings
    ps.type = "HAIR"; ps.count = 40000; ps.hair_length = 0.5; ps.use_advanced_hair = False
    ps.child_type = "SIMPLE"; ps.rendered_child_count = 6; ps.child_radius = 0.15; ps.roughness_1 = 0.08; ps.roughness_endpoint = 0.08; ps.child_length_threshold = 0.4; ps.child_length = 0.9
    ps.render_type = "PATH"
    try:
        ps.root_radius = 0.6; ps.tip_radius = 0.0; ps.radius_scale = 0.01
    except Exception:
        pass
    patch.data.materials.append(grass_m)
    patch.hide_render = False
    # 경고판
    rust = L.add_bump(L.principled("rust", (0.25, 0.12, 0.06), metal=0.6, rough=0.8), "noise", 30, 0.8, 0.003)
    sg = L.empty("sign", loc=(-4.0, -270, z0))
    L.cyl(0.05, 2.0, loc=(0, 0, 1.0), mat=rust, parent=sg, name="post", verts=10)
    sm_ = PT.NT("signm")
    tc2 = sm_.n("ShaderNodeTexCoord")
    im = sm_.n("ShaderNodeTexImage"); im.image = bpy.data.images.load(str(HERE / "sign.png")); sm_.l(tc2.outputs["UV"], im.inputs[0])
    dirt = sm_.n("ShaderNodeTexNoise", Scale=12.0, Detail=6.0); sm_.l(tc2.outputs["UV"], dirt.inputs["Vector"])
    mx = sm_.n("ShaderNodeMix", _data_type="RGBA", _blend_type="MULTIPLY"); mx.inputs[0].default_value = 0.6
    sm_.l(im.outputs[0], mx.inputs[6]); sm_.l(dirt.outputs["Color"], mx.inputs[7])
    pb2 = sm_.n("ShaderNodeBsdfPrincipled", Roughness=0.6); sm_.l(mx.outputs[2], pb2.inputs["Base Color"]); sm_.l(pb2.outputs[0], sm_.out.inputs[0])
    bpy.ops.mesh.primitive_plane_add(size=0.7, location=(0, -0.06, 1.75)); pl = bpy.context.object
    pl.rotation_euler = (math.pi / 2, 0, 0); pl.parent = sg; pl.data.materials.append(sm_.m)
    sg.rotation_euler = (0.05, -0.04, 0.35)
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=28, fstop=2.8, focus=4)
    cam.data.clip_end = 100000
    PT.portrait_lens(cam, s, 0.7)
    wind = bpy.data.objects.new("wind", None); bpy.context.collection.objects.link(wind)

    def update(f):
        t = f / max(1, F - 1)
        e = sm(t)
        p = Vector((-1.5 + 60 * e, -276 + 520 * sm((t - 0.1) / 0.9), z0 + 1.2 + 260 * sm((t - 0.15) / 0.85)))
        sign_p = Vector((-4.0, -270, z0 + 1.7))
        lake_p = Vector((LC[0], LC[1], 0))
        tgt = sign_p.lerp(lake_p, sm((t - 0.12) / 0.45))
        L.aim(cam, p, tgt)
        cam.data.dof.focus_distance = (p - tgt).length
        cam.data.dof.aperture_fstop = 2.8 + 20 * sm((t - 0.1) / 0.3)
    return lambda f: update(f * 719.0 / max(1, s["frames"] - 1))
