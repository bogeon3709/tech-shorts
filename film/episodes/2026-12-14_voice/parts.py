"""죽은 사람 목소리 편 공통: 한밤 아이 방(달빛 창, 침대·이불, 펼친 그림책, 협탁 위 일반형 AI 스피커(천 원통 + 빛 고리),
빈 흔들의자). 특정 제품 모양·로고 아님. 단위 m."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import bpy
from mathutils import Vector
from film import lib3d as L


def setup_look(bloom=True):
    c = bpy.context.scene.cycles
    c.max_bounces = 6; c.glossy_bounces = 3; c.diffuse_bounces = 3; c.transmission_bounces = 3; c.transparent_max_bounces = 6
    try:
        bpy.context.scene.view_settings.look = "AgX - Punchy"
    except Exception:
        pass
    bpy.context.scene.view_settings.exposure = 0.2
    if bloom:
        L.bloom(threshold=1.0, strength=0.6, size=0.6)


def fabric(name, col, scale=900):
    m = L.principled(name, col, rough=0.85)
    m.node_tree.nodes["Principled BSDF"].inputs["Sheen Weight"].default_value = 0.6
    return L.add_bump(m, "lines", scale, 0.2, 0.0006)


def sheet(name, w, h, nx, ny, fn, mat, loc=(0, 0, 0), rot=(0, 0, 0)):
    """그리드 천: fn(u, v) -> (x, y, z) (u,v 0~1). 두께는 Solidify."""
    vs = []; fs = []
    for j in range(ny + 1):
        for i in range(nx + 1):
            vs.append(fn(i / nx, j / ny))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            fs.append((a, a + 1, a + nx + 2, a + nx + 1))
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.update()
    for p_ in me.polygons: p_.use_smooth = True
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot
    o.data.materials.append(mat)
    so = o.modifiers.new("t", "SOLIDIFY"); so.thickness = 0.006
    o.modifiers.new("s", "SUBSURF").levels = 1
    return o


def room(seed=1):
    rnd = random.Random(seed)
    R = {}
    wall = L.add_bump(L.principled("wall", (0.16, 0.2, 0.3), rough=0.8), "noise", 8, 0.1, 0.002)
    floor = L.add_bump(L.principled("floor", (0.28, 0.17, 0.1), rough=0.5, coat=0.15), "lines", 6, 0.3, 0.002)
    wood = L.add_bump(L.principled("wood", (0.33, 0.19, 0.1), rough=0.4, coat=0.3), "lines", 30, 0.3, 0.001)
    L.box(6, 6, 0.1, loc=(0, 0, -0.05), mat=floor, name="floor")
    # 뒤 벽: 창 구멍(x 0.6~1.8, z 1.05~2.35)을 남기고 네 조각
    L.box(3.6, 0.1, 3, loc=(-1.2, 2.5, 1.5), mat=wall, name="wallb1")
    L.box(1.2, 0.1, 3, loc=(2.4, 2.5, 1.5), mat=wall, name="wallb2")
    L.box(1.2, 0.1, 1.05, loc=(1.2, 2.5, 0.525), mat=wall, name="wallb3")
    L.box(1.2, 0.1, 0.65, loc=(1.2, 2.5, 2.675), mat=wall, name="wallb4")
    sky = L.glow("sky", (0.25, 0.35, 0.6), 0.6)
    L.box(4, 0.05, 3, loc=(1.2, 4.0, 1.7), mat=sky, name="nightsky").visible_shadow = False
    L.box(0.1, 6, 3, loc=(-2.0, 0, 1.5), mat=wall, name="walll")
    L.box(0.1, 6, 3, loc=(2.6, 0, 1.5), mat=wall, name="wallr")
    # 창 (뒤 벽에 구멍 대신 창틀 + 바깥 달빛 판)
    L.box(1.2, 0.02, 1.3, loc=(1.2, 2.44, 1.7), mat=L.principled("glassw", (0.05, 0.07, 0.12), rough=0.05, coat=1.0), name="pane")
    bpy.data.objects["pane"].visible_shadow = False
    _pm = bpy.data.objects["pane"].data.materials[0].node_tree.nodes["Principled BSDF"]
    _pm.inputs["Transmission Weight"].default_value = 1.0; _pm.inputs["Base Color"].default_value = (0.8, 0.85, 0.95, 1)
    for (dx, dz, sx, sz) in ((0, 0.66, 1.3, 0.06), (0, -0.66, 1.3, 0.06), (-0.62, 0, 0.06, 1.38), (0.62, 0, 0.06, 1.38), (0, 0, 0.04, 1.3), (0, 0, 1.2, 0.04)):
        L.box(sx, 0.16, sz, loc=(1.2 + dx, 2.4, 1.7 + dz), mat=L.principled("frame", (0.85, 0.85, 0.82), rough=0.4), name="wframe")
    moon = bpy.data.lights.new("moon", "SPOT"); moon.energy = 6000; moon.color = (0.6, 0.72, 1.0); moon.spot_size = math.radians(40); moon.spot_blend = 0.3; moon.shadow_soft_size = 0.15
    mo = bpy.data.objects.new("moon", moon); bpy.context.collection.objects.link(mo)
    mo.location = (1.6, 5.5, 3.4); L.aim(mo, mo.location, Vector((0.2, 0.0, 0.4)))
    # 침대 + 이불 + 베개
    L.box(1.1, 2.0, 0.35, loc=(-1.3, 0.8, 0.25), bevel=0.04, mat=wood, name="bedframe")
    bl = L.box(1.08, 1.6, 0.14, loc=(-1.3, 0.6, 0.5), bevel=0.05, mat=fabric("blanket", (0.55, 0.5, 0.62)), name="blanket")
    bl.modifiers.new("s", "SUBSURF").levels = 2
    t = bpy.data.textures.new("fold", "CLOUDS"); t.noise_scale = 0.3
    d = bl.modifiers.new("d", "DISPLACE"); d.texture = t; d.strength = 0.06
    pil = L.box(0.6, 0.35, 0.14, loc=(-1.3, 1.6, 0.55), bevel=0.06, mat=fabric("pillow", (0.85, 0.85, 0.88)), name="pillow")
    pil.modifiers.new("s", "SUBSURF").levels = 2
    # 펼친 그림책
    bk = L.empty("book", loc=(-1.1, 0.4, 0.6))
    paper = L.principled("paper", (0.92, 0.88, 0.78), rough=0.7)
    cover = L.principled("cover", (0.55, 0.15, 0.12), rough=0.5)
    for sx in (-1, 1):
        p = L.box(0.2, 0.28, 0.012, loc=(sx * 0.102, 0, 0.012), mat=paper, parent=bk, name=f"page{sx}")
        p.rotation_euler = (0, sx * math.radians(-6), 0)
        L.box(0.21, 0.29, 0.006, loc=(sx * 0.104, 0, 0.0), mat=cover, parent=bk, name=f"cov{sx}")
    bk.rotation_euler = (0, 0, 0.3)
    # 협탁 + 스피커
    L.box(0.5, 0.45, 0.55, loc=(-0.35, 1.55, 0.275), bevel=0.02, mat=wood, name="nightstand")
    sp = L.empty("speaker", loc=(-0.35, 1.5, 0.55))
    L.cyl(0.07, 0.1, loc=(0, 0, 0.05), verts=64, bevel=0.01, mat=fabric("spkfab", (0.18, 0.19, 0.21), 2500), parent=sp, name="spkbody")
    L.cyl(0.069, 0.012, loc=(0, 0, 0.106), verts=64, bevel=0.003, mat=L.principled("spktop", (0.08, 0.08, 0.09), rough=0.3), parent=sp, name="spktop")
    ring = L.glow("ring", (0.3, 0.6, 1.0), 0.0)
    rg = bpy.ops.mesh.primitive_torus_add(major_radius=0.062, minor_radius=0.004, location=(0, 0, 0.112))
    ro = bpy.context.object; ro.name = "ringo"; ro.data.materials.append(ring); ro.parent = sp; ro.location = (0, 0, 0.112)
    # 흔들의자
    ch = L.empty("chair", loc=(0.9, 1.0, 0.0))
    ch.rotation_euler = (0, 0, math.radians(-30))
    for sx in (-1, 1):
        L.curve_tube([(sx * 0.25, -0.45, 0.08), (sx * 0.25, -0.15, 0.0), (sx * 0.25, 0.2, 0.0), (sx * 0.25, 0.45, 0.08)], radius=0.022, name=f"rocker{sx}", mat=wood, parent=ch)
        for y in (-0.2, 0.2):
            L.cyl(0.02, 0.45, loc=(sx * 0.24, y, 0.25), verts=16, mat=wood, parent=ch, name="leg")
        L.cyl(0.02, 0.9, loc=(sx * 0.24, 0.25, 0.9), rot=(math.radians(-12), 0, 0), verts=16, mat=wood, parent=ch, name="post")
        L.box(0.05, 0.45, 0.03, loc=(sx * 0.26, 0.0, 0.68), mat=wood, parent=ch, name="arm")
    L.box(0.52, 0.5, 0.04, loc=(0, 0, 0.47), bevel=0.01, mat=wood, parent=ch, name="seat")
    for k in range(6):
        L.cyl(0.012, 0.75, loc=(-0.2 + k * 0.08, 0.3, 0.88), rot=(math.radians(-12), 0, 0), verts=12, mat=wood, parent=ch, name="spindle")
    L.box(0.52, 0.05, 0.08, loc=(0, 0.36, 1.27), rot=(math.radians(-12), 0, 0), bevel=0.01, mat=wood, parent=ch, name="crest")
    L.box(0.6, 0.6, 0.012, loc=(0, 0.02, 0.5), mat=fabric("cushion", (0.45, 0.3, 0.32)), parent=ch, name="cushion")
    # 먼지 (달빛 속)
    dust = L.glow("dust", (0.75, 0.85, 1.0), 2.0)
    motes = []
    for k in range(60):
        c = Vector((rnd.uniform(-0.4, 1.8), rnd.uniform(0.0, 2.3), rnd.uniform(0.3, 2.4)))
        o = L.sphere(rnd.uniform(0.0015, 0.003), loc=tuple(c), mat=dust, name=f"mote{k}", seg=6)
        motes.append((o, c, rnd.uniform(0, 6)))
    # 달빛 기둥 (방 안 얇은 안개)
    vm = bpy.data.materials.new("haze"); vm.use_nodes = True
    vn = vm.node_tree
    for n_ in list(vn.nodes): vn.nodes.remove(n_)
    vo = vn.nodes.new("ShaderNodeOutputMaterial"); vs = vn.nodes.new("ShaderNodeVolumeScatter"); vs.inputs["Density"].default_value = 0.035; vs.inputs["Anisotropy"].default_value = 0.5
    vn.links.new(vs.outputs[0], vo.inputs["Volume"])
    hz = L.box(4.4, 4.8, 2.9, loc=(0.3, 0.0, 1.46), mat=vm, name="haze")
    # 커튼 (창 양옆)
    cur = fabric("curtain", (0.5, 0.42, 0.55), 300)
    for sx in (-1, 1):
        sheet(f"curtain{sx}", 0, 0, 60, 30, lambda u, v, sx=sx: ((u - 0.5) * (0.42 - 0.12 * (1 - v)), 0.035 * math.sin(u * 38 + v * 2) * (0.6 + 0.4 * (1 - v)), v * 2.1 - 1.05), cur, loc=(1.2 + sx * 0.85, 2.36, 1.6))
    # 흔들의자 위 뜨개 숄
    def drape(u, v):
        # v 0 = 앞쪽 끝(좌석 위) → 0.5 등받이 꼭대기 → 1 뒤로 늘어짐
        x = (u - 0.5) * 0.62 + 0.02 * math.sin(v * 17 + u * 3)
        if v < 0.55:
            t = v / 0.55; y = -0.05 + 0.13 * t; z = 0.55 + 0.42 * t
        else:
            t = (v - 0.55) / 0.45; y = 0.08 + 0.06 * math.sin(t * 1.6); z = 0.97 - 0.5 * t
        y += 0.01 * math.sin(u * 19 + v * 4) * (0.3 + v)
        return (x, y, z)
    shawl = sheet("shawl", 0, 0, 50, 50, drape, L.add_bump(L.principled("shawl", (0.78, 0.5, 0.35), rough=0.9), "noise", 220, 0.5, 0.002))
    R["shawl"] = shawl
    # 협탁 위 액자(사진은 흐릿한 빛) + 안경
    fr_ = L.box(0.12, 0.015, 0.16, loc=(-0.15, 1.62, 0.63), rot=(math.radians(-10), 0, math.radians(-20)), bevel=0.005, mat=L.principled("pframe", (0.7, 0.55, 0.3), metal=0.8, rough=0.3), name="pframe")
    L.box(0.09, 0.005, 0.12, loc=(-0.153, 1.611, 0.632), rot=(math.radians(-10), 0, math.radians(-20)), mat=L.glow("photo", (0.9, 0.75, 0.55), 0.4), name="photo")
    gl = L.principled("glasses", (0.6, 0.5, 0.3), metal=1.0, rough=0.2)
    for sx in (-1, 1):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.022, minor_radius=0.0015, location=(-0.5 + sx * 0.026, 1.45, 0.556))
        bpy.context.object.data.materials.append(gl)
    # 러그
    rug = L.cyl(0.9, 0.012, loc=(0.2, 0.3, 0.006), verts=96, mat=fabric("rug", (0.45, 0.2, 0.18), 200), name="rug")
    rug.scale = (1.3, 1.0, 1.0)
    # 은은한 실내 채움
    L.area("fill", (-1.5, -2.5, 2.2), (0, 1, 0.8), 70, 1.5, (0.45, 0.55, 0.9))
    bpy.data.objects["fill"].visible_camera = False
    R["shawl"].parent = ch
    R["shawl"].location = (0.0, 0.3, 0.32); R["shawl"].rotation_euler = (math.radians(-12), 0, 0)
    R.update({"speaker": sp, "ring": ring, "chair": ch, "motes": motes, "book": bk})
    return R


def drift(R, f):
    for o, c, ph in R["motes"]:
        o.location = c + Vector((0.08 * math.sin(f * 0.02 + ph), 0.06 * math.cos(f * 0.017 + ph), 0.05 * math.sin(f * 0.013 + ph * 2) - 0.0004 * f))
