"""미사일 격납고 (소문 장면): 한밤 설원 위 콘크리트 격납고. 두꺼운 문 두 짝이 천천히 미끄러져 열리며 0~120, 틈으로 흰 김이
뿜어 오르고, 아래 빨간 경고등 속 하얀 미사일 머리가 드러남. 카메라: 낮게 다가가다 위에서 내려다봄. 0~239."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from film import lib3d as L
from mathutils import Vector
import bpy

ANCHORS = ["a_missile"]


def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def build(s):
    L.reset(1080, 1920)
    sc = bpy.context.scene
    c = sc.cycles; c.max_bounces = 6; c.volume_bounces = 1; c.glossy_bounces = 2; c.diffuse_bounces = 2
    try: sc.view_settings.look = "AgX - Punchy"
    except Exception: pass
    L.bloom(threshold=0.9, strength=0.6, size=0.6)
    L.world("studio_small_09", strength=0.0, rot=0.0, bg=(0.004, 0.006, 0.014))
    rnd = random.Random(5)
    snow = L.add_bump(L.principled("snow", (0.75, 0.8, 0.88), rough=0.6, sss=0.2), "noise", 3, 0.6, 0.03)
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=200, y_subdivisions=200, size=60, location=(0, 0, 0))
    g = bpy.context.object; g.data.materials.append(snow)
    import bmesh
    bm = bmesh.new(); bm.from_mesh(g.data)
    bmesh.ops.delete(bm, geom=[fc for fc in bm.faces if abs(fc.calc_center_median().x) < 6.2 and abs(fc.calc_center_median().y) < 7.2], context="FACES")
    bm.to_mesh(g.data); bm.free()
    t = bpy.data.textures.new("dunes", "CLOUDS"); t.noise_scale = 3.0
    d = g.modifiers.new("d", "DISPLACE"); d.texture = t; d.strength = 0.5
    # 구멍 뚫린 콘크리트 판
    conc = L.add_bump(L.principled("conc", (0.32, 0.32, 0.31), rough=0.85), "noise", 12, 0.8, 0.01)
    for (x, y, sx, sy) in ((0, 5.1, 12.4, 4.2), (0, -5.1, 12.4, 4.2), (4.7, 0, 3.0, 6.0), (-4.7, 0, 3.0, 6.0)):
        L.box(sx, sy, 0.5, loc=(x, y, 0.4), mat=conc, name="pad", bevel=0.05)
    # 수직 갱(통)
    L.lathe([(3.0, 0.15), (3.0, -14.0), (3.3, -14.0), (3.3, 0.15)], name="shaft", mat=conc, steps=64)
    # 경고 줄무늬 테두리
    stripe = bpy.data.materials.new("stripe"); stripe.use_nodes = True; snt = stripe.node_tree
    wv = snt.nodes.new("ShaderNodeTexWave"); wv.wave_profile = "SAW"; wv.inputs["Scale"].default_value = 4
    cr = snt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation = "CONSTANT"; cr.color_ramp.elements[0].color = (0.02, 0.02, 0.02, 1); cr.color_ramp.elements[1].position = 0.5; cr.color_ramp.elements[1].color = (0.9, 0.65, 0.05, 1)
    snt.links.new(wv.outputs["Fac"], cr.inputs["Fac"]); snt.links.new(cr.outputs["Color"], snt.nodes["Principled BSDF"].inputs["Base Color"])
    for (x, y, sx, sy) in ((0, 2.1, 6.2, 0.15), (0, -2.1, 6.2, 0.15), (3.05, 0, 0.15, 4.3), (-3.05, 0, 0.15, 4.3)):
        L.box(sx, sy, 0.04, loc=(x, y, 0.66), mat=stripe, name="stripe")
    # 문 두 짝 (두꺼운 금속)
    metal = L.add_bump(L.principled("door", (0.28, 0.3, 0.27), metal=0.7, rough=0.45), "noise", 8, 0.5, 0.004)
    doors = []
    for sx in (-1, 1):
        dr = L.box(3.0, 4.0, 0.45, loc=(sx * 1.5, 0, 0.88), mat=metal, name="door", bevel=0.05)
        for k in range(4):
            L.box(0.12, 3.8, 0.1, loc=(sx * (0.5 + k * 0.6), 0, 1.15), mat=metal, name="rib", parent=None).parent = dr
        doors.append((dr, sx))
    for dr, sx in doors:
        for ch in dr.children:
            ch.location = ch.location - dr.location
    # 미사일 머리
    white = L.principled("msl", (0.85, 0.86, 0.85), rough=0.35, coat=0.4)
    L.lathe([(0.0, 0.2), (0.35, -0.4), (0.75, -1.6), (0.85, -2.6), (0.85, -12)], name="missile", mat=white, steps=64)
    L.empty("a_missile", loc=(0, 0, -0.2))
    # 갱 안 빨간 경고등
    reds = []
    for k in range(6):
        a = k * math.pi / 3
        rl = bpy.data.lights.new(f"r{k}", "POINT"); rl.color = (1.0, 0.1, 0.05); rl.shadow_soft_size = 0.1
        ro = bpy.data.objects.new(f"r{k}", rl); bpy.context.collection.objects.link(ro); ro.location = (math.cos(a) * 2.7, math.sin(a) * 2.7, -1.5 - (k % 2) * 2)
        L.sphere(0.08, loc=tuple(ro.location), mat=L.glow(f"rg{k}", (1.0, 0.1, 0.05), 20), name="rlamp", seg=10)
        reds.append(rl)
    # 김 (부피, 문틈에서 솟음)
    vm = bpy.data.materials.new("steam"); vm.use_nodes = True; vn = vm.node_tree
    for n_ in list(vn.nodes): vn.nodes.remove(n_)
    vo = vn.nodes.new("ShaderNodeOutputMaterial"); pv = vn.nodes.new("ShaderNodeVolumePrincipled")
    tc = vn.nodes.new("ShaderNodeTexCoord"); mp = vn.nodes.new("ShaderNodeMapping"); mp.name = "mp"
    nz = vn.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.6; nz.inputs["Detail"].default_value = 6
    vn.links.new(tc.outputs["Object"], mp.inputs[0]); vn.links.new(mp.outputs[0], nz.inputs["Vector"])
    sep = vn.nodes.new("ShaderNodeSeparateXYZ"); vn.links.new(tc.outputs["Object"], sep.inputs[0])
    # 가운데 기둥 모양: 반지름 거리로 감쇠
    ln = vn.nodes.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"
    cxy = vn.nodes.new("ShaderNodeCombineXYZ"); vn.links.new(sep.outputs["X"], cxy.inputs["X"]); vn.links.new(sep.outputs["Y"], cxy.inputs["Y"])
    vn.links.new(cxy.outputs[0], ln.inputs[0])
    rr = vn.nodes.new("ShaderNodeMapRange"); rr.name = "rad"; rr.inputs["From Min"].default_value = 0.1; rr.inputs["From Max"].default_value = 0.6
    sw = vn.nodes.new("ShaderNodeMath"); sw.operation = "ADD"; sw.inputs[1].default_value = 0.0
    vn.links.new(ln.outputs["Value"], sw.inputs[0]); vn.links.new(sep.outputs["Z"], sw.inputs[1])
    mz = vn.nodes.new("ShaderNodeMath"); mz.operation = "MULTIPLY"; mz.inputs[1].default_value = -0.04
    vn.links.new(sep.outputs["Z"], mz.inputs[0])
    sw2 = vn.nodes.new("ShaderNodeMath"); sw2.operation = "ADD"; vn.links.new(ln.outputs["Value"], sw2.inputs[0]); vn.links.new(mz.outputs[0], sw2.inputs[1])
    vn.links.new(sw2.outputs[0], rr.inputs["Value"])
    inv = vn.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0; vn.links.new(rr.outputs[0], inv.inputs[1])
    cn = vn.nodes.new("ShaderNodeMapRange"); cn.inputs["From Min"].default_value = 0.45; cn.inputs["From Max"].default_value = 0.7
    vn.links.new(nz.outputs["Fac"], cn.inputs["Value"])
    m1 = vn.nodes.new("ShaderNodeMath"); m1.operation = "MULTIPLY"; vn.links.new(inv.outputs[0], m1.inputs[0]); vn.links.new(cn.outputs[0], m1.inputs[1])
    m2 = vn.nodes.new("ShaderNodeMath"); m2.operation = "MULTIPLY"; m2.name = "dens"; m2.inputs[1].default_value = 0.0
    vn.links.new(m1.outputs[0], m2.inputs[0]); vn.links.new(m2.outputs[0], pv.inputs["Density"])
    pv.inputs["Color"].default_value = (0.92, 0.94, 1.0, 1)
    vn.links.new(pv.outputs[0], vo.inputs["Volume"])
    st = L.box(10, 10, 9, loc=(0, 0, 4.5), mat=vm, name="steam")
    st.scale = (1, 1, 1)
    moon = bpy.data.lights.new("moon", "SUN"); moon.energy = 0.6; moon.color = (0.6, 0.7, 1.0); moon.angle = math.radians(2)
    mo = bpy.data.objects.new("moon", moon); bpy.context.collection.objects.link(mo); mo.rotation_euler = (math.radians(50), 0, math.radians(30))
    flood = bpy.data.lights.new("flood", "SPOT"); flood.energy = 15000; flood.color = (1.0, 0.85, 0.65); flood.spot_size = math.radians(50); flood.shadow_soft_size = 0.5
    fo = bpy.data.objects.new("flood", flood); bpy.context.collection.objects.link(fo); fo.location = (-9, -9, 9); L.aim(fo, fo.location, Vector((0, 0, 0)))
    cam = L.camera((6, -9, 1.6), (0, 0, 1.0), lens=28, fstop=5.6, focus=10)
    N = s["frames"]

    def update(f):
        op = sm((f - 10) / 120)
        for dr, sx in doors:
            dr.location = (sx * (1.5 + 3.2 * op), 0, 0.88)
        vm.node_tree.nodes["dens"].inputs[1].default_value = 2.0 * sm((f - 25) / 40)
        vm.node_tree.nodes["mp"].inputs["Location"].default_value = (0.0, 0.0, -f * 0.03)
        vm.node_tree.nodes["rad"].inputs["From Max"].default_value = 0.5 + 1.0 * op
        for k, rl in enumerate(reds):
            rl.energy = 400 * (0.5 + 0.5 * math.sin(f * 0.25 + k))
        t = f / (N - 1); e = sm(t)
        p = Vector((10 - 5 * e, -14 + 7 * e, 3.0 + 9 * e))
        tgt = Vector((0, 0, 1.0 - 1.4 * e))
        L.aim(cam, p, tgt); cam.data.dof.focus_distance = (p - tgt).length
    return update
