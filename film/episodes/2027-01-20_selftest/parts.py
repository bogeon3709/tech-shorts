"""'자기 몸으로 실험한 사람들' 롱폼 공통 부품: 우주 편 parts(재질·지구·불꽃·물방울)를 불러 쓰고, 관절 사람·로켓 썰매·사막을 더함. 단위 m."""
import math, random, sys, importlib.util
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
_spec = importlib.util.spec_from_file_location("sp_parts", HERE.parent / "2027-01-16_spaceclose" / "parts.py")
S_ = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(S_)
from film import lib3d as L
import bpy
import numpy as np
from mathutils import Vector

for _k in ("sm reset look NT sun point portrait_lens day_sky heightfield set_heights fbm space_world earth cloud_volume mixc noise ground_mat struts rusty inst blob_mesh spray at720 leo mats cloth panel foil limb tether jet plume module steel_dummy").split():
    if hasattr(S_, _k): globals()[_k] = getattr(S_, _k)


def dark_world(col=(0.0, 0.0, 0.0), st=1.0):
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True
    b = w.node_tree.nodes["Background"]; b.inputs[0].default_value = (*col, 1); b.inputs[1].default_value = st; return w


def spot(loc, target, energy, deg=40, color=(1, 1, 1), r=0.15, blend=0.5):
    d = bpy.data.lights.new("spot", "SPOT"); d.energy = energy; d.spot_size = math.radians(deg); d.spot_blend = blend; d.color = color; d.shadow_soft_size = r
    o = bpy.data.objects.new("spot", d); bpy.context.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o


def bone(ln, r0, r1, mat, parent, up=False):
    """부드러운 팔다리 한 마디 (원점 → −z 로 ln)."""
    pr = [(0.0, r0 * 0.98)] + [(r0 * math.cos(a), r0 * math.sin(a)) for a in (1.2, 0.8, 0.4, 0.0)] + [(r1 * math.cos(a), -ln + r1 * math.sin(a)) for a in (0.0, -0.4, -0.8, -1.2)] + [(0.0, -ln - r1 * 0.98)]
    return L.lathe(pr, mat=mat, parent=parent, steps=28)


def figure(cloth_m, skin, head="helmet", hm=None, visor=None, boots=None, glove=None, name="fig", fat=1.0):
    """관절 사람. 원점 = 골반, +z 위, −y 앞. 반환 (root, J): J['sl','sr'] 어깨, 'el','er' 팔꿈치, 'hl','hr' 엉덩이, 'kl','kr' 무릎, 'neck' 목 — rotation_euler 로 자세. x 회전 음수 = 앞으로."""
    g = L.empty(name); J = {}; boots = boots or cloth_m; glove = glove or skin; k = fat
    for z, sc in ((0.0, (0.165, 0.115, 0.13)), (0.16, (0.15, 0.108, 0.17)), (0.34, (0.185, 0.125, 0.19)), (0.45, (0.2, 0.108, 0.11))): o = L.sphere(1, loc=(0, 0, z), mat=cloth_m, parent=g, seg=36); o.scale = tuple(c * k for c in sc)
    J["neck"] = nk = L.empty("neck", (0, 0, 0.53), g); L.cyl(0.055, 0.14, loc=(0, 0, 0.03), mat=skin, parent=nk, verts=24)
    h = L.sphere(1, loc=(0, -0.015, 0.19), mat=skin, parent=nk, seg=40); h.scale = (0.083, 0.102, 0.122)
    if head == "helmet": q = L.sphere(1, loc=(0, 0.005, 0.215), mat=hm, parent=nk, seg=56); q.scale = (0.135, 0.15, 0.145); v = L.sphere(1, loc=(0, -0.045, 0.185), mat=visor, parent=nk, seg=48); v.scale = (0.112, 0.118, 0.088)
    elif head == "cap": q = L.sphere(1, loc=(0, 0.008, 0.235), mat=hm, parent=nk, seg=36); q.scale = (0.094, 0.112, 0.092); v = L.sphere(1, loc=(0, -0.035, 0.135), mat=hm, parent=nk, seg=30); v.scale = (0.076, 0.094, 0.058)
    elif head == "hair": q = L.sphere(1, loc=(0, 0.016, 0.222), mat=hm, parent=nk, seg=36); q.scale = (0.092, 0.108, 0.108)
    for s, x in (("l", -1), ("r", 1)):
        a = J["s" + s] = L.empty("s" + s, (x * 0.205 * k, 0, 0.47), g); bone(0.29, 0.066 * k, 0.05 * k, cloth_m, a); e = J["e" + s] = L.empty("e" + s, (0, 0, -0.29), a); bone(0.24, 0.05 * k, 0.038 * k, cloth_m, e)
        h = L.sphere(1, loc=(0, -0.01, -0.31), mat=glove, parent=e, seg=24); h.scale = (0.028 * k, 0.044 * k, 0.06 * k); [bone(0.075, 0.0105 * k, 0.009 * k, glove, L.empty("f", (0, -0.036 + j * 0.022, -0.352), e)) for j in range(4)]; t = L.empty("th", (0, -0.045, -0.29), e); t.rotation_euler = (-0.7, 0, 0); bone(0.06, 0.013 * k, 0.011 * k, glove, t)
        b = J["h" + s] = L.empty("h" + s, (x * 0.095 * k, 0, -0.05), g); bone(0.42, 0.092 * k, 0.066 * k, cloth_m, b); n = J["k" + s] = L.empty("k" + s, (0, 0, -0.42), b); bone(0.4, 0.066 * k, 0.046 * k, cloth_m, n); f = L.sphere(1, loc=(0, -0.06, -0.44), mat=boots, parent=n, seg=28); f.scale = (0.052 * k, 0.135 * k, 0.05 * k); J["f" + s] = f
    return g, J


