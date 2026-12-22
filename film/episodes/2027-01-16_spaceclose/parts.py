"""우주 롱폼 공통 부품: 땅 편 parts(재질·봉·물방울·숲)를 불러 쓰고, 낮은 궤도의 지구·우주복·우주선들을 더함. 단위 m (지구만 축소)."""
import math, random, sys, importlib.util
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
_spec = importlib.util.spec_from_file_location("dh_parts", HERE.parent / "2027-01-12_deephole" / "parts.py")
D = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(D)
from film import lib3d as L
import bpy
import numpy as np
from mathutils import Vector

for _k in ("sm reset look NT sun point portrait_lens day_sky heightfield set_heights fbm fireball_mat space_world earth cloud_volume mixc noise ground_mat struts derrick rusty inst blob_mesh "
           "polar set_polar calm_water fallwater flame_mat flame_mesh spray snowflakes move_flakes forest tree_protos at720 person GP NP").split():
    globals()[_k] = getattr(D, _k)


def leo(sun_dir, R=420.0, alt=30.0, rot=(0.7, 0.35, 1.9), lights=1.0, stars=0.7, cover=0.0):
    """낮은 궤도: 발밑에 둥근 지구. 우주선은 원점 근처. 반환 지구 물체 (돌리면 땅이 흘러감)."""
    space_world(star_strength=stars)
    g, e = earth(R, loc=(0, 0, -R - alt), sun_dir=tuple(sun_dir), rot=rot, lights=lights, atmo=1.3)
    # 가까이서 봐도 선명하게: 바다색·땅색 대비 + 노이즈로 만든 자잘한 구름 (한 번 휘저은 좌표)
    t = e.data.materials[0].node_tree; pb = [n for n in t.nodes if n.type == "BSDF_PRINCIPLED"][0]; src = pb.inputs["Base Color"].links[0].from_socket
    hs = t.nodes.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 1.35; hs.inputs["Value"].default_value = 0.62; t.links.new(src, hs.inputs["Color"]); t.links.new(hs.outputs[0], pb.inputs["Base Color"])
    nt = NT("clouds2"); tc = nt.n("ShaderNodeTexCoord").outputs["Object"]; sc = nt.n("ShaderNodeVectorMath", _operation="SCALE"); sc.inputs["Scale"].default_value = 1.0 / R; nt.l(tc, sc.inputs[0]); p = sc.outputs[0]
    w1 = nt.n("ShaderNodeTexNoise", Scale=4.0, Detail=3.0); nt.l(p, w1.inputs["Vector"]); wa = nt.n("ShaderNodeVectorMath", _operation="MULTIPLY_ADD"); nt.l(w1.outputs["Color"], wa.inputs[0]); wa.inputs[1].default_value = (0.42,) * 3; nt.l(p, wa.inputs[2])
    big = noise(nt, wa.outputs[0], 5.5, 5.0, 0.5); fine = noise(nt, wa.outputs[0], 26.0, 12.0, 0.66); d = nt.math("ADD", nt.math("MULTIPLY", big, 0.62), nt.math("MULTIPLY", fine, 0.46)); al = nt.mr(d, 0.565 - cover, 0.70 - cover, 0.0, 0.96, "SMOOTHSTEP")
    b = nt.n("ShaderNodeBsdfPrincipled", Roughness=0.95); b.inputs["Base Color"].default_value = (0.9, 0.92, 0.95, 1); bp = nt.n("ShaderNodeBump", Strength=0.7, Distance=R * 0.006); nt.l(d, bp.inputs["Height"]); nt.l(bp.outputs[0], b.inputs["Normal"]); tr = nt.n("ShaderNodeBsdfTransparent"); mx = nt.n("ShaderNodeMixShader"); nt.l(al, mx.inputs[0]); nt.l(tr.outputs[0], mx.inputs[1]); nt.l(b.outputs[0], mx.inputs[2]); nt.l(mx.outputs[0], nt.out.inputs[0])
    for o in g.children:
        if o.name.startswith("clouds"): o.data.materials.clear(); o.data.materials.append(nt.m); o.scale = (0.9965,) * 3
    return g


