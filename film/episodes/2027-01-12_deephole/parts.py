"""땅속 롱폼 공통 부품: 지구 개조 편 parts(하늘·구름·바다·지형)를 불러 쓰고, 시추탑·짐배·숲·소용돌이 물·불꽃·물줄기를 더함."""
import math, random, sys, importlib.util
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
_spec = importlib.util.spec_from_file_location("geo_parts", HERE.parent / "2027-01-08_geohack" / "parts.py")
GP = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(GP)
NP = GP.NP
from film import lib3d as L
import bpy
import numpy as np
from mathutils import Vector

sm = NP.sm; reset = NP.reset; look = NP.look; NT = NP.NT; sun = NP.sun; point = NP.point
portrait_lens = NP.portrait_lens; day_sky = NP.day_sky; heightfield = NP.heightfield; set_heights = NP.set_heights
fbm = NP.fbm; smoke_volume = NP.smoke_volume; fireball_mat = NP.fireball_mat; person = NP.person; space_world = NP.space_world
earth = NP.earth; cloud_volume = GP.cloud_volume; crater_profile = NP.crater_profile


def at720(update, s):
    """장면 시간표는 720프레임 기준 → 실제 장 수로 환산."""
    for m in bpy.data.materials:   # 빛나는 재질을 조명으로 계산하지 않음 (램프가 따로 있음, 훨씬 빠름)
        m.cycles.emission_sampling = 'NONE'

    def run(f):
        c = bpy.context.scene.cycles   # render_setup 이 build 뒤에 무거운 값으로 되돌리므로 장마다 다시 가볍게
        c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transmission_bounces = 2; c.volume_bounces = 0; c.transparent_max_bounces = 14
        c.adaptive_threshold = 0.04; c.adaptive_min_samples = 8; c.light_sampling_threshold = 0.05
        update(f * 719.0 / max(1, s["frames"] - 1))
    return run


def mixc(nt, fac, a, b):
    m = nt.n("ShaderNodeMix", _data_type="RGBA")
    if isinstance(fac, (int, float)): m.inputs[0].default_value = fac
    else: nt.l(fac, m.inputs[0])
    for k, c in ((6, a), (7, b)):
        if isinstance(c, tuple): m.inputs[k].default_value = (*c, 1)
        else: nt.l(c, m.inputs[k])
    return m.outputs[2]


def noise(nt, vec, scale, detail=6.0, rough=0.55, name=None):
    z = nt.n("ShaderNodeTexNoise", name, Scale=scale, Detail=detail, Roughness=rough); nt.l(vec, z.inputs["Vector"])
    return z.outputs["Fac"]


def ground_mat(name, a, b, scale=0.05, bump=0.5, dist=0.3, rough=0.95, wet=None):
    nt = NT(name); tc = nt.n("ShaderNodeTexCoord").outputs["Object"]
    n1 = noise(nt, tc, scale, 9.0); n2 = noise(nt, tc, scale * 14, 7.0)
    col = mixc(nt, nt.mr(n1, 0.35, 0.65), a, b)
    col = mixc(nt, nt.mr(n2, 0.4, 0.8, 0.0, 0.45), col, tuple(c * 0.45 for c in a))
    pb = nt.n("ShaderNodeBsdfPrincipled", Roughness=rough); nt.l(col, pb.inputs["Base Color"])
    bp = nt.n("ShaderNodeBump", Strength=bump, Distance=dist); nt.l(nt.math("ADD", n1, nt.math("MULTIPLY", n2, 0.5)), bp.inputs["Height"]); nt.l(bp.outputs[0], pb.inputs["Normal"])
    nt.l(pb.outputs[0], nt.out.inputs[0])
    return nt


def struts(pairs, r, mat, name="struts", parent=None, res=2):
    """선분 목록 → 둥근 봉 한 물체 (트러스)."""
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = res; cu.use_fill_caps = True
    for a, b in pairs:
        sp = cu.splines.new("POLY"); sp.points.add(1)
        sp.points[0].co = (*a, 1); sp.points[1].co = (*b, 1)
    o = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(o); cu.materials.append(mat)
    if parent: o.parent = parent
    return o