def pose(J, **k):
    for n, r in k.items(): J[n].rotation_euler = r


def walk(J, p, amp=0.55):
    """걷기: p = 위상(rad)."""
    s = math.sin(p); J["hl"].rotation_euler = (-amp * s, 0, 0); J["hr"].rotation_euler = (amp * s, 0, 0); J["kl"].rotation_euler = (0.15 + 0.75 * max(0, math.cos(p)), 0, 0); J["kr"].rotation_euler = (0.15 + 0.75 * max(0, -math.cos(p)), 0, 0)


def sled(M, name="sled"):
    """로켓 9개 썰매 (표식 없음). +x 앞. 원점 = 레일 윗면 가운데. 반환 (root, 불꽃 [(obj, nt)], 의자 empty)."""
    g = L.empty(name); fr = M["frame"]; st = M["steel"]
    P_ = [((-2.0, y, 0.32), (2.3, y, 0.32)) for y in (-0.9, 0.9)] + [((x, -0.9, 0.32), (x, 0.9, 0.32)) for x in (-2, -1.2, -0.4, 0.5, 1.4, 2.3)] + [((-1.1, y, 0.32), (-0.7, y * 0.6, 1.75)) for y in (-0.9, 0.9)] + [((1.9, y, 0.32), (0.6, y, 0.95)) for y in (-0.9, 0.9)] + [((-0.7, -0.54, 1.75), (-0.7, 0.54, 1.75)), ((0.6, -0.9, 0.95), (0.6, 0.9, 0.95)), ((-0.7, 0.54, 1.75), (-2.0, 0.9, 0.35)), ((-0.7, -0.54, 1.75), (-2.0, -0.9, 0.35))]
    struts(P_, 0.055, fr, "frame", g); L.box(4.2, 1.7, 0.05, loc=(0.1, 0, 0.36), mat=M["dark"], parent=g)
    [L.box(0.5, 0.26, 0.24, loc=(x, y, 0.12), mat=st, parent=g, bevel=0.03) for x in (-1.6, 1.9) for y in (-1.06, 1.06)]
    c = L.empty("seat", (-0.35, 0, 0.62), g); L.box(0.55, 0.62, 0.1, loc=(0.12, 0, -0.16), mat=M["dark"], parent=c, bevel=0.03); L.box(0.1, 0.62, 1.15, loc=(-0.24, 0, 0.42), mat=M["dark"], parent=c, rot=(0, -0.1, 0), bevel=0.03); L.box(0.12, 0.36, 0.3, loc=(-0.28, 0, 1.0), mat=M["red"], parent=c, bevel=0.04)
    r = L.empty("push", (-3.7, 0, 0), g); struts([((-1.9, y, 0.3), (1.6, y, 0.3)) for y in (-0.9, 0.9)] + [((x, -0.9, 0.3), (x, 0.9, 0.3)) for x in (-1.9, -0.2, 1.6)] + [((x, y, 0.3), (x, y, 1.6)) for x in (-1.4, 1.0) for y in (-0.72, 0.72)], 0.06, fr, "pf", r); [L.box(0.5, 0.26, 0.24, loc=(x, y, 0.12), mat=st, parent=r, bevel=0.03) for x in (-1.5, 1.2) for y in (-1.06, 1.06)]; J_ = []
    for i in range(3):
        for j in range(3):
            y, z = (i - 1) * 0.44, 0.6 + j * 0.44; L.cyl(0.19, 2.9, loc=(-0.2, y, z), rot=(0, math.pi / 2, 0), mat=M["white"], parent=r, verts=36, bevel=0.03); q = L.lathe([(0.1, 0), (0.17, 0.28)], mat=M["dark"], parent=r, steps=28); q.location = (-1.62, y, z); q.rotation_euler = (0, -math.pi / 2, 0)
            [L.torus(0.193, 0.014, loc=(x, y, z), rot=(0, math.pi / 2, 0), mat=st, parent=r, seg=40) for x in (-1.2, 0.8)]; o, nt = jet(f"j{i}{j}", (1.0, 0.48, 0.14), 5.0, 5.2, 0.34, 3); o.parent = r; o.location = (-1.85, y, z); o.rotation_euler = (0, -math.pi / 2, 0); J_.append((o, nt))
    return g, J_, c