def mats():
    M = dict(suit=cloth("suit", (0.82, 0.82, 0.8)), orange=cloth("orange", (0.85, 0.24, 0.04)), red=L.principled("red", (0.7, 0.03, 0.02), rough=0.5), steel=L.principled("st", (0.6, 0.62, 0.65), metal=1.0, rough=0.28),
             dark=L.principled("dk", (0.025, 0.025, 0.03), rough=0.45), white=panel("wh", (0.8, 0.8, 0.78)), grey=panel("gr", (0.32, 0.33, 0.35)), green=panel("grn", (0.17, 0.22, 0.17)),
             visor=L.principled("vis", (0.95, 0.6, 0.18), metal=1.0, rough=0.04), glass=L.principled("gl", (0.02, 0.03, 0.05), rough=0.03, metal=0.4), gold=foil("mli", (0.9, 0.6, 0.18)), silver=foil("sil", (0.75, 0.76, 0.78)), solar=solar())
    return M


def cloth(name, col):
    nt = NT(name); tc = nt.n("ShaderNodeTexCoord").outputs["Object"]; n1 = noise(nt, tc, 9, 6.0); n2 = noise(nt, tc, 60, 4.0)
    pb = nt.n("ShaderNodeBsdfPrincipled", Roughness=0.78); nt.l(mixc(nt, nt.mr(n1, 0.4, 0.75, 0, 0.35), col, tuple(c * 0.62 for c in col)), pb.inputs["Base Color"])
    bp = nt.n("ShaderNodeBump", Strength=0.55, Distance=0.02); nt.l(nt.math("ADD", n1, nt.math("MULTIPLY", n2, 0.3)), bp.inputs["Height"]); nt.l(bp.outputs[0], pb.inputs["Normal"]); nt.l(pb.outputs[0], nt.out.inputs[0]); return nt.m


def panel(name, col, k=2.2):
    nt = NT(name); tc = nt.n("ShaderNodeTexCoord").outputs["Object"]; br = nt.n("ShaderNodeTexBrick", Scale=k); br.inputs["Mortar Size"].default_value = 0.012; br.inputs["Color1"].default_value = (*col, 1); br.inputs["Color2"].default_value = (*[c * 0.84 for c in col], 1); br.inputs["Mortar"].default_value = (*[c * 0.25 for c in col], 1)
    s = nt.n("ShaderNodeSeparateXYZ"); nt.l(tc, s.inputs[0]); c = nt.n("ShaderNodeCombineXYZ"); nt.l(nt.math("ADD", s.outputs["X"], nt.math("MULTIPLY", s.outputs["Y"], 0.7)), c.inputs[0]); nt.l(s.outputs["Z"], c.inputs[1]); nt.l(c.outputs[0], br.inputs["Vector"])
    n1 = noise(nt, tc, 3.0, 8.0, 0.7); pb = nt.n("ShaderNodeBsdfPrincipled", Roughness=0.48, Metallic=0.15); nt.l(mixc(nt, nt.mr(n1, 0.5, 0.8, 0, 0.5), br.outputs[0], tuple(v * 0.45 for v in col)), pb.inputs["Base Color"])
    bp = nt.n("ShaderNodeBump", Strength=0.4, Distance=0.02); nt.l(br.outputs["Fac"], bp.inputs["Height"]); bp.invert = True; nt.l(bp.outputs[0], pb.inputs["Normal"]); nt.l(pb.outputs[0], nt.out.inputs[0]); return nt.m


def foil(name, col):
    m = L.principled(name, col, metal=1.0, rough=0.24); return L.add_bump(m, "noise", 14, 0.9, 0.05)


