"""스마트폰 뒷면 (투명 배경). 0~179 = 처음: 폰 전체 → 카메라 섬으로 다가감. 180~359 = 끝: 비스듬히 떠서 천천히 돔."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from film import lib3d as L
from mathutils import Vector

ANCHORS = ["a_cam"]


def build(s):
    L.reset(1080, 1920)
    L.world("studio_small_09", strength=0.6, rot=0.6)
    M = L.cam_materials()
    piv = L.empty("piv")
    ph = L.make_phone(M, parent=piv)
    ph.rotation_euler = (math.radians(90), 0, math.radians(180))
    cam_local = Vector(ph["cam"])
    a = L.empty("a_cam", loc=cam_local, parent=ph)
    L.area("key", (-14, -16, 18), (0, 0, 2), 9000, 10)
    L.area("rim", (16, 10, 6), (0, 0, 0), 7000, 3, (0.8, 0.9, 1.0), size_y=24)
    L.area("rim2", (-16, 10, 2), (0, 0, 0), 4000, 3, (1.0, 0.88, 0.75), size_y=24)
    L.area("strip", (0, -20, 30), (0, 0, 0), 2500, 30, size_y=2)   # 유리에 긴 빛줄 반사
    cam = L.camera((0, -60, 3), (0, 0, 0), lens=70, fstop=4.0, focus=60)
    N = s["frames"]

    def update(f):
        if f < 180:
            t = f / 179.0
            e = t * t * (3 - 2 * t)
            piv.rotation_euler = (math.radians(lerp(-8, 4, e)), math.radians(lerp(-24, -8, e)), math.radians(lerp(-16, 6, e)))
            piv.location = (0, 0, 0)
            bpy_update()
            tgt = a.matrix_world.translation * e + Vector((0, 0, 0)) * (1 - e)
            dist = lerp(58, 17, e)
            p = tgt + Vector((lerp(0, -3, e), -dist, lerp(2, 1.5, e)))
            L.aim(cam, p, tgt)
            cam.data.dof.focus_distance = (p - a.matrix_world.translation).length
        else:
            t = (f - 180) / 179.0
            piv.rotation_euler = (math.radians(-6 + 3 * math.sin(t * 6.28)), math.radians(-28 + 40 * t), math.radians(-10 + 4 * math.sin(t * 3.14)))
            piv.location = (0, 0, 0.4 * math.sin(t * 6.28))
            p = Vector((-2, -52, 4 - 2 * t))
            L.aim(cam, p, (0, 0, 0.5))
            cam.data.dof.focus_distance = 52
    return update


def bpy_update():
    import bpy
    bpy.context.view_layer.update()


def lerp(a, b, t):
    return a + (b - a) * t
