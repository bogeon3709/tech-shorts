"""안전벨트 (1장): 자동차 좌석, 벨트 끝 쇠고리가 버클로 다가가 딸깍 잠김(330) → 띠가 팽팽해지고 초록 불. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def build(s):
    P.reset(s); P.look(exposure=0.1, bloom=0.6); L.world("studio_small_09", 0.3, 0.8, bg=(0.01, 0.012, 0.016)); M = P.smats(); lt = L.add_bump(L.principled("seat", (0.17, 0.06, 0.03), rough=0.42, coat=0.2), "noise", 22, 0.5, 0.004); wv = L.add_bump(L.principled("web", (0.035, 0.037, 0.042), rough=0.75), "noise", 120, 0.6, 0.002); ch = L.principled("chr", (0.8, 0.81, 0.83), metal=1, rough=0.09)
    [L.box(0.19, 0.95, 0.16, loc=(-0.6 + k * 0.2, 0.1, -0.13), mat=lt, bevel=0.06) for k in range(7)]; [L.box(0.19, 0.16, 0.9, loc=(-0.6 + k * 0.2, 0.55, 0.3), mat=lt, bevel=0.06, rot=(-0.2, 0, 0)) for k in range(7)]
    B = L.empty("bk", (0, 0, 0.06)); B.rotation_euler = (0, 0, 0); L.box(0.13, 0.075, 0.034, loc=(-0.085, 0, 0), mat=L.principled("shell", (0.02, 0.02, 0.022), rough=0.25, coat=0.6), parent=B, bevel=0.012); L.box(0.004, 0.05, 0.008, loc=(-0.019, 0, 0.0), mat=M["dark"], parent=B); L.box(0.05, 0.05, 0.012, loc=(-0.055, 0, 0.016), mat=L.principled("btn", (0.75, 0.03, 0.02), rough=0.3, coat=0.7), parent=B, bevel=0.006); led = L.glow("led", (0.15, 1.0, 0.35), 0.0); L.sphere(0.0045, loc=(-0.105, 0, 0.018), mat=led, parent=B, seg=20); gl = P.point("gl", (-0.105, -0.03, 0.12), 0, (0.2, 1, 0.4), 0.01); L.curve_tube([(-0.14, 0, 0.06), (-0.24, 0.02, 0.03), (-0.42, 0.08, -0.03), (-0.62, 0.16, -0.1)], radius=0.02, flat=(0.05, 0.004), mat=wv)
    T = L.empty("tg"); L.box(0.045, 0.046, 0.0032, loc=(-0.012, 0, 0), mat=ch, parent=T, bevel=0.0012); [L.box(0.008, 0.075, 0.005, loc=(x, 0, 0), mat=ch, parent=T, bevel=0.002) for x in (0.014, 0.05)]; [L.box(0.044, 0.008, 0.005, loc=(0.032, y, 0), mat=ch, parent=T, bevel=0.002) for y in (-0.034, 0.034)]; L.box(0.03, 0.085, 0.014, loc=(0.004, 0, 0), mat=M["dark"], parent=T, bevel=0.005)
    n = 40; mb = bpy.data.meshes.new("strap"); mb.from_pydata([(0, 0, 0)] * (n * 4), [], [(i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j) for i in range(n - 1) for j in range(4)]); mb.materials.append(wv); so = bpy.data.objects.new("strap", mb); bpy.context.collection.objects.link(so); fl = P.spray(60, L.principled("sp", (1, 0.9, 0.7), rough=0.4, emit=(1, 0.8, 0.5), estr=2), random.Random(2), 0.0006, 0.0014, 1); L.area("k", (-0.5, -0.8, 0.9), (0, 0, 0), 14, 0.4, (1, 0.93, 0.84)); L.area("r", (0.8, 0.5, 0.6), (0, 0, 0), 16, 0.4, (0.5, 0.7, 1)); cam = L.camera((0, 0, 0), (0, 0, 0), lens=60, fstop=4, focus=0.5); cam.data.clip_start = 0.01; P.portrait_lens(cam, s, 0.72)

    def update(f):
        t = f / 719.0; e = sm(t); u = sm(f / 330); x = 0.32 * (1 - u) - 0.012 * sm((f - 318) / 14); kn = math.exp(-((f - 334) / 6.0) ** 2); T.location = (x, 0.03 * (1 - u), 0.06 + 0.07 * (1 - u) ** 2); T.rotation_euler = (0.25 * (1 - u), -0.5 * (1 - u), 0.2 * (1 - u)); on = sm((f - 334) / 8); led.node_tree.nodes["Emission"].inputs["Strength"].default_value = 30 * on; gl.data.energy = 0.12 * on; B.location = (-0.004 * kn, 0, 0.06); tn = sm((f - 345) / 60); p0 = T.location + Vector((0.045, 0, 0)); p3 = Vector((0.75, 0.42, 0.75)); p1 = p0 + Vector((0.12, 0.0, -0.09 * (1 - tn) + 0.04 * tn)); p2 = Vector((0.55, 0.25, 0.3 + 0.12 * tn - 0.1 * (1 - tn) * math.sin(f * 0.02))); co = []
        for i in range(n): q = i / (n - 1); p = p0 * (1 - q) ** 3 + p1 * 3 * q * (1 - q) ** 2 + p2 * 3 * q * q * (1 - q) + p3 * q ** 3; d = ((p1 - p0) * (1 - q) ** 2 + (p2 - p1) * 2 * q * (1 - q) + (p3 - p2) * q * q).normalized(); sd = Vector((0, 1, 0)); sd = (sd - d * sd.dot(d)).normalized(); no = d.cross(sd); co += [tuple(p + sd * 0.027 * a + no * 0.0016 * b) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        mb.vertices.foreach_set("co", np.array(co, np.float32).ravel()); mb.update()
        for o, a, b, c, d in fl: q = max(0.0, f - 334) / 40.0 * (0.6 + a); o.hide_render = q <= 0 or q > 1; o.location = (-0.018 + 0.06 * (b - 0.3) * q, (c - 0.5) * 0.16 * q, 0.06 + 0.09 * d * q - 0.06 * q * q)
        a = -1.05 - 0.45 * e; R = 0.62 - 0.16 * e; tg = Vector((0.03 - 0.05 * e, 0, 0.065)); L.aim(cam, tg + Vector((R * math.cos(a), R * math.sin(a), 0.26 - 0.06 * e)), tg); cam.data.dof.focus_distance = R + 0.05
    return P.at720(update, s)
