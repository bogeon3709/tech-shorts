"""박쥐 폭탄 (박쥐 폭탄 장): 달빛 밤, 나무 집이 빽빽한 마을(시험용 모형 마을) 위로 낙하산 달린 금속 통이 내려옴. 120 에 통이 두 쪽으로
갈라지며 층층이 쌓인 칸에서 박쥐 수백 마리가 사방으로 흩어져 지붕 밑으로 숨어듦. 200 부터 처마 밑에서 작은 불이 하나둘 → 수십 곳으로 번지며
마을이 주황빛으로 물듦. 카메라: 통을 따라 내려오다 마을 위를 천천히 돔. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm
from film import lib3d as L
from mathutils import Vector
import bpy
import numpy as np

ANCHORS = []
OPEN = 120


def build(s):
    P.reset(s)
    P.look(exposure=0.9, bloom=0.6)
    F = 720
    rnd = random.Random(12)
    sky = P.night_sky((0, 1, 0.3))
    sky.t.nodes["stars"].inputs[1].default_value = 2.0
    P.sun(direction=(0.4, 0.6, -0.5), energy=1.1, color=(0.55, 0.65, 1.0), angle=1.0)
    ground = L.add_bump(L.principled("dirt", (0.12, 0.1, 0.08), rough=0.95), "noise", 1.5, 0.4, 0.05)
    L.box(2000, 2000, 0.1, loc=(0, 0, -0.05), mat=ground, name="ground")
    wood = L.add_bump(L.principled("wood", (0.33, 0.24, 0.15), rough=0.8), "noise", 8, 0.5, 0.01)
    roof = L.add_bump(L.principled("roof", (0.07, 0.07, 0.08), rough=0.6), "noise", 30, 0.6, 0.01)
    paper = L.principled("shoji", (0.8, 0.75, 0.6), rough=0.9)
    houses = []
    for gx in range(-6, 7):
        for gy in range(-6, 7):
            if rnd.random() < 0.15:
                continue
            x = gx * 14 + rnd.uniform(-2, 2); y = gy * 14 + rnd.uniform(-2, 2)
            if abs(gy) == 0:
                continue   # 가운데 길
            wd, dp, ht = rnd.uniform(7, 10), rnd.uniform(6, 9), rnd.uniform(3, 4.5)
            g = L.empty("house", loc=(x, y, 0)); g.rotation_euler = (0, 0, rnd.choice((0, math.pi / 2)) + rnd.uniform(-0.05, 0.05))
            L.box(wd, dp, ht, loc=(0, 0, ht / 2), mat=wood, parent=g, name="walls")
            L.box(wd * 0.5, 0.05, ht * 0.4, loc=(0, -dp / 2 - 0.03, ht * 0.45), mat=paper, parent=g, name="shoji")
            # 박공 지붕 (삼각기둥) + 처마
            me = bpy.data.meshes.new("roof")
            hw, hd, rh = wd / 2 + 0.8, dp / 2 + 0.8, 2.2
            v = [(-hw, -hd, ht), (hw, -hd, ht), (hw, hd, ht), (-hw, hd, ht), (-hw, 0, ht + rh), (hw, 0, ht + rh)]
            me.from_pydata(v, [], [(0, 1, 5, 4), (3, 4, 5, 2), (0, 4, 3), (1, 2, 5)]); me.update()
            ro = bpy.data.objects.new("roof", me); bpy.context.collection.objects.link(ro); ro.parent = g
            sol = ro.modifiers.new("so", "SOLIDIFY"); sol.thickness = 0.2
            me.materials.append(roof)
            houses.append((g, Vector((x, y, ht)), wd, dp))
    # 불: 처마 밑 불꽃(발광 원뿔) + 빛, 시작 시각 제각각
    fires = []
    order = sorted(houses, key=lambda h: h[1].length + rnd.uniform(0, 40))
    for k, (g, top, wd, dp) in enumerate(order[:70]):
        t0 = 200 + k * 6 + rnd.uniform(0, 30)
        fm = P.fireball_mat(f"fl{k}", 0.0)
        cr = [n_ for n_ in fm.t.nodes if n_.type == "VALTORGB"][0].color_ramp
        cols = [(1.0, 0.75, 0.35, 1), (0.9, 0.12, 0.0, 1), (1.0, 0.38, 0.06, 1)]
        for el_, c_ in zip(cr.elements, cols):
            el_.color = c_
        side = rnd.choice((-1, 1))
        fl = L.sphere(1.0, loc=top + Vector((side * (wd / 2 + 0.3), rnd.uniform(-2, 2), -0.6)), mat=fm.m, name="flame", seg=16)
        fl.scale = (0.001,) * 3; fl.visible_shadow = False
        lt = P.point(f"fire{k}", top + Vector((0, 0, 1.5)), 0, (1.0, 0.45, 0.12), r=1.0)
        fires.append((fl, fm, lt, t0, rnd.uniform(0.8, 1.4)))
    # 폭탄 통 + 낙하산
    steel = L.add_bump(L.principled("can", (0.3, 0.32, 0.3), metal=0.9, rough=0.35), "noise", 10, 0.3, 0.003)
    can = L.empty("can")
    halves = []
    for sx in (-1, 1):
        h = L.empty("half", loc=(0, 0, 0)); h.parent = can
        o = L.lathe([(0.0, -1.2), (0.45, -1.1), (0.55, -0.8), (0.55, 1.0), (0.4, 1.3), (0.0, 1.35)], name="shell", mat=steel, parent=h, steps=32)
        o.scale = (0.5, 1, 1); o.location = (sx * 0.27, 0, 0)
        halves.append((h, sx))
    trays = L.empty("trays"); trays.parent = can
    for k in range(8):
        L.box(0.7, 0.7, 0.02, loc=(0, 0, -0.9 + k * 0.26), mat=L.principled("tray", (0.6, 0.6, 0.6), rough=0.7), parent=trays, name="tray")
    chute_m = L.principled("chute", (0.85, 0.82, 0.75), rough=0.8)
    chute = L.sphere(1.0, loc=(0, 0, 9), scale=(4.0, 4.0, 2.0), mat=chute_m, parent=can, name="chute", seg=24)
    for k in range(8):
        a = k * math.pi / 4
        L.curve_tube([(0, 0, 1.3), (math.cos(a) * 3.8, math.sin(a) * 3.8, 8.5)], radius=0.02, mat=chute_m, name="line", parent=can)
    # 박쥐
    BM = P.bat_mats()
    protos = []
    for k in range(6):
        o = P.bat_proto(BM, k / 6.0, f"batq{k}"); o.hide_render = True; o.hide_viewport = True; protos.append(o.data)
    bats = []
    for k in range(700):
        o = bpy.data.objects.new("bat", protos[0]); bpy.context.collection.objects.link(o)
        o.scale = (2.5,) * 3; o.visible_shadow = False
        tgt = rnd.choice(houses)[1] + Vector((rnd.uniform(-3, 3), rnd.uniform(-3, 3), -0.5))
        bats.append((o, rnd.uniform(0.6, 1.6), tgt, Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.2, 0.6))), rnd.randrange(6)))
    smk = P.smoke_volume("bsmoke", color=(0.12, 0.11, 0.1), density=0.006, scale=2.2, glow=(1.0, 0.4, 0.1), aniso=0.2)
    smk.m.cycles.volume_step_rate = 20.0
    pall = L.sphere(1.0, loc=(0, 0, 35), mat=smk.m, name="pall", seg=16); pall.scale = (110, 110, 30)
    canrim = L.area("canrim", (0, 0, 0), (0, 0, 0), 900, 3.0, (0.6, 0.75, 1.0)); canrim.visible_camera = False
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=28, fstop=8, focus=60)
    cam.data.clip_end = 20000
    P.portrait_lens(cam, s, 0.7)

    def update(f):
        t = f / (F - 1)
        fi = int(f)
        # 통 낙하: 220m → 통이 열리는 높이 90m 에서 정지(낙하산은 계속)
        zc = 220 - 130 * sm(f / OPEN) if f < OPEN else 90 - 0.08 * (f - OPEN)
        can.location = (0, 0, zc)
        canrim.location = (-6, 8, zc + 6); canrim.rotation_euler = (Vector((0, 0, zc)) - Vector((-6, 8, zc + 6))).to_track_quat('-Z', 'Y').to_euler()
        can.rotation_euler = (0.05 * math.sin(f * 0.05), 0.05 * math.cos(f * 0.04), f * 0.003)
        op = sm((f - OPEN) / 25)
        for h, sx in halves:
            h.location = (sx * 1.4 * op, 0, -2.0 * op * op)
            h.rotation_euler = (0, sx * 0.9 * op, 0)
        trays.hide_render = False
        for o, sp, tgt, dv, ph in bats:
            d = f - OPEN
            if d < 0:
                o.hide_render = True; continue
            u = min(1.0, d / (140 * sp))
            start = Vector((0, 0, zc)) + dv * 4
            mid = Vector((0, 0, zc)) + dv * 60 + Vector((0, 0, -10))
            p = (1 - u) ** 2 * start + 2 * (1 - u) * u * mid + u * u * tgt
            q = (1 - min(1, u + 0.01)) ** 2 * start + 2 * (1 - min(1, u + 0.01)) * min(1, u + 0.01) * mid + min(1, u + 0.01) ** 2 * tgt
            o.hide_render = u >= 1.0
            o.location = p
            dd = (q - p)
            if dd.length > 1e-6:
                o.rotation_euler = dd.normalized().to_track_quat("Y", "Z").to_euler()
            o.data = protos[(fi + ph) % 6]
        for fl, fm, lt, t0, k in fires:
            d = f - t0
            if d < 0:
                fl.scale = (0.001,) * 3; lt.data.energy = 0; continue
            g = sm(d / 120) * k
            flick = 1 + 0.2 * math.sin(f * 0.9 + t0) + 0.1 * math.sin(f * 2.3 + t0)
            fl.scale = (0.7 * g + 0.5 * g * g, 0.7 * g + 0.5 * g * g, (2.0 + 2.5 * g) * g * flick)
            fm.t.nodes["em"].inputs["Strength"].default_value = 2.5 * flick
            fm.t.nodes["nz"].inputs["W"].default_value = f * 0.05
            lt.data.energy = 1800 * g * flick
        fire_amt = sm((f - 260) / 400)
        pall.hide_render = True   # 연기 덩어리는 하얗게 떠 보여서 뺌
        smk.t.nodes["dens"].inputs[1].default_value = 0.006 * fire_amt
        smk.t.nodes["gl"].inputs[1].default_value = 0.35 * fire_amt
        smk.t.nodes["mp"].inputs["Location"].default_value = (f * 0.002, 0, -f * 0.004)
        # 카메라: 통 옆에서 함께 내려오다(0~200) → 마을 위를 비스듬히 돎
        a = math.radians(-40 + 70 * t)
        e = sm((f - 150) / 300)
        p_near = Vector((4.5, -7.5, zc + 1.2)); t_near = Vector((0, 0, zc - 1.0))
        p_far = Vector((math.cos(a) * 140, math.sin(a) * 140, 75)); t_far = Vector((0, 0, 0))
        L.aim(cam, p_near.lerp(p_far, e), t_near.lerp(t_far, e))
        cam.data.dof.focus_distance = (p_near.lerp(p_far, e) - t_near.lerp(t_far, e)).length
    return lambda f: update(f * 719.0 / max(1, s["frames"] - 1))
