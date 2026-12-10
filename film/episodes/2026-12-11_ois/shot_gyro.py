"""자이로 칩 초접사 (투명 배경 아님, 어두운 바탕): 얕은 심도로 칩 위를 미끄러지고 빛이 칩 위를 쓸고 지나감."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from film import lib3d as L
from mathutils import Vector

ANCHORS = ["a_gyro"]


def build(s):
    L.reset(1080, 1920)
    L.world("studio_small_03", strength=0.4, rot=2.0)
    M = L.cam_materials()
    h = L.empty("h")
    board, g = L.make_mainboard(M, parent=h)
    h.rotation_euler = (0, 0, math.radians(24))
    L.empty("a_gyro", loc=(0, 0, 0.9), parent=h)
    sweep = L.area("sweep", (-30, -20, 25), (0, 0, 0), 9000, 6, (1.0, 0.92, 0.8), size_y=40)
    L.area("rim", (26, 26, 10), (0, 0, 0), 9000, 10, (0.8, 0.9, 1.0))
    L.area("top", (0, 0, 40), (0, 0, 0), 700, 30)
    cam = L.camera((6, -22, 16), (0, 0, 0.6), lens=85, fstop=2.4, focus=27)
    N = s["frames"]

    def update(f):
        t = f / (N - 1)
        e = t * t * (3 - 2 * t)
        p = Vector((lerp(9, -5, e), lerp(-24, -19, e), lerp(17, 12, e)))
        tgt = Vector((lerp(0.6, -0.3, e), 0.0, 0.6))
        L.aim(cam, p, tgt)
        cam.data.dof.focus_distance = (p - Vector((0, 0, 0.8))).length
        sx = lerp(-30, 30, e)
        L.aim(sweep, (sx, -18, 22), (sx * 0.15, 0, 0))
    return update


def lerp(a, b, t):
    return a + (b - a) * t
