"""사람 머리 이식? (끝부분): 어두운 공간, 홀로그램 사람 몸(주황)이 서 있고, 위에서 푸른 홀로그램 머리가 천천히 내려와 목에 맞춰짐.
목 이음매가 밝게 빛났다가(380~) 붉게 깜빡이며 불안정 — 아직 성공한 적 없음. 스캔 격자가 몸을 훑음. 카메라: 아래에서 올려다보며 크게 돎. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm
from film import lib3d as L
from mathutils import Vector
import bpy

ANCHORS = []


def build(s):
    P.reset(s)
    P.look(exposure=0.0, bloom=0.9)
    F = 720
    rnd = random.Random(11)
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.0, 0.001, 0.004, 1)
    hb = P.holo("hb", (1.0, 0.45, 0.15), 1.8)
    hh = P.holo("hh", (0.3, 0.75, 1.0), 2.4)
    body = P.mb("hbody", [dict(type="ELLIPSOID", co=(0, 0, 1.3), r=0.42, size=(0.55, 0.32, 0.75)),
                          P._cap((-0.17, 0, 1.47), (0.17, 0, 1.47), 0.17), P._cap((0, 0, 1.48), (0, 0, 1.58), 0.12),
                          dict(type="ELLIPSOID", co=(0, 0, 0.98), r=0.36, size=(0.55, 0.36, 0.4)),
                          P._cap((-0.1, 0, 0.95), (-0.11, 0.02, 0.08), 0.15), P._cap((0.1, 0, 0.95), (0.11, 0.02, 0.08), 0.15),
                          P._cap((-0.24, 0, 1.47), (-0.28, 0.02, 0.85), 0.11), P._cap((0.24, 0, 1.47), (0.28, 0.02, 0.85), 0.11)],
                 res=0.015, thr=0.6, mat=hb.m)
    head_root = L.empty("hroot", loc=(0, 0, 2.6))
    head = P.mb("hhead", [dict(type="ELLIPSOID", co=(0, 0, 0.12), r=0.22, size=(0.82, 0.95, 1.05)),
                          dict(type="ELLIPSOID", co=(0, 0.03, 0.0), r=0.15, size=(0.75, 0.8, 0.7)),
                          P._cap((0, 0, -0.08), (0, 0, 0.0), 0.12)], res=0.01, thr=0.6, mat=hh.m)
    head.parent = head_root
    eye = L.glow("heye", (0.8, 0.95, 1.0), 6.0)
    for sx in (-1, 1):
        e = L.sphere(0.013, loc=(sx * 0.045, 0.1, 0.12), mat=eye, name="eye", seg=10); e.parent = head_root
    seam_m = L.glow("seam", (0.6, 0.9, 1.0), 0.0)
    seam = L.torus(0.07, 0.006, loc=(0, 0, 1.58), mat=seam_m, name="seam")
    # 스캔 격자 원판
    scan = L.glow("scan", (0.4, 0.9, 1.0), 3.0)
    rings = [L.torus(0.45, 0.003, loc=(0, 0, 0), mat=scan, name="scan") for _ in range(2)]
    # 바닥 빛 원
    L.torus(0.5, 0.008, loc=(0, 0, 0.01), mat=scan, name="floorring")
    fl = L.principled("floor", (0.01, 0.012, 0.016), metal=0.6, rough=0.15)
    L.box(10, 10, 0.02, loc=(0, 0, -0.01), mat=fl, name="floor")
    # 데이터 기둥 (뒤쪽 빛 줄)
    col = L.glow("col", (0.2, 0.5, 0.9), 1.2)
    for k in range(14):
        a = k * 2 * math.pi / 14
        L.box(0.01, 0.01, rnd.uniform(1.0, 3.5), loc=(math.cos(a) * 2.5, math.sin(a) * 2.5, 1.5), mat=col, name="col")
    for o in bpy.data.objects:
        if o.type in ("MESH",) and o.name not in ("floor",):
            o.visible_shadow = False
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=35, fstop=2.8, focus=2.5)
    P.portrait_lens(cam, s, 0.7)

    def update(f):
        t = f / (F - 1)
        d = sm(f / 380)
        head_root.location = (0, 0, 2.6 - (2.6 - 1.66) * d)
        head_root.rotation_euler = (0, 0, 0.6 * (1 - d) + 0.15 * math.sin(f * 0.01))
        on = sm((f - 370) / 20)
        flick = 1.0 if f < 470 else (1.0 if math.sin(f * 1.7) * math.sin(f * 0.37) > -0.2 else 0.15)
        red = sm((f - 470) / 60)
        seam_m.node_tree.nodes["Emission"].inputs["Strength"].default_value = 30 * on * flick
        seam_m.node_tree.nodes["Emission"].inputs["Color"].default_value = (0.6 + 0.4 * red, 0.9 - 0.75 * red, 1.0 - 0.9 * red, 1)
        for i, r in enumerate(rings):
            u = ((f * 0.004) + i * 0.5) % 1.0
            r.location = (0, 0, 0.05 + 1.85 * u)
        a = math.radians(-30 + 120 * sm(t))
        rr = 2.0 - 0.8 * sm(t)
        cp = Vector((math.sin(a) * rr, -math.cos(a) * rr, 1.1 + 0.6 * sm(t)))
        tg = Vector((0, 0, 1.55 + 0.15 * sm(t)))
        L.aim(cam, cp, tg)
        cam.data.dof.focus_distance = (cp - tg).length
    return lambda f: update(f * 719.0 / max(1, s["frames"] - 1))
