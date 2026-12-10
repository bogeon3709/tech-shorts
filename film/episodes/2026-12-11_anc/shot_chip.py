"""소음 처리 칩 초접사: 얕은 심도, 빛이 칩 위를 쓸고 지나감 (투명 배경)."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from film import lib3d as L
from mathutils import Vector


def build(s):
    L.reset(1080, 1920)
    L.world("studio_small_03", strength=0.35, rot=2.0)
    M = L.earbud_materials()
    h = L.empty("board_h")
    board, chip = L.part_board(M, h, seed=3)
    h.rotation_euler = (0, 0, math.radians(20))
    sweep = L.area("sweep", (-3, -2, 2.5), (0, 0, 0), 300, 0.8, (1.0, 0.92, 0.8), size_y=4)
    L.area("rim", (3, 3, 1.2), (0, 0, 0), 250, 1.5, (0.8, 0.9, 1.0))
    L.area("top", (0, 0, 4), (0, 0, 0), 120, 3)
    cam = L.camera((0.6, -2.4, 1.6), (-0.08, 0.02, 0.05), lens=85, fstop=2.8, focus=2.9)
    N = s["frames"]

    def update(f):
        t = f / (N - 1)
        p = Vector((L_l(1.0, -0.6, t), L_l(-2.6, -2.1, t), L_l(1.9, 1.35, t)))
        tgt = Vector((-0.08, 0.02, 0.06))
        L.aim(cam, p, tgt)
        cam.data.dof.focus_distance = (p - tgt).length
        sx = L_l(-2.5, 2.5, t)
        L.aim(sweep, (sx, -1.5, 2.2), (sx * 0.3, 0, 0))
    return update


def L_l(a, b, t):
    t = max(0.0, min(1.0, t))
    t = t * t * (3 - 2 * t)
    return a + (b - a) * t