def solar():
    nt = NT("solar"); tc = nt.n("ShaderNodeTexCoord").outputs["Object"]; s = nt.n("ShaderNodeSeparateXYZ"); nt.l(tc, s.inputs[0])
    ln = lambda o, k: nt.mr(nt.math("ABSOLUTE", nt.math("SINE", nt.math("MULTIPLY", o, k))), 0.07, 0.0)
    g = nt.math("MAXIMUM", nt.math("MAXIMUM", ln(s.outputs["X"], 7.0), ln(s.outputs["Y"], 7.0)), ln(s.outputs["Z"], 7.0)); pb = nt.n("ShaderNodeBsdfPrincipled", Roughness=0.16, Metallic=0.5)
    nt.l(mixc(nt, g, (0.02, 0.045, 0.17), (0.55, 0.5, 0.4)), pb.inputs["Base Color"]); nt.l(pb.outputs[0], nt.out.inputs[0]); return nt.m


def limb(a, b, r0, r1, mat, g, n=6, store=None, hand=None):
    """주름진 우주복 팔다리: 겹친 타원구 n개 a→b."""
    a, b = Vector(a), Vector(b); d = b - a; q = d.to_track_quat("Z", "Y").to_euler(); st = d.length / n
    for i in range(n):
        t = (i + 0.5) / n; r = r0 + (r1 - r0) * t; o = L.sphere(1, loc=a + d * t, mat=mat, parent=g, seg=28, name="lb"); o.rotation_euler = q; o.scale = (r, r, st * 1.02)
        if store is not None: store.append((o, tuple(o.scale)))
    return b


