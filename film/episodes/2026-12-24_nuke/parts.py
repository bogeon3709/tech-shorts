"""미친 핵 계획들 (롱폼 가로 1920x1080 / 쇼츠 세로) 공통 부품: 지구·달·별·섬광·버섯/먼지 기둥·오로라 커튼·높이맵 지형.
단위: 장면마다 다름(우주 장면은 1 = 100km 정도)."""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
import bpy
import bmesh
import numpy as np
from mathutils import Vector
from film import lib3d as L

RES = (1920, 1080)


def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def reset(s=None):
    if s and s.get("portrait"):
        L.reset(1080, 1920)
    else:
        L.reset(*RES)


def look(exposure=0.0, bloom=0.6, bounces=6, punchy=True):
    c = bpy.context.scene.cycles
    c.max_bounces = bounces; c.glossy_bounces = 2; c.diffuse_bounces = 2; c.transmission_bounces = 4; c.volume_bounces = 0
    c.transparent_max_bounces = 40
    c.volume_step_rate = 4.0; c.volume_preview_step_rate = 4.0
    c.light_sampling_threshold = 0.03
    if punchy:
        try:
            bpy.context.scene.view_settings.look = "AgX - Punchy"
        except Exception:
            pass
    bpy.context.scene.view_settings.exposure = exposure
    if bloom:
        L.bloom(threshold=1.0, strength=bloom, size=0.6)


def portrait_lens(cam, s, mul=0.62):
    if s.get("portrait"):
        cam.data.lens *= s.get("lens_mul", mul)


# ---------------------------------------------------------------- 노드 도우미
class NT:
    def __init__(self, name, kind="mat"):
        if kind == "mat":
            self.m = bpy.data.materials.new(name); self.m.use_nodes = True; self.t = self.m.node_tree
        else:
            self.m = bpy.data.worlds.new(name); bpy.context.scene.world = self.m; self.m.use_nodes = True; self.t = self.m.node_tree
        for n in list(self.t.nodes):
            self.t.nodes.remove(n)
        self.out = self.t.nodes.new("ShaderNodeOutputMaterial" if kind == "mat" else "ShaderNodeOutputWorld")

    def n(self, typ, name=None, **inp):
        node = self.t.nodes.new(typ)
        if name:
            node.name = name
        for k, v in inp.items():
            if k.startswith("_"):
                setattr(node, k[1:], v)
            else:
                node.inputs[k.replace("__", " ")].default_value = v
        return node

    def l(self, a, b):
        self.t.links.new(a, b)

    def math(self, op, a, b=None, clamp=False):
        m = self.t.nodes.new("ShaderNodeMath"); m.operation = op; m.use_clamp = clamp
        for i, x in enumerate((a, b)):
            if x is None:
                continue
            if isinstance(x, (int, float)):
                m.inputs[i].default_value = x
            else:
                self.l(x, m.inputs[i])
        return m.outputs[0]

    def mr(self, x, a, b, c=0.0, d=1.0, interp="LINEAR"):
        m = self.t.nodes.new("ShaderNodeMapRange"); m.interpolation_type = interp
        m.inputs["From Min"].default_value = a; m.inputs["From Max"].default_value = b
        m.inputs["To Min"].default_value = c; m.inputs["To Max"].default_value = d
        self.l(x, m.inputs["Value"]); return m.outputs[0]


def emit_alpha(name, color, strength, alpha_socket_fn=None):
    """빛나는 반투명 막: 투명 + 발광. alpha_socket_fn(nt) → 0..1 소켓."""
    nt = NT(name)
    tr = nt.n("ShaderNodeBsdfTransparent")
    em = nt.n("ShaderNodeEmission", "em", Color=(*color, 1), Strength=strength)
    ad = nt.n("ShaderNodeAddShader")
    nt.l(tr.outputs[0], ad.inputs[0]); nt.l(em.outputs[0], ad.inputs[1])
    if alpha_socket_fn:
        a = alpha_socket_fn(nt)
        mx = nt.n("ShaderNodeMixShader")
        nt.l(a, mx.inputs[0]); nt.l(tr.outputs[0], mx.inputs[1]); nt.l(ad.outputs[0], mx.inputs[2])
        nt.l(mx.outputs[0], nt.out.inputs[0])
    else:
        nt.l(ad.outputs[0], nt.out.inputs[0])
    return nt


# ---------------------------------------------------------------- 하늘
def space_world(bg=(0.0, 0.0, 0.0), stars=True, star_strength=1.0, density=0.9985):
    """우주 배경: 까만 하늘 + 촘촘한 별(보로노이 점). 물체 조명은 태양 램프로."""
    sc = bpy.context.scene
    w = bpy.data.worlds.new("space"); sc.world = w; w.use_nodes = True; t = w.node_tree
    for n in list(t.nodes): t.nodes.remove(n)
    out = t.nodes.new("ShaderNodeOutputWorld")
    bgn = t.nodes.new("ShaderNodeBackground"); bgn.name = "bg"
    if stars:
        tc = t.nodes.new("ShaderNodeTexCoord")
        vo = t.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 260
        vo.feature = "F1"
        t.links.new(tc.outputs["Generated"], vo.inputs["Vector"])
        mr = t.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.0; mr.inputs["From Max"].default_value = 0.035
        mr.inputs["To Min"].default_value = 1.0; mr.inputs["To Max"].default_value = 0.0
        t.links.new(vo.outputs["Distance"], mr.inputs["Value"])
        # 별마다 밝기 다르게 + 일부만
        sel = t.nodes.new("ShaderNodeMath"); sel.operation = "GREATER_THAN"; sel.inputs[1].default_value = 0.55
        t.links.new(vo.outputs["Color"], sel.inputs[0])
        p = t.nodes.new("ShaderNodeMath"); p.operation = "POWER"; p.inputs[1].default_value = 3.0
        t.links.new(mr.outputs[0], p.inputs[0])
        m1 = t.nodes.new("ShaderNodeMath"); m1.operation = "MULTIPLY"; t.links.new(p.outputs[0], m1.inputs[0]); t.links.new(sel.outputs[0], m1.inputs[1])
        m2 = t.nodes.new("ShaderNodeMath"); m2.operation = "MULTIPLY"; m2.inputs[1].default_value = 6.0 * star_strength; t.links.new(m1.outputs[0], m2.inputs[0])
        cr = t.nodes.new("ShaderNodeCombineColor")
        for i in range(3): t.links.new(m2.outputs[0], cr.inputs[i])
        ad = t.nodes.new("ShaderNodeMix"); ad.data_type = "RGBA"; ad.blend_type = "ADD"; ad.inputs[0].default_value = 1.0
        ad.inputs[6].default_value = (*bg, 1); t.links.new(cr.outputs[0], ad.inputs[7])
        lp = t.nodes.new("ShaderNodeLightPath")
        mx = t.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
        t.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0]); mx.inputs[6].default_value = (0, 0, 0, 1); t.links.new(ad.outputs[2], mx.inputs[7])
        t.links.new(mx.outputs[2], bgn.inputs[0])
    else:
        bgn.inputs[0].default_value = (*bg, 1)
    t.links.new(bgn.outputs[0], out.inputs[0])
    return w


