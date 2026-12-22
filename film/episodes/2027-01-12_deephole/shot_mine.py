"""소금 광산 (1장): 호수 밑, 24m 높이의 하얀 소금 터널과 기둥들. 천장에 구멍이 뚫려 흙탕물 기둥이 쏟아지고
바닥에 물이 차오름. 트럭 불빛과 작업등. 카메라: 터널 바닥을 따라 물기둥 쪽으로 다가가며 올려다봄. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []
HT = 24.0


def salt():
    nt = P.NT("salt"); tc = nt.n("ShaderNodeTexCoord").outputs["Object"]; sp = nt.n("ShaderNodeSeparateXYZ"); nt.l(tc, sp.inputs[0])
    n1 = P.noise(nt, tc, 0.12, 8.0); n2 = P.noise(nt, tc, 1.6, 8.0, 0.65)
    band = nt.mr(nt.math("SINE", nt.math("ADD", nt.math("MULTIPLY", sp.outputs["Z"], 2.3), nt.math("MULTIPLY", n1, 14))), 0.3, 1.0, 0.0, 0.6)
    c = P.mixc(nt, band, P.mixc(nt, n1, (0.78, 0.76, 0.74), (0.62, 0.55, 0.52)), (0.34, 0.3, 0.3))
    pb = nt.n("ShaderNodeBsdfPrincipled"); nt.l(c, pb.inputs["Base Color"]); nt.l(nt.mr(n2, 0.4, 0.7, 0.18, 0.65), pb.inputs["Roughness"])
    bp = nt.n("ShaderNodeBump", Strength=0.7, Distance=0.35); nt.l(n2, bp.inputs["Height"]); nt.l(bp.outputs[0], pb.inputs["Normal"]); nt.l(pb.outputs[0], nt.out.inputs[0])
    return nt.m


def build(s):
    P.reset(s); P.look(exposure=0.75, bloom=0.7); bpy.context.scene.cycles.diffuse_bounces = 3
    rnd = random.Random(12); M = P.steel_set(); sm_ = salt()
    w = P.NT("wd", "world"); bg = w.n("ShaderNodeBackground"); bg.inputs[0].default_value = (0.02, 0.025, 0.035, 1); bg.inputs[1].default_value = 0.6; w.l(bg.outputs[0], w.out.inputs[0])
    tx = bpy.data.textures.new("sn", "CLOUDS"); tx.noise_scale = 3.5; tx.noise_depth = 3
    def block(sx, sy, sz, loc):
        o = L.box(sx, sy, sz, loc=loc, mat=sm_, name="salt")
        m = o.modifiers.new("s", "SUBSURF"); m.subdivision_type = "SIMPLE"; m.levels = m.render_levels = 5
        d = o.modifiers.new("d", "DISPLACE"); d.texture = tx; d.strength = 1.6; d.texture_coords = "GLOBAL"; return o
    for ix in range(-2, 2):
        for iy in range(-1, 5): block(26, 26, HT + 3, (ix * 56 + 28, iy * 56, HT / 2))
    fl = L.box(260, 420, 1, loc=(0, 120, -0.5), mat=sm_); cl = L.box(260, 420, 1, loc=(0, 120, HT + 0.4), mat=sm_)
    # 천장 구멍 + 빛
    hole = L.cyl(7, 3, loc=(0, 84, HT), mat=L.principled("hd", (0.03, 0.025, 0.02), rough=1), verts=28)
    P.point("sky", (0, 84, HT - 2), 26000, (0.75, 0.88, 1.0), 3)
    fw = P.fallwater("jet", 0.45, 0.07, (0.26, 0.18, 0.1))
    jet = L.lathe([(4.2, HT + 1), (4.0, HT * 0.75), (4.5, HT * 0.45), (5.6, 4), (8.5, 0.6)], mat=fw.m, name="jet", steps=48, loc=(0, 84, 0))
    m = jet.modifiers.new("s", "SUBSURF"); m.levels = m.render_levels = 2; jt = bpy.data.textures.new("jn", "CLOUDS"); jt.noise_scale = 2.2
    e = L.empty("je"); d = jet.modifiers.new("d", "DISPLACE"); d.texture = jt; d.strength = 1.8; d.texture_coords = "OBJECT"; d.texture_coords_object = e
    wm = P.calm_water("mud", (0.13, 0.085, 0.045), 0.5, 0.7, 0.07, 0.35); wat, R, T = P.polar(110, 200, 3, 260, wm.m, "flood", 1.6); wat.location = (0, 84, 0)
    foam = L.principled("fo", (0.85, 0.8, 0.7), rough=0.5); sp = P.spray(2600, foam, rnd, 0.04, 0.2)
    mist = P.cloud_volume("mist", density=0.05, scale=1.7, aniso=0.3); mv = L.sphere(1, loc=(0, 84, 3), mat=mist.m, seg=16); mv.scale = (20, 20, 8)
    # 작업등 + 트럭 + 광부
    for k in range(6):
        for sx in (-1, 1):
            p = (sx * 13.6, -6 + k * 28 + 14, 11); L.sphere(0.5, loc=p, mat=L.glow("lp", (1, 0.72, 0.38), 40), seg=16); P.point("lp", (p[0] - sx * 1.2, p[1], p[2]), 5200, (1, 0.7, 0.36), 0.4)
    tr = [P.truck(M, "t1", "yel"), P.truck(M, "t2", "red")]
    tr[0].location = (6.5, 34, 0); tr[0].rotation_euler = (0, 0, 2.9); tr[1].location = (-8, 56, 0); tr[1].rotation_euler = (0, 0, 0.5)
    for g in tr:
        for x in (-0.9, 0.9):
            q = L.sphere(0.22, loc=(x, 4.7, 1.6), mat=L.glow("hl", (1, 0.95, 0.8), 60), parent=g, seg=12)
    hm = L.principled("hm", (0.95, 0.55, 0.04), rough=0.35)
    for k, (x, y, r) in enumerate(((-4.2, 28, 0.3), (-6.0, 31, 0.0), (1.5, 41, -0.2), (-2.4, 44, 0.2))):
        P.suit_person((x, y, 0), 1.8, r, seed=k); L.sphere(0.17, loc=(x, y, 1.74), scale=(1, 1.15, 0.75), mat=hm, seg=20)
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=24); P.portrait_lens(cam, s, 0.7)

    def update(f):
        t = f / 719.0; g_ = 0.55 + 0.75 * sm(t); lv = 0.12 + 2.1 * sm((f - 200) / 520)
        fw.t.nodes["mp"].inputs["Location"].default_value = (0, 0, f * 0.055); e.location = (0, 0, -f * 0.9); jet.scale = (g_, g_, 1)
        wm.t.nodes["mp"].inputs["Location"].default_value = (0, f * 0.03, 0); mist.t.nodes["mp"].inputs["Location"].default_value = (0, 0, f * 0.012); mist.t.nodes["dens"].inputs[1].default_value = 0.05 * g_
        P.set_polar(wat, R, T, lv + 0.55 * np.exp(-R / 32) * np.sin(R * 0.55 - f * 0.35 + 0.8 * np.sin(5 * T)) + 0.16 * np.sin(R * 0.3 + 4 * T - f * 0.12))
        for o, a, b, c, d_ in sp:
            u = (f * 0.024 * (0.6 + 0.8 * c) + b) % 1.0; th = a * 6.283; r = (3.5 + (4 + 17 * d_) * u) * g_
            o.location = (math.cos(th) * r, 84 + math.sin(th) * r, lv + (1.5 + 8 * c) * 4 * u * (1 - u))
        L.aim(cam, Vector((-7 + 5 * t, -2 + 26 * sm(t), 2.6 + lv * 0.6 + 1.4 * t)), Vector((0.5, 84, 9.5 + 3.5 * sm(t))))
    return P.at720(update, s)
