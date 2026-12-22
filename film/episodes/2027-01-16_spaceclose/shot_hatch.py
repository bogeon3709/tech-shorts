"""문을 막은 케이블 (3장): 정거장 안 통로 끝의 둥근 문. 굵은 케이블 다발이 문을 지나감. 붉은 경고등이 번쩍이고 종이·먼지가 문 쪽으로 빨려 감.
300 부터 케이블이 하나씩 튕겨 나가고, 560 에 둥근 덮개가 쾅 닫힘. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def build(s):
    P.reset(s); P.look(exposure=0.75, bloom=0.6); M = P.mats(); rnd = P.interior(M, 6.4, 1.55, 5, 74); w = P.NT("wd", "world"); bg = w.n("ShaderNodeBackground"); bg.inputs[0].default_value = (0.02, 0.025, 0.03, 1); w.l(bg.outputs[0], w.out.inputs[0])
    wl = L.box(3.2, 0.2, 3.2, loc=(0, 6.4, 0), mat=P.panel("bulk", (0.6, 0.6, 0.55), 1.6)); c = L.cyl(0.82, 1, loc=(0, 6.4, 0), rot=(math.pi / 2, 0, 0), verts=72); c.hide_render = True; m = wl.modifiers.new("b", "BOOLEAN"); m.object = c; m.operation = "DIFFERENCE"; m.solver = "EXACT"
    L.torus(0.86, 0.085, loc=(0, 6.27, 0), rot=(math.pi / 2, 0, 0), mat=M["steel"], seg=88); [L.cyl(0.035, 0.08, loc=(0.98 * math.cos(a), 6.27, 0.98 * math.sin(a)), rot=(math.pi / 2, 0, 0), mat=M["steel"], verts=6) for a in np.linspace(0, 6.283, 18, endpoint=False)]
    for k in range(5): L.torus(0.95, 0.05, loc=(0, 6.8 + 0.8 * k, 0), rot=(math.pi / 2, 0, 0), mat=M["grey"], seg=56)
    L.cyl(1.0, 4.2, loc=(0, 8.6, 0), rot=(math.pi / 2, 0, 0), mat=M["dark"], verts=48).data.flip_normals(); P.point("in", (0, 8.4, 0.2), 60, (0.45, 0.65, 1), 0.3)
    lid = L.empty("lid", loc=(-1.02, 6.12, 0)); q = L.lathe([(0, 0.2), (0.5, 0.17), (0.84, 0.04), (0.88, 0.0), (0.88, -0.05), (0, -0.05)], mat=M["white"], parent=lid, steps=80); q.location = (1.02, 0, 0); q.rotation_euler = (math.pi / 2, 0, 0); t_ = L.torus(0.26, 0.025, loc=(1.02, -0.27, 0), rot=(math.pi / 2, 0, 0), mat=M["steel"], parent=lid, seg=48); P.struts([((1.02 - 0.26, -0.27, 0), (1.02 + 0.26, -0.27, 0)), ((1.02, -0.27, -0.26), (1.02, -0.27, 0.26)), ((1.02, -0.27, 0), (1.02, -0.1, 0))], 0.02, M["steel"], "wh", lid)
    cols = [(0.03, 0.03, 0.035), (0.75, 0.73, 0.66), (0.7, 0.32, 0.04), (0.1, 0.2, 0.42), (0.45, 0.05, 0.04)]; cb = []
    for k in range(18):
        a = k * 2.4; r = 0.3 + 0.32 * ((k * 0.37) % 1); hx, hz = r * math.cos(a), r * math.sin(a) - 0.12; sx, sz = 1.28 * math.cos(a * 1.3 + 0.5), 1.25 * math.sin(a * 1.3 + 0.5); st = {}; T0 = 300 + k * 13
        fn = lambda u, f, hx=hx, hz=hz, sx=sx, sz=sz, T0=T0, a=a: (lambda k1, q: (sx + (hx - sx) * sm(u * 1.5) * (1 - 0.0 * k1) + k1 * ((0.5 * (1 if sx > 0 else -1) - hx * 0.7) * q + 0.16 * math.sin(f * 0.09 + u * 7) * q), 3.0 + (5.8 - 4.0 * k1 * (0.85 + 0.15 * math.sin(a))) * u, sz + (hz - sz) * sm(u * 1.5) + 0.06 * math.sin(u * 9 + a) + k1 * ((0.35 * (1 if sz > 0 else -1) - hz * 0.5) * q + 0.14 * math.cos(f * 0.08 + u * 6) * q)))(sm((f - T0) / 26), u * u)
        cb.append((P.tether(fn, L.principled(f"cb{k}", cols[k % 5], rough=0.5), 0.028 + 0.022 * ((k * 0.61) % 1), 26, f"cab{k}"), T0, (hx, hz)))
    sp = P.spray(260, L.principled("sk", (1, 0.7, 0.3), emit=(1, 0.6, 0.2), estr=22), rnd, 0.004, 0.012, 1); dust = P.spray(520, L.principled("du", (0.8, 0.78, 0.7), rough=0.8), rnd, 0.003, 0.011); pp = [(L.box(0.17, 0.003, 0.23, mat=M["suit"]), rnd.random(), rnd.random(), rnd.random()) for _ in range(12)]; al = P.point("al", (0.9, 4.4, 1.2), 0, (1, 0.05, 0.03), 0.12); L.sphere(0.07, loc=(0.9, 4.4, 1.36), mat=L.glow("ab", (1, 0.06, 0.03), 14), seg=20); mn = [P.point("m", (x, y, 1.25), 26, (1, 0.9, 0.74), 0.25) for x, y in ((-0.6, 1.4), (0.5, 3.4))]; cam = L.camera((0, 0, 0), (0, 0, 0), lens=22); P.portrait_lens(cam, s, 0.72)

    def update(f):
        t = f / 719.0; al.data.energy = 80 * max(0, math.sin(f * 0.17)) ** 2 * (1 if f < 640 else 0.25); fk = 0.25 if (f % 97) < 5 else 1; [setattr(l.data, "energy", 62 * fk) for l in mn]; [c(f) for c, _, _ in cb]
        cl = sm((f - 545) / 42) ** 1.4; lid.rotation_euler = (0, 0, -1.95 * (1 - cl)); suck = 1 - sm((f - 575) / 20)
        for i, (o, a, b, c, d) in enumerate(sp): _, T0, (hx, hz) = cb[i % 18]; u = (f - T0) / (20 + 22 * c); o.hide_render = not 0 < u < 1; th = a * 6.283; o.location = (hx + 0.7 * u * math.cos(th) * b, 5.4 - 1.6 * u * d, hz + 0.7 * u * math.sin(th) * b)
        for o, a, b, c, d in dust: u = (f * 0.007 * (0.5 + c) * (1 if suck > 0.5 else 0.12) + b) % 1; r = 1.3 * (1 - 0.6 * u); th = a * 6.283 + u * 2; o.location = (r * d * math.cos(th), 0.4 + 7.0 * u ** 1.5 * (1 if suck > 0.5 else 0.8), r * d * math.sin(th))
        for i, (o, a, b, c) in enumerate(pp): u = (f * 0.0062 * (0.6 + 0.5 * c) + b) % 1; o.location = ((1.0 - 0.8 * u) * math.cos(a * 6.28), 0.6 + 5.7 * u ** 1.6 * (1 if suck > 0.5 else 0.8), (1.0 - 0.8 * u) * math.sin(a * 6.28)); o.rotation_euler = (f * 0.07 * (a + 0.3), f * 0.05 * b, f * 0.06 * c); o.hide_render = suck < 0.3 and i > 5
        hj = 0.03 * math.exp(-max(0, f - 587) / 16) * math.sin(f * 2.7) if f > 587 else 0.004 * math.sin(f * 0.5); L.aim(cam, Vector((0.32 - 0.4 * t, 1.0 + 1.9 * sm(t), 0.2 + hj)), Vector((-0.05, 6.4, -0.05 + hj)))
    return P.at720(update, s)
