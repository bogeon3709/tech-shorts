"""지옥의 문 구덩이 (crater·descent 공용): 밤 사막, 지름 70m 깊이 30m, 바닥·벽에 불꽃 수백 개."""
import math, random
import parts as P
from parts import sm, L, Vector, np, bpy


def make(rnd, nf=430, stars=True, clear=None):
    w = P.NT("ns", "world"); tc = w.n("ShaderNodeTexCoord"); sp = w.n("ShaderNodeSeparateXYZ"); w.l(tc.outputs["Generated"], sp.inputs[0])
    g = P.mixc(w, w.mr(sp.outputs["Z"], 0.0, 0.45), (0.3, 0.15, 0.17), (0.02, 0.035, 0.12)); vo = w.n("ShaderNodeTexVoronoi", Scale=300.0); w.l(tc.outputs["Generated"], vo.inputs["Vector"])
    st = w.math("MULTIPLY", w.math("POWER", w.mr(vo.outputs["Distance"], 0.0, 0.05, 1.0, 0.0), 3.0), w.math("GREATER_THAN", vo.outputs["Color"], 0.55)); ad = w.n("ShaderNodeMix", _data_type="RGBA", _blend_type="ADD"); w.l(w.math("MULTIPLY", st, 2.5), ad.inputs[0]); w.l(g, ad.inputs[6]); ad.inputs[7].default_value = (1, 1, 1, 1)
    bg = w.n("ShaderNodeBackground"); w.l(ad.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = 1.0; w.l(bg.outputs[0], w.out.inputs[0])
    n, size = 520, 320.0; xs = np.linspace(-size / 2, size / 2, n); X, Y = np.meshgrid(xs, xs); r = np.hypot(X, Y); th = np.arctan2(Y, X); a = P.fbm(n, 8, 5, 8); b = P.fbm(n, 6, 9, 40)
    R0 = 35 + 5.5 * a + 1.6 * np.sin(5 * th + 1) + 2.2 * b; wall = np.clip((R0 - r) / 7.5, 0, 1); H = -30 * wall ** 0.6 + 5.5 * np.clip((R0 - 9 - r) / 22, 0, 1) * (-1) + 2.5 * b * wall + 2.0 * a * (1 - wall) + 1.0 * np.exp(-((r - R0 - 2) / 3.5) ** 2) + 5.5 * wall * a + 1.5 * wall * np.abs(b)
    H = H.astype(np.float32); m = P.ground_mat("sand", (0.36, 0.22, 0.13), (0.19, 0.12, 0.08), 0.22, 1.0, 0.9)
    P.heightfield(H, size, mat=m.m, name="pit"); P.heightfield((3.0 * P.fbm(160, 5, 3, 10) - 1.2).astype(np.float32), 6000, (0, 0, -2.2), m.m, "far").__class__
    far = bpy.data.objects["far"]; hv = far.data.vertices
    for v in hv:
        if abs(v.co.x) < 150 and abs(v.co.y) < 150: v.co.z = -70
    fm = P.flame_mat("fl", 2.3); me = P.flame_mesh(fm.m); fl = []
    for k in range(nf):
        q = rnd.random(); rr = 33.5 * math.sqrt(rnd.random()) if q < 0.62 else rnd.uniform(27, 35); t = rnd.uniform(0, 6.283); x, y = rr * math.cos(t), rr * math.sin(t); z = float(H[int((y / size + 0.5) * (n - 1)), int((x / size + 0.5) * (n - 1))])
        if z > -3 or (clear and math.hypot(x - clear[0], y - clear[1]) < clear[2]): continue
        big = 3.6 * rnd.random() ** 2.0 + 1.0; big *= 1.7 if rr < 12 else 1.0; o = P.inst(me, (x, y, z - 0.15), (big, big, big * 1.25), (0, 0, rnd.uniform(0, 3.1))); o['z'] = z; o.visible_shadow = False; o.visible_diffuse = False; fl.append((o, big, rnd.uniform(0, 9)))
    li = []
    for k in range(9):
        t = k * 0.785; rr = 0 if k == 8 else 21; li.append((P.point(f"f{k}", (rr * math.cos(t), rr * math.sin(t), -21), 4200 if k < 8 else 8000, (1, 0.38, 0.09), 2.5), rnd.uniform(0, 9)))
    hz = P.cloud_volume("hz", density=0.006, scale=1.3, aniso=0.5); 
    em = L.principled("em", (0.1, 0.05, 0.02), emit=(1, 0.35, 0.05), estr=30); sp = P.spray(420, em, rnd, 0.03, 0.08)

    def anim(f, k=1.0):
        fm.t.nodes["tm"].outputs[0].default_value = f * 0.034
        for o, b_, p in fl: q = k * (0.88 + 0.2 * math.sin(f * 0.13 + p)); o.scale = (b_ * (0.4 + 0.6 * k), b_ * (0.4 + 0.6 * k), b_ * 1.25 * q)
        for l, p in li: l.data.energy = (8000 if l.name == "f8" else 4200) * k * (0.9 + 0.13 * math.sin(f * 0.22 + p) + 0.07 * math.sin(f * 0.51 + 2 * p))
        for o, a_, b__, c, d in sp: u = (f * 0.006 * (0.5 + c) + b__) % 1; t = a_ * 6.283; rr = 30 * math.sqrt(d); o.location = (rr * math.cos(t) + 3 * math.sin(u * 9 + p), rr * math.sin(t) + 3 * math.cos(u * 7), -29 + 50 * u); o.hide_render = k < 0.5
    return H, size, anim, sp
