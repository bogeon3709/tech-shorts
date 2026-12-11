"""수리 장면: 위(수리선)에서 내려온 줄 끝 갈고리가 바닥을 끌며 오다 케이블을 걸고, 케이블을 U 자로 들어 올림.
0~100 갈고리가 바닥을 긁으며 다가옴 / 100 걸림 / 100~240 위로 끌어 올림 (카메라도 따라 올려다봄)."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ocean as O
import parts as P
from film import lib3d as L
from mathutils import Vector

ANCHORS = ["a_grapnel", "a_cable", "a_up"]


def sm(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def build(s):
    L.reset(1080, 1920)
    M = O.ocean(seed=9, size=(70, 120), mist=(1.0, 46.0))
    pts = O.cable_points(lambda y: 0.0, -45, 75, n=120, r=0.14)
    cab = L.curve_tube(pts, radius=0.14, name="cable", mat=M["cable"])
    g = P.grapnel(M)
    rope_m = L.add_bump(L.principled("rope", (0.75, 0.62, 0.4), rough=0.8), "lines", 40, 0.4, 0.01)
    rope = L.curve_tube([(0, 0, 0), (0, 0, 10), (0, 0, 20), (0, 0, 40)], radius=0.09, name="rope", mat=rope_m)
    for nm in ANCHORS:
        L.empty(nm)
    cam = L.camera((-3, -10, 1.6), (0, 0, 1.0), lens=30, fstop=4.0, focus=10)
    N = s["frames"]
    HOOK = 100

    def update(f):
        O.tick(M, f)
        if f <= HOOK:
            x = -8.0 + 8.0 * (f / HOOK) ** 0.85
            z = O.floor_h(x, 0) + 0.05
        else:
            x = 0.6 * sm((f - HOOK) / 60)
            z = O.floor_h(0, 0) + 0.05 + 11.0 * sm((f - HOOK - 15) / 125)
        g.location = (x, 0, z)
        g.rotation_euler = (0, math.radians(-25 + 25 * sm((f - HOOK) / 40)), f * 0.004)
        eye = Vector((x + 4.4 * math.sin(math.radians(-25 + 25 * sm((f - HOOK) / 40))), 0, z + 4.4 * math.cos(math.radians(-25 + 25 * sm((f - HOOK) / 40)))))
        O.set_points(rope, [tuple(eye), tuple(eye + Vector((2, 0, 8))), tuple(eye + Vector((5, 0, 18))), tuple(eye + Vector((9, 0, 40)))])
        # 케이블: 걸린 뒤 갈고리 높이만큼 U 자로 들림 (넓게 처짐)
        lift = max(0.0, z - (O.floor_h(0, 0) + 0.05))
        if f > HOOK:
            w = 4.0 + 1.6 * lift
            newp = [(px + x * math.exp(-(py / w) ** 2), py, pz + lift * math.exp(-(py / w) ** 2) + 0.25 * math.exp(-(py / w) ** 2)) for px, py, pz in pts]
            O.set_points(cab, newp)
        else:
            O.set_points(cab, pts)
        L.bpy.data.objects["a_grapnel"].location = (x, 0, z + 1.0)
        L.bpy.data.objects["a_cable"].location = (0, 9, O.floor_h(0, 9) + 0.15)
        L.bpy.data.objects["a_up"].location = (x, 0, z + 2.5)
        # 카메라: 낮게 → 걸린 뒤 따라 올라가며 위를 봄
        t = f / (N - 1)
        u = sm((f - HOOK) / 140)
        p = Vector((lerp(-3, -6, t), lerp(-10, -14, u), 1.6 + 3.0 * u))
        tgt = Vector((x * 0.5, 0, lerp(0.8, z * 0.75, u)))
        L.aim(cam, p, tgt)
        cam.data.dof.focus_distance = (p - Vector((x, 0, z + 1))).length
    return update


def lerp(a, b, t):
    return a + (b - a) * t