def suit(M, pose="float", body="suit", pack="emu", name="astro"):
    """우주복 입은 사람 (얼굴 안 보임, 금빛 바이저). 원점 = 가슴, +z 머리, −y 앞. 반환 (root, 부푸는 물체들)."""
    g = L.empty(name); m = M[body]; S = []
    def el(loc, sc, mat=m, puff=True, seg=40): o = L.sphere(1, loc=loc, mat=mat, parent=g, seg=seg); o.scale = sc; (S.append((o, tuple(sc))) if puff else None); return o
    el((0, 0, -0.02), (0.235, 0.17, 0.27)); el((0, 0, -0.3), (0.215, 0.165, 0.18)); L.torus(0.2, 0.025, loc=(0, 0, -0.2), mat=M["steel"], parent=g, seg=48)
    P_ = dict(float=dict(la=((-0.24, -0.02, 0.12), (-0.47, -0.16, 0.0), (-0.52, -0.42, 0.12)), ra=((0.24, -0.02, 0.12), (0.5, -0.1, 0.1), (0.66, -0.3, 0.3)), ll=((-0.11, 0, -0.38), (-0.17, -0.2, -0.74), (-0.2, 0.05, -1.08)), rl=((0.11, 0, -0.38), (0.2, -0.1, -0.78), (0.24, 0.14, -1.12))),
              reach=dict(la=((-0.24, 0, 0.14), (-0.36, -0.1, 0.42), (-0.22, -0.2, 0.74)), ra=((0.24, 0, 0.14), (0.37, -0.12, 0.4), (0.24, -0.24, 0.72)), ll=((-0.11, 0, -0.38), (-0.14, -0.06, -0.8), (-0.16, 0.1, -1.18)), rl=((0.11, 0, -0.38), (0.13, 0.0, -0.8), (0.18, 0.2, -1.16))),
              star=dict(la=((-0.24, 0, 0.12), (-0.52, -0.05, 0.16), (-0.84, -0.1, 0.24)), ra=((0.24, 0, 0.12), (0.52, -0.05, 0.14), (0.84, -0.12, 0.18)), ll=((-0.12, 0, -0.38), (-0.27, -0.04, -0.77), (-0.42, 0.0, -1.14)), rl=((0.12, 0, -0.38), (0.27, -0.04, -0.77), (0.42, 0.0, -1.14))),
              work=dict(la=((-0.24, -0.02, 0.12), (-0.38, -0.26, 0.0), (-0.16, -0.54, 0.1)), ra=((0.24, -0.02, 0.12), (0.4, -0.24, 0.02), (0.18, -0.56, 0.16)), ll=((-0.11, 0, -0.38), (-0.16, -0.12, -0.76), (-0.18, 0.12, -1.1)), rl=((0.11, 0, -0.38), (0.17, -0.18, -0.74), (0.2, 0.02, -1.1))),
              stand=dict(la=((-0.24, 0, 0.12), (-0.36, -0.03, -0.14), (-0.36, -0.14, -0.4)), ra=((0.24, 0, 0.12), (0.36, -0.03, -0.14), (0.36, -0.14, -0.4)), ll=((-0.12, 0, -0.38), (-0.14, -0.05, -0.74), (-0.15, 0.02, -1.08)), rl=((0.12, 0, -0.38), (0.14, 0.02, -0.74), (0.16, 0.06, -1.08))))[pose]
    for k, r in (("la", (0.115, 0.092, 0.075)), ("ra", (0.115, 0.092, 0.075)), ("ll", (0.145, 0.118, 0.1)), ("rl", (0.145, 0.118, 0.1))):
        a, b, c = P_[k]; limb(a, b, r[0], r[1], m, g, 5, S); limb(b, c, r[1], r[2], m, g, 5, S); d = (Vector(c) - Vector(b)).normalized(); q = d.to_track_quat("Z", "Y").to_euler()
        rg = L.torus(r[2] * 0.95, 0.016, loc=c, mat=M["steel"], parent=g, seg=40); rg.rotation_euler = q
        if k in ("la", "ra"):
            h = Vector(c) + d * 0.08; el(h, (0.058, 0.05, 0.08), M["dark"] if body == "suit" and pack == "emu" else m); [limb(h + d * 0.04 + Vector((0.025 * (j - 1.5), 0, 0)), h + d * (0.14 - 0.01 * abs(j - 1.5)) + Vector((0.034 * (j - 1.5), -0.03, 0)), 0.017, 0.014, m, g, 3, S) for j in range(4)]
        else: o = el(Vector(c) + d * 0.07 + Vector((0, -0.06, 0)), (0.085, 0.16, 0.075), M["dark"] if pack == "berkut" else m)
    hs = el((0, -0.005, 0.42), (0.165, 0.175, 0.175), M["white"] if pack != "berkut" else m, False, 64); v = el((0, -0.052, 0.425), (0.142, 0.145, 0.128), M["visor"], False, 64); L.torus(0.15, 0.022, loc=(0, 0, 0.265), mat=M["red"] if pack == "berkut" else M["steel"], parent=g, seg=56)
    if pack == "emu":
        L.box(0.48, 0.24, 0.66, loc=(0, 0.25, 0.02), mat=M["white"], parent=g, bevel=0.05); L.box(0.3, 0.13, 0.17, loc=(0, -0.2, 0.04), mat=M["white"], parent=g, bevel=0.025); [L.box(0.05, 0.05, 0.03, loc=(sx * 0.155, -0.08, 0.57), mat=L.glow("hl", (1, 0.95, 0.85), 18), parent=g) for sx in (-1, 1)]; [L.box(0.24, 0.02, 0.03, loc=(0, -0.155, -0.52 - k * 0.0), mat=M["red"], parent=g) for k in range(0)]
    elif pack == "berkut":
        [L.cyl(0.075, 0.44, loc=(sx * 0.09, 0.22, 0.02), mat=M["white"], parent=g, bevel=0.03, verts=32) for sx in (-1, 1)]; L.box(0.12, 0.06, 0.09, loc=(0.06, -0.19, 0.02), mat=M["steel"], parent=g, bevel=0.01)
    return g, S


def puff(S, k, axial=0.25):
    for o, (a, b, c) in S: o.scale = (a * (1 + k), b * (1 + k), c * (1 + k * axial))


