"""주인공 장면: 어두운 실험실, 금속 로봇 머리 앞면을 분홍빛 살아 있는 피부(촉촉, 속비침)가 덮고 있음. 피부엔 코 볼록, 눈 오목,
입 선, 볼·입꼬리에 작은 고정점(앵커) 오목. 뒤쪽·가장자리로 금속 머리·케이블이 드러남. 표정: 0~20 무표정 → 20~60 웃음 →
150~190 풀림 → 220~260 다시 웃음. 카메라: 3/4 앞에서 천천히 다가감. 0~299."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as PT
from film import lib3d as L
from mathutils import Vector
import bpy
import bmesh

ANCHORS = ["a_mouth", "a_cheek", "a_eye", "a_metal"]


def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def g(d2, s):
    return math.exp(-d2 / (2 * s * s))


def build(s):
    L.reset(1080, 1920)
    PT.setup_look()
    L.world("studio_small_09", strength=0.04, rot=2.4, bg=(0.004, 0.003, 0.004))
    steel = PT.metal("steel", (0.5, 0.52, 0.56), 0.22)
    dark = PT.metal("darkm", (0.08, 0.085, 0.09), 0.35)
    # 금속 머리 (뒤통수·옆), 얼굴은 -Y 방향
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=96, ring_count=64, location=(0, 0.08, 0))
    head = bpy.context.object; head.name = "head"; head.scale = (0.78, 0.86, 1.02)
    for p in head.data.polygons: p.use_smooth = True
    head.data.materials.append(steel)
    # 이음매 띠·나사
    for k, z in enumerate((-0.45, 0.0, 0.45)):
        b = L.cyl(0.79 * math.sqrt(max(0.05, 1 - (z / 1.02) ** 2)), 0.03, loc=(0, 0.1, z), verts=96, mat=dark, name=f"band{k}")
        b.scale = (1.0, 1.1, 1.0)
    L.cyl(0.32, 0.9, loc=(0, 0.15, -1.25), verts=64, bevel=0.03, mat=steel, name="neck")
    for k in range(10):
        a = math.radians(-60 + k * 13)
        L.curve_tube([(0.75 * math.sin(a) * 0.95, 0.3 + 0.2 * math.cos(a), -0.6 - 0.05 * k), (0.4 * math.sin(a), 0.5, -1.3), (0.2 * math.sin(a), 0.6, -2.0)], radius=0.022, name=f"cable{k}", mat=(dark if k % 2 else L.principled(f"cab{k}", (0.6, 0.15, 0.1), rough=0.4)))
    # 얼굴 피부: 앞쪽 반구를 떼어 변형
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=160, ring_count=120, location=(0, 0, 0))
    face = bpy.context.object; face.name = "face"
    bm = bmesh.new(); bm.from_mesh(face.data)
    kill = [v for v in bm.verts if v.co.y > -0.2 or (v.co.x / 0.66) ** 2 + ((v.co.z + 0.02) / 0.82) ** 2 > 1.0]
    bmesh.ops.delete(bm, geom=kill, context="VERTS")
    # 지워진 가장자리 계단 모양 → 타원 위로 끌어다 매끈하게
    for v in bm.verts:
        if v.is_boundary:
            x, z = v.co.x, v.co.z + 0.02
            r = math.sqrt((x / 0.66) ** 2 + (z / 0.82) ** 2)
            if r > 0.5 and v.co.y < -0.25:
                v.co.x = x / r; v.co.z = z / r - 0.02
                v.co.y = -math.sqrt(max(0.0, 1 - v.co.x ** 2 - v.co.z ** 2))
    bm.to_mesh(face.data); bm.free()
    me = face.data
    sx, sy, sz = 0.8, 0.9, 1.04
    base = []
    for v in me.vertices:
        x, y, z = v.co.x * sx, v.co.y * sy, v.co.z * sz
        n = Vector((v.co.x, v.co.y, v.co.z)).normalized()
        off = 0.0
        off += 0.16 * g(x * x + (z + 0.02) ** 2 * 0.6, 0.11)          # 코
        off -= 0.07 * g((abs(x) - 0.3) ** 2 + (z - 0.25) ** 2, 0.12)  # 눈 오목
        off -= 0.05 * g((z + 0.4) ** 2, 0.018) * g(x * x, 0.2)      # 입 선
        off += 0.03 * g((z + 0.46) ** 2, 0.03) * g(x * x, 0.16)     # 아랫입술
        off += 0.04 * g((abs(x) - 0.36) ** 2 + (z + 0.15) ** 2, 0.16)  # 볼
        for ax, az in ((0.25, -0.42), (0.42, -0.1), (0.3, 0.55), (0.0, 0.7), (0.5, 0.25)):  # 앵커 오목
            off -= 0.025 * g((abs(x) - ax) ** 2 + (z - az) ** 2, 0.025)
        p = Vector((x, y, z)) + n * (0.035 + off)
        base.append(p)
        v.co = p
    face.shape_key_add(name="Basis")
    smile = face.shape_key_add(name="smile")
    for i, v in enumerate(me.vertices):
        x, y, z = base[i]
        w = g((abs(x) - 0.22) ** 2 + (z + 0.4) ** 2, 0.13)
        wc = g((abs(x) - 0.36) ** 2 + (z + 0.12) ** 2, 0.18)
        d = Vector((math.copysign(0.1, x) * w, -0.08 * wc - 0.02 * w, 0.2 * w + 0.07 * wc))
        # 입 가운데는 살짝 벌어짐
        d.z -= 0.03 * g(x * x, 0.1) * g((z + 0.42) ** 2, 0.03)
        smile.data[i].co = Vector((x, y, z)) + d
    sol = face.modifiers.new("sol", "SOLIDIFY"); sol.thickness = 0.03; sol.offset = -1
    sub = face.modifiers.new("sub", "SUBSURF"); sub.levels = 1; sub.render_levels = 1
    for p in me.polygons: p.use_smooth = True
    sk = PT.skin_mat("skin", tint=(0.93, 0.47, 0.5), wet=0.9)
    me.materials.append(sk)
    face.scale = (1.0, 1.0, 1.0)
    # 피부 가장자리 아래로 보이는 기계 (볼 옆 작은 톱니·막대)
    for sxn in (-1, 1):
        L.cyl(0.09, 0.05, loc=(sxn * 0.74, -0.35, -0.25), rot=(0, math.radians(90), 0), verts=24, mat=steel, name=f"gear{sxn}")
        L.curve_tube([(sxn * 0.55, -0.6, -0.35), (sxn * 0.75, -0.35, -0.25), (sxn * 0.8, 0.1, -0.3)], radius=0.018, name=f"rod{sxn}", mat=steel)
    # 피부 위 배양액 방울 + 뒤쪽 흐린 실험실 불빛
    import random as _r
    rnd = _r.Random(12)
    dm = bpy.data.materials.new("fdrop"); dm.use_nodes = True
    dp = dm.node_tree.nodes["Principled BSDF"]; dp.inputs["Transmission Weight"].default_value = 1.0; dp.inputs["Roughness"].default_value = 0.0; dp.inputs["IOR"].default_value = 1.33
    for k in range(40):
        x = rnd.uniform(-0.55, 0.55); z = rnd.uniform(-0.7, 0.7)
        if (x / 0.62) ** 2 + (z / 0.78) ** 2 > 0.85:
            continue
        yy = -math.sqrt(max(0.0, 1 - (x / 0.8) ** 2 - (z / 1.04) ** 2)) * 0.9 - 0.06
        o = L.sphere(rnd.uniform(0.008, 0.02), loc=(x, yy, z), mat=dm, name=f"fd{k}", seg=12)
        o.scale = (1, 0.55, 1)
        o.parent = face
    bkm = [L.glow("fb1", (0.45, 0.7, 1.0), 5.0), L.glow("fb2", (1.0, 0.6, 0.45), 4.0)]
    for k in range(18):
        L.sphere(0.06, loc=(rnd.uniform(-5, 5), rnd.uniform(3, 7), rnd.uniform(-2, 3)), mat=bkm[k % 2], name=f"fbk{k}", seg=12)
    L.empty("a_mouth", loc=(0.0, -1.0, -0.42)); L.empty("a_cheek", loc=(0.36, -0.9, -0.12)); L.empty("a_eye", loc=(0.3, -0.85, 0.25)); L.empty("a_metal", loc=(0.7, -0.1, 0.4))
    L.area("key", (-1.6, -2.6, 1.6), (0, -0.5, 0), 45, 1.2, (1.0, 0.86, 0.78))
    L.area("rim", (1.8, 0.8, 0.8), (0, 0, 0), 35, 0.8, (0.55, 0.7, 1.0))
    L.area("fill", (0.5, -2.5, -1.2), (0, -0.5, 0), 6, 1.5, (0.8, 0.85, 1.0))
    for n in ("key", "rim", "fill"):
        bpy.data.objects[n].visible_camera = False
    cam = L.camera((1.9, -5.2, 0.5), (0, -0.4, 0), lens=55, fstop=3.5, focus=5.0)
    N = s["frames"]

    def update(f):
        if f < 20:
            w = 0.0
        elif f < 60:
            w = sm((f - 20) / 40)
        elif f < 150:
            w = 1.0
        elif f < 190:
            w = 1 - sm((f - 150) / 40)
        elif f < 220:
            w = 0.0
        elif f < 260:
            w = sm((f - 220) / 40)
        else:
            w = 1.0
        face.data.shape_keys.key_blocks["smile"].value = w
        u = f / (N - 1); e = sm(u)
        p = Vector((1.9 - 0.9 * e, -5.2 + 1.3 * e, 0.5 - 0.35 * e))
        tgt = Vector((0.05 * e, -0.5, -0.05 - 0.15 * e))
        L.aim(cam, p, tgt); cam.data.dof.focus_distance = (p - Vector((0, -0.9, -0.1))).length
    return update
