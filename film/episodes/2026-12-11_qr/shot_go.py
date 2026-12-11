"""바둑판에서 온 아이디어: 나무 판(25줄, 일반 바둑판 모양) 위에 검은 돌·흰 돌이 QR 무늬 순서대로 톡톡 떨어져 놓임.
0~170 돌이 대각선 물결로 떨어짐, 카메라는 낮은 각도에서 위로 올라가 170 이후 거의 위에서 내려다봄 → 돌이 QR코드 모양."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from film import lib3d as L
import qrkit as K
from mathutils import Vector

ANCHORS = ["a_board", "a_stone"]


def stone_mesh(name):
    import bpy, bmesh
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=0.46)
    for v in bm.verts:
        v.co.z *= 0.42
        v.co.z += 0.2
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return me


def build(s):
    L.reset(1080, 1920)
    L.world("brown_photostudio_02", strength=0.7, rot=1.2, bg=(0.03, 0.025, 0.022))
    rnd = random.Random(7)
    wood = L.add_bump(L.principled("wood", (0.6, 0.38, 0.17), rough=0.45, coat=0.4, coat_rough=0.2), "lines", 30, 0.12, 0.02)
    line = L.principled("line", (0.08, 0.06, 0.04), rough=0.7)
    black = L.principled("black", (0.02, 0.02, 0.022), rough=0.22, coat=0.6, coat_rough=0.1)
    white = L.add_bump(L.principled("white", (0.92, 0.91, 0.87), rough=0.25, coat=0.6, coat_rough=0.1, sss=0.1), "noise", 6, 0.05, 0.01)
    table = L.principled("table", (0.05, 0.04, 0.035), rough=0.6)
    L.box(300, 300, 1, loc=(0, 0, -9), mat=table, name="table")
    L.box(28.5, 28.5, 8, loc=(0, 0, -4.02), mat=wood, bevel=0.3, name="board")
    h = (K.N - 1) / 2
    for k in range(K.N):
        x = k - h
        L.box(0.06, K.N - 1, 0.01, loc=(x, 0, 0.0), mat=line, name=f"lx{k}")
        L.box(K.N - 1, 0.06, 0.01, loc=(0, x, 0.0), mat=line, name=f"ly{k}")
    bm, wm = stone_mesh("bst"), stone_mesh("wst")
    bm.materials.append(black)
    wm.materials.append(white)
    stones = []
    for r in range(K.N):
        for c in range(K.N):
            x, y = K.cell_xy(r, c)
            ob = K.obj(f"s{r}_{c}", bm if K.GRID[r][c] else wm, (x, y, 0))
            ob.rotation_euler = (0, 0, rnd.uniform(0, 6.28))
            # 놓이는 순서: 왼쪽 위 → 오른쪽 아래 대각선 물결 + 약간 무작위
            t0 = (r + c) / (2 * (K.N - 1)) * 130 + rnd.uniform(0, 14)
            stones.append((ob, x, y, t0))
    L.empty("a_board", loc=(0, 0, 0.3))
    L.empty("a_stone", loc=K.cell_xy(3, 3) + (0.4,))
    L.area("key", (-25, -30, 45), (0, 0, 0), 22000, 26, (1.0, 0.92, 0.82))
    L.area("rim", (30, 30, 18), (0, 0, 0), 9000, 12, (0.7, 0.82, 1.0))
    cam = L.camera((0, -60, 22), (0, 0, 0), lens=50, fstop=4.0, focus=64)
    N = s["frames"]

    def update(f):
        for ob, x, y, t0 in stones:
            t = (f - t0) / 9.0
            if t <= 0:
                ob.location = (x, y, 30)
                ob.scale = (0.001,) * 3
            elif t < 1:
                ob.location = (x, y, 6 * (1 - t) ** 2)
                ob.scale = (1, 1, 1)
            else:
                b = 0.25 * math.exp(-4 * (t - 1)) * abs(math.sin((t - 1) * 6))
                ob.location = (x, y, b)
                ob.scale = (1, 1, 1)
        e = K.sm(f / 190)
        ang = math.radians(K.lerp(-118, -92, e))
        rad = K.lerp(60, 12, e)
        z = K.lerp(26, 92, e)
        p = Vector((rad * math.cos(ang), rad * math.sin(ang), z))
        tgt = Vector((K.lerp(-4, 0, e), K.lerp(4, 0, e), 0))
        L.aim(cam, p, tgt)
        cam.data.dof.focus_distance = (p - tgt).length
        cam.data.dof.aperture_fstop = K.lerp(2.8, 8, e)
    return update