def smats():
    return dict(frame=rusty("frm", (0.75, 0.42, 0.04), 0.12), steel=L.principled("st", (0.6, 0.62, 0.65), metal=1.0, rough=0.3), dark=L.principled("dk", (0.03, 0.03, 0.035), rough=0.5), red=L.principled("rd", (0.6, 0.04, 0.03), rough=0.5), white=L.principled("wh", (0.82, 0.82, 0.8), rough=0.35), suit=cloth("tan", (0.42, 0.36, 0.22)), skin=L.principled("skin", (0.62, 0.38, 0.27), rough=0.5, sss=0.15), visor=L.principled("vis", (0.015, 0.02, 0.03), rough=0.05, metal=0.5), strap=L.principled("strap", (0.3, 0.32, 0.2), rough=0.8), boot=L.principled("boot", (0.06, 0.035, 0.02), rough=0.5))


def rider(M, seat):
    """안전띠로 꽁꽁 묶여 앉은 사람 (seat 기준, +x 를 봄)."""
    g, J = figure(M["suit"], M["skin"], "helmet", M["white"], M["visor"], M["boot"], M["strap"], "rider"); g.parent = seat; g.location = (0.0, 0, 0.03); g.rotation_euler = (0, 0, math.pi / 2); pose(J, hl=(-1.5, 0, -0.06), hr=(-1.5, 0, 0.06), kl=(1.15, 0, 0), kr=(1.15, 0, 0), sl=(-0.5, 0, 0.06), sr=(-0.5, 0, -0.06), el=(-0.78, 0, 0.1), er=(-0.78, 0, -0.1))
    for x in (-0.085, 0.085): L.curve_tube([(x * 1.25, 0.09, 0.5), (x * 1.2, 0.0, 0.562), (x * 1.1, -0.085, 0.52), (x, -0.135, 0.42), (x * 0.8, -0.137, 0.25), (x * 0.4, -0.13, 0.07)], radius=0.02, flat=(0.05, 0.008), mat=M["strap"], parent=g)
    for z, r in ((0.05, 0.176), (0.3, 0.2)): q = L.torus(r, 0.017, loc=(0, 0, z), mat=M["strap"], parent=g, seg=48); q.scale = (1, 0.72, 1.6)
    for z in (-0.18, -0.34): [setattr(L.torus(0.092, 0.014, loc=(0, 0, z), mat=M["strap"], parent=J[n], seg=32), "scale", (1, 1, 1.8)) for n in ("hl", "hr")]
    L.box(0.07, 0.02, 0.06, loc=(0, -0.15, 0.17), mat=M["steel"], parent=g, bevel=0.01); return g, J


