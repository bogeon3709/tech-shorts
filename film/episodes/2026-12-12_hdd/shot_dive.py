"""다이브: 하드디스크 전체를 위에서 내려다보다가 헤드 끝(슬라이더)까지 한 번에 파고듦. 마지막엔 슬라이더와 원판 사이 틈이
화면 가득 (원판 반사에 슬라이더가 비침). 0~179."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as PT
from film import lib3d as L
from mathutils import Vector

ANCHORS = ["a_head"]


def build(s):
    L.reset(1080, 1920)
    L.world("studio_small_09", strength=0.05, rot=0.8, bg=(0.002, 0.0025, 0.004))
    M = PT.materials()
    D = PT.drive(M)
    D["lid"].location = (0, 0, -5)
    a_head = L.empty("a_head"); a_head.parent = D["head"]
    D["arm"].rotation_euler = (0, 0, PT.arm_angle_for_radius(0.03))
    L.area("strip1", (-0.05, 0.16, 0.13), (0, 0, 0), 0.9, 0.3, (0.8, 0.88, 1.0), size_y=0.012)
    L.area("strip2", (0.12, 0.10, 0.10), (0, 0, 0), 0.5, 0.25, (0.7, 0.8, 1.0), size_y=0.008)
    L.area("warm", (0.16, -0.12, 0.05), (0, 0, 0), 0.6, 0.08, (1.0, 0.62, 0.35))
    L.area("top", (0.0, -0.05, 0.35), (0, 0, 0), 0.35, 0.25, (0.8, 0.85, 1.0))
    import bpy
    bpy.context.view_layer.update()
    hw = D["head"].matrix_world.translation.copy()
    # 슬라이더 옆에서 아주 가깝게 볼 작은 조명
    L.area("macro", (hw.x - 0.006, hw.y - 0.008, 0.004), (hw.x, hw.y, 0.0003), 0.0007, 0.003, (0.85, 0.9, 1.0))
    cam = L.camera((0, 0, 0.3), (0, 0, 0), lens=40, fstop=8, focus=0.3)
    cam.data.clip_start = 0.00005
    N = s["frames"]
    # 팔 방향(헤드에서 피벗 반대) 기준 옆 방향
    piv = Vector((PT.PIVOT[0], PT.PIVOT[1], 0))
    along = (Vector((hw.x, hw.y, 0)) - piv).normalized()
    side = Vector((-along.y, along.x, 0))

    def update(f):
        D["platter"].rotation_euler = (0, 0, -f * 0.6)
        u = f / (N - 1)
        k = 1 - 0.8 * min(1, u * 1.6)
        bpy.data.objects["strip1"].data.energy = 0.9 * k
        bpy.data.objects["strip2"].data.energy = 0.5 * k
        bpy.data.objects["top"].data.energy = 0.35 * k
        # 지수적으로 다가감 (줌 체감 일정)
        d = 0.32 * (0.0045 / 0.32) ** (u ** 0.9)
        # 처음엔 위에서 수직 → 끝에선 거의 수평 (틈이 보이게)
        el = math.radians(lerp(85, 6, u ** 1.6))
        az = side * math.cos(el) * 0.9 + along * math.cos(el) * 0.45
        dirv = Vector((az.x, az.y, math.sin(el))).normalized()
        tgt = Vector((hw.x, hw.y, lerp(0.0, 0.00028, u)))
        p = tgt + dirv * d
        L.aim(cam, p, tgt, roll=math.radians(lerp(0, -20, u)))
        cam.data.lens = lerp(40, 60, u)
        cam.data.dof.focus_distance = d
        cam.data.dof.aperture_fstop = lerp(8, 11, u)
    return update


def lerp(a, b, t):
    return a + (b - a) * t
