"""케이블 단면 (어두운 스튜디오): 잘린 케이블 끝을 비스듬히 보다가 층이 앞뒤로 벌어짐 (분해도).
층: 바깥 검은 폴리에틸렌 → 강철선 묶음 → 구리 관 → 강철 관 → 젤 속 색 유리섬유 12가닥.
마지막엔 유리섬유 끝에서 레이저 빛이 튀어나옴."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from film import lib3d as L
from mathutils import Vector

ANCHORS = ["a_pe", "a_steel", "a_copper", "a_fiber", "a_core"]
FIB = [(1.0, 0.15, 0.1), (1.0, 0.55, 0.05), (1.0, 0.9, 0.1), (0.2, 0.8, 0.25), (0.1, 0.45, 1.0), (0.55, 0.2, 0.9),
       (0.95, 0.95, 0.95), (0.1, 0.1, 0.1), (1.0, 0.4, 0.6), (0.3, 0.9, 0.9), (0.6, 0.35, 0.15), (0.65, 0.65, 0.65)]


def sm(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def tube(r_out, r_in, length, mat, name, verts=96):
    """속이 빈 관 (축 = Y, 앞 끝 y=0, 뒤로 -length)."""
    ob = L.lathe([(r_in, 0.0), (r_out, 0.0), (r_out, -length), (r_in, -length)], name=name, mat=mat, steps=verts)
    ob.rotation_euler = (math.radians(-90), 0, 0)
    return ob


def build(s):
    L.reset(1080, 1920)
    L.world("studio_small_09", strength=0.5, rot=2.2, bg=(0.008, 0.016, 0.026))
    pe = L.add_bump(L.principled("pe", (0.02, 0.022, 0.025), rough=0.35, coat=0.5, coat_rough=0.15), "noise", 40, 0.12, 0.005)
    steel = L.add_bump(L.principled("steelw", (0.72, 0.74, 0.76), rough=0.22, metal=1.0), "lines", 60, 0.12, 0.002)
    copper = L.add_bump(L.principled("copper", (0.95, 0.55, 0.35), rough=0.2, metal=1.0), "lines", 80, 0.08, 0.002)
    tubem = L.principled("tube_s", (0.8, 0.82, 0.85), rough=0.15, metal=1.0)
    gel = L.principled("gel", (1.0, 0.85, 0.45), rough=0.05, transm=0.9, ior=1.4)
    root = L.empty("cable")
    LEN = 14.0
    parts = {}
    # 바깥 피복 (반지름 1.0, 두께 0.22)
    parts["pe"] = tube(1.0, 0.78, LEN, pe, "pe")
    # 강철선 묶음: 반지름 0.66 둘레에 18가닥, 살짝 꼬임
    g = L.empty("steel_g")
    for k in range(18):
        a0 = k * math.tau / 18
        pts = []
        for j in range(12):
            y = -LEN * j / 11
            a = a0 + y * 0.12
            pts.append((0.66 * math.cos(a), y, 0.66 * math.sin(a)))
        L.curve_tube(pts, radius=0.1, name=f"sw{k}", mat=steel, parent=g)
    parts["steel"] = g
    parts["copper"] = tube(0.54, 0.47, LEN, copper, "copper")
    parts["tube"] = tube(0.36, 0.3, LEN, tubem, "stube")
    parts["gel"] = L.cyl(0.29, LEN, loc=(0, -LEN / 2, 0), rot=(math.radians(90), 0, 0), mat=gel, name="gel", verts=64)
    fg = L.empty("fib_g")
    fmats = []
    for k, c in enumerate(FIB):
        a = k * math.tau / 12 + 0.2
        r = 0.17 if k % 2 == 0 else 0.09
        m = L.principled(f"fib{k}", c, rough=0.25, coat=0.6, coat_rough=0.05, emit=(0.4, 0.95, 1.0), estr=0.0)
        fmats.append(m)
        L.cyl(0.035, LEN + 0.3, loc=(r * math.cos(a), -LEN / 2 + 0.15, r * math.sin(a)), rot=(math.radians(90), 0, 0), mat=m, parent=fg, name=f"fib{k}", verts=24)
    parts["fib"] = fg
    # 레이저 빛 줄기 (유리섬유 끝에서 앞으로 뻗는 가는 빛)
    beam = L.glow("beam", (0.35, 0.95, 1.0), 0.0)
    capm = L.glow("cap", (0.6, 1.0, 1.0), 0.0)
    beams = []
    for k in range(12):
        a = k * math.tau / 12 + 0.2
        r = 0.17 if k % 2 == 0 else 0.09
        L.cyl(0.036, 0.02, loc=(r * math.cos(a), 0.16, r * math.sin(a)), rot=(math.radians(90), 0, 0), mat=capm, parent=fg, name=f"cap{k}", verts=24)
        b = L.cyl(0.008, 1.0, loc=(r * math.cos(a), 0.5, r * math.sin(a)), rot=(math.radians(90), 0, 0), mat=beam, parent=fg, name=f"beam{k}", verts=12)
        beams.append(b)
    for k, nm in enumerate(("a_pe", "a_steel", "a_copper", "a_fiber", "a_core")):
        L.empty(nm)
    L.area("key", (-9, 8, 7), (0, 0, 0), 1500, 6, (1.0, 0.95, 0.9))
    L.area("rim", (8, -6, 3), (0, -3, 0), 1200, 3, (0.6, 0.85, 1.0))
    L.area("fill", (2, 10, -5), (0, 0, 0), 300, 8)
    cam = L.camera((7, 9, 3.5), (0, -1, 0), lens=60, fstop=4.0, focus=11)
    N = s["frames"]
    # 분해 거리 (앞으로 내미는 양): 가운데 층일수록 많이 나옴
    push = {"pe": 0.0, "steel": 1.3, "copper": 2.5, "tube": 3.5, "gel": 4.4, "fib": 5.6}

    def update(f):
        t = f / (N - 1)
        ex = sm((f - 50) / 110)  # 50~160 벌어짐
        for k_, ob in parts.items():
            dy = push[k_] * ex
            if k_ == "gel":
                ob.location = (0, -LEN / 2 + dy, 0)
            elif k_ == "fib":
                ob.location = (0, dy, 0)
            else:
                ob.location = (0, dy, 0)
        # 빛: 190~ 섬유 끝이 빛나고 빛줄기가 앞으로 뻗음
        lt = sm((f - 185) / 40)
        for m in fmats:
            m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.0
        capm.node_tree.nodes["Emission"].inputs[1].default_value = 25.0 * lt
        beam.node_tree.nodes["Emission"].inputs[1].default_value = 9.0 * lt
        for b in beams:
            ln = 0.01 + 9.0 * lt
            b.scale = (1, 1, ln)
            b.location.y = 0.15 + ln / 2
        # 표시 점 (각 층 앞 끝 위쪽)
        tops = {"a_pe": (0.0, 0.0, 0.9), "a_steel": (push["steel"] * ex, 0.0, 0.7), "a_copper": (push["copper"] * ex, -0.35, 0.4),
                "a_fiber": (push["fib"] * ex, 0.12, 0.12), "a_core": (push["fib"] * ex, 0.0, 0.0)}
        for nm, (dy, x, z) in tops.items():
            L.bpy.data.objects[nm].location = (x, dy, z)
        # 카메라: 비스듬히 → 분해되며 옆으로 빠짐 → 끝에 섬유 끝을 정면 가까이
        e = sm(t)
        if t < 0.62:
            u = sm(t / 0.62)
            p = Vector((lerp(5.5, 9.5, u), lerp(6.5, 6.0, u), lerp(2.8, 4.2, u)))
            tgt = Vector((0, lerp(0.0, 2.6, u), 0))
        else:
            u = sm((t - 0.62) / 0.38)
            p = Vector((lerp(9.5, 3.6, u), lerp(6.0, 10.8, u), lerp(4.2, 1.8, u)))
            tgt = Vector((0, lerp(2.6, 5.6, u), 0))
        L.aim(cam, p, tgt)
        cam.data.dof.focus_distance = (p - tgt).length
    return update


def lerp(a, b, t):
    return a + (b - a) * t
