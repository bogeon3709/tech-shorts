"""엘리베이터 탈출 (1장): 좁은 수직 갱도, 철창 승강기에 광부들이 타고 위로 올라감. 아래에선 흙탕물이 차오름.
경고등이 돌고 물방울이 떨어짐. 카메라: 승강기 옆에 붙어 같이 올라가다 아래 물을 내려다봄. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def build(s):
    P.reset(s); P.look(exposure=0.9, bloom=0.7)
    rnd = random.Random(21); M = P.steel_set()
    w = P.NT("wd", "world"); bg = w.n("ShaderNodeBackground"); bg.inputs[0].default_value = (0.02, 0.03, 0.04, 1); w.l(bg.outputs[0], w.out.inputs[0])
    rk = P.ground_mat("rk", (0.4, 0.37, 0.35), (0.22, 0.19, 0.18), 0.5, 0.9, 0.4, 0.7).m
    tx = bpy.data.textures.new("n", "CLOUDS"); tx.noise_scale = 1.6; tx.noise_depth = 3
    for sx, sy, x, y in ((0.6, 9, -4.4, 0), (0.6, 9, 4.4, 0), (9, 0.6, 0, 4.4), (9, 0.6, 0, -4.4)):
        o = L.box(sx, sy, 90, loc=(x, y, 30), mat=rk); m = o.modifiers.new("s", "SUBSURF"); m.subdivision_type = "SIMPLE"; m.levels = m.render_levels = 6
        d = o.modifiers.new("d", "DISPLACE"); d.texture = tx; d.strength = 0.8; d.texture_coords = "GLOBAL"
    fr = []
    for z in range(-14, 74, 3):
        c = [(3.5, 3.5, z), (-3.5, 3.5, z), (-3.5, -3.5, z), (3.5, -3.5, z)]; fr += [(c[0], c[1]), (c[1], c[2]), (c[3], c[0])]
    fr += [((x, y, -15), (x, y, 75)) for x in (-3.5, 3.5) for y in (-3.5, 3.5)] + [((x, 1.9, -15), (x, 1.9, 75)) for x in (-1.9, 1.9)]
    P.struts(fr, 0.11, M["steel"], "frame")
    for z in range(-10, 74, 9):
        L.sphere(0.16, loc=(-3.2, 3.2, z), mat=L.glow("l", (1, 0.7, 0.35), 45), seg=12); P.point("l", (-2.9, 2.9, z), 420, (1, 0.7, 0.35), 0.2)
    cg = L.empty("cage"); W, HH = 1.75, 2.9
    e = []
    for z in (0, HH): c = [(W, W, z), (-W, W, z), (-W, -W, z), (W, -W, z)]; e += [(c[i], c[(i + 1) % 4]) for i in range(4)]
    e += [((x, y, 0), (x, y, HH)) for x in (-W, W) for y in (-W, W)] + [((x, y, 1.05), (x2, y2, 1.05)) for x, y, x2, y2 in ((W, W, -W, W), (-W, W, -W, -W), (-W, -W, W, -W), (W, -W, W, W))]
    P.struts(e, 0.06, M["yel"], "cage", cg); P.struts([((x * 0.25, -W, 0), (x * 0.25, -W, 1.05)) for x in range(-6, 7)], 0.018, M["yel"], "bars", cg, 1)
    L.box(3.6, 3.6, 0.14, loc=(0, 0, 0), mat=M["steel"], parent=cg); L.box(3.6, 3.6, 0.1, loc=(0, 0, HH), mat=M["steel"], parent=cg); L.cyl(0.07, 90, loc=(0, 0, HH + 45), mat=M["dark"], parent=cg, verts=10)
    hm = L.principled("hm", (0.95, 0.55, 0.04), rough=0.3); cols = [(0.06, 0.1, 0.2), (0.35, 0.16, 0.05), (0.09, 0.09, 0.08), (0.12, 0.16, 0.1)]
    for k in range(8):
        x, y = -1.15 + (k % 4) * 0.76, (-0.85 if k < 4 else 0.35) + rnd.uniform(-0.1, 0.1); h = rnd.uniform(1.68, 1.85)
        o = P.suit_person((x, y, 0.08), h, rnd.uniform(-0.6, 0.6), cols[k % 4], seed=k); o.parent = cg
        L.sphere(0.165, loc=(x, y, 0.08 + h * 0.955), scale=(1, 1.15, 0.8), mat=hm, parent=cg, seg=20)
        L.sphere(0.035, loc=(x, y - 0.19, 0.1 + h * 0.965), mat=L.glow("cl", (1, 0.97, 0.88), 60), parent=cg, seg=10)
    cl = P.point("cl", (0, 0, 2.7), 160, (1, 0.86, 0.66), 0.3); cl.parent = cg
    rl = P.point("alarm", (2.9, -2.9, 0), 900, (1, 0.04, 0.02), 0.2)
    wm = P.calm_water("mud", (0.12, 0.08, 0.045), 1.2, 0.9, 0.08, 0.3); wat, R, T = P.polar(50, 90, 0.05, 7, wm.m, "wat", 1.0)
    fo = L.principled("fo", (0.9, 0.87, 0.8), rough=0.4); sp = P.spray(800, fo, rnd, 0.012, 0.05)
    wl = P.point("wl", (0, 0, 0), 700, (1, 0.72, 0.4), 0.5)
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=22); P.portrait_lens(cam, s, 0.7)

    def update(f):
        t = f / 719.0; z = 2 + 42 * t + 0.03 * math.sin(f * 0.8); cg.location = (0, 0, z); lv = -4 + 40 * sm(t * 0.95 + 0.05) * 0.98
        lv = min(lv, z - 3.0); wat.location = (0, 0, lv); wl.location = (1, 1, lv + 2.2)
        P.set_polar(wat, R, T, 0.22 * np.sin(R * 2.2 - f * 0.3 + 2 * T) + 0.18 * np.sin(3 * T + f * 0.21) * np.minimum(R / 3, 1)); wm.t.nodes["mp"].inputs["Location"].default_value = (f * 0.02, f * 0.04, 0)
        rl.location.z = z + 4; rl.data.energy = 1500 * max(0, math.sin(f * 0.16)) ** 2
        for o, a, b, c, d in sp:
            if c < 0.55: u = (f * 0.03 * (0.7 + d) + b) % 1; o.location = (-3.6 + 7.2 * a, -3.6 + 7.2 * ((b * 7.3) % 1), z + 9 - 18 * u); o.scale = (0.012, 0.012, 0.09)
            else: u = (f * 0.045 * (0.7 + d) + b) % 1; r = 0.6 + 2.8 * a; th = b * 40; o.location = (math.cos(th) * r, math.sin(th) * r, lv + (0.5 + 2.2 * d) * 4 * u * (1 - u))
        k = sm((t - 0.45) / 0.35); a = -1.35 + 0.35 * t
        c1 = Vector((3.2 * math.cos(a), 3.4 * math.sin(a), z + 1.9)); c2 = Vector((2.6, -2.9, z + 5.6)); L.aim(cam, c1.lerp(c2, k), Vector((0, 0.2, z + 1.35)).lerp(Vector((-0.2, 0.4, z - 1.8)), k))
    return P.at720(update, s)
