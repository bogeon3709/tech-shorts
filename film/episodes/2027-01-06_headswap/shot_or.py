"""1970년 수술실 (본편): 초록 타일 벽의 어두운 수술실, 천장의 커다란 원형 수술등이 뿌연 공기 속에 빛기둥을 내리꽂음. 수술대 위엔 초록 천에
덮인 작은 형체, 옆에 혈액 펌프(돌아가는 롤러)·붉은 액체 유리병·관이 얽힘. 녹색 가운 입은 의료진 실루엣 넷이 둘러섬. 낡은 모니터에 초록 파형.
카메라: 문 쪽에서 빛기둥 사이로 천천히 밀고 들어가며 살짝 흔들림. 0~719."""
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
    P.look(exposure=0.3, bloom=0.5)
    F = 720
    rnd = random.Random(70)
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.0, 0.0, 0.0, 1)
    # 방 (초록 타일)
    tile = P.NT("tile")
    tc = tile.n("ShaderNodeTexCoord")
    br = tile.n("ShaderNodeTexBrick", Scale=6.0); br.inputs["Mortar Size"].default_value = 0.015
    br.inputs["Color1"].default_value = (0.16, 0.3, 0.26, 1); br.inputs["Color2"].default_value = (0.14, 0.27, 0.24, 1); br.inputs["Mortar"].default_value = (0.5, 0.52, 0.5, 1)
    br.inputs["Brick Width"].default_value = 0.5; br.inputs["Row Height"].default_value = 0.25
    tile.l(tc.outputs["Object"], br.inputs["Vector"])
    pb = tile.n("ShaderNodeBsdfPrincipled", Roughness=0.25); tile.l(br.outputs["Color"], pb.inputs["Base Color"])
    tile.l(pb.outputs[0], tile.out.inputs[0])
    floor = L.add_bump(L.principled("terrazzo", (0.22, 0.23, 0.22), rough=0.35), "noise", 40, 0.3, 0.002)
    L.box(9, 9, 0.05, loc=(0, 0, -0.025), mat=floor, name="floor")
    for (x, y, sx, sy) in ((0, 4.5, 9, 0.1), (0, -4.5, 9, 0.1), (4.5, 0, 0.1, 9), (-4.5, 0, 0.1, 9)):
        L.box(sx, sy, 3.6, loc=(x, y, 1.8), mat=tile.m, name="wall")
    L.box(9, 9, 0.05, loc=(0, 0, 3.6), mat=L.principled("ceil", (0.3, 0.3, 0.3), rough=0.8), name="ceiling")
    # 뿌연 공기
    haze = P.NT("haze")
    pv = haze.n("ShaderNodeVolumePrincipled", Density=0.06); pv.inputs["Anisotropy"].default_value = 0.55
    nz = haze.n("ShaderNodeTexNoise", Scale=1.2, Detail=2.0); haze.l(haze.n("ShaderNodeTexCoord").outputs["Object"], nz.inputs["Vector"])
    haze.l(haze.mr(nz.outputs["Fac"], 0.3, 0.7, 0.03, 0.09), pv.inputs["Density"])
    haze.l(pv.outputs[0], haze.out.inputs["Volume"])
    haze.m.cycles.volume_step_rate = 4.0
    hv = L.box(8.8, 8.8, 3.5, loc=(0, 0, 1.78), mat=haze.m, name="haze"); hv.visible_shadow = False
    # 수술등 (원형 반사갓 두 개) + 스포트라이트
    steel = L.principled("steel", (0.75, 0.76, 0.78), metal=1.0, rough=0.22)
    for (x, y, z) in ((0.25, 0.0, 2.35), (-0.55, 0.5, 2.5)):
        L.cyl(0.03, 3.6 - z, loc=(x, y, z + (3.6 - z) / 2), mat=steel, name="arm", verts=10)
        L.lathe([(0.0, 0.0), (0.42, 0.0), (0.38, 0.12), (0.12, 0.2), (0.0, 0.22)], name="lamphead", mat=steel, loc=(x, y, z), steps=48)
        L.cyl(0.36, 0.01, loc=(x, y, z - 0.005), mat=L.glow("lampface", (1.0, 0.97, 0.9), 5), name="lampface", verts=48)
        sp = bpy.data.lights.new("spot", "SPOT"); sp.energy = 2500; sp.spot_size = math.radians(32); sp.spot_blend = 0.4; sp.shadow_soft_size = 0.3
        so = bpy.data.objects.new("spot", sp); bpy.context.collection.objects.link(so); so.location = (x, y, z - 0.03); so.rotation_euler = (0, 0, 0)
    # 수술대 + 초록 천 (작은 형체 위)
    L.box(0.6, 1.9, 0.08, loc=(0, 0, 0.95), mat=steel, name="table")
    L.cyl(0.08, 0.9, loc=(0, 0, 0.45), mat=steel, name="pedestal", verts=16)
    drape_m = L.add_bump(L.principled("drape", (0.12, 0.28, 0.2), rough=0.9), "noise", 25, 0.6, 0.004)
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=80, y_subdivisions=160, size=1.0, location=(0, 0, 0))
    dr = bpy.context.object; dr.name = "drape"; dr.scale = (0.9, 2.1, 1)
    bpy.ops.object.transform_apply(scale=True)
    for v in dr.data.vertices:
        x, y = v.co.x, v.co.y
        bump = 0.16 * math.exp(-((x / 0.14) ** 2 + ((y - 0.1) / 0.3) ** 2)) + 0.1 * math.exp(-((x / 0.09) ** 2 + ((y - 0.48) / 0.08) ** 2))
        edge = -0.25 * max(0.0, abs(x) - 0.3) / 0.15
        v.co.z = 1.0 + bump + max(edge, -0.35) + 0.008 * math.sin(y * 40 + x * 10)
    dr.data.materials.append(drape_m); bpy.ops.object.shade_smooth()
    # 혈액 펌프 (상자 + 돌아가는 롤러) + 유리병 + 관
    dark = L.principled("cab", (0.32, 0.34, 0.33), metal=0.3, rough=0.5)
    pump = L.empty("pump", loc=(-0.9, -0.5, 0))
    L.box(0.5, 0.45, 0.9, loc=(0, 0, 0.45), mat=dark, parent=pump, name="cabinet")
    rollers = []
    for k in range(2):
        r = L.cyl(0.1, 0.05, loc=(0, 0.23, 0.65 - k * 0.25), rot=(math.pi / 2, 0, 0), mat=steel, parent=pump, name="roller", verts=24)
        L.box(0.02, 0.02, 0.16, loc=(0, 0.26, 0.65 - k * 0.25), mat=dark, parent=pump, name="roller_arm")
        rollers.append(r)
    blood = L.principled("blood", (0.35, 0.0, 0.01), rough=0.1)
    blood.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 0.4
    glass = L.principled("bottle", (0.9, 0.95, 0.95), rough=0.02); glass.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 1.0
    for k, (x, y) in enumerate(((-0.6, 0.6), (-0.7, 0.75))):
        L.cyl(0.012, 1.9, loc=(x, y, 0.95), mat=steel, name="ivpole", verts=8)
        L.cyl(0.07, 0.22, loc=(x + 0.08, y, 1.7), mat=glass, name="bottle", verts=24)
        L.cyl(0.062, 0.14, loc=(x + 0.08, y, 1.66), mat=blood, name="bloodfill", verts=24)
        L.curve_tube([(x + 0.08, y, 1.58), (x + 0.1, y - 0.2, 1.3), (-0.25, 0.4, 1.08), (-0.05, 0.45, 1.05)], radius=0.005, mat=blood, name="line")
    for k in range(3):
        L.curve_tube([(-0.9, -0.27, 0.5 + 0.1 * k), (-0.6, -0.1, 0.8 - 0.05 * k), (-0.3, 0.2 + 0.05 * k, 1.0), (-0.08, 0.42, 1.04)], radius=0.006, mat=blood, name="tube")
    # 모니터 (초록 파형은 발광 그림 대신 줄무늬 노이즈)
    crt = P.NT("crt")
    ctc = crt.n("ShaderNodeTexCoord")
    csep = crt.n("ShaderNodeSeparateXYZ"); crt.l(ctc.outputs["UV"], csep.inputs[0])
    wave = crt.n("ShaderNodeMath", "cw", _operation="ADD"); crt.l(csep.outputs["X"], wave.inputs[0]); wave.inputs[1].default_value = 0.0
    sn = crt.n("ShaderNodeMath", _operation="SINE"); crt.l(crt.math("MULTIPLY", wave.outputs[0], 40.0), sn.inputs[0])
    trace = crt.mr(crt.math("ABSOLUTE", crt.math("SUBTRACT", csep.outputs["Y"], crt.math("ADD", 0.5, crt.math("MULTIPLY", sn.outputs[0], 0.18)))), 0.0, 0.03, 1.0, 0.0)
    cem = crt.n("ShaderNodeEmission", Color=(0.2, 1.0, 0.4, 1)); crt.l(crt.math("ADD", crt.math("MULTIPLY", trace, 6.0), 0.15), cem.inputs["Strength"])
    crt.l(cem.outputs[0], crt.out.inputs[0])
    mon = L.empty("monitor", loc=(0.85, 0.6, 1.3)); mon.rotation_euler = (0, 0, math.radians(-120))
    L.box(0.42, 0.38, 0.34, loc=(0, -0.05, 0), mat=dark, parent=mon, name="crtbox")
    bpy.ops.mesh.primitive_plane_add(size=0.3, location=(0, 0.141, 0.02)); sc_ = bpy.context.object; sc_.rotation_euler = (math.pi / 2, 0, 0); sc_.parent = mon
    sc_.data.materials.append(crt.m)
    L.box(0.2, 0.6, 1.3, loc=(0.85, 0.6, 0.6), mat=dark, name="cart")
    # 기구 쟁반
    L.box(0.5, 0.35, 0.02, loc=(0.6, -0.4, 1.1), mat=steel, name="tray")
    for k in range(9):
        L.box(0.012, 0.18, 0.005, loc=(0.45 + k * 0.035, -0.4, 1.115), rot=(0, 0, rnd.uniform(-0.2, 0.2)), mat=steel, name="tool")
    # 의료진 (초록 가운 실루엣)
    gown = L.principled("gown", (0.12, 0.25, 0.2), rough=0.9)
    staff = []
    for k, (x, y, r) in enumerate(((0.55, 0.15, -math.pi / 2), (-0.55, -0.1, math.pi / 2), (0.15, 1.2, math.pi), (-0.3, -1.15, 0.0))):
        o = P.AP.person((x, y, 0), h=1.8, rot=r, mat=gown, seed=80 + k)
        cap = L.sphere(0.12, loc=(x, y, 1.73), scale=(1, 1, 0.6), mat=gown, name="cap", seg=16)
        staff.append((o, cap, rnd.uniform(0, 6)))
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=28, fstop=2.8, focus=2.5)
    P.portrait_lens(cam, s, 0.7)

    def update(f):
        t = f / (F - 1)
        crt.t.nodes["cw"].inputs[1].default_value = f * 0.01
        for k, r in enumerate(rollers):
            r.rotation_euler = (math.pi / 2, f * 0.08 * (1 if k == 0 else -1), 0)
        for o, cap, ph in staff:
            o.rotation_euler.z += 0.0  # 고정
        e = sm(t)
        cp = Vector((1.2 - 0.6 * e, -3.6 + 1.9 * e, 1.65 - 0.15 * e)) + Vector((0.01 * math.sin(f * 0.07), 0, 0.01 * math.sin(f * 0.05)))
        tg = Vector((0.0, 0.1 - 0.1 * e, 1.05 + 0.1 * math.sin(t * 3)))
        L.aim(cam, cp, tg)
        cam.data.dof.focus_distance = (cp - tg).length
    return lambda f: update(f * 719.0 / max(1, s["frames"] - 1))
