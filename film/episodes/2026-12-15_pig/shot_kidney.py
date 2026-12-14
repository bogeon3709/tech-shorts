"""수술대 위 돼지 신장 (주인공·훅): 수술등 아래 파란 수술포 위 금속 트레이, 차가운 김이 피어오르는 회색 신장.
혈관(동맥·정맥) 겸자 70~ 풀림 → 신장문부터 피가 번지며 분홍·선홍으로 살아남 80~210, 표면 물방울 반짝,
요관 끝에서 노란 방울 맺혀 떨어짐 250~330. 카메라: 낮게 천천히 돌며 다가감. 0~359."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as PT
from film import lib3d as L
from mathutils import Vector
import bpy

ANCHORS = ["a_kidney", "a_ureter", "a_clamp"]


def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def build(s):
    L.reset(1080, 1920)
    PT.setup_look(exposure=0.0, bloom=0.4)
    L.world("studio_small_09", strength=0.03, rot=1.0, bg=(0.004, 0.008, 0.012))
    rnd = random.Random(1)
    # 수술포 (주름)
    drape = L.add_bump(L.principled("drape", (0.05, 0.22, 0.3), rough=0.85), "noise", 400, 0.3, 0.0003)
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=160, y_subdivisions=160, size=1.2, location=(0, 0, -0.03))
    dr = bpy.context.object; dr.data.materials.append(drape)
    t = bpy.data.textures.new("fold", "CLOUDS"); t.noise_scale = 0.06
    d = dr.modifiers.new("d", "DISPLACE"); d.texture = t; d.strength = 0.012
    dr.modifiers.new("s", "SUBSURF").levels = 1
    for p in dr.data.polygons: p.use_smooth = True
    # 금속 신장 접시(트레이)
    steel = L.add_bump(L.principled("steel", (0.75, 0.76, 0.78), metal=1.0, rough=0.18), "noise", 300, 0.05, 0.0002)
    tray = L.lathe([(0.0, 0.0), (0.09, 0.0), (0.105, 0.012), (0.11, 0.02), (0.106, 0.021), (0.1, 0.014), (0.088, 0.004), (0.0, 0.004)], name="tray", mat=steel, loc=(0, 0, -0.026))
    tray.scale = (1.35, 0.95, 1)
    # 얼음 슬러시 (차가운 보관) 일부
    ice = L.principled("ice", (0.85, 0.92, 1.0), rough=0.15, transm=0.9, ior=1.31)
    for k in range(60):
        a = rnd.uniform(0, 6.28); r_ = rnd.uniform(0.06, 0.11)
        L.box(rnd.uniform(0.006, 0.014), rnd.uniform(0.006, 0.014), rnd.uniform(0.005, 0.01), loc=(math.cos(a) * r_ * 1.3, math.sin(a) * r_ * 0.9, -0.018), rot=(rnd.uniform(0, 3), rnd.uniform(0, 3), rnd.uniform(0, 3)), bevel=0.002, mat=ice, name="ice")
    # 신장
    K = PT.kidney_mesh()
    km = PT.kidney_mat(); K.data.materials.append(km)
    K.location = (0, 0, -0.002); K.rotation_euler = (0, 0, math.radians(-15))
    bpy.context.view_layer.update()
    PT.droplets(K, 70, r=(0.0005, 0.0012))
    M = K.matrix_world
    h = PT.HILUM
    art = L.principled("artery", (0.55, 0.12, 0.12), rough=0.3, coat=1.0, sss=0.5, sss_radius=(1, 0.2, 0.1))
    ven = L.principled("vein", (0.25, 0.08, 0.16), rough=0.3, coat=1.0, sss=0.5, sss_radius=(1, 0.2, 0.2))
    ure = L.principled("ureter", (0.8, 0.68, 0.6), rough=0.35, coat=0.8, sss=0.6, sss_radius=(1, 0.6, 0.4))
    for b_ in (art, ven, ure): b_.node_tree.nodes["Principled BSDF"].inputs["Subsurface Scale"].default_value = 0.003
    va = L.curve_tube([(h.x + 0.004, h.y - 0.004, 0.006), (0.006, 0.05, 0.01), (0.014, 0.07, -0.004), (0.02, 0.085, -0.04)], radius=0.0035, mat=art, parent=K, name="artery")
    vv = L.curve_tube([(h.x - 0.006, h.y - 0.004, 0.0), (-0.01, 0.05, 0.003), (-0.014, 0.068, -0.008), (-0.016, 0.08, -0.04)], radius=0.005, mat=ven, parent=K, name="vein")
    uu = L.curve_tube([(h.x, h.y - 0.006, -0.008), (0.0, 0.04, -0.016), (-0.03, 0.07, -0.02), (-0.07, 0.085, -0.02), (-0.1, 0.08, -0.024)], radius=0.0022, mat=ure, parent=K, name="ureter")
    # 혈관 겸자 (불독 클램프) 2개
    clamps = []
    for (cx, cy, cz) in ((0.008, 0.055, 0.009), (-0.011, 0.055, 0.003)):
        cg = L.empty("clamp", loc=(cx, cy, cz), parent=K)
        jaws = []
        for sgn in (-1, 1):
            j = L.empty("jaw", loc=(0, 0, 0), parent=cg)
            L.box(0.004, 0.0022, 0.016, loc=(0, 0, sgn * 0.002), mat=steel, parent=j, name="jw", bevel=0.0006)
            jaws.append((j, sgn))
        L.cyl(0.0025, 0.007, loc=(0, 0, 0), rot=(0, math.radians(90), 0), verts=24, mat=steel, parent=cg, name="spring")
        cg.rotation_euler = (0, math.radians(90), 0)
        clamps.append((cg, jaws))
    # 요관 끝 방울
    urine = L.principled("urine", (1.0, 0.85, 0.35), rough=0.0, transm=1.0, ior=1.34)
    drop = L.sphere(0.0022, loc=(0, 0, 0), mat=urine, name="udrop", seg=24)
    tip = M @ Vector((-0.1, 0.08, -0.024))
    L.empty("a_kidney", loc=tuple(M @ Vector((0, -0.005, 0.02)))); L.empty("a_ureter", loc=tuple(tip)); L.empty("a_clamp", loc=tuple(M @ Vector((0.008, 0.055, 0.009))))
    # 차가운 김 (부피)
    vm = bpy.data.materials.new("mist"); vm.use_nodes = True; vn = vm.node_tree
    for n_ in list(vn.nodes): vn.nodes.remove(n_)
    vo = vn.nodes.new("ShaderNodeOutputMaterial"); pv = vn.nodes.new("ShaderNodeVolumePrincipled")
    nz = vn.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 18; nz.inputs["Detail"].default_value = 4
    tc = vn.nodes.new("ShaderNodeTexCoord"); mp = vn.nodes.new("ShaderNodeMapping"); mp.name = "mp"
    vn.links.new(tc.outputs["Object"], mp.inputs[0]); vn.links.new(mp.outputs[0], nz.inputs["Vector"])
    gz = vn.nodes.new("ShaderNodeSeparateXYZ"); vn.links.new(tc.outputs["Object"], gz.inputs[0])
    fall = vn.nodes.new("ShaderNodeMapRange"); fall.inputs["From Min"].default_value = 1.0; fall.inputs["From Max"].default_value = -1.0
    vn.links.new(gz.outputs["Z"], fall.inputs["Value"])
    cr = vn.nodes.new("ShaderNodeMapRange"); cr.inputs["From Min"].default_value = 0.5; cr.inputs["From Max"].default_value = 0.75
    vn.links.new(nz.outputs["Fac"], cr.inputs["Value"])
    m1 = vn.nodes.new("ShaderNodeMath"); m1.operation = "MULTIPLY"; vn.links.new(cr.outputs[0], m1.inputs[0]); vn.links.new(fall.outputs[0], m1.inputs[1])
    m2 = vn.nodes.new("ShaderNodeMath"); m2.operation = "MULTIPLY"; m2.name = "dens"; m2.inputs[1].default_value = 6.0
    vn.links.new(m1.outputs[0], m2.inputs[0]); vn.links.new(m2.outputs[0], pv.inputs["Density"])
    pv.inputs["Color"].default_value = (0.9, 0.95, 1.0, 1)
    vn.links.new(pv.outputs[0], vo.inputs["Volume"])
    mist = L.box(0.28, 0.22, 0.08, loc=(0, 0, 0.03), mat=vm, name="mist")
    # 조명: 수술등(큰 원형 위) + 차가운 림 + 따뜻한 보조
    L.area("ortop", (0.05, -0.05, 0.9), (0, 0, 0), 22, 0.6, (1.0, 0.97, 0.92), shape="DISK")
    L.area("rim", (-0.25, 0.35, 0.18), (0, 0, 0), 6, 0.25, (0.5, 0.75, 1.0))
    L.area("fillw", (0.35, -0.3, 0.12), (0, 0, 0), 2, 0.3, (1.0, 0.8, 0.65))
    for nm in ("ortop", "rim", "fillw"): bpy.data.objects[nm].visible_camera = False
    # 뒤쪽 흐릿한 수술 기구
    for k in range(7):
        L.cyl(0.003, 0.14, loc=(-0.16 + k * 0.05, 0.2, -0.02), rot=(math.radians(90), 0, rnd.uniform(-0.3, 0.3)), verts=16, mat=steel, name="inst")
    cam = L.camera((0.18, -0.24, 0.12), (0, 0, 0.0), lens=60, fstop=2.8, focus=0.3)
    N = s["frames"]

    def update(f):
        rel = sm((f - 70) / 18)
        for cg, jaws in clamps:
            for j, sgn in jaws:
                j.rotation_euler = (0, 0, 0); j.location = (0, 0, sgn * 0.003 * rel)
            cg.location = cg.location
        km.node_tree.nodes["flood"].outputs[0].default_value = 1.15 * sm((f - 80) / 130) ** 0.8
        vm.node_tree.nodes["dens"].inputs[1].default_value = 6.0 * (1 - 0.85 * sm((f - 60) / 160))
        vm.node_tree.nodes["mp"].inputs["Location"].default_value = (0.0, 0.0, -f * 0.004)
        # 요관 방울
        g = sm((f - 250) / 50); fall = max(0.0, (f - 305) / 25)
        r = 0.0003 + 0.0026 * g
        drop.scale = (r / 0.0022, r / 0.0022, r / 0.0022 * (1 + 0.4 * g))
        drop.location = tip + Vector((0, 0, -r - 0.5 * 9.8 * (fall / 30) ** 2 * 0.3))
        drop.hide_render = f < 250 or fall > 1.0
        t = f / (N - 1); e = sm(t)
        ang = math.radians(35 - 50 * e)
        dist = 0.34 - 0.1 * e
        p = Vector((dist * math.sin(ang), dist * math.cos(ang) * 0.8, 0.22 - 0.06 * e))
        tgt = Vector((0.0, 0.02, 0.0)).lerp(Vector((-0.05, 0.06, -0.01)), sm((t - 0.72) / 0.28))
        L.aim(cam, p, tgt); cam.data.dof.focus_distance = (p - tgt).length
    return update
