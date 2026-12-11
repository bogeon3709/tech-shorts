"""복구 장면: 비스듬히 놓인 QR코드. 0~55 오른쪽 가운데 둥근 부분의 칸들이 튀어 날아가 빈자리(종이만) /
70~185 빈자리에 민트색 칸이 하나씩 날아와 다시 채워짐(계산으로 되살림) / 195~270 가운데에 둥근 그림 딱지가 내려앉음."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from film import lib3d as L
import qrkit as K
from mathutils import Vector

ANCHORS = ["a_hole", "a_logo", "a_code"]
HC = (11.5, 18.5)  # 상처 가운데 (행, 열)


def build(s):
    L.reset(1080, 1920)
    L.world("studio_small_09", strength=0.55, rot=0.6, bg=(0.02, 0.022, 0.03))
    M = K.materials()
    rnd = random.Random(9)
    desk = L.add_bump(L.principled("desk", (0.035, 0.037, 0.045), rough=0.55), "noise", 4, 0.1, 0.02)
    L.box(400, 400, 1, loc=(0, 0, -1.1), mat=desk, name="desk")
    cells = [(r, c) for r in range(-2, K.N + 2) for c in range(-2, K.N + 2)]
    K.obj("paper", K.tiles_mesh("paper", cells), (0, 0, 0), M["paper"])
    blk = K.shared_block("mod", h=0.28)
    blk.materials.append(M["ink"])
    mint = L.principled("mintmod", (0.02, 0.75, 0.5), rough=0.3, emit=(0.05, 1.0, 0.6), estr=0.5)
    mblk = K.shared_block("modm", h=0.28)
    mblk.materials.append(mint)
    lost = []
    for r in range(K.N):
        for c in range(K.N):
            if not K.GRID[r][c]:
                continue
            p = K.cell_xy(r, c) + (0,)
            d = math.hypot(r - HC[0], c - HC[1]) + rnd.uniform(-0.6, 0.6)
            if d < 4.6 and not K.is_finder(r, c):
                a = K.obj(f"x{r}_{c}", blk, p)  # 날아가는 원래 칸
                b = K.obj(f"n{r}_{c}", mblk, p)  # 되살아나는 칸
                dirv = Vector((c - HC[1] + rnd.uniform(-1, 1), HC[0] - r + rnd.uniform(-1, 1), 0)).normalized()
                lost.append((a, b, Vector(p), dirv, rnd.uniform(0, 12), rnd.uniform(-3, 3)))
            else:
                K.obj(f"m{r}_{c}", blk, p)
    order = sorted(range(len(lost)), key=lambda i: rnd.random())
    back_t = {i: 70 + 100 * k / max(1, len(lost) - 1) for k, i in enumerate(order)}
    # 가운데 그림 딱지: 둥근 주황 판 + 흰 별(오리지널 그림)
    logo = L.empty("logo")
    L.rrect(7.4, 7.4, 1.7, 0.5, loc=(0, 0, 0.25), mat=L.principled("lw", (0.97, 0.97, 0.95), rough=0.4), parent=logo, name="lbase", edge=0.15)
    L.rrect(6.4, 6.4, 1.4, 0.3, loc=(0, 0, 0.6), mat=L.principled("lo", (1.0, 0.45, 0.12), rough=0.35, coat=0.5), parent=logo, name="ltop", edge=0.1)
    import bpy, bmesh
    me = bpy.data.meshes.new("star")
    bm = bmesh.new()
    pts = []
    for k in range(10):
        a = math.pi / 2 + k * math.pi / 5
        rr = 2.3 if k % 2 == 0 else 0.95
        pts.append(bm.verts.new((rr * math.cos(a), rr * math.sin(a), 0)))
    f_ = bm.faces.new(pts)
    bmesh.ops.extrude_face_region(bm, geom=[f_])
    for v in bm.verts:
        if abs(v.co.z) < 1e-6 and v not in pts:
            pass
    top = [v for v in bm.verts if v not in pts]
    for v in top:
        v.co.z = 0.3
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    st = K.obj("star", me, (0, 0, 0.75), L.principled("sw", (1, 1, 1), rough=0.3), logo)
    L.empty("a_hole", loc=K.cell_xy(*HC) + (0.3,))
    L.empty("a_logo", loc=(0, 0, 1.2))
    L.empty("a_code", loc=(-8, 8, 0.3))
    L.area("key", (-30, -40, 60), (0, 0, 0), 30000, 30, (1.0, 0.95, 0.9))
    L.area("rim", (40, 35, 20), (0, 0, 0), 14000, 14, (0.65, 0.8, 1.0))
    cam = L.camera((-10, -60, 70), (0, 0, 0), lens=50, fstop=5.6, focus=90)
    N = s["frames"]

    def update(f):
        for i, (a, b, p, dirv, dl, spin) in enumerate(lost):
            t = K.sm((f - 18 - dl) / 34)
            if t <= 0:
                a.location = p
                a.rotation_euler = (0, 0, 0)
                a.scale = (1, 1, 1)
            else:
                a.location = p + dirv * 14 * t + Vector((0, 0, 16 * math.sin(t * math.pi * 0.6)))
                a.rotation_euler = (spin * t, spin * 0.7 * t, spin * 0.4 * t)
                sc = max(0.001, 1 - K.sm((t - 0.7) / 0.3))
                a.scale = (sc, sc, sc)
            u = K.sm((f - back_t[i]) / 14)
            if u <= 0:
                b.scale = (0.001,) * 3
            else:
                b.scale = (1, 1, 1)
                b.location = p + Vector((0, 0, 9 * (1 - u) ** 2))
                b.rotation_euler = (0, 0, 1.6 * (1 - u))
        g = K.sm((f - 195) / 30)
        logo.location = (0, 0, 14 * (1 - g) ** 2 + (0 if g > 0 else 100))
        logo.scale = (1, 1, 1) if f >= 195 else (0.001,) * 3
        e = K.sm(f / (N - 1))
        ang = math.radians(K.lerp(-104, -86, e))
        rad = K.lerp(52, 46, e)
        z = K.lerp(64, 58, e)
        pc = Vector((rad * math.cos(ang), rad * math.sin(ang), z))
        L.aim(cam, pc, (0, 0.5, 0))
        cam.data.dof.focus_distance = (pc - Vector((0, 0.5, 0))).length
    return update
