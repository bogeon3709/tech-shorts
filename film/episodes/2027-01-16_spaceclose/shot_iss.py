"""우주정거장 밖 작업 (4장): 커다란 금빛 전지판과 모듈들, 난간을 잡고 일하는 하얀 우주복. "night": true 면 해가 지며 캄캄해지고, 헬멧 불빛만 켠 사람이 줄을 따라 둥근 문으로 돌아감. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def build(s):
    ng = s.get("night"); P.reset(s); P.look(exposure=0.15 if not ng else 0.55, bloom=0.5); M = P.mats(); rnd = random.Random(9); sd = Vector((0.5, 0.65, -0.5)).normalized(); E = P.leo(sd, rot=(0.9, 0.7, 5.1), lights=2.0); su = P.sun(direction=sd, energy=5.0, angle=0.5); bl = P.point("b", (2, -9, -10), 3200, (0.5, 0.72, 1), 5)
    am = L.principled("amber", (0.5, 0.24, 0.05), rough=0.3, metal=0.4); g = L.empty("iss")
    for x, ln, r, m in ((-9, 9, 2.1, "white"), (0.2, 7.5, 2.1, "silver"), (8.6, 8.0, 2.1, "white")): q = P.module(M, ln, r, m, f"m{x}", 5); q.parent = g; q.location = (x, 0, 0); q.rotation_euler = (0, math.pi / 2, 0)
    for x, z, ln in ((0.2, -5.8, 6.5), (8.4, 5.6, 6.0)): q = P.module(M, ln, 2.0, "grey", f"n{x}", 4); q.parent = g; q.location = (x, 0, z)
    tr = []
    for k in range(-16, 17):
        x = k * 2.2; c = [(x, 5.2 + a, 3.4 + b) for a, b in ((-0.9, -0.9), (0.9, -0.9), (0.9, 0.9), (-0.9, 0.9))]; e = [(p[0] + 2.2, p[1], p[2]) for p in c]; tr += [(c[i], c[(i + 1) % 4]) for i in range(4)] + [(c[i], e[i]) for i in range(4)] + [(c[i], e[(i + 1) % 4]) for i in range(4)]
    P.struts(tr, 0.07, M["steel"], "truss", g)
    for x in (-34, -27, 27, 34):
        for sg in (-1, 1): [L.box(2.6, 0.03, 17, loc=(x + d, 5.2, 3.4 + sg * 11.5), mat=am if d else am, parent=g) for d in (-1.55, 1.55)]; P.struts([((x, 5.2, 3.4), (x, 5.2, 3.4 + sg * 20))], 0.09, M["steel"], "mast", g)
    for x in (-13, 13): L.box(3.4, 7, 0.08, loc=(x, 1.2, 6.4), rot=(0.5, 0, 0), mat=M["white"], parent=g)
    rl = []
    for k in range(13): x = -5.5 + k * 0.9; rl += [((x, -2.16, 0.55), (x, -2.42, 0.55)), ((x, -2.42, 0.55), (x + 0.7, -2.42, 0.55)), ((x + 0.7, -2.42, 0.55), (x + 0.7, -2.16, 0.55))]
    P.struts(rl, 0.022, L.principled("hr", (0.85, 0.7, 0.12), rough=0.45), "hr", g); hx = Vector((5.6, -2.2, 0.15)); L.torus(0.62, 0.1, loc=hx, rot=(math.pi / 2, 0, 0), mat=M["steel"], seg=72); L.cyl(0.58, 0.06, loc=hx + Vector((0, 0.12, 0)), rot=(math.pi / 2, 0, 0), mat=L.glow("door", (1, 0.72, 0.4), 0.7 if ng else 0.3), verts=64); dl = P.point("dl", hx + Vector((0, -0.7, 0)), 45 if ng else 0, (1, 0.72, 0.42), 0.3)
    a, S = P.suit(M, "work", "suit", "emu"); hl = [P.point("h", (sx * 0.16, -0.2, 0.6), 0, (0.95, 0.97, 1), 0.03) for sx in (-1, 1)]; [setattr(h, "parent", a) for h in hl]; st = {}; te = P.tether(lambda u, f: tuple(st["p"].lerp(hx + Vector((-0.5, -0.25, 0.5)), u) + Vector((0, -0.16 * math.sin(3.14 * u) * (1 + 0.4 * math.sin(f * 0.02)), -0.12 * math.sin(6.28 * u)))), L.principled("tt", (0.9, 0.9, 0.88), rough=0.6), 0.014, 40); cam = L.camera((0, 0, 0), (0, 0, 0), lens=30); cam.data.clip_end = 9000; P.portrait_lens(cam, s, 0.68)

    def update(f):
        t = f / 719.0; E.rotation_euler = (0.9 + 0.05 * t, 0.7 + 0.06 * t, 5.1)
        if ng:
            d = sm((f - 40) / 230); su.data.energy = 5.0 * (1 - 0.985 * d); su.data.color = (1, 0.97 - 0.5 * math.sin(math.pi * d), 0.92 - 0.75 * math.sin(math.pi * d)); bl.data.energy = 3200 * (1 - 0.93 * d); [setattr(h.data, "energy", 22 * d) for h in hl]; x = -3.4 + 8.0 * sm((t - 0.05) / 0.9); p = Vector((x, -3.0 + 0.08 * math.sin(f * 0.05), 0.35 + 0.05 * math.sin(f * 0.07))); a.rotation_euler = (0.1, -1.0 + 0.1 * math.sin(f * 0.06), math.pi - 0.45)
            cp, tg = Vector((x + 1.1 - 1.2 * t, -7.6 + 0.6 * t, 1.5)), Vector((x + 0.7, -2.6, 0.2))
        else:
            p = Vector((-1.6 + 0.05 * math.sin(f * 0.02), -3.05 + 0.03 * math.sin(f * 0.03), 0.2)); a.rotation_euler = (0.12, 0.12 * math.sin(f * 0.012), math.pi + 0.35 + 0.12 * math.sin(f * 0.009)); e = sm(t); cp, tg = Vector((16, -30, 12)).lerp(Vector((-3.9, -5.7, 1.2)), e), Vector((0, 0, 1.5)).lerp(p + Vector((0.2, 0, 0.1)), e)
        a.location = p; st["p"] = p + Vector((0.1, -0.1, -0.2)); te(f); L.aim(cam, cp, tg)
    return P.at720(update, s)
