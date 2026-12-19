"""끊어진 척수 (본편): 검은 배경의 푸른 홀로그램 목뼈 기둥(척추뼈 마디들)과 그 속을 지나는 빛나는 척수. 목 가운데가 잘려 틈이 있음.
머리 쪽에서 신호(밝은 빛 알갱이)가 내려오다 틈에서 붉게 튀며 끊기고, 아래쪽 몸 신경은 어둡게 꺼져 있음. 카메라: 옆에서 틈을 향해 돌며 다가감. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm
from film import lib3d as L
from mathutils import Vector
import bpy

ANCHORS = []
GAP = (0.0, 0.035)   # 틈 (z 범위)


def build(s):
    P.reset(s)
    P.look(exposure=0.0, bloom=0.9)
    F = 720
    rnd = random.Random(3)
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.0, 0.002, 0.006, 1)
    bone = P.holo("bone", (0.5, 0.8, 1.0), 1.6)
    dim = P.holo("bonedim", (0.25, 0.35, 0.5), 0.6)
    for k in range(-6, 7):
        if k == 0:
            continue
        z = k * 0.03 + (0.035 if k > 0 else 0)
        m = bone.m if k > 0 else dim.m
        L.cyl(0.018, 0.018, loc=(0, 0.02, z), mat=m, name="vbody", verts=24)
        L.torus(0.012, 0.004, loc=(0, -0.004, z), mat=m, name="arch")
        L.cyl(0.004, 0.03, loc=(0, -0.025, z), rot=(math.pi / 2 - 0.4, 0, 0), mat=m, name="spinous", verts=8)
        for sx in (-1, 1):
            L.cyl(0.003, 0.025, loc=(sx * 0.02, -0.002, z), rot=(0, math.pi / 2, 0), mat=m, name="trans", verts=8)
    # 척수 (위: 밝음 / 아래: 어두움)
    cord = L.glow("cord", (0.3, 0.9, 1.0), 4.0)
    cord_d = L.glow("cordd", (0.1, 0.2, 0.3), 0.5)
    L.cyl(0.005, 0.2, loc=(0, -0.004, 0.035 + 0.1), mat=cord, name="cord_up", verts=16)
    L.cyl(0.005, 0.2, loc=(0, -0.004, -0.1), mat=cord_d, name="cord_dn", verts=16)
    # 신경 가지 (위쪽만 빛남)
    for k in range(1, 6):
        z = k * 0.03 + 0.035
        for sx in (-1, 1):
            L.curve_tube([(0, -0.004, z), (sx * 0.03, -0.004, z - 0.005), (sx * 0.07, 0.01, z - 0.02)], radius=0.0012, mat=cord, name="nerve")
    for k in range(-5, 0):
        z = k * 0.03
        for sx in (-1, 1):
            L.curve_tube([(0, -0.004, z), (sx * 0.03, -0.004, z - 0.005), (sx * 0.07, 0.01, z - 0.02)], radius=0.0012, mat=cord_d, name="nerve")
    # 내려오는 신호 + 틈에서 튀는 불꽃
    sig_m = L.glow("sig", (0.8, 1.0, 1.0), 40.0)
    sigs = [L.sphere(0.0035, mat=sig_m, name="sig", seg=10) for _ in range(6)]
    spark_m = L.glow("spark", (1.0, 0.25, 0.1), 50.0)
    sparks = []
    for k in range(40):
        o = L.sphere(0.0012, mat=spark_m, name="spark", seg=6)
        sparks.append((o, Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.6, 0.3))).normalized() * rnd.uniform(0.01, 0.03), rnd.randrange(0, 6)))
    for o in sigs + [x[0] for x in sparks]:
        o.visible_shadow = False
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=60, fstop=2.0, focus=0.3)
    cam.data.clip_start = 0.002
    P.portrait_lens(cam, s, 0.7)

    def update(f):
        t = f / (F - 1)
        for i, o in enumerate(sigs):
            u = ((f * 0.008) + i / 6.0) % 1.0
            o.location = (0, -0.004, 0.24 - 0.205 * u)
        # 신호가 틈에 닿을 때마다 불꽃
        for o, v, which in sparks:
            u = ((f * 0.008) + which / 6.0) % 1.0
            k = (u - 0.97) / 0.03
            if 0 <= k <= 1:
                o.hide_render = False; o.location = Vector((0, -0.004, 0.034)) + v * k * 1.2
            else:
                o.hide_render = True
        a = math.radians(70 - 100 * sm(t))
        r = 0.42 - 0.22 * sm(t)
        cp = Vector((math.sin(a) * r, -math.cos(a) * r * -1, 0.05 + 0.03 * math.sin(t * 2)))
        tg = Vector((0, 0, 0.02))
        L.aim(cam, cp, tg)
        cam.data.dof.focus_distance = (cp - tg).length
    return lambda f: update(f * 719.0 / max(1, s["frames"] - 1))