def tether(pts_fn, mat, r=0.012, n=40, name="teth"):
    """매 장 모양이 바뀌는 줄. 반환 set(f)."""
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 3; sp = cu.splines.new("POLY"); sp.points.add(n - 1); o = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(o); cu.materials.append(mat)
    def set_(f): [setattr(sp.points[i], "co", (*pts_fn(i / (n - 1), f), 1)) for i in range(n)]
    return set_


def plume(name="plume", col=(0.75, 0.85, 1.0), strength=2.2, ln=5.0, r=0.8):
    """분사기 불기둥 (원점에서 +z 로 퍼짐). 'st' 세기."""
    nt = NT(name); tc = nt.n("ShaderNodeTexCoord").outputs["Object"]; s = nt.n("ShaderNodeSeparateXYZ"); nt.l(tc, s.inputs[0]); z = nt.math("DIVIDE", s.outputs["Z"], ln); rr = nt.math("SQRT", nt.math("ADD", nt.math("MULTIPLY", s.outputs["X"], s.outputs["X"]), nt.math("MULTIPLY", s.outputs["Y"], s.outputs["Y"])))
    e = nt.mr(nt.math("DIVIDE", rr, nt.math("ADD", nt.math("MULTIPLY", z, r), 0.03)), 1.0, 0.0, 0.0, 1.0, "SMOOTHSTEP"); f = nt.math("MULTIPLY", e, nt.math("DIVIDE", nt.math("POWER", nt.math("SUBTRACT", 1.0, z, True), 2.0), nt.math("ADD", nt.math("MULTIPLY", z, r), 0.10))); st = nt.n("ShaderNodeMath", "st", _operation="MULTIPLY"); st.inputs[1].default_value = strength; nt.l(f, st.inputs[0])
    em = nt.n("ShaderNodeEmission", Color=(*col, 1)); nt.l(st.outputs[0], em.inputs["Strength"]); nt.l(em.outputs[0], nt.out.inputs["Volume"]); nt.m.cycles.volume_step_rate = 2.0
    o = L.lathe([(0.02, 0), (r * 0.5, ln * 0.5), (r, ln), (0, ln)], mat=nt.m, steps=32, name=name); o.visible_shadow = False; return o, nt


def jet(name="jet", col=(0.75, 0.85, 1.0), strength=2.2, ln=5.0, r=0.8, shells=5):
    """분사 불꽃 (겹친 빛 원뿔, 원점에서 +z 로 퍼짐). 큰 장면에서도 잘 보임. 'st' 세기."""
    nt = NT(name); tc = nt.n("ShaderNodeTexCoord").outputs["Object"]; s = nt.n("ShaderNodeSeparateXYZ"); nt.l(tc, s.inputs[0]); z = nt.math("DIVIDE", s.outputs["Z"], ln); lw = nt.n("ShaderNodeLayerWeight", Blend=0.5)
    core = nt.math("POWER", nt.math("SUBTRACT", 1.0, lw.outputs["Facing"], True), 1.5); k = nt.math("MULTIPLY", core, nt.math("POWER", nt.math("SUBTRACT", 1.0, z, True), 2.4)); st = nt.n("ShaderNodeMath", "st", _operation="MULTIPLY"); st.inputs[1].default_value = strength; nt.l(k, st.inputs[0])
    em = nt.n("ShaderNodeEmission", Color=(*col, 1)); nt.l(st.outputs[0], em.inputs["Strength"]); tr = nt.n("ShaderNodeBsdfTransparent"); ad = nt.n("ShaderNodeAddShader"); nt.l(tr.outputs[0], ad.inputs[0]); nt.l(em.outputs[0], ad.inputs[1]); nt.l(ad.outputs[0], nt.out.inputs[0])
    vs, fs, n = [], [], 40
    for q in range(shells):
        f = (q + 1) / shells; b = len(vs)
        for j in range(13): zz = j / 12; rad = (0.05 + r * zz ** 0.8) * f; vs += [(rad * math.cos(i * 6.28319 / n), rad * math.sin(i * 6.28319 / n), zz * ln) for i in range(n)]
        fs += [(b + j * n + i, b + j * n + (i + 1) % n, b + (j + 1) * n + (i + 1) % n, b + (j + 1) * n + i) for j in range(12) for i in range(n)]
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); [setattr(p, "use_smooth", True) for p in me.polygons]; me.materials.append(nt.m); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); o.visible_shadow = False; o.visible_diffuse = False; o.visible_glossy = False; return o, nt


