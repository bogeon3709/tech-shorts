"""미사일 경보 상황실 (주인공·훅): 어두운 지휘실, 앞쪽 거대한 곡면 화면에 점으로 된 세계 지도, 위에 빨간 디지털 시계
23:59:55 → 00:00:00 (150 프레임). 맨 앞줄 콘솔에 두 나라 장교(뒷모습) 둘이 나란히 앉아 있음. 자정 순간 빨간 경광등이
돌고 화면에 미사일 궤적 경보선이 그려짐 150~250 → 250~ 경보 꺼지고 푸른빛 '정상'으로 가라앉음. 0~359."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from film import lib3d as L
from mathutils import Vector
import bpy, bmesh

HERE = Path(__file__).resolve().parent
ANCHORS = ["a_clock", "a_officers", "a_arc"]


def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def build(s):
    L.reset(1080, 1920)
    sc = bpy.context.scene
    c = sc.cycles; c.max_bounces = 6; c.glossy_bounces = 3; c.diffuse_bounces = 2; c.volume_bounces = 1
    try: sc.view_settings.look = "AgX - Punchy"
    except Exception: pass
    L.bloom(threshold=0.9, strength=0.7, size=0.6)
    L.world("studio_small_09", strength=0.0, rot=0.0, bg=(0.0, 0.0, 0.0))
    rnd = random.Random(3)
    fl = L.add_bump(L.principled("floor", (0.02, 0.022, 0.025), rough=0.25, coat=0.6), "noise", 20, 0.1, 0.0005)
    L.box(30, 30, 0.1, loc=(0, 0, -0.05), mat=fl, name="floor")
    wallm = L.principled("walls", (0.03, 0.035, 0.04), rough=0.6)
    L.box(30, 0.2, 8, loc=(0, 7.5, 4), mat=wallm, name="back")
    L.box(30, 30, 0.2, loc=(0, 0, 6.5), mat=wallm, name="ceil")
    # 곡면 대형 화면 (지도)
    R = 8.0; ARC = math.radians(80); H0, H1 = 1.2, 4.6
    me = bpy.data.meshes.new("wall"); bm = bmesh.new()
    NU, NV = 64, 8
    vs = [[bm.verts.new(((R * math.sin((i / NU - 0.5) * ARC)), R - R * math.cos((i / NU - 0.5) * ARC) + 6.8 - R * 0 - 0.0, H0 + (H1 - H0) * j / NV)) for j in range(NV + 1)] for i in range(NU + 1)]
    for i in range(NU):
        for j in range(NV):
            bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
    uv = bm.loops.layers.uv.new()
    for fc in bm.faces:
        for lp in fc.loops:
            co = lp.vert.co
            a = math.asin(max(-1, min(1, co.x / R)))
            lp[uv].uv = (a / ARC + 0.5, (co.z - H0) / (H1 - H0))
    bm.to_mesh(me); bm.free()
    wobj = bpy.data.objects.new("wall", me); bpy.context.collection.objects.link(wobj)
    wobj.location = (0, 0, 0)
    mm = bpy.data.materials.new("map"); mm.use_nodes = True; nt = mm.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0, 0, 0, 1); b.inputs["Roughness"].default_value = 0.2
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(str(HERE / "wallmap.png"))
    tint = nt.nodes.new("ShaderNodeMix"); tint.data_type = "RGBA"; tint.blend_type = "MULTIPLY"; tint.inputs[0].default_value = 1.0; tint.name = "tint"
    tint.inputs[7].default_value = (1, 1, 1, 1)
    nt.links.new(tx.outputs["Color"], tint.inputs[6]); nt.links.new(tint.outputs[2], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 2.5
    me.materials.append(mm)
    # 화면 위 좌표 (경도·위도 → 곡면)
    def wp(lat, lon, off=0.03):
        u = (lon + 180) / 360; v = (lat + 80) / 160
        a = (u - 0.5) * ARC
        return Vector((R * math.sin(a), R - R * math.cos(a) + 6.8 - off, H0 + (H1 - H0) * v))
    arcm = L.glow("arc", (1.0, 0.12, 0.08), 0.0)
    arcs = []
    for (la1, lo1, la2, lo2, h) in ((56, 45, 40, -95, 28), (39, -100, 57, 60, 26), (60, 95, 45, -120, 22), (38, -77, 50, 30, 30), (55, 38, 34, -118, 34)):
        pts = []
        for k in range(24):
            t = k / 23
            la = la1 + (la2 - la1) * t + h * math.sin(math.pi * t); lo = lo1 + (lo2 - lo1) * t
            pts.append(tuple(wp(la, lo, 0.05)))
        cu = L.curve_tube(pts, radius=0.012, mat=arcm, name="arc")
        cu.data.bevel_factor_mapping_end = "SPLINE"
        arcs.append(cu)
        tgt = L.sphere(0.05, loc=tuple(wp(la2, lo2, 0.05)), mat=arcm, name="tgt", seg=12)
    L.empty("a_arc", loc=tuple(wp(70, -30, 0.1)))
    # 디지털 시계
    bpy.ops.object.text_add(location=(0, 6.6, 5.0)); clk = bpy.context.object; clk.name = "clock"
    clk.rotation_euler = (math.radians(90), 0, 0); clk.data.align_x = "CENTER"; clk.data.size = 0.9; clk.data.extrude = 0.03
    clk.data.body = "23:59:55"
    cm = L.glow("clockm", (1.0, 0.08, 0.05), 8.0); clk.data.materials.append(cm)
    L.box(5.2, 0.1, 1.3, loc=(0, 6.75, 5.3), mat=L.principled("clockbg", (0.01, 0.01, 0.01), rough=0.3), name="clockbg")
    L.empty("a_clock", loc=(0, 6.6, 5.3))
    # 콘솔 줄
    mons = [L.glow(f"mon{k}", (1, 1, 1), 1.0) for k in range(3)]
    for k, mt in enumerate(mons):
        n = mt.node_tree; e = n.nodes["Emission"]; t2 = n.nodes.new("ShaderNodeTexImage"); t2.image = bpy.data.images.load(str(HERE / f"mon{k}.png"))
        n.links.new(t2.outputs["Color"], e.inputs["Color"]); e.inputs["Strength"].default_value = 1.6
    desk = L.principled("desk", (0.06, 0.065, 0.07), rough=0.35, metal=0.3)
    for row, (y, z0) in enumerate(((3.2, 0.0), (1.4, 0.35), (-0.4, 0.7))):
        if row > 0:
            L.box(14, 1.8, z0, loc=(0, y - 0.2, z0 / 2), mat=desk, name="tier")
        for i in range(-6, 7):
            x = i * 1.0
            L.box(0.9, 0.6, 0.75, loc=(x, y, z0 + 0.375), mat=desk, name="console", bevel=0.02)
            m_ = L.box(0.55, 0.03, 0.36, loc=(x, y + 0.12, z0 + 1.0), rot=(math.radians(-12), 0, 0), mat=mons[rnd.randrange(3)], name="mon")
            L.box(0.6, 0.04, 0.4, loc=(x, y + 0.15, z0 + 1.0), rot=(math.radians(-12), 0, 0), mat=desk, name="monb")
    # 앞줄 두 장교 (뒷모습)
    uni = L.principled("uni", (0.05, 0.07, 0.06), rough=0.7)
    uni2 = L.principled("uni2", (0.04, 0.05, 0.08), rough=0.7)
    skin = L.principled("hair", (0.03, 0.025, 0.02), rough=0.8)
    for sx, um in ((-0.5, uni), (0.5, uni2)):
        L.cyl(0.24, 0.7, loc=(sx, 2.75, 1.05), verts=24, mat=um, name="torso").scale = (1.0, 0.7, 1)
        L.sphere(0.27, loc=(sx, 2.75, 1.38), scale=(1.0, 0.65, 0.35), mat=um, name="shoulder")
        L.sphere(0.12, loc=(sx, 2.78, 1.6), scale=(0.9, 1.0, 1.1), mat=skin, name="head")
        L.box(0.5, 0.08, 0.7, loc=(sx, 2.45, 0.85), mat=desk, name="chairback", bevel=0.03)
    L.empty("a_officers", loc=(0, 2.75, 1.5))
    rl = L.area("offrim", (0, 1.2, 2.2), (0, 2.75, 1.4), 25, 1.5, (0.6, 0.75, 0.9)); rl.visible_camera = False; rl.visible_glossy = False
    # 경광등 (회전 스폿) + 안개
    beacons = []
    for x in (-5, 5):
        L.cyl(0.12, 0.2, loc=(x, 5.5, 6.25), verts=24, mat=L.glow(f"bc{x}", (1.0, 0.1, 0.05), 0.0), name="bcap")
        sp = bpy.data.lights.new(f"bl{x}", "SPOT"); sp.color = (1.0, 0.08, 0.04); sp.spot_size = math.radians(35); sp.spot_blend = 0.4; sp.shadow_soft_size = 0.05
        so = bpy.data.objects.new(f"bl{x}", sp); bpy.context.collection.objects.link(so); so.location = (x, 5.5, 6.1)
        beacons.append((so, sp, bpy.data.materials[f"bc{x}"]))
    vm = bpy.data.materials.new("haze"); vm.use_nodes = True; vn = vm.node_tree
    for n_ in list(vn.nodes): vn.nodes.remove(n_)
    vo = vn.nodes.new("ShaderNodeOutputMaterial"); vs_ = vn.nodes.new("ShaderNodeVolumeScatter"); vs_.inputs["Density"].default_value = 0.025; vs_.inputs["Anisotropy"].default_value = 0.4
    vn.links.new(vs_.outputs[0], vo.inputs["Volume"])
    L.box(16, 12, 6.4, loc=(0, 1.5, 3.2), mat=vm, name="haze")
    amb = L.area("amb", (0, -3, 5.5), (0, 3, 2), 60, 6, (0.4, 0.6, 0.8)); amb.visible_camera = False; amb.visible_glossy = False
    cam = L.camera((0.9, -1.6, 2.0), (0, 6.5, 3.2), lens=22, fstop=4.0, focus=7)
    N = s["frames"]

    def update(f):
        sec = min(5, f // 30)
        clk.data.body = "23:59:5%d" % (5 + sec) if f < 150 else "00:00:00"
        alarm = sm((f - 150) / 6) * (1 - sm((f - 250) / 30))
        calm = sm((f - 255) / 40)
        cm.node_tree.nodes["Emission"].inputs[0].default_value = (1.0 - 0.8 * calm, 0.08 + 0.8 * calm, 0.05 + 0.5 * calm, 1)
        cm.node_tree.nodes["Emission"].inputs[1].default_value = 8 + (12 * alarm if (f // 8) % 2 == 0 else 0)
        for k, cu in enumerate(arcs):
            cu.data.bevel_factor_end = max(0.001, sm((f - 152 - k * 8) / 45))
        arcm.node_tree.nodes["Emission"].inputs[1].default_value = 25 * alarm
        tint = mm.node_tree.nodes["tint"]
        tint.inputs[7].default_value = (1.0, 1.0 - 0.75 * alarm, 1.0 - 0.75 * alarm, 1)
        for so, sp, bm_ in beacons:
            so.rotation_euler = (math.radians(60), 0, f * 0.18 + (0 if so.location.x < 0 else math.pi))
            sp.energy = 3000 * alarm
            bm_.node_tree.nodes["Emission"].inputs[1].default_value = 30 * alarm
        t = f / (N - 1)
        e = sm(t)
        p = Vector((0.15 - 0.15 * e, 0.9 + 0.5 * e, 1.95 - 0.05 * e))
        tgt = Vector((0, 6.5, 2.45 + 0.4 * sm((f - 120) / 60) - 0.3 * calm))
        L.aim(cam, p, tgt); cam.data.dof.focus_distance = (p - tgt).length
    return update
