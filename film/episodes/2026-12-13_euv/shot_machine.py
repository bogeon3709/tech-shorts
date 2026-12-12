"""클린룸 속 거대한 노광장비 (특정 회사 모양·로고 아님, 일반화): 노란 조명 클린룸, 구멍 뚫린 바닥 타일, 천장 필터 패널.
버스만 한 흰색 본체(패널 이음매, 환기구, 상태 표시등, 작은 창 너머 보랏빛), 한쪽 끝에 둥근 광원 모듈, 아래 배관.
카메라가 낮게 옆을 따라 미끄러지다 올라가며 전체를 보여 줌. 사람 크기 문(2m)으로 크기감. 0~239."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import bpy
from mathutils import Vector
from film import lib3d as L

ANCHORS = ["a_machine", "a_window", "a_source"]


def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def build(s):
    L.reset(1080, 1920)
    _c = bpy.context.scene.cycles
    _c.max_bounces = 5; _c.glossy_bounces = 3; _c.diffuse_bounces = 2; _c.transmission_bounces = 2; _c.transparent_max_bounces = 4
    L.world("studio_small_09", strength=0.05, rot=1.0, bg=(0.02, 0.018, 0.01))
    rnd = random.Random(2)
    # 바닥: 구멍 타일 (체커 + 점 패턴)
    fl = bpy.data.materials.new("floor"); fl.use_nodes = True
    nt = fl.node_tree; pb = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick"); br.inputs["Scale"].default_value = 0.5; br.offset = 0.0
    br.inputs["Mortar Size"].default_value = 0.01
    br.inputs["Color1"].default_value = (0.32, 0.33, 0.35, 1); br.inputs["Color2"].default_value = (0.28, 0.29, 0.31, 1)
    br.inputs["Mortar"].default_value = (0.12, 0.12, 0.13, 1)
    br.inputs["Brick Width"].default_value = 1.2; br.inputs["Row Height"].default_value = 0.6
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
    dots = nt.nodes.new("ShaderNodeTexVoronoi"); dots.inputs["Scale"].default_value = 30.0; dots.voronoi_dimensions = "2D"
    nt.links.new(tc.outputs["Object"], dots.inputs["Vector"])
    lt = nt.nodes.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = 0.12
    nt.links.new(dots.outputs["Distance"], lt.inputs[0])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[7].default_value = (0.06, 0.06, 0.065, 1)
    nt.links.new(lt.outputs[0], mx.inputs[0]); nt.links.new(br.outputs["Color"], mx.inputs[6])
    nt.links.new(mx.outputs[2], pb.inputs["Base Color"])
    pb.inputs["Roughness"].default_value = 0.16; pb.inputs["Metallic"].default_value = 0.5
    L.box(80, 60, 0.1, loc=(0, 0, -0.05), mat=fl, name="floor")
    # 천장 필터 패널 (노란 빛)
    yel = L.glow("ffu", (1.0, 0.76, 0.32), 1.1)
    grid = L.principled("grid", (0.4, 0.4, 0.42), rough=0.4, metal=0.5)
    L.box(80, 60, 0.1, loc=(0, 0, 7.05), mat=grid, name="ceil")
    for i in range(-10, 11):
        for j in range(-6, 7):
            L.box(1.7, 1.1, 0.03, loc=(i * 2.0, j * 1.4, 6.98), mat=yel, name=f"ffu{i}_{j}")
    sun = L.area("fill", (0, -6, 6.5), (0, 0, 0), 400, 12, (1.0, 0.8, 0.45))
    try:
        bpy.context.scene.view_settings.look = "AgX - Punchy"
    except Exception:
        pass
    # 벽 + 문 (크기 기준)
    wallm = L.principled("wallm", (0.75, 0.74, 0.7), rough=0.5)
    L.box(80, 0.2, 7, loc=(0, 9, 3.5), mat=wallm, name="wallb")
    L.box(1.0, 0.25, 2.1, loc=(-9, 8.9, 1.05), mat=L.principled("door", (0.35, 0.37, 0.4), rough=0.3, metal=0.6), name="door")
    # 본체 (흰 패널)
    white = L.add_bump(L.principled("panel", (0.86, 0.87, 0.88), rough=0.3, coat=0.3, coat_rough=0.2), "noise", 3, 0.05, 0.002)
    seam = L.principled("seam", (0.12, 0.13, 0.14), rough=0.5)
    blue = L.glow("led", (0.3, 0.6, 1.0), 8.0)
    grn = L.glow("ledg", (0.3, 1.0, 0.5), 6.0)
    purp = L.glow("win", (0.65, 0.4, 1.0), 6.0)
    mac = L.empty("machine")
    blocks = [(-4.5, 0, 3.4, 4.0, 3.2), (-0.5, 0, 4.0, 4.0, 3.6), (3.2, 0, 3.4, 3.6, 3.0), (6.0, 0, 2.2, 3.2, 2.4)]
    for k, (x, y, w, d, h) in enumerate(blocks):
        L.box(w, d, h, loc=(x, y, h / 2 + 0.25), bevel=0.06, mat=white, parent=mac, name=f"blk{k}")
        # 패널 이음매 (세로 줄)
        for q in range(1, int(w / 0.9)):
            L.box(0.02, d + 0.01, h - 0.3, loc=(x - w / 2 + q * 0.9, y, h / 2 + 0.25), mat=seam, parent=mac, name=f"sm{k}_{q}")
        # 상태 표시등 띠
        L.box(w * 0.6, 0.02, 0.05, loc=(x, y - d / 2 - 0.01, h + 0.05), mat=(blue if k % 2 == 0 else grn), parent=mac, name=f"led{k}")
        # 환기구
        for q in range(6):
            L.box(w * 0.5, 0.03, 0.03, loc=(x, y - d / 2 - 0.01, 0.6 + q * 0.09), mat=seam, parent=mac, name=f"vent{k}_{q}")
    dark = L.principled("dark", (0.07, 0.075, 0.085), rough=0.35, metal=0.4)
    for k, (x, y, w, d, h) in enumerate(blocks):
        L.box(w + 0.02, d + 0.02, 0.35, loc=(x, y, 0.42), bevel=0.03, mat=dark, parent=mac, name=f"base{k}")
        L.box(w * 0.85, d * 0.7, 0.35, loc=(x, y, h + 0.25 + 0.18), bevel=0.03, mat=dark, parent=mac, name=f"top{k}")
    # 위쪽 덕트·배관
    dm = L.principled("dm", (0.65, 0.66, 0.68), rough=0.25, metal=1.0)
    for k, (x, h) in enumerate([(-8.0, 3.7), (-4.5, 3.8), (-0.5, 4.3), (3.2, 3.7)]):
        L.cyl(0.22, 7.0 - h, loc=(x + 0.6, 0.6, h + (7.0 - h) / 2), verts=32, mat=dm, name=f"duct{k}")
        L.cyl(0.3, 0.12, loc=(x + 0.6, 0.6, h + 0.06), verts=32, mat=dark, name=f"dfl{k}")
    # 옆 계단식 작업대 + 난간 (사람 크기 기준, 난간 높이 1m)
    rail = L.principled("rail", (0.95, 0.75, 0.1), rough=0.35, metal=0.3)
    L.box(6.0, 1.0, 0.08, loc=(1.5, -2.8, 1.2), mat=dark, name="deck")
    for x in (-1.4, 0.0, 1.5, 3.0, 4.4):
        L.box(0.05, 0.05, 1.0, loc=(x, -3.28, 1.7), mat=rail, name="post")
    L.box(5.9, 0.05, 0.05, loc=(1.5, -3.28, 2.2), mat=rail, name="rtop")
    L.box(5.9, 0.05, 0.05, loc=(1.5, -3.28, 1.7), mat=rail, name="rmid")
    for q in range(6):
        L.box(0.3, 1.0, 0.06, loc=(-1.8 - q * 0.3, -2.8, 1.2 - q * 0.2), mat=dark, name=f"step{q}")
    # 작은 창 (안쪽 보랏빛)
    L.box(1.0, 0.04, 0.6, loc=(-0.5, -2.02, 2.6), bevel=0.05, mat=purp, parent=mac, name="window")
    # 광원 모듈 (둥근 통) — 왼쪽 끝 뒤
    L.cyl(1.6, 3.4, loc=(-8.0, 0.5, 2.0), rot=(0, 0, 0), verts=96, bevel=0.08, mat=white, parent=mac, name="source")
    L.cyl(1.62, 0.12, loc=(-8.0, 0.5, 3.0), verts=96, mat=seam, parent=mac, name="srcband")
    L.cyl(1.62, 0.05, loc=(-8.0, 0.5, 1.2), verts=96, mat=blue, parent=mac, name="srcled")
    # 배관·케이블 (바닥 따라)
    pipe = L.principled("pipe", (0.7, 0.71, 0.73), rough=0.2, metal=1.0)
    for k in range(5):
        L.curve_tube([(-8 + 0.3 * k, -1.6 - 0.15 * k, 0.12), (-6, -2.6 - 0.15 * k, 0.12), (-1, -2.6 - 0.15 * k, 0.12), (2, -2.4 - 0.12 * k, 0.12)], radius=0.05, name=f"pipe{k}", mat=pipe)
    # 받침 다리
    for x in (-6, -2, 2, 6):
        for y in (-1.8, 1.8):
            L.box(0.3, 0.3, 0.25, loc=(x, y, 0.125), mat=seam, parent=mac, name="foot")
    L.empty("a_machine", loc=(0, 0, 4.2)); L.empty("a_window", loc=(-0.5, -2.05, 2.6)); L.empty("a_source", loc=(-8, 0.5, 3.8))
    cam = L.camera((-12, -9, 1.0), (-4, 0, 2), lens=24, fstop=5.6, focus=12)
    N = s["frames"]

    def update(f):
        u = f / (N - 1); e = sm(u)
        p = Vector((-12 + 16 * e, -9.5 + 1.0 * e, 0.8 + 3.8 * e))
        tgt = Vector((-5 + 6 * e, 0, 2.0 + 0.6 * e))
        L.aim(cam, p, tgt); cam.data.dof.focus_distance = (p - tgt).length
        purp.node_tree.nodes["Emission"].inputs[1].default_value = 5 + 3 * (math.sin(f * 1.3) > 0.6)
    return update
