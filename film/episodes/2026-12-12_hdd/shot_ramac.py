"""1956 vs 지금: 어두운 전시장에 옷장만 한 옛 디스크 장치(지름 61cm 원판 50장이 쌓여 돎, 앞이 유리) 옆에
지금의 3.5인치 하드디스크가 받침대 위에 작게 놓여 있음. 카메라가 큰 장치를 올려다보다 작은 하드로 내려옴. 0~239.
특정 회사 로고·이름 없음."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as PT
from film import lib3d as L
from mathutils import Vector
import bpy

ANCHORS = ["a_big", "a_small"]


def build(s):
    L.reset(1080, 1920)
    L.world("studio_small_09", strength=0.04, rot=0.5, bg=(0.004, 0.004, 0.006))
    floor = L.add_bump(L.principled("floor", (0.03, 0.03, 0.033), rough=0.25, coat=0.4), "noise", 4, 0.1, 0.002)
    L.box(20, 20, 0.1, loc=(0, 0, -0.05), mat=floor, name="floor")
    cab = L.principled("cab", (0.07, 0.08, 0.1), rough=0.4, metal=0.3)
    dark = L.principled("cabd", (0.05, 0.05, 0.06), rough=0.4)
    glass = bpy.data.materials.new("glass"); glass.use_nodes = True
    gp = glass.node_tree.nodes["Principled BSDF"]; gp.inputs["Transmission Weight"].default_value = 1.0; gp.inputs["Roughness"].default_value = 0.02
    big = L.empty("big", loc=(-0.55, 0, 0))
    W, D, H = 1.5, 0.75, 1.75
    L.box(W, D, 0.25, loc=(0, 0, 0.125), bevel=0.01, mat=cab, parent=big, name="plinth")
    L.box(W, D, 0.2, loc=(0, 0, H - 0.1), bevel=0.01, mat=cab, parent=big, name="top")
    for sx in (-1, 1):
        L.box(0.12, D, H - 0.45, loc=(sx * (W / 2 - 0.06), 0, 0.25 + (H - 0.45) / 2), mat=cab, parent=big, name=f"side{sx}")
    L.box(W - 0.24, 0.05, H - 0.45, loc=(0, D / 2 - 0.03, 0.25 + (H - 0.45) / 2), mat=dark, parent=big, name="back")
    L.box(W - 0.24, 0.01, H - 0.45, loc=(0, -D / 2 + 0.01, 0.25 + (H - 0.45) / 2), mat=glass, parent=big, name="glass")
    bpy.data.objects["glass"].visible_shadow = False
    pm = PT.platter_mat("bigplatter")
    stack = L.empty("stack", loc=(-0.12, 0.02, 0.3), parent=big)
    for k in range(50):
        L.cyl(0.305, 0.004, loc=(0, 0, 0.02 + k * 0.024), verts=128, mat=pm, parent=stack, name=f"bp{k}")
    L.cyl(0.05, 1.2, loc=(0, 0, 0.6), verts=48, mat=L.principled("shaft", (0.7, 0.7, 0.72), rough=0.2, metal=1.0), parent=stack, name="shaft")
    # 접근 팔 기둥
    L.box(0.08, 0.08, 1.25, loc=(0.42, -0.1, 0.92), mat=dark, parent=big, name="armcol")
    arm = L.box(0.32, 0.03, 0.012, loc=(0.27, -0.1, 0.9), mat=L.principled("armm", (0.8, 0.8, 0.82), rough=0.25, metal=1.0), parent=big, name="armbig")
    # 작은 지금 하드: 받침대 위
    L.box(0.3, 0.3, 0.75, loc=(0.75, -0.15, 0.375), bevel=0.005, mat=dark, parent=None, name="pedestal")
    M = PT.materials()
    Dd = PT.drive(M)
    Dd["lid"].location = (0, 0, -50)
    for o in (Dd["platter"], Dd["arm"]):
        pass
    hold = L.empty("smallhdd", loc=(0.75, -0.15, 0.76))
    for o in bpy.data.objects:
        if o.parent is None and o.name in ("base", "platter", "arm", "lid"):
            o.parent = hold
    hold.rotation_euler = (0, 0, math.radians(-25))
    L.empty("a_big", loc=(-0.55, -0.4, 1.2)); L.empty("a_small", loc=(0.75, -0.15, 0.78))
    L.area("spot1", (-0.6, -1.8, 2.6), (-0.55, 0, 0.9), 40, 0.6, (0.9, 0.92, 1.0))
    L.area("inner", (-0.3, -1.2, 1.6), (-0.67, 0.02, 1.0), 120, 0.3, (0.85, 0.9, 1.0))
    L.area("inner2", (-0.2, -0.3, 0.4), (-0.67, 0.02, 1.0), 12, 0.3, (1.0, 0.75, 0.5))
    L.area("spot2", (0.9, -0.9, 1.6), (0.75, -0.15, 0.76), 18, 0.25, (1.0, 0.85, 0.65))
    L.area("rimb", (-1.8, 1.2, 1.5), (-0.55, 0, 0.9), 120, 1.0, (0.4, 0.55, 1.0))
    for n in ("inner", "inner2", "spot1", "spot2", "rimb"):
        bpy.data.objects[n].visible_camera = False
        bpy.data.objects[n].visible_transmission = False
        bpy.data.objects[n].visible_glossy = n not in ("inner", "inner2", "spot1")
    cam = L.camera((0.3, -3.2, 0.5), (-0.4, 0, 1.0), lens=28, fstop=4, focus=3)
    N = s["frames"]

    def update(f):
        stack.rotation_euler = (0, 0, f * 0.25)
        Dd["platter"].rotation_euler = (0, 0, -f * 0.6)
        arm.location.z = 0.9 + 0.35 * math.sin(f * 0.035)
        u = f / (N - 1); e = u * u * (3 - 2 * u)
        p = Vector((lerp(-0.2, 0.92, e), lerp(-2.6, -0.62, e), lerp(0.45, 0.98, e)))
        tgt = Vector((lerp(-0.5, 0.75, e), lerp(0, -0.15, e), lerp(1.15, 0.77, e)))
        L.aim(cam, p, tgt); cam.data.dof.focus_distance = (p - tgt).length
        cam.data.lens = lerp(24, 40, e)
    return update


def lerp(a, b, t):
    return a + (b - a) * t
