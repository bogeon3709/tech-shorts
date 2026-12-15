"""해파리 군단: 위쪽 바다 빛줄기에서 아래 칠흑 같은 심해로, 모자·박동기를 단 해파리 수백 마리가 줄지어 내려감.
모자마다 청록 센서 불빛이 제각각 깜빡임. 카메라: 무리 사이로 함께 내려가다 아래를 내려다보며 끝없는 불빛 행렬을 보여 줌. 0~299."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as PT
from film import lib3d as L
from mathutils import Vector
import bpy

ANCHORS = ["a_hero", "a_deep"]


def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def build(s):
    L.reset(1080, 1920)
    PT.setup_look(exposure=0.0, bloom=0.9)
    rnd = random.Random(9)
    S = PT.ocean(haze=0.008, snow=400, size=50, center=(0, 0, -14))
    mats = PT.jelly_mats("sw")
    for nd in mats["bell"].node_tree.nodes:
        if nd.type == "MATH": nd.inputs[1].default_value = 0.35
    T = []
    for k in range(3):
        J = PT.Jelly(f"t{k}", loc=(0, 0, 0), scale=1.0, device=False, hat=True, mats=mats, seed=k, ntent=160, hat_col=(0.35, 0.37, 0.4))
        T.append(J)
    hero = PT.Jelly("hero", loc=(0.0, 0.0, 0.0), device=True, hat=True, ntent=240, dev_v=-2.0, hat_col=(0.6, 0.62, 0.65))
    L.empty("a_hero", loc=(0, 0, 0.3), parent=hero.root)
    led_ms = [L.glow(f"sled{k}", (0.2, 1.0, 0.85), 0.0) for k in range(6)]
    # 원본 3마리를 컬렉션으로 묶어 인스턴스(메모리 공유)
    cols = []
    for k, J in enumerate(T):
        col = bpy.data.collections.new(f"tmpl{k}")
        bpy.context.scene.collection.children.link(col)
        objs = [J.root] + list(J.root.children_recursive)
        for o in objs:
            for uc in list(o.users_collection): uc.objects.unlink(o)
            col.objects.link(o)
        J.root.location = (0, 0, 0)
        bpy.context.view_layer.layer_collection.children[col.name].exclude = False
        bpy.context.view_layer.layer_collection.children[col.name].hide_viewport = False
        col.hide_render = False
        cols.append(col)
    D = []
    for k in range(200):
        root = bpy.data.objects.new(f"d{k}", None); bpy.context.collection.objects.link(root)
        root.instance_type = "COLLECTION"; root.instance_collection = cols[k % 3]
        led = L.sphere(0.03, loc=(0, 0, 0.5), mat=led_ms[k % 6], parent=root, name="sled", seg=8)
        # 아래로 갈수록 넓게 퍼지는 행렬
        depth = rnd.uniform(0, 1) ** 0.8
        z = -2.0 - depth * 34
        spread = 3.0 + depth * 18
        c = Vector((rnd.gauss(0, spread * 0.45), rnd.gauss(0, spread * 0.45) + 1.5, z))
        sc = rnd.uniform(0.35, 0.6)
        root.scale = (sc,) * 3
        root.rotation_euler = (rnd.uniform(-0.25, 0.25), rnd.uniform(-0.25, 0.25), rnd.uniform(0, 6))
        D.append((root, c, rnd.uniform(0, 6)))
    # 원본(컬렉션)은 렌더에서 직접 보이지 않게: 레이어에서 제외하면 인스턴스도 사라지므로 원본을 먼 곳에 두는 대신 컬렉션 오프셋 사용
    for col in cols:
        col.instance_offset = (0, 0, 0)
    for J in T:
        J.root.location = (0, 0, 0)
    for col in cols:
        bpy.context.view_layer.layer_collection.children[col.name].exclude = True
    L.empty("a_deep", loc=(0, 3, -14))
    cam = L.camera((1.6, -2.4, 1.2), (0, 0, 0), lens=30, fstop=2.0, focus=3.0)
    N = s["frames"]

    def update(f):
        PT.snow_drift(S, f)
        cs = []
        for k, J in enumerate(T):
            x = (f / 24.0 + k / 3) % 1.0
            c = math.sin(math.pi * min(1.0, x / 0.35)) ** 2 if x < 0.35 else 0.0
            J.update(f, c, c); cs.append(c)
        x = (f / 24.0) % 1.0
        ch = math.sin(math.pi * min(1.0, x / 0.35)) ** 2 if x < 0.35 else 0.0
        hero.update(f, ch, ch)
        hz = -0.012 * f
        hero.root.location = (0.0, 0.0, hz)
        hero.root.rotation_euler = (math.radians(180) * 0 + 0.05 * math.sin(f * 0.02), 0, 0)
        hero.spark_m.node_tree.nodes["Emission"].inputs[1].default_value = 60 if x < 0.08 else 0
        hero.led_m.node_tree.nodes["Emission"].inputs[1].default_value = 25
        for k, m in enumerate(led_ms):
            m.node_tree.nodes["Emission"].inputs[1].default_value = 90 if ((f // 6 + k * 3) % 7) < 2 else 12
        for root, c, ph in D:
            root.location = c + Vector((0.1 * math.sin(f * 0.01 + ph), 0, -0.01 * f))
        t = f / (N - 1)
        e = sm(t)
        p = Vector((1.6 - 1.0 * e, -2.4 + 0.6 * e, 1.2 + hz * 0.9 + 1.0 * e))
        tgt = Vector((0, 0.4 * e, hz)).lerp(Vector((0, 3, -14)), sm((t - 0.35) / 0.5) * 0.85)
        L.aim(cam, p, tgt); cam.data.dof.focus_distance = max(1.0, (p - Vector((0, 0, hz))).length)
    return update