def gemini(M, name="gemini"):
    """제미니 캡슐 (표식 없음). +z 앞(코), 길이 약 5.6m."""
    g = L.empty(name); L.lathe([(0, 3.1), (0.38, 3.1), (0.4, 2.0), (0.5, 1.95), (1.12, 0.05), (1.14, 0)], mat=M["dark"], parent=g, steps=72); L.lathe([(1.14, 0), (1.18, -0.06), (1.5, -2.3), (1.42, -2.34), (0, -2.0)], mat=M["white"], parent=g, steps=72); L.lathe([(1.5, -2.3), (1.4, -2.32), (0.9, -2.1), (0, -2.1)], mat=M["gold"], parent=g, steps=48)
    [L.torus(r, 0.02, loc=(0, 0, z), mat=M["steel"], parent=g, seg=72) for r, z in ((0.51, 1.95), (0.82, 1.0), (1.15, 0.0), (0.4, 2.6))]
    for sx in (-1, 1): w = L.box(0.34, 0.05, 0.42, loc=(sx * 0.36, -0.72, 0.95), mat=M["glass"], parent=g, bevel=0.05); w.rotation_euler = (-0.32, 0, sx * 0.44); h = L.box(0.6, 0.04, 1.2, loc=(sx * 0.42, -0.79, 0.62), mat=M["dark"], parent=g, bevel=0.06); h.rotation_euler = (-0.32, 0, sx * 0.44); h.location.y += 0.04
    for k in range(8): a = k * math.pi / 4 + 0.39; c = L.lathe([(0.03, 0), (0.09, 0.12)], mat=M["steel"], parent=g, steps=20); c.location = (1.47 * math.cos(a), 1.47 * math.sin(a), -2.0); c.rotation_euler = Vector((math.cos(a), math.sin(a), 0.15)).to_track_quat("Z", "Y").to_euler()
    return g


def agena(M, name="agena"):
    """도킹 상대 우주선. −z 쪽이 도킹 고리, 길이 약 8m."""
    g = L.empty(name); L.cyl(0.76, 5.8, loc=(0, 0, 4.0), mat=M["white"], parent=g, verts=72); L.lathe([(0.45, 0.0), (0.72, 0.0), (0.76, 0.4), (0.76, 1.1)], mat=M["green"], parent=g, steps=64); L.lathe([(0.7, 0.02), (0.42, 0.45), (0.4, 0.8)], mat=M["steel"], parent=g, steps=64); L.lathe([(0.76, 6.9), (0.5, 7.2), (0.2, 7.3), (0.45, 8.1)], mat=M["steel"], parent=g, steps=48)
    [L.torus(0.77, 0.03, loc=(0, 0, z), mat=M["steel"], parent=g, seg=64) for z in (1.1, 2.6, 5.2, 6.8)]; [L.box(0.5, 0.25, 1.6, loc=(0.0, sy * 0.8, 6.2), mat=M["gold"], parent=g, bevel=0.05) for sy in (-1, 1)]; struts([((0.6, 0, 1), (0.6, -1.7, 0.4)), ((0, 0.5, 6.5), (0, 2.2, 7.3))], 0.015, M["steel"], "ant", g); return g


