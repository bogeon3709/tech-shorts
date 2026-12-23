"""실험실 (3장): 밤의 화학 실험실, 유리문 달린 배기 후드 앞에서 실험복·보안경·장갑 차림의 사람이 뒤돌아 일함. empty: 아무도 없고 의자에 실험복만 걸린 채 불이 하나씩 꺼짐 / rule: 불이 켜지고, 앞에 두꺼운 새 장갑과 보호구가 빛을 받음. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def build(s):
    em, ru = s.get("empty"), s.get("rule"); P.reset(s); P.look(exposure=0.15, bloom=0.5); P.dark_world((0.006, 0.009, 0.014)); M = P.smats(); wh = L.principled("wht", (0.7, 0.72, 0.74), rough=0.4); fl = L.principled("flr", (0.1, 0.12, 0.13), rough=0.14, coat=0.4); L.box(9, 9, 0.1, loc=(0, 0, -0.05), mat=fl); L.box(9, 0.1, 3.4, loc=(0, 3.0, 1.7), mat=P.concrete("w", (0.3, 0.36, 0.38), 0.4, 0.15).m); L.box(0.1, 9, 3.4, loc=(-4, 0, 1.7), mat=P.concrete("w2", (0.26, 0.31, 0.33), 0.4, 0.15).m); L.box(9, 9, 0.1, loc=(0, 0, 3.4), mat=wh)
    for x in (-1.6, 0.6): L.box(2.0, 0.95, 0.9, loc=(x, 2.45, 0.45), mat=wh, bevel=0.02); L.box(2.06, 1.0, 0.05, loc=(x, 2.43, 0.92), mat=M["dark"]); L.box(2.0, 0.05, 1.7, loc=(x, 2.9, 1.8), mat=wh); [L.box(0.08, 0.95, 1.7, loc=(x + sx * 0.97, 2.45, 1.8), mat=wh) for sx in (-1, 1)]; L.box(2.02, 0.95, 0.5, loc=(x, 2.45, 2.85), mat=wh, bevel=0.02); L.box(1.85, 0.02, 0.75, loc=(x, 1.98, 2.2), mat=L.principled("sash", (0.75, 0.9, 0.95), rough=0.03, transm=0.95, ior=1.1)); L.box(1.85, 0.05, 0.06, loc=(x, 1.98, 1.82), mat=M["steel"])
    lts = [L.area(f"h{x}", (x, 2.4, 2.58), (x, 2.4, 1), 26, 1.4, (0.85, 0.95, 1), size_y=0.3) for x in (-1.6, 0.6)]; gm = L.glow("tube", (0.85, 0.95, 1), 5); [L.box(1.4, 0.08, 0.03, loc=(x, 2.3, 2.59), mat=gm) for x in (-1.6, 0.6)]; rnd = random.Random(4); cs = [L.principled(f"b{k}", c, rough=0.06, coat=0.7) for k, c in enumerate(((0.35, 0.15, 0.03), (0.06, 0.2, 0.3), (0.6, 0.62, 0.6), (0.4, 0.06, 0.05)))]
    for x in (-1.6, 0.6):
        for k in range(9): h = rnd.uniform(0.12, 0.28); r = rnd.uniform(0.035, 0.07); L.lathe([(0, 0), (r, 0), (r, h * 0.65), (r * 0.4, h * 0.82), (r * 0.4, h), (0, h)], mat=rnd.choice(cs), loc=(x - 0.8 + k * 0.2, 2.7 + rnd.uniform(-0.08, 0.05), 0.945), steps=28)
    ce = [L.area(f"c{k}", (x, y, 3.3), (x, y, 0), 45, 1.2, (0.9, 0.96, 1), size_y=0.25) for k, (x, y) in enumerate(((-1.8, 0.4), (1.4, 0.4), (-0.2, -2.0)))]; cg = [L.box(1.25, 0.25, 0.03, loc=(x, y, 3.33), mat=L.glow(f"cg{k}", (0.9, 0.96, 1), 4)) for k, (x, y) in enumerate(((-1.8, 0.4), (1.4, 0.4), (-0.2, -2.0)))]; g = None
    if em:
        st = L.empty("st", (0.1, 0.7, 0)); L.cyl(0.2, 0.05, loc=(0, 0, 0.6), mat=M["dark"], parent=st, verts=40, bevel=0.02); L.cyl(0.03, 0.55, loc=(0, 0, 0.32), mat=M["steel"], parent=st); P.struts([((0, 0, 0.06), (0.26 * math.cos(a), 0.26 * math.sin(a), 0.02)) for a in np.arange(5) * 1.2566] + [((0, 0.17, 0.6), (0, 0.22, 1.05))], 0.018, M["steel"], "lg", st); L.box(0.4, 0.05, 0.34, loc=(0, 0.23, 1.0), mat=M["dark"], parent=st, bevel=0.03); ct = P.cloth("ct", (0.8, 0.82, 0.85)); q = L.lathe([(0.16, 1.2), (0.21, 1.1), (0.23, 0.7), (0.27, 0.25)], mat=ct, parent=st, steps=48, thickness=0.01); q.location = (0, 0.23, 0); q.scale = (1, 0.42, 1); [L.curve_tube([(sx * 0.19, 0.23, 1.13), (sx * 0.27, 0.2, 0.95), (sx * 0.29, 0.14, 0.62)], radius=0.05, mat=ct, parent=st) for sx in (-1, 1)]; [setattr(L.torus(0.045, 0.012, loc=(sx * 0.055, -0.02, 0.645), mat=M["dark"], parent=st, seg=32), "scale", (1.1, 0.8, 1)) for sx in (-1, 1)]
    elif ru:
        L.box(1.9, 0.7, 0.06, loc=(-0.1, -0.7, 0.85), mat=wh, bevel=0.02); [L.box(0.06, 0.06, 0.85, loc=(-0.1 + a, -0.7 + b, 0.42), mat=M["steel"]) for a in (-0.85, 0.85) for b in (-0.28, 0.28)]; gc = (L.principled("g1", (0.02, 0.18, 0.16), rough=0.4, coat=0.4), L.principled("g2", (0.6, 0.62, 0.66), metal=0.7, rough=0.28)); EE = lambda c, r, z=(1, 1, 1): dict(type="ELLIPSOID", co=c, r=r, size=z)
        for i, x in enumerate((-0.6, 0.35)): els = [EE((a * 0.035, 0, 0.2 + b * 0.045), 0.075, (1, 0.6, 1)) for a in (-1, 0, 1) for b in range(3)] + [EE(((k - 1.5) * 0.036 * (1 + 0.5 * u), 0, 0.31 + (0.13 - 0.018 * abs(k - 1.4)) * u), 0.033) for k in range(4) for u in np.linspace(0, 1, 7)] + [EE((-0.06 - 0.055 * u, -0.01, 0.22 + 0.07 * u), 0.036) for u in np.linspace(0, 1, 5)] + [EE((0, 0, 0.02 + 0.035 * k), 0.082, (1, 0.8, 1)) for k in range(6)]; h = L.metaball_mesh("gl", els, resolution=0.008, threshold=0.5, mat=gc[i]); h.location = (x, -0.72, 0.9); h.scale = (1.25,) * 3
        dk = M["dark"]; lens = L.principled("lens", (0.12, 0.3, 0.36), rough=0.04, metal=0.3, coat=1); [setattr(L.torus(0.085, 0.022, loc=(-0.12 + sx * 0.095, -0.82, 0.985), rot=(1.35, 0, 0), mat=dk, seg=48), "scale", (1.05, 0.8, 1)) for sx in (-1, 1)]; [setattr(L.sphere(1, loc=(-0.12 + sx * 0.095, -0.82, 0.985), mat=lens, seg=40), "scale", (0.085, 0.02, 0.066)) for sx in (-1, 1)]; L.curve_tube([(-0.3, -0.8, 0.98), (-0.36, -0.6, 0.93), (-0.12, -0.5, 0.91), (0.12, -0.6, 0.93), (0.06, -0.8, 0.98)], radius=0.012, flat=(0.02, 0.006), mat=dk); L.area("sp", (-1.0, -2.6, 2.6), (-0.1, -0.7, 1.0), 40, 0.6, (1, 0.93, 0.84))
    else:
        g, J = P.coatman(M, "cap"); g.location = (0.55, 1.42, 0.95); g.rotation_euler = (0, 0, math.pi); L.lathe([(0, 0), (0.014, 0), (0.014, 0.13), (0, 0.13)], mat=cs[1], loc=(0.5, 2.18, 0.945), steps=24)
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=32, fstop=4, focus=3); P.portrait_lens(cam, s, 0.7)

    def update(f):
        t = f / 719.0; e = sm(t); hum = 1 + 0.02 * math.sin(f * 0.8)
        for i, (a, b) in enumerate(zip(ce, cg)):
            k = 1.0 if not (em or ru) else (1 - (f > 130 + i * 120)) if em else sm((f - 40 - 60 * i) / 12); k = k if not em else (k if not 0 < f - (118 + i * 120) < 12 else (f % 3 > 0) * 0.7); a.data.energy = 45 * k * hum; b.data.materials[0].node_tree.nodes["Emission"].inputs["Strength"].default_value = 0.05 + 4 * k
        for i, a in enumerate(lts): a.data.energy = 26 * hum * (1 if not em or i == 1 else (1 - sm((f - 430) / 30)))
        if g: P.pose(J, sl=(-0.95 + 0.04 * math.sin(f * 0.03), 0, 0.22), el=(-0.75, 0, 0.35), sr=(-0.9, 0, -0.25), er=(-0.85 + 0.06 * math.sin(f * 0.045), 0, -0.3), neck=(-0.42 + 0.03 * math.sin(f * 0.02), 0, 0.12 * math.sin(f * 0.017)), hl=(0, 0.04, 0), hr=(0, -0.04, 0)); cp = Vector((-1.9 + 0.9 * e, -0.7 + 0.55 * e, 1.75 - 0.1 * e)); tg = Vector((0.5, 1.75, 1.25))
        elif em: cp = Vector((1.3 - 0.7 * e, -2.4 + 0.7 * e, 1.4)); tg = Vector((0.05, 0.9, 0.95))
        else: cp = Vector((-1.0 + 0.9 * e, -2.75 + 0.45 * e, 1.5 - 0.15 * e)); tg = Vector((-0.12, -0.7, 1.12))
        L.aim(cam, cp, tg); cam.data.dof.focus_distance = (cp - tg).length
    return P.at720(update, s)
