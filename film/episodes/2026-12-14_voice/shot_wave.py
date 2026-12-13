"""소리 조각 (3초 → 쪼개기 → 새 말): 어두운 공간, 검은 유리 바닥. 3초짜리 목소리 파형이 유리 큐브 기둥 3천 개로
솟아오름 0~120 → 기둥이 낱낱의 '소리 조각' 큐브로 터져 소용돌이 구름이 됨 120~240 → 조각들이 다시 날아가 훨씬 긴,
처음과 다른 모양의 파형으로 이어 붙음(파랑 → 따뜻한 금색) 240~419. 카메라: 바닥 가까이 낮게 미끄러지며 뒤로 빠짐."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from film import lib3d as L
from mathutils import Vector, Euler
import bpy, bmesh

ANCHORS = ["a_wave", "a_cloud", "a_long"]


def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def amp(x, seed, words):
    """말소리 같은 진폭: 단어 덩어리 envelope × 빠른 떨림."""
    rnd = random.Random(seed)
    v = 0.0
    for k in range(words):
        c = rnd.uniform(0.05, 0.95); w = rnd.uniform(0.03, 0.08); h = rnd.uniform(0.4, 1.0)
        v = max(v, h * math.exp(-((x - c) / w) ** 2))
    return v * (0.55 + 0.45 * abs(math.sin(x * 140 + seed)))


def build(s):
    L.reset(1080, 1920)
    sc = bpy.context.scene
    c = sc.cycles; c.max_bounces = 8; c.transmission_bounces = 6; c.glossy_bounces = 3; c.diffuse_bounces = 2
    try: sc.view_settings.look = "AgX - Punchy"
    except Exception: pass
    L.bloom(threshold=0.9, strength=0.7, size=0.7)
    L.world("studio_small_09", strength=0.02, rot=0.0, bg=(0.001, 0.0015, 0.004))
    rnd = random.Random(3)
    fl = L.principled("floor", (0.01, 0.01, 0.012), rough=0.08, coat=1.0)
    L.add_bump(fl, "noise", 3, 0.05, 0.0005)
    L.box(40, 40, 0.1, loc=(0, 0, -0.05), mat=fl, name="floor")
    # 먼 보케 불빛
    for k in range(40):
        L.sphere(rnd.uniform(0.04, 0.12), loc=(rnd.uniform(-12, 12), rnd.uniform(8, 16), rnd.uniform(0.3, 5)), mat=L.glow(f"bk{k}", rnd.choice([(0.3, 0.5, 1.0), (1.0, 0.6, 0.3), (0.6, 0.4, 1.0)]), rnd.uniform(3, 8)), name="bokeh", seg=12)
    # 큐브 메시 (모서리 둥근 유리)
    me = bpy.data.meshes.new("cube")
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.bevel(bm, geom=bm.verts[:] + bm.edges[:], offset=0.12, segments=2, affect="EDGES")
    bm.to_mesh(me); bm.free()
    for p_ in me.polygons: p_.use_smooth = True
    # 재질: 유리 + 속빛 (색은 오브젝트 속성 attribute 로)
    m = bpy.data.materials.new("tok"); m.use_nodes = True
    nt = m.node_tree; pb = nt.nodes["Principled BSDF"]
    pb.inputs["Transmission Weight"].default_value = 0.85; pb.inputs["Roughness"].default_value = 0.08; pb.inputs["IOR"].default_value = 1.45
    at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_type = "OBJECT"; at.attribute_name = "col"
    at2 = nt.nodes.new("ShaderNodeAttribute"); at2.attribute_type = "OBJECT"; at2.attribute_name = "em"
    nt.links.new(at.outputs["Color"], pb.inputs["Base Color"]); nt.links.new(at.outputs["Color"], pb.inputs["Emission Color"])
    nt.links.new(at2.outputs["Fac"], pb.inputs["Emission Strength"])
    me.materials.append(m)
    S = 0.034
    # 처음 파형 (3초): 기둥
    A = []
    NC = 110
    for i in range(NC):
        x = (i - NC / 2) * S * 1.25
        h = amp(i / NC, 11, 7)
        n = max(1, int(h * 14))
        for zr in range(3):
            for j in range(-n, n + 1):
                A.append(Vector((x, (zr - 1) * S * 1.25, 1.0 + j * S * 1.2)))
    # 새 파형 (길고 다른 모양)
    B = []
    Ln = 260
    while len(B) < len(A):
        B.clear()
        for i in range(Ln):
            x = (i - Ln / 2) * S * 1.25
            h = amp(i / Ln, 29, 16)
            n = max(1, int(h * 17))
            for zr in range(2):
                for j in range(-n, n + 1):
                    B.append(Vector((x, (zr - 0.5) * S * 1.25, 1.0 + j * S * 1.2)))
        Ln += 20
    rnd.shuffle(B)
    B = sorted(B[:len(A)], key=lambda v: v.x)
    order = sorted(range(len(A)), key=lambda k: A[k].x)
    T = [None] * len(A)
    for k, idx in enumerate(order):
        T[idx] = B[k]
    P = []
    for k, a in enumerate(A):
        o = bpy.data.objects.new(f"t{k}", me); bpy.context.collection.objects.link(o)
        o.scale = (S, S, S)
        cl = Vector((rnd.gauss(0, 1.0), rnd.gauss(0, 0.8) + 0.3, rnd.gauss(0, 0.6)))
        P.append(dict(o=o, a=a, b=T[k], cl=Vector((a.x * 1.8, 0, 1.15)) + cl, d=rnd.random(), ph=rnd.uniform(0, 6.28),
                      ax=Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized(), hue=rnd.random()))
    L.empty("a_wave", loc=(0, 0, 1.0)); L.empty("a_cloud", loc=(0, 0.3, 1.15)); L.empty("a_long", loc=(2.5, 0, 1.0))
    L.area("rim", (0, 4, 3), (0, -1, -0.5), 200, 4, (0.5, 0.6, 1.0)); bpy.data.objects["rim"].visible_camera = False; bpy.data.objects["rim"].visible_glossy = False
    L.area("key", (-3, -3, 3), (1, 1, -0.6), 120, 3, (1.0, 0.85, 0.7)); bpy.data.objects["key"].visible_camera = False; bpy.data.objects["key"].visible_glossy = False
    cam = L.camera((0, -3.2, 0.6), (0, 0, 1.0), lens=28, fstop=2.2, focus=3.2)
    N = s["frames"]
    cool = Vector((0.25, 0.55, 1.0)); warm = Vector((1.0, 0.62, 0.28))

    def update(f):
        for it in P:
            o = it["o"]; a = it["a"]
            rise = sm((f - 5 - (a.x + 2.5) * 14) / 25)              # 왼→오 차례로 솟음
            br = sm((f - 120 - it["d"] * 40) / 45)                  # 터짐
            rj = sm((f - 245 - (it["b"].x + 6) * 8 - it["d"] * 20) / 45)   # 새 자리로
            p0 = Vector((a.x, a.y, 1.0 + (a.z - 1.0) * rise))
            sw = Vector((math.sin(f * 0.03 + it["ph"]), math.cos(f * 0.025 + it["ph"]), 0.6 * math.sin(f * 0.04 + it["ph"]))) * 0.25
            p1 = it["cl"] + sw
            p = p0.lerp(p1, br).lerp(it["b"], rj)
            # 날아가는 중엔 살짝 위로 휘어짐
            p.z += 0.4 * math.sin(math.pi * rj) * (0.5 + it["d"])
            o.location = p
            spin = (br * (1 - rj)) * (f * 0.06 + it["ph"])
            o.rotation_euler = Euler((it["ax"].x * spin, it["ax"].y * spin, it["ax"].z * spin))
            s_ = S * (0.15 + 0.85 * max(rise, br)) * (1 + 0.25 * br * (1 - rj))
            o.scale = (s_, s_, s_)
            col = cool.lerp(Vector((0.6 + 0.4 * it["hue"], 0.4 + 0.4 * (1 - it["hue"]), 1.0)), br * (1 - rj)).lerp(warm, rj)
            o["col"] = (col.x, col.y, col.z)
            o["em"] = 0.5 + 1.6 * abs(math.sin(f * 0.2 + a.x * 6)) * rise * (1 - br) + 0.9 * br * (1 - rj) + 1.2 * rj
        t = f / (N - 1)
        p = Vector((-1.2 + 2.6 * sm(t), -2.6 - 1.2 * sm((t - 0.55) / 0.45), 0.45 + 0.4 * sm(t)))
        tgt = Vector((0.0 + 1.0 * sm((t - 0.5) / 0.5), 0.2, 1.05))
        L.aim(cam, p, tgt); cam.data.dof.focus_distance = (p - tgt).length
    return update
