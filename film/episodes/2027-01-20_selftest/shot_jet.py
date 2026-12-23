"""썰매를 쫓는 제트기 (마무리): 위에서 내려다본 사막, 하얀 레일 위로 로켓 썰매가 불을 뿜으며 달리고 이름 없는 은빛 훈련기가 바로 위에서 쫓음. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def build(s):
    P.reset(s); P.look(exposure=0.1, bloom=0.5); M = P.smats(); rnd = random.Random(4); D = P.desert(M, 9.0); g, J, seat = P.sled(M); P.rider(M, seat); lt = P.point("fl", (-8, 0, 1.6), 9000, (1, 0.5, 0.18), 1.0); al = L.principled("alu", (0.75, 0.77, 0.8), metal=1.0, rough=0.24); L.add_bump(al, "noise", 3, 0.1, 0.02); A = L.empty("jet"); o = L.lathe([(0.02, 5.6), (0.16, 5.2), (0.42, 4.2), (0.62, 2.6), (0.72, 0.6), (0.7, -2.0), (0.52, -4.6), (0.4, -5.4), (0.33, -5.4), (0.3, -4.8)], mat=al, parent=A, steps=72); o.rotation_euler = (0, math.pi / 2, 0)
    def wing(p, th, mt, name): me = bpy.data.meshes.new(name); k = len(p); up = [(x, y, z + th * (1 - 0.6 * (i in (1, 2)))) for i, (x, y, z) in enumerate(p)]; dn = [(x, y, z - th * (1 - 0.6 * (i in (1, 2)))) for i, (x, y, z) in enumerate(p)]; me.from_pydata(up + dn, [], [tuple(range(k)), tuple(reversed(range(k, 2 * k)))] + [(i, i + k, (i + 1) % k + k, (i + 1) % k) for i in range(k)]); me.materials.append(mt); q = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(q); q.parent = A; b = q.modifiers.new("b", "BEVEL"); b.width = 0.03; b.segments = 2; return q
    for sg in (-1, 1): wing([(1.6, sg * 0.5, -0.2), (0.75, sg * 5.6, 0.0), (-0.45, sg * 5.6, 0.0), (-1.1, sg * 0.5, -0.2)], 0.085, al, "w"); wing([(-3.9, sg * 0.3, 0.45), (-4.5, sg * 2.1, 0.45), (-5.2, sg * 2.1, 0.45), (-5.1, sg * 0.3, 0.45)], 0.045, al, "t"); q = L.lathe([(0, 1.7), (0.16, 1.4), (0.27, 0.4), (0.25, -0.8), (0.1, -1.6), (0, -1.75)], mat=M["red"], parent=A, steps=40); q.location = (0.1, sg * 5.75, 0.0); q.rotation_euler = (0, math.pi / 2, 0); n = L.box(1.7, 0.42, 0.7, loc=(1.9, sg * 0.72, -0.05), mat=al, parent=A, bevel=0.2); L.box(0.05, 0.3, 0.5, loc=(2.76, sg * 0.75, -0.05), mat=M["dark"], parent=A, bevel=0.1)
    wing([(-3.4, 0, 0.5), (-4.7, 0, 2.3), (-5.5, 0, 2.3), (-5.3, 0, 0.5)], 0.0, al, "fin").scale = (1, 1, 1); fn = L.box(1.3, 0.09, 1.9, loc=(-4.75, 0, 1.35), mat=al, parent=A, bevel=0.03); fn.rotation_euler = (0, -0.35, 0); cn = L.sphere(1, loc=(1.7, 0, 0.55), mat=L.principled("cnp", (0.03, 0.05, 0.07), rough=0.03, metal=0.4, coat=1), parent=A, seg=56); cn.scale = (1.55, 0.44, 0.52); L.cyl(0.3, 0.05, loc=(-5.3, 0, 0), rot=(0, math.pi / 2, 0), mat=L.glow("ex", (1, 0.5, 0.2), 4), parent=A, verts=32); cam = L.camera((0, 0, 0), (0, 0, 0), lens=28); cam.data.clip_end = 9000; P.portrait_lens(cam, s, 0.7); c = bpy.context.scene.cycles
    sk = P.cloud_volume("smk", density=0.2, scale=2.2, color=(0.93, 0.9, 0.86), aniso=0.2); PF = [L.sphere(1, loc=(-16 - k * 7, 0.6 * (-1) ** k, 1.6 + 0.2 * k), mat=sk.m, seg=14) for k in range(8)]; [setattr(o, "scale", (5.5, 1.7 + 0.35 * k, 1.4 + 0.25 * k)) or setattr(o, "visible_shadow", False) for k, o in enumerate(PF)]

    def update(f):
        c.transparent_max_bounces = 60; t = f / 719.0; e = sm(t); P.scroll(D, f * 3.7); fk = 0.85 + 0.15 * math.sin(f * 2.3)
        for i, (o, nt) in enumerate(J): nt.t.nodes["st"].inputs[1].default_value = 5.5 * (0.85 + 0.15 * math.sin(f * 1.7 + i * 2)); o.scale = (1, 1, 0.9 + 0.1 * math.sin(f * 1.1 + i))
        lt.data.energy = 9000 * fk; sk.t.nodes["mp"].inputs["Location"].default_value = (f * 0.03, 0, 0); g.location = (0 + 9.0 * e, 0, 0.01 * math.sin(f * 1.7)); lt.location.x = -8 + 9 * e; A.location = (-3.0 - 7.0 * e, 3.4 + 0.5 * math.sin(f * 0.012), 13.5 + 0.35 * math.sin(f * 0.017)); A.rotation_euler = (0.12 * math.sin(f * 0.014) - 0.08, 0.02, 0); a = 2.35 + 1.0 * e; L.aim(cam, Vector((-3 + 15 * math.cos(a), 3 + 15 * math.sin(a), 21.0 - 3.5 * e)), Vector((-2.0 + 3.0 * e, 1.6, 6.2)))
    return P.at720(update, s)