def desert(M, streak=1.0, haze=1.2, elev=30, rot=60, strength=0.13):
    """낮의 하얀 사막 + 레일. 반환 (땅 NT 'mp', 침목들, 덤불들)."""
    day_sky(elev=elev, rot=rot, strength=strength * 0.72, haze=haze * 0.6); sun(direction=Vector((0.35, 0.6, -0.42)).normalized(), energy=5.6, angle=0.6, color=(1, 0.94, 0.84))
    nt = NT("playa"); tc = nt.n("ShaderNodeTexCoord").outputs["Object"]; mp = nt.n("ShaderNodeMapping", "mp"); nt.l(tc, mp.inputs[0]); mp.inputs["Scale"].default_value = (1 / streak, 1, 1); n1 = noise(nt, mp.outputs[0], 0.12, 9.0); n2 = noise(nt, mp.outputs[0], 2.2, 8.0, 0.65)
    c = mixc(nt, nt.mr(n1, 0.35, 0.65), (0.62, 0.45, 0.29), (0.45, 0.29, 0.17)); c = mixc(nt, nt.mr(n2, 0.42, 0.78, 0, 0.6), c, (0.2, 0.13, 0.08)); pb = nt.n("ShaderNodeBsdfPrincipled", Roughness=0.95); nt.l(c, pb.inputs["Base Color"]); bp = nt.n("ShaderNodeBump", Strength=0.7, Distance=0.12); nt.l(nt.math("ADD", n1, nt.math("MULTIPLY", n2, 0.4)), bp.inputs["Height"]); nt.l(bp.outputs[0], pb.inputs["Normal"]); nt.l(pb.outputs[0], nt.out.inputs[0])
    L.box(3000, 3000, 0.1, loc=(0, 0, -0.75), mat=nt.m); n = 200; fs = 7000.0; x = np.linspace(-fs / 2, fs / 2, n); X, Y = np.meshgrid(x, x); H = 420 * np.abs(fbm(n, 6, 8, 9)) * np.clip((np.hypot(X, Y) - 1500) / 900, 0, 1) - 6; heightfield(H.astype(np.float32), fs, mat=ground_mat("mtn", (0.36, 0.25, 0.2), (0.22, 0.15, 0.13), 0.006, 0.6, 8).m, name="mtn")
    con = L.principled("con", (0.5, 0.48, 0.44), rough=0.9); [L.box(900, 0.5, 0.62, loc=(0, y, -0.42), mat=con) for y in (-1.06, 1.06)]; [L.box(900, 0.13, 0.11, loc=(0, y, -0.055), mat=M["steel"]) for y in (-1.06, 1.06)]; T = []; b = L.box(0.3, 1.7, 0.2, mat=con); b.hide_render = True
    T = [inst(b.data, (k * 2.2 - 110, 0, -0.62)) for k in range(100)]; cl = L.box(0.2, 0.46, 0.09, mat=M["dark"]); cl.hide_render = True; T += [inst(cl.data, (k * 2.2 - 110, y, -0.09)) for k in range(100) for y in (-1.06, 1.06)]; rnd = random.Random(5); bm = blob_mesh("bush", L.add_bump(L.principled("bush", (0.13, 0.15, 0.06), rough=1), "noise", 5, 1.0, 0.3), 3); B = []
    for k in range(150): y = rnd.choice((-1, 1)) * rnd.uniform(5, 90); q = rnd.uniform(0.25, 0.8); o = inst(bm, (0, y, -0.55), (q, q, q * 0.6)); B.append((o, rnd.uniform(-160, 160), y))
    return nt, T, B


