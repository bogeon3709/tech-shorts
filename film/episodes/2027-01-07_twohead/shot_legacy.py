"""유산: 어둠 속 홀로그램 사람 몸(주황)이 서 있고, 빛나는 붉은 심장이 위에서 천천히 내려와 가슴 속에 자리 잡음(0~360).
자리 잡으면 가슴에서 빛이 퍼지고 심장이 뛰기 시작, 심전도 고리가 몸 둘레를 돎(400~). 뒤로 개 홀로그램 실루엣이 희미하게 서 있음(데미호프의 개들).
카메라: 가슴 높이에서 천천히 돌며 다가감. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm
from film import lib3d as L
from mathutils import Vector
import bpy

ANCHORS = []
SEAT = 360


def build(s):
    P.reset(s)
    P.look(exposure=0.0, bloom=1.0)
    F = 720
    rnd = random.Random(12)
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.0, 0.001, 0.004, 1)
    hb = P.holo("hb", (1.0, 0.5, 0.2), 1.6)
    body = P.mb("hbody", [dict(type="ELLIPSOID", co=(0, 0, 1.3), r=0.42, size=(0.55, 0.32, 0.75)),
                          P._cap((-0.17, 0, 1.47), (0.17, 0, 1.47), 0.17), P._cap((0, 0, 1.48), (0, 0, 1.62), 0.1),
                          dict(type="ELLIPSOID", co=(0, 0.01, 1.78), r=0.2, size=(0.8, 0.9, 1.05)),
                          dict(type="ELLIPSOID", co=(0, 0, 0.98), r=0.36, size=(0.55, 0.36, 0.4)),
                          P._cap((-0.1, 0, 0.95), (-0.11, 0.02, 0.08), 0.15), P._cap((0.1, 0, 0.95), (0.11, 0.02, 0.08), 0.15),
                          P._cap((-0.24, 0, 1.47), (-0.28, 0.02, 0.85), 0.11), P._cap((0.24, 0, 1.47), (0.28, 0.02, 0.85), 0.11)],
                 res=0.015, thr=0.6, mat=hb.m)
    hm = P.holo("heart", (1.0, 0.12, 0.08), 4.0, scan=False)
    hr = L.empty("hroot", loc=(0.04, 0.0, 2.8))
    heart = P.mb("heart", [dict(type="ELLIPSOID", co=(-0.02, 0, 0.0), r=0.08, size=(0.9, 0.8, 1.0)),
                           dict(type="ELLIPSOID", co=(0.03, 0.01, 0.01), r=0.075, size=(0.85, 0.8, 0.95)),
                           dict(type="ELLIPSOID", co=(0.0, 0.0, -0.05), r=0.06, size=(0.8, 0.7, 1.0)),
                           P._cap((0.01, 0.0, 0.04), (0.012, 0.0, 0.1), 0.025)], res=0.003, thr=0.6, mat=hm.m)
    heart.parent = hr
    heart.scale = (1.7,) * 3
    core = L.glow("core", (1.0, 0.25, 0.15), 8.0)
    cs = L.sphere(0.04, loc=(0, 0, 0), mat=core, name="core", seg=16); cs.parent = hr
    burst_m = L.glow("burst", (1.0, 0.4, 0.3), 0.0)
    burst = L.torus(0.2, 0.01, loc=(0.04, 0.0, 1.38), mat=burst_m, name="burst", seg=96); burst.rotation_euler = (math.pi / 2, 0, 0)
    # 심전도 고리 (몸 둘레를 도는 빛 띠)
    ecg_m = L.glow("ecg", (0.3, 1.0, 0.6), 0.0)
    pts = []
    for k in range(121):
        a = k / 120 * 2 * math.pi
        v = 0.0
        ph = (k % 30) / 30
        if 0.4 < ph < 0.45: v = 0.12
        elif 0.45 <= ph < 0.5: v = -0.06
        pts.append((math.cos(a) * 0.65, math.sin(a) * 0.65, 1.35 + v))
    ecg = L.curve_tube(pts, radius=0.006, mat=ecg_m, name="ecg")
    # 뒤쪽 희미한 개 실루엣들
    ghost = P.holo("ghost", (0.3, 0.7, 1.0), 1.1)
    eye = L.glow("geye", (0.6, 0.8, 1.0), 2.0)
    for k in range(5):
        a = math.radians(140 + k * 20)
        D = P.two_head_dog(ghost, ghost, eye, f"g{k}")
        for o in (D["body"],):
            pass
        root = L.empty(f"gr{k}", loc=(math.cos(a) * 2.3, math.sin(a) * 2.3, 0))
        for o in bpy.data.objects:
            if o.name.startswith(f"g{k}") and o.parent is None and o is not root:
                o.parent = root
        root.rotation_euler = (0, 0, a + math.pi / 2)
        root.scale = (1.4,) * 3
    scan = L.glow("scan", (0.4, 0.9, 1.0), 3.0)
    L.torus(0.5, 0.008, loc=(0, 0, 0.01), mat=scan, name="floorring")
    fl = L.principled("floor", (0.01, 0.012, 0.016), metal=0.6, rough=0.15)
    L.box(14, 14, 0.02, loc=(0, 0, -0.01), mat=fl, name="floor")
    dust = P.dust(260, (2.5, 2.5, 2.6), rnd, color=(1.0, 0.6, 0.5))
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name != "floor":
            o.visible_shadow = False
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=40, fstop=2.4, focus=2.0)
    P.portrait_lens(cam, s, 0.7)

    def update(f):
        t = f / (F - 1)
        d = sm(f / SEAT)
        hr.location = (0.04, 0.0, 2.8 - (2.8 - 1.38) * d)
        hr.rotation_euler = (0, 0, 2.0 * (1 - d) + 0.1 * math.sin(f * 0.02))
        on = sm((f - SEAT) / 20)
        ph_ = (f % 24) / 24
        beat = (math.exp(-ph_ * 6) + 0.5 * math.exp(-max(0, ph_ - 0.2) * 8) * (ph_ > 0.2)) * on
        heart.scale = ((1 + 0.12 * beat) * 1.7,) * 3
        hm.t.nodes["em"].inputs["Strength"].default_value = 4 + 6 * beat
        core.node_tree.nodes["Emission"].inputs["Strength"].default_value = 4 + 16 * beat
        bs = math.exp(-max(0, f - SEAT) / 25) * (f >= SEAT)
        burst_m.node_tree.nodes["Emission"].inputs["Strength"].default_value = 20 * bs
        burst.scale = ((1 + 6 * (1 - bs)),) * 3 if f >= SEAT else (0.01,) * 3
        burst.hide_render = f < SEAT
        hb.t.nodes["em"].inputs["Strength"].default_value = 1.6 + 1.2 * on + 0.6 * beat
        hb.t.nodes["sc"].inputs[1].default_value = f * 0.0008
        ecg_m.node_tree.nodes["Emission"].inputs["Strength"].default_value = 8 * sm((f - 400) / 30)
        ecg.rotation_euler = (0, 0, f * 0.03)
        for o, p, phs in dust:
            o.location = p + Vector((0.03 * math.sin(f * 0.01 + phs), 0.03 * math.cos(f * 0.012 + phs), (f * 0.001 + phs * 0.3) % 2.6 - p.z))
        u = sm(t)
        a = math.radians(-35 + 60 * u)
        rr = 2.8 - 1.3 * u
        cp = Vector((math.sin(a) * rr, -math.cos(a) * rr, 1.9 + 0.15 * u))
        tg = Vector((0, 0, 1.4 - 0.05 * u))
        L.aim(cam, cp, tg)
        cam.data.dof.focus_distance = (cp - tg).length
    return lambda f: update(f * 719.0 / max(1, s["frames"] - 1))
