"""땅속 단면 (1장): 케이크처럼 잘라 낸 땅 — 위엔 호수와 시추선, 아래엔 흙층과 하얀 소금 기둥 속 광산 터널들.
드릴이 내려가다(0~300) 터널 천장을 뚫고(300), 호수 물이 구멍으로 쏟아져 터널이 차오르고 호수 수면이 내려감.
카메라: 드릴 끝을 따라 내려가다 물러나 전체를 보여 줌. 0~719. 단위: 1 = 10m 느낌의 모형."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def build(s):
    P.reset(s); P.look(exposure=0.3, bloom=0.3)
    rnd = random.Random(3); M = P.steel_set()
    P.day_sky(elev=40, rot=160, strength=0.12, haze=0.7); P.sun(direction=Vector((0.4, 0.7, -0.6)).normalized(), energy=4.2, angle=2.0, color=(1, 0.96, 0.9))
    nt = P.NT("layers"); tc = nt.n("ShaderNodeTexCoord").outputs["Object"]; sp = nt.n("ShaderNodeSeparateXYZ"); nt.l(tc, sp.inputs[0])
    n1 = P.noise(nt, tc, 0.18, 6.0); n2 = P.noise(nt, tc, 2.2, 9.0, 0.65)
    h = nt.math("ADD", nt.math("ADD", sp.outputs["Z"], nt.math("MULTIPLY", n1, 4.0)), nt.math("MULTIPLY", n2, 0.35))
    r = nt.n("ShaderNodeValToRGB"); nt.l(nt.mr(h, -38, 3), r.inputs[0]); r.color_ramp.interpolation = "CONSTANT"; e = r.color_ramp.elements
    cs = [(0, (0.16, 0.11, 0.09)), (0.18, (0.3, 0.2, 0.13)), (0.33, (0.22, 0.16, 0.13)), (0.47, (0.42, 0.29, 0.17)), (0.6, (0.3, 0.17, 0.1)), (0.74, (0.5, 0.37, 0.22)), (0.88, (0.26, 0.15, 0.08))]
    e[0].position = 0; e[0].color = (*cs[0][1], 1); e[1].position = cs[1][0]; e[1].color = (*cs[1][1], 1)
    for p, c in cs[2:]: q = e.new(p); q.color = (*c, 1)
    # 소금 돔: 오른쪽 큰 기둥
    dx = nt.math("SUBTRACT", sp.outputs["X"], 9.0); dm = nt.math("ADD", nt.math("ABSOLUTE", dx), nt.math("MULTIPLY", n1, 5.0)); top = nt.math("ADD", sp.outputs["Z"], nt.math("MULTIPLY", nt.math("MULTIPLY", dx, dx), 0.035))
    sk = nt.math("MULTIPLY", nt.mr(dm, 19.6, 19.3), nt.mr(nt.math("ADD", top, nt.math("MULTIPLY", n1, 3.0)), -4.2, -4.4))
    salt = P.mixc(nt, nt.mr(n2, 0.4, 0.7), (0.92, 0.9, 0.88), (0.7, 0.64, 0.62)); c = P.mixc(nt, sk, P.mixc(nt, nt.mr(n2, 0.35, 0.75, 0, 0.6), r.outputs[0], (0.1, 0.07, 0.05)), salt)
    pb = nt.n("ShaderNodeBsdfPrincipled", Roughness=0.85); nt.l(c, pb.inputs["Base Color"]); bp = nt.n("ShaderNodeBump", Strength=0.8, Distance=0.25); nt.l(n2, bp.inputs["Height"]); nt.l(bp.outputs[0], pb.inputs["Normal"]); nt.l(pb.outputs[0], nt.out.inputs[0])
    blk = L.box(76, 26, 40, loc=(0, 13, -20), mat=nt.m, name="earth"); blk.data.transform(__import__("mathutils").Matrix.Identity(4))
    # 재질 좌표가 물체 중심 기준이라 z 를 맞춤
    sp.location = (0, 0); off = nt.n("ShaderNodeVectorMath", _operation="ADD"); off.inputs[1].default_value = (0, 13, -20); nt.l(tc, off.inputs[0]); nt.l(off.outputs[0], sp.inputs[0])
    if s.get("portrait"): L.box(76, 26, 90, loc=(0, 13.0, -84.9), mat=P.ground_mat("deep", (0.17, 0.115, 0.09), (0.1, 0.07, 0.06), 0.3, 0.8, 0.3).m)   # 세로 화면 아래쪽 빈 곳
    cuts = []
    def cut(sx, sy, sz, loc, rot=(0, 0, 0)):
        o = L.box(sx, sy, sz, loc=loc, rot=rot); o.hide_render = True; o.display_type = "WIRE"; cuts.append(o)
        m = blk.modifiers.new("c", "BOOLEAN"); m.object = o; m.operation = "DIFFERENCE"; m.solver = "EXACT"
    cut(52, 60, 4.4, (-4, 10, 0))                    # 호수 그릇
    lv = [(-13, 5.0), (-23, 5.0), (-33, 5.0)]; rooms = []
    for z, hh in lv:
        for x in (-4.5, 4.5, 13.5, 22.5): cut(6.6, 16, hh, (x, 4, z)); rooms.append((x, z, hh))
        cut(34, 5, hh * 0.62, (9, 9, z - hh * 0.19))
    cut(2.0, 6, 34, (27.5, 3, -18))
    # 터널 속 불빛
    for x, z, hh in rooms: P.point("rl", (x, 7, z + 1.4), 260, (1, 0.7, 0.36), 0.4); L.sphere(0.22, loc=(x, 8, z + 1.7), mat=L.glow("b", (1, 0.75, 0.4), 30), seg=10)
    for x, z, k in ((13.5, -13, 0), (4.5, -23, 1), (22.5, -33, 2)):
        t_ = P.truck(M, f"t{k}", "yel" if k % 2 == 0 else "red"); t_.scale = (0.42,) * 3; t_.location = (x, 3, z - 2.5); t_.rotation_euler = (0, 0, 1.3 + k)
    # 호수 물 + 시추선 + 나무 + 지상 건물
    wm = P.calm_water("lk", (0.04, 0.2, 0.25), 0.8, 0.4, 0.05, 0.1); lake = L.box(51.8, 25.6, 2.0, loc=(-4, 13, -1.15), mat=wm.m, name="lake")
    g = P.rig(M); g.scale = (0.17,) * 3; g.location = (-4.5, 5, 0)
    pr = P.tree_protos(6)
    for k in range(120):
        x = rnd.choice((rnd.uniform(-37, -31), rnd.uniform(23.5, 37))); P.inst(pr[k % 3], (x, rnd.uniform(1, 25), -0.1), rnd.uniform(2, 3.6), (0, 0, rnd.uniform(0, 6)))
    L.box(3.4, 3, 2.2, loc=(30.5, 4, 1.1), mat=M["white"]); hf = P.derrick(6.5, 2.4, 1.4, 4, M["steel"], None, 0.08); hf.location = (27.5, 3, 0)
    # 드릴 + 물기둥 + 차오르는 물
    pipe = L.cyl(0.16, 1, loc=(-4.5, 3.2, 0), mat=M["steel"], verts=16); bit = L.cyl(0.42, 0.9, mat=M["yel"], verts=10); hl = L.cyl(0.55, 14, loc=(-4.5, 0.25, -5.8), mat=L.principled("bore", (0.02, 0.015, 0.012), rough=1), verts=24)
    fw = P.fallwater("jet", 1.6, 0.25, (0.05, 0.2, 0.24)); jet = L.cyl(1.0, 13.2, loc=(-4.5, 1.6, -8.4), mat=fw.m, verts=32); jet.hide_render = True
    fm = P.calm_water("fl", (0.045, 0.22, 0.28), 0.9, 0.6, 0.06, 0.12); fl = [(L.box(6.5, 11.6, 1, loc=(x, 6, z), mat=fm.m), x, z, hh) for x, z, hh in rooms]
    wh = L.principled("wh", (0.95, 0.97, 1), rough=0.4); sps = P.spray(700, wh, rnd, 0.03, 0.12)
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=36); P.portrait_lens(cam, s, 0.62)

    def update(f):
        d = sm(f / 300.0); z = -0.5 - 10.6 * d; pipe.scale = (1, 1, max(0.1, -z + 4)); pipe.location = (-4.5, -0.12, (4 + z) / 2); bit.location = (-4.5, -0.12, z - 0.3); bit.rotation_euler = (0, 0, f * 0.5)
        hl.scale = (1, 1, max(0.02, -z / 14 * 1.03)); hl.location = (-4.5, 0.52, z / 2 - 0.4)
        k = sm((f - 300) / 60); q = sm((f - 330) / 370); g_ = 0.35 + 1.0 * q
        jet.hide_render = k < 0.02; jet.scale = (g_, g_ * 0.8, k); jet.location = (-4.5, 0.6, -1.6 - 6.7 * k); fw.t.nodes["mp"].inputs["Location"].default_value = (0, 0, f * 0.09)
        pipe.hide_render = bit.hide_render = f > 420
        g.location.z = -2.4 * sm((f - 380) / 240); g.rotation_euler = (0.35 * sm((f - 330) / 200), 0.45 * sm((f - 330) / 200), 0)
        lake.scale = (1, 1, max(0.05, 1 - 0.93 * q)); lake.location.z = -2.15 + lake.scale.z
        for o, x, zz, hh in fl:
            i = {-33: 0, -23: 1, -13: 2}[int(zz)]; u = sm((q * 3.1 - i) / 1.0); o.scale = (1, 1, max(0.02, hh * 0.92 * u)); o.location = (x, 6, zz - hh / 2 + hh * 0.46 * u + 0.02); o.hide_render = u < 0.01
        wm.t.nodes["mp"].inputs["Location"].default_value = (f * 0.01, 0, 0); fm.t.nodes["mp"].inputs["Location"].default_value = (f * 0.03, f * 0.02, 0)
        for o, a, b, c, e_ in sps:
            u = (f * 0.03 * (0.6 + c) + b) % 1; o.hide_render = k < 0.5; th = a * 6.283; o.location = (-4.5 + math.cos(th) * 3 * u * g_, 1.2 + math.sin(th) * 1.8 * u * g_, -15.2 + (0.6 + 3.4 * e_) * 4 * u * (1 - u))
        a = sm((f - 290) / 260)
        c1 = Vector((-13 + 3 * d, -23, 3 + z * 0.8)); g1 = Vector((-3.5, 2, z - 0.6)); c2 = Vector((-12 + 10 * f / 719, -64, -9)); g2 = Vector((3.0, 4, -17.0)); L.aim(cam, c1.lerp(c2, a), g1.lerp(g2, a))
    return P.at720(update, s)
