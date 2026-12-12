"""앵커 단면 (크기 과장), 무거운 버전. 잘라 낸 단면을 비스듬히 보는 매크로.
0~40: 금속 판에 V자 구멍 4개(오른쪽 절반). 구멍 안쪽이 보랏빛으로 번쩍(플라스마 처리).
40~110: 반투명 하늘빛 젤이 구멍으로 스며들며 차오름(표면 출렁, 작은 기포).
80~150: 위에서 두꺼운 피부층(표피·진피 두 겹, 촉촉, 섬유 결)이 내려앉고, 진피가 뿌리처럼 구멍 속 젤로 파고듦.
150~239: 오른쪽 집게가 피부를 옆으로 당김 → 앵커 있는 오른쪽은 늘어나며 버팀(긴장 줄무늬), 앵커 없는 왼쪽은
금이 가며 찢어지고 가는 섬유 가닥이 늘어나 끊어지며 들려 떨어짐."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as PT
from film import lib3d as L
from mathutils import Vector
import bpy
import bmesh

ANCHORS = ["a_hole", "a_gel", "a_peel", "a_hold"]
HOLES = [0.7, 1.5, 2.3, 3.1]


def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def prism(profile, depth, name, mat, bevel=0.02):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    vs = [bm.verts.new((x, -depth / 2, z)) for x, z in profile]
    f = bm.faces.new(vs)
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [e for e in r["geom"] if isinstance(e, bmesh.types.BMVert)]:
        v.co.y += depth
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    ob.data.materials.append(mat)
    if bevel:
        mod = ob.modifiers.new("bv", "BEVEL"); mod.width = bevel; mod.segments = 3; mod.limit_method = "ANGLE"
    return ob


def build(s):
    L.reset(1080, 1920)
    PT.setup_look()
    L.world("studio_small_09", strength=0.05, rot=0.8, bg=(0.003, 0.003, 0.005))
    rnd = random.Random(4)
    steel = L.add_bump(L.principled("steel", (0.55, 0.57, 0.6), rough=0.28, metal=1.0), "lines", 30, 0.25, 0.003)
    cutface = L.add_bump(L.principled("cutface", (0.72, 0.73, 0.76), rough=0.4, metal=1.0), "noise", 60, 0.3, 0.002)
    pts = []
    for hx in reversed(HOLES):
        pts += [(hx + 0.24, 0.0), (hx + 0.05, -0.9), (hx - 0.05, -0.9), (hx - 0.24, 0.0)]
    prof = [(-4.2, -1.4), (4.2, -1.4), (4.2, 0)] + pts + [(-4.2, 0)]
    plate = prism(prof, 2.6, "plate", steel)
    # 앞 단면만 다른 재질처럼 보이게 얇은 판 하나 더
    face = prism(prof, 0.01, "plateface", cutface, bevel=0)
    face.location.y = -1.305
    # 플라스마 번쩍 (구멍 안쪽 얇은 막)
    pl_m = L.glow("plasma", (0.7, 0.45, 1.0), 0.0)
    for hx in HOLES:
        o = prism([(hx - 0.235, -0.005), (hx - 0.048, -0.895), (hx + 0.048, -0.895), (hx + 0.235, -0.005)], 2.58, f"pl{hx}", pl_m, bevel=0)
        o.scale = (1.01, 1, 1)
    # 젤 (반투명 + 약한 빛)
    gel = bpy.data.materials.new("gel"); gel.use_nodes = True
    gp = gel.node_tree.nodes["Principled BSDF"]
    gp.inputs["Base Color"].default_value = (0.55, 0.9, 1.0, 1); gp.inputs["Transmission Weight"].default_value = 0.35
    gp.inputs["Roughness"].default_value = 0.05; gp.inputs["IOR"].default_value = 1.34
    gp.inputs["Emission Color"].default_value = (0.3, 0.8, 1.0, 1); gp.inputs["Emission Strength"].default_value = 1.6
    gels = []
    for hx in HOLES:
        o = prism([(hx - 0.22, 0.0), (hx - 0.045, -0.88), (hx + 0.045, -0.88), (hx + 0.22, 0.0)], 2.6, f"gel{hx}", gel, bevel=0.01)
        sub = o.modifiers.new("sub", "SUBSURF"); sub.levels = 1
        gels.append(o)
    bub_m = bpy.data.materials.new("gbub"); bub_m.use_nodes = True
    bp_ = bub_m.node_tree.nodes["Principled BSDF"]; bp_.inputs["Transmission Weight"].default_value = 1.0; bp_.inputs["IOR"].default_value = 1.0; bp_.inputs["Roughness"].default_value = 0.0
    bubs = []
    for k in range(28):
        hx = HOLES[k % 4]
        o = L.sphere(rnd.uniform(0.015, 0.035), mat=bub_m, name=f"gb{k}", seg=12)
        bubs.append((o, hx + rnd.uniform(-0.05, 0.05), rnd.uniform(-1.1, 1.1), rnd.uniform(0, 1)))
    # 피부 두 겹 (왼쪽·오른쪽 따로), 섬유 결
    epi = PT.skin_mat("epi", tint=(0.96, 0.66, 0.62), wet=1.0)
    der = PT.skin_mat("der", tint=(0.9, 0.45, 0.47), wet=0.4)
    wv = der.node_tree.nodes.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 18; wv.inputs["Distortion"].default_value = 4
    b2 = der.node_tree.nodes.new("ShaderNodeBump"); b2.inputs["Strength"].default_value = 0.4
    der.node_tree.links.new(wv.outputs["Fac"], b2.inputs["Height"]); der.node_tree.links.new(b2.outputs[0], der.node_tree.nodes["Principled BSDF"].inputs["Normal"])

    def skin_block(name, x0, x1):
        g = L.empty(name)
        cx = (x0 + x1) / 2; w = x1 - x0
        d = L.box(w, 2.5, 0.42, loc=(0, 0, 0.21), bevel=0.06, mat=der, parent=g, name=name + "_der")
        e = L.box(w, 2.5, 0.16, loc=(0, 0, 0.5), bevel=0.06, mat=epi, parent=g, name=name + "_epi")
        for o in (d, e):
            sb = o.modifiers.new("sub", "SUBSURF"); sb.levels = 2
            t = bpy.data.textures.new(name + o.name, "CLOUDS"); t.noise_scale = 0.4
            dp = o.modifiers.new("dsp", "DISPLACE"); dp.texture = t; dp.strength = 0.03
        g.location = (cx, 0, 0)
        return g
    L_ = skin_block("skinL", -4.1, 0.0)
    R_ = skin_block("skinR", 0.0, 4.1)
    # 왼쪽 찢어질 조각 두 개로 나눔 (원래 한 장처럼 맞붙어 있음)
    tear_l = L_
    # 뿌리 (진피가 구멍 속으로)
    roots = []
    for hx in HOLES:
        o = prism([(hx - 0.16, 0.02), (hx - 0.035, -0.8), (hx + 0.035, -0.8), (hx + 0.16, 0.02)], 2.64, f"root{hx}", der, bevel=0.02)
        o.modifiers.new("sub", "SUBSURF").levels = 1
        roots.append(o)
    # 찢어질 때 늘어나는 섬유 가닥 (왼쪽 들리는 끝과 바닥 사이)
    fib_m = PT.skin_mat("fib", tint=(0.95, 0.6, 0.6), wet=1.0)
    fibers = []
    for k in range(30):
        y = rnd.uniform(-1.1, 1.1); x = rnd.uniform(-3.6, -0.6)
        o = L.cyl(0.022, 1.0, loc=(x, y, 0.5), verts=8, mat=fib_m, name=f"fib{k}")
        fibers.append((o, x, y, rnd.uniform(0.5, 1.0)))
    # 집게
    hook = L.empty("hook", loc=(4.6, 0, 0.32))
    L.box(0.45, 2.3, 0.9, loc=(0, 0, 0), bevel=0.06, mat=steel, parent=hook, name="clamp")
    L.cyl(0.1, 3.0, loc=(1.6, 0, 0), rot=(0, math.radians(90), 0), verts=32, mat=steel, parent=hook, name="rodh")
    hookL = L.empty("hookL", loc=(-4.6, 0, 0.32))
    L.box(0.45, 2.3, 0.9, loc=(0, 0, 0), bevel=0.06, mat=steel, parent=hookL, name="clampL")
    L.cyl(0.1, 3.0, loc=(-1.6, 0, 0), rot=(0, math.radians(90), 0), verts=32, mat=steel, parent=hookL, name="rodL")
    L.empty("a_hole", loc=(1.5, -1.3, -0.5)); L.empty("a_gel", loc=(2.3, -1.3, -0.4)); L.empty("a_peel", loc=(-2.4, -1.3, 1.2)); L.empty("a_hold", loc=(2.2, -1.3, 0.6))
    L.area("key", (-3, -6, 5), (0, 0, 0), 320, 3, (1.0, 0.9, 0.82))
    L.area("rim", (4, 4, 3), (0, 0, 0), 240, 2, (0.55, 0.7, 1.0))
    L.area("low", (1, -5, -0.8), (1, 0, -0.5), 90, 2.5, (0.8, 0.85, 1.0))
    for n_ in ("key", "rim", "low"):
        bpy.data.objects[n_].visible_camera = False
    bpy.data.lights.get("key") if False else None
    cam = L.camera((-1.0, -8.5, 2.6), (0.5, 0, -0.2), lens=40, fstop=4.0, focus=9)
    N = s["frames"]

    def update(f):
        pl_m.node_tree.nodes["Emission"].inputs[1].default_value = 12.0 * math.exp(-max(0, f - 15) / 8.0) * sm(f / 10.0)
        gfill = sm((f - 40) / 70.0)
        for o in gels:
            o.scale = (1, 1, max(0.001, gfill))
            o.location.z = 0.0
        for o, x, y, ph in bubs:
            if 45 < f < 140:
                z = -0.85 + ((f * 0.012 + ph) % 1.0) * 0.85 * gfill
                o.location = (x, y, z)
            else:
                o.location = (0, 0, -20)
        drop = sm((f - 85) / 60)
        zz = 2.0 * (1 - drop)
        L_.location.z = zz; R_.location.z = zz
        for o in roots:
            o.scale = (1, 1, max(0.001, drop))
            o.location.z = 0.0
            o.hide_render = drop < 0.02
        pull = sm((f - 150) / 75)
        hook.location.x = 4.6 + 1.0 * pull
        R_.scale.x = 1 + 0.12 * pull
        R_.location.x = 2.05 + 0.25 * pull
        # 왼쪽: 바깥쪽으로 끌려가며 들리고 기울어 떨어짐
        hookL.location = (-4.6 - 0.6 * pull, 0, 0.32 + 0.75 * pull)
        L_.location.x = -2.05 - 0.6 * pull
        L_.location.z = zz + 0.75 * pull
        L_.rotation_euler = (0, math.radians(-14) * pull, 0)
        for o, x, y, ph in fibers:
            if pull > 0.05 and pull < ph:
                top = Vector((x - 0.6 * pull, y, zz + 0.75 * pull))
                bot = Vector((x * 0.95, y, 0.02))
                mid = (top + bot) / 2
                o.location = mid
                o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (top - bot).to_track_quat("Z", "Y")
                th = max(0.2, 1 - pull / ph)
                o.scale = (th, th, (top - bot).length)
            else:
                o.location = (0, 0, -20)
        u = f / (N - 1); e = sm(u)
        p = Vector((-1.0 + 1.8 * e, -8.5 + 1.8 * e, 2.6 - 0.9 * e))
        if f > 150:
            p = p.lerp(Vector((-0.5, -8.8, 2.2)), sm((f - 150) / 60))
        L.aim(cam, p, Vector((0.3, 0, 0.0)))
        cam.data.dof.focus_distance = (p - Vector((0.3, -1.3, 0))).length
    return update
