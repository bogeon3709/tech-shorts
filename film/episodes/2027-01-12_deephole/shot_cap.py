"""녹슨 뚜껑 (3장 끝): 폐허가 된 시추장, 눈과 콘크리트 부스러기 사이 볼트로 조인 녹슨 쇠뚜껑(지름 약 23cm짜리 관). 무너진 벽과 철골.
카메라: 낮은 자리에서 뚜껑으로 천천히 다가가 바로 위에서 내려다봄. 0~719. 단위 m."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def build(s):
    P.reset(s); P.look(exposure=0.25, bloom=0.3); rnd = random.Random(19)
    P.day_sky(elev=14, rot=100, strength=0.14, haze=2.0); P.sun(direction=Vector((-0.75, 0.4, -0.38)).normalized(), energy=4.0, angle=1.0, color=(1, 0.86, 0.7))
    rs = P.rusty("rust", (0.3, 0.12, 0.05), 0.9, 9, 0.5); r2 = P.rusty("rust2", (0.34, 0.33, 0.31), 0.6, 2.0, 0.5); con = P.ground_mat("con", (0.42, 0.4, 0.37), (0.28, 0.26, 0.24), 1.2, 0.7, 0.03, 0.9).m; sn = L.add_bump(L.principled("sn", (0.88, 0.92, 0.98), rough=0.75), "noise", 9, 0.4, 0.02)
    n = 300; H = (0.55 * P.fbm(n, 8, 4, 7) - 0.03).astype(np.float32); xs = np.linspace(-9, 9, n); X, Y = np.meshgrid(xs, xs); H -= (0.4 * np.exp(-(np.hypot(X, Y) / 1.3) ** 2)).astype(np.float32); P.heightfield(H, 18, mat=sn, name="snow"); L.box(200, 200, 0.2, loc=(0, 0, -0.35), mat=sn); L.box(15, 15, 0.2, loc=(0, 0, -0.1), mat=con)
    L.cyl(0.17, 0.5, loc=(0, 0, 0.15), mat=rs, verts=48); L.cyl(0.27, 0.05, loc=(0, 0, 0.36), mat=rs, verts=64, bevel=0.006); L.cyl(0.25, 0.05, loc=(0, 0, 0.415), mat=rs, verts=64, bevel=0.008); L.cyl(0.09, 0.05, loc=(0, 0, 0.46), mat=rs, verts=32, bevel=0.006)
    for k in range(12): a = k * math.pi / 6; p = (0.215 * math.cos(a), 0.215 * math.sin(a)); L.cyl(0.021, 0.035, loc=(*p, 0.455), rot=(0, 0, rnd.random()), mat=rs, verts=6, bevel=0.002); L.cyl(0.011, 0.07, loc=(*p, 0.465), mat=rs, verts=12)
    tx = bpy.data.textures.new("c", "CLOUDS"); tx.noise_scale = 0.3
    for k in range(150):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(0.6, 7); q = rnd.uniform(0.03, 0.22) * (1 + 0.1 * r); o = L.box(q, q * rnd.uniform(0.6, 1.6), q * rnd.uniform(0.3, 0.9), loc=(r * math.cos(a), r * math.sin(a), 0.03 + 0.2 * q), rot=(rnd.uniform(-0.6, 0.6), rnd.uniform(-0.6, 0.6), a), mat=con if k % 5 else r2, bevel=0.008)
    ST = []
    for k in range(9): a = rnd.uniform(0.3, 2.9); r = rnd.uniform(3, 7.5); p = Vector((r * math.cos(a), r * math.sin(a), 0)); ST.append((p, p + Vector((rnd.uniform(-1.6, 1.6), rnd.uniform(-1, 1), rnd.uniform(1.2, 4.2)))))
    P.struts(ST, 0.06, r2, "beams")
    for x, y, w, h, r in ((-4.6, 6.5, 4.6, 3.2, 0.1), (1.0, 7.6, 3.2, 1.9, -0.08), (6.2, 5.6, 3.6, 3.8, -0.6)):
        o = L.box(w, 0.35, h, loc=(x, y, h / 2), rot=(0.03, 0.02, r), mat=con); m = o.modifiers.new("s", "SUBSURF"); m.subdivision_type = "SIMPLE"; m.levels = m.render_levels = 5; d = o.modifiers.new("d", "DISPLACE"); d.texture = tx; d.strength = 0.16; d.texture_coords = "GLOBAL"
    P.derrick(16, 6, 3.4, 4, r2, None, 0.12).location = (-13, 25, 0); L.box(18, 9, 7, loc=(13, 27, 3.5), mat=con)
    fl = P.snowflakes(500, 3.0, rnd); [setattr(o, "scale", [v * 0.22 for v in o.scale]) for o, _, _ in fl]
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=32, fstop=4, focus=2); cam.data.clip_end = 5000; P.portrait_lens(cam, s, 0.75)

    def update(f):
        t = f / 719.0; k = sm(t); a = -1.9 + 0.75 * t; r = 2.7 - 1.9 * k; cp = Vector((r * math.cos(a), r * math.sin(a), 0.75 + 0.5 * k)); tg = Vector((0, 0, 0.5 - 0.1 * k)); L.aim(cam, cp, tg); cam.data.dof.focus_distance = (cp - tg).length; P.move_flakes(fl, 3.0, f, cp, (0.012, 0.006), 0.008)
    return P.at720(update, s)