def scroll(D, d):
    """땅을 d m 뒤로 흘림 (썰매는 제자리)."""
    nt, T, B = D; mp = nt.t.nodes["mp"]; mp.inputs["Location"].default_value[0] = d * mp.inputs["Scale"].default_value[0]
    for i, o in enumerate(T): k = i % 100; o.location.x = ((k * 2.2 - d) % 220) - 110
    for o, x, y in B: o.location.x = ((x - d + 160) % 320) - 160


def holo(name, color, strength=1.5, power=1.6):
    """엑스레이처럼 비치는 몸: 가장자리만 밝은 빛 (뒤가 비침). 'st' 세기."""
    nt = NT(name); lw = nt.n("ShaderNodeLayerWeight", Blend=0.5); st = nt.n("ShaderNodeMath", "st", _operation="MULTIPLY"); st.inputs[1].default_value = strength; nt.l(nt.math("POWER", lw.outputs["Facing"], power), st.inputs[0])
    em = nt.n("ShaderNodeEmission", Color=(*color, 1)); nt.l(st.outputs[0], em.inputs["Strength"]); tr = nt.n("ShaderNodeBsdfTransparent"); ad = nt.n("ShaderNodeAddShader"); nt.l(tr.outputs[0], ad.inputs[0]); nt.l(em.outputs[0], ad.inputs[1]); nt.l(ad.outputs[0], nt.out.inputs[0]); return nt


def flesh(name, a, b, scale=4.0, bump=0.35, dist=0.03, rough=0.3, coat=0.7, em=None, es=0.0):
    """젖은 살결: 두 색 얼룩 + 가는 결 + 반짝임."""
    nt = NT(name); tc = nt.n("ShaderNodeTexCoord").outputs["Object"]; n1 = noise(nt, tc, scale, 7.0); n2 = noise(nt, tc, scale * 7, 5.0); pb = nt.n("ShaderNodeBsdfPrincipled", "pb", Roughness=rough); pb.inputs["Coat Weight"].default_value = coat; pb.inputs["Coat Roughness"].default_value = 0.08
    nt.l(mixc(nt, nt.mr(n1, 0.38, 0.66), a, b), pb.inputs["Base Color"]); bp = nt.n("ShaderNodeBump", Strength=bump, Distance=dist); nt.l(nt.math("ADD", n1, nt.math("MULTIPLY", n2, 0.35)), bp.inputs["Height"]); nt.l(bp.outputs[0], pb.inputs["Normal"])
    if em: pb.inputs["Emission Color"].default_value = (*em, 1); pb.inputs["Emission Strength"].default_value = es
    nt.l(pb.outputs[0], nt.out.inputs[0]); return nt


