"""브레인엑스 (1장): 어두운 실험실 작업대, 유리 그릇 속 맑은 액체에 잠긴 돼지 뇌(주름진 분홍빛). 뇌 아래 동맥에
꽂힌 관이 펌프·저장통·필터와 이어짐. 0~80 회색빛 창백한 뇌, 펌프 멈춤 → 80~ 펌프 돌고 붉은 액체가 관을 따라 뇌로 →
140~300 뇌 표면 혈관이 차례로 붉게 차오르고 뇌 색이 살아남 → 300~419 유지, 기포가 떠오름.
카메라: 그릇 옆 낮은 곳에서 천천히 돌며 뇌로 다가감."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as PT
from film import lib3d as L
from mathutils import Vector
import bpy

ANCHORS = ["a_brain", "a_pump", "a_vessel"]


def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def build(s):
    PT.reset(s)
    PT.look(exposure=0.0, bloom=0.5)
    L.world("studio_small_09", strength=0.03, rot=1.0, bg=(0.002, 0.003, 0.005))
    rnd = random.Random(4)
    st = PT.steel()
    bench = L.add_bump(L.principled("bench", (0.05, 0.055, 0.06), rough=0.25, coat=0.6), "noise", 60, 0.1, 0.0003)
    L.box(3.0, 1.4, 0.06, loc=(0, 0.2, -0.03), mat=bench, name="bench")
    L.box(30, 30, 0.1, loc=(0, 0, -0.95), mat=L.principled("labfloor", (0.03, 0.03, 0.035), rough=0.5), name="floor")
    # 유리 그릇 + 액체
    glass = L.principled("bowlg", (0.95, 0.97, 1.0), rough=0.02, transm=1.0, ior=1.47)
    L.lathe([(0.16, 0.0), (0.165, 0.005), (0.17, 0.16), (0.165, 0.16), (0.16, 0.008), (0.0, 0.008)], name="bowl", mat=glass, steps=96)
    liq = L.principled("liq", (0.9, 0.95, 1.0), rough=0.02, transm=1.0, ior=1.33)
    L.cyl(0.158, 0.05, loc=(0, 0, 0.033), verts=96, mat=liq, name="liquid")
    # 뇌
    bm = PT.brain_mat("brainm")
    b = PT.brain("brain", loc=(0, 0, 0.07), scale=1.3, mat=bm)
    b.rotation_euler = (0, 0, math.radians(25))
    L.empty("a_brain", loc=(0, 0, 0.12))
    L.empty("a_vessel", loc=(0.03, 0.05, 0.13))
    # 관과 장비
    red = PT.tube_mat("perf", (0.8, 0.06, 0.06))
    clear = PT.tube_mat("clr", (0.95, 0.95, 1.0))
    cart = L.principled("cart", (0.82, 0.84, 0.85), rough=0.35)
    p1, r1 = PT.pump((0.55, 0.2, 0.0), cart, st, name="pumpA", rot=math.radians(-20))
    p2, r2 = PT.pump((0.95, 0.35, 0.0), cart, st, name="pumpB", rot=math.radians(-20))
    L.empty("a_pump", loc=(0.55, 0.08, 0.2))
    PT.reservoir((0.75, 0.6, 0.0), h=0.42, r=0.08, name="resA", level=0.75)
    PT.reservoir((1.05, 0.7, 0.0), h=0.34, r=0.06, fluid_col=(0.9, 0.8, 0.4), name="resB", level=0.5)
    filt = L.principled("filt", (0.9, 0.9, 0.85), rough=0.2, transm=0.5)
    L.cyl(0.035, 0.18, loc=(-0.45, 0.45, 0.25), verts=32, bevel=0.008, mat=filt, name="filter")
    L.cyl(0.01, 0.6, loc=(-0.45, 0.5, 0.3), verts=12, mat=st, name="stand")
    heat = L.principled("heater", (0.15, 0.16, 0.18), rough=0.3)
    L.box(0.3, 0.22, 0.14, loc=(-0.6, 0.15, 0.07), bevel=0.01, mat=heat, name="heater")
    L.box(0.09, 0.005, 0.04, loc=(-0.6, 0.04, 0.1), mat=L.glow("hlcd", (1.0, 0.5, 0.15), 3.0), name="hlcd")
    tubes = []
    paths = [[(0.55, 0.06, 0.12), (0.4, -0.05, 0.2), (0.2, -0.05, 0.22), (0.05, -0.02, 0.15), (0.0, 0.0, 0.06)],
             [(0.95, 0.2, 0.12), (0.8, 0.0, 0.3), (0.3, 0.05, 0.3), (0.08, 0.04, 0.18), (0.02, 0.03, 0.07)],
             [(-0.45, 0.45, 0.16), (-0.35, 0.2, 0.25), (-0.15, 0.05, 0.22), (-0.05, 0.0, 0.07)],
             [(-0.6, 0.15, 0.14), (-0.55, -0.1, 0.25), (-0.2, -0.1, 0.22), (-0.06, -0.03, 0.08)]]
    for k, pts in enumerate(paths):
        tubes.append(PT.tube(pts, r=0.0055, mat=red if k < 2 else clear, name=f"t{k}"))
    flow_m = L.glow("flow", (1.0, 0.18, 0.12), 0.0)
    dots = []
    for tb in tubes[:2]:
        for j in range(16):
            dots.append((L.sphere(0.004, mat=flow_m, name="fd", seg=8), tb, j / 16.0))
    # 기포
    bub = L.principled("bub", (1, 1, 1), rough=0.0, transm=1.0, ior=1.0)
    B = [(L.sphere(rnd.uniform(0.0015, 0.004), mat=bub, name="bb", seg=10), Vector((rnd.uniform(-0.12, 0.12), rnd.uniform(-0.12, 0.12), 0.0)), rnd.uniform(0.0006, 0.0015), rnd.random()) for _ in range(40)]
    # 조명
    key = L.area("key", (-0.6, -0.8, 1.2), (0, 0, 0.1), 80, 0.8, (1.0, 0.95, 0.9)); key.visible_camera = False
    rim = L.area("rim", (0.5, 0.9, 0.6), (0, 0, 0.1), 50, 0.6, (0.4, 0.7, 1.0)); rim.visible_camera = False; rim.visible_glossy = False
    under = bpy.data.lights.new("under", "POINT"); under.energy = 8; under.color = (0.6, 0.85, 1.0); under.shadow_soft_size = 0.1
    uo = bpy.data.objects.new("under", under); bpy.context.collection.objects.link(uo); uo.location = (0, 0, 0.02)
    cam = L.camera((-0.55, -0.75, 0.45), (0, 0, 0.1), lens=50, fstop=2.0, focus=0.9)
    N = 420
    if s.get("portrait"): cam.data.lens *= s.get("lens_mul", 0.8)

    def update(f):
        run = sm((f - 80) / 20)
        r1.rotation_euler = (0, 0, f * 0.25 * run); r2.rotation_euler = (0, 0, -f * 0.22 * run)
        for o, tb, ph in dots:
            pts = [p.co for p in tb.data.splines[0].bezier_points]
            t = (ph + f * 0.01 * run) % 1.0
            u = t * (len(pts) - 1); i = min(int(u), len(pts) - 2)
            o.location = pts[i].lerp(pts[i + 1], u - i)
        flow_m.node_tree.nodes["Emission"].inputs[1].default_value = 6 * run
        live = sm((f - 140) / 160)
        bm.node_tree.nodes["live"].outputs[0].default_value = live
        for o, c0, sp_, ph in B:
            z = ((f * sp_ + ph * 0.12) % 0.12)
            o.location = c0 + Vector((0.004 * math.sin(f * 0.1 + ph * 6), 0, 0.01 + z))
        t = f / (N - 1); e = sm(t)
        ang = math.radians(-130 + 70 * e)
        d = 0.7 - 0.32 * e
        tgt = Vector((0.0, 0.0, 0.1))
        p = tgt + Vector((d * math.cos(ang), d * math.sin(ang), 0.32 + 0.1 * e))
        L.aim(cam, p, tgt); cam.data.dof.focus_distance = (p - tgt).length
    return lambda f: update(f * 419.0 / max(1, s["frames"] - 1))
