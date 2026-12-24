"""티오아세톤 플라스크 (훅·1장): 옛 실험실, 둥근 플라스크 속 주황 액체가 일렁이고 누런 김이 흘러나옴. cork: 작은 병뚜껑이 튀어 오르고(150) 김이 확 퍼짐. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def build(s):
    ck = s.get("cork"); P.reset(s); P.look(exposure=0.15, bloom=0.5); P.dark_world((0.01, 0.012, 0.012)); M = P.smats(); P.lab(M); gl = L.principled("gls", (0.96, 0.99, 1), rough=0.01, transm=1.0, ior=1.25); lq = L.principled("liq", (0.85, 0.24, 0.02), rough=0.08, coat=0.8, emit=(1, 0.3, 0.02), estr=0.12)
    if ck: pr = [(0, 0.004), (0.115, 0.004), (0.12, 0.02), (0.12, 0.2), (0.05, 0.27), (0.045, 0.35), (0.055, 0.355)]; nk = 0.355; lv = 0.14; R = 0.112
    else: pr = [(0, 0.004)] + [(0.215 * math.sin(a), 0.215 - 0.215 * math.cos(a) + 0.004) for a in np.linspace(0.3, 2.86, 22)] + [(0.058, 0.6), (0.072, 0.61)]; nk = 0.61; lv = 0.2; R = 0.2
    g = L.lathe(pr, mat=gl, steps=96); g.visible_shadow = False; n = 40; body = L.lathe([(0, 0.012)] + ([(R - 0.004, 0.012), (R, 0.016), (R, lv - 0.004), (R - 0.004, lv)] if ck else [(0.205 * math.sin(a), 0.219 - 0.205 * math.cos(a)) for a in np.linspace(0.2, 1.5, 14)]) + [(0, lv + (0.004 if ck else 0.0))], mat=lq, steps=72)
    if not ck: L.torus(0.13, 0.02, loc=(0, 0, 0.012), mat=L.principled("cork", (0.4, 0.24, 0.1), rough=0.9), seg=48)
    co = L.cyl(0.043, 0.08, loc=(0, 0, nk), mat=L.add_bump(L.principled("ck", (0.45, 0.28, 0.13), rough=0.9), "noise", 40, 0.6, 0.004), verts=32, bevel=0.008) if ck else None; bb = P.spray(70, L.principled("bb", (1, 0.55, 0.15), rough=0.05, transm=0.4), random.Random(3), 0.004, 0.011, 2)
    vm = P.fume("fm", (0.78, 0.66, 0.1), 2.6, 6.0, 0.5); V = [L.sphere(1, mat=vm.m, seg=18) for _ in range(4)]; [setattr(o, "visible_shadow", False) for o in V]; L.area("k", (-1.4, -1.6, 1.8), (0, 0, 0.3), 42, 0.8, (1, 0.86, 0.66)); L.area("r", (1.5, 1.2, 1.2), (0, 0, 0.3), 55, 0.8, (0.45, 0.75, 1)); P.point("cn", (0.9, 0.9, 0.7), 14, (1, 0.6, 0.25), 0.05); cam = L.camera((0, 0, 0), (0, 0, 0), lens=48, fstop=2.8, focus=1.6); P.portrait_lens(cam, s, 0.72)

    def update(f):
        c_ = bpy.context.scene.cycles; c_.transmission_bounces = 6; c_.max_bounces = 7; c_.glossy_bounces = 3; t = f / 719.0; e = sm(t); vm.t.nodes["mp"].inputs["Location"].default_value = (0, f * 0.004, -f * 0.012)
        for o, a, b, c, d in bb: u = (f * 0.009 * (0.6 + a) + b) % 1; r = R * 0.85 * math.sqrt(c); o.location = (r * math.cos(d * 6.28), r * math.sin(d * 6.28), 0.03 + (lv - 0.03) * u)
        q = max(0.0, f - 150) / 24.0
        if ck:
            j = 0.004 * math.sin(f * 1.7) * sm((f - 60) / 80) * (q == 0); co.location = (j + 0.35 * q, -0.1 * q, max(0.045, nk + (2.6 * q - 2.45 * q * q))); co.rotation_euler = (4 * min(q, 1.2), 6 * min(q, 1.2), 0) if q else (0, j * 4, 0)
        for i, o in enumerate(V):
            u = (sm((f - 150 - i * 24) / 260) if ck else 1.0); o.hide_render = u < 0.03
            if ck: w = i / 3; a = i * 1.1; o.location = (0.28 * w * u * math.cos(a), 0.28 * w * u * math.sin(a), nk + 0.05 + 0.42 * w * u); k = 0.05 + 0.24 * u * (0.5 + 0.5 * w); o.scale = (k, k, k * 0.9)
            else: v = (f / 500 + i / 4) % 1; o.location = (0.05 * math.sin(i * 2 + f * 0.01) + 0.16 * v * v, 0, nk + 0.02 + 0.75 * v); k = 0.05 + 0.2 * v; o.scale = (k, k, 0.12 + 0.12 * v)
        a = -1.95 + 0.75 * e; D = 1.95 - 0.5 * e; tg = Vector((0.02, 0, (0.3 if ck else 0.36) + 0.06 * e)); cp = tg + Vector((D * math.cos(a), D * math.sin(a), 0.2 - 0.05 * e)); L.aim(cam, cp, tg); cam.data.dof.focus_distance = D - 0.1
    return P.at720(update, s)
