"""빛 입자 할머니 (클라이맥스·훅): 같은 아이 방. 스피커의 따뜻한 빛에서 입자 4천 개가 흘러나와 흔들의자 위에
앉은 사람 실루엣(얼굴 없음, 쪽진 머리·숄·무릎 위 책)으로 모임 0~150, 숨 쉬듯 반짝이며 의자와 함께 흔들림 150~230,
위로 흩어져 사라짐 230~299. 카메라: 의자 앞 3/4 낮은 곳에서 천천히 돎. 0~299."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as PT
from film import lib3d as L
from mathutils import Vector, Matrix
import bpy

ANCHORS = ["a_head", "a_speaker", "a_chair"]


def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def ell(rnd, c, r):
    while True:
        v = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1)))
        if v.length > 1e-6: break
    v.normalize()
    return Vector((c[0] + v.x * r[0], c[1] + v.y * r[1], c[2] + v.z * r[2]))


def cap(rnd, a, b, r):
    a = Vector(a); b = Vector(b); d = b - a
    t = rnd.random(); ang = rnd.random() * 6.283
    ax = d.normalized(); px = ax.orthogonal().normalized(); py = ax.cross(px)
    return a + d * t + (px * math.cos(ang) + py * math.sin(ang)) * r


def figure(rnd, n):
    """의자 로컬 좌표(앞 = -y). 부위별 면적 비율로 점 뿌리기."""
    parts = [
        (0.20, lambda: ell(rnd, (0, 0.13, 0.80), (0.17, 0.12, 0.25))),        # 몸통 (살짝 굽음)
        (0.09, lambda: ell(rnd, (0, 0.04, 1.15), (0.095, 0.105, 0.12))),       # 머리
        (0.03, lambda: ell(rnd, (0, 0.13, 1.22), (0.055, 0.05, 0.05))),        # 쪽진 머리
        (0.02, lambda: cap(rnd, (0, 0.09, 1.0), (0, 0.06, 1.06), 0.045)),      # 목
        (0.12, lambda: ell(rnd, (0, 0.10, 0.96), (0.25, 0.15, 0.09))),         # 어깨 숄
    ]
    for sx in (-1, 1):
        parts += [
            (0.05, lambda sx=sx: cap(rnd, (sx * 0.19, 0.12, 0.98), (sx * 0.22, 0.02, 0.74), 0.045)),
            (0.05, lambda sx=sx: cap(rnd, (sx * 0.22, 0.02, 0.74), (sx * 0.08, -0.16, 0.66), 0.038)),
            (0.02, lambda sx=sx: ell(rnd, (sx * 0.06, -0.19, 0.67), (0.04, 0.05, 0.025))),
            (0.08, lambda sx=sx: cap(rnd, (sx * 0.09, 0.08, 0.55), (sx * 0.1, -0.26, 0.56), 0.075)),
            (0.06, lambda sx=sx: cap(rnd, (sx * 0.1, -0.27, 0.53), (sx * 0.1, -0.33, 0.07), 0.05)),
            (0.01, lambda sx=sx: ell(rnd, (sx * 0.1, -0.38, 0.03), (0.045, 0.08, 0.03))),
        ]
    parts.append((0.05, lambda: Vector((rnd.uniform(-0.12, 0.12), rnd.uniform(-0.28, -0.1), 0.69 + rnd.uniform(-0.004, 0.004)))))  # 무릎 위 책
    tot = sum(w for w, _ in parts)
    pts = []
    for w, fn in parts:
        for _ in range(int(n * w / tot)):
            pts.append(fn())
    return pts


def build(s):
    L.reset(1080, 1920)
    PT.setup_look()
    L.world("studio_small_09", strength=0.01, rot=0.0, bg=(0.002, 0.003, 0.006))
    R = PT.room()
    rnd = random.Random(7)
    ch = R["chair"]
    bpy.context.view_layer.update()
    # 숄 위치에 사람이 앉으므로 빈 숄은 숨김
    R["shawl"].hide_render = True
    asp = L.empty("a_speaker", loc=(0, 0, 0.12)); asp.parent = R["speaker"]
    ach = L.empty("a_chair", loc=(0, 0.1, 0.6)); ach.parent = ch
    ahd = L.empty("a_head", loc=(0, 0.04, 1.15)); ahd.parent = ch
    R["ring"].node_tree.nodes["Emission"].inputs[0].default_value = (1.0, 0.65, 0.35, 1)
    R["ring"].node_tree.nodes["Emission"].inputs[1].default_value = 30
    # 입자: 메시 공유 (따뜻한 금빛, 밝기 3단계)
    me = bpy.data.meshes.new("pt"); import bmesh
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0); bm.to_mesh(me); bm.free()
    mats = [L.glow(f"gp{k}", c, e) for k, (c, e) in enumerate([((1.0, 0.7, 0.4), 5), ((1.0, 0.82, 0.6), 9), ((0.85, 0.9, 1.0), 16)])]
    pts = figure(rnd, 4200)
    src = Vector((-0.35, 1.5, 0.67))
    P = []
    for k, p in enumerate(pts):
        o = bpy.data.objects.new(f"g{k}", me); bpy.context.collection.objects.link(o)
        o.data = me
        o.active_material = None
        sl = o.material_slots
        r = rnd.choice((0.0035, 0.0045, 0.006)) if rnd.random() < 0.9 else 0.01
        o.scale = (r, r, r)
        mk = 0 if rnd.random() < 0.55 else (1 if rnd.random() < 0.8 else 2)
        P.append(dict(o=o, p=p, mk=mk, d=rnd.uniform(0, 1), sw=Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.3, 1))), ph=rnd.uniform(0, 6.28),
                      up=Vector((rnd.gauss(0, 0.25), rnd.gauss(0, 0.25), rnd.uniform(0.6, 1.6)))))
    # 메시 공유 + 재질은 오브젝트 슬롯으로
    me.materials.append(mats[0])
    for it in P:
        o = it["o"]; o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = mats[it["mk"]]
    glow = bpy.data.lights.new("gl", "POINT"); glow.color = (1.0, 0.7, 0.45); glow.shadow_soft_size = 0.3
    go = bpy.data.objects.new("gl", glow); bpy.context.collection.objects.link(go); go.parent = ch; go.location = (0, -0.15, 0.85)
    glow.use_shadow = True
    cam = L.camera((0.0, -1.0, 0.9), (0.9, 1.0, 0.8), lens=35, fstop=2.0, focus=2)
    N = s["frames"]
    chair_c = None

    def update(f):
        PT.drift(R, f)
        ch.rotation_euler = (math.radians(3.0) * math.sin(f * 0.06), 0, math.radians(-30))
        bpy.context.view_layer.update()
        M = ch.matrix_world.copy()
        if True:
            pass
        form = []
        for it in P:
            tgt = M @ it["p"]
            a = sm((f - 10 - it["d"] * 110) / 40)                 # 모이는 정도
            g = sm((f - 230 - it["d"] * 40) / 35)                  # 흩어지는 정도
            # 스피커 → 의자 흐름 (곡선 + 소용돌이)
            u = a
            mid = src.lerp(tgt, 0.5) + Vector((0, 0, 0.45)) + it["sw"] * 0.25
            path = src * (1 - u) ** 2 + mid * 2 * u * (1 - u) + tgt * u * u
            sw = it["sw"] * 0.03 * math.sin(f * 0.15 + it["ph"]) * (1 - a)
            br = 0.006 * math.sin(f * 0.09 + it["ph"]) * a                 # 숨 쉬기
            pos = path + sw + Vector((0, 0, br))
            pos = pos + it["up"] * (g ** 1.4) * 1.1 + it["sw"] * 0.12 * g
            vis = sm((f - it["d"] * 110) / 8) * (1 - sm((g - 0.7) / 0.3))
            o = it["o"]; o.location = pos
            sc = o.scale[0] if vis > 0 else 0
            o.hide_render = vis < 0.02
        glow.energy = 3 + 7 * sm((f - 60) / 90) * (1 - sm((f - 235) / 50))
        t = f / (N - 1)
        ang = math.radians(-35 + 28 * sm(t))
        rz = Matrix.Rotation(math.radians(-30), 4, "Z")
        base = ch.location.copy()
        pl = Vector((math.sin(ang) * 1.7, -math.cos(ang) * 1.7, 0.95 + 0.1 * t))
        p = base + rz @ pl
        c = base + rz @ Vector((0, -0.05, 0.82))
        L.aim(cam, p, c); cam.data.dof.focus_distance = (p - c).length
    return update
