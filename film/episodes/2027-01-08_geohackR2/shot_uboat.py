"""물속 잠수함 (1장): 푸른 대서양 물속, 위로 빛 기둥이 쏟아지고 물 위엔 수송선 세 척의 검은 배 밑바닥이 보임.
앞쪽에 2차대전 잠수함(표식 없음)이 천천히 떠오르며 다가감. 200 에 뱃머리에서 어뢰 발사 — 거품 꼬리를 끌며 수송선 쪽으로.
540 에 배 밑에서 폭발(주황 번쩍임 + 거품 덩어리 솟음). 카메라: 잠수함 옆에서 → 어뢰를 따라 위로. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm
from film import lib3d as L
from mathutils import Vector
import bpy

ANCHORS = []
FIRE, BOOM = 200, 540
DEPTH = -45.0


def build(s):
    P.reset(s)
    P.look(exposure=0.6, bloom=0.8)
    bpy.context.scene.cycles.volume_bounces = 1
    F = 720
    rnd = random.Random(11)
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.0, 0.03, 0.05, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
    # 물 부피 (아주 크게)
    vm = bpy.data.materials.new("water"); vm.use_nodes = True; vn = vm.node_tree.nodes; vn.clear()
    out = vn.new("ShaderNodeOutputMaterial"); pv = vn.new("ShaderNodeVolumePrincipled")
    pv.inputs["Color"].default_value = (0.12, 0.5, 0.6, 1); pv.inputs["Density"].default_value = 0.008
    pv.inputs["Absorption Color"].default_value = (0.05, 0.35, 0.5, 1); pv.inputs["Anisotropy"].default_value = 0.6
    vm.node_tree.links.new(pv.outputs[0], out.inputs["Volume"])
    vol = L.box(6000, 6000, 600, loc=(0, 0, -300), mat=vm, name="watervol"); vol.visible_shadow = False
    # 수면 (아래에서 보이는 밝은 물결, 빛은 막지 않음)
    sf = P.NT("surface")
    tc = sf.n("ShaderNodeTexCoord")
    mp = sf.n("ShaderNodeMapping", "mp"); sf.l(tc.outputs["Object"], mp.inputs[0])
    vo = sf.n("ShaderNodeTexVoronoi", Scale=0.08); vo.feature = "SMOOTH_F1"; sf.l(mp.outputs[0], vo.inputs["Vector"])
    lt = sf.mr(vo.outputs["Distance"], 0.0, 0.6, 3.5, 0.6)
    em = sf.n("ShaderNodeEmission", Color=(0.6, 0.9, 1.0, 1)); sf.l(lt, em.inputs["Strength"])
    sf.l(em.outputs[0], sf.out.inputs[0])
    srf = L.box(6000, 6000, 0.1, loc=(0, 0, 0.0), mat=sf.m, name="surface")
    srf.visible_shadow = False; srf.visible_diffuse = False; srf.visible_glossy = False
    P.sun(direction=Vector((0.25, 0.15, -1)).normalized(), energy=3.0, angle=2.0, color=(0.85, 0.95, 1.0))
    # 빛 기둥 (가짜 갓레이: 길쭉한 원통, 아래로 갈수록 흐려지는 더하기 빛)
    rays = []
    for k in range(26):
        rm = P.NT(f"ray{k}")
        tcr = rm.n("ShaderNodeTexCoord"); sp = rm.n("ShaderNodeSeparateXYZ"); rm.l(tcr.outputs["Generated"], sp.inputs[0])
        fade = rm.mr(sp.outputs["Z"], 0.0, 1.0, 0.0, 1.0)
        st = rm.n("ShaderNodeMath", "st", _operation="MULTIPLY"); st.inputs[1].default_value = rnd.uniform(0.06, 0.16); rm.l(fade, st.inputs[0])
        emr = rm.n("ShaderNodeEmission", Color=(0.7, 0.95, 1.0, 1)); rm.l(st.outputs[0], emr.inputs["Strength"])
        tr = rm.n("ShaderNodeBsdfTransparent"); ad = rm.n("ShaderNodeAddShader"); rm.l(emr.outputs[0], ad.inputs[0]); rm.l(tr.outputs[0], ad.inputs[1])
        rm.l(ad.outputs[0], rm.out.inputs[0])
        x, y = rnd.uniform(-120, 160), rnd.uniform(-60, 260)
        r = L.cyl(rnd.uniform(1.5, 5), 90, loc=(x, y, -45), rot=(0.12, -0.2, 0), mat=rm.m, name="ray", verts=16)
        r.visible_shadow = False
        rays.append((r, rm, rnd.uniform(0, 6)))
    # 수송선 세 척 (물 위, 배 밑만 보임)
    ships = []
    for k, (x, y) in enumerate(((-40, 260), (60, 330), (150, 230))):
        sh = P.cargo_ship(name=f"ship{k}", L_=130)
        sh.location = (x, y, 3); sh.rotation_euler = (0, 0, math.radians(88))
        ships.append(sh)
    target = ships[1]
    # 잠수함
    steel = L.principled("ub", (0.07, 0.08, 0.08), metal=0.7, rough=0.45)
    L.add_bump(steel, "noise", 2.0, 0.2, 0.05)
    ub = L.empty("ub")
    hull = L.cyl(3.2, 66, rot=(math.pi / 2, 0, 0), mat=steel, name="uhull", verts=48); hull.parent = ub; hull.scale = (1, 1, 1)
    for sgn in (1, -1):
        cap = L.sphere(3.2, loc=(0, sgn * 33, 0), mat=steel, name="cap", seg=32); cap.scale = (1, 2.6, 1); cap.parent = ub
    tower = L.box(3.2, 9, 5.5, loc=(0, 4, 5.2), mat=steel, name="tower", bevel=0.8); tower.parent = ub
    L.box(5.6, 50, 0.4, loc=(0, 0, 3.0), mat=steel, name="udeck").parent = ub
    L.cyl(0.25, 6, loc=(0, 12, 4.2), rot=(math.pi / 2, 0, 0), mat=steel, name="gun", verts=12).parent = ub
    L.cyl(0.25, 5, loc=(0, 4, 9.5), mat=steel, name="peri", verts=12).parent = ub
    for sgn in (-1, 1):
        L.box(0.3, 4, 1.6, loc=(sgn * 3.3, -30, 0), mat=steel, name="plane").parent = ub
    ub.location = (0, 0, DEPTH); ub.rotation_euler = (0, 0, math.radians(18))
    # 어뢰 + 거품
    torp = L.cyl(0.27, 7, rot=(math.pi / 2, 0, 0), mat=L.principled("tp", (0.35, 0.36, 0.34), metal=0.8, rough=0.3), name="torp", verts=24)
    bub_m = L.principled("bub", (0.9, 0.97, 1.0), rough=0.05)
    bub_m.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 0.6
    bub_m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (0.6, 0.9, 1.0, 1)
    bub_m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.4
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.0)
    bp = bpy.context.object; bp.data.materials.append(bub_m); bp.hide_render = True
    trail = []
    for k in range(700):
        o = bpy.data.objects.new("b", bp.data); bpy.context.collection.objects.link(o)
        o.visible_shadow = False
        trail.append((o, rnd.uniform(0, 1), Vector((rnd.uniform(-0.6, 0.6), rnd.uniform(-0.6, 0.6), rnd.uniform(-0.6, 0.6))), rnd.uniform(0.03, 0.12)))
    boom = []
    for k in range(500):
        o = bpy.data.objects.new("bb", bp.data); bpy.context.collection.objects.link(o)
        o.visible_shadow = False
        boom.append((o, Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), abs(rnd.gauss(0, 1)))).normalized() * rnd.uniform(4, 22), rnd.uniform(0.15, 0.8)))
    fb = P.fireball_mat("boomfire", 0.0)
    core = L.sphere(1.0, mat=fb.m, name="core", seg=32); core.hide_render = True; core.visible_shadow = False
    flash = P.point("flash", (0, 0, 0), 0, (1.0, 0.6, 0.3), r=6)
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=28, fstop=5.6, focus=40)
    cam.data.clip_end = 5000
    P.portrait_lens(cam, s, 0.75)
    fwd = Vector((math.sin(-math.radians(18)), math.cos(math.radians(18)), 0))
    start = Vector((0, 0, DEPTH)) + fwd * 38
    tgt = target.location + Vector((0, 0, -9))

    def torp_pos(f):
        u = sm((f - FIRE) / (BOOM - FIRE)) if f < BOOM else 1.0
        u = (f - FIRE) / (BOOM - FIRE)
        u = max(0.0, min(1.0, u))
        mid = start + fwd * 120 + Vector((0, 0, 8))
        a = start.lerp(mid, u); b = mid.lerp(tgt, u)
        return a.lerp(b, u), (b - a).normalized() if (b - a).length > 1e-6 else fwd

    def update(f):
        t = f / (F - 1)
        sf.t.nodes["mp"].inputs["Location"].default_value = (f * 0.05, f * 0.03, 0)
        for r, rm, ph in rays:
            rm.t.nodes["st"].inputs[1].default_value = 0.05 * (0.6 + 0.4 * math.sin(f * 0.03 + ph))
        ub.location = start - fwd * 38 + fwd * (f * 0.03) + Vector((0, 0, 2 * sm(t)))
        tp, td = torp_pos(f)
        torp.hide_render = not (FIRE <= f < BOOM)
        torp.location = tp
        torp.rotation_euler = td.to_track_quat("Z", "Y").to_euler()
        for o, ph, off, r in trail:
            age = ph * 80
            ft = f - age
            if ft < FIRE or f > BOOM + 120 or ft > BOOM:
                o.hide_render = True; continue
            o.hide_render = False
            p, _ = torp_pos(ft)
            o.location = p + off * (1 + age * 0.04) + Vector((0, 0, age * 0.05))
            o.scale = (r * (1 + age * 0.01),) * 3
        e = f - BOOM
        core.hide_render = not (0 <= e < 40)
        if 0 <= e:
            core.location = tgt; core.scale = (2 + 5 * sm(e / 15),) * 3
            fb.t.nodes["em"].inputs["Strength"].default_value = 40 * math.exp(-e / 8)
            flash.location = tgt; flash.data.energy = 4e6 * math.exp(-e / 6)
        else:
            flash.data.energy = 0
        for o, v, r in boom:
            o.hide_render = e < 0
            if e >= 0:
                g = 1 - math.exp(-e / 25)
                o.location = tgt + v * g + Vector((0, 0, e * 0.06 * r))
                o.scale = (r * (0.5 + g),) * 3
        target.rotation_euler = (0.04 * sm(e / 60) if e > 0 else 0, 0, math.radians(88))
        # 카메라: 잠수함 옆 → 어뢰 따라 위로
        k = sm((t - 0.28) / 0.3)
        c1 = start + Vector((-26, -32, 4)) + fwd * (f * 0.03)
        tg1 = start + fwd * 10
        back = sm((f - BOOM) / 70)
        c2 = tp + Vector((-14, -24, 2)).lerp(Vector((-70, -110, -30)), back)
        tg2 = tp
        cp = c1.lerp(c2, k); tg = tg1.lerp(tg2, k)
        L.aim(cam, cp, tg)
        cam.data.dof.focus_distance = (cp - tg).length
    return lambda f: update(f * 719.0 / max(1, s["frames"] - 1))
