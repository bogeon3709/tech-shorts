"""모서리 네모(위치 표시) 접사: 왼쪽 위 네모의 가운데 줄을 빨간 판독선이 가로지름 (검정·흰색·검정 1:1:3:1:1, 라벨은 Remotion).
0~100 위에서 본 접사 + 선이 위에서 내려와 가운데 줄에 멈춤 / 100~170 멈춤 / 170~240 카메라가 빠지며 비스듬히 기울고, 세 네모에 민트 테두리."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from film import lib3d as L
import qrkit as K
from mathutils import Vector

ANCHORS = ["a_s0", "a_s1", "a_s2", "a_s3", "a_s4", "a_f1", "a_f2", "a_f3"]


def build(s):
    L.reset(1080, 1920)
    L.world("studio_small_09", strength=0.55, rot=0.6, bg=(0.02, 0.022, 0.03))
    M = K.materials()
    desk = L.add_bump(L.principled("desk", (0.035, 0.037, 0.045), rough=0.55), "noise", 4, 0.1, 0.02)
    L.box(400, 400, 1, loc=(0, 0, -1.1), mat=desk, name="desk")
    cells = [(r, c) for r in range(-2, K.N + 2) for c in range(-2, K.N + 2)]
    K.obj("paper", K.tiles_mesh("paper", cells), (0, 0, 0), M["paper"])
    blk = K.shared_block("mod", h=0.28)
    blk.materials.append(M["ink"])
    for r in range(K.N):
        for c in range(K.N):
            if K.GRID[r][c]:
                K.obj(f"m{r}_{c}", blk, K.cell_xy(r, c) + (0,))
    # 가운데 줄(행 3) 구간 표시 점: 열 0 / 1 / 2~4 / 5 / 6
    for nm, c in (("a_s0", 0), ("a_s1", 1), ("a_s2", 3), ("a_s3", 5), ("a_s4", 6)):
        L.empty(nm, loc=K.cell_xy(3, c) + (0.3,))
    for nm, (r, c) in (("a_f1", (3, 3)), ("a_f2", (3, K.N - 4)), ("a_f3", (K.N - 4, 3))):
        L.empty(nm, loc=K.cell_xy(r, c) + (0.3,))
    # 빨간 판독선
    red = L.glow("laser", (1.0, 0.12, 0.08), 25)
    beam = L.box(9.2, 0.06, 0.04, loc=(0, 0, 0.36), mat=red, name="beam")
    halo = L.box(9.2, 0.5, 0.01, loc=(0, 0, 0.33), mat=L.glow("halo", (1.0, 0.2, 0.1), 0.25), name="halo")
    halo.parent = beam
    halo.location = (0, 0, -0.03)
    # 세 네모 민트 테두리 (네 변 막대)
    mint = L.glow("mintline", (0.25, 1.0, 0.78), 0.0)
    frames = []
    for k, (r, c) in enumerate(((3, 3), (3, K.N - 4), (K.N - 4, 3))):
        x, y = K.cell_xy(r, c)
        for j, (dx, dy, w, h) in enumerate(((0, 4.0, 8.3, 0.22), (0, -4.0, 8.3, 0.22), (4.0, 0, 0.22, 8.3), (-4.0, 0, 0.22, 8.3))):
            frames.append(L.box(w, h, 0.12, loc=(x + dx, y + dy, 0.05), mat=mint, name=f"fr{k}{j}"))
    L.area("key", (-30, -40, 60), (0, 0, 0), 30000, 30, (1.0, 0.95, 0.9))
    L.area("rim", (40, 35, 20), (0, 0, 0), 14000, 14, (0.65, 0.8, 1.0))
    fx, fy = K.cell_xy(3, 3)
    cam = L.camera((fx, fy - 4, 30), (fx, fy, 0), lens=50, fstop=4.0, focus=30)
    N = s["frames"]
    em = mint.node_tree.nodes["Emission"].inputs[1]

    def update(f):
        # 선: 0~70 위(행 -1)에서 행 3 으로 내려와 멈춤
        b = K.sm(f / 70)
        y = K.lerp(fy + 5, fy, b)
        beam.location = (fx, y, 0.36)
        beam.scale = (1, 1, 1) if f < 175 else (0.001,) * 3
        em.default_value = 6.0 * K.sm((f - 180) / 25)
        for o in frames:
            o.scale = (1, 1, 1) if f >= 180 else (0.001,) * 3
        e = K.sm((f - 165) / 75)
        # 위에서 본 접사 → 크게 빠지며 비스듬히 (오른쪽 아래에서 본 각도)
        p0 = Vector((fx, fy - 3.5, 26))
        p1 = Vector((22, -46, 46))
        p = p0.lerp(p1, e)
        tgt = Vector((fx, fy, 0)).lerp(Vector((0, 0, 0)), e)
        L.aim(cam, p, tgt, roll=math.radians(18) * e)
        cam.data.dof.focus_distance = (p - tgt).length
    return update
