"""5억 년 (3장): 우주 앞에 선 커다란 모래시계. 붉게 빛나는 알갱이가 하나씩 천천히 떨어지고, 아래에는 겨우 몇 알. 뒤에서 별들이 빠르게 돎. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def build(s):
    P.reset(s); P.look(exposure=0.1, bloom=0.8); P.space_world(bg=(0.002, 0.003, 0.008), stars=False); rnd = random.Random(3); st = P.spray(1500, L.glow("st", (0.85, 0.92, 1), 6), rnd, 0.02, 0.06, 1); ST = [(o, Vector((a - 0.5, b - 0.5, c - 0.5)).normalized() * (34 + 10 * d)) for o, a, b, c, d in st]; au = L.principled("br", (0.8, 0.5, 0.18), metal=1, rough=0.2); wd = L.add_bump(L.principled("wd", (0.2, 0.08, 0.035), rough=0.35, coat=0.6), "noise", 5, 0.3, 0.02); pr = [(0.72 * math.sqrt(max(0, 1 - ((abs(z) - 0.62) / 0.6) ** 2)) if abs(z) > 0.62 else 0.055 + 0.665 * sm(abs(z) / 0.62) , z) for z in np.linspace(-1.2, 1.2, 60)]; gl = L.lathe(pr, mat=L.principled("gls", (0.97, 0.99, 1), rough=0.01, transm=1, ior=1.12), steps=96); gl.visible_shadow = False
    for z in (-1, 1): L.cyl(0.95, 0.12, loc=(0, 0, z * 1.3), mat=wd, verts=96, bevel=0.04); L.torus(0.9, 0.03, loc=(0, 0, z * 1.235), mat=au, seg=96)
    for k in range(4): a = k * 1.571 + 0.785; L.lathe([(0.035, -1.25), (0.05, -0.9), (0.03, -0.5), (0.055, 0), (0.03, 0.5), (0.05, 0.9), (0.035, 1.25)], mat=au, loc=(0.82 * math.cos(a), 0.82 * math.sin(a), 0), steps=32)
    gm = L.glow("gr", (1, 0.28, 0.1), 12); DR = [L.sphere(0.022, mat=gm, seg=20) for _ in range(9)]; RS = [Vector((rnd.uniform(-0.2, 0.2), rnd.uniform(-0.2, 0.2), -1.17)) for _ in DR]; lt = P.point("g", (0, 0, 0), 6, (1, 0.35, 0.15), 0.04); L.area("k", (-3, -4, 3), (0, 0, 0), 420, 1.8, (1, 0.92, 0.82)); L.area("r", (3.5, 2.5, 1), (0, 0, 0), 420, 1.8, (0.45, 0.65, 1)); cam = L.camera((0, 0, 0), (0, 0, 0), lens=46); P.portrait_lens(cam, s, 0.75)

    def update(f):
        c_ = bpy.context.scene.cycles; c_.transmission_bounces = 8; c_.max_bounces = 9; t = f / 719.0; e = sm(t); an = f * 0.006 + 2.2 * e; ca, sa = math.cos(an), math.sin(an); act = None
        for o, p in ST: x = p.x * ca - p.z * sa; z = p.x * sa + p.z * ca; o.location = (x, abs(p.y) + 14, z)
        for i, (o, r) in enumerate(zip(DR, RS)):
            u = (f - (20 + i * 78)) / 60.0
            if u < 0: o.location = (0.02 * math.sin(i * 3), 0.02 * math.cos(i * 5), 0.08 + 0.05 * i)
            elif u < 1: o.location = (r.x * u * u, r.y * u * u, 0.08 - 1.25 * u * u); act = o.location.copy()
            else: o.location = r
        lt.location = act if act else Vector((0, 0, 0.1)); a = -1.95 + 0.75 * e; R = 5.2 - 1.0 * e; L.aim(cam, Vector((R * math.cos(a), R * math.sin(a), 0.35)), Vector((0, 0, -0.05)))
    return P.at720(update, s)
