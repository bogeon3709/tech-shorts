"""하드디스크 편 공통 부품: 원판(거울 + 아주 고운 동심원 결), 축, 팔(헤드 암), 서스펜션, 슬라이더, 보이스 코일, 바닥 케이스, 플렉스 케이블.
특정 제조사 모양·로고 아님 (일반적인 3.5인치 구조를 단순화). 단위 m, 원판 중심 = 원점, 윗면 z=0."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import bpy
import bmesh
from mathutils import Vector
from film import lib3d as L

R_PL = 0.0475
PIVOT = (0.040, -0.036)
ARM_LEN = 0.0505


def platter_mat(name="platter"):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; pb = nt.nodes["Principled BSDF"]
    pb.inputs["Base Color"].default_value = (0.86, 0.87, 0.9, 1)
    pb.inputs["Metallic"].default_value = 1.0
    wave = nt.nodes.new("ShaderNodeTexWave"); wave.wave_type = "RINGS"
    wave.inputs["Scale"].default_value = 900.0; wave.inputs["Distortion"].default_value = 0.6
    wave.inputs["Detail"].default_value = 2.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / 0.1, 1 / 0.1, 1)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs[0], wave.inputs["Vector"])
    rr = nt.nodes.new("ShaderNodeMapRange"); rr.inputs[3].default_value = 0.03; rr.inputs[4].default_value = 0.09
    nt.links.new(wave.outputs["Fac"], rr.inputs[0]); nt.links.new(rr.outputs[0], pb.inputs["Roughness"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.04; bump.inputs["Distance"].default_value = 0.00002
    nt.links.new(wave.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs[0], pb.inputs["Normal"])
    try:
        pb.inputs["Anisotropic"].default_value = 0.6
    except Exception:
        pass
    return m


def extrude_poly(pts, th, z=0.0, name="poly", mat=None, parent=None, bevel=0.0):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    vs = [bm.verts.new((x, y, z)) for x, y in pts]
    f = bm.faces.new(vs)
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [e for e in r["geom"] if isinstance(e, bmesh.types.BMVert)]:
        v.co.z += th
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    if bevel:
        mod = ob.modifiers.new("bv", "BEVEL"); mod.width = bevel; mod.segments = 2; mod.limit_method = "ANGLE"
    if mat: ob.data.materials.append(mat)
    if parent: ob.parent = parent
    for p in ob.data.polygons: p.use_smooth = False
    return ob


def materials():
    M = {}
    M["platter"] = platter_mat()
    M["alu"] = L.add_bump(L.principled("alu", (0.78, 0.79, 0.82), rough=0.28, metal=1.0), "lines", 300, 0.08, 0.0002)
    M["chrome"] = L.principled("chrome", (0.92, 0.92, 0.94), rough=0.06, metal=1.0)
    M["cast"] = L.add_bump(L.principled("cast", (0.05, 0.052, 0.056), rough=0.5, metal=0.85), "noise", 900, 0.35, 0.0003)
    M["lid"] = L.add_bump(L.principled("lid", (0.62, 0.63, 0.66), rough=0.32, metal=1.0), "lines", 260, 0.1, 0.0002)
    M["plastic"] = L.principled("plastic", (0.02, 0.02, 0.022), rough=0.45)
    M["gasket"] = L.principled("gasket", (0.015, 0.015, 0.017), rough=0.7)
    M["steel"] = L.principled("steel", (0.7, 0.71, 0.74), rough=0.2, metal=1.0)
    M["ceramic"] = L.add_bump(L.principled("ceramic", (0.09, 0.075, 0.07), rough=0.32), "noise", 3000, 0.1, 0.00005)
    M["magnet"] = L.add_bump(L.principled("magnet", (0.05, 0.05, 0.055), rough=0.4, metal=0.6), "noise", 500, 0.1, 0.0002)
    M["flex"] = L.principled("flex", (0.85, 0.42, 0.08), rough=0.3, coat=0.8, coat_rough=0.1)
    M["copper"] = L.principled("copper", (0.95, 0.55, 0.35), rough=0.25, metal=1.0)
    return M


def drive(M):
    """반환: dict(platter, arm(피벗 empty), head(슬라이더 위치 empty))."""
    # 바닥 케이스 + 벽
    base = L.empty("base")
    L.box(0.147, 0.102, 0.004, loc=(0.012, -0.004, -0.009), bevel=0.002, mat=M["cast"], parent=base, name="floor")
    for (x, y, sx, sy) in [(0.012, 0.0465, 0.147, 0.004), (0.012, -0.0545, 0.147, 0.004), (-0.0595, -0.004, 0.004, 0.102), (0.0835, -0.004, 0.004, 0.102)]:
        L.box(sx, sy, 0.014, loc=(x, y, -0.002), bevel=0.0012, mat=M["cast"], parent=base, name="wall")
    # 원판 두 장(위만 보임) + 축 + 클램프
    pl = L.empty("platter")
    L.cyl(R_PL, 0.00127, loc=(0, 0, -0.000635), verts=256, mat=M["platter"], parent=pl, name="disk")
    L.cyl(R_PL, 0.00127, loc=(0, 0, -0.0045), verts=256, mat=M["platter"], parent=pl, name="disk2")
    L.cyl(0.0125, 0.0022, loc=(0, 0, 0.0011), verts=96, bevel=0.0006, mat=M["chrome"], parent=pl, name="clamp")
    L.cyl(0.0045, 0.0028, loc=(0, 0, 0.0014), verts=64, bevel=0.0004, mat=M["steel"], parent=pl, name="hub")
    for k in range(6):
        a = k / 6 * math.tau
        L.cyl(0.0011, 0.0009, loc=(0.0085 * math.cos(a), 0.0085 * math.sin(a), 0.0024), verts=24, mat=M["steel"], parent=pl, name=f"screw{k}")
    # 보이스 코일 자석 (콩팥 모양 → 둥근 판)
    L.rrect(0.03, 0.026, 0.008, 0.006, loc=(PIVOT[0] + 0.018, PIVOT[1] - 0.004, -0.004), mat=M["magnet"], parent=base, name="vcm", edge=0.0008)
    L.rrect(0.03, 0.026, 0.008, 0.001, loc=(PIVOT[0] + 0.018, PIVOT[1] - 0.004, 0.0024), mat=M["chrome"], parent=base, name="vcmtop", edge=0.0003)
    # 팔: 피벗 empty, 로컬 +X 방향이 헤드 쪽
    arm = L.empty("arm", loc=(PIVOT[0], PIVOT[1], 0.0))
    L.cyl(0.006, 0.006, loc=(0, 0, 0.0005), verts=64, bevel=0.0005, mat=M["alu"], parent=arm, name="bearing")
    L.cyl(0.0022, 0.0068, loc=(0, 0, 0.0008), verts=32, mat=M["chrome"], parent=arm, name="pivotcap")
    poly = [(-0.004, -0.0055), (0.032, -0.0028), (0.034, 0.0), (0.032, 0.0028), (-0.004, 0.0055)]
    a1 = extrude_poly(poly, 0.0011, z=0.0006, name="armbody", mat=M["alu"], parent=arm, bevel=0.0003)
    # 팔에 뚫린 구멍(가볍게) 대신 홈 표현: 얇은 어두운 판
    hole = extrude_poly([(0.008, -0.0028), (0.022, -0.0016), (0.022, 0.0016), (0.008, 0.0028)], 0.00005, z=0.00172, name="armslot", mat=M["cast"], parent=arm)
    # 코일 (팔 뒤쪽)
    coil = extrude_poly([(-0.004, -0.0055), (-0.022, -0.012), (-0.026, 0.0), (-0.022, 0.012), (-0.004, 0.0055)], 0.0014, z=0.0004, name="coil", mat=M["copper"], parent=arm, bevel=0.0004)
    # 서스펜션 (얇은 강판, 끝으로 갈수록 좁아짐)
    sus = extrude_poly([(0.033, -0.0022), (ARM_LEN, -0.0007), (ARM_LEN + 0.001, 0.0), (ARM_LEN, 0.0007), (0.033, 0.0022)], 0.00012, z=0.0009, name="susp", mat=M["steel"], parent=arm)
    sus2 = extrude_poly([(0.036, -0.0011), (ARM_LEN - 0.002, -0.00035), (ARM_LEN - 0.002, 0.00035), (0.036, 0.0011)], 0.00014, z=0.00102, name="susp_rib", mat=M["steel"], parent=arm)
    # 슬라이더 (헤드) — 실제 약 1.2 x 1.0 x 0.3 mm
    L.box(0.0012, 0.001, 0.0003, loc=(ARM_LEN - 0.0003, 0, 0.0004), mat=M["ceramic"], parent=arm, name="slider")
    head = L.empty("head", loc=(ARM_LEN - 0.0003, 0, 0.0002), parent=arm)
    # 플렉스 케이블 (팔 → 케이스 벽)
    L.curve_tube([(0.002, 0.006, 0.0012), (-0.004, 0.012, 0.002), (-0.012, 0.016, 0.001), (-0.02, 0.022, 0.0)], name="flex", mat=M["flex"], parent=arm, flat=(0.004, 0.00015))
    # 파킹 램프 (플라스틱, 원판 가장자리 옆)
    ra = math.atan2(PIVOT[1], PIVOT[0]) - 0.95
    rx, ry = (R_PL + 0.0025) * math.cos(ra), (R_PL + 0.0025) * math.sin(ra)
    L.box(0.006, 0.004, 0.003, loc=(rx, ry, 0.0006), rot=(0, 0, ra), bevel=0.0005, mat=M["plastic"], parent=base, name="ramp")
    # 둘레 나사
    for k, (x, y) in enumerate([(-0.055, 0.043), (0.079, 0.043), (-0.055, -0.051), (0.079, -0.051), (0.012, 0.043), (0.012, -0.051)]):
        L.cyl(0.0022, 0.0008, loc=(x, y, 0.0054), verts=32, bevel=0.0003, mat=M["steel"], parent=base, name=f"ps{k}")
    # 고무 가스켓 (벽 위)
    L.box(0.147, 0.002, 0.0006, loc=(0.012, 0.0465, 0.0053), mat=M["gasket"], parent=base, name="gk1")
    L.box(0.147, 0.002, 0.0006, loc=(0.012, -0.0545, 0.0053), mat=M["gasket"], parent=base, name="gk2")
    # 뚜껑 (열리는 장면용)
    lid = L.empty("lid", loc=(0.012, -0.004, 0.0062))
    L.box(0.15, 0.105, 0.0012, loc=(0, 0, 0), bevel=0.0008, mat=M["lid"], parent=lid, name="lidplate")
    L.cyl(0.016, 0.0006, loc=(-0.012, 0.004, 0.0008), verts=96, mat=M["lid"], parent=lid, name="lidbump")
    for k, (x, y) in enumerate([(-0.067, 0.047), (0.067, 0.047), (-0.067, -0.047), (0.067, -0.047), (0.0, 0.047), (0.0, -0.047), (-0.012, 0.004)]):
        L.cyl(0.0017, 0.0007, loc=(x, y, 0.0009), verts=24, mat=M["steel"], parent=lid, name=f"ls{k}")
    return {"platter": pl, "arm": arm, "head": head, "lid": lid}


def arm_angle_for_radius(r):
    """헤드가 원판 중심에서 r 거리에 오도록 하는 팔 각도 (rad, 월드 Z)."""
    px, py = PIVOT
    d = math.hypot(px, py)
    # 삼각형: 피벗-중심 거리 d, 팔 길이 a, 반지름 r
    a = ARM_LEN - 0.0003
    cosb = (d * d + a * a - r * r) / (2 * d * a)
    b = math.acos(max(-1, min(1, cosb)))
    to_center = math.atan2(-py, -px)
    return to_center + b
