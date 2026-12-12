"""광원 챔버 (크기 과장): 어두운 진공 속, 왼쪽 위 노즐에서 녹은 주석 방울이 줄지어 날아와 가운데 초점을 지남.
방울마다: 약한 붉은 레이저 → 팬케이크로 납작해짐 → 센 레이저 → 보랏빛·흰빛 플라스마 폭발(빛이 뒤쪽 거대한 오목 거울
(무지갯빛 다층 코팅)에 번쩍 비침) + 이온 불티. 60프레임마다 한 번 (슬로모션). 0~299."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import bpy
from mathutils import Vector
from film import lib3d as L

ANCHORS = ["a_focus", "a_nozzle", "a_mirror"]
PERIOD = 60
OFF = 18  # 첫 폭발 프레임 = OFF + 24


def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def build(s):
    L.reset(1080, 1920)
    _c = bpy.context.scene.cycles
    _c.max_bounces = 5; _c.glossy_bounces = 3; _c.diffuse_bounces = 2; _c.transmission_bounces = 2; _c.transparent_max_bounces = 4
    L.world("studio_small_09", strength=0.015, rot=1.0, bg=(0.001, 0.001, 0.003))
    rnd = random.Random(3)
    L.bloom(threshold=1.0, strength=0.9, size=0.7)
    # 오목 집광 거울: 구의 일부 (지름 ~5), 가운데 구멍
    bpy.ops.mesh.primitive_uv_sphere_add(radius=4.0, segments=128, ring_count=64, location=(0, 0, 0))
    mir = bpy.context.object; mir.name = "collector"
    import bmesh
    bm = bmesh.new(); bm.from_mesh(mir.data)
    kill = [v for v in bm.verts if v.co.x > -2.6 or (v.co.y ** 2 + v.co.z ** 2) < 0.18]
    bmesh.ops.delete(bm, geom=kill, context="VERTS"); bm.to_mesh(mir.data); bm.free()
    for p in mir.data.polygons: p.use_smooth = True
    mir.location = (1.8, 0, 0)  # 초점 근처에 오도록
    sol = mir.modifiers.new("sol", "SOLIDIFY"); sol.thickness = 0.12
    mm = bpy.data.materials.new("coll"); mm.use_nodes = True
    pb = mm.node_tree.nodes["Principled BSDF"]
    pb.inputs["Base Color"].default_value = (0.85, 0.8, 0.75, 1); pb.inputs["Metallic"].default_value = 1.0
    pb.inputs["Roughness"].default_value = 0.08
    pb.inputs["Thin Film Thickness"].default_value = 520.0; pb.inputs["Thin Film IOR"].default_value = 1.6
    mir.data.materials.append(mm)
    # 거울 테두리 링
    steel = L.add_bump(L.principled("st", (0.5, 0.52, 0.56), rough=0.3, metal=1.0), "noise", 30, 0.2, 0.004)
    ring = L.cyl(3.05, 0.25, loc=(-0.8, 0, 0), rot=(0, math.radians(90), 0), verts=128, mat=steel, name="ringo")
    # 챔버 벽 + 푸른 창 고리들 (거울·방울에 비칠 것)
    wall = L.add_bump(L.principled("wall", (0.08, 0.085, 0.09), rough=0.35, metal=0.9), "noise", 8, 0.3, 0.01)
    bpy.ops.mesh.primitive_cylinder_add(radius=7.5, depth=14, vertices=96, location=(0, 0, 0))
    ch = bpy.context.object; ch.name = "chamber"; ch.data.materials.append(wall)
    for p in ch.data.polygons: p.use_smooth = True
    port_m = L.glow("port", (0.35, 0.6, 1.0), 6.0)
    warm_m = L.glow("portw", (1.0, 0.55, 0.25), 4.0)
    for k in range(10):
        a = k / 10 * math.tau + 0.3
        zz = (-2.5, 0.5, 3.0)[k % 3]
        o = L.cyl(0.55, 0.08, loc=(7.3 * math.cos(a), 7.3 * math.sin(a), zz), rot=(0, math.radians(90), a), verts=48, mat=(port_m if k % 4 else warm_m), name=f"port{k}")
    for k in range(6):
        L.box(0.1, 3.0, 0.06, loc=(-2.0 + k * 1.2, 7.2, 5.5), mat=port_m, name=f"strip{k}")
    # 노즐 (왼쪽 위)
    noz = L.empty("nozzle", loc=(-0.3, 0, 3.2))
    L.cyl(0.18, 1.2, loc=(0, 0, 0.6), verts=48, bevel=0.03, mat=steel, parent=noz, name="nozbody")
    L.cyl(0.05, 0.25, loc=(0, 0, -0.1), verts=24, mat=steel, parent=noz, name="noztip")
    # 방울 받는 통 (아래)
    L.cyl(0.35, 0.8, loc=(0.3, 0, -3.4), verts=48, bevel=0.03, mat=steel, name="catcher")
    tin = L.principled("tin", (0.82, 0.83, 0.86), rough=0.05, metal=1.0)
    hot = L.principled("tinhot", (0.82, 0.83, 0.86), rough=0.05, metal=1.0)
    hot.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1.0, 0.35, 0.1, 1)
    drops = []
    for k in range(10):
        o = L.sphere(0.11, mat=tin, name=f"drop{k}", seg=32)
        drops.append(o)
    # 팬케이크 + 플라스마
    pan = L.sphere(0.11, mat=hot, name="pancake", seg=32)
    pl_m = L.glow("plasma", (0.75, 0.55, 1.0), 0.0)
    plasma = L.sphere(0.15, mat=pl_m, name="plasma", seg=32)
    sh_m = bpy.data.materials.new("shell"); sh_m.use_nodes = True
    nt = sh_m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission"); tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = 0.08
    mx = nt.nodes.new("ShaderNodeMixShader")
    em.inputs[0].default_value = (0.55, 0.4, 1.0, 1); em.name = "E"
    nt.links.new(lw.outputs["Facing"], mx.inputs[0]); nt.links.new(em.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2])
    # facing 높을수록(가장자리) 빛남 → inputs[1]=em at fac 0 ... 반대로: 가장자리=1 → tr; 바꿔 연결
    nt.links.remove(mx.inputs[1].links[0]); nt.links.remove(mx.inputs[2].links[0])
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    shell = L.sphere(0.3, mat=sh_m, name="shell", seg=48)
    # 플라스마 빛 (주변을 실제로 비춤)
    pl_light = bpy.data.lights.new("pl", "POINT"); pl_light.color = (0.7, 0.55, 1.0); pl_light.shadow_soft_size = 0.15
    plo = bpy.data.objects.new("pl", pl_light); bpy.context.collection.objects.link(plo)
    # 레이저 (적외선이라 실제론 안 보이지만 그림으로: 붉은 빛줄기) — 거울 가운데 구멍에서 초점으로
    las_m = L.glow("laser", (1.0, 0.12, 0.08), 0.0)
    laser = L.cyl(0.035, 2.4, loc=(-1.2, 0, 0), rot=(0, math.radians(90), 0), verts=16, mat=las_m, name="laser")
    las2 = L.glow("laser2", (1.0, 0.25, 0.1), 0.0)
    laserw = L.cyl(0.11, 2.4, loc=(-1.2, 0, 0), rot=(0, math.radians(90), 0), verts=16, mat=las2, name="laserw")
    # 불티 (이온 조각)
    spk_m = L.glow("ion", (0.7, 0.6, 1.0), 30.0)
    ions = []
    for k in range(80):
        o = L.cyl(0.008, 1.0, verts=6, mat=spk_m, name=f"ion{k}")
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized()
        ions.append((o, d, rnd.uniform(0.04, 0.12), rnd.uniform(0, 1)))
    L.empty("a_focus", loc=(0, 0, 0)); L.empty("a_nozzle", loc=(-0.3, 0, 3.2)); L.empty("a_mirror", loc=(-1.5, 1.6, 1.0))
    L.area("key", (2, -5, 4), (0, 0, 0), 60, 3, (0.6, 0.7, 1.0))
    L.area("rim", (3, 4, 1), (0, 0, 0), 30, 2, (1.0, 0.6, 0.4))
    for n in ("key", "rim"):
        bpy.data.objects[n].visible_camera = False; bpy.data.objects[n].visible_glossy = False
    cam = L.camera((4.5, -5.0, 1.0), (0, 0, 0), lens=30, fstop=4.0, focus=6.5)
    N = s["frames"]
    V = 3.2 / 24.0  # 방울 속도 (단위/프레임): 노즐→초점 24프레임

    def eff(f):
        """0~299 보통 속도 / 300~599 한 번의 폭발을 아주 느리게 (팬케이크·플라스마 단계에 프레임 더 줌)."""
        if f < 300:
            return f
        g = f - 300
        ph = 10.0
        for rate, until in ((0.25, 34.0), (0.1, 46.0), (0.21, 70.0)):
            need = (until - ph) / rate
            if g <= need:
                return OFF + 5 * PERIOD + ph + g * rate
            g -= need; ph = until
        return OFF + 5 * PERIOD + ph

    def update(f0):
        f = eff(f0)
        slow = f0 >= 300
        ph = (f - OFF) % PERIOD
        # 방울 줄: PERIOD/3 간격으로 계속 떨어짐 (폭발하는 건 매 3번째... 단순화: 모든 방울이 초점을 지나며 3개 중 1개만 터짐)
        for k, o in enumerate(drops):
            t = (f - OFF + k * (PERIOD / 3.0)) % (PERIOD * 10 / 3.0)
            z = 3.05 - t * V
            x = -0.3 + 0.3 * (3.05 - z) / 6.4
            o.location = (x * 0 + (-0.3 + 0.3 * min(1, (3.05 - z) / 3.05)) if z > 0 else 0.0 + 0.1 * (-z) / 3.4, 0, z)
            o.scale = (1, 1, 1)
            # 이번 폭발 대상이면 숨김 (팬케이크·플라스마가 대신함)
            if abs(z) < 0.05 + V and 20 <= ph <= 45:
                o.scale = (0.001, 0.001, 0.001)
            if z < -3.2:
                o.scale = (0.001, 0.001, 0.001)
        # 단계: 22 약한 레이저 → 24~33 팬케이크 → 34 센 레이저 → 34~50 폭발
        pre = 22 <= ph <= 26
        main = 33 <= ph <= 37
        las_m.node_tree.nodes["Emission"].inputs[1].default_value = (8 if pre else 0) + (60 if main else 0)
        las2.node_tree.nodes["Emission"].inputs[1].default_value = (0.6 if pre else 0) + (5 if main else 0)
        laser.scale = (1, 1, 1) if (pre or main) else (0.001, 0.001, 0.001)
        laserw.scale = laser.scale
        if 24 <= ph < 34:
            u = (ph - 24) / 10.0
            pan.location = (0, 0, 0); pan.scale = (1 + 2.4 * sm(u), 1 + 2.4 * sm(u), 1 - 0.75 * sm(u))
            pan.rotation_euler = (0, math.radians(90), 0)
            hot.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 2.0 * sm(u)
        else:
            pan.scale = (0.001, 0.001, 0.001)
        if 34 <= ph < 58:
            u = (ph - 34) / 24.0
            e = math.exp(-u * 4.0)
            plasma.scale = [0.4 + 2.2 * sm(min(1, u * 3))] * 3
            pl_m.node_tree.nodes["Emission"].inputs[1].default_value = 130 * e
            shell.scale = [0.5 + 4.5 * sm(u)] * 3
            sh_m.node_tree.nodes["E"].inputs[1].default_value = 4 * e
            pl_light.energy = 6000 * e
        else:
            plasma.scale = (0.001,) * 3; shell.scale = (0.001,) * 3
            pl_m.node_tree.nodes["Emission"].inputs[1].default_value = 0
            sh_m.node_tree.nodes["E"].inputs[1].default_value = 0
            pl_light.energy = 0
        for o, d, sp, p0 in ions:
            t = ph - 34 - p0 * 3
            if 0 <= t < 22:
                vel = d * sp * (1 - t / 30)
                o.location = d * sp * t * 1.0
                o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y")
                c = max(0.001, 1 - t / 22)
                o.scale = (c, c, max(0.05, sp * 3))
            else:
                o.location = (0, 0, -50)
        if not slow:
            u = f0 / 299.0; e = sm(u)
            ang = math.radians(38 - 22 * e)
            r = 6.0 - 1.8 * e
            p = Vector((r * math.sin(ang) + 0.8, -r * math.cos(ang), 0.9 - 0.5 * e))
            L.aim(cam, p, Vector((-0.4, 0, 0.1)))
        else:
            u = (f0 - 300) / 299.0; e = sm(u)
            ang = math.radians(70 - 50 * e)
            r = 2.2 - 0.5 * e
            p = Vector((r * math.sin(ang) + 0.3, -r * math.cos(ang), 0.35 - 0.2 * e))
            L.aim(cam, p, Vector((-0.05, 0, 0.0)))
        cam.data.dof.focus_distance = (p - Vector((0, 0, 0))).length
    return update