def sun(direction=(-1, 0.3, -0.2), energy=4.0, color=(1, 0.97, 0.92), angle=0.5):
    d = bpy.data.lights.new("sun", "SUN"); d.energy = energy; d.color = color; d.angle = math.radians(angle)
    o = bpy.data.objects.new("sun", d); bpy.context.collection.objects.link(o)
    o.rotation_euler = Vector(direction).to_track_quat("-Z", "Y").to_euler()
    return o


def point(name, loc, energy, color=(1, 1, 1), r=0.1):
    d = bpy.data.lights.new(name, "POINT"); d.energy = energy; d.color = color; d.shadow_soft_size = r
    o = bpy.data.objects.new(name, d); bpy.context.collection.objects.link(o); o.location = loc
    return o


# ---------------------------------------------------------------- 지구
def latlon(lat, lon, r=1.0):
    """지리 위도·경도(도) → 지구 객체 좌표. +X = 날짜변경선(경도 180, 태평양 가운데)."""
    la = math.radians(lat); lo = math.radians(lon - 180.0)
    return Vector((math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la))) * r


def equirect(nt):
    """객체 좌표 → (u,v) 등장방형. 텍스처는 경도 180 이 가운데가 되게 돌려 놓았음."""
    tc = nt.n("ShaderNodeTexCoord")
    sep = nt.n("ShaderNodeSeparateXYZ"); nt.l(tc.outputs["Object"], sep.inputs[0])
    ln = nt.n("ShaderNodeVectorMath", _operation="LENGTH"); nt.l(tc.outputs["Object"], ln.inputs[0])
    u = nt.math("ADD", nt.math("DIVIDE", nt.math("ARCTAN2", sep.outputs["Y"], sep.outputs["X"]), 2 * math.pi), 0.5)
    v = nt.math("ADD", nt.math("DIVIDE", nt.math("ARCSINE", nt.math("DIVIDE", sep.outputs["Z"], ln.outputs["Value"])), math.pi), 0.5)
    c = nt.n("ShaderNodeCombineXYZ"); nt.l(u, c.inputs["X"]); nt.l(v, c.inputs["Y"])
    return c.outputs[0]


