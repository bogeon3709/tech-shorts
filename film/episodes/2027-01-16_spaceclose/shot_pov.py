"""헬멧 속 물 (훅·4장): 헬멧 안에서 밖을 보는 눈. 투명한 바이저 너머 우주정거장과 지구. 물방울이 바이저에 달라붙고, 출렁이는 물 덩어리가 아래·뒤에서 밀려와 시야를 덮음. "fill": 시작 물 양 / "rise": 늘어나는 양. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def build(s):
    P.reset(s); P.look(exposure=0.35, bloom=0.5); M = P.mats(); rnd = random.Random(44); sd = Vector((0.45, 0.6, -0.62)).normalized(); E = P.leo(sd, rot=(1.6, 0.4, 0.2)); P.sun(direction=sd, energy=4.6, angle=0.5); P.point("b", (0, 6, -5), 900, (0.5, 0.72, 1), 4); c = bpy.context.scene.cycles
    for x, ln, r, m, z in ((-6, 9, 2.1, "white", 0.8), (4.4, 9, 2.1, "silver", 0.8)): q = P.module(M, ln, r, m, f"m{x}", 5); q.location = (x, 13, z); q.rotation_euler = (0, math.pi / 2, 0)
    am = L.principled("amber", (0.5, 0.24, 0.05), rough=0.3, metal=0.4); [L.box(3.0, 0.03, 16, loc=(x, 22, 10), rot=(0, 0.35, 0), mat=am) for x in (-17, -13.6, 12, 15.4)]; P.struts([((-9 + k * 1.1, 10.8, 1.2), (-8.3 + k * 1.1, 10.8, 1.2)) for k in range(16)], 0.03, M["orange"], "hr")
    # 헬멧 안쪽: 어두운 테두리 + 하얀 패드 + 빛
    rim = L.torus(0.205, 0.05, loc=(0, 0.1, 0.0), rot=(math.pi / 2, 0, 0), mat=L.principled("rim", (0.05, 0.05, 0.055), rough=0.5), seg=96); rim.scale = (1.12, 0.95, 1); r2 = L.torus(0.262, 0.05, loc=(0, 0.04, 0), rot=(math.pi / 2, 0, 0), mat=M["suit"], seg=96); r2.scale = (1.1, 0.95, 1); P.point("in", (0.0, -0.02, 0.17), 0.16, (0.75, 0.88, 1), 0.03); P.point("in2", (0.12, 0.05, -0.12), 0.08, (1, 0.75, 0.5), 0.02)
    wt = L.principled("water", (0.93, 0.98, 1.0), rough=0.0, transm=1.0, ior=1.333); wt2 = wt
    # 물 덩어리: 메타볼 (매 장 움직임)
    mb = bpy.data.metaballs.new("w"); mb.resolution = 0.011; mb.render_resolution = 0.0075; mb.threshold = 0.6; mo = bpy.data.objects.new("w", mb); bpy.context.collection.objects.link(mo); mb.materials.append(wt); EL = []
    for k in range(46): e = mb.elements.new(); e.radius = 0.05; EL.append((e, rnd.random(), rnd.random(), rnd.random(), rnd.random()))
    dm = P.blob_mesh("drop", wt, 3); DR = []
    for k in range(230): a = rnd.uniform(0, 6.283); r = 0.17 * math.sqrt(rnd.random()); q = 0.0008 + 0.0058 * rnd.random() ** 3.2; o = P.inst(dm, (0, 0, 0), (q, q * 0.62, q)); DR.append((o, r * math.cos(a) * 1.15, r * math.sin(a), q, rnd.random(), rnd.uniform(0, 6)))
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=17, fstop=11, focus=0.4); cam.data.clip_end = 9000; cam.data.clip_start = 0.004; P.portrait_lens(cam, s, 0.8); f0, rs = s.get("fill", 0.0), s.get("rise", 0.6)

    def update(f):
        c.transmission_bounces = 6; c.max_bounces = 7; t = f / 719.0; F = f0 + rs * sm(t); E.rotation_euler = (1.6 + 0.04 * t, 0.4 + 0.04 * t, 0.2)
        for i, (e, a, b, c_, d) in enumerate(EL):
            th = -1.571 + (a - 0.5) * (2.2 + 4.0 * F); rr = 0.215 - (0.03 + 0.215 * F * b); w = 0.013 * math.sin(f * 0.055 * (0.7 + c_) + d * 9); on = 1.0 if i < 46 * min(1, 0.25 + F * 1.1) else 0.0; e.radius = max(0.0005, (0.026 + 0.05 * c_ * (0.45 + F)) * (0.9 + 0.12 * math.sin(f * 0.07 + d * 7)) * on); e.co = ((rr + w) * math.cos(th + 0.12 * math.sin(f * 0.021 + b * 5)) * 1.12, 0.118 + 0.022 * d + 0.012 * math.sin(f * 0.04 + a * 8), (rr + w) * math.sin(th + 0.12 * math.sin(f * 0.021 + b * 5)))
        for o, x, z, q, a, ph in DR: k = sm((F * 1.25 + 0.12 - a) * 5); o.hide_render = k < 0.03; m = 1 + 0.12 * math.sin(f * 0.1 + ph); o.scale = (q * k * m, q * k * 0.62, q * k / m); o.location = (x + 0.004 * math.sin(f * 0.012 + ph), 0.152, z + 0.004 * math.cos(f * 0.014 + ph))
        br = 0.0025 * math.sin(f * 0.09); cam.location = (0.006 * math.sin(f * 0.017), -0.055, br); cam.rotation_euler = (math.pi / 2 + 0.05 * math.sin(f * 0.013), 0.05 * math.sin(f * 0.009), 0.12 * math.sin(f * 0.011))
    return P.at720(update, s)
