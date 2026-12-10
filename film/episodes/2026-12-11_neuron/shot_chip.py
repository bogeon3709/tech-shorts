"""다전극 칩(MEA): 유리 우물 안 분홍 배양액, 바닥 가운데 금색 전극 격자, 배선이 바깥 접점으로 퍼짐.
카메라는 비스듬한 위에서 가운데 전극으로 내려가며 다가감 (어두운 바탕)."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from film import lib3d as L
from mathutils import Vector

ANCHORS = ["a_grid", "a_left", "a_well", "a_chip"]


def build(s):
    L.reset(1080, 1920)
    L.world("photo_studio_01", strength=0.55, rot=0.6)
    M = L.bio_materials()
    rnd = random.Random(3)
    # 기판 (5 x 5 cm, 두께 0.1) + 바깥 접점
    L.box(5.0, 5.0, 0.1, loc=(0, 0, -0.05), mat=M["pcb"], bevel=0.02, name="board")
    for side in range(4):
        for k in range(15):
            u = -2.1 + k * 0.3
            x, y = [(u, -2.35), (2.35, u), (u, 2.35), (-2.35, u)][side]
            L.box(0.16 if side % 2 == 0 else 0.3, 0.3 if side % 2 == 0 else 0.16, 0.012, loc=(x, y, 0.006), mat=M["gold"], name=f"ct{side}_{k}")
            # 접점 → 가운데로 가는 금색 배선 (꺾인 선)
            tx, ty = x * 0.12, y * 0.12
            pts = [(x, y, 0.004), (x * 0.55, y * 0.55, 0.004), (tx + (x - tx) * 0.12, ty + (y - ty) * 0.12, 0.004)]
            L.curve_tube(pts, radius=0.006, name=f"wire{side}_{k}", mat=M["trace"])
    # 가운데 전극 격자 (8 x 8, 간격 0.06) — 작게
    g = L.empty("grid", loc=(0, 0, 0.0))
    L.make_electrode_grid(M, n=8, pitch=0.06, pad=0.022, parent=g, z=0.0, traces=False)
    # 유리 우물 (지름 2.2, 높이 0.6) + 분홍 배양액
    L.lathe([(1.12, 0.0), (1.12, 0.62), (1.18, 0.64), (1.22, 0.62), (1.22, 0.0)], name="well", mat=M["glass"], steps=128)
    L.cyl(1.11, 0.42, loc=(0, 0, 0.21), mat=M["medium"], name="liquid", verts=128)
    pk = L.principled("pinkbed", (1.0, 0.5, 0.58), rough=0.6, emit=(1.0, 0.42, 0.52), estr=0.35)
    L.cyl(1.105, 0.004, loc=(0, 0, 0.002), mat=pk, name="pinkbed", verts=128)
    # 액체 위 작은 거품·세포 덩어리 (가운데에 뿌연 점)
    cellm = L.principled("clump", (1.0, 0.82, 0.7), rough=0.45, emit=(1.0, 0.8, 0.7), estr=0.4)
    for k in range(60):
        a, r = rnd.uniform(0, math.tau), abs(rnd.gauss(0, 0.12))
        L.sphere(rnd.uniform(0.004, 0.01), loc=(r * math.cos(a), r * math.sin(a), 0.006), mat=cellm, name=f"cl{k}", seg=10)
    L.empty("a_grid", loc=(0, 0, 0.0))
    L.empty("a_left", loc=(-0.15, 0, 0.0))
    L.empty("a_well", loc=(1.17, -0.4, 0.55))
    L.empty("a_chip", loc=(-2.2, -2.2, 0.0))
    L.box(60, 60, 0.2, loc=(0, 0, -0.25), mat=M["dark"], name="table")
    L.area("key", (-6, -8, 9), (0, 0, 0), 900, 5, (1.0, 0.94, 0.86))
    L.area("rim", (7, 7, 1.2), (0, 0, 0.3), 700, 3, (0.7, 0.85, 1.0))
    L.area("top", (-5, 6, 10), (0, 0, 0), 150, 6)
    import bpy
    for nm in ("key", "rim", "top"):
        bpy.data.objects[nm].visible_glossy = False
    cam = L.camera((0, -9, 7), (0, 0, 0), lens=60, fstop=4.0, focus=11)
    N = s["frames"]

    def update(f):
        t = f / (N - 1)
        e = t * t * (3 - 2 * t)
        # 앞 절반: 칩 전체 → 뒤 절반: 전극 격자 초근접 (거의 위에서)
        R = lerp(10.5, 2.6, e ** 0.85)
        el = math.radians(lerp(38, 66, e))
        az = math.radians(lerp(-28, 8, e))
        p = Vector((R * math.cos(el) * math.sin(az), -R * math.cos(el) * math.cos(az), R * math.sin(el)))
        L.aim(cam, p, Vector((0, 0, lerp(0.1, 0.0, e))))
        cam.data.dof.focus_distance = p.length
        cam.data.dof.aperture_fstop = lerp(5.6, 3.2, e)
    return update


def lerp(a, b, t):
    return a + (b - a) * t
