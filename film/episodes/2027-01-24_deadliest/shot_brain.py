"""뇌 (3장): 비치는 푸른 사람 머리와 어깨, 안에서 빛나는 분홍 뇌에 신경 신호가 반짝임. 목에서 은빛 알갱이가 올라와 뇌가 뒤쪽부터 잿빛으로 꺼져 감. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def build(s):
    P.reset(s); P.look(exposure=0.1, bloom=0.8); P.dark_world((0.002, 0.004, 0.009)); rnd = random.Random(8); H = P.holo("skin", (0.2, 0.55, 1.0), 0.7, 2.2); E = lambda c, r, z=(1, 1, 1): dict(type="ELLIPSOID", co=c, r=r, size=z)
    hd = L.metaball_mesh("head", [E((0, 0.05, 0.25), 1.35, (0.78, 0.98, 1.0)), E((0, -0.35, -0.35), 0.85, (0.72, 0.78, 0.95)), E((0, -0.62, -0.62), 0.42, (0.9, 0.7, 0.6)), E((0, -0.86, -0.12), 0.24, (0.7, 0.9, 1.3))] + [E((sx * 0.72, 0.1, 0.0), 0.22, (0.5, 0.9, 1.3)) for sx in (-1, 1)] + [E((0, 0.16, -0.7 - 0.2 * k), 0.62, (0.85, 0.85, 1)) for k in range(4)] + [E((sx * (0.3 + 0.25 * k), 0.2, -1.55 - 0.05 * k * k), 0.7, (1, 0.75, 0.75)) for k in range(5) for sx in (-1, 1)], resolution=0.05, threshold=0.5, mat=H.m)
    n, m = 220, 150; vs = []; bm = bpy.data.meshes.new("brain")
    for j in range(m + 1):
        ph = math.pi * j / m
        for i in range(n):
            th = 6.28319 * i / n; d = Vector((math.sin(ph) * math.cos(th), math.sin(ph) * math.sin(th), math.cos(ph))); q = d * 3.1; w = math.sin(q.x * 2.3 + 1.7 * math.sin(q.y * 1.9 + q.z)) + math.sin(q.y * 2.6 + 1.9 * math.sin(q.z * 2.1 + q.x * 1.3)) + math.sin(q.z * 2.7 + 1.6 * math.sin(q.x * 2.2 + q.y)); fold = abs(math.sin(w * 2.3)) ** 0.55; gap = math.exp(-(d.x / 0.055) ** 2) * (d.z > -0.35); r = 1 - 0.1 * (1 - fold) - 0.2 * gap; vs.append((d.x * 0.62 * r, d.y * 0.78 * r + 0.05, max(-0.42, d.z * 0.6) * r + 0.42))
    bm.from_pydata(vs, [], [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(m) for i in range(n)]); [setattr(p, "use_smooth", True) for p in bm.polygons]
    nt = P.NT("br"); tc = nt.n("ShaderNodeTexCoord").outputs["Object"]; sx = nt.n("ShaderNodeSeparateXYZ"); nt.l(tc, sx.inputs[0]); a = P.noise(nt, tc, 2.5, 5.0); fr = nt.n("ShaderNodeValue", "fr"); k = nt.mr(nt.math("ADD", nt.math("SUBTRACT", fr.outputs[0], nt.math("MULTIPLY", sx.outputs["Y"], -1.0)), nt.math("MULTIPLY", a, 0.6)), 1.0, 1.25); pb = nt.n("ShaderNodeBsdfPrincipled", Roughness=0.35); pb.inputs["Coat Weight"].default_value = 0.6; nt.l(P.mixc(nt, k, (0.86, 0.36, 0.36), (0.1, 0.11, 0.13)), pb.inputs["Base Color"]); nt.l(P.mixc(nt, k, (1, 0.3, 0.25), (0.2, 0.3, 0.4)), pb.inputs["Emission Color"]); nt.l(nt.mr(k, 0, 1, 0.35, 0.01), pb.inputs["Emission Strength"]); nt.l(pb.outputs[0], nt.out.inputs[0]); bm.materials.append(nt.m); bo = bpy.data.objects.new("brain", bm); bpy.context.collection.objects.link(bo); L.curve_tube([(0, 0.15, 0.1), (0, 0.2, -0.4), (0, 0.18, -1.4)], radius=0.09, mat=nt.m)
    sp = P.blob_mesh("sp", L.glow("spk", (1, 0.75, 0.35), 30), 2); SP = []
    for _ in range(150): v = Vector(vs[rnd.randrange(len(vs))]); c = Vector((0, 0.05, 0.42)); SP.append((P.inst(sp, c + (v - c) * 1.02, 0.01), rnd.uniform(0, 6), rnd.uniform(0.05, 0.12), v.y))
    hg = P.spray(420, L.principled("hg", (0.8, 0.84, 0.9), metal=1, rough=0.08, emit=(0.5, 0.7, 1), estr=0.5), rnd, 0.012, 0.03, 2); L.area("k", (-3, -4, 3), (0, 0, 0.3), 130, 2, (1, 0.9, 0.85)); L.area("r", (3, 3, 2), (0, 0, 0.3), 180, 2, (0.4, 0.65, 1)); cam = L.camera((0, 0, 0), (0, 0, 0), lens=48); P.portrait_lens(cam, s, 0.72)

    def update(f):
        t = f / 719.0; e = sm(t); g = sm((f - 90) / 560); nt.t.nodes["fr"].outputs[0].default_value = -0.35 + 1.75 * g
        for o, ph, v, y in SP: al = 1 - sm((-0.35 + 1.75 * g + y - 0.45) / 0.3); k = max(0.0, math.sin(f * v + ph)) ** 10 * al; o.scale = (0.028 * k + 0.0001,) * 3; o.hide_render = k < 0.03
        for o, a, b, c, d in hg:
            u = (f * 0.0035 * (0.6 + a) + b) % 1; th = 6.28 * c + f * 0.01
            if u < 0.45: w = u / 0.45; r = 0.13 * d; o.location = (r * math.cos(th), 0.18 + r * math.sin(th), -1.6 + 1.6 * w)
            else: w = (u - 0.45) / 0.55; r = 0.72 * w ** 0.6 * (0.8 + 0.3 * d); el = -0.4 + 1.8 * a; o.location = (0.85 * r * math.cos(th) * math.cos(el), 0.05 + 1.05 * r * math.sin(th) * math.cos(el), 0.3 + 0.8 * r * math.sin(el))
            o.hide_render = b > sm((f - 20) / 300)
        a = -2.35 + 1.0 * e; R = 6.0 - 1.9 * e; tg = Vector((0, 0, 0.0 + 0.3 * e)); L.aim(cam, tg + Vector((R * math.cos(a), R * math.sin(a), 0.35)), tg)
    return P.at720(update, s)
