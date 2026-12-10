"""배양 상자 컴퓨터 (일반 모양, 특정 제품 아님): 흰 무광 상자, 앞쪽 유리창 안에 분홍 배양액 칩·관·펌프.
카메라가 상자 앞으로 다가가 창 안쪽 칩을 들여다봄. 0~149 = 다가감, 150~299 = 반대편에서 천천히 물러남 (끝 장면). 투명 배경."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from film import lib3d as L
from mathutils import Vector

ANCHORS = ["a_chip", "a_box", "a_led"]


def build(s):
    L.reset(1080, 1920)
    L.world("photo_studio_loft_hall", strength=0.8, rot=1.0)
    M = L.bio_materials()
    root = L.empty("dev")
    # 몸체 (가로 30 x 깊이 20 x 높이 14 cm) — 아래 몸통 + 위 뚜껑 사이 홈
    body = L.rrect(30, 20, 2.2, 10.5, loc=(0, 0, 5.25), mat=M["shell"], parent=root, name="body", edge=0.9)
    # 앞쪽에 안이 들여다보이는 방 (불리언으로 파냄) + 방 안쪽 벽 (밝은 회색)
    import bpy
    cut = L.box(16.2, 9.0, 6.4, loc=(-3, -6.0, 5.6), name="cutter")
    cut.hide_render = True
    cut.display_type = "WIRE"
    bm_ = body.modifiers.new("cut", "BOOLEAN")
    bm_.object = cut
    bm_.operation = "DIFFERENCE"
    body.modifiers.move(len(body.modifiers) - 1, 0)
    inner = L.principled("inner", (0.55, 0.57, 0.6), rough=0.5)
    L.box(16.2, 0.2, 6.4, loc=(-3, -1.45, 5.6), mat=inner, parent=root, name="backwall")
    L.rrect(29.6, 19.6, 2.1, 0.5, loc=(0, 0, 10.75), mat=M["dark"], parent=root, name="seam", edge=0.1)
    L.rrect(30, 20, 2.2, 3.0, loc=(0, 0, 12.5), mat=M["shell"], parent=root, name="lid", edge=0.9)
    # 앞쪽 창 (몸체 앞면 -Y 에 어두운 틀 + 유리)
    for k, (x, z, w, h) in enumerate(((-3, 9.0, 17, 0.4), (-3, 2.2, 17, 0.4), (-11.3, 5.6, 0.4, 7.2), (5.3, 5.6, 0.4, 7.2))):
        L.box(w, 0.5, h, loc=(x, -9.95, z), mat=M["dark"], parent=root, bevel=0.12, name=f"frame{k}")
    L.box(16.2, 0.2, 6.4, loc=(-3, -10.08, 5.6), mat=M["glass"], parent=root, bevel=0.3, name="window")
    # 창 안: 칩 받침 + 분홍 배양액 우물 + 관 + 펌프
    L.box(15.8, 8.6, 0.4, loc=(-3, -5.8, 2.6), mat=M["metal"], parent=root, bevel=0.1, name="tray")
    L.box(5.0, 5.0, 0.12, loc=(-3, -6.0, 2.86), mat=M["pcb"], parent=root, bevel=0.03, name="chipboard")
    L.lathe([(1.12, 0.0), (1.12, 0.62), (1.18, 0.64), (1.22, 0.62), (1.22, 0.0)], name="well", mat=M["glass"], parent=root, steps=96, loc=(-3, -6.0, 2.92))
    L.cyl(1.11, 0.42, loc=(-3, -6.0, 3.13), mat=M["medium"], parent=root, name="liquid", verts=96)
    pk = L.principled("pinkbed", (1.0, 0.5, 0.58), rough=0.6, emit=(1.0, 0.42, 0.52), estr=1.2)
    L.cyl(1.105, 0.01, loc=(-3, -6.0, 2.93), mat=pk, parent=root, name="pinkbed", verts=96)
    for k, (x, z) in enumerate(((-9, 4.0), (3.5, 4.4))):
        L.cyl(1.0, 2.4, loc=(x, -5.0, z), mat=M["metal"], parent=root, bevel=0.1, name=f"pump{k}")
    for k in range(3):
        pts = [(-3 + 0.6 * (k - 1), -6.0, 3.6), (-3 + 1.5 * (k - 1), -6.5, 6.5), (-8 + k * 3, -4.0, 8.4), (-10 + k * 6.5, -3.0, 5.0)]
        L.curve_tube(pts, radius=0.18, name=f"hose{k}", mat=M["tube"], parent=root)
        L.curve_tube([(x, y - 0.0, z) for x, y, z in pts], radius=0.08, name=f"fluid{k}", mat=pk, parent=root)
    # 상태 LED 줄 (민트) + 옆면 통풍 홈
    L.box(6, 0.15, 0.25, loc=(9, -10.03, 8.6), mat=M["led"], parent=root, name="led")
    for k in range(9):
        L.box(0.25, 0.3, 4.5, loc=(10 + k * 0.6 - 2.6, -10.0, 4.2), mat=M["dark"], parent=root, name=f"vent{k}")
    L.empty("a_chip", loc=(-3, -6.0, 3.4))
    L.empty("a_box", loc=(12, -10, 12))
    L.empty("a_led", loc=(9, -10.1, 8.6))
    L.area("key", (-40, -50, 50), (0, 0, 6), 60000, 30, (1.0, 0.95, 0.9))
    L.area("rim", (45, 30, 25), (0, 0, 6), 40000, 12, (0.7, 0.85, 1.0))
    L.area("in", (-3, -6, 8.6), (-3, -6, 3), 900, 8, (1.0, 0.9, 0.9))
    cam = L.camera((30, -70, 32), (0, 0, 6), lens=50, fstop=5.6, focus=80)
    N = s["frames"]

    def update(f):
        if f < 150:
            e = (f / 149)
            e = e * e * (3 - 2 * e)
            p = Vector((lerp(34, 4, e), lerp(-74, -30, e), lerp(30, 13, e)))
            tgt = Vector((lerp(0, -3, e), lerp(0, -6, e), lerp(6, 3.4, e)))
        else:
            e = (f - 150) / 149
            e = e * e * (3 - 2 * e)
            p = Vector((lerp(-24, -40, e), lerp(-52, -78, e), lerp(18, 34, e)))
            tgt = Vector((lerp(-2, 0, e), lerp(-3, 0, e), lerp(5, 6, e)))
        L.aim(cam, p, tgt)
        cam.data.dof.focus_distance = (p - tgt).length
        cam.data.dof.aperture_fstop = 5.6
    return update


def lerp(a, b, t):
    return a + (b - a) * t
