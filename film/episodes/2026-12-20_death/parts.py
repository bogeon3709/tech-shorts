"""죽음을 되돌리는 기술 (롱폼, 가로 1920x1080) 공통 부품: 수술실·실험 장비(펌프·저장통·관), 심전도 모니터, 덮인 돼지 몸,
돼지 뇌, 액체질소 탱크. 단위 m."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import bpy
import bmesh
import numpy as np
from mathutils import Vector, Matrix
from film import lib3d as L

RES = (1920, 1080)


def reset(s=None):
    """롱폼은 가로 1920x1080, 쇼츠용(s["portrait"])은 세로 1080x1920 — 같은 장면 코드를 씀."""
    if s and s.get("portrait"):
        L.reset(1080, 1920)
    else:
        L.reset(*RES)


def look(exposure=0.0, bloom=0.5, bounces=8):
    c = bpy.context.scene.cycles
    c.max_bounces = bounces; c.glossy_bounces = 3; c.diffuse_bounces = 2; c.transmission_bounces = 4; c.volume_bounces = 0
    c.volume_step_rate = 4.0; c.volume_preview_step_rate = 4.0
    c.light_sampling_threshold = 0.03
    try:
        bpy.context.scene.view_settings.look = "AgX - Punchy"
    except Exception:
        pass
    bpy.context.scene.view_settings.exposure = exposure
    if bloom:
        L.bloom(threshold=1.0, strength=bloom, size=0.5)


def haze(density=0.01, size=(14, 14, 5), loc=(0, 0, 2.5), color=(1, 1, 1)):
    vm = bpy.data.materials.new("haze"); vm.use_nodes = True; vn = vm.node_tree
    for n_ in list(vn.nodes): vn.nodes.remove(n_)
    vo = vn.nodes.new("ShaderNodeOutputMaterial"); vs = vn.nodes.new("ShaderNodeVolumeScatter")
    vs.inputs["Density"].default_value = density; vs.inputs["Anisotropy"].default_value = 0.5; vs.inputs["Color"].default_value = (*color, 1)
    vn.links.new(vs.outputs[0], vo.inputs["Volume"])
    return L.box(*size, loc=loc, mat=vm, name="haze")


def steel(name="steel", rough=0.22):
    return L.add_bump(L.principled(name, (0.72, 0.74, 0.76), metal=1.0, rough=rough), "noise", 200, 0.05, 0.0002)


def tube_mat(name, col, fluid=True):
    """투명 실리콘 관 + 속 액체 색."""
    m = L.principled(name, col, rough=0.08, transm=0.85 if fluid else 0.95, ior=1.4, coat=0.6)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Subsurface Weight"].default_value = 0.0
    return m


def tube(pts, r=0.008, mat=None, name="tube", parent=None):
    return L.curve_tube(pts, radius=r, mat=mat, name=name, parent=parent)


def pump(loc, mat_body, mat_steel, name="pump", rot=0.0):
    """연동 펌프 (돌아가는 롤러 머리)."""
    g = L.empty(name, loc=loc); g.rotation_euler = (0, 0, rot)
    L.box(0.32, 0.26, 0.2, loc=(0, 0, 0.1), bevel=0.015, mat=mat_body, parent=g, name="pbody")
    head = L.empty(name + "_head", loc=(0, -0.135, 0.12), parent=g); head.rotation_euler = (math.radians(90), 0, 0)
    L.cyl(0.075, 0.03, loc=(0, 0, 0), verts=48, bevel=0.004, mat=mat_steel, parent=head, name="phead")
    rotor = L.empty(name + "_rotor", parent=head, loc=(0, 0, 0.02))
    for k in range(3):
        a = k * 2 * math.pi / 3
        L.cyl(0.014, 0.03, loc=(math.cos(a) * 0.05, math.sin(a) * 0.05, 0), verts=20, mat=mat_steel, parent=rotor, name="roll")
    L.box(0.08, 0.01, 0.035, loc=(0.09, -0.131, 0.17), mat=L.glow(name + "_lcd", (0.3, 1.0, 0.6), 2.0), parent=g, name="lcd")
    return g, rotor


def reservoir(loc, h=0.35, r=0.07, fluid_col=(0.7, 0.05, 0.05), name="res", level=0.7):
    g = L.empty(name, loc=loc)
    glass = L.principled(name + "_glass", (0.95, 0.97, 1.0), rough=0.03, transm=1.0, ior=1.45)
    L.lathe([(r, 0.0), (r, h), (r - 0.003, h), (r - 0.003, 0.004), (0.0, 0.004)], name=name + "_g", mat=glass, steps=48, parent=g)
    fm = L.principled(name + "_fl", fluid_col, rough=0.05, transm=0.6, ior=1.34, sss=0.4, sss_radius=(1, 0.2, 0.1))
    fl = L.cyl(r - 0.006, h * level, loc=(0, 0, 0.006 + h * level / 2), verts=48, mat=fm, parent=g, name=name + "_fluid")
    cap = steel(name + "_cap")
    L.cyl(r + 0.006, 0.02, loc=(0, 0, h + 0.01), verts=48, mat=cap, parent=g, name="cap")
    return g


class ECG:
    """모니터 화면 위 심전도 곡선 (평평 → 뛰기). set(f, beat) 로 갱신."""

    def __init__(self, center, w=0.42, h=0.12, rot=(0, 0, 0), color=(0.2, 1.0, 0.45), n=120, name="ecg", parent=None):
        self.n = n; self.w = w; self.h = h
        self.mat = L.glow(name, color, 6.0)
        if True:
            cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.0022
            sp = cu.splines.new("POLY"); sp.points.add(n - 1); cu.materials.append(self.mat)
            self.obj = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(self.obj)
            if parent: self.obj.parent = parent
        self.obj.location = center; self.obj.rotation_euler = rot

    @staticmethod
    def wave(ph):
        """한 박동 모양 (ph 0~1)."""
        p = 0.06 * math.exp(-((ph - 0.12) / 0.03) ** 2)
        q = -0.12 * math.exp(-((ph - 0.27) / 0.008) ** 2)
        r = 1.0 * math.exp(-((ph - 0.3) / 0.01) ** 2)
        s = -0.25 * math.exp(-((ph - 0.33) / 0.01) ** 2)
        t = 0.18 * math.exp(-((ph - 0.55) / 0.05) ** 2)
        return p + q + r + s + t

    def set(self, f, beat, rate=1 / 30.0, noise=0.0):
        sp = self.obj.data.splines[0]
        for i, pt in enumerate(sp.points):
            x = i / (self.n - 1)
            ph = (f * rate - x * 2.2) % 1.0
            y = beat * self.wave(ph) + noise * math.sin(i * 1.7 + f * 0.9) * 0.03
            pt.co = ((x - 0.5) * self.w, 0.0, y * self.h, 1)


def monitor(loc, rot_z, name="mon", size=(0.6, 0.4)):
    g = L.empty(name, loc=loc); g.rotation_euler = (0, 0, rot_z)
    dark = L.principled(name + "_case", (0.08, 0.085, 0.09), rough=0.35)
    L.box(size[0] + 0.05, 0.05, size[1] + 0.05, loc=(0, 0.02, 0), bevel=0.01, mat=dark, parent=g, name="mcase")
    scr = L.principled(name + "_scr", (0.0, 0.0, 0.0), rough=0.05, coat=1.0)
    L.box(size[0], 0.01, size[1], loc=(0, -0.006, 0), mat=scr, parent=g, name="mscr")
    # 화면 격자
    gm = L.glow(name + "_grid", (0.05, 0.25, 0.15), 0.6)
    for k in range(7):
        L.box(size[0] * 0.95, 0.001, 0.0012, loc=(0, -0.012, -size[1] * 0.45 + k * size[1] * 0.15), mat=gm, parent=g, name="gl")
    return g


# ---------------------------------------------------------------- 덮인 돼지 (수술포 아래 몸 실루엣)
PIG = [  # (중심 x, y, 높이 보정, 반지름 rx, ry, 높이 h) — 옆으로 누운 돼지 대략 (머리 +x)
    (0.0, 0.0, 0.0, 0.5, 0.24, 0.36),      # 몸통
    (0.38, 0.0, 0.0, 0.22, 0.21, 0.33),    # 어깨
    (-0.4, 0.0, 0.0, 0.24, 0.22, 0.34),    # 엉덩이
    (0.66, 0.0, 0.0, 0.15, 0.14, 0.24),    # 머리
    (0.84, 0.0, -0.02, 0.09, 0.07, 0.13),  # 주둥이
    (0.6, 0.09, 0.0, 0.09, 0.07, 0.27),    # 귀
]


def pig_height(X, Y, head_off=(0.0, 0.0, 0.0)):
    """바닥(z=0) 위 몸 윗면 높이 (numpy 격자)."""
    Z = np.zeros_like(X)
    for k, (cx, cy, cz, rx, ry, rz) in enumerate(PIG):
        if k >= 3:
            cx += head_off[0]; cy += head_off[1]; cz += head_off[2]
        d = 1 - ((X - cx) / rx) ** 2 - ((Y - cy) / ry) ** 2
        h = np.where(d > 0, (rz + cz) * np.sqrt(np.clip(d, 0, 1)) ** 0.8, 0)
        Z = np.maximum(Z, h)
    return Z


class Drape:
    """돼지 몸을 덮은 수술포: 매 프레임 머리 움직임에 따라 높이 다시 계산 (부드럽게)."""

    def __init__(self, mat, size=(2.4, 1.5), n=(160, 110), table_z=0.0, name="drape"):
        self.nx, self.ny = n; self.sx, self.sy = size; self.tz = table_z
        xs = np.linspace(-size[0] / 2, size[0] / 2, n[0]); ys = np.linspace(-size[1] / 2, size[1] / 2, n[1])
        self.X, self.Y = np.meshgrid(xs, ys)
        me = bpy.data.meshes.new(name); bm = bmesh.new()
        vs = [bm.verts.new((x, y, 0)) for y in ys for x in xs]
        for j in range(n[1] - 1):
            for i in range(n[0] - 1):
                a = j * n[0] + i
                bm.faces.new((vs[a], vs[a + 1], vs[a + n[0] + 1], vs[a + n[0]]))
        bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = True
        me.materials.append(mat)
        self.obj = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(self.obj)
        so = self.obj.modifiers.new("t", "SOLIDIFY"); so.thickness = 0.004
        self.obj.modifiers.new("s", "SUBSURF").levels = 1
        rnd = np.random.default_rng(3)
        self.wr = 0.006 * np.sin(self.X * 23 + rnd.uniform(0, 6)) * np.sin(self.Y * 17) + 0.008 * np.sin(self.X * 41 + self.Y * 9)
        self.update((0, 0, 0))

    def update(self, head_off):
        H = pig_height(self.X, self.Y, head_off)
        # 부드럽게 (천이 몸을 감싸며 흘러내림): 몇 번 흐림
        Hs = H.copy()
        for _ in range(14):
            Hp = np.pad(Hs, 1, mode="edge")
            Hs = np.maximum(H, (Hp[:-2, 1:-1] + Hp[2:, 1:-1] + Hp[1:-1, :-2] + Hp[1:-1, 2:]) / 4 * 0.985)
        # 테이블 가장자리 밖은 아래로 늘어짐
        ex = np.clip(np.abs(self.X) - 1.06, 0, None); ey = np.clip(np.abs(self.Y) - 0.32, 0, None)
        Z = self.tz + 0.006 + Hs + self.wr * (0.3 + Hs * 1.5) - 3.0 * (ex + ey) - 6 * (ex + ey) ** 2
        co = np.stack([self.X, self.Y, Z], axis=-1).reshape(-1)
        self.obj.data.vertices.foreach_set("co", co.astype(np.float32)); self.obj.data.update()


# ---------------------------------------------------------------- 돼지 뇌 (주름진 반구 두 개 + 소뇌 + 뇌간)
def brain(name="brain", loc=(0, 0, 0), scale=1.0, mat=None):
    """길이 약 0.12m (돼지 뇌). 주름 = 변위 텍스처."""
    g = L.empty(name, loc=loc); g.scale = (scale,) * 3
    for sx in (-1, 1):
        h = L.sphere(1.0, loc=(0.0, sx * 0.027, 0.0), scale=(0.06, 0.03, 0.032), mat=mat, parent=g, name=name + "_hemi", seg=96)
        tx = bpy.data.textures.new(name + "_gyri", "MARBLE"); tx.noise_scale = 0.16; tx.turbulence = 8; tx.marble_type = "SHARP"; tx.noise_depth = 3
        h.modifiers.new("s", "SUBSURF").levels = 3
        d = h.modifiers.new("d", "DISPLACE"); d.texture = tx; d.strength = 0.09; d.texture_coords = "LOCAL"; d.mid_level = 0.7
    cb = L.sphere(1.0, loc=(-0.058, 0.0, -0.012), scale=(0.022, 0.04, 0.02), mat=mat, parent=g, name=name + "_cereb", seg=64)
    tx2 = bpy.data.textures.new(name + "_folia", "STUCCI"); tx2.noise_scale = 0.15
    cb.modifiers.new("s", "SUBSURF").levels = 2
    d2 = cb.modifiers.new("d", "DISPLACE"); d2.texture = tx2; d2.strength = 0.05; d2.texture_coords = "LOCAL"
    L.cyl(0.011, 0.05, loc=(-0.045, 0.0, -0.035), rot=(0, math.radians(35), 0), verts=32, mat=mat, parent=g, name=name + "_stem")
    return g


def brain_mat(name="brainm"):
    """창백한 회색빛 뇌 → 'live'(값 노드 0~1) 따라 분홍빛 + 표면 혈관이 붉게 차오름."""
    m = L.principled(name, (0.62, 0.55, 0.55), rough=0.35, coat=0.5, coat_rough=0.15, sss=0.6, sss_radius=(1.0, 0.3, 0.25))
    nt = m.node_tree; N = nt.nodes; Lk = nt.links.new; b = N["Principled BSDF"]
    b.inputs["Subsurface Scale"].default_value = 0.004
    tc = N.new("ShaderNodeTexCoord")
    vn = N.new("ShaderNodeTexNoise"); vn.inputs["Scale"].default_value = 3; vn.inputs["Detail"].default_value = 3
    Lk(tc.outputs["Object"], vn.inputs["Vector"])
    vw = N.new("ShaderNodeTexWave"); vw.inputs["Scale"].default_value = 4; vw.inputs["Distortion"].default_value = 14; vw.inputs["Detail"].default_value = 4
    Lk(vn.outputs["Color"], vw.inputs["Vector"])
    vr = N.new("ShaderNodeValToRGB"); vr.color_ramp.elements[0].position = 0.0; vr.color_ramp.elements[1].position = 0.07
    Lk(vw.outputs["Fac"], vr.inputs["Fac"])
    inv = N.new("ShaderNodeInvert"); Lk(vr.outputs["Color"], inv.inputs["Color"])
    live = N.new("ShaderNodeValue"); live.name = "live"; live.outputs[0].default_value = 0.0
    # 혈관 마스크 × live
    vm = N.new("ShaderNodeMath"); vm.operation = "MULTIPLY"; Lk(inv.outputs["Color"], vm.inputs[0]); Lk(live.outputs[0], vm.inputs[1])
    base = N.new("ShaderNodeMix"); base.data_type = "RGBA"
    base.inputs[6].default_value = (0.6, 0.55, 0.56, 1); base.inputs[7].default_value = (0.85, 0.5, 0.5, 1)
    Lk(live.outputs[0], base.inputs[0])
    ves = N.new("ShaderNodeMix"); ves.data_type = "RGBA"
    Lk(vm.outputs[0], ves.inputs[0]); Lk(base.outputs[2], ves.inputs[6]); ves.inputs[7].default_value = (0.5, 0.02, 0.03, 1)
    Lk(ves.outputs[2], b.inputs["Base Color"])
    em = N.new("ShaderNodeMath"); em.operation = "MULTIPLY"; em.inputs[1].default_value = 0.8; Lk(vm.outputs[0], em.inputs[0])
    b.inputs["Emission Color"].default_value = (1.0, 0.08, 0.05, 1); Lk(em.outputs[0], b.inputs["Emission Strength"])
    # 뇌 주름(고랑): 비튼 좌표의 보로노이 경계선
    wn = N.new("ShaderNodeTexNoise"); wn.inputs["Scale"].default_value = 6; wn.inputs["Detail"].default_value = 2
    Lk(tc.outputs["Object"], wn.inputs["Vector"])
    mixv = N.new("ShaderNodeVectorMath"); mixv.operation = "MULTIPLY_ADD"; mixv.inputs[1].default_value = (0.012, 0.012, 0.012)
    Lk(wn.outputs["Color"], mixv.inputs[0]); Lk(tc.outputs["Object"], mixv.inputs[2])
    vo = N.new("ShaderNodeTexVoronoi"); vo.feature = "DISTANCE_TO_EDGE"; vo.inputs["Scale"].default_value = 24
    Lk(mixv.outputs[0], vo.inputs["Vector"])
    sul = N.new("ShaderNodeMapRange"); sul.inputs["From Min"].default_value = 0.0; sul.inputs["From Max"].default_value = 0.12
    Lk(vo.outputs["Distance"], sul.inputs["Value"])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.9; bp.inputs["Distance"].default_value = 0.0025
    Lk(sul.outputs[0], bp.inputs["Height"]); Lk(bp.outputs[0], b.inputs["Normal"])
    # 고랑은 어둡게
    dk = N.new("ShaderNodeMix"); dk.data_type = "RGBA"; Lk(sul.outputs[0], dk.inputs[0]); dk.inputs[6].default_value = (0.25, 0.1, 0.1, 1)
    Lk(ves.outputs[2], dk.inputs[7]); Lk(dk.outputs[2], b.inputs["Base Color"])
    return m
