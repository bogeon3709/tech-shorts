"""파이프가 끊어짐 (3장): 어두운 구멍 단면, 긴 드릴 파이프가 비틀리다(0~230) 불꽃을 튀기며 뚝 끊어져 아래 토막이 떨어짐.
카메라: 옆에서 끊어지는 자리를 크게 → 떨어지는 토막을 따라 내려감. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def build(s):
    P.reset(s); P.look(exposure=0.6, bloom=0.8); rnd = random.Random(88)
    w = P.NT("wd", "world"); bg = w.n("ShaderNodeBackground"); bg.inputs[0].default_value = (0.05, 0.06, 0.08, 1); w.l(bg.outputs[0], w.out.inputs[0])
    rk = P.ground_mat("rk", (0.5, 0.3, 0.24), (0.24, 0.16, 0.14), 0.7, 1.0, 0.25, 0.8).m; nz, na = 420, 70; zz = np.linspace(12, -46, nz); th = np.linspace(-0.25, math.pi + 0.25, na); Z, T = np.meshgrid(zz, th, indexing="ij"); R = 2.5 + 0.2 * np.sin(3 * T + 1.3 * Z) + 0.16 * np.sin(7 * T - 2.1 * Z) + 0.1 * np.sin(13 * T + 4.1 * Z); i = np.arange(nz - 1)[:, None] * na; j = np.arange(na - 1)[None, :]; F_ = np.stack([i + j, i + j + 1, i + na + j + 1, i + na + j], -1).reshape(-1, 4)
    me = bpy.data.meshes.new("w"); me.from_pydata(np.stack([R * np.cos(T), R * np.sin(T), Z], -1).reshape(-1, 3).tolist(), [], F_.tolist()); [setattr(p, "use_smooth", True) for p in me.polygons]; me.materials.append(rk); bpy.context.collection.objects.link(bpy.data.objects.new("w", me))
    [L.box(26, 4.2, 70, loc=(x, 1.65, -16), mat=rk) for x in (-15.55, 15.55)]
    st = P.rusty("st", (0.55, 0.56, 0.58), 0.25, 1.4, 0.9); hot = L.principled("hot", (0.8, 0.2, 0.05), emit=(1, 0.35, 0.06), estr=0.0); hb = hot.node_tree.nodes["Principled BSDF"]; up, dn = L.empty("up"), L.empty("dn")
    for g, z0, sg in ((up, 0, 1), (dn, 0, -1)):
        L.cyl(0.52, 22, loc=(0, 0, sg * 11.35), mat=st, parent=g, verts=56); [L.cyl(0.68, 1.5, loc=(0, 0, sg * (4.2 + k * 6)), mat=st, parent=g, verts=56, bevel=0.1) for k in range(3)]
        n = 56; v = []; jag = [0.05 + 0.33 * abs(math.sin(q * 1.9)) * rnd.uniform(0.5, 1) for q in range(n)]
        for r in (0.52, 0.4): v += [(r * math.cos(q * 6.283 / n), r * math.sin(q * 6.283 / n), sg * 0.4) for q in range(n)] + [(r * math.cos(q * 6.283 / n), r * math.sin(q * 6.283 / n), sg * (0.4 - jag[q])) for q in range(n)]
        f_ = [(q, (q + 1) % n, n + (q + 1) % n, n + q) for q in range(n)] + [(2 * n + q, 2 * n + (q + 1) % n, 3 * n + (q + 1) % n, 3 * n + q) for q in range(n)] + [(n + q, n + (q + 1) % n, 3 * n + (q + 1) % n, 3 * n + q) for q in range(n)]; m2 = bpy.data.meshes.new("jag"); m2.from_pydata(v, [], f_); m2.materials.append(hot); o = bpy.data.objects.new("jag", m2); bpy.context.collection.objects.link(o); o.parent = g
    nk = L.cyl(0.5, 0.9, mat=hot, verts=56); sp = P.spray(1500, L.principled("spk", (1, 0.6, 0.2), emit=(1, 0.55, 0.16), estr=18), rnd, 0.005, 0.018); fr = P.spray(160, st, rnd, 0.015, 0.06)
    fl = P.point("fl", (0, -1.3, 0), 0, (1, 0.6, 0.25), 0.4); K = [P.point("k", (-1.9, -2.6, 4), 420, (1, 0.8, 0.6), 0.6), P.point("k", (2.0, -2.2, -5), 300, (0.5, 0.7, 1), 0.6)]; cam = L.camera((0, 0, 0), (0, 0, 0), lens=30); P.portrait_lens(cam, s, 0.7); T0 = 230

    def update(f):
        d = f - T0; pre = sm(f / T0); tw = f * 0.05 * (1 - 0.8 * pre); jit = 0.03 * pre * math.sin(f * 2.3) if d < 0 else 0; up.rotation_euler = (0, 0, tw if d < 0 else tw + 0.3); up.location = (jit, 0, 0.5 * (1 - math.exp(-max(d, 0) / 10)) * (1 + 0.3 * math.sin(d * 0.35) * math.exp(-max(d, 0) / 45)))
        q = max(d, 0) / 24.0; fall = min(19.0, 0.5 * 1.35 * q * q); dn.location = (jit + 0.35 * sm(d / 200), 0.2 * sm(d / 200), -fall); dn.rotation_euler = (0.03 * sm(d / 160), 0.075 * sm(d / 200), -0.2 * pre - 0.02 * max(d, 0))
        nk.hide_render = d >= 0; nk.scale = (1 - 0.16 * pre, 1 - 0.16 * pre, 1); nk.location = (jit, 0, 0); hb.inputs["Emission Strength"].default_value = 4 * pre ** 3 if d < 0 else 4 * math.exp(-d / 150); fl.data.energy = 260 * pre ** 3 if d < 0 else 1300 * math.exp(-d / 9) + 260 * math.exp(-d / 120)
        for i, (o, a, b, c, e) in enumerate(sp + fr):
            if i < 250: u = (f * 0.03 + b) % 1; v = 2 + 3 * c; o.hide_render = not (60 < f < T0) or a > pre
            else: u = d / (40.0 + 60 * c); v = 3 + 7 * c; o.hide_render = not 0 <= u <= 1
            t = u * (40.0 + 60 * c) / 24.0 if i >= 250 else u; an = a * 6.283; rr = min(2.3, 0.5 + v * t * 0.8); o.location = (rr * math.cos(an), -abs(rr * math.sin(an)) * 0.9 if i % 3 else rr * abs(math.sin(an)), (e - 0.4) * v * 1.4 * t - 3.0 * t * t)
        t = f / 719.0; k = sm((f - 250) / 95); sh = 0.05 * math.sin(f * 2.9) * math.exp(-max(0, d) / 40) if d >= 0 else 0.008 * math.sin(f * 2.1) * pre; cz = -k * fall; cam.data.lens = 30; L.aim(cam, Vector((-1.7 + 2.2 * t + sh, -5.2 - 1.6 * k, 1.0 + cz + 2.4 * k + sh)), Vector((0, 0, cz))); K[0].location.z = 4 + cz; K[1].location.z = -5 + cz * 0.8
    return P.at720(update, s)