def earth(R=6.371, loc=(0, 0, 0), sun_dir=(-1, 0, 0), rot=(0, 0, 0), lights=1.0, atmo=1.0):
    """반지름 R. 낮쪽 = 텍스처, 밤쪽 = 도시 불빛, 구름 층, 가장자리 대기 빛(파랑)."""
    g = L.empty("earth", loc=loc); g.rotation_euler = rot
    bpy.ops.mesh.primitive_uv_sphere_add(segments=192, ring_count=96, radius=R)
    e = bpy.context.object; e.name = "earth_s"; e.parent = g
    bpy.ops.object.shade_smooth()
    nt = NT("earth")
    uv = equirect(nt)
    img = nt.n("ShaderNodeTexImage"); img.image = bpy.data.images.load(str(HERE / "earth.jpg"))
    nt.l(uv, img.inputs[0])
    li = nt.n("ShaderNodeTexImage"); li.image = bpy.data.images.load(str(HERE / "lights.png")); li.image.colorspace_settings.name = "Non-Color"
    nt.l(uv, li.inputs[0])
    land_mask = nt.n("ShaderNodeSeparateColor"); nt.l(img.outputs[0], land_mask.inputs[0])
    b = nt.n("ShaderNodeBsdfPrincipled"); b.inputs["Roughness"].default_value = 0.6
    nt.l(img.outputs[0], b.inputs["Base Color"])
    # 바다 반짝임: 파랑 > 초록 이면 매끈
    oc = nt.math("GREATER_THAN", land_mask.outputs[2], land_mask.outputs[1])
    nt.l(nt.mr(oc, 0, 1, 0.75, 0.25), b.inputs["Roughness"])
    # 밤쪽 판정: 노멀·태양
    geo = nt.n("ShaderNodeNewGeometry")
    dp = nt.n("ShaderNodeVectorMath", _operation="DOT_PRODUCT"); nt.l(geo.outputs["Normal"], dp.inputs[0])
    dp.inputs[1].default_value = tuple(-Vector(sun_dir).normalized())
    night = nt.mr(dp.outputs["Value"], 0.05, -0.15)
    lv = nt.math("MULTIPLY", li.outputs[0], night)
    nt.l(lv, b.inputs["Emission Strength"])
    b.inputs["Emission Color"].default_value = (1.0, 0.62, 0.25, 1)
    b.inputs["Emission Strength"].default_value = 0
    sc_ = nt.math("MULTIPLY", lv, 3.0 * lights); nt.l(sc_, b.inputs["Emission Strength"])
    nt.l(b.outputs[0], nt.out.inputs[0])
    e.data.materials.append(nt.m)
    # 구름
    bpy.ops.mesh.primitive_uv_sphere_add(segments=192, ring_count=96, radius=R * 1.006)
    c = bpy.context.object; c.name = "clouds"; c.parent = g; bpy.ops.object.shade_smooth()
    cn = NT("clouds")
    ci = cn.n("ShaderNodeTexImage"); ci.image = bpy.data.images.load(str(HERE / "clouds.png")); ci.image.colorspace_settings.name = "Non-Color"
    cn.l(equirect(cn), ci.inputs[0])
    cb = cn.n("ShaderNodeBsdfPrincipled"); cb.inputs["Base Color"].default_value = (0.95, 0.96, 1.0, 1); cb.inputs["Roughness"].default_value = 0.9
    tr = cn.n("ShaderNodeBsdfTransparent"); mx = cn.n("ShaderNodeMixShader")
    cn.l(ci.outputs[0], mx.inputs[0]); cn.l(tr.outputs[0], mx.inputs[1]); cn.l(cb.outputs[0], mx.inputs[2]); cn.l(mx.outputs[0], cn.out.inputs[0])
    c.data.materials.append(cn.m)
    try:
        c.visible_shadow = False
    except Exception:
        pass
    # 대기 (가장자리 파란 빛, 낮쪽만)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=128, ring_count=64, radius=R * 1.009)
    a = bpy.context.object; a.name = "atmo"; a.parent = g; bpy.ops.object.shade_smooth()
    an = NT("atmo")
    lw = an.n("ShaderNodeLayerWeight", Blend=0.35)
    ag = an.n("ShaderNodeNewGeometry")
    adp = an.n("ShaderNodeVectorMath", _operation="DOT_PRODUCT"); an.l(ag.outputs["Normal"], adp.inputs[0]); adp.inputs[1].default_value = tuple(-Vector(sun_dir).normalized())
    day = an.mr(adp.outputs["Value"], -0.25, 0.3)
    fr = an.math("POWER", lw.outputs["Facing"], 5.0)
    # 가장자리 끝(실루엣 밖)은 투명
    inner = an.mr(lw.outputs["Facing"], 0.999, 0.97)
    k = an.math("MULTIPLY", an.math("MULTIPLY", fr, day), inner)
    em = an.n("ShaderNodeEmission", Color=(0.25, 0.55, 1.0, 1)); an.l(an.math("MULTIPLY", k, 1.5 * atmo), em.inputs["Strength"])
    tr2 = an.n("ShaderNodeBsdfTransparent"); ad = an.n("ShaderNodeAddShader")
    an.l(tr2.outputs[0], ad.inputs[0]); an.l(em.outputs[0], ad.inputs[1]); an.l(ad.outputs[0], an.out.inputs[0])
    a.data.materials.append(an.m)
    a.visible_shadow = False; c.visible_shadow = False
    return g, e


# ---------------------------------------------------------------- 달
def moon_mat(name="moon", scale=1.0):
    nt = NT(name)
    tc = nt.n("ShaderNodeTexCoord")
    # 바다(어두운 평원)
    nz = nt.n("ShaderNodeTexNoise", Scale=1.3 / scale, Detail=4.0, Roughness=0.55); nt.l(tc.outputs["Object"], nz.inputs["Vector"])
    mare = nt.mr(nz.outputs["Fac"], 0.47, 0.56, 0.0, 1.0)
    c1 = nt.n("ShaderNodeMix", _data_type="RGBA"); nt.l(mare, c1.inputs[0])
    c1.inputs[6].default_value = (0.16, 0.155, 0.15, 1); c1.inputs[7].default_value = (0.46, 0.45, 0.43, 1)
    fine = nt.n("ShaderNodeTexNoise", Scale=40 / scale, Detail=8.0); nt.l(tc.outputs["Object"], fine.inputs["Vector"])
    cc = nt.n("ShaderNodeMix", _data_type="RGBA", _blend_type="MULTIPLY"); cc.inputs[0].default_value = 0.35
    nt.l(c1.outputs[2], cc.inputs[6]); nt.l(fine.outputs["Color"], cc.inputs[7])
    b = nt.n("ShaderNodeBsdfDiffuse"); b.inputs["Roughness"].default_value = 1.0
    nt.l(cc.outputs[2], b.inputs["Color"])
    # 구덩이 범프: 보로노이 3겹
    hsum = None
    for sc_, w in ((6.0, 1.0), (18.0, 0.45), (55.0, 0.2)):
        vo = nt.n("ShaderNodeTexVoronoi", Scale=sc_ / scale, Randomness=1.0); nt.l(tc.outputs["Object"], vo.inputs["Vector"])
        d = vo.outputs["Distance"]
        bowl = nt.mr(d, 0.0, 0.32, -1.0, 0.0, "SMOOTHSTEP")
        rim = nt.mr(d, 0.28, 0.42, 1.0, 0.0, "SMOOTHSTEP")
        rim2 = nt.mr(d, 0.22, 0.32, 0.0, 1.0, "SMOOTHSTEP")
        h = nt.math("ADD", bowl, nt.math("MULTIPLY", nt.math("MULTIPLY", rim, rim2), 0.6))
        sepc = nt.n("ShaderNodeSeparateColor"); nt.l(vo.outputs["Color"], sepc.inputs[0])
        h = nt.math("MULTIPLY", nt.math("MULTIPLY", h, w), nt.math("GREATER_THAN", sepc.outputs[0], 0.62))
        hsum = h if hsum is None else nt.math("ADD", hsum, h)
    bp = nt.n("ShaderNodeBump", Strength=0.9, Distance=0.02 * scale); nt.l(hsum, bp.inputs["Height"])
    nt.l(bp.outputs[0], b.inputs["Normal"])
    nt.l(b.outputs[0], nt.out.inputs[0])
    return nt.m