def module(M, ln, r, mat="white", name="mod", rings=4):
    """원통 모듈 (+z 방향 길이 ln, 원점 = 가운데)."""
    g = L.empty(name); L.lathe([(0, -ln / 2), (r * 0.55, -ln / 2), (r, -ln / 2 + r * 0.45), (r, ln / 2 - r * 0.45), (r * 0.55, ln / 2), (0, ln / 2)], mat=M[mat], parent=g, steps=72)
    [L.torus(r * 1.005, 0.035, loc=(0, 0, -ln / 2 + r * 0.5 + (ln - r) * k / max(1, rings - 1)), mat=M["steel"], parent=g, seg=72) for k in range(rings)]
    for k in range(7): a = k * 2.4; z = (k / 6 - 0.5) * (ln - 1.6 * r); q = L.box(0.4, 0.2, 0.7, loc=(r * math.cos(a), r * math.sin(a), z), mat=M[("silver", "white", "grey")[k % 3]], parent=g, bevel=0.04); q.rotation_euler = (0, 0, a + 1.57)
    struts([((r * 1.06 * math.cos(b), r * 1.06 * math.sin(b), -ln * 0.36), (r * 1.06 * math.cos(b), r * 1.06 * math.sin(b), ln * 0.36)) for b in (0.6, 2.5, 4.4)], 0.02, L.principled("rail" + name, (0.8, 0.65, 0.1), rough=0.5), "rail", g); return g


def wing(M, w, h, parent, loc, rot, seg=4, frame=True):
    """태양 전지판 (x 로 w, z 로 h)."""
    g = L.empty("wing", loc=loc, parent=parent); g.rotation_euler = rot
    for k in range(seg): L.box(w / seg * 0.94, 0.03, h, loc=((k + 0.55) * w / seg, 0, 0), mat=M["solar"], parent=g)
    struts([((0, 0, 0), (w, 0, 0))], 0.05, M["steel"], "sp", g); return g


def soyuz(M, name="soyuz", cargo=False):
    """소유스/화물선 (+z 앞, 길이 약 7m)."""
    g = L.empty(name); L.lathe([(0, 3.6), (0.4, 3.6), (0.45, 3.35), (0.95, 3.0), (1.12, 2.5), (1.12, 1.9), (0.9, 1.35), (0.72, 1.2)], mat=M["green"], parent=g, steps=64); L.lathe([(0.72, 1.2), (0.95, 0.9), (1.1, 0.1), (1.1, -0.6)], mat=M["green" if not cargo else "grey"], parent=g, steps=64); L.lathe([(1.1, -0.6), (1.1, -2.2), (1.3, -2.8), (1.3, -3.1), (0.5, -3.0), (0.3, -2.8), (0, -2.8)], mat=M["white"], parent=g, steps=64)
    [L.torus(r, 0.03, loc=(0, 0, z), mat=M["steel"], parent=g, seg=64) for r, z in ((1.13, 2.2), (0.74, 1.2), (1.11, -0.6), (1.31, -2.9))]; L.cyl(0.07, 0.6, loc=(0, 0, 3.85), mat=M["steel"], parent=g, verts=16)
    [wing(M, 3.6, 1.3, g, (sx * 1.1, 0, -1.6), (0, 0, 0 if sx > 0 else math.pi), 4) for sx in (-1, 1)]; struts([((0.6, -0.9, 2.4), (0.9, -1.7, 3.0)), ((-0.7, 0.8, -1), (-0.9, 1.8, -0.4))], 0.025, M["steel"], "ant", g); return g


