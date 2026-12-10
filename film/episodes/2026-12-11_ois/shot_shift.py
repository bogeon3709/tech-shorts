"""렌즈 이동(OIS) 장면: 덮개 없는 모듈이 손떨림처럼 좌우로 흔들리면, 렌즈 받침은 반대로 움직여
빛줄기가 센서 한가운데에 계속 맺힘. 움직임은 10배 과장 (실제 약 0.1 mm). 투명 배경."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from film import lib3d as L
from mathutils import Vector

ANCHORS = ["a_lens", "a_module", "a_magnet", "a_coil", "a_spot", "a_sensor"]
AMP = 1.3   # 모듈 흔들림 (mm, 과장)


def shake(f):
    if f < 30:
        return 0.0
    u = (f - 30) / 30.0
    env = min(1.0, (f - 30) / 20.0)
    return AMP * env * (0.75 * math.sin(u * 2.4) + 0.25 * math.sin(u * 5.3 + 0.7))


def build(s):
    L.reset(1080, 1920)
    L.world("studio_small_09", strength=0.5, rot=2.2)
    M = L.cam_materials()
    mod = L.empty("module")
    hs = L.make_cam_module(M, parent=mod, skip=("can",))
    lens_grp = L.empty("lens_grp", parent=mod)
    hs["lens"].parent = lens_grp
    hs["carrier"].parent = lens_grp
    L.empty("a_lens", loc=(0, 0, 6.3), parent=lens_grp)
    L.empty("a_magnet", loc=(4.2, 0, 4.3), parent=lens_grp)
    L.empty("a_coil", loc=(3.85, -1.2, 3.0), parent=mod)
    L.empty("a_module", loc=(5.4, 0, 0.3), parent=mod)
    L.empty("a_spot", loc=(0, 0, 1.25))
    L.empty("a_sensor", loc=(0, 0, 1.25), parent=mod)
    L.area("key", (-26, -24, 40), (0, 0, 3), 42000, 18)
    L.area("rim", (30, 24, 14), (0, 0, 3), 32000, 5, (0.82, 0.9, 1.0), size_y=50)
    L.area("rim2", (-30, 24, 6), (0, 0, 3), 15000, 5, (1.0, 0.88, 0.74), size_y=50)
    L.area("fill", (16, -34, -14), (0, 0, 0), 2000, 24)
    cam = L.camera((14, -34, 22), (0, 0, 3.2), lens=60, fstop=11, focus=42)
    N = s["frames"]

    def update(f):
        x = shake(f)
        mod.location = (x, 0, 0)
        mod.rotation_euler = (0, math.radians(-x * 0.8), 0)
        lens_grp.location = (-x * 0.97, 0, 0)  # 반대로 → 세상 기준 렌즈는 거의 제자리
        t = f / (N - 1)
        ang = math.radians(lerp(26, 8, t))
        R = lerp(34, 30, t)
        tgt = Vector((0, 0, 3.6))
        p = Vector((R * math.sin(ang), -R * math.cos(ang), lerp(19, 16, t)))
        L.aim(cam, p, tgt)
        cam.data.dof.focus_distance = (p - Vector((0, 0, 3.5))).length
    return update


def lerp(a, b, t):
    return a + (b - a) * t
