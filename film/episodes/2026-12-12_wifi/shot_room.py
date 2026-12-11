"""카메라 없는 어두운 거실: 선반 위 공유기에서 전파 껍질이 퍼져 나가 벽·소파·사람에 닿음. 사람(마네킹)은 걷다가 손을 흔듦.
카메라는 방 구석에서 천천히 돌며 다가감. 0~299."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import body as B
from film import lib3d as L
from mathutils import Vector

ANCHORS = ["a_router", "a_person", "a_wall", "a_head"]


def build(s):
    L.reset(1080, 1920)
    L.world("studio_small_09", strength=0.08, rot=0.5, bg=(0.004, 0.006, 0.01))
    floor = L.add_bump(L.principled("floor", (0.32, 0.24, 0.18), rough=0.4, coat=0.3, coat_rough=0.2), "lines", 6, 0.15, 0.003)
    wall = L.add_bump(L.principled("wall", (0.55, 0.56, 0.58), rough=0.85), "noise", 30, 0.05, 0.002)
    fabric = L.add_bump(L.principled("fabric", (0.16, 0.2, 0.26), rough=0.9), "noise", 120, 0.3, 0.002)
    wood = L.add_bump(L.principled("wood", (0.36, 0.24, 0.15), rough=0.45), "lines", 20, 0.2, 0.002)
    skin = L.principled("manq", (0.78, 0.8, 0.84), rough=0.45, coat=0.3, coat_rough=0.2)
    rbody = L.principled("rbody", (0.92, 0.93, 0.95), rough=0.3, coat=0.4, coat_rough=0.1)
    led = L.glow("led", (0.35, 0.95, 0.6), 8.0)
    L.box(8, 8, 0.1, loc=(0, 0, -0.05), mat=floor, name="floor")
    L.box(8, 0.12, 3.0, loc=(0, 3.0, 1.5), mat=wall, name="wallB")
    L.box(0.12, 8, 3.0, loc=(-3.0, 0, 1.5), mat=wall, name="wallL")
    L.box(8, 8, 0.1, loc=(0, 0, 3.0), mat=L.principled("ceil", (0.5, 0.5, 0.52), rough=0.9), name="ceiling")
    # 창 (달빛): 왼벽에 밝은 판
    L.box(0.02, 1.4, 1.5, loc=(-2.93, 0.8, 1.6), mat=L.glow("moon", (0.55, 0.7, 1.0), 2.5), name="window")
    # 소파
    so = L.empty("sofa", loc=(0.9, 2.3, 0))
    L.rrect(2.2, 0.9, 0.12, 0.42, loc=(0, 0, 0.21), mat=fabric, parent=so, name="seat", edge=0.06)
    L.rrect(2.2, 0.22, 0.1, 0.5, loc=(0, 0.36, 0.62), mat=fabric, parent=so, name="back", edge=0.06)
    for x in (-1.05, 1.05):
        L.rrect(0.2, 0.9, 0.08, 0.6, loc=(x, 0, 0.3), mat=fabric, parent=so, name=f"arm{x}", edge=0.05)
    # 선반 + 공유기
    L.box(1.0, 0.35, 0.04, loc=(-2.3, 2.6, 1.05), mat=wood, name="shelf")
    rt, tips = B.router(loc=(-2.3, 2.62, 1.07), mat_body=rbody, mat_ant=L.principled("ant", (0.12, 0.12, 0.13), rough=0.4), led=led)
    rt.rotation_euler = (0, 0, math.radians(-30))
    # 화분 (방 느낌)
    pot = L.empty("pot", loc=(-2.4, -1.2, 0))
    L.cyl(0.18, 0.4, loc=(0, 0, 0.2), mat=L.principled("pot", (0.75, 0.72, 0.68), rough=0.6), parent=pot, name="potc")
    leaf = L.principled("leaf", (0.12, 0.3, 0.12), rough=0.5, sss=0.3)
    for i in range(9):
        a = i * 0.7
        L.sphere(0.16, loc=(0.18 * math.cos(a), 0.18 * math.sin(a), 0.6 + 0.1 * (i % 3)), scale=(1, 0.35, 0.6), mat=leaf, parent=pot, name=f"lf{i}", seg=16)
    # 사람 (마네킹)
    P = B.michelle("p1", loc=(0.2, 0.7, 0), rot_z=math.radians(25), height=1.68)
    # 전파 껍질 6개 (공유기에서 차례로 퍼짐)
    waves = []
    for i in range(0):  # 전파 고리는 화면(2D)에서 그림 — 3D 투명 구는 렌더가 몇 배 느려져서 뺌
        m = B.wave_mat(f"wave{i}")
        sh = L.sphere(1.0, loc=(-2.3, 2.62, 1.2), mat=m, name=f"wave{i}", seg=64)
        sh.visible_shadow = False
        sh.visible_diffuse = False
        sh.visible_glossy = False
        waves.append((sh, m))
    L.empty("a_router", loc=(-2.3, 2.62, 1.15))
    L.empty("a_wall", loc=(1.8, 2.94, 2.0))
    L.empty("a_person")
    L.empty("a_head")
    L.area("moonlight", (-2.8, 0.8, 1.6), (0.5, 0.5, 0.8), 140, 1.4, (0.6, 0.72, 1.0))
    L.area("lamp", (2.4, 1.6, 2.2), (0.3, 0.8, 0.6), 35, 0.6, (1.0, 0.72, 0.45))
    L.area("fill", (1.5, -3, 2.5), (0, 1, 1), 8, 3, (0.7, 0.8, 1.0))
    cam = L.camera((3.2, -3.4, 1.7), (0, 1.2, 1.0), lens=28, fstop=4.0, focus=4.5)
    N = s["frames"]

    def update(f):
        # 실내는 빛이 오래 튕겨 느림 → 튕김 횟수를 줄여 속도 확보 (실내 밝기는 조명으로 맞춤)
        c = L.bpy.context.scene.cycles
        c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.transparent_max_bounces = 6, 2, 2, 2, 8
        c.adaptive_threshold = 0.02
        t = f / 30.0
        u = f / (N - 1)
        # 사람: 거실 가운데서 춤 (동작은 캐릭터 고유 애니메이션)
        B.set_time(t + 2.0)
        P["root"].rotation_euler = (0, 0, math.radians(25 + 8 * math.sin(t * 0.7)))
        pr = P["root"].location
        L.bpy.data.objects["a_person"].location = (pr.x, pr.y, 1.0)
        L.bpy.data.objects["a_head"].location = (pr.x, pr.y, 1.68)
        # 전파: 40프레임 간격으로 퍼짐, 반지름 0 → 6m, 커질수록 흐려짐
        for i, (sh, m) in enumerate(waves):
            ph = ((f + i * 40) % 240) / 240.0
            r = 0.05 + 6.0 * ph
            sh.scale = (r, r, r)
            m.node_tree.nodes["fade"].outputs[0].default_value = (1 - ph) ** 1.5 * min(1.0, ph * 12)
        # 카메라: 천천히 돌며 다가감
        a = math.radians(lerp(-38, -12, ease(u)))
        R = lerp(5.0, 3.6, ease(u))
        p = Vector((0.3 + R * math.sin(-a) * 0.8, 1.0 - R * math.cos(a), lerp(1.8, 1.45, ease(u))))
        tgt = Vector((lerp(-0.4, 0.0, ease(u)), 1.4, 1.05))
        L.aim(cam, p, tgt)
        cam.data.dof.focus_distance = (p - Vector((pr.x, pr.y, 1.1))).length
    return update


def lerp(a, b, t):
    return a + (b - a) * t


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)