# ---------------------------------------------------------------- 지형 (높이맵)
def heightfield(H, size, loc=(0, 0, 0), mat=None, name="terrain"):
    """H: (n,n) numpy 높이. size: 한 변 길이. 메시 반환 + 정점 접근."""
    n = H.shape[0]
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=n - 1, y_subdivisions=n - 1, size=size, location=loc)
    o = bpy.context.object; o.name = name
    vs = o.data.vertices
    co = np.zeros(len(vs) * 3, dtype=np.float32); vs.foreach_get("co", co); co = co.reshape(-1, 3)
    ix = np.round((co[:, 0] / size + 0.5) * (n - 1)).astype(int).clip(0, n - 1)
    iy = np.round((co[:, 1] / size + 0.5) * (n - 1)).astype(int).clip(0, n - 1)
    co[:, 2] = H[iy, ix]
    vs.foreach_set("co", co.ravel()); o.data.update()
    bpy.ops.object.shade_smooth()
    if mat:
        o.data.materials.append(mat)
    o["_ix"] = 0
    return o, (ix, iy, co)


def set_heights(o, idx, H):
    ix, iy, co = idx
    co = co.copy(); co[:, 2] = H[iy, ix]
    o.data.vertices.foreach_set("co", co.ravel()); o.data.update()


def fbm(n, octaves=6, seed=1, base=4):
    rng = np.random.default_rng(seed)
    out = np.zeros((n, n), np.float32); amp = 1.0; tot = 0
    for o in range(octaves):
        k = base * 2 ** o
        g = rng.random((k + 3, k + 3)).astype(np.float32)
        # 쌍삼차 대신 부드러운 쌍선형 + 2번 평균
        xs = np.linspace(1, k + 1, n)
        x0 = np.floor(xs).astype(int); fx = xs - x0; fx = fx * fx * (3 - 2 * fx)
        a = g[x0][:, x0] * (1 - fx)[None, :] + g[x0][:, x0 + 1] * fx[None, :]
        b = g[x0 + 1][:, x0] * (1 - fx)[None, :] + g[x0 + 1][:, x0 + 1] * fx[None, :]
        out += amp * (a * (1 - fx)[:, None] + b * fx[:, None]); tot += amp; amp *= 0.5
    return out / tot - 0.5


def crater_profile(r, R, depth, rim):
    """r: 중심 거리, R: 반지름 → 높이 (구덩이 + 테두리 + 바깥 흙더미)."""
    x = r / R
    inside = -depth * (1 - x ** 2) + rim * x ** 4
    outside = rim * np.exp(-((x - 1) / 0.35) ** 2 * 1.0) * (x >= 1) + 0
    return np.where(x < 1, inside, rim * np.exp(-((x - 1) * 2.2) ** 2) + rim * 0.25 * np.exp(-(x - 1) * 1.2))


# ---------------------------------------------------------------- 폭발
def fireball_mat(name="fire", strength=40.0):
    """흰 중심 → 노랑 → 주황 가장자리, 표면 꿈틀거림(노이즈 W 로 움직임). 'nz' 노드 W, 'em' 세기 조절."""
    nt = NT(name)
    tc = nt.n("ShaderNodeTexCoord")
    nz = nt.n("ShaderNodeTexNoise", "nz", Scale=3.0, Detail=6.0, Roughness=0.6, _noise_dimensions="4D"); nt.l(tc.outputs["Object"], nz.inputs["Vector"])
    lw = nt.n("ShaderNodeLayerWeight", Blend=0.5)
    k = nt.math("ADD", nt.math("MULTIPLY", lw.outputs["Facing"], 0.7), nt.math("MULTIPLY", nz.outputs["Fac"], 0.6))
    ramp = nt.n("ShaderNodeValToRGB"); nt.l(k, ramp.inputs[0])
    el = ramp.color_ramp.elements
    el[0].position = 0.25; el[0].color = (1.0, 1.0, 0.95, 1)
    el[1].position = 0.95; el[1].color = (0.9, 0.18, 0.02, 1)
    e2 = el.new(0.55); e2.color = (1.0, 0.75, 0.25, 1)
    em = nt.n("ShaderNodeEmission", "em", Strength=strength); nt.l(ramp.outputs[0], em.inputs["Color"])
    nt.l(em.outputs[0], nt.out.inputs[0])
    return nt


