"""첫 장면: 흰 종이 위에 볼록 인쇄된 QR코드. 오른쪽 아래가 비스듬히 찢겨 날아가고(40~110),
남은 코드 위로 초록 판독 빛줄이 훑고 지나감(120~200), 뒤로 천천히 돎. 어두운 책상, 불투명 배경."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from film import lib3d as L
import qrkit as K
from mathutils import Vector, Euler

ANCHORS = ["a_code", "a_tear"]


def torn(r, c, jit):
    return r + c > 32 + jit[r % len(jit)]


def build(s):
    L.reset(1080, 1920)
    L.world("studio_small_09", strength=0.55, rot=0.6, bg=(0.02, 0.022, 0.03))
    M = K.materials()
    rnd = random.Random(4)
    jit = [rnd.choice((-1, 0, 0, 1)) for _ in range(31)]
    desk = L.add_bump(L.principled("desk", (0.035, 0.037, 0.045), rough=0.55), "noise", 4, 0.1, 0.02)
    L.box(400, 400, 1, loc=(0, 0, -1.1), mat=desk, name="desk")
    root = L.empty("card")
    root.rotation_euler = (0, 0, math.radians(-8))
    piece = L.empty("piece", parent=root)
    keep, gone = [], []
    for r in range(-2, K.N + 2):
        for c in range(-2, K.N + 2):
            (gone if torn(r, c, jit) else keep).append((r, c))
    pk = K.tiles_mesh("paper_keep", keep)
    K.obj("paper_keep", pk, (0, 0, 0), M["paper"], root)
    # 찢긴 조각: 가운데를 중심으로 회전하게 piece 를 조각 무게중심에 둠
    cx = sum(K.cell_xy(r, c)[0] for r, c in gone) / len(gone)
    cy = sum(K.cell_xy(r, c)[1] for r, c in gone) / len(gone)
    piece.location = (cx, cy, 0)
    pg = K.tiles_mesh("paper_gone", gone)
    for v in pg.vertices:
        v.co.x -= cx
        v.co.y -= cy
    K.obj("paper_gone", pg, (0, 0, 0), M["paper"], piece)
    blk = K.shared_block("mod", h=0.28)
    blk.materials.append(M["ink"])
    for r in range(K.N):
        for c in range(K.N):
            if not K.GRID[r][c]:
                continue
            x, y = K.cell_xy(r, c)
            if torn(r, c, jit):
                K.obj(f"m{r}_{c}", blk, (x - cx, y - cy, 0), parent=piece)
            else:
                K.obj(f"m{r}_{c}", blk, (x, y, 0), parent=root)
    L.empty("a_code", loc=(-3, 3, 0.3), parent=root)
    L.empty("a_tear", loc=(0, 0, 0.3), parent=piece)
    # 판독 빛줄 (초록)
    beam = L.box(34, 0.14, 0.06, loc=(0, 20, 0.5), mat=L.glow("beam", (0.25, 1.0, 0.6), 30), name="beam")
    haze = L.box(34, 1.6, 0.02, loc=(0, 20, 0.42), mat=L.glow("haze", (0.2, 0.9, 0.55), 0.35), name="haze")
    haze.parent = beam
    haze.location = (0, -1.2, -0.08)
    beam.parent = root
    L.area("key", (-30, -40, 60), (0, 0, 0), 30000, 30, (1.0, 0.95, 0.9))
    L.area("rim", (40, 35, 20), (0, 0, 0), 14000, 14, (0.65, 0.8, 1.0))
    cam = L.camera((8, -52, 58), (0, 0, 0), lens=50, fstop=5.6, focus=110)
    N = s["frames"]

    def update(f):
        # 조각: 40~110 사이 들리며 돌아 오른쪽 아래로 날아감
        t = K.sm((f - 40) / 70)
        lift = math.sin(min(1.0, t * 1.4) * math.pi / 2)
        piece.location = (cx + 26 * t * t, cy - 30 * t * t, 0.2 + 9 * lift - 4 * t * t)
        piece.rotation_euler = (0.9 * t, -1.6 * t, 0.7 * t)
        # 빛줄: 120~200 위→아래
        b = K.sm((f - 120) / 80)
        on = 1.0 if 116 < f < 206 else 0.0
        beam.location = (0, K.lerp(16, -16, b), 0.5)
        beam.scale = (1, 1, 1) if on else (0.001, 0.001, 0.001)
        # 카메라: 0~120 살짝 다가감, 이후 천천히 돌며 위로
        e = K.sm(f / 110)
        g = K.sm((f - 110) / (N - 110))
        ang = math.radians(K.lerp(-96, -84, g))
        rad = K.lerp(K.lerp(84, 72, e), 74, g)
        z = K.lerp(K.lerp(88, 76, e), 84, g)
        p = Vector((rad * math.cos(ang), rad * math.sin(ang), z))
        tgt = Vector((K.lerp(1.5, 0, e), K.lerp(-1.5, 0, e), 0))
        L.aim(cam, p, tgt)
        cam.data.dof.focus_distance = (p - tgt).length
    return update