def heart(name="heart", ghost=None):
    """사람 심장 (길이 약 2, 끝이 −z 왼쪽 아래). 큰 혈관·겉 혈관 포함. ghost = 비치는 재질이면 몸통에 씀. 반환 (root, 박동 함수, 몸통 재질 NT)."""
    g = L.empty(name); m = flesh("hm", (0.42, 0.03, 0.03), (0.62, 0.16, 0.1), 2.2, 0.45, 0.06); ar = flesh("ar", (0.62, 0.1, 0.07), (0.75, 0.26, 0.18), 3); ve = flesh("ve", (0.1, 0.09, 0.32), (0.2, 0.16, 0.42), 3)
    els = [dict(type="ELLIPSOID", co=(0.05, 0, -0.15), r=1.0, size=(0.72, 0.62, 0.86)), dict(type="ELLIPSOID", co=(0.28, -0.05, -0.62), r=0.8, size=(0.55, 0.5, 0.66)), dict(type="ELLIPSOID", co=(-0.42, -0.08, 0.2), r=0.66, size=(0.62, 0.62, 0.8)), dict(type="ELLIPSOID", co=(0.38, 0.12, 0.42), r=0.55, size=(0.7, 0.6, 0.55))]
    b = L.metaball_mesh("hb", els, resolution=0.035, threshold=0.6, mat=ghost.m if ghost else m.m); b.parent = g
    tb = lambda p, r, mt: L.curve_tube([Vector(q) for q in p], radius=r, mat=mt, parent=g)
    V = [tb([(0.02, 0.02, 0.35), (-0.02, -0.02, 0.8), (0.1, 0.05, 1.12), (0.4, 0.18, 1.16), (0.58, 0.32, 0.85), (0.6, 0.42, 0.1), (0.58, 0.45, -1.4)], 0.17, ar.m)] + [tb([(0.08 + k * 0.16, 0.06 + k * 0.05, 1.12), (0.02 + k * 0.2, 0.05 + k * 0.05, 1.7)], 0.065, ar.m) for k in range(3)] + [tb([(-0.52, 0.0, 0.2), (-0.5, 0.02, 0.8), (-0.46, 0.05, 1.9)], 0.15, ghost.m if ghost else ve.m), tb([(-0.45, 0.1, 0.0), (-0.45, 0.16, -0.8), (-0.44, 0.2, -1.6)], 0.15, ve.m), tb([(0.12, -0.24, 0.3), (0.2, -0.2, 0.78), (0.42, 0.05, 0.86), (0.95, 0.2, 0.8)], 0.14, ve.m)]
    if not ghost:
        rnd = random.Random(8); dg = bpy.context.evaluated_depsgraph_get()
        def crawl(a, z0, dz, da, n, r, mt):
            pts = []
            for i in range(n):
                h = L.surface_hit(b, Vector((0.08, 0, z0 - dz * i)), Vector((math.cos(a), math.sin(a), 0.0)))
                if h: pts.append(Vector(h[0]) * 1.005)
                a += da + rnd.uniform(-0.09, 0.09)
            if len(pts) > 2: tb(pts, r, mt)
            return a
        for a, da, r, mt in ((-1.75, 0.045, 0.036, ar.m), (-1.35, 0.03, 0.024, ve.m), (-2.5, 0.06, 0.03, ar.m), (-0.6, -0.05, 0.028, ar.m), (0.6, 0.05, 0.03, ve.m), (2.2, 0.04, 0.03, ar.m)):
            crawl(a, 0.32, 0.12, da, 10, r, mt)
            for k in range(4): crawl(a + da * (k * 2 + 1), 0.2 - 0.24 * k, 0.07, rnd.choice((-0.17, 0.17)), 6, r * 0.5, mt)

    def beat(f, T=62.0):
        u = (f % T) / T; k = math.exp(-((u - 0.12) / 0.06) ** 2) + 0.6 * math.exp(-((u - 0.34) / 0.07) ** 2); g.scale = (1 - 0.05 * k, 1 - 0.05 * k, 1 - 0.035 * k); return k
    return g, beat, m


def coin(M_=None):
    """상장 메달 (특정 상 모양 아님): 금빛 원판 + 테 + 월계수 잎 + 별."""
    g = L.empty("coin"); au = L.principled("au", (0.95, 0.6, 0.16), metal=1.0, rough=0.2); L.add_bump(au, "noise", 40, 0.12, 0.01); a2 = L.principled("au2", (1.0, 0.72, 0.28), metal=1.0, rough=0.12)
    L.lathe([(0, 0.06), (0.88, 0.06), (0.9, 0.1), (1.0, 0.1), (1.02, 0.06), (1.02, -0.06), (1.0, -0.1), (0.9, -0.1), (0.88, -0.06), (0, -0.06)], mat=au, parent=g, steps=160)
    for sg in (1, -1):
        for k in range(15):
            for q in (-1, 1): a = math.radians(-62 + k * 9.6) if sg else 0; a = math.pi / 2 + sg * math.radians(28 + k * 9.6); o = L.sphere(1, loc=(0.66 * math.cos(a) * (1 + 0.075 * q), 0.66 * math.sin(a) * (1 + 0.075 * q), 0.07), mat=a2, parent=g, seg=16); o.scale = (0.035, 0.085, 0.02); o.rotation_euler = (0, 0, a + sg * q * 0.55)
    v = [(0, 0, 0.13)] + [((0.3 if k % 2 == 0 else 0.125) * math.sin(k * math.pi / 5), (0.3 if k % 2 == 0 else 0.125) * math.cos(k * math.pi / 5), 0.062) for k in range(10)]; me = bpy.data.meshes.new("star"); me.from_pydata(v, [], [(0, 1 + (k + 1) % 10, 1 + k) for k in range(10)]); me.materials.append(a2); o = bpy.data.objects.new("star", me); bpy.context.collection.objects.link(o); o.parent = g
    return g


