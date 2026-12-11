"""깊은 바다 바닥: 모래 위를 가로지르는 검은 해저 케이블. 위에서 빛줄기, 바닥엔 일렁이는 물결 빛.
카메라는 낮게 케이블을 따라 미끄러지다 마지막에 살짝 올라가며 멀리 이어진 케이블을 보여 줌."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ocean as O
from film import lib3d as L
from mathutils import Vector

ANCHORS = ["a_cable", "a_far", "a_near"]


def build(s):
    L.reset(1080, 1920)
    M = O.ocean(seed=2)
    xo = lambda y: 1.2 * math.sin(y * 0.035) + 0.6 * math.sin(y * 0.11 + 1)
    pts = O.cable_points(xo, -40, 100, n=90, r=0.14)
    cab = L.curve_tube(pts, radius=0.14, name="cable", mat=M["cable"])
    # 케이블 위 군데군데 붙은 작은 따개비·해초 점
    import random
    rnd = random.Random(4)
    grow = L.principled("growth", (0.35, 0.38, 0.3), rough=0.9)
    for k in range(40):
        i = rnd.randint(5, len(pts) - 6)
        p = Vector(pts[i])
        L.sphere(rnd.uniform(0.02, 0.05), loc=p + Vector((rnd.uniform(-0.1, 0.1), 0, 0.12)), mat=grow, name=f"g{k}", seg=8)
    L.empty("a_cable", loc=(xo(6), 6, O.floor_h(xo(6), 6) + 0.15))
    L.empty("a_far", loc=(xo(70), 70, O.floor_h(xo(70), 70) + 0.15))
    L.empty("a_near", loc=(xo(-2), -2, O.floor_h(xo(-2), -2) + 0.15))
    cam = L.camera((2, -12, 1.6), (0, 10, 0.3), lens=32, fstop=4.0, focus=14)
    N = s["frames"]

    def update(f):
        O.tick(M, f)
        t = f / (N - 1)
        e = t * t * (3 - 2 * t)
        y = -14 + 16 * e
        p = Vector((2.2 - 1.2 * e, y, O.floor_h(1, y) + 1.4 + 2.6 * max(0, (t - 0.55) / 0.45) ** 1.5))
        tgt = Vector((xo(y + 14), y + 14, O.floor_h(0, y + 14) + 0.2))
        L.aim(cam, p, tgt)
        cam.data.dof.focus_distance = (p - Vector(L.bpy.data.objects["a_cable"].location)).length
    return update
