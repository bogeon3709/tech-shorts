"""막힌 구멍 (4장): 우주복 속 장치 단면 — 돌아가는 은색 통에 뚫린 작은 구멍들. 하얀 찌꺼기가 구멍을 하나씩 막고, 갈 곳 잃은 물이 파란 관으로 넘쳐 들어감. 0~719. 단위 1 = 1cm."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def build(s):
    P.reset(s); P.look(exposure=0.3, bloom=0.5); M = P.mats(); rnd = random.Random(6); L.world("studio_small_09", 0.75, 0.6, bg=(0.012, 0.03, 0.06)); st = L.principled("ds", (0.72, 0.74, 0.78), metal=1, rough=0.2, aniso=0.6); br = L.principled("br", (0.8, 0.5, 0.2), metal=1, rough=0.25); g = L.empty("drum")
    L.lathe([(0.6, 1.6), (2.6, 1.6), (2.75, 1.45), (2.75, -1.45), (2.6, -1.6), (0.6, -1.6)], mat=st, parent=g, steps=128); L.cyl(0.5, 7, mat=br, parent=g, verts=48); [L.torus(2.77, 0.06, loc=(0, 0, z), mat=br, parent=g, seg=128) for z in (-1.25, 1.25)]; hm = L.principled("hole", (0.004, 0.006, 0.01), rough=0.3); gk = L.principled("gunk", (0.85, 0.83, 0.76), rough=0.95); gb = P.blob_mesh("gb", gk, 3); H = []
    for k in range(20):
        for j in range(3): a = (k + 0.5 * (j % 2)) * math.pi / 10; z = (j - 1) * 0.75; p = Vector((2.752 * math.cos(a), 2.752 * math.sin(a), z)); o = L.cyl(0.17, 0.03, loc=p, rot=(0, math.pi / 2, a), mat=hm, parent=g, verts=28); L.torus(0.175, 0.025, loc=p, rot=(0, math.pi / 2, a), mat=st, parent=g, seg=32); H.append(([P.inst(gb, p + Vector((rnd.uniform(-0.03, 0.03), rnd.uniform(-0.1, 0.1), rnd.uniform(-0.1, 0.1))), 0.01, parent=g) for _ in range(5)], rnd.random()))
    [L.torus(4.1, 0.24, loc=(0, 0, z), mat=st, seg=128) for z in (-2.6, 2.6)]; wa = L.principled("wa", (0.55, 0.82, 1.0), rough=0.02, transm=0.9, ior=1.33, emit=(0.1, 0.45, 0.9), estr=0.06); wb = P.blob_mesh("wb", wa, 3); W = [(P.inst(wb, (0, 0, 0), rnd.uniform(0.03, 0.13)), rnd.random(), rnd.random(), rnd.random()) for _ in range(260)]; cam = L.camera((0, 0, 0), (0, 0, 0), lens=42, fstop=4, focus=9); P.portrait_lens(cam, s, 0.62)

    def update(f):
        t = f / 719.0; ck = sm((t - 0.12) / 0.6); an = 0.05 * f * (1 - 0.35 * t); g.rotation_euler = (0, 0, an)
        for bl, a in H: k = sm((ck * 1.25 - a) * 5); [setattr(o, "scale", ((0.02 + 0.13 * k * (0.7 + 0.3 * math.sin(i * 2.1))) * (1 if k > 0.02 else 0.001),) * 3) for i, o in enumerate(bl)]
        for o, a, b, c in W: th = a * 6.283 + an * (0.7 + 0.2 * c); u = (f * 0.004 * (0.5 + c) + b) % 1; esc = ck > a; r = 3.0 + 0.7 * b; z = (c - 0.5) * 3 if not esc else (c - 0.5) * 3 + 5.5 * u * u; o.location = (r * math.cos(th), r * math.sin(th), z)
        a = -1.3 + 0.5 * t; r = 11.5 - 3.0 * sm(t); cp = Vector((r * math.cos(a), r * math.sin(a), 3.4 - 1.2 * t)); tg = Vector((0.2, -0.4, 0.1)); L.aim(cam, cp, tg); cam.data.dof.focus_distance = (cp - tg).length - 2.8
    return P.at720(update, s)
