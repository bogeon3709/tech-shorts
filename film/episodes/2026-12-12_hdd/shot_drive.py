"""오프닝 겸 전경: 0~70 뚜껑이 들려 화면 밖으로 날아가며 거울 원판이 드러남 → 카메라가 원판 표면을 스치듯 낮게 날아
헤드 쪽으로 감. 팔은 70~ 안쪽↔바깥쪽 탐색. 원판에는 길쭉한 조명 띠가 비침. 0~299."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as PT
from film import lib3d as L
from mathutils import Vector

ANCHORS = ["a_head", "a_platter", "a_edge"]


def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def build(s):
    L.reset(1080, 1920)
    L.world("studio_small_09", strength=0.05, rot=0.8, bg=(0.002, 0.0025, 0.004))
    M = PT.materials()
    D = PT.drive(M)
    a_head = L.empty("a_head"); a_head.parent = D["head"]
    L.empty("a_platter", loc=(0, 0, 0.003)); L.empty("a_edge", loc=(-PT.R_PL * 0.7, PT.R_PL * 0.7, 0))
    # 원판에 비칠 길쭉한 조명 띠 2개 + 따뜻한 역광 + 약한 위 조명
    L.area("strip1", (-0.05, 0.16, 0.13), (0, 0, 0), 0.9, 0.3, (0.8, 0.88, 1.0), size_y=0.012)
    L.area("strip2", (0.12, 0.10, 0.10), (0, 0, 0), 0.5, 0.25, (0.7, 0.8, 1.0), size_y=0.008)
    L.area("warm", (0.16, -0.12, 0.05), (0, 0, 0), 0.6, 0.08, (1.0, 0.62, 0.35))
    L.area("top", (0.0, -0.05, 0.35), (0, 0, 0), 0.35, 0.25, (0.8, 0.85, 1.0))
    cam = L.camera((0.0, -0.2, 0.22), (0, 0, 0), lens=50, fstop=5.6, focus=0.3)
    N = s["frames"]

    def update(f):
        D["platter"].rotation_euler = (0, 0, -f * 0.6)
        # 뚜껑: 살짝 들렸다가 위·뒤로 날아감
        lt = sm(f / 70.0)
        D["lid"].location = (0.012 + 0.05 * lt * lt, -0.004 + 0.16 * lt * lt, 0.0062 + 0.004 * sm(f / 15.0) + 0.16 * lt * lt)
        D["lid"].rotation_euler = (math.radians(-55) * lt, math.radians(10) * lt, 0)
        segs = [(0, 0.04), (80, 0.04), (98, 0.022), (150, 0.022), (166, 0.036), (225, 0.036), (240, 0.028), (300, 0.028)]
        r = segs[-1][1]
        for (f0, r0), (f1, r1) in zip(segs, segs[1:]):
            if f0 <= f <= f1:
                r = r0 + (r1 - r0) * sm((f - f0) / max(1, f1 - f0)); break
        D["arm"].rotation_euler = (0, 0, PT.arm_angle_for_radius(r) + 0.0006 * math.sin(f * 1.7))
        e = sm((f - 40) / (N - 40))
        hw = D["head"].matrix_world.translation
        # 위에서 내려다봄 → 원판 표면 바로 위로 낮게 미끄러져 헤드 앞까지
        p0 = Vector((0.0, -0.17, 0.2))
        p1 = Vector((0.022, 0.03, 0.011))
        c = Vector((0.09, -0.03, 0.12))
        p = p0 * (1 - e) ** 2 + c * 2 * e * (1 - e) + p1 * e * e
        tgt = Vector((0.0, 0.0, -0.004)).lerp(Vector((hw.x, hw.y, 0.0005)), sm((f - 60) / 200))
        L.aim(cam, p, tgt)
        cam.data.lens = 50 + 10 * e
        cam.data.dof.focus_distance = (p - tgt).length
        cam.data.dof.aperture_fstop = 5.6 + 4.0 * e
    return update
