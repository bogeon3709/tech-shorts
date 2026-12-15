"""사이보그 해파리 편 공통: 보름달물해파리(투명한 종 + 네잎 생식소 + 구완 + 촉수 술) + 전자 박동기(작은 기판·LED·금 전극)
+ 선택: 3D 프린터 '모자'. 단위 m (종 반지름 0.5)."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import bpy
import bmesh
from mathutils import Vector, Matrix
from film import lib3d as L

NU, NV = 22, 96


def setup_look(exposure=0.0, bloom=0.7):
    c = bpy.context.scene.cycles
    c.max_bounces = 10; c.glossy_bounces = 3; c.diffuse_bounces = 2; c.transmission_bounces = 8; c.transparent_max_bounces = 12; c.volume_bounces = 1
    try:
        bpy.context.scene.view_settings.look = "AgX - Punchy"
    except Exception:
        pass
    bpy.context.scene.view_settings.exposure = exposure
    if bloom:
        L.bloom(threshold=0.9, strength=bloom, size=0.6)


def ocean(haze=0.012, rays=True, snow=300, seed=1, size=12, center=(0, 0, 0)):
    """깊은 바다: 푸른 부피 안개 + 위에서 내려오는 빛줄기 + 바다 눈(떠다니는 입자)."""
    rnd = random.Random(seed)
    L.world("studio_small_09", strength=0.0, rot=0.0, bg=(0.0, 0.004, 0.012))
    vm = bpy.data.materials.new("water"); vm.use_nodes = True; vn = vm.node_tree
    for n_ in list(vn.nodes): vn.nodes.remove(n_)
    vo = vn.nodes.new("ShaderNodeOutputMaterial"); pv = vn.nodes.new("ShaderNodeVolumePrincipled")
    pv.inputs["Density"].default_value = haze; pv.inputs["Color"].default_value = (0.35, 0.7, 1.0, 1); pv.inputs["Anisotropy"].default_value = 0.6
    pv.inputs["Absorption Color"].default_value = (0.2, 0.6, 0.9, 1)
    vn.links.new(pv.outputs[0], vo.inputs["Volume"])
    cx, cy, cz = center
    L.box(size, size, size * 1.6, loc=(cx, cy, cz), mat=vm, name="water")
    if rays:
        sun = bpy.data.lights.new("sunray", "SPOT"); sun.energy = 60000; sun.spot_size = math.radians(30); sun.spot_blend = 0.6
        sun.color = (0.6, 0.85, 1.0); sun.shadow_soft_size = 1.5
        so = bpy.data.objects.new("sunray", sun); bpy.context.collection.objects.link(so); so.location = (cx + 1.5, cy + 2.0, cz + size * 0.8)
        L.aim(so, so.location, Vector((cx, cy, cz - 2)))
        # 물결 무늬(빛을 가르는 가림판)
        gm = L.principled("gobo", (0, 0, 0), rough=1.0)
        bpy.ops.mesh.primitive_grid_add(x_subdivisions=60, y_subdivisions=60, size=4, location=(cx + 1.3, cy + 1.7, cz + size * 0.8 - 1.0))
        g = bpy.context.object; g.data.materials.append(gm); g.visible_camera = False
        t = bpy.data.textures.new("caust", "VORONOI"); t.noise_scale = 0.25
        md = g.modifiers.new("d", "DISPLACE"); md.texture = t; md.strength = 0.0
        # 보로노이 구멍: 셀 경계만 남기는 마스크
        mm = gm.node_tree; b = mm.nodes["Principled BSDF"]
        vor = mm.nodes.new("ShaderNodeTexVoronoi"); vor.feature = "DISTANCE_TO_EDGE"; vor.inputs["Scale"].default_value = 9
        mr = mm.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.02; mr.inputs["From Max"].default_value = 0.06
        mm.links.new(vor.outputs["Distance"], mr.inputs["Value"])
        tr = mm.nodes.new("ShaderNodeBsdfTransparent"); mx = mm.nodes.new("ShaderNodeMixShader")
        mm.links.new(mr.outputs[0], mx.inputs[0]); mm.links.new(b.outputs[0], mx.inputs[1]); mm.links.new(tr.outputs[0], mx.inputs[2])
        mm.links.new(mx.outputs[0], mm.nodes["Material Output"].inputs["Surface"])
    sm_ = L.principled("snow", (0.8, 0.9, 1.0), rough=0.6, emit=(0.6, 0.8, 1.0), estr=0.6)
    me = bpy.data.meshes.new("snow"); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0); bm.to_mesh(me); bm.free(); me.materials.append(sm_)
    S = []
    for k in range(snow):
        o = bpy.data.objects.new("sn", me); bpy.context.collection.objects.link(o)
        c = Vector((cx + rnd.uniform(-3, 3), cy + rnd.uniform(-3, 3), cz + rnd.uniform(-4, 4)))
        r = rnd.uniform(0.004, 0.012); o.scale = (r, r * rnd.uniform(0.6, 1.4), r)
        o.location = c; S.append((o, c, rnd.uniform(0, 6)))
    return S


def snow_drift(S, f):
    for o, c, ph in S:
        o.location = c + Vector((0.05 * math.sin(f * 0.015 + ph), 0.05 * math.cos(f * 0.012 + ph), -0.0015 * f))


def jelly_mats(tag=""):
    bell = bpy.data.materials.new("bell" + tag); bell.use_nodes = True; nt = bell.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.75, 0.88, 1.0, 1); b.inputs["Roughness"].default_value = 0.12; b.inputs["IOR"].default_value = 1.34
    b.inputs["Transmission Weight"].default_value = 1.0; b.inputs["Alpha"].default_value = 1.0
    # 가장자리(빗각)일수록 하얗게 빛나는 젤리 느낌
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35
    em = nt.nodes.new("ShaderNodeMath"); em.operation = "MULTIPLY"; em.inputs[1].default_value = 0.9
    nt.links.new(lw.outputs["Facing"], em.inputs[0])
    b.inputs["Emission Color"].default_value = (0.55, 0.8, 1.0, 1)
    nt.links.new(em.outputs[0], b.inputs["Emission Strength"])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 30
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.15; bp.inputs["Distance"].default_value = 0.002
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"])
    gon = L.principled("gonad" + tag, (0.85, 0.45, 0.75), rough=0.4, sss=0.8, sss_radius=(1, 0.5, 0.8), emit=(1.0, 0.4, 0.75), estr=2.5)
    gon.node_tree.nodes["Principled BSDF"].inputs["Subsurface Scale"].default_value = 0.05
    ten = L.principled("tent" + tag, (0.85, 0.92, 1.0), rough=0.3, transm=0.6, emit=(0.6, 0.85, 1.0), estr=0.8)
    arm = L.principled("arm" + tag, (0.9, 0.8, 0.95), rough=0.3, transm=0.7, sss=0.3, emit=(0.8, 0.7, 1.0), estr=0.4)
    return dict(bell=bell, gon=gon, ten=ten, arm=arm)


class Jelly:
    """update(f, c) 로 c(0~1 수축 정도)에 맞춰 종·촉수·장치를 움직임. root 를 옮기면 통째로 이동."""

    def __init__(self, name="jelly", loc=(0, 0, 0), scale=1.0, device=True, hat=False, mats=None, seed=3, ntent=160, led=(0.3, 0.7, 1.0), dev_v=0.2, hat_col=(0.92, 0.9, 0.86)):
        self.dev_v = dev_v
        rnd = random.Random(seed)
        self.rnd = rnd
        self.root = L.empty(name, loc=loc)
        self.root.scale = (scale,) * 3
        M = mats or jelly_mats(name)
        self.M = M
        # 종 메시 (격자, 위 꼭대기 → 가장자리)
        me = bpy.data.meshes.new(name + "_bell"); bm = bmesh.new()
        vs = []
        for i in range(NU + 1):
            row = []
            for j in range(NV):
                row.append(bm.verts.new((0, 0, 0)))
            vs.append(row)
        for i in range(NU):
            for j in range(NV):
                bm.faces.new((vs[i][j], vs[i][(j + 1) % NV], vs[i + 1][(j + 1) % NV], vs[i + 1][j]))
        bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = True
        me.materials.append(M["bell"])
        self.bell = bpy.data.objects.new(name + "_bell", me); bpy.context.collection.objects.link(self.bell); self.bell.parent = self.root
        so = self.bell.modifiers.new("t", "SOLIDIFY"); so.thickness = 0.035; so.offset = -1
        self.bell.modifiers.new("s", "SUBSURF").levels = 1
        self.co = [0.0] * (len(me.vertices) * 3)
        # 생식소 4개 (말굽 모양 = 토러스 일부 대신 납작 토러스)
        self.gon = []
        for k in range(4):
            a = k * math.pi / 2 + math.pi / 4
            bpy.ops.mesh.primitive_torus_add(major_radius=0.12, minor_radius=0.034, major_segments=48, minor_segments=12)
            g = bpy.context.object; g.name = name + "_gon"; g.data.materials.append(M["gon"]); g.parent = self.root
            g.location = (math.cos(a) * 0.15, math.sin(a) * 0.15, 0.17); g.scale = (1.0, 0.7, 0.45); g.rotation_euler = (0, 0, a)
            g.modifiers.new("s", "SUBSURF").levels = 1
            self.gon.append(g)
        # 구완 4개 (주름진 리본)
        self.arms = []
        for k in range(4):
            a = k * math.pi / 2
            pts = [(0, 0, 0)] * 12
            c = L.curve_tube(pts, name=name + "_arm", mat=M["arm"], parent=self.root, radius=0.02)
            c.data.twist_mode = "Z_UP"
            tp = bpy.data.curves.new(name + "_taper", "CURVE"); tsp = tp.splines.new("POLY"); tsp.points.add(3)
            for q, (x_, y_) in enumerate(((0, 1.0), (0.4, 0.9), (0.8, 0.55), (1.0, 0.15))): tsp.points[q].co = (x_, y_, 0, 1)
            to = bpy.data.objects.new(name + "_taper", tp); bpy.context.scene.collection.objects.link(to); to.hide_render = True
            c.data.taper_object = to
            self.arms.append((c, a, rnd.uniform(0, 6)))
        # 촉수 술 (가장자리 둘레)
        self.tents = []
        cu = bpy.data.curves.new(name + "_tent", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.0016; cu.bevel_resolution = 2; cu.resolution_u = 4
        cu.materials.append(M["ten"])
        for k in range(ntent):
            sp = cu.splines.new("POLY"); sp.points.add(9)
            self.tents.append((sp, k * 2 * math.pi / ntent + rnd.uniform(-0.01, 0.01), rnd.uniform(0.1, 0.28), rnd.uniform(0, 6)))
        self.tent_obj = bpy.data.objects.new(name + "_tents", cu); bpy.context.collection.objects.link(self.tent_obj); self.tent_obj.parent = self.root
        self.device = None
        if device:
            dv = L.empty(name + "_dev", parent=self.root)
            pcb = L.principled("pcb" + name, (0.05, 0.45, 0.2), rough=0.3, coat=0.8)
            gold = L.principled("gold" + name, (1.0, 0.75, 0.35), metal=1.0, rough=0.2)
            blk = L.principled("chip" + name, (0.02, 0.02, 0.025), rough=0.3)
            L.cyl(0.065, 0.01, loc=(0, 0, 0), verts=48, bevel=0.002, mat=pcb, parent=dv, name="pcb")
            L.box(0.04, 0.03, 0.008, loc=(0.005, 0.0, 0.009), bevel=0.001, mat=blk, parent=dv, name="chip")
            for k in range(6):
                L.box(0.006, 0.004, 0.003, loc=(-0.035 + k * 0.012, -0.035, 0.006), mat=gold, parent=dv, name="pad")
            L.cyl(0.022, 0.012, loc=(-0.028, 0.02, 0.011), verts=24, mat=L.principled("batt" + name, (0.7, 0.72, 0.75), metal=1.0, rough=0.25), parent=dv, name="batt")
            self.led_m = L.glow("led" + name, led, 0.0)
            L.sphere(0.01, loc=(0.03, 0.025, 0.014), mat=self.led_m, parent=dv, name="led", seg=12)
            self.spark_m = L.glow("spark" + name, (0.5, 0.85, 1.0), 0.0)
            self.wires = []
            for k in range(2):
                w = L.curve_tube([(0, 0, 0)] * 4, radius=0.0022, name="wire", mat=gold, parent=self.root)
                self.wires.append(w)
                tip = L.sphere(0.009, mat=self.spark_m, name="etip", seg=12, parent=self.root)
                self.wires[-1]["tip"] = tip.name
            self.device = dv
        self.hat = None
        if hat:
            hm = L.principled("hat" + name, hat_col, rough=0.45, coat=0.3)
            L.add_bump(hm, "lines", 120, 0.3, 0.0006)  # 3D 프린트 층 무늬
            h = L.lathe([(0.0, 0.46), (0.12, 0.44), (0.22, 0.4), (0.3, 0.34), (0.36, 0.27), (0.33, 0.25), (0.2, 0.29), (0.0, 0.31)], name=name + "_hat", mat=hm, parent=self.root)
            L.box(0.09, 0.06, 0.035, loc=(0.0, 0.0, 0.47), bevel=0.006, mat=hm, parent=self.root, name="hatbay")
            self.hat = h
        self.update(0, 0.0)

    def surf(self, u, v, c):
        """종 표면 위치 (u 0 꼭대기 → 1 가장자리, v 각도, c 수축)."""
        R, H = 0.5, 0.28
        a = u * math.pi / 2 * 0.98
        r = R * math.sin(a) * (1 + 0.025 * math.sin(8 * v) * u ** 3)
        z = H * math.cos(a) - 0.06 * u ** 4
        r *= 1 - 0.3 * c * u ** 1.6
        z += 0.09 * c * u ** 2 - 0.12 * c * u ** 3
        return Vector((r * math.cos(v), r * math.sin(v), z))

    def update(self, f, c, vel=0.0):
        me = self.bell.data
        co = self.co; k = 0
        for i in range(NU + 1):
            u = i / NU
            for j in range(NV):
                p = self.surf(u, j * 2 * math.pi / NV, c)
                co[k] = p.x; co[k + 1] = p.y; co[k + 2] = p.z; k += 3
        me.vertices.foreach_set("co", co); me.update()
        for g in self.gon:
            g.scale = (1.0 - 0.15 * c, 0.7 - 0.1 * c, 0.45 + 0.1 * c)
        for cobj, a, ph in self.arms:
            sp = cobj.data.splines[0]
            for n, bp in enumerate(sp.bezier_points):
                t = n / (len(sp.bezier_points) - 1)
                d = Vector((math.cos(a), math.sin(a), 0))
                side = Vector((-d.y, d.x, 0))
                p = d * (0.04 + 0.12 * t) + Vector((0, 0, 0.1 - 0.85 * t - 0.2 * vel * t * t)) + side * 0.07 * math.sin(f * 0.05 + t * 7 + ph) * t + d * 0.04 * math.sin(f * 0.04 + t * 9 + ph) * t
                bp.co = p; bp.handle_left_type = bp.handle_right_type = "AUTO"
        for sp, v, ln, ph in self.tents:
            base = self.surf(1.0, v, c)
            out = Vector((math.cos(v), math.sin(v), 0))
            for n, pt in enumerate(sp.points):
                t = n / (len(sp.points) - 1)
                drag = 0.25 * vel * t * t
                p = base + out * (0.05 * t - 0.12 * t * t * (0.5 + drag)) + Vector((0, 0, -ln * t * (1 + drag)))
                p += Vector((-out.y, out.x, 0)) * 0.02 * math.sin(f * 0.07 + t * 9 + ph) * t + out * 0.02 * math.sin(f * 0.05 + t * 7 + ph * 2) * t
                pt.co = (p.x, p.y, p.z, 1)
        if self.device:
            v0 = self.dev_v
            p = self.surf(0.72, v0, c); n_ = (self.surf(0.73, v0, c) - self.surf(0.71, v0, c)).normalized()
            out = Vector((math.cos(v0), math.sin(v0), 0))
            nrm = out.cross(Vector((-out.y, out.x, 0))) if False else (p - Vector((0, 0, -0.1))).normalized()
            self.device.location = p + nrm * 0.012
            self.device.rotation_mode = "QUATERNION"; self.device.rotation_quaternion = nrm.to_track_quat("Z", "Y")
            for k, w in enumerate(self.wires):
                vv = v0 + (-0.18 if k == 0 else 0.18)
                e = self.surf(0.93, vv, c)
                sp = w.data.splines[0]
                pts = [self.device.location, (self.device.location * 0.6 + e * 0.4) + nrm * 0.03, (self.device.location * 0.3 + e * 0.7) + nrm * 0.02, e]
                for bp, q in zip(sp.bezier_points, pts):
                    bp.co = q; bp.handle_left_type = bp.handle_right_type = "AUTO"
                bpy.data.objects[w["tip"]].location = e