def mir(M, name="mir"):
    """미르 우주정거장 비슷한 모양 (표식 없음): 가운데 공 + 축 모듈 + 옆 모듈 4개 + 전지판. 충돌하는 모듈 = 반환 두 번째 (+x)."""
    g = L.empty(name); L.sphere(1.25, mat=M["white"], parent=g, seg=64)
    core = module(M, 13, 2.05, "white", "core", 5); core.parent = g; core.location = (0, 0, -7.6); kv = module(M, 5.4, 2.05, "green", "kvant", 3); kv.parent = g; kv.location = (0, 0, -16.9); so = soyuz(M, "life"); so.parent = g; so.location = (0, 0, 5.0); so.rotation_euler = (math.pi, 0, 0)
    arms = []
    for k, (rot, ln, m) in enumerate((((0, math.pi / 2, 0), 11.5, "grey"), ((0, -math.pi / 2, 0), 11.5, "white"), ((-math.pi / 2, 0, 0), 12, "green"), ((math.pi / 2, 0, 0), 11, "white"))):
        a = L.empty(f"arm{k}", parent=g); a.rotation_euler = rot; b = module(M, ln, 2.0, m, f"m{k}", 4); b.parent = a; b.location = (0, 0, ln / 2 + 1.3); arms.append(a)
        for sx in (-1, 1): wing(M, 8.5, 2.6, a, (sx * 1.9, 0, ln * (0.62 if k % 2 else 0.78)), (0, 0, (0 if sx > 0 else math.pi) + 0.35 * (k - 1)), 5)
    [wing(M, 11, 3.0, g, (sx * 2.0, 0, -5.4), (0.25, 0, 0 if sx > 0 else math.pi), 6) for sx in (-1, 1)]; return g, arms[0]


def interior(M, ln=9.0, r=1.55, seed=1, clutter=70):
    """정거장 안 통로 (+y 로 길이 ln): 패널·난간·묶인 짐·전선. 조명은 따로."""
    rnd = random.Random(seed); cr = panel("inw", (0.72, 0.68, 0.56), 1.4); bl = panel("inb", (0.3, 0.42, 0.42), 1.4); br = panel("inf", (0.42, 0.33, 0.2), 1.4)
    for x, z, sx, sz, m in ((-r, 0, 0.1, 2 * r, bl), (r, 0, 0.1, 2 * r, bl), (0, -r, 2 * r, 0.1, br), (0, r, 2 * r, 0.1, cr)): L.box(sx, ln, sz, loc=(x, ln / 2, z), mat=m)
    for k in range(clutter):
        s = rnd.choice((-1, 1)); w = rnd.random() < 0.7; y = rnd.uniform(0.2, ln - 0.4); u = rnd.uniform(-1.15, 1.15); d = rnd.uniform(0.06, 0.3); p = (s * (r - d / 2 - 0.04), y, u) if w else (u, y, s * (r - d / 2 - 0.04)); q = (d, rnd.uniform(0.2, 0.7), rnd.uniform(0.15, 0.5)) if w else (rnd.uniform(0.2, 0.6), rnd.uniform(0.2, 0.6), d)
        L.box(*q, loc=p, mat=rnd.choice((M["white"], M["grey"], M["dark"], cr, bl, M["silver"], L.principled(f"bag{k}", rnd.choice(((0.75, 0.72, 0.62), (0.5, 0.1, 0.06), (0.1, 0.16, 0.35))), rough=0.9))), bevel=0.03)
    for k in range(26):
        s = rnd.choice((-1, 1)); z = rnd.uniform(-1.2, 1.2); y0 = rnd.uniform(0, ln * 0.6); pts = [(s * (r - 0.12 - 0.08 * math.sin(j)), y0 + j * ln * 0.06, z + 0.1 * math.sin(j * 1.3 + k)) for j in range(7)]; L.curve_tube(pts, radius=rnd.uniform(0.012, 0.03), mat=L.principled(f"wr{k}", rnd.choice(((0.05, 0.05, 0.05), (0.8, 0.8, 0.75), (0.7, 0.35, 0.05), (0.15, 0.25, 0.5))), rough=0.6), name="wire")
    struts([((sx * (r - 0.18), 0.3, sz * 0.75), (sx * (r - 0.18), ln - 0.3, sz * 0.75)) for sx in (-1, 1) for sz in (-1, 1)], 0.022, M["steel"], "hr"); return rnd
