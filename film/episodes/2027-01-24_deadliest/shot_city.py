"""도시 (훅·3장): 밤의 가상 도시. 한가운데 작은 점이 번쩍이더니(150) 빛의 돔이 부풀며 건물들이 바깥으로 쓸려 날아감. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def build(s):
    P.reset(s); P.look(exposure=0.15, bloom=0.7); P.space_world(bg=(0.006, 0.01, 0.022), stars=True, star_strength=0.3); rnd = random.Random(31); L.box(4000, 4000, 0.2, loc=(0, 0, -0.1), mat=P.ground_mat("gr", (0.03, 0.032, 0.036), (0.02, 0.022, 0.026), 0.05, 0.4, 0.3).m); MT = []
    for k, c in enumerate(((0.1, 0.12, 0.15), (0.16, 0.15, 0.14), (0.07, 0.09, 0.12))):
        nt = P.NT(f"bd{k}"); ge = nt.n("ShaderNodeTexCoord").outputs["Object"]; oi = nt.n("ShaderNodeObjectInfo"); sx = nt.n("ShaderNodeSeparateXYZ"); nt.l(ge, sx.inputs[0]); fx = nt.math("FRACT", nt.math("MULTIPLY", nt.math("ADD", sx.outputs["X"], sx.outputs["Y"]), 0.32)); fz = nt.math("FRACT", nt.math("MULTIPLY", sx.outputs["Z"], 0.29)); wn = nt.math("MULTIPLY", nt.math("MULTIPLY", nt.math("GREATER_THAN", fx, 0.3), nt.math("LESS_THAN", fx, 0.85)), nt.math("MULTIPLY", nt.math("GREATER_THAN", fz, 0.35), nt.math("LESS_THAN", fz, 0.8))); cv = nt.n("ShaderNodeCombineXYZ"); nt.l(nt.math("ADD", nt.math("FLOOR", nt.math("MULTIPLY", nt.math("ADD", sx.outputs["X"], sx.outputs["Y"]), 0.32)), nt.math("MULTIPLY", oi.outputs["Random"], 99.0)), cv.inputs[0]); nt.l(nt.math("FLOOR", nt.math("MULTIPLY", sx.outputs["Z"], 0.29)), cv.inputs[1]); wh = nt.n("ShaderNodeTexWhiteNoise"); nt.l(cv.outputs[0], wh.inputs["Vector"]); li = nt.math("MULTIPLY", wn, nt.math("GREATER_THAN", wh.outputs["Value"], 0.62)); pb = nt.n("ShaderNodeBsdfPrincipled", Roughness=0.5); pb.inputs["Base Color"].default_value = (*c, 1); pb.inputs["Emission Color"].default_value = ((1, 0.72, 0.4, 1), (1, 0.85, 0.6, 1), (0.7, 0.85, 1, 1))[k]; nt.l(nt.math("MULTIPLY", li, 2.6), pb.inputs["Emission Strength"]); nt.l(pb.outputs[0], nt.out.inputs[0]); MT.append(nt.m)
    PR = []
    for k in range(12): h = rnd.choice((16, 24, 34, 48, 70)); b = L.box(rnd.uniform(11, 17), rnd.uniform(11, 17), h, loc=(0, 0, 0), mat=MT[k % 3]); b.data.transform(__import__("mathutils").Matrix.Translation((0, 0, h / 2))); b.hide_render = True; PR.append((b.data, h))
    BD = []
    for i in range(-16, 17):
        for j in range(-16, 17):
            x, y = i * 24 + (i // 4) * 8, j * 24 + (j // 4) * 8; d = math.hypot(x, y)
            if d < 14 or d > 460 or rnd.random() < 0.06: continue
            c = [q for q in PR if q[1] >= 34] if d < 120 else [q for q in PR if q[1] <= 48] if d < 240 else [q for q in PR if q[1] <= 24]; me, h = rnd.choice(c); BD.append((P.inst(me, (x, y, 0), 1, (0, 0, rnd.choice((0, 1.5708)))), Vector((x, y, 0)), d, rnd.uniform(-1, 1), rnd.uniform(0.7, 1.3), rnd.choice((0, 1.5708))))
    nt = P.NT("dome"); lw = nt.n("ShaderNodeLayerWeight", Blend=0.5); a = P.noise(nt, nt.n("ShaderNodeTexCoord").outputs["Object"], 3.0, 8.0, 0.65); em = nt.n("ShaderNodeEmission"); nt.l(P.mixc(nt, nt.mr(nt.math("ADD", lw.outputs["Facing"], nt.math("MULTIPLY", a, 0.8)), 0.45, 1.2), (1, 0.95, 0.85), (1, 0.35, 0.08)), em.inputs["Color"]); st = nt.n("ShaderNodeValue", "st"); nt.l(st.outputs[0], em.inputs["Strength"]); nt.l(em.outputs[0], nt.out.inputs[0]); dome = L.sphere(1, mat=nt.m, seg=96); rg = L.torus(1, 0.02, mat=L.glow("sh", (1, 0.85, 0.65), 6), seg=200); lt = P.point("bl", (0, 0, 30), 0, (1, 0.75, 0.5), 10); db = P.spray(1400, L.principled("db", (0.06, 0.05, 0.05), rough=0.9), rnd, 0.6, 2.2, 1); P.sun(direction=(0.4, 0.5, -0.6), energy=0.18, color=(0.5, 0.65, 1)); cam = L.camera((0, 0, 0), (0, 0, 0), lens=28); cam.data.clip_end = 6000; P.portrait_lens(cam, s, 0.75)

    def update(f):
        t = f / 719.0; e = sm(t); q = max(0.0, f - 150) / 24.0; on = q > 0; R = 250 * (1 - math.exp(-q / 7.0)); S = 62 * q ** 0.85; fl = math.exp(-q / 0.35) if on else 0; dome.hide_render = not on; dome.scale = (R * 0.62 + 2, R * 0.62 + 2, R * 0.5 + 2); st.outputs[0].default_value = 3.2 * math.exp(-q / 14) + 30 * fl; rg.hide_render = not on or S > 700; rg.scale = (S + 1, S + 1, 90 * math.exp(-q / 3) + 8); rg.location = (0, 0, 2); lt.location.z = 40 + 0.5 * R; lt.data.energy = (5e6 * math.exp(-q / 12) + 3e7 * fl) if on else 3000 * (1 + math.sin(f * 0.8)) * sm((f - 60) / 80)
        for o, p, d, j, v, r in BD:
            u = max(0.0, q - (d / 62.0) ** (1 / 0.85)); k = 120 / (60 + d)
            if u <= 0: o.location = p; o.rotation_euler = (0, 0, r); o.hide_render = False
            else: dr = p.normalized(); w = 1 - math.exp(-u * 0.9 * v); o.location = p + dr * (110 * k * w) + Vector((0, 0, 34 * k * w * math.exp(-u * 0.5) - 8 * min(1, u * 0.4))); ax = Vector((-dr.y, dr.x, 0)); an = 1.45 * min(1, u * 0.75 * v); o.rotation_euler = (__import__("mathutils").Quaternion(ax, an).to_matrix() @ __import__("mathutils").Euler((0, 0, r)).to_matrix()).to_euler(); o.hide_render = o.location.length < R * 0.55; o.scale = (1 - 0.25 * w, 1 - 0.25 * w, 1 - 0.55 * w)
        for o, a_, b, c, d in db: d0 = 20 + 300 * a_; u = max(0.0, q - (d0 / 62.0) ** (1 / 0.85)); th = 6.28 * b; w = 1 - math.exp(-u * 0.6); o.hide_render = u <= 0; rr = d0 + 170 * w * (0.4 + c); o.location = (rr * math.cos(th), rr * math.sin(th), max(0.5, 5 + 90 * d * w - 9 * u * u * 0.4))
        sh = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * 5 * math.exp(-max(0, q - 2.5) / 1.0) * (q > 2.5); L.aim(cam, Vector((-60 + 120 * t, -430 - 40 * e, 150 + 45 * e)) + sh, Vector((0, 0, 48)))
    return P.at720(update, s)