def derrick(h=45.0, w0=9.0, w1=2.4, n=9, mat=None, parent=None, r=0.16, z0=0.0, name="derrick"):
    P_ = []
    lv = [(z0 + h * i / n, (w0 + (w1 - w0) * i / n) / 2) for i in range(n + 1)]
    c = lambda z, w: [Vector((w, w, z)), Vector((-w, w, z)), Vector((-w, -w, z)), Vector((w, -w, z))]
    for (za, wa), (zb, wb) in zip(lv, lv[1:]):
        A, B = c(za, wa), c(zb, wb)
        for k in range(4):
            P_ += [(A[k], B[k]), (B[k], B[(k + 1) % 4]), (A[k], B[(k + 1) % 4]), (A[(k + 1) % 4], B[k])]
    return struts(P_, r, mat, name, parent)


def steel_set():
    return dict(red=rusty("r_red", (0.55, 0.06, 0.03), 0.3), steel=rusty("r_st", (0.42, 0.44, 0.46), 0.35), yel=L.principled("r_yel", (0.85, 0.5, 0.03), rough=0.45),
                white=L.principled("r_wh", (0.8, 0.8, 0.76), rough=0.5), dark=L.principled("r_dk", (0.03, 0.03, 0.035), rough=0.5, metal=0.4),
                glass=L.principled("r_gl", (0.03, 0.05, 0.07), rough=0.05, metal=0.3))


def rusty(name, col, amount=0.4, scale=0.5, metal=0.4):
    nt = NT(name); tc = nt.n("ShaderNodeTexCoord").outputs["Object"]
    n1 = noise(nt, tc, scale, 10.0, 0.7)
    k = nt.mr(n1, 0.62 - amount * 0.35, 0.72 - amount * 0.3)
    c = mixc(nt, k, col, (0.2, 0.065, 0.02))
    pb = nt.n("ShaderNodeBsdfPrincipled"); nt.l(c, pb.inputs["Base Color"]); nt.l(nt.mr(k, 0, 1, 0.4, 0.9), pb.inputs["Roughness"]); nt.l(nt.mr(k, 0, 1, metal, 0.0), pb.inputs["Metallic"])
    bp = nt.n("ShaderNodeBump", Strength=0.35, Distance=0.05); nt.l(n1, bp.inputs["Height"]); nt.l(bp.outputs[0], pb.inputs["Normal"])
    nt.l(pb.outputs[0], nt.out.inputs[0]); return nt.m


