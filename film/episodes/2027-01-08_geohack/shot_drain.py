"""말라 가는 지중해 (2장): 높은 하늘에서 내려다본 푸른 바다와 섬들. 시간이 빨리 흘러 수면이 200m 까지 쭉 내려감 —
섬들이 커지며 서로 이어지고, 하얀 소금기 낀 바다 밑바닥이 드러나며, 항구의 부두는 허공에 걸리고 배들은 바닥에 기울어 얹힘.
카메라: 높은 곳에서 천천히 내려오며 한 항구 쪽으로 다가감. 0~719."""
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
DROP = 200.0


def build(s):
    P.reset(s)
    P.look(exposure=0.0, bloom=0.4)
    F = 720
    rnd = random.Random(28)
    w, _ = P.day_sky(elev=45, rot=200, strength=0.16, haze=1.2)
    P.sun(direction=Vector((0.7, 0.5, -0.45)).normalized(), energy=5.5, angle=0.8, color=(1.0, 0.95, 0.88))
    n, size = 700, 60000.0
    xs = np.linspace(-size / 2, size / 2, n); X, Y = np.meshgrid(xs, xs)
    base = P.fbm(n, 9, seed=12, base=3)
    H = (-260 + 1400 * base + 600 * np.clip(P.fbm(n, 8, seed=5, base=9), 0, None) * (base > 0.15)).astype(np.float32)
    H = np.where(Y > 9000, H + 700 * ((Y - 9000) / 6000), H).astype(np.float32)
    mt = P.NT("land")
    geo = mt.n("ShaderNodeNewGeometry"); tc = mt.n("ShaderNodeTexCoord")
    sz = mt.n("ShaderNodeSeparateXYZ"); mt.l(geo.outputs["Normal"], sz.inputs[0])
    sp = mt.n("ShaderNodeSeparateXYZ"); mt.l(geo.outputs["Position"], sp.inputs[0])
    nz = mt.n("ShaderNodeTexNoise", Scale=0.0015, Detail=10.0); mt.l(tc.outputs["Object"], nz.inputs["Vector"])
    nz2 = mt.n("ShaderNodeTexNoise", Scale=0.02, Detail=6.0); mt.l(tc.outputs["Object"], nz2.inputs["Vector"])
    g = mt.n("ShaderNodeMix", _data_type="RGBA"); mt.l(nz.outputs["Fac"], g.inputs[0])
    g.inputs[6].default_value = (0.22, 0.26, 0.1, 1); g.inputs[7].default_value = (0.45, 0.38, 0.22, 1)
    # 드러난 바닥: 0 아래는 하얀 소금 + 회갈색 진흙 (lvl 노드로 현재 수면 높이를 받음)
    lvl = mt.n("ShaderNodeValue", "lvl"); lvl.outputs[0].default_value = 0.0
    below = mt.mr(mt.math("SUBTRACT", sp.outputs["Z"], lvl.outputs[0]), 1.0, 0.0, 0.0, 1.0)
    seabed_k = mt.mr(sp.outputs["Z"], 2.0, -5.0, 0.0, 1.0)
    ring = mt.mr(mt.math("SINE", mt.math("MULTIPLY", sp.outputs["Z"], 0.25)), 0.8, 1.0, 0.0, 0.8)
    salt = mt.n("ShaderNodeMix", _data_type="RGBA"); mt.l(mt.math("MAXIMUM", ring, mt.mr(nz2.outputs["Fac"], 0.55, 0.7)), salt.inputs[0])
    salt.inputs[6].default_value = (0.5, 0.42, 0.32, 1); salt.inputs[7].default_value = (0.93, 0.92, 0.88, 1)
    c = mt.n("ShaderNodeMix", _data_type="RGBA"); mt.l(seabed_k, c.inputs[0]); mt.l(g.outputs[2], c.inputs[6]); mt.l(salt.outputs[2], c.inputs[7])
    pb = mt.n("ShaderNodeBsdfPrincipled", Roughness=0.85); mt.l(c.outputs[2], pb.inputs["Base Color"])
    bp = mt.n("ShaderNodeBump", Strength=0.6, Distance=8.0); mt.l(nz2.outputs["Fac"], bp.inputs["Height"]); mt.l(bp.outputs[0], pb.inputs["Normal"])
    mt.l(pb.outputs[0], mt.out.inputs[0])
    ter, _ = P.heightfield(H, size, mat=mt.m, name="basin")
    sea_m = L.principled("sea", (0.004, 0.04, 0.07), rough=0.05)
    L.add_bump(sea_m, "noise", 0.01, 0.3, 2.0)
    sb = sea_m.node_tree.nodes["Principled BSDF"]
    sea = L.box(size, size, 0.1, loc=(0, 0, 0), mat=sea_m, name="sea")
    # 항구 (원래 해안 z≈0 근처): 부두 + 건물 + 배들
    port = Vector((3200, 2600, 0))
    ix = int((port.x / size + 0.5) * (n - 1)); iy = int((port.y / size + 0.5) * (n - 1))
    # 항구 자리 찾기: 0 근처 높이
    best = None
    for jj in range(n // 2, n - 20, 3):
        for ii in range(n // 2, n - 20, 3):
            if abs(H[jj, ii] - 3) < 4 and H[jj, ii + 6] < -60:
                best = (ii, jj); break
        if best:
            break
    if best:
        port = Vector((xs[best[0]], xs[best[1]], 0))
    conc = L.principled("pier", (0.6, 0.58, 0.55), rough=0.7)
    for k in range(4):
        L.box(260, 26, 6, loc=(port.x + 150, port.y - 120 + k * 80, 1), mat=conc, name="pier")
        for m in range(6):
            L.cyl(2.5, 220, loc=(port.x + 40 + m * 45, port.y - 120 + k * 80, -110), mat=conc, name="pile", verts=12)
    for k in range(30):
        h = rnd.uniform(12, 40)
        L.box(rnd.uniform(20, 40), rnd.uniform(20, 40), h, loc=(port.x - 120 - rnd.uniform(0, 400), port.y + rnd.uniform(-300, 300), h / 2 + 2),
              mat=L.principled(f"house{k}", (0.85, 0.8, 0.7) if k % 3 else (0.75, 0.45, 0.3), rough=0.7), name="house")
    ships = []
    for k in range(6):
        sh = P.cargo_ship(name=f"sh{k}", L_=rnd.uniform(60, 110))
        p = port + Vector((400 + rnd.uniform(0, 900), rnd.uniform(-500, 500), 0))
        ii = int((p.x / size + 0.5) * (n - 1)); jj = int((p.y / size + 0.5) * (n - 1))
        floor = float(H[jj, ii])
        sh.location = (p.x, p.y, 2); sh.rotation_euler = (0, 0, rnd.uniform(0, 3.14))
        ships.append((sh, floor, rnd.uniform(-0.25, 0.25)))
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=28)
    cam.data.clip_end = 120000
    P.portrait_lens(cam, s, 0.7)

    def update(f):
        t = f / (F - 1)
        z = -DROP * sm((t - 0.05) / 0.85)
        sea.location.z = z
        mt.t.nodes["lvl"].outputs[0].default_value = z
        for sh, floor, tilt in ships:
            zz = max(z, floor + 5)
            sh.location.z = zz + 2
            on = 1.0 if zz > z + 1 else 0.0
            sh.rotation_euler.x = tilt * on; sh.rotation_euler.y = 0.15 * on
        u = sm(t)
        cp = Vector((port.x - 5000 + 3600 * u, port.y - 6000 + 4400 * u, 3800 - 2900 * u))
        tg = Vector((port.x + 600 * u, port.y + 300 * (1 - u), -80 * u))
        L.aim(cam, cp, tg)
    return lambda f: update(f * 719.0 / max(1, s["frames"] - 1))