def smoke_volume(name="smoke", color=(0.42, 0.36, 0.3), density=4.0, scale=2.5, glow=None, aniso=0.3):
    """물체 내부 꿈틀 연기(구름 경계는 노이즈로). 'mp' Mapping 위치로 흐름, 'dens' 곱 노드로 전체 농도.
    glow=(r,g,b) 면 아래쪽이 불빛으로 빛남 ('gl' 세기)."""
    nt = NT(name)
    tc = nt.n("ShaderNodeTexCoord")
    mp = nt.n("ShaderNodeMapping", "mp"); nt.l(tc.outputs["Object"], mp.inputs[0])
    nz = nt.n("ShaderNodeTexNoise", "nz", Scale=scale, Detail=4.0, Roughness=0.62); nt.l(mp.outputs[0], nz.inputs["Vector"])
    # 구 모양 경계: 객체 좌표 길이
    ln = nt.n("ShaderNodeVectorMath", _operation="LENGTH"); nt.l(tc.outputs["Object"], ln.inputs[0])
    edge = nt.math("SUBTRACT", nt.math("ADD", nt.math("MULTIPLY", nz.outputs["Fac"], 1.1), 0.12), ln.outputs["Value"])
    d = nt.mr(edge, 0.0, 0.18, 0.0, 1.0, "SMOOTHSTEP")
    dens = nt.n("ShaderNodeMath", "dens", _operation="MULTIPLY"); dens.inputs[1].default_value = density
    nt.l(d, dens.inputs[0])
    pv = nt.n("ShaderNodeVolumePrincipled", Color=(*color, 1)); pv.inputs["Anisotropy"].default_value = aniso
    pv.inputs["Absorption Color"].default_value = (*[c * 0.85 for c in color], 1)
    try:
        nt.m.cycles.volume_step_rate = 6.0
    except Exception:
        pass
    nt.l(dens.outputs[0], pv.inputs["Density"])
    if glow:
        sep = nt.n("ShaderNodeSeparateXYZ"); nt.l(tc.outputs["Object"], sep.inputs[0])
        low = nt.mr(sep.outputs["Z"], 0.2, -0.8, 0.0, 1.0)
        gl = nt.n("ShaderNodeMath", "gl", _operation="MULTIPLY"); gl.inputs[1].default_value = 0.0
        nt.l(nt.math("MULTIPLY", low, d), gl.inputs[0])
        pv.inputs["Emission Color"].default_value = (*glow, 1)
        nt.l(gl.outputs[0], pv.inputs["Emission Strength"])
    nt.l(pv.outputs[0], nt.out.inputs["Volume"])
    return nt


def vol_sphere(nt, loc, r=1.0, name="vol", parent=None):
    o = L.sphere(r, loc=loc, mat=nt.m, name=name, seg=24, parent=parent)
    return o


# ---------------------------------------------------------------- 오로라 커튼
def aurora_mat(name="aurora", strength=6.0, red_top=True, rays=14.0):
    """UV.y 0(아래)→1(위): 아래 초록 → 위 빨강, 세로 줄무늬(노이즈) 투명. 'nz' W 로 흔들림, 'em' 세기."""
    nt = NT(name)
    tc = nt.n("ShaderNodeTexCoord")
    sep = nt.n("ShaderNodeSeparateXYZ"); nt.l(tc.outputs["UV"], sep.inputs[0])
    nz = nt.n("ShaderNodeTexNoise", "nz", Scale=rays, Detail=4.0, _noise_dimensions="4D")
    cx = nt.n("ShaderNodeCombineXYZ"); nt.l(sep.outputs["X"], cx.inputs["X"]); nt.l(nt.math("MULTIPLY", sep.outputs["Y"], 0.08), cx.inputs["Y"])
    nt.l(cx.outputs[0], nz.inputs["Vector"])
    rays = nt.mr(nz.outputs["Fac"], 0.42, 0.72, 0.0, 1.0)
    y = sep.outputs["Y"]
    fade = nt.math("MULTIPLY", nt.mr(y, 0.0, 0.08), nt.mr(y, 1.0, 0.35))
    edge = nt.math("MULTIPLY", nt.mr(sep.outputs["X"], 0.0, 0.08), nt.mr(sep.outputs["X"], 1.0, 0.92))
    a = nt.math("MULTIPLY", nt.math("MULTIPLY", rays, fade), edge)
    ramp = nt.n("ShaderNodeValToRGB"); nt.l(y, ramp.inputs[0])
    el = ramp.color_ramp.elements
    el[0].position = 0.0; el[0].color = (0.15, 1.0, 0.35, 1)
    el[1].position = 1.0; el[1].color = (1.0, 0.08, 0.12, 1) if red_top else (0.3, 0.4, 1.0, 1)
    e2 = el.new(0.45); e2.color = (0.25, 1.0, 0.4, 1)
    em = nt.n("ShaderNodeEmission"); nt.l(ramp.outputs[0], em.inputs["Color"])
    k = nt.n("ShaderNodeMath", "em", _operation="MULTIPLY"); nt.l(a, k.inputs[0]); k.inputs[1].default_value = strength
    nt.l(k.outputs[0], em.inputs["Strength"])
    tr = nt.n("ShaderNodeBsdfTransparent"); ad = nt.n("ShaderNodeAddShader")
    nt.l(tr.outputs[0], ad.inputs[0]); nt.l(em.outputs[0], ad.inputs[1])
    nt.l(ad.outputs[0], nt.out.inputs[0])
    return nt


def ribbon(path, height, mat, name="ribbon", res=200, up=None):
    """path: 점 목록(아래쪽 선), height: 위로 높이(스칼라 또는 up 방향 벡터 목록). UV x=길이, y=높이."""
    pts = [Vector(p) for p in path]
    # 길이 따라 재표본
    import itertools
    seg = [0.0]
    for a, b in zip(pts, pts[1:]):
        seg.append(seg[-1] + (b - a).length)
    tot = seg[-1]
    verts, faces, uvs = [], [], []
    for i in range(res + 1):
        s = tot * i / res
        k = max(0, min(len(pts) - 2, next((j for j in range(len(seg) - 1) if seg[j + 1] >= s), len(seg) - 2)))
        t = (s - seg[k]) / max(1e-9, seg[k + 1] - seg[k])
        p = pts[k].lerp(pts[k + 1], t)
        u = Vector(up[k]) if up is not None else Vector((0, 0, 1))
        verts.append(p); verts.append(p + u.normalized() * height)
        uvs.append((i / res, 0)); uvs.append((i / res, 1))
    for i in range(res):
        a = i * 2; faces.append((a, a + 2, a + 3, a + 1))
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.update()
    uvl = me.uv_layers.new(name="UV")
    for poly in me.polygons:
        for li in poly.loop_indices:
            uvl.data[li].uv = uvs[me.loops[li].vertex_index]
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    me.materials.append(mat)
    o.visible_shadow = False
    try:
        o.visible_diffuse = False; o.visible_glossy = True
    except Exception:
        pass
    return o


