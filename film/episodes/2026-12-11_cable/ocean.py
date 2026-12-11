"""해저 케이블 편 공통: 깊은 바다 (푸른 어둠 + 위에서 내려오는 빛줄기 + 모래 바닥 물결 빛 + 떠다니는 바다눈) 과 케이블."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import bpy
from mathutils import Vector
from film import lib3d as L

DEEP = (0.004, 0.022, 0.04)
FOG = (0.01, 0.06, 0.09)


def floor_h(x, y):
    """바닥 높이 (모래 물결 + 큰 기복). 케이블·닻이 바닥에 얹히도록 같은 식을 씀."""
    return (0.35 * math.sin(x * 0.11 + 0.7) * math.cos(y * 0.07) + 0.18 * math.sin(x * 0.9 + y * 0.35) + 0.08 * math.sin(x * 2.3 - y * 1.1)
            + 0.6 * math.sin(y * 0.045 + 1.3))


def ocean(seed=1, size=(80, 140), res=0.35, mist=(1.0, 38.0), sun_rot=(0.32, 0.12, 0.4), sun=2.2, ray_gain=5.0, rays=0):
    """바다 장면 기본: 배경·물 안개(빛줄기)·바닥·물결 빛·바다눈. 반환 (재질 모음, 물결빛 값 노드들)."""
    sc = bpy.context.scene
    w = bpy.data.worlds.new("sea")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes["Background"].inputs[0].default_value = (*FOG, 1)
    nt.nodes["Background"].inputs[1].default_value = 1.0
    M = {}
    # 물 안개: 멀수록 푸른 물빛으로 (안개 패스 + 합성, 볼륨보다 훨씬 가벼움)
    vl = sc.view_layers[0]
    vl.use_pass_mist = True
    w.mist_settings.start = mist[0]
    w.mist_settings.depth = mist[1]
    w.mist_settings.falloff = "INVERSE_QUADRATIC"
    ctree = bpy.data.node_groups.new("fog_comp", "CompositorNodeTree")
    ctree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    sc.compositing_node_group = ctree
    try:
        sc.render.compositor_device = "CPU"
    except Exception:
        pass
    rl = ctree.nodes.new("CompositorNodeRLayers")
    mx = ctree.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.inputs[7].default_value = (*FOG, 1)
    go = ctree.nodes.new("NodeGroupOutput")
    ctree.links.new(rl.outputs["Mist"], mx.inputs[0])
    ctree.links.new(rl.outputs["Image"], mx.inputs[6])
    ctree.links.new(mx.outputs[2], go.inputs[0])
    # 해: 위에서 비스듬히
    sd = bpy.data.lights.new("sun", "SUN")
    sd.energy = sun
    sd.color = (0.75, 0.92, 1.0)
    sd.angle = math.radians(3)
    so = bpy.data.objects.new("sun", sd)
    sc.collection.objects.link(so)
    so.rotation_euler = sun_rot
    # 빛줄기: 위에서 비스듬히 내려오는 반투명 빛 판 (위는 밝고 아래로 갈수록 사라짐)
    ray = bpy.data.materials.new("ray")
    ray.use_nodes = True
    rt = ray.node_tree
    for n in list(rt.nodes):
        rt.nodes.remove(n)
    ro = rt.nodes.new("ShaderNodeOutputMaterial")
    tr = rt.nodes.new("ShaderNodeBsdfTransparent")
    emn = rt.nodes.new("ShaderNodeEmission")
    emn.inputs[0].default_value = (0.55, 0.85, 1.0, 1)
    tcr = rt.nodes.new("ShaderNodeTexCoord")
    sep = rt.nodes.new("ShaderNodeSeparateXYZ")
    rt.links.new(tcr.outputs["Generated"], sep.inputs[0])
    # 세로(z): 위 1 → 아래 0, 가로(x): 가운데가 밝고 가장자리 0
    gx = rt.nodes.new("ShaderNodeMath"); gx.operation = "PINGPONG"; gx.inputs[1].default_value = 0.5
    rt.links.new(sep.outputs["X"], gx.inputs[0])
    gxs = rt.nodes.new("ShaderNodeMath"); gxs.operation = "MULTIPLY"; gxs.inputs[1].default_value = 2.0
    rt.links.new(gx.outputs[0], gxs.inputs[0])
    gz = rt.nodes.new("ShaderNodeMath"); gz.operation = "POWER"; gz.inputs[1].default_value = 1.6
    rt.links.new(sep.outputs["Z"], gz.inputs[0])
    mul = rt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
    rt.links.new(gxs.outputs[0], mul.inputs[0]); rt.links.new(gz.outputs[0], mul.inputs[1])
    g = rt.nodes.new("ShaderNodeValue"); g.name = "raygain"; g.outputs[0].default_value = ray_gain
    mul2 = rt.nodes.new("ShaderNodeMath"); mul2.operation = "MULTIPLY"
    rt.links.new(mul.outputs[0], mul2.inputs[0]); rt.links.new(g.outputs[0], mul2.inputs[1])
    rt.links.new(mul2.outputs[0], emn.inputs[1])
    add = rt.nodes.new("ShaderNodeAddShader")
    rt.links.new(tr.outputs[0], add.inputs[0]); rt.links.new(emn.outputs[0], add.inputs[1])
    rt.links.new(add.outputs[0], ro.inputs["Surface"])
    rnd0 = random.Random(seed + 9)
    sx, sy = size
    for k in range(rays):
        x = rnd0.uniform(-14, 14)
        y = rnd0.uniform(-4, 40)
        wdt = rnd0.uniform(1.2, 4.5)
        pl = L.box(wdt, 0.01, 40, loc=(x, y, 18), mat=ray, name=f"ray{k}")
        pl.rotation_euler = (math.radians(rnd0.uniform(-14, -8)), math.radians(rnd0.uniform(-8, 8)), math.radians(rnd0.uniform(-25, 25)))
        pl.visible_shadow = False
        pl.visible_diffuse = False
        pl.visible_glossy = False
    M["rays"] = ray
    caust = None
    # 바닥 (격자 메시 높이 = floor_h)
    nx, ny = int(sx / res), int(sy / res)
    me = bpy.data.meshes.new("floor")
    vs, fs = [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            x, y = -sx / 2 + i * res, -sy * 0.3 + j * res
            vs.append((x, y, floor_h(x, y)))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            fs.append((a, a + 1, a + nx + 2, a + nx + 1))
    me.from_pydata(vs, [], fs)
    for p in me.polygons:
        p.use_smooth = True
    fl = bpy.data.objects.new("floor", me)
    sc.collection.objects.link(fl)
    sand = L.principled("sand", (0.4, 0.38, 0.32), rough=0.9)
    L.add_bump(sand, "noise", 8.0, 0.6, 0.06)
    # 물결 빛 (모래 위에 일렁이는 밝은 그물무늬)
    st = sand.node_tree
    sb = st.nodes["Principled BSDF"]
    tc2 = st.nodes.new("ShaderNodeTexCoord")
    v2 = st.nodes.new("ShaderNodeTexVoronoi")
    v2.voronoi_dimensions = "4D"
    v2.feature = "DISTANCE_TO_EDGE"
    v2.inputs["Scale"].default_value = 1.1
    ph2 = st.nodes.new("ShaderNodeValue"); ph2.name = "phase"
    nz = st.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.6; nz.inputs["Detail"].default_value = 3
    st.links.new(tc2.outputs["Object"], nz.inputs["Vector"])
    dv = st.nodes.new("ShaderNodeVectorMath"); dv.operation = "MULTIPLY_ADD"; dv.inputs[1].default_value = (0.9, 0.9, 0.9)
    st.links.new(nz.outputs["Color"], dv.inputs[0]); st.links.new(tc2.outputs["Object"], dv.inputs[2])
    st.links.new(dv.outputs[0], v2.inputs["Vector"])
    # 모래 물결 (wave 결)
    wv = st.nodes.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 0.9; wv.inputs["Distortion"].default_value = 6; wv.inputs["Detail"].default_value = 3
    st.links.new(tc2.outputs["Object"], wv.inputs["Vector"])
    bw = st.nodes.new("ShaderNodeBump"); bw.inputs["Strength"].default_value = 0.35; bw.inputs["Distance"].default_value = 0.08
    st.links.new(wv.outputs["Fac"], bw.inputs["Height"])
    old_n = [l for l in st.links if l.to_node == sb and l.to_socket.name == "Normal"]
    if old_n:
        st.links.new(old_n[0].from_socket, bw.inputs["Normal"])
    st.links.new(bw.outputs["Normal"], sb.inputs["Normal"])
    # 큰 얼룩으로 물결 빛 세기를 들쭉날쭉하게
    big = st.nodes.new("ShaderNodeTexNoise"); big.inputs["Scale"].default_value = 0.08
    st.links.new(tc2.outputs["Object"], big.inputs["Vector"])
    st.links.new(ph2.outputs[0], v2.inputs["W"])
    mr = st.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.0
    mr.inputs["From Max"].default_value = 0.03
    mr.inputs["To Min"].default_value = 1.6
    mr.inputs["To Max"].default_value = 0.0
    st.links.new(v2.outputs["Distance"], mr.inputs["Value"])
    em = st.nodes.new("ShaderNodeMath"); em.operation = "MULTIPLY"
    st.links.new(mr.outputs["Result"], em.inputs[0]); st.links.new(big.outputs["Fac"], em.inputs[1])
    em2 = st.nodes.new("ShaderNodeMath"); em2.operation = "MULTIPLY"; em2.inputs[1].default_value = 0.22
    st.links.new(em.outputs[0], em2.inputs[0]); em = em2
    sb.inputs["Emission Color"].default_value = (0.55, 0.85, 0.95, 1)
    st.links.new(em.outputs[0], sb.inputs["Emission Strength"])
    fl.data.materials.append(sand)
    M["sand"] = sand
    # 바위 몇 개
    rnd = random.Random(seed)
    rock = L.add_bump(L.principled("rock", (0.16, 0.17, 0.16), rough=0.8), "noise", 3.0, 0.8, 0.12)
    for k in range(18):
        x, y = rnd.uniform(-sx * 0.45, sx * 0.45), rnd.uniform(-sy * 0.2, sy * 0.95)
        if abs(x) < 4:
            continue
        r = rnd.uniform(0.4, 2.2)
        ob = L.sphere(r, loc=(x, y, floor_h(x, y) - r * 0.3), scale=(1, rnd.uniform(0.7, 1.2), rnd.uniform(0.45, 0.8)), mat=rock, name=f"rock{k}", seg=24)
        ob.rotation_euler = (0, 0, rnd.uniform(0, 3))
        d = ob.modifiers.new("d", "DISPLACE")
        tx = bpy.data.textures.new(f"rt{k}", "CLOUDS")
        tx.noise_scale = 0.6
        d.texture = tx
        d.strength = r * 0.35
    # 바다눈 (떠다니는 작은 입자)
    snow = L.principled("snow", (0.8, 0.9, 0.95), rough=0.6, emit=(0.6, 0.85, 1.0), estr=0.6)
    M["snow"] = []
    for k in range(160):
        p = Vector((rnd.uniform(-sx * 0.4, sx * 0.4), rnd.uniform(-sy * 0.25, sy * 0.8), rnd.uniform(0.5, 18)))
        ob = L.sphere(rnd.uniform(0.02, 0.06), loc=p, mat=snow, name=f"snow{k}", seg=8)
        M["snow"].append((ob, p.copy(), rnd.uniform(0, 6.28)))
    M["phase_mats"] = [sand]
    M["cable"] = L.add_bump(L.principled("cable_pe", (0.025, 0.027, 0.03), rough=0.32, coat=0.4, coat_rough=0.2), "noise", 40, 0.15, 0.01)
    M["steel"] = L.add_bump(L.principled("steel", (0.6, 0.62, 0.64), rough=0.3, metal=1.0), "lines", 30, 0.1, 0.004)
    M["rust"] = L.add_bump(L.principled("rust", (0.22, 0.12, 0.07), rough=0.75, metal=0.4), "noise", 6, 0.7, 0.05)
    return M


def tick(M, f):
    """프레임마다: 물결 빛·수면 무늬 흐름, 바다눈 떠다님."""
    for m in M["phase_mats"]:
        m.node_tree.nodes["phase"].outputs[0].default_value = f * 0.012
    for ob, p, ph in M["snow"]:
        ob.location = p + Vector((0.4 * math.sin(f / 50 + ph), 0.3 * math.cos(f / 60 + ph), -f * 0.006 + 0.3 * math.sin(f / 35 + ph)))


def cable_points(x_of_y, y0, y1, n=60, r=0.12, lift=None):
    """바닥을 따라 누운 케이블 점들. lift(y) → 추가 높이 (닻·갈고리로 들어 올릴 때)."""
    pts = []
    for k in range(n):
        y = y0 + (y1 - y0) * k / (n - 1)
        x = x_of_y(y)
        z = floor_h(x, y) + r * 0.85 + (lift(y) if lift else 0.0)
        pts.append((x, y, z))
    return pts


def set_points(ob, pts):
    for bp, p in zip(ob.data.splines[0].bezier_points, pts):
        bp.co = p
