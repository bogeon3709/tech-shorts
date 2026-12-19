"""비둘기 조종석 (비둘기 미사일 장): 어두운 격납고에 놓인 미사일 머리 — 겉은 올리브색 칠한 금속, 한쪽을 잘라낸 단면 사이로
속이 보임. 안에는 칸마다 끈에 묶인 비둘기가 앞의 둥근 화면(바다 위 군함이 비침)을 부리로 콕콕 쪼고, 화면 빛이 얼굴을 밝힘.
카메라: 한 비둘기 옆얼굴 + 화면 클로즈업(쪼는 모습) → 천천히 물러나 잘린 미사일 머리 전체(세 칸). 0~719 (720 기준)."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm
from film import lib3d as L
from mathutils import Vector
import bpy, bmesh

ANCHORS = []
HERE = Path(__file__).resolve().parent


def part_lathe(profile, a0, a1, name, mat, steps=48):
    """y축 기준으로 a0~a1(라디안)만 돌린 껍데기. profile = (반지름, y)."""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    rows = []
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        rows.append([bm.verts.new((r * math.cos(a), y, r * math.sin(a))) for r, y in profile])
    for i in range(steps):
        for j in range(len(profile) - 1):
            bm.faces.new((rows[i][j], rows[i + 1][j], rows[i + 1][j + 1], rows[i][j + 1]))
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = True
    return o


def build(s):
    P.reset(s)
    P.look(exposure=0.0, bloom=0.35)
    F = 720
    rnd = random.Random(5)
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.004, 0.005, 0.007, 1)
    paint = L.add_bump(L.principled("olive", (0.13, 0.15, 0.08), metal=0.3, rough=0.55), "noise", 20, 0.3, 0.002)
    inner = L.add_bump(L.principled("alu", (0.32, 0.32, 0.31), metal=0.9, rough=0.4), "noise", 40, 0.4, 0.001)
    cut = L.principled("cutedge", (0.55, 0.52, 0.45), metal=0.9, rough=0.3)
    prof = [(0.5, -0.9), (0.5, 0.25), (0.45, 0.6), (0.32, 0.9), (0.12, 1.08), (0.0, 1.12)]
    A0, A1 = math.radians(125), math.radians(355)
    outer = part_lathe(prof, A0, A1, "outer", paint, 72)
    inn = part_lathe([(max(0.0, r - 0.03), y) for r, y in prof], A0, A1, "inner", inner, 72)
    for o in (outer, inn):
        sub = o.modifiers.new("sub", "SUBSURF"); sub.levels = 1; sub.render_levels = 2
    for a in (A0, A1):
        pts = [(r * 0.97 * math.cos(a), y, r * 0.97 * math.sin(a)) for r, y in prof]
        L.curve_tube(pts, radius=0.016, mat=cut, name="cutline")
    rv = L.principled("rivet", (0.2, 0.22, 0.12), metal=0.5, rough=0.4)
    for y in (-0.6, -0.2, 0.2):
        for k in range(40):
            a = A0 + (A1 - A0) * k / 39
            L.sphere(0.008, loc=(0.502 * math.cos(a), y, 0.502 * math.sin(a)), mat=rv, name="rivet", seg=8)
    for y in (-0.6, -0.15):
        r0 = 0.46
        pts = [(r0 * math.cos(A0 + (A1 - A0) * i / 40), y, r0 * math.sin(A0 + (A1 - A0) * i / 40)) for i in range(41)]
        L.curve_tube(pts, radius=0.015, mat=inner, name="ring")
    scr = P.NT("screen")
    tc = scr.n("ShaderNodeTexCoord")
    mp = scr.n("ShaderNodeMapping", "mp"); scr.l(tc.outputs["UV"], mp.inputs[0])
    im = scr.n("ShaderNodeTexImage"); im.image = bpy.data.images.load(str(HERE / "target.png")); im.extension = "MIRROR"; scr.l(mp.outputs[0], im.inputs[0])
    sep = scr.n("ShaderNodeSeparateXYZ"); scr.l(tc.outputs["UV"], sep.inputs[0])
    dx = scr.math("SUBTRACT", sep.outputs["X"], 0.5); dy = scr.math("SUBTRACT", sep.outputs["Y"], 0.5)
    rr = scr.math("SQRT", scr.math("ADD", scr.math("MULTIPLY", dx, dx), scr.math("MULTIPLY", dy, dy)))
    vig = scr.mr(rr, 0.5, 0.25)
    em = scr.n("ShaderNodeEmission", "em", Strength=0.9)
    mx = scr.n("ShaderNodeMix", _data_type="RGBA", _blend_type="MULTIPLY"); mx.inputs[0].default_value = 1.0
    scr.l(im.outputs[0], mx.inputs[6]); cv = scr.n("ShaderNodeCombineXYZ")
    for i in range(3):
        scr.l(vig, cv.inputs[i])
    scr.l(cv.outputs[0], mx.inputs[7]); scr.l(mx.outputs[2], em.inputs["Color"])
    gl = scr.n("ShaderNodeBsdfGlossy", Roughness=0.08)
    ad = scr.n("ShaderNodeAddShader"); scr.l(em.outputs[0], ad.inputs[0]); scr.l(gl.outputs[0], ad.inputs[1]); scr.l(ad.outputs[0], scr.out.inputs[0])
    M = P.pigeon_mats()
    strap = L.principled("strap", (0.4, 0.3, 0.18), rough=0.8)
    pigeons = []
    for k, ang in enumerate((math.radians(270), math.radians(180), math.radians(330))):
        c = Vector((math.cos(ang) * 0.47, 0.0, math.sin(ang) * 0.47))
        g = L.empty(f"bay{k}", loc=c)
        g.rotation_euler = (0, math.atan2(-math.cos(ang), -math.sin(ang)), 0)
        L.box(0.26, 0.5, 0.012, loc=(0, 0.0, 0.006), mat=inner, parent=g, name="floor")
        L.box(0.26, 0.012, 0.3, loc=(0, 0.27, 0.15), mat=inner, parent=g, name="bulkhead")
        bpy.ops.mesh.primitive_circle_add(vertices=64, radius=0.075, fill_type="NGON", location=(0, 0, 0))
        sc_ = bpy.context.object; sc_.name = "screen"
        me = sc_.data
        if not me.uv_layers:
            me.uv_layers.new(name="UV")
        uv = me.uv_layers.active.data
        for poly in me.polygons:
            for li in poly.loop_indices:
                v = me.vertices[me.loops[li].vertex_index].co
                uv[li].uv = (v.x / 0.15 + 0.5, v.y / 0.15 + 0.5)
        me.materials.append(scr.m)
        sc_.parent = g; sc_.location = (0, 0.2, 0.15); sc_.rotation_euler = (math.pi / 2 - 0.3, 0, 0)
        L.torus(0.078, 0.007, loc=(0, 0.2, 0.15), rot=(math.pi / 2 - 0.3, 0, 0), mat=inner, parent=g, name="rim")
        lt = P.point(f"scrl{k}", (0, 0, 0), 0.5, (1.0, 0.85, 0.6), r=0.05); lt.parent = g; lt.location = (0, 0.15, 0.15); lt.visible_camera = False; lt.visible_glossy = False
        pr, ph = P.pigeon((0, -0.03, 0.02), rot=0.0, mats=M, name=f"pg{k}")
        pr.parent = g
        for sx in (-1, 1):
            L.curve_tube([(sx * 0.125, -0.04, 0.1), (sx * 0.05, -0.04, 0.13), (0, -0.04, 0.135)], radius=0.006, mat=strap, name="strap", parent=g)
        pigeons.append((g, ph, rnd.uniform(0, 1), k))
    L.box(20, 20, 0.02, loc=(0, 0, -0.75), mat=L.principled("concrete", (0.15, 0.15, 0.15), rough=0.8), name="floor")
    stand = L.principled("stand", (0.08, 0.08, 0.08), metal=0.6, rough=0.5)
    for y in (-0.6, 0.1):
        L.box(0.7, 0.08, 0.3, loc=(0, y, -0.6), mat=stand, name="cradle")
    key = L.area("key", (-1.5, -1.2, 1.4), (0, 0.2, 0), 120, 1.2, (1.0, 0.9, 0.8)); key.visible_camera = False
    rim = L.area("rim", (1.6, 1.4, 0.6), (0, 0.2, 0), 90, 1.0, (0.6, 0.75, 1.0)); rim.visible_camera = False
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=35, fstop=2.2, focus=0.4)
    cam.data.clip_start = 0.005
    P.portrait_lens(cam, s, 0.7)

    def update(f):
        t = f / (F - 1)
        scr.t.nodes["mp"].inputs["Location"].default_value = (0.15 + 0.06 * math.sin(f * 0.02) + 0.03 * math.sin(f * 0.11), 0.15 + 0.04 * math.sin(f * 0.017 + 1), 0)
        scr.t.nodes["mp"].inputs["Rotation"].default_value = (0, 0, 0.05 * math.sin(f * 0.03))
        z_ = 0.7 - 0.25 * t
        scr.t.nodes["mp"].inputs["Scale"].default_value = (z_, z_, 1)
        for g, ph, o, k in pigeons:
            cyc = (f * 0.07 + o) % 1.0
            peck = math.exp(-((cyc - 0.15) / 0.06) ** 2)
            ph.rotation_euler = (-0.1 + 0.9 * peck, 0, 0.12 * math.sin(f * 0.023 + o * 6))
            ph.location = (0.004 * math.sin(f * 0.03 + o), 0.095 + 0.035 * peck, 0.225 - 0.012 * peck)
        g0 = pigeons[0][0]
        near_p = g0.matrix_world @ Vector((0.2, 0.0, 0.17)); near_t = g0.matrix_world @ Vector((0.0, 0.1, 0.17))
        far_p = Vector((1.35, -1.1, 0.6)); far_t = Vector((0, 0.2, -0.15))
        e = sm((t - 0.1) / 0.75)
        ctrl = Vector((0.55, -0.35, 0.85))   # 잘린 틈 바깥으로 빠져나가는 길 (벽을 뚫지 않게)
        p = (1 - e) ** 2 * near_p + 2 * (1 - e) * e * ctrl + e * e * far_p; tg = near_t.lerp(far_t, e)
        L.aim(cam, p, tg)
        cam.data.dof.focus_distance = max(0.12, (p - tg).length * 0.9)
        cam.data.dof.aperture_fstop = 2.2 + 3.0 * e
    return lambda f: update(f * 719.0 / max(1, s["frames"] - 1))
