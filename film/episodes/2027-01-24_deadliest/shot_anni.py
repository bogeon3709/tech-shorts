"""물질과 반물질 (3장): 어두운 공간, 파란 알갱이와 붉은 알갱이가 서로 돌며 다가가(~300) 닿는 순간 하얗게 사라지며 빛 고리와 빛줄기로 터짐. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def ball(name, col):
    nt = P.NT(name); tc = nt.n("ShaderNodeTexCoord").outputs["Object"]; mp = nt.n("ShaderNodeMapping", "mp"); nt.l(tc, mp.inputs[0]); a = P.noise(nt, mp.outputs[0], 2.6, 6.0, 0.6); lw = nt.n("ShaderNodeLayerWeight", Blend=0.4); em = nt.n("ShaderNodeEmission"); nt.l(P.mixc(nt, nt.mr(a, 0.35, 0.7), tuple(c * 0.12 for c in col), col), em.inputs["Color"]); st = nt.n("ShaderNodeMath", "st", _operation="MULTIPLY"); st.inputs[1].default_value = 2.2; nt.l(nt.math("ADD", nt.mr(a, 0.35, 0.75, 0.3, 1.6), nt.math("MULTIPLY", lw.outputs["Facing"], 1.4)), st.inputs[0]); nt.l(st.outputs[0], em.inputs["Strength"]); nt.l(em.outputs[0], nt.out.inputs[0]); return nt


def build(s):
    P.reset(s); P.look(exposure=0.0, bloom=0.9); P.space_world(bg=(0.001, 0.002, 0.005), stars=True, star_strength=0.25); rnd = random.Random(4); A, B = ball("mat", (0.12, 0.45, 1.0)), ball("anti", (1.0, 0.16, 0.08)); a, b = L.sphere(0.5, mat=A.m, seg=80), L.sphere(0.5, mat=B.m, seg=80); hl = [(L.torus(0.72 + 0.12 * k, 0.006, mat=L.glow(f"r{i}{k}", c, 4), seg=120), i, k) for i, c in enumerate(((0.3, 0.65, 1), (1, 0.4, 0.25))) for k in range(3)]; TR = [P.spray(170, L.glow(f"tr{i}", c, 8), rnd, 0.008, 0.02, 1) for i, c in enumerate(((0.3, 0.65, 1), (1, 0.4, 0.25)))]; fl = L.sphere(1, mat=L.glow("fl", (1, 0.97, 0.9), 40), seg=48); ray = P.spray(900, L.glow("ray", (1, 0.9, 0.65), 18), rnd, 0.006, 0.014, 1); RG = [L.torus(1, 0.012, mat=L.glow(f"rg{k}", c, 14), seg=200) for k, c in enumerate(((1, 0.85, 0.5), (0.5, 0.75, 1), (1, 0.5, 0.8)))]; cam = L.camera((0, 0, 0), (0, 0, 0), lens=36); P.portrait_lens(cam, s, 0.68)

    def update(f):
        t = f / 719.0; e = sm(t); T = 320.0; u = min(1.0, f / T); r = 2.7 * (1 - u ** 2.2) + 0.0; an = 0.6 + 5.5 * u ** 2.4; pa = Vector((r * math.cos(an), 0.6 * r * math.sin(an), 0.26 * r * math.sin(an))); pb = -pa; q = max(0.0, f - T) / 24.0; al = f < T; a.location, b.location = pa, pb; a.hide_render = b.hide_render = not al; A.t.nodes["mp"].inputs["Rotation"].default_value = (0, f * 0.012, f * 0.02); B.t.nodes["mp"].inputs["Rotation"].default_value = (f * 0.014, 0, -f * 0.02); sc = 1 + 0.05 * math.sin(f * 0.3 * (1 + u)); a.scale = b.scale = (sc,) * 3
        for o, i, k in hl: o.hide_render = not al; o.location = pa if i == 0 else pb; o.rotation_euler = (f * 0.02 * (1 + k * 0.3) + k, f * 0.016 + k * 2 + i, 0)
        for i in (0, 1):
            for o, x, y, z, d in TR[i]: v = x * 0.16; uu = max(0.0, u - v); rr = 2.7 * (1 - uu ** 2.2); aa = 0.6 + 5.5 * uu ** 2.4; p = Vector((rr * math.cos(aa), 0.6 * rr * math.sin(aa), 0.26 * rr * math.sin(aa))) * (1 if i == 0 else -1); o.hide_render = not al or uu <= 0; o.location = p + Vector((y - 0.5, z - 0.5, d - 0.5)) * (0.55 + x)
        k = q * 5.5 if q < 0.18 else 1.0 * math.exp(-(q - 0.18) / 0.55); fl.hide_render = q <= 0 or k < 0.02; fl.scale = (1.35 * k + 0.001,) * 3
        for o, x, y, z, d in ray: th = 6.28 * x; ph = math.acos(2 * y - 1); dr = Vector((math.sin(ph) * math.cos(th), math.sin(ph) * math.sin(th), math.cos(ph))); w = 1 - math.exp(-q * (0.35 + 0.8 * z)); o.hide_render = q <= 0.02; o.location = dr * (7.5 * w * (0.35 + 0.65 * d)); o.rotation_euler = dr.to_track_quat("X", "Z").to_euler(); ln = 0.02 + 0.5 * math.exp(-q * 0.7); g = 0.011 * math.exp(-q * 0.12); o.scale = (ln, g, g)
        for i, o in enumerate(RG): w = 1 - math.exp(-max(0, q - 0.04 * i) * (0.9 - 0.18 * i)); o.hide_render = q <= 0.02; g = 0.05 + (5.2 + i) * w; o.scale = (g, g, g * max(0.05, math.exp(-q * 0.7))); o.rotation_euler = (1.25 + 0.35 * i, 0.4 * i, 0)
        sh = Vector((rnd.uniform(-1, 1), 0, rnd.uniform(-1, 1))) * 0.1 * math.exp(-q / 0.5) * (q > 0); a_ = -1.75 + 0.4 * t; R = 6.8 - 1.6 * sm(f / 330) + 2.6 * sm((f - 330) / 260); L.aim(cam, Vector((R * math.cos(a_), R * math.sin(a_), 0.9)) + sh, Vector((0, 0, 0)))
    return P.at720(update, s)
