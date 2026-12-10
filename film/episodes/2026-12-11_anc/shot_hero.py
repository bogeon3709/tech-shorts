"""주인공 이어폰: 천천히 돌며 떠 있음 (투명 배경). 0~180 = 처음, 180~360 = 끝."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from film import lib3d as L


def build(s):
    L.reset(1080, 1920)
    L.world("studio_small_09", strength=0.45, rot=1.2)
    M = L.earbud_materials()
    pivot = L.empty("pivot", loc=(0, 0, 0.55))
    bud = L.make_earbud(M, parent=pivot)
    bud.location = (0.15, 0, 0.55)
    L.area("key", (-5, -4, 6), (0, 0, 0.5), 900, 4)
    L.area("rim", (5, 6, 2), (0, 0, 0.5), 1400, 2, (0.85, 0.92, 1.0), size_y=6)
    L.area("rim2", (-6, 5, 1), (0, 0, 0.5), 700, 2, (1.0, 0.9, 0.8), size_y=6)
    L.area("fill", (4, -7, -3), (0, 0, 0), 40, 6)
    cam = L.camera((0, -14, 1.4), (0, 0, 0.1), lens=78, fstop=5.6, focus=14)
    N = s["frames"]

    def update(f):
        t = f / (N - 1)
        pivot.rotation_euler = (math.radians(10 + 3 * math.sin(t * 6.28)), math.radians(-12), math.radians(120 + 95 * t))
        pivot.location.z = 0.55 + 0.08 * math.sin(t * 6.28 * 1.5)
        L.aim(cam, (0.4 * math.sin(t * 3.14), -14 + 0.8 * t, 1.4 - 0.3 * t), (0, 0, 0.1))
    return update
