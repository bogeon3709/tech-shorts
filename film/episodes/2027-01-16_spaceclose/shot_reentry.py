"""불덩이 추락 (1장): 공 모양 귀환 캡슐이 대기권에서 불꽃에 싸여 떨어짐. 뒤로 긴 불꼬리와 떨어져 나가는 조각. 카메라: 캡슐 곁에서 같이 떨어지며 흔들림. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def build(s):
    P.reset(s); P.look(exposure=0.1, bloom=0.8); M = P.mats(); rnd = random.Random(7); sd = Vector((0.8, 0.2, -0.35)).normalized(); E = P.leo(sd, alt=14, rot=(0.5, 0.5, 2.2), cover=0.05); P.sun(direction=sd, energy=2.5, angle=0.5)
    ch = P.rusty("char", (0.16, 0.13, 0.11), 0.6, 2.0, 0.2); g = L.empty("cap"); L.sphere(1.15, mat=ch, parent=g, seg=72); L.torus(0.42, 0.05, loc=(0, 0, 1.06), mat=M["steel"], parent=g, seg=48); [L.torus(1.155, 0.02, rot=(a, b, 0), mat=M["dark"], parent=g, seg=80) for a, b in ((0.4, 0), (1.5, 0.6))]
    V = Vector((0.25, 0.1, 1)).normalized()       # 불꼬리 방향 (위쪽)
    nt = P.NT("pl"); tc = nt.n("ShaderNodeTexCoord").outputs["Object"]; sp = nt.n("ShaderNodeSeparateXYZ"); nt.l(tc, sp.inputs[0]); mp = nt.n("ShaderNodeMapping", "mp"); nt.l(tc, mp.inputs[0]); mp.inputs["Scale"].default_value = (1.5, 1.5, 0.22); n1 = P.noise(nt, mp.outputs[0], 1.0, 6.0, 0.62)
    rr = nt.math("SQRT", nt.math("ADD", nt.math("MULTIPLY", sp.outputs["X"], sp.outputs["X"]), nt.math("MULTIPLY", sp.outputs["Y"], sp.outputs["Y"]))); z = sp.outputs["Z"]; wd = nt.math("ADD", 1.32, nt.math("MULTIPLY", z, 0.03)); ed = nt.mr(nt.math("DIVIDE", rr, wd), 1.0, 0.45, 0.0, 1.0, "SMOOTHSTEP"); fd = nt.math("POWER", nt.mr(z, 15.0, -1.6, 0.0, 1.0), 2.6); k = nt.math("MULTIPLY", nt.math("MULTIPLY", ed, fd), nt.mr(n1, 0.36, 0.66, 0.08, 1.0))
    rp = nt.n("ShaderNodeValToRGB"); nt.l(k, rp.inputs[0]); el = rp.color_ramp.elements; el[0].color = (1, 0.09, 0.01, 1); el[1].color = (1, 0.72, 0.42, 1); q = el.new(0.35); q.color = (1, 0.27, 0.04, 1); em = nt.n("ShaderNodeEmission"); nt.l(rp.outputs[0], em.inputs[0]); nt.l(nt.math("MULTIPLY", k, 5.0), em.inputs[1]); nt.l(em.outputs[0], nt.out.inputs["Volume"]); nt.m.cycles.volume_step_rate = 2.0
    tl = L.cyl(1.9, 17.5, loc=(0, 0, 7.0), mat=nt.m, verts=40); tl.data.transform(__import__("mathutils").Matrix.Translation((0, 0, 7.0))); tl.location = (0, 0, 0); tl.rotation_euler = V.to_track_quat("Z", "Y").to_euler(); tl.visible_shadow = False
    sh = P.emit_alpha("shock", (1.0, 0.45, 0.16), 2.2, lambda n: n.mr(n.n("ShaderNodeLayerWeight", Blend=0.35).outputs["Facing"], 0.35, 0.95)) if hasattr(P, "emit_alpha") else P.NP.emit_alpha("shock", (1.0, 0.45, 0.16), 2.2, lambda n: n.mr(n.n("ShaderNodeLayerWeight", Blend=0.35).outputs["Facing"], 0.35, 0.95)); so = L.sphere(1.32, loc=-V * 0.12, scale=(1, 1, 0.92), mat=sh.m, seg=64); so.visible_shadow = False
    P.point("hot", -V * 2.6, 900, (1, 0.45, 0.14), 0.8); P.point("back", V * 3 + Vector((0, -2, 0)), 420, (1, 0.35, 0.1), 0.8); pc = P.spray(260, L.principled("em", (1, 0.4, 0.1), emit=(1, 0.42, 0.1), estr=14), rnd, 0.008, 0.035); cam = L.camera((0, 0, 0), (0, 0, 0), lens=30); cam.data.clip_end = 9000; P.portrait_lens(cam, s, 0.7)

    def update(f):
        t = f / 719.0; mp.inputs["Location"].default_value = (0, 0, -f * 0.085); g.rotation_euler = (f * 0.011, f * 0.007, 0); E.rotation_euler = (0.5 + 0.08 * t, 0.5 + 0.12 * t, 2.2)
        for o, a, b, c, d in pc: u = (f * 0.02 * (0.5 + c) + b) % 1; th = a * 6.283; r = 0.9 + 0.8 * d * (1 + u); o.location = V * (-0.6 + 13 * u) + Vector((math.cos(th) * r, math.sin(th) * r, 0))
        sh_ = Vector((math.sin(f * 1.9), math.cos(f * 2.3), math.sin(f * 1.3))) * 0.035; a = -1.75 + 0.9 * t; L.aim(cam, Vector((7.2 * math.cos(a), 7.2 * math.sin(a), 1.9 + 1.6 * t)) + sh_, V * 0.75 + sh_ * 0.5)
    return P.at720(update, s)
