"""별에 댄 엄지 (3장): 어두운 정거장 안, 둥근 창밖으로 별이 천천히 흘러감. 창 앞에 뻗은 팔과 치켜든 엄지손가락. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def build(s):
    P.reset(s); P.look(exposure=0.7, bloom=0.55); M = P.mats(); rnd = random.Random(3); w = P.NT("wd", "world"); bg = w.n("ShaderNodeBackground"); bg.inputs[0].default_value = (0.0, 0.0, 0.0, 1); w.l(bg.outputs[0], w.out.inputs[0]); wm = P.panel("wall", (0.3, 0.32, 0.32), 1.6); SG = L.empty("sky", loc=(0, 0, 0)); me = [P.blob_mesh(f"s{k}", L.glow(f"sg{k}", c, 9), 2) for k, c in enumerate(((1, 1, 1), (0.7, 0.82, 1), (1, 0.82, 0.62)))]
    for k in range(6500): z = rnd.uniform(-1, 1); a = rnd.uniform(0, 6.283); r = math.sqrt(1 - z * z); P.inst(me[k % 3], (90 * r * math.cos(a), 90 * z, 90 * r * math.sin(a)), 0.03 + 0.13 * rnd.random() ** 7, parent=SG)
    wl = L.box(4.4, 0.16, 3.2, loc=(0, 1.25, 0), mat=wm); c = L.cyl(0.52, 1, loc=(0, 1.25, 0.05), rot=(math.pi / 2, 0, 0), verts=88); c.hide_render = True; m = wl.modifiers.new("b", "BOOLEAN"); m.object = c; m.operation = "DIFFERENCE"; m.solver = "EXACT"; L.torus(0.55, 0.06, loc=(0, 1.16, 0.05), rot=(math.pi / 2, 0, 0), mat=M["steel"], seg=96); [L.cyl(0.02, 0.05, loc=(0.63 * math.cos(a), 1.15, 0.05 + 0.63 * math.sin(a)), rot=(math.pi / 2, 0, 0), mat=M["steel"], verts=6) for a in np.linspace(0, 6.283, 20, endpoint=False)]
    for k in range(46): x = rnd.choice((-1, 1)) * rnd.uniform(0.85, 2.0); d = rnd.uniform(0.06, 0.25); L.box(rnd.uniform(0.12, 0.4), d, rnd.uniform(0.1, 0.4), loc=(x, 1.17 - d / 2, rnd.uniform(-1.3, 1.3)), mat=rnd.choice((M["white"], M["grey"], M["dark"], M["silver"])), bevel=0.02)
    # 팔 + 주먹 + 엄지 (메타볼, 파란 작업복 소매)
    sk = L.principled("skin", (0.55, 0.32, 0.22), rough=0.45, sss=0.35, sss_radius=(1, 0.4, 0.2)); cl = P.cloth("slv", (0.07, 0.12, 0.27)); H = Vector((0.0, 0.52, -0.075)); cap = lambda a, b, r: P.NP._cap(tuple(a), tuple(b), r); V = lambda x, y, z: tuple(H + Vector((x, y, z)))
    els = [dict(type="ELLIPSOID", co=V(0, 0.0, -0.012), r=0.09, size=(0.036, 0.042, 0.044)), cap(V(-0.012, 0.008, 0.026), V(-0.004, 0.012, 0.088), 0.032), cap(V(-0.022, -0.004, 0.0), V(-0.012, 0.008, 0.03), 0.036)] + [cap(V(-0.034, 0.03, 0.022 - 0.021 * k), V(0.03, 0.034, 0.02 - 0.021 * k), 0.026) for k in range(4)] + [cap(V(0.034, 0.0, 0.02 - 0.021 * k), V(0.032, 0.034, 0.02 - 0.021 * k), 0.026) for k in range(4)] + [cap(V(0.012, -0.03, -0.03), V(0.05, -0.12, -0.075), 0.05)]
    hd = L.metaball_mesh("hand", els, resolution=0.0045, threshold=0.9, mat=sk); nl = L.sphere(1, loc=V(-0.004, -0.0065, 0.09), scale=(0.0088, 0.0035, 0.0125), mat=L.principled("nail", (0.72, 0.47, 0.38), rough=0.25, coat=0.4), seg=24); P.limb(V(0.045, -0.105, -0.07), V(0.24, -0.52, -0.33), 0.05, 0.075, cl, None, 8); hs = [hd, nl]
    P.point("rim", (-0.55, 1.0, 0.55), 17.0, (0.6, 0.78, 1), 0.12); P.point("fill", (0.7, -0.3, 0.6), 15.0, (1, 0.72, 0.46), 0.3); P.point("out", (0.5, 2.2, 0.9), 60, (0.6, 0.78, 1), 0.3); cam = L.camera((0, 0, 0), (0, 0, 0), lens=30, fstop=4.0, focus=0.75); cam.data.clip_end = 500; P.portrait_lens(cam, s, 0.75)

    def update(f):
        t = f / 719.0; SG.rotation_euler = (0.0016 * f * 0.35, 0.0, 0.0); SG.rotation_mode = "AXIS_ANGLE"; SG.rotation_axis_angle = (0.0011 * f, *Vector((0.35, 0.15, 0.92)).normalized()); L.aim(cam, Vector((0.05 - 0.07 * t, -0.3 + 0.1 * sm(t), 0.03 + 0.003 * math.sin(f * 0.05))), Vector((-0.01, 1.2, 0.03))); cam.data.dof.focus_distance = 0.82 + 0.25 * sm((t - 0.45) / 0.3) * 3
    return P.at720(update, s)