# ---------------------------------------------------------------- 인공위성
def satellite(loc, scale=1.0, name="sat", seed=0):
    rnd = random.Random(seed)
    g = L.empty(name, loc=loc)
    gold = L.add_bump(L.principled(name + "_mli", (0.85, 0.62, 0.22), metal=1.0, rough=0.28), "noise", 40, 1.0, 0.004)
    steel = L.principled(name + "_st", (0.7, 0.72, 0.75), metal=1.0, rough=0.3)
    cell = NT(name + "_cell")
    tc = cell.n("ShaderNodeTexCoord")
    br = cell.n("ShaderNodeTexBrick", Scale=8.0); br.inputs["Mortar Size"].default_value = 0.03
    br.inputs["Color1"].default_value = (0.02, 0.04, 0.12, 1); br.inputs["Color2"].default_value = (0.03, 0.05, 0.16, 1); br.inputs["Mortar"].default_value = (0.6, 0.6, 0.65, 1)
    cell.l(tc.outputs["UV"], br.inputs["Vector"])
    pb = cell.n("ShaderNodeBsdfPrincipled", Roughness=0.15, Metallic=0.4); cell.l(br.outputs["Color"], pb.inputs["Base Color"])
    cell.l(pb.outputs[0], cell.out.inputs[0])
    sc = scale
    if seed % 2 == 0:
        L.cyl(0.3 * sc, 0.5 * sc, verts=12, mat=gold, parent=g, name="bus", bevel=0.01 * sc)
    else:
        L.box(0.4 * sc, 0.4 * sc, 0.5 * sc, mat=gold, parent=g, name="bus", bevel=0.01 * sc)
    for sgn in (-1, 1):
        L.cyl(0.015 * sc, 0.35 * sc, loc=(sgn * 0.38 * sc, 0, 0), rot=(0, math.pi / 2, 0), mat=steel, parent=g, name="arm", verts=8)
        p = L.box(0.9 * sc, 0.38 * sc, 0.012 * sc, loc=(sgn * 1.0 * sc, 0, 0), mat=cell.m, parent=g, name="panel")
    L.cyl(0.008 * sc, 0.6 * sc, loc=(0, 0, 0.55 * sc), mat=steel, parent=g, name="ant", verts=6)
    L.sphere(0.12 * sc, loc=(0, 0, -0.32 * sc), scale=(1, 1, 0.4), mat=steel, parent=g, name="dish")
    return g


def plasma_volume(name="plasma", inner=(1.0, 0.95, 0.85), outer=(1.0, 0.22, 0.3), streaks=7.0, surface=False):
    """빛나는 폭발 껍질(부피 발광): 방사형 실 가닥 + 바깥 껍질 밝음. 'em' 세기, 'nz' W(꿈틀), 'cr' 색 섞기(0 안쪽색→1 바깥색 편향)."""
    nt = NT(name)
    tc = nt.n("ShaderNodeTexCoord")
    ln = nt.n("ShaderNodeVectorMath", _operation="LENGTH"); nt.l(tc.outputs["Object"], ln.inputs[0])
    nm = nt.n("ShaderNodeVectorMath", _operation="NORMALIZE"); nt.l(tc.outputs["Object"], nm.inputs[0])
    nz = nt.n("ShaderNodeTexNoise", "nz", Scale=streaks, Detail=5.0, Roughness=0.62, _noise_dimensions="4D"); nt.l(nm.outputs[0], nz.inputs["Vector"])
    nz2 = nt.n("ShaderNodeTexNoise", "nz2", Scale=3.0, Detail=1.0, _noise_dimensions="4D"); nt.l(tc.outputs["Object"], nz2.inputs["Vector"])
    r = ln.outputs["Value"]
    band = nt.math("MULTIPLY", nt.mr(r, 0.25, 0.85, 0.15, 1.0, "SMOOTHSTEP"), nt.mr(r, 1.0, 0.86, 0.0, 1.0, "SMOOTHSTEP"))
    fil = nt.mr(nz.outputs["Fac"], 0.42, 0.78, 0.05, 1.0)
    d = nt.math("MULTIPLY", nt.math("MULTIPLY", band, fil), nt.mr(nz2.outputs["Fac"], 0.3, 0.7, 0.3, 1.0))
    ramp = nt.n("ShaderNodeValToRGB"); nt.l(r, ramp.inputs[0])
    el = ramp.color_ramp.elements
    el[0].position = 0.2; el[0].color = (*inner, 1)
    el[1].position = 0.95; el[1].color = (*outer, 1)
    mix = nt.n("ShaderNodeMix", "cr", _data_type="RGBA"); mix.inputs[0].default_value = 0.0
    nt.l(ramp.outputs[0], mix.inputs[6]); mix.inputs[7].default_value = (*outer, 1)
    em = nt.n("ShaderNodeEmission", "em", Strength=0.0)
    nt.l(mix.outputs[2], em.inputs["Color"])
    k = nt.n("ShaderNodeMath", "k", _operation="MULTIPLY"); nt.l(d, k.inputs[0]); k.inputs[1].default_value = 1.0
    if not surface:
        nt.l(k.outputs[0], em.inputs["Strength"])
        nt.l(em.outputs[0], nt.out.inputs["Volume"])
        try:
            nt.m.cycles.volume_step_rate = 8.0
        except Exception:
            pass
        return nt
    # 겹 껍질 방식: 비스듬히 볼수록 더 두껍게 (부피 흉내)
    geo = nt.n("ShaderNodeNewGeometry")
    dp = nt.n("ShaderNodeVectorMath", _operation="DOT_PRODUCT"); nt.l(geo.outputs["Normal"], dp.inputs[0]); nt.l(geo.outputs["Incoming"], dp.inputs[1])
    cosv = nt.math("MAXIMUM", nt.math("ABSOLUTE", dp.outputs["Value"]), 0.18)
    nt.l(nt.math("DIVIDE", k.outputs[0], cosv), em.inputs["Strength"])
    tr = nt.n("ShaderNodeBsdfTransparent"); ad = nt.n("ShaderNodeAddShader")
    nt.l(tr.outputs[0], ad.inputs[0]); nt.l(em.outputs[0], ad.inputs[1]); nt.l(ad.outputs[0], nt.out.inputs[0])
    return nt