def rig(M, name="rig", h=45.0):
    """호수 위 시추선: 짐배 바닥 + 작업대 + 시추탑 + 크레인·컨테이너·난간. 원점 = 수면."""
    g = L.empty(name)
    L.box(24, 46, 3.4, loc=(0, 0, 0.4), mat=M["red"], parent=g, bevel=0.3)
    L.box(22, 44, 0.3, loc=(0, 0, 2.2), mat=M["dark"], parent=g)
    for x in (-6, 6):
        for y in (4, 16): L.box(1.0, 1.0, 5, loc=(x, y, 4.6), mat=M["yel"], parent=g)
    L.box(16, 16, 0.7, loc=(0, 10, 7.2), mat=M["steel"], parent=g, bevel=0.1)
    d = derrick(h, 10, 2.6, 9, M["yel"], g, 0.17, 7.4); d.location = (0, 10, 0)
    L.box(3.4, 3.4, 1.2, loc=(0, 10, 7.6 + h), mat=M["red"], parent=g)
    L.cyl(0.22, h, loc=(0, 10, 6 + h / 2), mat=M["steel"], parent=g, verts=12); L.box(1.6, 1.0, 2.6, loc=(0, 10, 30), mat=M["red"], parent=g, bevel=0.15)
    L.box(5, 9, 3.2, loc=(-7, -8, 4), mat=M["white"], parent=g, bevel=0.1); L.box(5, 6, 3.0, loc=(-7, -8, 7.1), mat=M["white"], parent=g, bevel=0.1)
    L.box(5.1, 4.4, 0.9, loc=(-7, -8, 7.6), mat=M["glass"], parent=g)
    for k in range(4): L.cyl(1.2, 7, loc=(5 + (k % 2) * 2.6, -14 + (k // 2) * 8, 3.6), rot=(math.pi / 2, 0, 0), mat=M["steel"], parent=g, verts=24)
    for k in range(9): L.cyl(0.13, 18, loc=(3 + k * 0.3, -4, 3 + 0.02 * k), rot=(math.pi / 2, 0, 0), mat=M["dark"], parent=g, verts=8)
    rail = []
    for x in (-11.5, 11.5):
        rail += [((x, -22, z), (x, 22, z)) for z in (3.0, 3.5)] + [((x, y, 2.2), (x, y, 3.5)) for y in range(-22, 23, 4)]
    struts(rail, 0.05, M["yel"], "rail", g, 1)
    struts([((9, -18, 2), (9, -18, 14)), ((9, -18, 14), (-4, -30, 20)), ((9, -18, 9), (0, -26, 18))], 0.3, M["red"], "crane", g)
    return g


def barge(M, name="barge", ln=58.0, w=11.0, k=0):
    g = L.empty(name)
    col = [M["red"], M["steel"], rusty(name + "_b", (0.04, 0.12, 0.24), 0.35)][k % 3]
    L.box(w, ln, 4.4, loc=(0, 0, 0.2), mat=col, parent=g, bevel=0.5)
    for i in range(5): L.box(w * 0.78, ln * 0.155, 1.0, loc=(0, -ln * 0.36 + i * ln * 0.18, 2.8), mat=M["white"] if (i + k) % 2 else M["steel"], parent=g, bevel=0.18)
    for x in (-1, 1):
        for y in (-1, 1): L.cyl(0.35, 1.0, loc=(x * w * 0.4, y * ln * 0.46, 2.8), mat=M["dark"], parent=g, verts=12)
    return g


def tug(M, name="tug"):
    g = L.empty(name)
    h = GP.ship_hull(24, 8, 4, M["red"], name + "h", z0=-1.5); h.parent = g
    L.box(5.4, 9, 3, loc=(0, 1, 3.8), mat=M["white"], parent=g, bevel=0.25); L.box(4.4, 5, 2.4, loc=(0, 2, 6.4), mat=M["white"], parent=g, bevel=0.25)
    L.box(4.5, 5.1, 0.9, loc=(0, 2, 6.8), mat=M["glass"], parent=g); L.cyl(0.7, 4, loc=(0, -2.5, 7), mat=M["yel"], parent=g, verts=20)
    return g


def truck(M, name="trk", col="yel"):
    g = L.empty(name)
    L.box(2.6, 2.4, 2.4, loc=(0, 3.4, 2.0), mat=M[col], parent=g, bevel=0.2); L.box(2.5, 0.2, 0.9, loc=(0, 4.6, 2.5), mat=M["glass"], parent=g)
    L.box(2.8, 5.8, 1.7, loc=(0, -1, 2.0), mat=M[col], parent=g, bevel=0.15)
    for x in (-1.3, 1.3):
        for y in (3.2, -0.6, -2.6): L.cyl(0.75, 0.6, loc=(x, y, 0.75), rot=(0, math.pi / 2, 0), mat=M["dark"], parent=g, verts=20)
    return g


def tree_protos(seed=1, cols=((0.05, 0.13, 0.03), (0.08, 0.17, 0.04), (0.035, 0.1, 0.03))):
    """잎 덩어리 + 줄기를 합친 나무 3종 (높이 1 기준 약 1)."""
    import bmesh
    rnd = random.Random(seed); out = []
    bark = L.principled("bark", (0.12, 0.085, 0.055), rough=0.95)
    for k, c in enumerate(cols):
        lm = ground_mat(f"leaf{k}", c, tuple(min(1, x * 1.9) for x in c), 6.0, 1.0, 0.08, 0.75).m
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, segments=7, radius1=0.035, radius2=0.015, depth=0.6, cap_ends=True)
        for v in bm.verts: v.co.z += 0.3
        nb = len(bm.faces)
        for i in range(15):
            a = rnd.uniform(0, 6.28); rr = rnd.uniform(0.02, 0.24); z = rnd.uniform(0.45, 0.92); q = rnd.uniform(0.1, 0.18) * (1.25 - 0.5 * z)
            r = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=q)
            off = Vector((math.cos(a) * rr, math.sin(a) * rr, z))
            for v in r["verts"]: v.co = v.co * rnd.uniform(0.72, 1.28) + off
        me = bpy.data.meshes.new(f"tree{k}"); bm.to_mesh(me); bm.free(); me.materials.append(bark); me.materials.append(lm)
        for i, p in enumerate(me.polygons): p.material_index = 0 if i < nb else 1; p.use_smooth = True
        out.append(me)
    return out


def inst(me, loc, sc=1.0, rot=(0, 0, 0), parent=None, name="i"):
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); o.location = loc; o.rotation_euler = rot
    o.scale = (sc,) * 3 if isinstance(sc, (int, float)) else sc
    if parent: o.parent = parent
    return o


