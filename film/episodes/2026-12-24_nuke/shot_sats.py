"""고장 나는 인공위성 (2장): 지구 가장자리가 휘어 보이는 우주. 태양전지판으로 덮인 공 모양 통신 위성이 천천히 돌고,
뒤로 지구를 감싼 보랏빛·붉은 인공 방사선 띠가 빛남. 빛나는 입자 줄기가 끊임없이 위성을 스치고, 표면에 작은 불꽃이
튀며 깜빡이던 신호등이 점점 불규칙해지다 꺼짐. 멀리 다른 위성 하나는 빙글빙글 굴러감. 카메라: 위성 둘레를 천천히 돔. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as PT
from parts import sm
from film import lib3d as L
from mathutils import Vector
import bpy

ANCHORS = []


def build(s):
    PT.reset(s)
    PT.look(exposure=0.0, bloom=0.7)
    PT.space_world(star_strength=0.5)
    F = 720   # 장면 시간표는 720프레임 기준 — 실제 프레임 수(s["frames"])로 늘이고 줄임
    rnd = random.Random(21)
    sun_dir = Vector((-0.5, 0.35, 0.22)).normalized()
    PT.sun(direction=sun_dir, energy=4.0, angle=0.5)
    ER = 6000.0
    EC = Vector((0, 3000, -6400))
    eg, _ = PT.earth(ER, loc=EC, sun_dir=sun_dir, lights=0.35, atmo=1.5)
    eg.rotation_euler = (1.45, 0.0, 0.3)
    # 방사선 띠: 쌍극자 껍질 여러 겹 (지구 축 = 세계 Z 기울임)
    belts = []
    for k, (Lv, col) in enumerate(((1.04, (1.0, 0.3, 0.55)), (1.08, (0.75, 0.3, 1.0)), (1.12, (1.0, 0.25, 0.35)))):
        prof = []
        lmax = math.degrees(math.acos(math.sqrt(1 / Lv))) * 0.98
        for i in range(61):
            lam = -lmax + 2 * lmax * i / 60
            r = Lv * ER * math.cos(math.radians(lam)) ** 2
            prof.append((r * math.cos(math.radians(lam)), r * math.sin(math.radians(lam))))

        def balpha(nt, k=k):
            tc = nt.n("ShaderNodeTexCoord")
            nz = nt.n("ShaderNodeTexNoise", "bn", Scale=0.002 * (1 + k * 0.3), Detail=4.0, _noise_dimensions="4D"); nt.l(tc.outputs["Object"], nz.inputs["Vector"])
            lw = nt.n("ShaderNodeLayerWeight", Blend=0.8)
            return nt.math("MULTIPLY", nt.mr(nz.outputs["Fac"], 0.3, 0.75, 0.1, 1.0), nt.math("POWER", nt.math("SUBTRACT", 1.0, lw.outputs["Facing"]), 2.5))
        bm = PT.emit_alpha(f"belt{k}", col, 4.0, balpha)
        o = L.lathe(prof, name=f"belt{k}", mat=bm.m, steps=128, loc=EC)
        o.rotation_euler = (1.45, 0.0, 0.3)
        o.visible_shadow = False
        try:
            o.visible_diffuse = False; o.visible_glossy = False
        except Exception:
            pass
        belts.append(bm)
    # 공 모양 통신 위성 (태양전지 조각으로 덮임)
    sat = L.empty("telsat", loc=(0, 0, 0))
    cells = PT.NT("cells")
    tc = cells.n("ShaderNodeTexCoord")
    vo = cells.n("ShaderNodeTexVoronoi", Scale=16.0); cells.l(tc.outputs["Object"], vo.inputs["Vector"])
    vo.feature = "DISTANCE_TO_EDGE"
    edge = cells.mr(vo.outputs["Distance"], 0.0, 0.025, 1.0, 0.0)
    cc = cells.n("ShaderNodeMix", _data_type="RGBA"); cells.l(edge, cc.inputs[0])
    cc.inputs[6].default_value = (0.02, 0.05, 0.16, 1); cc.inputs[7].default_value = (0.7, 0.7, 0.72, 1)
    pb = cells.n("ShaderNodeBsdfPrincipled", Roughness=0.12, Metallic=0.3); cells.l(cc.outputs[2], pb.inputs["Base Color"])
    cells.l(pb.outputs[0], cells.out.inputs[0])
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=0.45)
    ball = bpy.context.object; ball.parent = sat; ball.data.materials.append(cells.m)
    steel0 = L.principled("st0", (0.8, 0.8, 0.82), metal=1.0, rough=0.2)
    gold = L.add_bump(L.principled("gold", (0.9, 0.65, 0.25), metal=1.0, rough=0.25), "noise", 60, 1.0, 0.002)
    L.cyl(0.458, 0.05, mat=steel0, parent=sat, name="band", verts=64)
    steel = L.principled("st", (0.75, 0.76, 0.78), metal=1.0, rough=0.25)
    for z in (0.47, -0.47):
        L.torus(0.12, 0.02, loc=(0, 0, z), mat=steel, parent=sat, name="ant")
        L.cyl(0.015, 0.25, loc=(0, 0, z * 1.15), mat=steel, parent=sat, name="mast", verts=8)
    beacon_m = L.glow("beacon", (1.0, 0.15, 0.1), 0.0)
    L.sphere(0.03, loc=(0, -0.46, 0.08), mat=beacon_m, parent=sat, name="beacon", seg=12)
    # 다른 위성 (굴러감)
    s2 = PT.satellite((-7, 14, 2.5), scale=1.2, name="sat2", seed=2)
    # 입자 줄기 (빛나는 전자들) — 길쭉한 빛줄기
    pm = L.glow("elec", (1.0, 0.5, 0.85), 10.0)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=4, radius=1.0)
    proto = bpy.context.object; proto.data.materials.append(pm); proto.hide_render = True
    streaks = []
    dirv = Vector((0.9, 0.2, 0.38)).normalized()
    for k in range(90):
        o = bpy.data.objects.new("e", proto.data); bpy.context.collection.objects.link(o)
        o.rotation_euler = dirv.to_track_quat("Z", "Y").to_euler()
        o.scale = (0.004, 0.004, rnd.uniform(0.15, 0.6))
        o.visible_shadow = False
        try:
            o.visible_diffuse = False; o.visible_glossy = False
        except Exception:
            pass
        off = Vector((rnd.uniform(-6, 6), rnd.uniform(-3, 14), rnd.uniform(-4, 4)))
        streaks.append((o, off, rnd.uniform(0.25, 0.7), rnd.uniform(0, 40)))
    # 표면 불꽃 (짧게 번쩍)
    spark_m = L.glow("spark", (1.0, 0.85, 0.6), 60.0)
    sparks = []
    for k in range(10):
        o = L.sphere(0.02, mat=spark_m, name="spark", seg=8, parent=sat); o.visible_shadow = False
        sparks.append((o, [rnd.randrange(60, 700) for _ in range(6)]))
    rim = L.area("rim", (2, 3, 1.5), (0, 0, 0), 15, 1.0, (0.8, 0.5, 1.0)); rim.visible_camera = False
    cam = L.camera((0, -3.2, 0.6), (0, 0, 0), lens=35, fstop=4.0, focus=3.2)
    cam.data.clip_end = 1e5
    PT.portrait_lens(cam, s, 0.7)

    def update(f):
        t = f / max(1, F - 1)
        a = -0.5 + 1.1 * t
        p = Vector((math.sin(a) * 3.3, -math.cos(a) * 3.3, 0.7 - 0.4 * t))
        L.aim(cam, p, Vector((0.3 + 0.4 * t, 2.0, -0.45)))
        cam.data.dof.focus_distance = p.length
        sat.rotation_euler = (0.25, 0.1, f * 0.004)
        s2.rotation_euler = (f * 0.011, f * 0.017, f * 0.007)
        for bm in belts:
            bm.t.nodes["bn"].inputs["W"].default_value = f * 0.004
        for o, off, sp, ph in streaks:
            u = ((f * sp + ph) % 40.0) - 20.0
            o.location = off + dirv * u
        # 신호등: 처음엔 일정 → 점점 불규칙 → 꺼짐
        if t < 0.35:
            on = 1.0 if (f // 20) % 2 == 0 else 0.0
        elif t < 0.75:
            on = 1.0 if math.sin(f * 0.9) * math.sin(f * 0.37) > 0.2 else 0.0
        else:
            on = 0.0
        beacon_m.node_tree.nodes["Emission"].inputs["Strength"].default_value = 40.0 * on
        for o, times in sparks:
            hit = any(0 <= f - tt < 3 for tt in times)
            o.hide_render = not hit
            if hit:
                rr = random.Random(f * 7 + times[0])
                v = Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(-1, 1))).normalized() * 0.47
                o.location = v
    return lambda f: update(f * 719.0 / max(1, s["frames"] - 1))
