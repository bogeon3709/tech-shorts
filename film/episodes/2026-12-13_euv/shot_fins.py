"""칩 속 트랜지스터 (크기 과장, 일반적인 핀 구조): 실리콘 바닥 위로 얇은 핀(벽)들이 나란히 서 있고, 그 위를 게이트(금속 띠)가
가로지름. 위층엔 구리 배선이 여러 층으로 얽혀 있음. 카메라가 배선 사이를 낮게 날며 들어감. 보랏빛 극자외선이 위에서
비추며 모양이 '새겨지는' 느낌(위에서 빛 띠가 지나감). 0~239."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import bpy
from mathutils import Vector
from film import lib3d as L

ANCHORS = ["a_fin", "a_gate", "a_wire"]


def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def build(s):
    L.reset(1080, 1920)
    _c = bpy.context.scene.cycles
    _c.max_bounces = 5; _c.glossy_bounces = 3; _c.diffuse_bounces = 2; _c.transmission_bounces = 2; _c.transparent_max_bounces = 4
    L.world("studio_small_09", strength=0.04, rot=0.6, bg=(0.002, 0.002, 0.004))
    L.bloom(threshold=1.0, strength=0.7, size=0.6)
    try:
        bpy.context.scene.view_settings.look = "AgX - Punchy"
    except Exception:
        pass
    si = L.add_bump(L.principled("si", (0.28, 0.3, 0.36), rough=0.25, metal=0.4), "noise", 6, 0.2, 0.01)
    si.node_tree.nodes["Principled BSDF"].inputs["Thin Film Thickness"].default_value = 450
    gate = L.principled("gate", (0.75, 0.76, 0.8), rough=0.22, metal=1.0)
    ox = L.principled("ox", (0.15, 0.35, 0.6), rough=0.15, coat=1.0)
    cu = L.add_bump(L.principled("cu", (0.95, 0.55, 0.32), rough=0.2, metal=1.0), "noise", 10, 0.15, 0.005)
    via = L.principled("via", (0.85, 0.85, 0.88), rough=0.2, metal=1.0)
    L.box(60, 60, 0.4, loc=(0, 0, -0.2), mat=si, name="sub")
    # 핀: x 방향으로 긴 얇은 벽, y 간격 0.6
    for j in range(-12, 13):
        L.box(30, 0.14, 0.9, loc=(0, j * 0.6, 0.45), bevel=0.03, mat=si, name=f"fin{j}")
    # 게이트: y 방향 띠, x 간격 1.2, 핀을 감싸도록 높게
    for i in range(-12, 13):
        L.box(0.3, 16, 1.3, loc=(i * 1.2, 0, 0.65), bevel=0.04, mat=gate, name=f"gate{i}")
        L.box(0.42, 16, 0.12, loc=(i * 1.2, 0, 1.36), bevel=0.02, mat=ox, name=f"cap{i}")
    # 배선층 3단
    rnd = random.Random(4)
    for lv, z in enumerate((2.4, 3.6, 4.9)):
        for k in range(-10, 11):
            if lv % 2 == 0:
                L.box(16 - 2 * lv, 0.32 + 0.1 * lv, 0.4 + 0.1 * lv, loc=(6 + lv, k * (1.3 + 0.4 * lv), z), bevel=0.04, mat=cu, name=f"w{lv}_{k}")
            else:
                L.box(0.4, 30, 0.45, loc=(k * 0.8 + 8, 0, z), bevel=0.04, mat=cu, name=f"w{lv}_{k}")
        for q in range(70):
            x, y = rnd.uniform(-1, 13), rnd.uniform(-12, 12)
            L.cyl(0.1, 1.0, loc=(round(x / 1.2) * 1.2, round(y / 1.3) * 1.3, z - 0.6), verts=12, mat=via, name=f"v{lv}_{q}")
    scan_m = L.glow("scan", (0.7, 0.45, 1.0), 0.0)
    scan = L.box(0.25, 40, 0.02, loc=(-20, 0, 6.5), mat=scan_m, name="scan")
    sl = bpy.data.lights.new("scanl", "AREA"); sl.shape = "RECTANGLE"; sl.size = 0.3; sl.size_y = 40; sl.color = (0.7, 0.45, 1.0)
    slo = bpy.data.objects.new("scanl", sl); bpy.context.collection.objects.link(slo)
    L.area("key", (-8, -10, 12), (0, 0, 1), 1600, 8, (0.8, 0.85, 1.0))
    L.area("rim", (10, 8, 4), (0, 0, 1), 600, 6, (1.0, 0.6, 0.35))
    for n in ("key", "rim"):
        bpy.data.objects[n].visible_camera = False
    L.empty("a_fin", loc=(-1.8, -0.6, 0.9)); L.empty("a_gate", loc=(0, -2.4, 1.4)); L.empty("a_wire", loc=(2, 0, 3.6))
    cam = L.camera((-12, -14, 12), (0, 0, 1), lens=28, fstop=4.0, focus=18)
    N = s["frames"]

    def update(f):
        u = f / (N - 1); e = sm(u)
        # 위에서 내려다보다 → 배선 사이로 낮게 파고들어 핀 높이까지
        p = Vector((-10 + 3.5 * e, -14 + 8.0 * e, 12 - 8.8 * e))
        tgt = Vector((-1.0 + 1.5 * e, 0, 1.0 + 0.6 * e))
        L.aim(cam, p, tgt); cam.data.dof.focus_distance = (p - tgt).length
        x = -16 + 32 * ((f % 120) / 120.0)
        scan.location.x = x; slo.location = (x, 0, 6.4)
        scan_m.node_tree.nodes["Emission"].inputs[1].default_value = 25.0
        sl.energy = 4000
    return update