def bug_mesh(mat, fmat, turns=2.6, ln=3.0, R=0.3, r=0.2):
    """나사 모양 세균 (가상 확대 모형): 꼬인 몸 + 꼬리털 5개. 반환 (몸 메시, 꼬리 메시). +x 머리."""
    n = 60; b = L.curve_tube([((i / n - 0.5) * ln, R * math.cos(i / n * turns * 6.283) * (1 - 0.35 * abs(2 * i / n - 1) ** 4), R * math.sin(i / n * turns * 6.283) * (1 - 0.35 * abs(2 * i / n - 1) ** 4)) for i in range(n + 1)], radius=r, mat=mat); e = []
    for s_, i in ((-1, 0), (1, n)): p = ((i / n - 0.5) * ln, R * 0.65 * math.cos(i / n * turns * 6.283), R * 0.65 * math.sin(i / n * turns * 6.283)); q = L.sphere(r, loc=p, mat=mat, seg=24); e.append(q)
    F = [L.curve_tube([(-ln / 2 - 2.6 * j / 24, R * 0.65 + 0.07 * math.cos(a) + (0.05 + 0.5 * j / 24) * math.cos(a) * 0.6 + 0.16 * math.sin(j * 0.75 + a), 0.07 * math.sin(a) + (0.05 + 0.5 * j / 24) * math.sin(a) * 0.6 + 0.16 * math.cos(j * 0.75 + a)) for j in range(25)], radius=0.022, mat=fmat) for a in (0, 1.25, 2.5, 3.75, 5.0)]
    def join(obs, name):
        bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in obs]; bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.convert(target="MESH"); bpy.ops.object.join(); o = bpy.context.object; o.name = name; o.hide_render = True; return o.data
    return join([b] + e, "bugb"), join(F, "bugf")


def high_sky(alt=120.0, R=6000.0, rot=(0.7, 0.35, 1.9), sun_dir=(0.45, 0.6, -0.5), cover=0.06, stars=0.25):
    """성층권(약 31km): 새까만 하늘, 거의 평평하지만 살짝 둥근 지평선, 얇은 푸른 공기층, 발밑 구름. 1 단위 = 1 m 크기의 사람이 원점."""
    E = leo(sun_dir, R=R, alt=alt, rot=rot, stars=stars, lights=0.0, cover=cover); sun(direction=Vector(sun_dir).normalized(), energy=5.0, angle=0.5); sun(direction=(0.1, 0.35, 0.93), energy=0.9, color=(0.55, 0.75, 1), angle=40); return E


def jumper(M, name="jump"):
    """여압복 입은 사람: 초록 옷 + 하얀 헬멧 + 등·가슴 장비."""
    su = cloth("gsuit", (0.16, 0.2, 0.09)); g, J = figure(su, M["skin"], "helmet", M["white"], M["visor"], M["boot"], M["dark"], name, 1.28); wb = L.principled("web", (0.55, 0.5, 0.36), rough=0.85)
    L.box(0.4, 0.2, 0.52, loc=(0, 0.21, 0.26), mat=wb, parent=g, bevel=0.05); L.box(0.36, 0.15, 0.2, loc=(0, -0.2, 0.05), mat=wb, parent=g, bevel=0.03); L.box(0.4, 0.26, 0.2, loc=(0, 0.2, -0.13), mat=M["red"], parent=g, bevel=0.04)
    for x in (-0.12, 0.12): L.curve_tube([(x, 0.16, 0.5), (x, 0.0, 0.6), (x * 0.95, -0.15, 0.45), (x * 0.9, -0.18, 0.16)], radius=0.02, flat=(0.05, 0.01), mat=wb, parent=g)
    [L.torus(0.075, 0.016, loc=(0, 0, z), mat=M["steel"], parent=J[n], seg=32) for n, z in (("el", -0.22), ("er", -0.22))]; return g, J