def blob_mesh(name, mat, sub=2):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=1.0); o = bpy.context.object; o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth = True
    o.hide_render = True; return o.data


def polar(nr, na, r0, r1, mat, name="polar", power=2.2):
    """가운데가 촘촘한 원판 메시. 반환 (obj, R, T) — set_polar 로 높이 바꿈."""
    rs = r0 + (r1 - r0) * (np.linspace(0, 1, nr) ** power); th = np.linspace(0, 2 * np.pi, na, endpoint=False)
    R, T = np.meshgrid(rs, th, indexing="ij")
    co = np.stack([R * np.cos(T), R * np.sin(T), np.zeros_like(R)], -1).reshape(-1, 3)
    i = np.arange(nr - 1)[:, None] * na; j = np.arange(na)[None, :]; j2 = (j + 1) % na
    fa = np.stack([i + j, i + na + j, i + na + j2, i + j2], -1).reshape(-1, 4)
    me = bpy.data.meshes.new(name); me.from_pydata(co.tolist(), [], fa.tolist()); me.update()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(mat); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    return o, R, T


def set_polar(o, R, T, Z):
    co = np.stack([R * np.cos(T), R * np.sin(T), Z], -1).astype(np.float32)
    o.data.vertices.foreach_set("co", co.ravel()); o.data.update()


def swirl_mat(name="swirl", twist=3.2, deep=(0.055, 0.06, 0.035), light=(0.22, 0.2, 0.11), rin=20.0, rout=260.0):
    """소용돌이 물: 로그 나선으로 늘어난 거품 줄무늬. 'rot' 값 = 회전, 'fo' = 거품 양."""
    nt = NT(name); tc = nt.n("ShaderNodeTexCoord"); sp = nt.n("ShaderNodeSeparateXYZ"); nt.l(tc.outputs["Object"], sp.inputs[0])
    x, y = sp.outputs["X"], sp.outputs["Y"]
    r = nt.math("SQRT", nt.math("ADD", nt.math("MULTIPLY", x, x), nt.math("ADD", nt.math("MULTIPLY", y, y), 1.0)))
    lr = nt.math("LOGARITHM", r, math.e)
    rot = nt.n("ShaderNodeValue", "rot"); fo = nt.n("ShaderNodeValue", "fo"); fo.outputs[0].default_value = 1.0
    a = nt.math("ADD", nt.math("ADD", nt.math("ARCTAN2", y, x), nt.math("MULTIPLY", lr, twist)), rot.outputs[0])

    def spiral(sc, z, det):
        c = nt.n("ShaderNodeCombineXYZ"); nt.l(nt.math("MULTIPLY", nt.math("COSINE", a), sc), c.inputs[0]); nt.l(nt.math("MULTIPLY", nt.math("SINE", a), sc), c.inputs[1]); nt.l(nt.math("MULTIPLY", lr, z), c.inputs[2])
        return noise(nt, c.outputs[0], 1.0, det, 0.62)
    n1 = spiral(3.2, 1.6, 6.0); n2 = spiral(13.0, 5.0, 8.0)
    near = nt.mr(r, rin, rout, 1.0, 0.0, "SMOOTHSTEP")
    st = nt.math("ADD", nt.math("MULTIPLY", n1, 0.6), nt.math("MULTIPLY", n2, 0.4))
    th = nt.mr(near, 0.0, 1.0, 0.68, 0.47)
    foam = nt.math("MULTIPLY", nt.mr(nt.math("SUBTRACT", st, th), 0.0, 0.10, 0.0, 1.0), fo.outputs[0], True)
    col = mixc(nt, foam, mixc(nt, nt.mr(n1, 0.35, 0.7), deep, light), (0.86, 0.85, 0.78))
    pb = nt.n("ShaderNodeBsdfPrincipled"); nt.l(col, pb.inputs["Base Color"]); nt.l(nt.mr(foam, 0, 1, 0.08, 0.75), pb.inputs["Roughness"])
    fine = noise(nt, tc.outputs["Object"], 0.35, 6.0)
    bp = nt.n("ShaderNodeBump", Strength=0.7, Distance=1.6); nt.l(nt.math("ADD", st, nt.math("MULTIPLY", fine, 0.25)), bp.inputs["Height"]); nt.l(bp.outputs[0], pb.inputs["Normal"])
    nt.l(pb.outputs[0], nt.out.inputs[0]); return nt


