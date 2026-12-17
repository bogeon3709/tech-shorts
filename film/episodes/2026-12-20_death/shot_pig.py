"""주인공 (훅·2장): 어두운 수술실. 파란 수술포에 덮인 돼지(몸 실루엣만, 얼굴 없음)가 수술대 위에 누워 있고,
목 쪽으로 붉은 관 두 줄이 들어가 옆의 '오건엑스' 장비(연동 펌프 2대·붉은 액체 저장통·산소 공급 원통)와 연결.
0~90 모니터 심전도 평평 · 펌프 멈춤 → 90~ 펌프가 돌고 관 속 액체가 흐르기 시작(빛 점이 흐름) → 170~ 심전도가
약하게 뛰기 시작 → 260~300 수술포 아래 머리가 움찔 두 번(실제 보고된 머리·목 자발 움직임) → 300~419 조용히 유지.
카메라: 발치 쪽 낮은 곳에서 천천히 머리 쪽으로 돌며 다가감."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as PT
from film import lib3d as L
from mathutils import Vector
import bpy

ANCHORS = ["a_head", "a_pump", "a_ecg"]


def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def build(s):
    PT.reset(s)
    PT.look(exposure=0.0, bloom=0.45)
    L.world("studio_small_09", strength=0.02, rot=0.0, bg=(0.003, 0.005, 0.007))
    rnd = random.Random(2)
    fl = L.add_bump(L.principled("floor", (0.12, 0.14, 0.14), rough=0.3, coat=0.4), "noise", 30, 0.2, 0.0004)
    L.box(20, 20, 0.1, loc=(0, 0, -0.05), mat=fl, name="floor")
    wall = L.principled("wall", (0.18, 0.24, 0.24), rough=0.6)
    L.box(20, 0.2, 5, loc=(0, 3.2, 2.5), mat=wall, name="wallb"); L.box(0.2, 20, 5, loc=(-3.5, 0, 2.5), mat=wall, name="walll")
    st = PT.steel()
    # 수술대
    TZ = 0.95
    L.box(2.1, 0.62, 0.08, loc=(0, 0, TZ - 0.04), bevel=0.02, mat=st, name="table")
    L.cyl(0.09, TZ - 0.1, loc=(0, 0, (TZ - 0.1) / 2), verts=32, mat=st, name="tleg")
    L.box(0.9, 0.5, 0.06, loc=(0, 0, 0.03), bevel=0.02, mat=st, name="tbase")
    # 돼지 + 수술포
    drape_m = L.add_bump(L.principled("drape", (0.03, 0.14, 0.2), rough=0.75), "lines", 300, 0.2, 0.0004)
    D = PT.Drape(drape_m, size=(2.5, 1.5), n=(170, 110), table_z=TZ, name="drape")
    L.empty("a_head", loc=(0.72, 0.0, TZ + 0.45))
    # 목 쪽 관 (수술포 아래에서 나옴)
    red = PT.tube_mat("bloodtube", (0.75, 0.04, 0.05))
    dark = PT.tube_mat("veintube", (0.35, 0.02, 0.05))
    # 장비 카트
    cart = L.principled("cart", (0.82, 0.84, 0.85), rough=0.35)
    L.box(0.8, 0.55, 0.9, loc=(1.05, 1.05, 0.45), bevel=0.02, mat=cart, name="cart")
    L.box(0.82, 0.57, 0.03, loc=(1.05, 1.05, 0.915), bevel=0.01, mat=st, name="carttop")
    p1, r1 = PT.pump((0.85, 0.95, 0.93), cart, st, name="pumpA")
    p2, r2 = PT.pump((1.25, 0.95, 0.93), cart, st, name="pumpB")
    L.empty("a_pump", loc=(0.85, 0.8, 1.1))
    PT.reservoir((0.9, 1.22, 0.93), h=0.38, r=0.075, name="resA")
    PT.reservoir((1.12, 1.22, 0.93), h=0.3, r=0.06, fluid_col=(0.85, 0.75, 0.35), name="resB", level=0.6)
    oxy = L.principled("oxy", (0.85, 0.9, 0.95), rough=0.1, transm=0.6, ior=1.45)
    L.cyl(0.06, 0.28, loc=(1.38, 1.25, 1.07), verts=48, bevel=0.01, mat=oxy, name="oxygen")
    # 링거대 + 수액 봉지
    L.cyl(0.012, 1.9, loc=(1.55, 0.7, 0.95), verts=16, mat=st, name="ivpole")
    bag = L.principled("bag", (0.9, 0.9, 0.8), rough=0.2, transm=0.7)
    L.box(0.16, 0.04, 0.26, loc=(1.55, 0.7, 1.75), bevel=0.02, mat=bag, name="ivbag")
    # 관: 펌프 머리 → 아래로 → 수술대 머리 쪽 수술포 아래
    tubes = []
    for k, (src, m) in enumerate((((0.85, 0.81, 1.05), red), ((1.25, 0.81, 1.05), dark))):
        pts = [src, (src[0] - 0.05, 0.6, 1.0), (0.95, 0.38 + 0.06 * k, TZ + 0.16), (0.86, 0.18 + 0.04 * k, TZ + 0.2), (0.78, 0.06 + 0.04 * k, TZ + 0.22)]
        tubes.append(PT.tube(pts, r=0.009, mat=m, name=f"tube{k}"))
    # 관 속 흐르는 빛 점 (액체 흐름)
    flow_m = L.glow("flow", (1.0, 0.15, 0.1), 0.0)
    dots = []
    for k, tb in enumerate(tubes):
        for j in range(14):
            o = L.sphere(0.006, mat=flow_m, name="fdot", seg=8)
            dots.append((o, tb, j / 14.0))
    # 모니터 (심전도)
    mon = PT.monitor((-0.2, 1.35, 1.75), math.radians(-15), name="mon", size=(0.7, 0.42))
    ecg = PT.ECG((0, -0.02, 0.05), w=0.62, h=0.12, name="ecg", parent=mon)
    ecg2 = PT.ECG((0, -0.02, -0.11), w=0.62, h=0.05, color=(1.0, 0.8, 0.2), name="ecg2", parent=mon)
    L.empty("a_ecg", loc=(-0.2, 1.3, 1.85))
    L.cyl(0.02, 1.7, loc=(-0.2, 1.45, 0.85), verts=16, mat=st, name="monpole")
    # 수술등 (위 원형)
    lampm = L.principled("lamp", (0.85, 0.86, 0.88), metal=0.5, rough=0.3)
    L.cyl(0.38, 0.1, loc=(0.2, 0.0, 2.7), verts=64, bevel=0.03, mat=lampm, name="orlamp")
    for k in range(7):
        a = k * 2 * math.pi / 7; r = 0.0 if k == 0 else 0.22
        L.cyl(0.06, 0.02, loc=(0.2 + math.cos(a) * r, math.sin(a) * r, 2.64), verts=32, mat=L.glow(f"led{k}", (1.0, 0.97, 0.9), 15), name="orled")
    ork = bpy.data.lights.new("orkey", "SPOT"); ork.energy = 700; ork.spot_size = math.radians(55); ork.spot_blend = 0.5; ork.shadow_soft_size = 0.3; ork.color = (1.0, 0.97, 0.92)
    ko = bpy.data.objects.new("orkey", ork); bpy.context.collection.objects.link(ko); ko.location = (0.2, 0, 2.6); ko.rotation_euler = (0, 0, 0)
    fill = L.area("fill", (-2.5, -2.5, 2.5), (0, 0, 1), 60, 3, (0.4, 0.6, 0.8)); fill.visible_camera = False; fill.visible_glossy = False
    rim = L.area("rim", (2.5, 2.8, 2.0), (0, 0, 1), 80, 2, (0.5, 0.8, 1.0)); rim.visible_camera = False
    PT.haze(0.005, size=(8, 8, 3.2), loc=(0, 0.5, 1.6))
    cam = L.camera((-2.0, -2.4, 1.35), (0.3, 0.2, 1.15), lens=32, fstop=2.4, focus=3.0)
    N = 420
    if s.get("portrait"): cam.data.lens *= s.get("lens_mul", 0.8)
    beats = [0.0]

    def update(f):
        run = sm((f - 90) / 20)
        r1.rotation_euler = (0, 0, f * 0.25 * run); r2.rotation_euler = (0, 0, -f * 0.25 * run)
        for o, tb, ph in dots:
            sp_ = tb.data.splines[0]
            t = (ph + f * 0.012 * run) % 1.0
            # 베지어 점들 사이 선형 보간 (대략 위치)
            pts = [p.co for p in sp_.bezier_points]
            u = t * (len(pts) - 1); i = min(int(u), len(pts) - 2); w = u - i
            o.location = pts[i].lerp(pts[i + 1], w)
        flow_m.node_tree.nodes["Emission"].inputs[1].default_value = 6 * run
        beat = sm((f - 170) / 60) * 0.7
        ecg.set(f, beat, rate=1 / 26.0, noise=0.4 * (1 - beat))
        ecg2.set(f + 7, beat * 0.6, rate=1 / 26.0, noise=0.2)
        tw = 0.0
        for t0 in (262, 286):
            x = (f - t0) / 7.0
            if 0 <= x <= 2:
                tw += math.sin(math.pi * x / 2) * (0.05 if t0 == 262 else 0.035)
        D.update((0.0, 0.02 * tw / 0.05, tw * 0.6))
        t = f / (N - 1); e = sm(t)
        ang = math.radians(-125 + 75 * e)
        d = (3.2 - 1.4 * e) * s.get("dist_mul", 1.0)
        tgt = Vector((0.35 + 0.3 * e, 0.15, TZ + 0.25))
        p = tgt + Vector((d * math.cos(ang), d * math.sin(ang), 0.55 + 0.25 * e))
        L.aim(cam, p, tgt); cam.data.dof.focus_distance = (p - tgt).length
    return lambda f: update(f * 419.0 / max(1, s["frames"] - 1))