def gondola(M):
    """문 없는 작은 곤돌라 (표식 없음). 원점 = 바닥 앞 가장자리, −y 가 열린 쪽."""
    g = L.empty("gon"); st = M["steel"]; L.box(1.5, 1.3, 0.12, loc=(0, 0.65, -0.06), mat=M["dark"], parent=g, bevel=0.02); P_ = []
    for a in ((-0.75, 0.0), (0.75, 0.0), (-0.75, 1.3), (0.75, 1.3)): P_ += [((a[0], a[1], 0), (a[0], a[1], 2.1)), ((a[0], a[1], 2.1), (0, 0.65, 4.6))]
    for z in (0.7, 1.4, 2.1): P_ += [((-0.75, 0, z), (-0.75, 1.3, z)), ((0.75, 0, z), (0.75, 1.3, z)), ((-0.75, 1.3, z), (0.75, 1.3, z))]
    P_ += [((-0.75, 0, 2.1), (0.75, 0, 2.1)), ((0, 0.65, 4.6), (0, 0.65, 40))]; struts(P_, 0.028, st, "gf", g); foilm = foil("gfoil", (0.85, 0.82, 0.75)); L.box(1.44, 0.03, 1.3, loc=(0, 1.28, 0.68), mat=foilm, parent=g); [L.box(0.03, 1.2, 0.66, loc=(x, 0.66, 0.36), mat=foilm, parent=g) for x in (-0.74, 0.74)]
    [L.box(0.36, 0.26, 0.4, loc=(-0.45 + k * 0.45, 1.08, 0.25), mat=M[("white", "dark", "red")[k]], parent=g, bevel=0.03) for k in range(3)]; [L.cyl(0.1, 0.6, loc=(x, 0.95, 0.32), mat=M["white"], parent=g, verts=32, bevel=0.04) for x in (-0.62, 0.62)]
    for k in range(10): L.box(0.13, 0.03, 0.16, loc=(-0.6 + k * 0.133, 0.0, -0.18), mat=M["dark"], parent=g)
    return g


def balloon(R=28.0, tall=1.0, name="bal"):
    """얇은 헬륨 풍선 (위는 둥글고 아래로 길게 모임), 세로 이음줄. 원점 = 아래 매듭."""
    g = L.empty(name); pr = [(0.05, 0.0)]; n = 40
    for i in range(1, n + 1): u = i / n; a = u * math.pi; r = R * math.sin(a) ** (0.9) * (0.35 + 0.65 * u) ** 0.8 * 1.15; pr.append((max(0.02, r), R * 2.3 * tall * (1 - math.cos(a)) / 2))
    m = principled_film(name + "m"); o = L.lathe(pr, mat=m, parent=g, steps=96); sm_ = L.principled(name + "sm", (0.75, 0.78, 0.82), rough=0.5); [L.curve_tube([(r * 1.002 * math.cos(k * 6.28319 / 24), r * 1.002 * math.sin(k * 6.28319 / 24), z) for r, z in pr[::4]], radius=R * 0.0022, mat=sm_, parent=g) for k in range(24)]; return g


def principled_film(name):
    m = L.principled(name, (0.86, 0.9, 0.95), rough=0.16, coat=0.6, emit=(0.7, 0.85, 1.0), estr=0.03); b = [q for q in m.node_tree.nodes if q.type == "BSDF_PRINCIPLED"][0]; t = m.node_tree; lw = t.nodes.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = 0.35; mr = t.nodes.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = 0.42; mr.inputs["To Max"].default_value = 1.0; t.links.new(lw.outputs["Facing"], mr.inputs["Value"]); t.links.new(mr.outputs[0], b.inputs["Alpha"]); return m