def calm_water(name="water", color=(0.03, 0.05, 0.04), scale=0.25, strength=0.35, rough=0.05, dist=0.3):
    """잔잔한 물 ('mp' 위치로 물결 흐름)."""
    nt = NT(name); tc = nt.n("ShaderNodeTexCoord"); mp = nt.n("ShaderNodeMapping", "mp"); nt.l(tc.outputs["Object"], mp.inputs[0])
    h = nt.math("ADD", noise(nt, mp.outputs[0], scale, 5.0), nt.math("MULTIPLY", noise(nt, mp.outputs[0], scale * 6, 4.0), 0.25))
    pb = nt.n("ShaderNodeBsdfPrincipled", Roughness=rough); pb.inputs["Base Color"].default_value = (*color, 1)
    bp = nt.n("ShaderNodeBump", Strength=strength, Distance=dist); nt.l(h, bp.inputs["Height"]); nt.l(bp.outputs[0], pb.inputs["Normal"])
    nt.l(pb.outputs[0], nt.out.inputs[0]); return nt


def fallwater(name="fallw", sx=0.6, sz=0.05, muddy=(0.32, 0.25, 0.15)):
    """떨어지는 물 (물체 좌표 z 아래로 흐름): 세로로 늘어난 거품 줄. 'mp' 위치 z 로 흐름, 군데군데 투명."""
    nt = NT(name); tc = nt.n("ShaderNodeTexCoord"); mp = nt.n("ShaderNodeMapping", "mp"); nt.l(tc.outputs["Object"], mp.inputs[0]); mp.inputs["Scale"].default_value = (sx, sx, sz)
    n1 = noise(nt, mp.outputs[0], 1.0, 9.0, 0.68)
    col = mixc(nt, nt.mr(n1, 0.42, 0.6), muddy, (0.93, 0.92, 0.88))
    pb = nt.n("ShaderNodeBsdfPrincipled", Roughness=0.35); nt.l(col, pb.inputs["Base Color"])
    bp = nt.n("ShaderNodeBump", Strength=0.9, Distance=0.6); nt.l(n1, bp.inputs["Height"]); nt.l(bp.outputs[0], pb.inputs["Normal"])
    nt.l(nt.mr(n1, 0.30, 0.36, 0.25, 1.0), pb.inputs["Alpha"])
    nt.l(pb.outputs[0], nt.out.inputs[0]); return nt


def flame_mat(name="flame", strength=9.0):
    """불꽃 판: UV (가로 0~1, 세로 0~1). 노이즈로 일렁이는 가장자리. 물체마다 모양이 다름. 'tm' = 시간."""
    nt = NT(name); uv = nt.n("ShaderNodeTexCoord").outputs["UV"]; sp = nt.n("ShaderNodeSeparateXYZ"); nt.l(uv, sp.inputs[0])
    tm = nt.n("ShaderNodeValue", "tm"); oi = nt.n("ShaderNodeObjectInfo")
    seed = nt.math("MULTIPLY", oi.outputs["Random"], 57.0)
    c = nt.n("ShaderNodeCombineXYZ"); nt.l(nt.math("ADD", nt.math("MULTIPLY", sp.outputs["X"], 2.2), seed), c.inputs[0]); nt.l(nt.math("SUBTRACT", nt.math("MULTIPLY", sp.outputs["Y"], 1.7), tm.outputs[0]), c.inputs[1]); nt.l(nt.math("MULTIPLY", tm.outputs[0], 0.35), c.inputs[2])
    n1 = noise(nt, c.outputs[0], 1.6, 5.0, 0.6)
    y = sp.outputs["Y"]
    x = nt.math("ADD", nt.math("SUBTRACT", sp.outputs["X"], 0.5), nt.math("MULTIPLY", nt.math("SUBTRACT", n1, 0.5), nt.math("MULTIPLY", y, 1.0)))
    wid = nt.math("MULTIPLY", nt.math("POWER", nt.math("SUBTRACT", 1.0, y, True), 0.75), 0.42)
    body = nt.mr(nt.math("SUBTRACT", wid, nt.math("ABSOLUTE", x)), 0.0, 0.2, 0.0, 1.0)
    k = nt.math("MULTIPLY", body, nt.mr(n1, 0.28, 0.55, 0.15, 1.0)); k = nt.math("MULTIPLY", k, nt.mr(y, 0.0, 0.06))
    ramp = nt.n("ShaderNodeValToRGB"); nt.l(k, ramp.inputs[0]); el = ramp.color_ramp.elements
    el[0].position = 0.0; el[0].color = (1.0, 0.09, 0.005, 1); el[1].position = 0.95; el[1].color = (1.0, 0.5, 0.13, 1); e = el.new(0.45); e.color = (1.0, 0.24, 0.02, 1)
    em = nt.n("ShaderNodeEmission", "em"); nt.l(ramp.outputs[0], em.inputs[0]); st = nt.n("ShaderNodeMath", "st", _operation="MULTIPLY"); st.inputs[1].default_value = strength; nt.l(nt.math("POWER", k, 1.4), st.inputs[0]); nt.l(st.outputs[0], em.inputs[1])
    tr = nt.n("ShaderNodeBsdfTransparent"); ad = nt.n("ShaderNodeAddShader"); nt.l(tr.outputs[0], ad.inputs[0]); nt.l(em.outputs[0], ad.inputs[1]); nt.l(ad.outputs[0], nt.out.inputs[0])
    return nt


