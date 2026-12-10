"""카메라 모듈 분해도: 조립 상태로 돌다가(0~45) 부품이 위아래로 벌어져(45~125) 층층이 떠서 천천히 돔 (투명 배경)."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from film import lib3d as L
from mathutils import Vector

ANCHORS = ["a_can", "a_lens", "a_magnet", "a_coil", "a_hall", "a_filter", "a_sensor", "a_board", "a_center"]
SPREAD = {"can": 25.0, "lens": 15.5, "carrier": 11.0, "coils": 5.8, "filter": 2.4, "sensor": -1.2, "board": -4.8}


def build(s):
    L.reset(1080, 1920)
    L.world("studio_small_09", strength=0.5, rot=0.9)
    M = L.cam_materials()
    root = L.empty("root")
    hs = L.make_cam_module(M, parent=root)
    # 표시 점 (각 부품 옆)
    L.empty("a_can", loc=(5.2, 0, 0.0), parent=hs["can"])
    L.empty("a_lens", loc=(2.5, 0, 1.6), parent=hs["lens"])
    L.empty("a_magnet", loc=(4.2, 0, 0), parent=hs["carrier"])
    L.empty("a_coil", loc=(0, -4.6, 0.3), parent=hs["coils"])
    L.empty("a_hall", loc=(3.85, 0, 0.5), parent=hs["coils"])
    L.empty("a_filter", loc=(3.2, 0, 0), parent=hs["filter"])
    L.empty("a_sensor", loc=(2.0, 0, 0.15), parent=hs["sensor"])
    L.empty("a_board", loc=(5.3, 0, 0), parent=hs["board"])
    L.empty("a_center", loc=(0, 0, 3), parent=root)
    L.area("key", (-30, -28, 50), (0, 0, 6), 60000, 22)
    L.area("rim", (34, 30, 18), (0, 0, 6), 45000, 6, (0.82, 0.9, 1.0), size_y=60)
    L.area("rim2", (-34, 30, 6), (0, 0, 6), 22000, 6, (1.0, 0.88, 0.74), size_y=60)
    L.area("top", (0, 0, 70), (0, 0, 0), 12000, 30)
    L.area("fill", (20, -40, -20), (0, 0, 0), 2500, 30)
    cam = L.camera((0, -90, 40), (0, 0, 4), lens=60, fstop=16, focus=95)
    N = s["frames"]

    def update(f):
        d_all = []
        for i, (nm, _) in enumerate(L.CAM_PARTS):
            d = ease((f - 45 - i * 4) / 75.0)
            h = hs[nm]
            h.location = (0, 0, lerp(L.CAM_Z[nm], SPREAD[nm], d))
            h.rotation_euler = (0, 0, math.radians(lerp(0, 14, d) * (1 if i % 2 else -1) * 0.4 + 3 * math.sin(f / 55 + i) * d))
            d_all.append(d)
        o = ease((f - 40) / 90.0)
        root.rotation_euler = (0, 0, math.radians(-30 + 52 * f / (N - 1)))
        tz = lerp(3.5, 8.6, o)
        dist = lerp(48, 74, o)
        el = math.radians(lerp(34, 30, o))
        p = Vector((0, -dist * math.cos(el), dist * math.sin(el) + tz))
        L.aim(cam, p, (0, 0, tz))
        cam.data.dof.focus_distance = dist
    return update


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def lerp(a, b, t):
    return a + (b - a) * t
