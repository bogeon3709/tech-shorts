"""스파이 고양이 공원 (훅·고양이 장): 1960년대 밤 공원. 노란 가로등 불빛 아래 산책길, 길 끝 벤치에 모자 쓴 두 남자(실루엣)가 앉아 있음.
회색·흰색 고양이가 카메라 앞에서 천천히 벤치 쪽으로 걸어감(꼬리 끝이 살짝 흔들림). 뒤쪽 도로로 택시가 전조등을 켜고 지나감.
카메라: 고양이 뒤 낮은 곳에서 따라가다 살짝 올라가 벤치와 고양이를 함께 잡음. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm
from film import lib3d as L
from mathutils import Vector
import bpy

ANCHORS = []


def seated(loc, rot, coat, skin, hat_m, seed=0):
    g = L.empty("man", loc=loc); g.rotation_euler = (0, 0, rot)
    els = [dict(type="ELLIPSOID", co=(0, -0.05, 0.75), r=0.42, size=(0.5, 0.33, 0.75)),
           P._cap((-0.17, -0.02, 0.95), (0.17, -0.02, 0.95), 0.16),
           P._cap((-0.1, 0.0, 0.48), (-0.1, 0.42, 0.48), 0.12), P._cap((0.1, 0.0, 0.48), (0.1, 0.42, 0.48), 0.12),
           P._cap((-0.1, 0.42, 0.48), (-0.1, 0.46, 0.05), 0.09), P._cap((0.1, 0.42, 0.48), (0.1, 0.46, 0.05), 0.09),
           P._cap((-0.24, -0.02, 0.92), (-0.22, 0.25, 0.6), 0.08), P._cap((0.24, -0.02, 0.92), (0.22, 0.25, 0.6), 0.08)]
    b = P.mb(f"man{seed}", els, res=0.02, thr=0.9, mat=coat); b.parent = g
    L.sphere(0.1, loc=(0, -0.02, 1.17), scale=(0.9, 1.0, 1.1), mat=skin, parent=g, name="head", seg=16)
    L.cyl(0.075, 0.1, loc=(0, -0.02, 1.27), mat=hat_m, parent=g, name="crown", verts=20)
    L.cyl(0.15, 0.012, loc=(0, -0.02, 1.225), mat=hat_m, parent=g, name="brim", verts=24)
    return g


def build(s):
    P.reset(s)
    P.look(exposure=0.9, bloom=0.5)
    F = 720
    rnd = random.Random(21)
    sky = P.night_sky((0, 1, 0.2))
    sky.t.nodes["night"].inputs[7].default_value = (2.5, 2.5, 3.0, 1)
    P.sun(direction=(0.3, -0.5, -0.6), energy=0.06, color=(0.6, 0.7, 1.0), angle=2.0)
    grass = L.add_bump(L.principled("grass", (0.05, 0.08, 0.03), rough=0.9), "noise", 30, 0.6, 0.02)
    L.box(200, 200, 0.1, loc=(0, 0, -0.05), mat=grass, name="lawn")
    path_m = L.add_bump(L.principled("path", (0.16, 0.15, 0.14), rough=0.85), "noise", 25, 0.5, 0.005)
    L.box(2.4, 40, 0.02, loc=(0, 10, 0.005), mat=path_m, name="path")
    road = L.add_bump(L.principled("road", (0.04, 0.04, 0.045), rough=0.7), "noise", 10, 0.3, 0.003)
    L.box(200, 9, 0.03, loc=(0, 26, 0.01), mat=road, name="road")
    curb = L.principled("curb", (0.4, 0.4, 0.38), rough=0.8)
    L.box(200, 0.3, 0.15, loc=(0, 21.4, 0.07), mat=curb, name="curb")
    # 가로등
    pole = L.principled("pole", (0.03, 0.03, 0.03), metal=0.6, rough=0.4)
    for (x, y) in ((-2.2, 3), (2.2, 11), (-2.2, 19), (6, 23), (-10, 23)):
        L.cyl(0.05, 3.6, loc=(x, y, 1.8), mat=pole, name="lpole", verts=10)
        L.sphere(0.22, loc=(x, y, 3.75), mat=L.glow("globe", (1.0, 0.8, 0.5), 12), name="globe", seg=16)
        P.point("lamp", (x, y, 3.75), 1600, (1.0, 0.72, 0.42), r=0.2)
    # 나무 (어두운 덩어리)
    trunk = L.principled("bark", (0.06, 0.045, 0.035), rough=0.9)
    leaf = L.add_bump(L.principled("leaves", (0.02, 0.04, 0.015), rough=0.8), "noise", 3, 0.8, 0.1)
    for k in range(22):
        x = rnd.choice((-1, 1)) * rnd.uniform(4, 16); y = rnd.uniform(-4, 22)
        L.cyl(0.18, 4, loc=(x, y, 2), mat=trunk, name="trunk", verts=10)
        for j in range(4):
            L.sphere(rnd.uniform(1.4, 2.2), loc=(x + rnd.uniform(-1, 1), y + rnd.uniform(-1, 1), 4.5 + rnd.uniform(-0.5, 1.2)), mat=leaf, name="crown", seg=12)
    # 벤치 + 두 남자
    wood = L.principled("bench", (0.25, 0.15, 0.08), rough=0.7)
    bench = L.empty("bench", loc=(0.0, 16.2, 0)); bench.rotation_euler = (0, 0, math.pi)
    for k in range(3):
        L.box(1.9, 0.11, 0.04, loc=(0, -0.15 + k * 0.14, 0.45), mat=wood, parent=bench, name="slat")
    for k in range(2):
        L.box(1.9, 0.04, 0.11, loc=(0, 0.2, 0.6 + k * 0.16), mat=wood, parent=bench, name="back")
    for sx in (-0.85, 0.85):
        L.box(0.06, 0.45, 0.45, loc=(sx, 0.02, 0.225), mat=pole, parent=bench, name="leg")
    coat = L.principled("coat", (0.06, 0.06, 0.07), rough=0.85)
    skin = L.principled("skin", (0.35, 0.25, 0.2), rough=0.6)
    hat = L.principled("hat", (0.04, 0.04, 0.045), rough=0.6)
    seated((-0.45, 16.15, 0.0), math.pi, coat, skin, hat, 1)
    seated((0.45, 16.15, 0.0), math.pi + 0.15, coat, skin, hat, 2)
    # 택시
    taxi = L.empty("taxi", loc=(-60, 27.5, 0))
    yel = L.principled("taxi", (0.7, 0.5, 0.05), metal=0.3, rough=0.25, coat=0.6)
    chrome = L.principled("chrome", (0.8, 0.8, 0.8), metal=1.0, rough=0.1)
    L.box(5.2, 1.9, 0.75, loc=(0, 0, 0.6), mat=yel, parent=taxi, name="lower", bevel=0.12)
    L.box(2.6, 1.7, 0.6, loc=(-0.2, 0, 1.25), mat=yel, parent=taxi, name="cabin", bevel=0.15)
    gl = L.principled("tglass", (0.02, 0.02, 0.03), rough=0.05)
    L.box(2.5, 1.72, 0.42, loc=(-0.2, 0, 1.26), mat=gl, parent=taxi, name="windows")
    for sx in (-1.7, 1.7):
        for sy in (-0.85, 0.85):
            L.cyl(0.36, 0.22, loc=(sx, sy, 0.36), rot=(math.pi / 2, 0, 0), mat=L.principled("tyre", (0.02, 0.02, 0.02), rough=0.8), parent=taxi, name="wheel", verts=20)
    for sy in (-0.6, 0.6):
        L.sphere(0.12, loc=(2.6, sy, 0.7), mat=L.glow("head", (1.0, 0.95, 0.85), 40), parent=taxi, name="headlamp", seg=12)
        hl = bpy.data.lights.new("hl", "SPOT"); hl.energy = 1500; hl.spot_size = math.radians(50); hl.color = (1, 0.95, 0.85)
        ho = bpy.data.objects.new("hl", hl); bpy.context.collection.objects.link(ho); ho.parent = taxi; ho.location = (2.7, sy, 0.7); ho.rotation_euler = (0, math.pi / 2 + 0.1, 0)
    L.box(5.3, 2.0, 0.06, loc=(0, 0, 0.55), mat=chrome, parent=taxi, name="trim")
    # 고양이
    C = P.cat(name="spycat", fur_n=16000)
    key = L.area("catkey", (1.5, -3, 1.5), (0, 3, 0.3), 25, 1.0, (1.0, 0.8, 0.55)); key.visible_camera = False
    croot, legs, tail, head, _ = C
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=35, fstop=2.0, focus=1.5)
    cam.data.clip_end = 3000
    P.portrait_lens(cam, s, 0.7)

    def update(f):
        t = f / (F - 1)
        cy = -1.0 + 11.5 * t
        croot.location = (0.15 * math.sin(f * 0.01), cy, 0)
        croot.rotation_euler = (0, 0, 0.05 * math.cos(f * 0.01))
        P.walk(legs, tail, head, croot, f, speed=1.0)
        key.location = (1.5, cy - 2.0, 1.4)
        # 택시: 500~680 에 왼쪽→오른쪽으로 지나감
        u = (f - 480) / 220.0
        taxi.location = (-60 + 120 * u, 27.5, 0)
        taxi.hide_render = not (0 <= u <= 1)
        e = sm(t)
        cp = Vector((0.35 - 0.2 * e, cy - 1.4 - 0.8 * e, 0.22 + 0.55 * e))
        tg = Vector((0.0, cy + 2.5 + 3.0 * e, 0.25 + 0.4 * e))
        L.aim(cam, cp, tg)
        cam.data.dof.focus_distance = (cp - Vector((0, cy, 0.2))).length
        cam.data.dof.aperture_fstop = 2.0 + 2.0 * e
    return lambda f: update(f * 719.0 / max(1, s["frames"] - 1))