def plasma_shells(nt, loc, n=12, name="plasma"):
    """겹 껍질 구 n개 (반지름 0.1~1). 부모 빈 객체 크기로 전체 키움."""
    g = L.empty(name, loc=loc)
    for i in range(n):
        r = 0.12 + 0.88 * (i + 0.5) / n
        o = L.sphere(r, mat=nt.m, name=f"{name}{i}", seg=64, parent=g)
        o.visible_shadow = False
        try:
            o.visible_diffuse = False; o.visible_glossy = False
        except Exception:
            pass
    return g


def night_sky(flash_dir=(0, 1, 0.2)):
    """지상에서 본 밤하늘: 별 + 지평선 띠 + 섬광(방향 'fd'). 조절 노드: 'night'(기본 밝기), 'flash'(전체 하늘 밝기),
    'fcol'(섬광 하늘 색), 'stars'(별 세기), 'blob'(섬광 원반 세기)."""
    nt = NT("sky", kind="world")
    tc = nt.n("ShaderNodeTexCoord")
    sep = nt.n("ShaderNodeSeparateXYZ"); nt.l(tc.outputs["Generated"], sep.inputs[0])
    z = sep.outputs["Z"]
    hor = nt.mr(z, 0.0, 0.35, 1.0, 0.0, "SMOOTHSTEP")
    # 기본 밤 색: 지평선 살짝 밝은 남색
    base = nt.n("ShaderNodeMix", _data_type="RGBA"); nt.l(hor, base.inputs[0])
    base.inputs[6].default_value = (0.002, 0.004, 0.012, 1); base.inputs[7].default_value = (0.012, 0.018, 0.04, 1)
    night = nt.n("ShaderNodeMix", "night", _data_type="RGBA", _blend_type="MULTIPLY"); night.inputs[0].default_value = 1.0
    nt.l(base.outputs[2], night.inputs[6]); night.inputs[7].default_value = (1, 1, 1, 1)
    # 별
    vo = nt.n("ShaderNodeTexVoronoi", Scale=420.0); nt.l(tc.outputs["Generated"], vo.inputs["Vector"])
    st = nt.math("POWER", nt.mr(vo.outputs["Distance"], 0.0, 0.03, 1.0, 0.0), 3.0)
    st = nt.math("MULTIPLY", st, nt.math("GREATER_THAN", vo.outputs["Color"], 0.6))
    st = nt.math("MULTIPLY", st, nt.mr(z, 0.02, 0.15))
    stars = nt.n("ShaderNodeMath", "stars", _operation="MULTIPLY"); nt.l(st, stars.inputs[0]); stars.inputs[1].default_value = 3.0
    # 섬광 하늘: 섬광 쪽이 더 밝음
    nm = nt.n("ShaderNodeVectorMath", _operation="NORMALIZE"); nt.l(tc.outputs["Generated"], nm.inputs[0])
    dp = nt.n("ShaderNodeVectorMath", _operation="DOT_PRODUCT"); nt.l(nm.outputs[0], dp.inputs[0]); dp.inputs[1].default_value = tuple(Vector(flash_dir).normalized())
    near = nt.math("POWER", nt.mr(dp.outputs["Value"], -0.2, 1.0), 2.0)
    blob = nt.math("POWER", nt.mr(dp.outputs["Value"], 0.985, 1.0), 2.0)
    fsky = nt.n("ShaderNodeMath", "flash", _operation="MULTIPLY"); nt.l(nt.math("ADD", nt.math("MULTIPLY", near, 0.85), 0.15), fsky.inputs[0]); fsky.inputs[1].default_value = 0.0
    fb = nt.n("ShaderNodeMath", "blob", _operation="MULTIPLY"); nt.l(blob, fb.inputs[0]); fb.inputs[1].default_value = 0.0
    fcol = nt.n("ShaderNodeRGB", "fcol"); fcol.outputs[0].default_value = (1, 1, 1, 1)
    sc1 = nt.n("ShaderNodeVectorMath", _operation="SCALE"); nt.l(fcol.outputs[0], sc1.inputs[0]); nt.l(nt.math("ADD", fsky.outputs[0], fb.outputs[0]), sc1.inputs["Scale"])
    a1 = nt.n("ShaderNodeVectorMath", _operation="ADD"); nt.l(night.outputs[2], a1.inputs[0]); nt.l(sc1.outputs[0], a1.inputs[1])
    a2 = nt.n("ShaderNodeVectorMath", _operation="ADD"); nt.l(a1.outputs[0], a2.inputs[0])
    cs = nt.n("ShaderNodeCombineXYZ"); nt.l(stars.outputs[0], cs.inputs[0]); nt.l(stars.outputs[0], cs.inputs[1]); nt.l(stars.outputs[0], cs.inputs[2])
    nt.l(cs.outputs[0], a2.inputs[1])
    bg = nt.n("ShaderNodeBackground", Strength=1.0); nt.l(a2.outputs[0], bg.inputs["Color"])
    nt.l(bg.outputs[0], nt.out.inputs[0])
    return nt


