"""앵커 단면 (크기 과장): 금속 바닥판 단면에 V자 구멍들. 0~80 하늘빛 젤이 구멍으로 스며듦 → 80~140 분홍 피부층이 내려앉으며
뿌리가 구멍 속으로 내려감 → 150~239 오른쪽 갈고리가 피부를 옆으로 당김: 앵커 있는 오른쪽 절반은 늘어나며 버팀,
앵커 없는 왼쪽 절반은 들려서 말려 올라감(비교). 0~239."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as PT
from film import lib3d as L
from mathutils import Vector
import bpy
import bmesh

ANCHORS = ["a_hole", "a_gel", "a_peel", "a_hold"]


def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def prism(profile, depth, name, mat):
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
    mod = ob.modifiers.new("bv", "BEVEL"); mod.width = 0.02; mod.segments = 2; mod.limit_method = "ANGLE"
    return ob


def build(s):
    L.reset(1080, 1920)
    PT.setup_look()
    L.world("studio_small_09", strength=0.05, rot=0.8, bg=(0.003, 0.003, 0.005))
    steel = PT.metal("steel", (0.55, 0.57, 0.6), 0.25)
    # 바닥판 단면: 오른쪽 절반에만 V자 구멍 4개
    prof = [(-4, -1.2), (4, -1.2), (4, 0)]
    holes = [0.6, 1.4, 2.2, 3.0]
    pts = []
    for hx in reversed(holes):
        pts += [(hx + 0.22, 0.0), (hx + 0.06, -0.8), (hx - 0.06, -0.8), (hx - 0.22, 0.0)]
    prof = [(-4, -1.2), (4, -1.2), (4, 0)] + pts + [(-4, 0)]
    base = prism(prof, 2.4, "plate", steel)
    gel_m = L.glow("gel", (0.35, 0.85, 1.0), 0.0)
    gp = gel_m
    gels = []
    for hx in holes:
        gprof = [(hx - 0.2, 0.0), (hx - 0.05, -0.78), (hx + 0.05, -0.78), (hx + 0.2, 0.0)]
        o = prism(gprof, 2.3, f"gel{hx}", gel_m)
        o.modifiers.clear()
        gels.append(o)
    sk = PT.skin_mat("skin", tint=(0.92, 0.5, 0.5), wet=0.9)
    # 피부: 왼쪽(앵커 없음)·오른쪽(앵커 있음) 두 장 + 뿌리
    left = L.box(4.0, 2.2, 0.35, loc=(-2.0, 0, 0.18), bevel=0.05, mat=sk, name="skinL")
    left.modifiers.new("sub", "SUBSURF").levels = 2
    lb = left.modifiers.new("bend", "SIMPLE_DEFORM"); lb.deform_method = "BEND"; lb.deform_axis = "Y"; lb.angle = 0.0
    lpiv = L.empty("lpiv", loc=(0, 0, 0.0)); left.parent = lpiv; left.location = (-2.0, 0, 0.18)
    right = L.box(4.0, 2.2, 0.35, loc=(2.0, 0, 0.18), bevel=0.05, mat=sk, name="skinR")
    right.modifiers.new("sub", "SUBSURF").levels = 2
    roots = []
    for hx in holes:
        o = prism([(hx - 0.14, 0.02), (hx - 0.04, -0.7), (hx + 0.04, -0.7), (hx + 0.14, 0.02)], 2.0, f"root{hx}", sk)
        o.modifiers.clear(); roots.append(o)
    hook = L.empty("hook", loc=(4.4, 0, 0.2))
    L.box(0.5, 1.8, 0.6, loc=(0, 0, 0), bevel=0.06, mat=steel, parent=hook, name="clamp")
    L.cyl(0.08, 3.0, loc=(1.5, 0, 0), rot=(0, math.radians(90), 0), verts=24, mat=steel, parent=hook, name="rodh")
    L.empty("a_hole", loc=(1.4, -1.2, -0.4)); L.empty("a_gel", loc=(2.2, -1.2, -0.3)); L.empty("a_peel", loc=(-2.5, -1.1, 0.8)); L.empty("a_hold", loc=(2.0, -1.1, 0.4))
    L.area("key", (-3, -6, 5), (0, 0, 0), 300, 3, (1.0, 0.9, 0.82))
    L.area("rim", (4, 4, 3), (0, 0, 0), 200, 2, (0.55, 0.7, 1.0))
    L.area("low", (0, -5, -0.5), (0, 0, -0.5), 60, 3, (0.8, 0.85, 1.0))
    for n in ("key", "rim", "low"):
        bpy.data.objects[n].visible_camera = False
    cam = L.camera((-1.5, -9.0, 2.5), (0.5, 0, -0.2), lens=40, fstop=5.6, focus=9)
    N = s["frames"]

    def update(f):
        gfill = sm(f / 80.0)
        for o in gels:
            o.scale = (1, 1, max(0.001, gfill))
        gel_m.node_tree.nodes["Emission"].inputs[1].default_value = 3.0 * (1 - 0.6 * sm((f - 100) / 60))
        drop = sm((f - 80) / 60)
        zz = 0.18 + 1.6 * (1 - drop)
        left.location.z = zz; right.location.z = zz
        for o in roots:
            o.scale = (1, 1, max(0.001, drop))
            o.location.z = (1 - drop) * 1.6
        pull = sm((f - 150) / 70)
        hook.location.x = 4.4 + 1.2 * pull
        right.scale.x = 1 + 0.18 * pull
        right.location.x = 2.0 + 0.36 * pull
        # 왼쪽: 당겨지면 들리며 말림
        lb.angle = math.radians(-35) * pull
        left.location.z = zz + 0.45 * pull
        left.location.x = -2.0 + 0.5 * pull
        u = f / (N - 1); e = sm(u)
        p = Vector((-1.5 + 2.5 * e, -9.0 + 1.5 * e, 2.5 - 1.0 * e))
        L.aim(cam, p, Vector((0.5, 0, -0.2)))
    return update
