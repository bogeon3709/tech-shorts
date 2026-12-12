"""로봇 손가락 (2022 연구), 무거운 버전.
0~149: 실험실 유리 비커 속 분홍 배양액(세포 알갱이가 떠다니고 거품이 오름). 정밀 가공된 3마디 금속 손가락(관절 핀, 옆판,
힘줄 케이블) 둘레를 흐물흐물 주름진 피부막이 감싸고 있다가 점점 쪼그라들며 딱 달라붙음.
150~299: 비커가 내려가고, 액체 방울이 맺힌 피부 손가락이 마디마다 굽혔다 폄(관절 주름).
300~389: 초근접 — 베인 상처(붉은 홈, 부푼 가장자리)에 섬유 결이 보이는 콜라겐 패치가 덮이고 상처가 아물며 사라짐."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as PT
from film import lib3d as L
from mathutils import Vector
import bpy

ANCHORS = ["a_tip", "a_wound", "a_tube"]


def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def build(s):
    L.reset(1080, 1920)
    PT.setup_look()
    L.world("studio_small_09", strength=0.05, rot=1.5, bg=(0.003, 0.003, 0.005))
    rnd = random.Random(9)
    steel = PT.metal("steel", (0.66, 0.67, 0.71), 0.18)
    dark = PT.metal("dk", (0.06, 0.06, 0.07), 0.3)
    brass = L.principled("brass", (0.9, 0.7, 0.35), rough=0.25, metal=1.0)
    sk = PT.skin_mat("skin", tint=(0.92, 0.56, 0.53), wet=1.0)
    # 실험대: 어두운 매끈한 판 + 뒤쪽 흐린 실험 기구 불빛
    bench = L.principled("bench", (0.02, 0.022, 0.025), rough=0.12, coat=0.6)
    L.box(20, 20, 0.2, loc=(0, 0, -0.1), mat=bench, name="bench")
    bk = [L.glow("bk1", (0.4, 0.7, 1.0), 4.0), L.glow("bk2", (1.0, 0.6, 0.4), 3.0), L.glow("bk3", (0.6, 1.0, 0.7), 2.5)]
    for k in range(16):
        L.sphere(0.12, loc=(rnd.uniform(-6, 6), rnd.uniform(5, 9), rnd.uniform(0.5, 4)), mat=bk[k % 3], name=f"bk{k}", seg=12)
    # 받침 모터 하우징
    L.cyl(0.55, 0.5, loc=(0, 0, 0.25), verts=64, bevel=0.04, mat=dark, name="housing")
    L.cyl(0.42, 0.12, loc=(0, 0, 0.56), verts=64, bevel=0.02, mat=steel, name="flange")
    for k in range(8):
        a = k / 8 * math.tau
        L.cyl(0.035, 0.05, loc=(0.48 * math.cos(a), 0.48 * math.sin(a), 0.52), verts=16, mat=steel, name=f"bolt{k}")
    lens = [1.05, 0.78, 0.58]
    root = L.empty("root", loc=(0, 0, 0.62))
    par = root
    segs, skins = [], []
    for i, ln in enumerate(lens):
        j = L.empty(f"j{i}", loc=(0, 0, 0 if i == 0 else lens[i - 1]), parent=par)
        r = 0.2 - 0.025 * i
        # 뼈대: 홈 파인 원통 + 관절 블록 + 옆판 + 핀
        L.cyl(r * 0.78, ln - 0.14, loc=(0, 0, ln / 2), verts=48, bevel=0.02, mat=steel, parent=j, name=f"bone{i}")
        for q in range(3):
            L.cyl(r * 0.82, 0.025, loc=(0, 0, 0.2 + q * (ln - 0.4) / 2), verts=48, mat=dark, parent=j, name=f"groove{i}{q}")
        L.box(r * 1.3, r * 1.0, 0.16, loc=(0, 0, 0.0), bevel=0.02, mat=steel, parent=j, name=f"jblock{i}")
        for sx in (-1, 1):
            L.box(0.022, r * 0.8, 0.22, loc=(sx * r * 0.7, 0, 0.0), bevel=0.008, mat=dark, parent=j, name=f"side{i}{sx}")
        L.cyl(0.035, r * 1.5, loc=(0, 0, 0.0), rot=(0, math.radians(90), 0), verts=24, mat=brass, parent=j, name=f"pin{i}")
        # 힘줄 케이블 (안쪽 면)
        L.cyl(0.012, ln, loc=(0, r * 0.7, ln / 2), verts=12, mat=dark, parent=j, name=f"tendon{i}")
        # 피부: 마디를 넉넉히 덮는 둥근 관 + 흐물흐물 변위
        sko = L.cyl(r, ln + 0.08, loc=(0, 0, ln / 2), verts=96, bevel=0.07, mat=sk, parent=j, name=f"skin{i}")
        sub = sko.modifiers.new("sub", "SUBSURF"); sub.levels = 2; sub.render_levels = 2
        tex = bpy.data.textures.new(f"loose{i}", "CLOUDS"); tex.noise_scale = 0.18
        dsp = sko.modifiers.new("loose", "DISPLACE"); dsp.texture = tex; dsp.strength = 0.0; dsp.mid_level = 0.5
        skins.append((sko, dsp))
        segs.append(j); par = j
    tip = L.sphere(0.15, loc=(0, 0, lens[-1] + 0.02), mat=sk, parent=segs[-1], name="tipskin", seg=48)
    tip.scale = (1, 1, 1.2)
    # 피부 위 액체 방울
    drop_m = bpy.data.materials.new("drop"); drop_m.use_nodes = True
    dp = drop_m.node_tree.nodes["Principled BSDF"]; dp.inputs["Transmission Weight"].default_value = 1.0; dp.inputs["Roughness"].default_value = 0.0; dp.inputs["IOR"].default_value = 1.33
    drops = []
    for k in range(14):
        i = k % 3; j = segs[i]; r = 0.2 - 0.025 * i
        a = rnd.uniform(0, math.tau); z = rnd.uniform(0.1, lens[i] - 0.1)
        o = L.sphere(rnd.uniform(0.008, 0.018), loc=((r + 0.004) * math.cos(a), (r + 0.005) * math.sin(a), z), mat=drop_m, parent=j, name=f"drop{k}", seg=16)
        o.scale = (1, 1, 0.6); drops.append(o)
    # 상처: 붉은 홈 + 부푼 입술 + 콜라겐 패치(섬유 결)
    wound_m = L.principled("wound", (0.42, 0.03, 0.04), rough=0.25, coat=1.0)
    wd = L.empty("wound", loc=(0, -0.2, 0.4), parent=segs[1])
    cut = L.box(0.03, 0.04, 0.34, loc=(0, -0.005, 0), mat=wound_m, parent=wd, name="cut")
    lips = []
    for sx in (-1, 1):
        lp = L.cyl(0.018, 0.36, loc=(sx * 0.03, -0.012, 0), verts=16, mat=PT.skin_mat(f"lip{sx}", tint=(0.9, 0.42, 0.42), wet=1.0), parent=wd, name=f"lip{sx}")
        lips.append((lp, sx))
    pm = bpy.data.materials.new("patch"); pm.use_nodes = True
    nt = pm.node_tree; pb = nt.nodes["Principled BSDF"]
    pb.inputs["Base Color"].default_value = (0.96, 0.92, 0.86, 1); pb.inputs["Roughness"].default_value = 0.35
    pb.inputs["Transmission Weight"].default_value = 0.4
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 40; wv.inputs["Distortion"].default_value = 6
    bm_ = nt.nodes.new("ShaderNodeBump"); bm_.inputs["Strength"].default_value = 0.3
    nt.links.new(wv.outputs["Fac"], bm_.inputs["Height"]); nt.links.new(bm_.outputs[0], pb.inputs["Normal"])
    pb.inputs["Alpha"].default_value = 0.0
    patch = L.rrect(0.15, 0.42, 0.04, 0.008, loc=(0, -0.022, 0), mat=pm, parent=wd, name="patch", edge=0.004)
    patch.rotation_euler = (math.radians(90), 0, 0)
    # 비커 + 배양액 + 세포 알갱이 + 거품
    tube = L.empty("tube")
    glass = bpy.data.materials.new("glass"); glass.use_nodes = True
    gp = glass.node_tree.nodes["Principled BSDF"]; gp.inputs["Transmission Weight"].default_value = 1.0; gp.inputs["Roughness"].default_value = 0.01
    bpy.ops.mesh.primitive_cylinder_add(radius=0.7, depth=3.4, vertices=128, location=(0, 0, 1.75))
    gl = bpy.context.object; gl.name = "beaker"; gl.data.materials.append(glass); gl.parent = tube
    so = gl.modifiers.new("sol", "SOLIDIFY"); so.thickness = 0.04
    for p in gl.data.polygons: p.use_smooth = True
    med = bpy.data.materials.new("medium"); med.use_nodes = True
    nt = med.node_tree
    for n_ in list(nt.nodes): nt.nodes.remove(n_)
    o_ = nt.nodes.new("ShaderNodeOutputMaterial"); tr = nt.nodes.new("ShaderNodeBsdfTransparent"); em = nt.nodes.new("ShaderNodeEmission")
    gls = nt.nodes.new("ShaderNodeBsdfGlossy"); gls.inputs["Roughness"].default_value = 0.02
    fr_ = nt.nodes.new("ShaderNodeFresnel"); fr_.inputs[0].default_value = 1.33
    tr.inputs[0].default_value = (1.0, 0.72, 0.78, 1); em.inputs[0].default_value = (1.0, 0.42, 0.52, 1); em.inputs[1].default_value = 0.3
    ad = nt.nodes.new("ShaderNodeAddShader"); nt.links.new(tr.outputs[0], ad.inputs[0]); nt.links.new(em.outputs[0], ad.inputs[1])
    mx = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(fr_.outputs[0], mx.inputs[0]); nt.links.new(ad.outputs[0], mx.inputs[1]); nt.links.new(gls.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], o_.inputs[0])
    L.cyl(0.66, 3.0, loc=(0, 0, 1.6), verts=128, mat=med, parent=tube, name="liquid")
    cell_m = L.glow("cell", (1.0, 0.7, 0.75), 1.5)
    cells = []
    for k in range(90):
        a = rnd.uniform(0, math.tau); rr = rnd.uniform(0.25, 0.62)
        o = L.sphere(rnd.uniform(0.008, 0.02), loc=(rr * math.cos(a), rr * math.sin(a), rnd.uniform(0.3, 3.0)), mat=cell_m, parent=tube, name=f"cell{k}", seg=8)
        cells.append((o, a, rr, rnd.uniform(0, 6), rnd.uniform(0.3, 3.0)))
    bub_m = bpy.data.materials.new("bub"); bub_m.use_nodes = True
    bp_ = bub_m.node_tree.nodes["Principled BSDF"]; bp_.inputs["Transmission Weight"].default_value = 1.0; bp_.inputs["Roughness"].default_value = 0.0; bp_.inputs["IOR"].default_value = 1.0
    bubs = []
    for k in range(30):
        a = rnd.uniform(0, math.tau); rr = rnd.uniform(0.25, 0.6)
        o = L.sphere(rnd.uniform(0.015, 0.04), mat=bub_m, parent=tube, name=f"bub{k}", seg=16)
        bubs.append((o, a, rr, rnd.uniform(0, 1)))
    L.empty("a_tip", loc=(0, -0.2, 0.62 + sum(lens))); L.empty("a_tube", loc=(0.7, 0, 2.6))
    aw = L.empty("a_wound"); aw.parent = wd; aw.location = (0, -0.03, 0)
    L.area("key", (-2.5, -3.5, 3.5), (0, 0, 1.5), 140, 1.6, (1.0, 0.88, 0.8))
    L.area("rim", (2.8, 2.0, 2.4), (0, 0, 1.5), 120, 1.0, (0.55, 0.7, 1.0))
    L.area("back", (0, 3.5, 1.6), (0, 0, 1.5), 60, 2.5, (1.0, 0.45, 0.55))
    L.area("top", (0, 0, 6), (0, 0, 1.5), 40, 1.5, (1.0, 0.95, 0.9))
    for n_ in ("key", "rim", "back", "top"):
        bpy.data.objects[n_].visible_camera = False; bpy.data.objects[n_].visible_glossy = n_ in ("key", "rim")
    cam = L.camera((2.0, -5.0, 2.0), (0, 0, 1.5), lens=55, fstop=3.2, focus=5.4)
    N = s["frames"]

    def update(f):
        shrink = sm(f / 140.0)
        for sko, dsp in skins:
            k = 1.55 - 0.55 * shrink
            sko.scale = (k, k, 1.0 + 0.05 * (1 - shrink))
            dsp.strength = 0.14 * (1 - shrink)
            dsp.texture.noise_scale = 0.18 + 0.002 * f
        tc = 1.5 - 0.5 * shrink
        tip.scale = (tc, tc, tc * 1.2)
        for o in drops:
            o.hide_render = f < 150
        tube.location = (0, 0, -4.2 * sm((f - 150) / 50))
        for o, a, rr, ph, z0 in cells:
            o.location = (rr * math.cos(a + 0.004 * f), rr * math.sin(a + 0.004 * f), z0 + 0.06 * math.sin(f * 0.03 + ph))
        for o, a, rr, ph in bubs:
            z = 0.3 + ((f * 0.02 + ph * 3.0) % 2.8)
            o.location = (rr * math.cos(a) + 0.02 * math.sin(f * 0.2 + ph * 9), rr * math.sin(a), z)
        if 200 <= f < 300:
            b = sm(math.sin((f - 200) / 100 * math.pi * 2) * 0.5 + 0.5)
        else:
            b = 0.0
        for i, j in enumerate(segs):
            j.rotation_euler = (math.radians(-40 * b * (1 + 0.2 * i)), 0, 0)
        if f >= 300:
            u = (f - 300) / 89.0
            pb.inputs["Alpha"].default_value = 0.6 * sm((u - 0.12) * 4) * (1 - sm((u - 0.62) / 0.3))
            hc = max(0.03, 1 - sm((u - 0.35) / 0.55))
            cut.scale = (hc, 1, max(0.05, hc))
            for lp, sx in lips:
                lp.location.x = sx * (0.012 + 0.018 * hc); lp.scale = (1, 1, max(0.05, hc))
            wd.hide_render = False
        else:
            wd.hide_render = f < 250
            pb.inputs["Alpha"].default_value = 0.0
        for c in wd.children:
            c.hide_render = wd.hide_render
        if f < 300:
            u = f / 299.0; e = sm(u)
            p = Vector((2.0 - 0.9 * e, -5.0 + 1.6 * e, 2.0 + 0.1 * e))
            L.aim(cam, p, Vector((0, 0, 1.45 + 0.15 * e)))
            cam.data.lens = 55
            cam.data.dof.focus_distance = (p - Vector((0, 0, 1.5))).length
        else:
            u = (f - 300) / 89.0
            bpy.context.view_layer.update()
            wp = aw.matrix_world.translation.copy()
            p = wp + Vector((0.42 - 0.12 * u, -1.5 + 0.25 * u, 0.22 - 0.05 * u))
            L.aim(cam, p, wp)
            cam.data.lens = 65
            cam.data.dof.focus_distance = (p - wp).length
            cam.data.dof.aperture_fstop = 4.5
    return update
