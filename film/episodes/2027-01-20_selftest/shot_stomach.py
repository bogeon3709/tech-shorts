"""위 속 (3장): 주름진 분홍 벽의 동굴, 아래엔 부글거리는 노란 위산. churn: 위산이 크게 출렁이고 튐 / sore: 벽이 붉게 부어오르고 나사 모양 세균이 우글거림. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def build(s):
    ch, so = s.get("churn"), s.get("sore"); P.reset(s); P.look(exposure=0.15, bloom=0.5); P.dark_world((0, 0, 0)); rnd = random.Random(12); NU, NV = 260, 200; vs = []
    for i in range(NU + 1):
        y = -3 + 17 * i / NU; cx = 1.4 * math.sin(y * 0.22); R0 = 3.0 + 0.5 * math.sin(y * 0.5)
        for j in range(NV): th = j * 6.28319 / NV; w = th * 11 + 1.6 * math.sin(y * 0.9 + th * 2) + 0.9 * math.sin(y * 2.1); f = abs(math.sin(w)) ** 0.6; r = R0 * (1 - 0.19 * (1 - f) - 0.035 * math.sin(y * 5 + 3 * th)); vs.append((cx + r * math.cos(th), y, r * math.sin(th) * 0.92))
    me = bpy.data.meshes.new("st"); me.from_pydata(vs, [], [(i * NV + j, i * NV + (j + 1) % NV, (i + 1) * NV + (j + 1) % NV, (i + 1) * NV + j) for i in range(NU) for j in range(NV)]); [setattr(p, "use_smooth", True) for p in me.polygons]
    wl = P.flesh("wall", (0.72, 0.2, 0.16) if not so else (0.62, 0.05, 0.035), (0.86, 0.42, 0.33) if not so else (0.82, 0.22, 0.12), 1.1, 0.5, 0.08, 0.28, 0.9, (1, 0.1, 0.04), 0.02 if not so else 0.05); me.materials.append(wl.m); o = bpy.data.objects.new("st", me); bpy.context.collection.objects.link(o)
    q = L.sphere(1, loc=(0.6, 13.6, 0), mat=wl.m, seg=48); q.scale = (3.4, 0.8, 3.2); P.point('far', (0.4, 11.4, 0.3), 150, (1, 0.45, 0.3), 0.5)
    n = 150; X, Y = np.meshgrid(np.linspace(-7, 7, n), np.linspace(-7, 7, n)); ac = L.principled("acid", (0.62, 0.6, 0.06), rough=0.06, transm=0.25, ior=1.33, coat=0.5, emit=(0.6, 0.62, 0.04), estr=0.12); pool, idx = P.heightfield(np.zeros((n, n), np.float32), 14, loc=(0, 5, -1.55), mat=ac); fb = P.fbm(n, 5, 4, 6)
    bb = P.spray(260, L.principled("bub", (0.85, 0.85, 0.3), rough=0.03, transm=0.7, ior=1.2), rnd, 0.03, 0.13, 3); dr = P.spray(500 if ch else 120, ac, rnd, 0.02, 0.09, 2); BG = []
    if so:
        A, Bf = P.bug_mesh(L.principled("bug", (0.35, 0.5, 0.12), rough=0.35, coat=0.6, emit=(0.4, 0.8, 0.1), estr=0.1), L.principled("bf", (0.6, 0.75, 0.3), rough=0.4), 2.6, 3.0, 0.3, 0.2)
        for k in range(230):
            i = rnd.randrange(20, NU - 60); j = rnd.randrange(NV) if rnd.random() < 0.6 else rnd.randrange(int(NV * 0.0), int(NV * 0.5)); v = Vector(vs[i * NV + j])
            if v.z < -1.3: continue
            ct = Vector((1.4 * math.sin(v.y * 0.22), v.y, 0)); nn = (ct - v).normalized(); tn = nn.cross(Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)))).normalized(); g = L.empty("bg"); a = P.inst(A, (0, 0, 0), 1, parent=g); b = P.inst(Bf, (0, 0, 0), 1, parent=g); q = rnd.uniform(0.07, 0.13); g.scale = (q, q, q); BG.append((g, a, b, v + nn * 0.1, tn, nn, rnd.uniform(0, 6)))
    P.spot((0, -2.4, 1.4), (0.8, 6, -0.6), 900, 85, (1, 0.9, 0.82), 0.3, 0.8); P.point("deep", (1.8, 9, 0.8), 260, (1, 0.5, 0.32), 0.6); P.point("glow", (0.5, 4, -1.2), 60, (0.9, 0.95, 0.2), 0.5); cam = L.camera((0, 0, 0), (0, 1, 0), lens=24, fstop=5, focus=4); P.portrait_lens(cam, s, 0.8)

    def update(f):
        t = f / 719.0; e = sm(t); am = 0.5 if ch else 0.09; H = am * (np.sin(X * 0.9 + f * 0.05) * np.cos(Y * 0.7 - f * 0.035) + 0.6 * np.sin(X * 1.9 - f * 0.08 + 2 * fb) + 0.5 * np.sin(Y * 2.3 + f * 0.07)) + 0.1 * fb + 0.02 * np.sin(X * 9 + f * 0.3) * np.sin(Y * 8 - f * 0.26); P.set_heights(pool, idx, H.astype(np.float32)); o.scale = (1 + (0.05 if ch else 0.015) * math.sin(f * 0.03), 1, 1 - (0.05 if ch else 0.015) * math.sin(f * 0.03))
        z = lambda x, y: -1.55 + float(H[int(np.clip((y - 5 + 7) / 14 * (n - 1), 0, n - 1)), int(np.clip((x + 7) / 14 * (n - 1), 0, n - 1))])
        for q, a, b, c, d in bb: x, y = (a - 0.5) * 6, 0.6 + b * 9; u = (f * 0.012 * (0.5 + c) + d) % 1; q.location = (x, y, z(x, y) - 0.08 + 0.1 * u); k = 0.03 + 0.11 * c; q.scale = (k * u, k * u, k * u * 0.8); q.hide_render = u > 0.94
        for q, a, b, c, d in dr: u = (f * 0.011 * (0.7 + c) + d) % 1; vz = (2.6 if ch else 1.3) * (0.5 + a); x, y = (a - 0.5) * 5 + (c - 0.5) * 2.5 * u, 1.2 + b * 8; q.location = (x, y, -1.6 + vz * 2 * u - 5.0 * u * u * (1 if ch else 0.6)); q.hide_render = u > 0.95
        for g, a, b, v, tn, nn, ph in BG: g.location = v + tn * 0.1 * math.sin(f * 0.02 + ph); g.rotation_euler = (tn + nn * (-0.35)).to_track_quat("X", "Z").to_euler(); g.rotation_euler.rotate_axis("X", f * 0.12 + ph)
        if so: wl.t.nodes["pb"].inputs["Emission Strength"].default_value = 0.05 + 0.05 * math.sin(f * 0.08)
        cp = Vector((-0.5 + 0.9 * e, -1.6 + 2.7 * e, 0.25 - 0.1 * e + (0.08 * math.sin(f * 0.05) if ch else 0))); tg = Vector((1.1, 6.5, -0.65)) if not so else Vector((1.6 - 0.2 * e, 5.4, 0.35)); L.aim(cam, cp, tg, 0.08 * math.sin(f * 0.03) if ch else 0); cam.data.dof.focus_distance = 3.6
    return P.at720(update, s)
