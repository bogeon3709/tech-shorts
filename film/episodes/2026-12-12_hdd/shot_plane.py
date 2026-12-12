"""비유: 여객기가 활주로 바로 위를 아주 낮게 날아감 (그림자가 거의 붙어 있음). 일반 여객기 형태, 로고 없음. 해 질 녘. 0~239."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from film import lib3d as L
from mathutils import Vector
import bpy

ANCHORS = ["a_belly", "a_ground", "a_plane"]
SPEED = 1.1


def ground_mat():
    m = bpy.data.materials.new("runway"); m.use_nodes = True
    nt = m.node_tree; pb = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.name = "flow"
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(mp.outputs[0], sep.inputs[0])
    # 아스팔트 노이즈
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.0; nz.inputs["Detail"].default_value = 10
    nt.links.new(mp.outputs[0], nz.inputs["Vector"])
    asph = nt.nodes.new("ShaderNodeValToRGB")
    asph.color_ramp.elements[0].color = (0.035, 0.035, 0.04, 1); asph.color_ramp.elements[1].color = (0.09, 0.09, 0.095, 1)
    nt.links.new(nz.outputs["Fac"], asph.inputs[0])
    # 가운데 점선: |y|<0.4 이고 x 주기 일부
    ay = nt.nodes.new("ShaderNodeMath"); ay.operation = "ABSOLUTE"; nt.links.new(sep.outputs["Y"], ay.inputs[0])
    ly = nt.nodes.new("ShaderNodeMath"); ly.operation = "LESS_THAN"; ly.inputs[1].default_value = 0.35; nt.links.new(ay.outputs[0], ly.inputs[0])
    px = nt.nodes.new("ShaderNodeMath"); px.operation = "PINGPONG"; px.inputs[1].default_value = 6.0; nt.links.new(sep.outputs["X"], px.inputs[0])
    lx = nt.nodes.new("ShaderNodeMath"); lx.operation = "LESS_THAN"; lx.inputs[1].default_value = 3.0; nt.links.new(px.outputs[0], lx.inputs[0])
    dash = nt.nodes.new("ShaderNodeMath"); dash.operation = "MULTIPLY"; nt.links.new(ly.outputs[0], dash.inputs[0]); nt.links.new(lx.outputs[0], dash.inputs[1])
    # 가장자리 선 |y| in (21, 21.8)
    e1 = nt.nodes.new("ShaderNodeMath"); e1.operation = "COMPARE"; e1.inputs[1].default_value = 21.4; e1.inputs[2].default_value = 0.4
    nt.links.new(ay.outputs[0], e1.inputs[0])
    lines = nt.nodes.new("ShaderNodeMath"); lines.operation = "MAXIMUM"; nt.links.new(dash.outputs[0], lines.inputs[0]); nt.links.new(e1.outputs[0], lines.inputs[1])
    # 풀밭 |y|>23
    gy = nt.nodes.new("ShaderNodeMath"); gy.operation = "GREATER_THAN"; gy.inputs[1].default_value = 23; nt.links.new(ay.outputs[0], gy.inputs[0])
    g2 = nt.nodes.new("ShaderNodeTexNoise"); g2.inputs["Scale"].default_value = 0.6; g2.inputs["Detail"].default_value = 6
    nt.links.new(mp.outputs[0], g2.inputs["Vector"])
    grass = nt.nodes.new("ShaderNodeValToRGB")
    grass.color_ramp.elements[0].color = (0.04, 0.07, 0.02, 1); grass.color_ramp.elements[1].color = (0.12, 0.16, 0.05, 1)
    nt.links.new(g2.outputs["Fac"], grass.inputs[0])
    m1 = nt.nodes.new("ShaderNodeMix"); m1.data_type = "RGBA"; m1.inputs[7].default_value = (0.85, 0.85, 0.8, 1)
    nt.links.new(lines.outputs[0], m1.inputs[0]); nt.links.new(asph.outputs[0], m1.inputs[6])
    m2 = nt.nodes.new("ShaderNodeMix"); m2.data_type = "RGBA"
    nt.links.new(gy.outputs[0], m2.inputs[0]); nt.links.new(m1.outputs[2], m2.inputs[6]); nt.links.new(grass.outputs[0], m2.inputs[7])
    nt.links.new(m2.outputs[2], pb.inputs["Base Color"])
    pb.inputs["Roughness"].default_value = 0.8
    return m


def jet(paint, dark, glass):
    r = L.empty("jet")
    # 동체: 회전체 (길이 38, 지름 4)
    prof = [(0.0, 0.0), (0.4, 0.9), (1.5, 1.7), (3.5, 2.0), (30.0, 2.0), (34.0, 1.5), (37.0, 0.8), (38.0, 0.4)]
    body = L.lathe([(rr, x) for x, rr in prof], name="fus", mat=paint, parent=r, steps=64)
    body.rotation_euler = (0, math.radians(-90), 0); body.location = (19, 0, 0)
    # 조종석 창
    L.box(1.2, 1.6, 0.35, loc=(17.3, 0, 1.25), rot=(0, math.radians(18), 0), bevel=0.12, mat=glass, parent=r, name="cockpit")
    # 주날개 (뒤로 젖힘)
    for sy in (-1, 1):
        w = L.box(8.0, 17.0, 0.45, loc=(-1.5, sy * 9.5, -0.9), rot=(math.radians(-sy * 5), 0, math.radians(sy * 28)), bevel=0.15, mat=paint, parent=r, name=f"wing{sy}")
        e = L.cyl(1.25, 5.0, loc=(2.2, sy * 6.5, -2.2), rot=(0, math.radians(90), 0), verts=48, bevel=0.1, mat=paint, parent=r, name=f"eng{sy}")
        L.cyl(1.0, 0.2, loc=(4.65, sy * 6.5, -2.2), rot=(0, math.radians(90), 0), verts=48, mat=dark, parent=r, name=f"intake{sy}")
        L.box(3.5, 6.0, 0.25, loc=(-15.5, sy * 3.8, 0.4), rot=(0, 0, math.radians(sy * 30)), bevel=0.08, mat=paint, parent=r, name=f"stab{sy}")
    L.box(5.5, 0.35, 7.0, loc=(-15.5, 0, 4.2), rot=(0, math.radians(-30), 0), bevel=0.1, mat=paint, parent=r, name="fin")
    # 창문 줄
    win = L.glow("win", (1.0, 0.85, 0.6), 1.5)
    for k in range(22):
        L.box(0.35, 0.05, 0.45, loc=(13 - k * 1.1, -1.97, 0.55), mat=win, parent=r, name=f"w{k}")
    return r


def build(s):
    L.reset(1080, 1920)
    L.world("studio_small_09", strength=0.25, rot=0.3, bg=(0.25, 0.14, 0.09))
    gm = ground_mat()
    L.box(6000, 3000, 1, loc=(0, 0, -0.5), mat=gm, name="ground")
    # 노을 하늘 돔 + 해
    sky = bpy.data.materials.new("sky"); sky.use_nodes = True
    nt = sky.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission")
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    dv = nt.nodes.new("ShaderNodeMath"); dv.operation = "DIVIDE"; dv.inputs[1].default_value = 900.0
    nt.links.new(sep.outputs["Z"], dv.inputs[0])
    rp = nt.nodes.new("ShaderNodeValToRGB")
    els = rp.color_ramp.elements
    els[0].position = 0.0; els[0].color = (1.0, 0.45, 0.16, 1)
    els[1].position = 0.4; els[1].color = (0.04, 0.06, 0.18, 1)
    e2 = els.new(0.06); e2.color = (0.9, 0.28, 0.18, 1)
    e3 = els.new(0.16); e3.color = (0.35, 0.18, 0.3, 1)
    nt.links.new(dv.outputs[0], rp.inputs[0]); nt.links.new(rp.outputs[0], em.inputs[0])
    em.inputs[1].default_value = 1.6
    nt.links.new(em.outputs[0], out.inputs[0])
    dome = L.sphere(2800, loc=(0, 0, 0), mat=sky, name="dome", seg=48)
    sund = L.sphere(60, loc=(2000, 1400, 90), mat=L.glow("sund", (1.0, 0.7, 0.4), 12.0), name="sundisk", seg=24)
    paint = L.principled("paint", (0.85, 0.86, 0.88), rough=0.25, coat=0.6, coat_rough=0.08)
    dark = L.principled("dark", (0.03, 0.03, 0.035), rough=0.4, metal=0.8)
    glass = L.principled("glass", (0.02, 0.025, 0.035), rough=0.05, coat=1.0, coat_rough=0.0)
    J = jet(paint, dark, glass)
    lm = L.glow("edgel", (1.0, 0.85, 0.55), 30.0)
    elights = []
    for k in range(24):
        for sy in (-1, 1):
            o = L.sphere(0.18, mat=lm, name=f"el{k}{sy}", seg=12)
            elights.append((o, k * 30.0, sy * 22.6))
    try:
        bpy.context.scene.view_settings.look = "AgX - Punchy"
    except Exception:
        pass
    # 동체 바닥이 땅 바로 위 (엔진 바닥 기준 아주 낮게)
    H0 = 2.2 + 1.25 + 0.15
    J.location = (0, 0, H0)
    sun = bpy.data.lights.new("sun", "SUN"); sun.energy = 4.5; sun.color = (1.0, 0.72, 0.45); sun.angle = math.radians(1.2)
    so = bpy.data.objects.new("sun", sun); bpy.context.collection.objects.link(so)
    so.rotation_euler = (math.radians(84), 0, math.radians(-55 + 180))
    L.area("fill", (-30, -40, 30), (0, 0, 0), 30000, 30, (0.5, 0.6, 0.9))
    L.empty("a_belly", loc=(2.2, -6.5, 0.2)); L.empty("a_ground", loc=(2.2, -6.5, 0.0)); L.empty("a_plane", loc=(0, 0, 3))
    cam = L.camera((-30, -32, 3.0), (0, 0, 2), lens=50, fstop=8.0, focus=40)
    N = s["frames"]

    def update(f):
        gm.node_tree.nodes["flow"].inputs["Location"].default_value = (f * SPEED, 0, 0)
        J.location = (0, 0, H0 + 0.03 * math.sin(f * 0.21))
        for o, x0, y in elights:
            x = ((x0 - f * SPEED) % 720) - 360
            o.location = (x, y, 0.25)
        J.rotation_euler = (math.radians(0.4 * math.sin(f * 0.07)), math.radians(-1.0), 0)
        u = f / (N - 1); e = u * u * (3 - 2 * u)
        # 뒤 대각선 → 옆으로 아주 낮게 (엔진과 땅 사이 틈이 보이게)
        p = Vector((lerp(75, 8, e), lerp(-22, -30, e), lerp(0.9, 0.45, e)))
        tgt = Vector((lerp(0, 2.0, e), lerp(0, -6.5, e), lerp(2.2, 0.9, e)))
        L.aim(cam, p, tgt); cam.data.dof.focus_distance = (p - tgt).length
        cam.data.lens = lerp(40, 55, e)
        cam.data.clip_end = 20000
    return update


def lerp(a, b, t):
    return a + (b - a) * t
