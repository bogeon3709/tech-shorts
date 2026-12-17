"""영하 196도 대기실 (3장·쇼츠 ③ 훅): 어둡고 차가운 창고 안 줄지어 선 거대한 은색 액체질소 탱크(높이 약 3m) 8개,
바닥엔 흰 냉기 안개가 깔려 흐르고 천장 형광등 줄. 맨 앞 탱크 하나는 단면이 잘려 보여 안쪽 액체질소 속에
거꾸로 선 은박 침낭(사람 모양 실루엣, 얼굴 없음) 4개가 보이고 서리·기포. 카메라: 통로를 천천히 걸어 들어가다
단면 탱크 앞으로 돌아섬. 0~419."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as PT
from film import lib3d as L
from mathutils import Vector
import bpy, bmesh

ANCHORS = ["a_tank", "a_pod"]


def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def build(s):
    PT.reset()
    PT.look(exposure=0.0, bloom=0.6)
    L.world("studio_small_09", strength=0.02, rot=0.0, bg=(0.002, 0.003, 0.006))
    rnd = random.Random(9)
    fl = L.add_bump(L.principled("floor", (0.2, 0.21, 0.22), rough=0.25, coat=0.5), "noise", 10, 0.2, 0.002)
    L.box(30, 30, 0.1, loc=(0, 0, -0.05), mat=fl, name="floor")
    wall = L.principled("wall", (0.25, 0.27, 0.3), rough=0.7)
    L.box(30, 0.2, 7, loc=(0, 9, 3.5), mat=wall, name="wb"); L.box(0.2, 30, 7, loc=(-4.5, 0, 3.5), mat=wall, name="wl"); L.box(0.2, 30, 7, loc=(4.5, 0, 3.5), mat=wall, name="wr")
    L.box(30, 30, 0.2, loc=(0, 0, 5.5), mat=wall, name="ceil")
    # 형광등 줄
    for y in range(-2, 9, 2):
        for x in (-1.6, 1.6):
            o = L.box(0.12, 1.4, 0.04, loc=(x, y, 5.38), mat=L.glow(f"fl{x}{y}", (0.75, 0.88, 1.0), 9.0), name="tube")
    # 탱크 (스테인리스 원통 + 둥근 뚜껑 + 서리 띠)
    st = L.add_bump(L.principled("tank", (0.78, 0.8, 0.83), metal=1.0, rough=0.18), "lines", 40, 0.15, 0.0004)
    frost = L.add_bump(L.principled("frost", (0.92, 0.95, 1.0), rough=0.8, sss=0.3), "noise", 80, 0.8, 0.004)
    tanks = []
    for k, (x, y) in enumerate([(-2.3, 1.0), (2.3, 1.0), (-2.3, 3.6), (2.3, 3.6), (-2.3, 6.2), (2.3, 6.2), (0.0, 7.8)]):
        L.lathe([(0.0, 0.0), (0.85, 0.0), (0.9, 0.1), (0.9, 2.6), (0.75, 2.95), (0.3, 3.05), (0.0, 3.06)], name=f"tank{k}", mat=st, loc=(x, y, 0), steps=96)
        L.cyl(0.915, 0.35, loc=(x, y, 0.35), verts=96, mat=frost, name="frostband")
        L.cyl(0.18, 0.25, loc=(x, y, 3.15), verts=32, mat=st, name="neck")
        L.box(0.4, 0.04, 0.25, loc=(x + (0.6 if x < 0 else -0.6), y - 0.62, 1.6), rot=(0, 0, math.radians(35 if x < 0 else -35)), mat=L.principled(f"pl{k}", (0.15, 0.16, 0.18), rough=0.3), name="plate")
        tanks.append((x, y))
    L.empty("a_tank", loc=(2.3, 1.0, 2.0))
    # 단면 탱크 (앞 왼쪽 앞에 하나 더, 반쪽만) + 액체질소 + 침낭
    cx, cy = (0.0, 2.2)
    half = L.lathe([(0.85, 0.0), (0.9, 0.1), (0.9, 2.6), (0.75, 2.95), (0.3, 3.05), (0.25, 3.05), (0.7, 2.92), (0.84, 2.6), (0.84, 0.12), (0.8, 0.06)], name="halftank", mat=st, loc=(cx, cy, 0), steps=96)
    bm = bmesh.new(); bm.from_mesh(half.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().y < 0.0], context="FACES")
    bm.to_mesh(half.data); bm.free()
    so = half.modifiers.new("t", "SOLIDIFY"); so.thickness = 0.03
    ln2 = L.principled("ln2", (0.85, 0.92, 1.0), rough=0.02, transm=1.0, ior=1.2)
    lq = L.cyl(0.83, 2.2, loc=(cx, cy, 1.2), verts=96, mat=ln2, name="ln2")
    bm = bmesh.new(); bm.from_mesh(lq.data)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(0, 1, 0), clear_outer=False, clear_inner=True)
    bmesh.ops.contextual_create(bm, geom=[e for e in bm.edges if abs(e.verts[0].co.y) < 1e-4 and abs(e.verts[1].co.y) < 1e-4])
    bm.to_mesh(lq.data); bm.free()
    foil = L.add_bump(L.principled("foil", (0.85, 0.86, 0.9), metal=1.0, rough=0.3), "noise", 30, 1.0, 0.006)
    pods = []
    for k, (px, py) in enumerate(((-0.4, 0.25), (0.4, 0.25), (-0.4, 0.55), (0.4, 0.55))):
        g = L.empty("pod", loc=(cx + px, cy + py, 0.15))
        body = L.sphere(1.0, loc=(0, 0, 1.0), scale=(0.2, 0.16, 0.85), mat=foil, parent=g, name="bag", seg=48)
        hd = L.sphere(1.0, loc=(0, 0, 0.12), scale=(0.15, 0.14, 0.16), mat=foil, parent=g, name="bagh", seg=32)   # 거꾸로: 머리가 아래
        t_ = bpy.data.textures.new("crinkle", "VORONOI"); t_.noise_scale = 0.06
        for o in (body, hd):
            d = o.modifiers.new("d", "DISPLACE"); d.texture = t_; d.strength = 0.03
        pods.append(g)
    L.empty("a_pod", loc=(cx - 0.4, cy + 0.25, 1.2))
    bub = L.principled("bub", (1, 1, 1), rough=0.0, transm=1.0, ior=1.0)
    B = [(L.sphere(rnd.uniform(0.006, 0.02), mat=bub, name="b", seg=10), Vector((cx + rnd.uniform(-0.7, 0.7), cy + rnd.uniform(0.05, 0.75), 0)), rnd.uniform(0.006, 0.014), rnd.random()) for _ in range(60)]
    # 바닥 냉기 안개 (부피, 움직이는 노이즈)
    vm = bpy.data.materials.new("fog"); vm.use_nodes = True; vn = vm.node_tree
    for n_ in list(vn.nodes): vn.nodes.remove(n_)
    out = vn.nodes.new("ShaderNodeOutputMaterial"); pv = vn.nodes.new("ShaderNodeVolumePrincipled"); pv.inputs["Color"].default_value = (0.9, 0.95, 1.0, 1)
    tc = vn.nodes.new("ShaderNodeTexCoord"); mp = vn.nodes.new("ShaderNodeMapping"); mp.name = "mp"
    nz = vn.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.6; nz.inputs["Detail"].default_value = 5
    vn.links.new(tc.outputs["Object"], mp.inputs[0]); vn.links.new(mp.outputs[0], nz.inputs["Vector"])
    sep = vn.nodes.new("ShaderNodeSeparateXYZ"); vn.links.new(tc.outputs["Object"], sep.inputs[0])
    hz = vn.nodes.new("ShaderNodeMapRange"); hz.inputs["From Min"].default_value = -1.0; hz.inputs["From Max"].default_value = 0.2; hz.inputs["To Min"].default_value = 1.0; hz.inputs["To Max"].default_value = 0.0
    vn.links.new(sep.outputs["Z"], hz.inputs["Value"])
    cr = vn.nodes.new("ShaderNodeMapRange"); cr.inputs["From Min"].default_value = 0.4; cr.inputs["From Max"].default_value = 0.7
    vn.links.new(nz.outputs["Fac"], cr.inputs["Value"])
    m1 = vn.nodes.new("ShaderNodeMath"); m1.operation = "MULTIPLY"; vn.links.new(hz.outputs[0], m1.inputs[0]); vn.links.new(cr.outputs[0], m1.inputs[1])
    m2 = vn.nodes.new("ShaderNodeMath"); m2.operation = "MULTIPLY"; m2.inputs[1].default_value = 3.0; vn.links.new(m1.outputs[0], m2.inputs[0])
    vn.links.new(m2.outputs[0], pv.inputs["Density"]); vn.links.new(pv.outputs[0], out.inputs["Volume"])
    L.box(9, 12, 1.2, loc=(0, 3, 0.6), mat=vm, name="fog")
    PT.haze(0.003, size=(9, 12, 5.2), loc=(0, 3, 2.8), color=(0.85, 0.92, 1.0))
    key = L.area("key", (0, -2, 4.5), (0, 3, 1), 300, 4, (0.75, 0.88, 1.0)); key.visible_camera = False
    inner = bpy.data.lights.new("inner", "POINT"); inner.energy = 60; inner.color = (0.6, 0.8, 1.0); inner.shadow_soft_size = 0.3
    io = bpy.data.objects.new("inner", inner); bpy.context.collection.objects.link(io); io.location = (cx, cy - 0.6, 1.6)
    cam = L.camera((0.4, -5.5, 1.6), (0, 4, 1.4), lens=28, fstop=2.8, focus=5)
    N = 420

    def update(f):
        vm.node_tree.nodes["mp"].inputs["Location"].default_value = (f * 0.004, f * 0.006, 0.0)
        for o, c0, sp, ph in B:
            o.location = c0 + Vector((0.01 * math.sin(f * 0.1 + ph * 6), 0, 0.2 + (f * sp + ph * 2.0) % 2.0))
        t = f / (N - 1); e = sm(t)
        p = Vector((0.4 - 0.3 * e + 1.2 * sm((t - 0.55) / 0.45), -5.5 + 4.3 * sm(t / 0.7), 1.6 - 0.1 * e))
        tgt = Vector((0, 4, 1.4)).lerp(Vector((cx, cy + 0.4, 1.2)), sm((t - 0.45) / 0.45))
        L.aim(cam, p, tgt); cam.data.dof.focus_distance = (p - tgt).length
    return lambda f: update(f * 419.0 / max(1, s["frames"] - 1))
