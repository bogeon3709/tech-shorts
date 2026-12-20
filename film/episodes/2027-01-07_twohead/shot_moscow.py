"""1954년 2월 모스크바 밤: 눈 덮인 거리, 오래된 석조 연구소 건물(창문 몇 개만 노랗게), 가로등 빛 기둥이 눈보라 속에 보임(부피 안개),
멀리 건물 실루엣, 굵은 눈송이가 바람에 비스듬히 내림. 카메라: 낮은 데서 천천히 올라가며 불 켜진 3층 창문으로 다가감. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm
from film import lib3d as L
from mathutils import Vector
import bpy

ANCHORS = []


def build(s):
    P.reset(s)
    P.look(exposure=0.3, bloom=0.7)
    F = 720
    rnd = random.Random(54)
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.006, 0.009, 0.018, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
    # 눈 덮인 땅 (울퉁불퉁)
    sn = P.NT("snow")
    nz = sn.n("ShaderNodeTexNoise", Scale=3.0, Detail=6.0)
    bump = sn.n("ShaderNodeBump", Strength=0.3); sn.l(nz.outputs["Fac"], bump.inputs["Height"])
    pb = sn.n("ShaderNodeBsdfPrincipled", Roughness=0.6); pb.inputs["Base Color"].default_value = (0.75, 0.8, 0.9, 1)
    pb.inputs["Subsurface Weight"].default_value = 0.2
    sn.l(bump.outputs[0], pb.inputs["Normal"]); sn.l(pb.outputs[0], sn.out.inputs[0])
    L.box(80, 80, 0.02, loc=(0, 0, -0.01), mat=sn.m, name="ground")
    # 길 (바퀴 자국 진 어두운 눈)
    L.box(5, 80, 0.01, loc=(0, 0, 0.005), mat=L.principled("road", (0.42, 0.45, 0.52), rough=0.55), name="road")
    # 연구소 건물: 4층 석조, 창문 격자
    stone = P.NT("stone")
    nz2 = stone.n("ShaderNodeTexNoise", Scale=12.0, Detail=4.0)
    cr = stone.mr(nz2.outputs["Fac"], 0.3, 0.7, 0.0, 1.0)
    mix = stone.n("ShaderNodeMix", _data_type="RGBA"); stone.l(cr, mix.inputs["Factor"])
    mix.inputs[6].default_value = (0.18, 0.15, 0.13, 1); mix.inputs[7].default_value = (0.3, 0.26, 0.22, 1)
    pb2 = stone.n("ShaderNodeBsdfPrincipled", Roughness=0.85); stone.l(mix.outputs[2], pb2.inputs["Base Color"]); stone.l(pb2.outputs[0], stone.out.inputs[0])
    bx, by = 6.0, 9.0
    L.box(1.8, 12, 7.2, loc=(bx, by, 3.6), mat=stone.m, name="lab")
    L.box(2.0, 12.4, 0.3, loc=(bx, by, 7.3), mat=stone.m, name="cornice")
    L.box(2.0, 12.4, 0.25, loc=(bx, by, 0.12), mat=stone.m, name="plinth")
    roof_snow = L.box(2.0, 12.4, 0.12, loc=(bx, by, 7.5), mat=sn.m, name="roofsnow")
    win_on = L.glow("winon", (1.0, 0.7, 0.35), 6.0)
    win_dim = L.glow("windim", (0.6, 0.45, 0.25), 0.4)
    dark = L.principled("glass", (0.02, 0.025, 0.03), rough=0.1)
    lit = {(2, 2), (2, 3), (1, 5), (3, 1), (0, 6)}
    for fl_ in range(4):
        for c in range(8):
            y = by - 5.0 + c * 1.43
            z = 1.3 + fl_ * 1.7
            m = win_on if (fl_, c) in lit else (win_dim if (fl_ + c) % 5 == 0 else dark)
            L.box(0.05, 0.75, 1.05, loc=(bx - 0.91, y, z), mat=m, name="win")
            L.box(0.12, 0.85, 0.08, loc=(bx - 0.95, y, z - 0.58), mat=sn.m, name="sill")
    # 창문 빛이 밖으로 새는 점광
    for (fl_, c) in lit:
        P.point("wl", (bx - 1.6, by - 5.0 + c * 1.43, 1.3 + fl_ * 1.7), 60, (1.0, 0.7, 0.4), 0.4)
    # 길 건너편 건물 (어두운 창, 한두 개만 켜짐)
    L.box(1.8, 30, 6.0, loc=(-6.5, 8, 3.0), mat=stone.m, name="lab2")
    L.box(2.0, 30.4, 0.12, loc=(-6.5, 8, 6.06), mat=sn.m, name="roof2")
    for fl_ in range(3):
        for c in range(14):
            m = win_on if (fl_, c) in {(1, 4), (0, 9)} else dark
            L.box(0.05, 0.75, 1.05, loc=(-5.59, -5 + c * 2.0, 1.4 + fl_ * 1.7), mat=m, name="win2")
    # 먼 건물 실루엣
    far = L.principled("far", (0.03, 0.035, 0.05), rough=0.9)
    for k in range(14):
        L.box(rnd.uniform(3, 6), rnd.uniform(3, 6), rnd.uniform(5, 14), loc=(rnd.uniform(-30, 30), rnd.uniform(22, 40), 3), mat=far, name="far")
    # 가로등 (기둥 + 등 + 아래로 비추는 스폿)
    pole = L.principled("pole", (0.03, 0.03, 0.03), metal=0.8, rough=0.4)
    lamp = L.glow("lamp", (1.0, 0.78, 0.45), 30.0)
    for k, y in enumerate((-2, 6, 14, 22)):
        x = 3.2
        L.cyl(0.05, 4.2, loc=(x, y, 2.1), mat=pole, name="pole")
        L.box(0.5, 0.06, 0.06, loc=(x - 0.25, y, 4.15), mat=pole, name="arm")
        L.sphere(0.13, loc=(x - 0.5, y, 4.0), mat=lamp, name="lamp", seg=16)
        sp = bpy.data.lights.new("sp", "SPOT"); sp.energy = 900; sp.color = (1.0, 0.75, 0.45); sp.spot_size = math.radians(70); sp.spot_blend = 0.5
        so = bpy.data.objects.new("sp", sp); bpy.context.collection.objects.link(so); so.location = (x - 0.5, y, 3.9); so.rotation_euler = (0, 0, 0)
    # 눈보라 부피 (가로등 빛 기둥이 보이게)
    vol = bpy.data.materials.new("fog"); vol.use_nodes = True
    vn = vol.node_tree.nodes; vn.clear()
    out = vn.new("ShaderNodeOutputMaterial")
    pv = vn.new("ShaderNodeVolumePrincipled"); pv.inputs["Density"].default_value = 0.035; pv.inputs["Color"].default_value = (0.8, 0.85, 1.0, 1)
    pv.inputs["Anisotropy"].default_value = 0.3
    vol.node_tree.links.new(pv.outputs[0], out.inputs["Volume"])
    fog = L.box(60, 70, 14, loc=(0, 12, 7), mat=vol, name="fog"); fog.visible_shadow = False
    # 달빛
    P.sun((0.4, -0.5, -1.0), 0.15, (0.5, 0.6, 1.0))
    # 눈송이
    flake = L.glow("flake", (0.85, 0.9, 1.0), 0.3)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.0)
    fp = bpy.context.object; fp.data.materials.append(flake); fp.hide_render = True
    flakes = []
    for k in range(3600):
        o = bpy.data.objects.new("f", fp.data); bpy.context.collection.objects.link(o)
        o.scale = (rnd.uniform(0.008, 0.022),) * 3; o.visible_shadow = False
        flakes.append((o, Vector((rnd.uniform(-4, 6), rnd.uniform(-8, 14), rnd.uniform(0, 9))), rnd.uniform(0.6, 1.4)))
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=30, fstop=4.0, focus=8)
    P.portrait_lens(cam, s, 0.7)

    def update(f):
        t = f / (F - 1)
        for o, p, v in flakes:
            z = (p.z - f * 0.012 * v) % 9.0
            o.location = (p.x + (f * 0.006 * v) % 4 - 2 + 0.1 * math.sin(f * 0.02 + p.y), p.y, z)
        u = sm(t)
        cp = Vector((-1.5 + 2.0 * u, -6.0 + 7.5 * u, 0.6 + 3.6 * u))
        tg = Vector((bx - 0.9, by - 5.0 + 2 * 1.43 + 0.4 * u, 2.8 + 1.4 * u))
        L.aim(cam, cp, tg)
        cam.data.dof.focus_distance = (cp - tg).length
    return lambda f: update(f * 719.0 / max(1, s["frames"] - 1))
