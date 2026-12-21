"""얼음 항공모함 (훅·1장): 거친 대서양 한낮, 길이 600m 의 푸른 얼음 덩어리 배가 높은 파도를 가르며 나아감.
갑판엔 전투기 14대와 강철 함교, 옆구리엔 냉동관이 줄지어 달려 하얀 냉기를 뿜음. 뱃머리엔 물보라.
낮은 해가 구름 사이로 비쳐 얼음이 반짝임(반투명 푸른빛). 카메라: 파도 바로 위에서 뱃머리로 돌진 → 배 옆을 따라 → 위로 솟아 갑판 전체. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm
from film import lib3d as L
from mathutils import Vector
import bpy

ANCHORS = []
LEN, WID, FB = 600.0, 92.0, 22.0


def build(s):
    P.reset(s)
    P.look(exposure=0.1, bloom=0.5)
    bpy.context.scene.cycles.volume_bounces = 2
    F = 720
    rnd = random.Random(43)
    w, _ = P.day_sky(elev=14, rot=70, strength=0.09, haze=1.6)
    sdir = Vector((-0.75, -0.55, -0.3)).normalized()
    P.sun(direction=sdir, energy=6.0, angle=1.2, color=(1.0, 0.92, 0.8))
    sea, ocm = P.storm_ocean(size=200, repeat=12, res=13, wave=2.2, chop=0.9, wind=20.0)
    # 배: 얼음 덩어리 (모서리 울퉁불퉁)
    ice = P.ice_mat("ice", tint=(0.3, 0.6, 0.85), k=0.02)
    hull = P.ship_hull(LEN, WID, 62, ice.m, "hull", z0=FB - 60)
    sub = hull.modifiers.new("ss", "SUBSURF"); sub.levels = 3; sub.render_levels = 3; sub.subdivision_type = "SIMPLE"
    tx = bpy.data.textures.new("hullnz", "CLOUDS"); tx.noise_scale = 18.0
    dm = hull.modifiers.new("dp", "DISPLACE"); dm.texture = tx; dm.strength = 3.5
    bv = hull.modifiers.new("bv", "BEVEL"); bv.width = 6; bv.segments = 4
    hull.modifiers.move(2, 0)
    for pl in hull.data.polygons: pl.use_smooth = True
    # 갑판 (조금 어두운 다진 얼음 + 활주로 줄)
    dk = P.NT("deck")
    tc = dk.n("ShaderNodeTexCoord"); sep = dk.n("ShaderNodeSeparateXYZ"); dk.l(tc.outputs["Object"], sep.inputs[0])
    nz = dk.n("ShaderNodeTexNoise", Scale=30.0, Detail=6.0); dk.l(tc.outputs["Object"], nz.inputs["Vector"])
    line = dk.mr(dk.math("ABSOLUTE", sep.outputs["X"]), 0.6, 0.9, 1.0, 0.0)
    dash = dk.mr(dk.math("SINE", dk.math("MULTIPLY", sep.outputs["Y"], 0.12)), -0.2, 0.2, 0.0, 1.0)
    mk = dk.math("MULTIPLY", line, dash)
    c1 = dk.n("ShaderNodeMix", _data_type="RGBA"); dk.l(nz.outputs["Fac"], c1.inputs[0])
    c1.inputs[6].default_value = (0.55, 0.62, 0.68, 1); c1.inputs[7].default_value = (0.72, 0.78, 0.82, 1)
    c2 = dk.n("ShaderNodeMix", _data_type="RGBA"); dk.l(mk, c2.inputs[0]); dk.l(c1.outputs[2], c2.inputs[6]); c2.inputs[7].default_value = (0.95, 0.85, 0.3, 1)
    pb = dk.n("ShaderNodeBsdfPrincipled", Roughness=0.35); dk.l(c2.outputs[2], pb.inputs["Base Color"]); dk.l(pb.outputs[0], dk.out.inputs[0])
    deck = L.box(WID - 14, LEN - 160, 0.5, loc=(0, -30, FB + 2.3), mat=dk.m, name="deck")
    # 함교 (강철 + 얼음)
    steel = L.principled("steel", (0.3, 0.32, 0.34), metal=0.8, rough=0.35)
    L.box(14, 70, 22, loc=(WID / 2 - 12, -40, FB + 11), mat=ice.m, name="island")
    L.box(10, 30, 10, loc=(WID / 2 - 12, -45, FB + 27), mat=steel, name="bridge")
    L.cyl(2.5, 24, loc=(WID / 2 - 12, -30, FB + 40), mat=steel, name="mast", verts=16)
    L.box(10, 0.6, 4, loc=(WID / 2 - 12, -30, FB + 50), mat=steel, name="radar")
    # 전투기 14대
    for k in range(14):
        r = P.fighter(L.principled(f"fm{k}", (0.22, 0.26, 0.2), metal=0.4, rough=0.45), f"f{k}", 1.6)
        r.location = (-30 + (k % 4) * 18, 40 + (k // 4) * 26, FB + 4.0)
        r.rotation_euler = (0, 0, math.radians(rnd.uniform(-8, 8)))
    # 냉동관 (옆구리) + 냉기
    pipe = L.principled("pipe", (0.5, 0.52, 0.55), metal=0.9, rough=0.25)
    frost = []
    for side in (-1, 1):
        for k in range(17):
            y = -LEN / 2 + 40 + k * 26
            L.cyl(1.6, 26, loc=(side * (WID / 2 + 1.5), y, FB - 6), rot=(math.pi / 2, 0, 0), mat=pipe, name="duct", verts=16)
            L.box(4, 4, 4, loc=(side * (WID / 2 + 2.5), y, FB - 6), mat=steel, name="pump")
        for k in range(6):
            fv = P.cloud_volume(f"frost{side}{k}", density=0.02, scale=2.0, dark=0.0, aniso=0.6)
            o = L.sphere(1.0, loc=(side * (WID / 2 + 8), -200 + k * 80, FB - 4), mat=fv.m, name="frost", seg=16)
            o.scale = (14, 26, 9)
            frost.append((o, fv))
    # 물보라 (뱃머리 하얀 알갱이)
    spm = L.principled("spray", (0.95, 0.97, 1.0), rough=0.3)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.0)
    sp = bpy.context.object; sp.data.materials.append(spm); sp.hide_render = True
    spray = []
    for k in range(2500):
        o = bpy.data.objects.new("s", sp.data); bpy.context.collection.objects.link(o)
        o.scale = (rnd.uniform(0.04, 0.16),) * 3; o.visible_shadow = False
        spray.append((o, rnd.uniform(0, 1), rnd.uniform(-1, 1), rnd.uniform(0.6, 1.4)))
    sprayv = P.cloud_volume("sprayv", density=0.03, scale=2.2, dark=0.0, aniso=0.6)
    sv = L.sphere(1.0, loc=(0, LEN / 2 - 5, 6), mat=sprayv.m, name="sprayv", seg=16); sv.scale = (60, 30, 16)
    # 구름 (멀리 큰 뭉게구름 몇 덩이)
    for k in range(12):
        cv = P.cloud_volume(f"cl{k}", density=0.003, scale=1.4, dark=0.0, aniso=0.0)
        a = math.radians(k * 30 + rnd.uniform(-8, 8))
        o = L.sphere(1.0, loc=(math.cos(a) * 6000, math.sin(a) * 6000, 1600 + rnd.uniform(0, 500)), mat=cv.m, name="cloud", seg=16)
        o.scale = (rnd.uniform(1800, 2800), rnd.uniform(1400, 2000), rnd.uniform(700, 1000))
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=30)
    cam.data.clip_end = 120000
    P.portrait_lens(cam, s, 0.72)
    ship_speed = 0.35

    def update(f):
        t = f / (F - 1)
        ocm.time = f / 24.0
        bob = 1.2 * math.sin(f * 0.035)
        pitch = 0.004 * math.sin(f * 0.03)
        for o in (hull, deck):
            o.rotation_euler.x = pitch
        for o, fv in frost:
            fv.t.nodes["mp"].inputs["Location"].default_value = (0, -f * 0.01, f * 0.004)
        sprayv.t.nodes["mp"].inputs["Location"].default_value = (f * 0.006, 0, f * 0.008)
        for o, ph, dx, v in spray:
            u = (f * 0.012 * v + ph) % 1.0
            side = 1 if dx > 0 else -1
            o.location = (side * (4 + 40 * u) + dx * 4, LEN / 2 - 8 + 10 * u, 1 + 30 * u * (1 - u) * 2.2 * v)
        u1 = sm(t / 0.35)
        u2 = sm((t - 0.3) / 0.7)
        # 1단: 파도 위 낮게 뱃머리 정면으로 돌진
        p1 = Vector((150 - 60 * u1, LEN / 2 + 190 - 110 * u1, 8 + 6 * u1))
        tg1 = Vector((0, LEN / 2 - 120, FB))
        # 2단: 배 옆을 따라 뒤로 → 위로 솟음
        p2 = Vector((WID / 2 + 120 - 30 * u2, LEN / 2 + 60 - 520 * u2, 14 + 260 * u2))
        tg2 = Vector((0, LEN / 2 - 200 * u2 - 100, FB + 10 - 10 * u2))
        k = sm((t - 0.3) / 0.12)
        cp = p1.lerp(p2, k) + Vector((0, 0, 0.6 * math.sin(f * 0.07)))
        tg = tg1.lerp(tg2, k)
        L.aim(cam, cp, tg)
    return lambda f: update(f * 719.0 / max(1, s["frames"] - 1))
