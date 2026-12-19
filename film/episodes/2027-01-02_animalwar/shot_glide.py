"""비둘기 미사일 비행 (비둘기 미사일 장): 흐린 낮 바다 위, 올리브색 날개 달린 유도 폭탄이 미끄러지듯 날아감. 코끝엔 유리 렌즈 세 개
(속에 비둘기 조종석). 저 멀리 회색 군함이 보이고, 폭탄이 군함 쪽으로 방향을 틀며 점점 다가감. 카메라: 폭탄 뒤쪽 옆에서 따라붙음. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm
from film import lib3d as L
from mathutils import Vector
import bpy

ANCHORS = []


def ship(loc, mat_hull, mat_dark):
    g = L.empty("ship", loc=loc)
    h = L.lathe([(0.0, -60), (5.5, -52), (7.5, -30), (7.5, 35), (5.0, 55), (0.0, 66)], name="hull", mat=mat_hull, parent=g, steps=24)
    h.rotation_euler = (-math.pi / 2, 0, 0); h.scale = (1.0, 0.5, 1.0); h.location = (0, 0, 0.5)
    L.box(13, 100, 1.0, loc=(0, 0, 2.2), mat=mat_hull, parent=g, name="deck")
    L.box(9, 22, 7, loc=(0, -2, 6), mat=mat_hull, parent=g, name="super")
    L.box(6, 10, 5, loc=(0, 2, 11.5), mat=mat_hull, parent=g, name="bridge")
    L.cyl(1.6, 9, loc=(0, -10, 11), mat=mat_dark, parent=g, name="funnel", verts=16)
    L.cyl(0.25, 14, loc=(0, 4, 20), mat=mat_dark, parent=g, name="mast", verts=8)
    for y in (30, 42, -32):
        t = L.cyl(3.0, 2.2, loc=(0, y, 3.6), mat=mat_hull, parent=g, name="turret", verts=20)
        for sx in (-0.6, 0.6):
            L.cyl(0.3, 9, loc=(sx, y + (4.5 if y > 0 else -4.5), 4.0), rot=(math.pi / 2, 0, 0), mat=mat_dark, parent=g, name="gun", verts=8)
    return g


def build(s):
    P.reset(s)
    P.look(exposure=0.0, bloom=0.3)
    F = 720
    w, _ = P.day_sky(elev=18, rot=160, strength=0.07, haze=3.0)
    sdir = Vector((0.3, 0.8, -0.32)).normalized()
    P.sun(direction=sdir, energy=3.8, angle=2.0, color=(1.0, 0.93, 0.82))
    sea, wvc = P.ocean(size=60000, loc=(0, 0, 0), sub=700)
    sea.modifiers["wv"].strength = 2.4
    sb = sea.data.materials[0].node_tree.nodes["Principled BSDF"]
    sb.inputs["Base Color"].default_value = (0.02, 0.05, 0.065, 1)
    # 유도 폭탄 (펠리컨 비슷한 활공 폭탄)
    olive = L.add_bump(L.principled("olive", (0.14, 0.16, 0.08), metal=0.25, rough=0.5), "noise", 4, 0.3, 0.004)
    metal = L.principled("metal", (0.5, 0.5, 0.48), metal=1.0, rough=0.3)
    glass = L.principled("glass", (0.9, 0.95, 1.0), rough=0.02); glass.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 1.0
    b = L.empty("bomb")
    body = L.lathe([(0.0, -2.2), (0.18, -2.1), (0.42, -1.4), (0.5, -0.6), (0.5, 1.2), (0.42, 1.8), (0.25, 2.2), (0.0, 2.35)], name="body", mat=olive, parent=b, steps=48)
    body.rotation_euler = (-math.pi / 2, 0, 0)
    for k in range(3):
        a = math.radians(90 + 120 * k)
        L.sphere(0.07, loc=(0.24 * math.cos(a), 2.12, 0.24 * math.sin(a)), scale=(1, 0.5, 1), mat=glass, parent=b, name="lens", seg=16)
    wing = L.box(5.6, 0.85, 0.07, loc=(0, 0.1, 0.0), mat=olive, parent=b, name="wing", bevel=0.03)
    L.box(1.6, 0.5, 0.05, loc=(0, -1.95, 0.0), mat=olive, parent=b, name="hstab", bevel=0.02)
    for sx in (-0.8, 0.8):
        L.box(0.05, 0.5, 0.6, loc=(sx, -1.95, 0.25), mat=olive, parent=b, name="fin", bevel=0.02)
    L.cyl(0.52, 0.05, loc=(0, 0.6, 0), rot=(math.pi / 2, 0, 0), mat=metal, parent=b, name="band", verts=48)
    # 흰 별 표식 (원)
    for sx in (-2.1, 2.1):
        L.cyl(0.25, 0.01, loc=(sx, 0.1, 0.04), mat=L.principled("star", (0.85, 0.85, 0.82), rough=0.5), parent=b, name="mark", verts=24)
    sh = ship((300, 2600, 0), L.add_bump(L.principled("navy", (0.22, 0.24, 0.26), rough=0.6), "noise", 2, 0.4, 0.02), L.principled("dark", (0.05, 0.05, 0.06), rough=0.5))
    sh.rotation_euler = (0, 0, 0.9)
    wake = P.emit_alpha("wake", (0.9, 0.93, 0.95), 0.0)
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=40, fstop=8, focus=12)
    cam.data.clip_end = 80000
    P.portrait_lens(cam, s, 0.7)

    def update(f):
        t = f / (F - 1)
        wvc.location = (f * 0.4, f * 0.25, 0)
        # 폭탄 경로: 높은 곳에서 군함 쪽으로 미끄러져 내려감 (속도 일정)
        start = Vector((-150, -400, 420)); goal = Vector((300, 2600, 8))
        u = 0.75 * t
        pos = start.lerp(goal, u) + Vector((60 * math.sin(t * 3.0) * (1 - t), 0, 0))
        d = (goal - pos).normalized()
        b.location = pos
        yaw = math.atan2(-d.x, d.y); pitch = math.asin(max(-1, min(1, d.z)))
        roll = 0.25 * math.cos(t * 3.0) * (1 - t)
        b.rotation_euler = (pitch, roll, yaw)
        # 카메라: 뒤·옆·약간 위에서 따라감, 끝으로 갈수록 뒤로 돌아 군함이 보이게
        side = Vector((math.cos(yaw), math.sin(yaw), 0))
        back = -d
        off = side * (7.0 - 5.0 * sm(t)) + back * (6.0 + 6.0 * sm(t)) + Vector((0, 0, 1.6 + 1.0 * t))
        cp = pos + off + Vector((0.3 * math.sin(f * 0.05), 0, 0.2 * math.sin(f * 0.037)))
        tgt = pos.lerp(goal, 0.0 + 0.0 * t) + d * (3 + 20 * sm(t))
        L.aim(cam, cp, tgt)
        cam.data.dof.focus_distance = (cp - pos).length
    return lambda f: update(f * 719.0 / max(1, s["frames"] - 1))