def ocean(size=400, loc=(0, 0, 0), sub=400, name="ocean"):
    """잔물결 바다: 노이즈 변위(시간에 따라 'wv' 텍스처 위치 이동) + 거의 거울 같은 검푸른 물."""
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=sub, y_subdivisions=sub, size=size, location=loc)
    o = bpy.context.object; o.name = name
    m = L.principled(name + "_m", (0.004, 0.012, 0.02), rough=0.06, coat=0.0)
    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Specular IOR Level"].default_value = 0.6
    L.add_bump(m, "noise", 0.9, 0.35, 0.05)
    o.data.materials.append(m)
    t = bpy.data.textures.new(name + "_wv", "CLOUDS"); t.noise_scale = 6.0; t.noise_depth = 2
    d = o.modifiers.new("wv", "DISPLACE"); d.texture = t; d.strength = 0.35; d.texture_coords = "GLOBAL"
    em = L.empty(name + "_wvc"); d.texture_coords = "OBJECT"; d.texture_coords_object = em
    bpy.ops.object.shade_smooth()
    return o, em


def palm(loc, h=9.0, lean=(0.6, 0.2), seed=0, mat_trunk=None, mat_leaf=None):
    rnd = random.Random(seed)
    g = L.empty("palm", loc=loc)
    pts = []
    for i in range(12):
        t = i / 11
        pts.append((lean[0] * h * 0.15 * t * t, lean[1] * h * 0.15 * t * t, h * t))
    L.curve_tube(pts, radius=0.17, mat=mat_trunk, name="trunk", parent=g)
    top = Vector(pts[-1])
    for k in range(13):
        a = k * 2 * math.pi / 13 + rnd.uniform(-0.2, 0.2)
        ln = rnd.uniform(2.8, 4.0)
        droop = rnd.uniform(0.6, 1.3)
        path = []
        for i in range(10):
            t = i / 9
            path.append(top + Vector((math.cos(a) * ln * t, math.sin(a) * ln * t, 0.9 * t - droop * t * t * 2.0)))
        # 잎: 길이 방향 리본 (가운데 넓고 끝 좁게) — 위쪽 벡터는 옆방향
        side = Vector((-math.sin(a), math.cos(a), 0))
        verts, faces = [], []
        for i, p in enumerate(path):
            w = 0.55 * math.sin(math.pi * min(1, (i + 0.5) / 9)) + 0.05
            verts += [p - side * w + Vector((0, 0, -0.15 * w)), p, p + side * w + Vector((0, 0, -0.15 * w))]
        for i in range(len(path) - 1):
            a0 = i * 3
            faces += [(a0, a0 + 3, a0 + 4, a0 + 1), (a0 + 1, a0 + 4, a0 + 5, a0 + 2)]
        me = bpy.data.meshes.new("frond"); me.from_pydata([tuple(v) for v in verts], [], faces); me.update()
        o = bpy.data.objects.new("frond", me); bpy.context.collection.objects.link(o); o.parent = g
        me.materials.append(mat_leaf)
    return g


def _cap(a, b, r):
    a = Vector(a); b = Vector(b); d = b - a
    e = Vector((1, 0, 0)).rotation_difference(d.normalized()).to_euler()
    return dict(type="CAPSULE", co=tuple((a + b) / 2), r=r, size=(d.length / 2, 1, 1), rot=tuple(e))


def person(loc, h=1.75, rot=0.0, mat=None, seed=0, arm_up=False):
    """메타볼 사람 실루엣 (얼굴 없음)."""
    rnd = random.Random(seed)
    k = h / 1.75; w = rnd.uniform(0.92, 1.12)
    P = lambda x, y, z: (x * k * w if abs(x) > 0 else 0, y * k, z * k)
    els = [dict(co=P(0, 0, 1.63), r=0.25 * k),
           _cap(P(-0.15, 0, 1.4), P(0.15, 0, 1.4), 0.2 * k),
           dict(type="ELLIPSOID", co=P(0, 0, 1.2), r=0.62 * k, size=(0.44 * w, 0.28, 0.6)),
           dict(type="ELLIPSOID", co=P(0, 0, 0.95), r=0.58 * k, size=(0.44 * w, 0.3, 0.32))]
    for sx in (-1, 1):
        els.append(_cap(P(sx * 0.115, 0, 0.92), P(sx * 0.13, 0, 0.07), 0.17 * k))
        if arm_up and sx == 1:
            els.append(_cap(P(0.2, 0, 1.42), P(0.3, 0.06, 2.0), 0.135 * k))
        else:
            els.append(_cap(P(sx * 0.21, 0, 1.42), P(sx * 0.26, 0.02, 0.86), 0.135 * k))
    o = L.metaball_mesh(f"person{seed}", els, resolution=0.025 * k, threshold=1.0, mat=mat)
    o.location = loc; o.rotation_euler = (0, 0, rot)
    return o


def day_sky(elev=25.0, rot=200.0, strength=0.35, haze=1.0):
    """물리 하늘(다중 산란) + 태양 램프는 따로. 'bg' 세기."""
    sc = bpy.context.scene
    w = bpy.data.worlds.new("day"); sc.world = w; w.use_nodes = True; t = w.node_tree
    for n_ in list(t.nodes): t.nodes.remove(n_)
    out = t.nodes.new("ShaderNodeOutputWorld")
    sky = t.nodes.new("ShaderNodeTexSky")
    sky.sun_elevation = math.radians(elev); sky.sun_rotation = math.radians(rot); sky.sun_disc = False
    try:
        sky.aerosol_density = haze; sky.air_density = 1.0
    except Exception:
        pass
    bg = t.nodes.new("ShaderNodeBackground"); bg.name = "bg"; bg.inputs[1].default_value = strength
    t.links.new(sky.outputs[0], bg.inputs[0]); t.links.new(bg.outputs[0], out.inputs[0])
    # 태양 방향 (빛이 가는 방향)
    e, r = math.radians(elev), math.radians(rot)
    d = -Vector((math.sin(r) * math.cos(e), -math.cos(r) * math.cos(e), math.sin(e)))
    return w, d
