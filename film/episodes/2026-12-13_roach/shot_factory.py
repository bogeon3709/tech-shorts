"""자동 조립: 밝은 흰 실험실. 받침대 위 바퀴벌레(가만히), 산업용 로봇 팔(일반 형태, 흰색·회색)이 옆 트레이에서 전자 배낭을
집어 → 들어 올려 → 바퀴벌레 등 위로 옮겨 → 내려 붙임(150) → 팔이 물러남. 카메라 천천히 돌며 다가감. 0~239."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as PT
from film import lib3d as L
from mathutils import Vector
import bpy

ANCHORS = ["a_arm", "a_roach", "a_pack"]


def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def build(s):
    L.reset(1080, 1920)
    PT.setup_look(bloom=False)
    L.world("studio_small_09", strength=0.5, rot=0.3, bg=(0.85, 0.87, 0.9))
    white = L.principled("white", (0.85, 0.86, 0.88), rough=0.3, coat=0.4)
    grey = L.principled("grey", (0.25, 0.26, 0.28), rough=0.35, metal=0.5)
    steel = L.principled("steel", (0.7, 0.71, 0.74), rough=0.2, metal=1.0)
    blue = L.glow("ledb", (0.3, 0.6, 1.0), 4.0)
    table = L.add_bump(L.principled("table", (0.9, 0.9, 0.92), rough=0.18, coat=0.5), "noise", 1, 0.1, 0.01)
    L.box(120, 80, 2, loc=(0, 0, -1), mat=table, name="table")
    L.box(14, 10, 1.2, loc=(0, 0, 0.6), bevel=0.3, mat=grey, name="stage")
    L.box(10, 8, 0.6, loc=(16, -6, 0.3), bevel=0.2, mat=grey, name="tray")
    R = PT.make_roach("roach", pack=False, seed=7)
    R["root"].location = (0, 0, 1.2)
    ar = L.empty("a_roach", loc=(0, 0, 2.2))
    # 배낭 (따로 만들어 집게가 옮김)
    tmp = PT.make_roach("tmp", pack=True, seed=8)
    pk = tmp["pack"]
    pk_world = pk.matrix_world.copy()
    pk.parent = None
    for o in list(bpy.data.objects):
        if o.name.startswith("tmp") and o != pk and not o.name.startswith("tmp_pack") and o.parent is not None and not _is_child(o, pk):
            pass
    # tmp 의 나머지 몸은 숨김
    for o in list(bpy.data.objects):
        if o.name.startswith("tmp") and not _is_child(o, pk) and o != pk:
            o.hide_render = True; o.hide_viewport = True
    pk.location = (16, -6, 0.75); pk.rotation_euler = (0, 0, 0)
    ap = L.empty("a_pack"); ap.parent = pk
    # 로봇 팔
    base = L.empty("armbase", loc=(14, 8, 0))
    L.cyl(3.0, 2.0, loc=(0, 0, 1.0), verts=64, bevel=0.2, mat=grey, parent=base, name="ab")
    L.cyl(3.05, 0.2, loc=(0, 0, 1.8), verts=64, mat=blue, parent=base, name="abled")
    j1 = L.empty("j1", loc=(0, 0, 2.0), parent=base)
    L.cyl(2.2, 2.0, loc=(0, 0, 1.0), verts=64, bevel=0.2, mat=white, parent=j1, name="turret")
    j2 = L.empty("j2", loc=(0, 0, 2.6), parent=j1)
    L.cyl(1.4, 2.4, loc=(0, 0, 0), rot=(math.radians(90), 0, 0), verts=48, bevel=0.15, mat=grey, parent=j2, name="sh")
    L.box(1.8, 1.6, 12, loc=(0, 0, 6), bevel=0.4, mat=white, parent=j2, name="upper")
    j3 = L.empty("j3", loc=(0, 0, 12), parent=j2)
    L.cyl(1.1, 2.0, loc=(0, 0, 0), rot=(math.radians(90), 0, 0), verts=48, bevel=0.12, mat=grey, parent=j3, name="el")
    L.box(1.3, 1.2, 10, loc=(0, 0, 5), bevel=0.3, mat=white, parent=j3, name="fore")
    j4 = L.empty("j4", loc=(0, 0, 10), parent=j3)
    L.cyl(0.7, 1.4, loc=(0, 0, 0.5), verts=32, mat=steel, parent=j4, name="wrist")
    for sx in (-1, 1):
        L.box(0.25, 0.8, 1.4, loc=(sx * 0.9, 0, 1.6), bevel=0.05, mat=steel, parent=j4, name=f"finger{sx}")
    tipe = L.empty("tip", loc=(0, 0, 2.2), parent=j4)
    L.empty("a_arm", loc=(14, 8, 14))
    L.area("key", (-20, -30, 40), (0, 0, 0), 60000, 25, (1.0, 0.98, 0.95))
    L.area("side", (40, -10, 20), (0, 0, 0), 25000, 20, (0.9, 0.95, 1.0))
    for n_ in ("key", "side"):
        bpy.data.objects[n_].visible_camera = False
    cam = L.camera((-30, -36, 22), (6, 0, 4), lens=50, fstop=5.6, focus=45)
    N = s["frames"]
    # 키 자세 (j1 z회전, j2 x, j3 x, j4 x)
    keys = [(0, (2.6, 0.9, 1.6, 0.65)), (40, (2.9, 1.25, 1.35, 0.55)), (60, (2.9, 1.25, 1.35, 0.55)), (100, (3.9, 0.7, 1.6, 0.85)),
            (150, (4.0, 1.12, 1.25, 0.78)), (175, (4.0, 1.12, 1.25, 0.78)), (239, (3.2, 0.5, 1.4, 1.2))]

    def pose(f):
        for (fa, a), (fb, b) in zip(keys, keys[1:]):
            if fa <= f <= fb:
                t = sm((f - fa) / max(1, fb - fa)); return [x + (y - x) * t for x, y in zip(a, b)]
        return keys[-1][1]

    def update(f):
        a = pose(f)
        j1.rotation_euler = (0, 0, a[0]); j2.rotation_euler = (a[1], 0, 0); j3.rotation_euler = (a[2], 0, 0); j4.rotation_euler = (a[3], 0, 0)
        bpy.context.view_layer.update()
        tp = tipe.matrix_world.translation.copy()
        start = Vector((16, -6, 0.75)); dest = Vector((1.2, 0, 2.35))
        if f < 150:
            pk.location = tp + Vector((0, 0, -0.25))
            if f > 140:
                pk.location = pk.location.lerp(dest, sm((f - 140) / 10))
        else:
            pk.location = dest
        pk.rotation_euler = (0, 0, 0)
        PT.gait(R, 0.0, amp=0.0)
        for a_, sy in R["ants"]:
            a_.rotation_euler = (0.1 * math.sin(f * 0.2 + sy), 0, sy * 0.15 * math.sin(f * 0.13))
        u = f / (N - 1); e = sm(u)
        ang = math.radians(-140 + 50 * e)
        r = 40 - 22 * e
        p = Vector((r * math.cos(ang) + 2, r * math.sin(ang) + 1, 20 - 12 * e))
        tgt = Vector((5 - 4.5 * e, 1 - 1 * e, 5 - 3 * e))
        L.aim(cam, p, tgt); cam.data.dof.focus_distance = (p - tgt).length
    return update


def _is_child(o, root):
    while o is not None:
        if o == root:
            return True
        o = o.parent
    return False