def flame_mesh(mat, name="fl"):
    """엇갈린 판 2장 (폭 1, 높이 1.6)."""
    v, f, uv = [], [], []
    for k in range(2):
        a = k * math.pi / 2 + 0.3; c, s_ = math.cos(a) * 0.5, math.sin(a) * 0.5; b = len(v)
        v += [(-c, -s_, 0), (c, s_, 0), (c, s_, 1.6), (-c, -s_, 1.6)]; f.append((b, b + 1, b + 2, b + 3)); uv += [(0, 0), (1, 0), (1, 1), (0, 1)]
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); ul = me.uv_layers.new(name="UV")
    for p in me.polygons:
        for li in p.loop_indices: ul.data[li].uv = uv[me.loops[li].vertex_index]
    me.materials.append(mat); return me


def spray(n, mat, rnd, lo=0.15, hi=0.6, sub=1):
    """물방울·파편 인스턴스 n개 [(obj, 난수 4개)]."""
    me = blob_mesh("spr", mat, sub); out = []
    for k in range(n):
        o = inst(me, (0, 0, -9999), rnd.uniform(lo, hi) * (1 if rnd.random() < 0.85 else 1.8)); o.visible_shadow = False
        out.append((o, rnd.random(), rnd.random(), rnd.random(), rnd.random()))
    return out


def suit_person(loc, h=1.75, rot=0.0, body=(0.05, 0.07, 0.12), helmet=(0.95, 0.6, 0.05), lamp=True, seed=0, arm_up=False):
    """안전모 쓴 사람 (얼굴 특징 없음)."""
    g = person(loc, h, rot, mat=L.principled(f"su{seed}", body, rough=0.8), seed=seed, arm_up=arm_up)
    return g


def snowflakes(n, box, rnd):
    me = blob_mesh("flk", L.principled("flk", (0.95, 0.97, 1.0), rough=0.6, emit=(0.9, 0.95, 1), estr=0.25), 1)
    return [(inst(me, (0, 0, -999), rnd.uniform(0.012, 0.035)), Vector((rnd.uniform(-box, box), rnd.uniform(-box, box), rnd.uniform(-box, box))), rnd.uniform(0.7, 1.4)) for _ in range(n)]


def move_flakes(fl, box, f, cp, wind=(0.05, 0.02), fall=0.05):
    for o, p, v in fl:
        q = [((p[i] + d * f * v - cp[i] + box) % (2 * box)) - box + cp[i] for i, d in enumerate((wind[0], wind[1], -fall))]
        o.location = q; o.hide_render = (Vector(q) - Vector(cp)).length < box * 0.2   # 카메라 바로 앞 큰 눈송이 숨김


def forest(H, size, n, protos, rnd, ok, hmin=9, hmax=17):
    """높이맵 위에 나무 심기. ok(x,y,z) 가 참인 곳만."""
    m = H.shape[0]; out = []
    for k in range(n):
        x, y = rnd.uniform(-size / 2, size / 2) * 0.98, rnd.uniform(-size / 2, size / 2) * 0.98
        z = float(H[int((y / size + 0.5) * (m - 1)), int((x / size + 0.5) * (m - 1))])
        if ok(x, y, z): out.append(inst(protos[k % len(protos)], (x, y, z - 0.3), rnd.uniform(hmin, hmax), (0, 0, rnd.uniform(0, 6.28))))
    return out
