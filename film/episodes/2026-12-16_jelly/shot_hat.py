"""3D 프린터 모자 쓴 해파리: 어두운 실험실, 6m 높이 원통 유리 수조(층마다 링 조명·눈금). 하얀 층 무늬 모자(앞부분 짐칸)를
쓴 해파리가 빠른 박동으로 수조 안을 쭉 올라감 — 카메라가 아래에서 따라 올라가며 눈금이 휙휙 지나감. 0~299."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as PT
from film import lib3d as L
from mathutils import Vector
import bpy

ANCHORS = ["a_hat", "a_tank"]


def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def build(s):
    L.reset(1080, 1920)
    PT.setup_look(exposure=0.0, bloom=0.7)
    rnd = random.Random(2)
    L.world("studio_small_09", strength=0.02, rot=0.0, bg=(0.004, 0.006, 0.01))
    # 바닥·뒤 벽 (어두운 실험실)
    fl = L.principled("labfloor", (0.03, 0.035, 0.04), rough=0.3, coat=0.5)
    L.box(20, 20, 0.1, loc=(0, 0, -0.05), mat=fl, name="floor")
    # 수조: 유리 원통 + 물 부피
    glass = L.principled("tankglass", (0.9, 0.95, 1.0), rough=0.03, transm=1.0, ior=1.45)
    H = 6.0; R = 0.9
    t = L.lathe([(R, 0.0), (R, H), (R - 0.03, H), (R - 0.03, 0.02)], name="tank", mat=glass, steps=128)
    t.visible_shadow = False
    wm = bpy.data.materials.new("tankwater"); wm.use_nodes = True; wn = wm.node_tree
    for n_ in list(wn.nodes): wn.nodes.remove(n_)
    wo = wn.nodes.new("ShaderNodeOutputMaterial"); pv = wn.nodes.new("ShaderNodeVolumePrincipled")
    pv.inputs["Density"].default_value = 0.08; pv.inputs["Color"].default_value = (0.4, 0.75, 1.0, 1); pv.inputs["Anisotropy"].default_value = 0.4
    pv.inputs["Absorption Color"].default_value = (0.3, 0.7, 0.95, 1)
    wn.links.new(pv.outputs[0], wo.inputs["Volume"])
    L.cyl(R - 0.04, H - 0.1, loc=(0, 0, H / 2), verts=96, mat=wm, name="tankwater")
    steel = L.principled("tsteel", (0.6, 0.62, 0.65), metal=1.0, rough=0.3)
    ringl = L.glow("ringlight", (0.7, 0.88, 1.0), 6.0)
    tick = L.glow("tick", (1.0, 1.0, 1.0), 1.5)
    for k in range(7):
        z = k * 1.0
        bpy.ops.mesh.primitive_torus_add(major_radius=R + 0.05, minor_radius=0.03, major_segments=96, location=(0, 0, z + 0.02)); bpy.context.object.data.materials.append(steel)
        bpy.ops.mesh.primitive_torus_add(major_radius=R + 0.05, minor_radius=0.008, major_segments=96, location=(0, 0, z + 0.07)); bpy.context.object.data.materials.append(ringl)
    for k in range(61):
        z = k * 0.1; w = 0.12 if k % 10 == 0 else 0.05
        a = math.radians(-120)
        L.box(w, 0.004, 0.008 if k % 10 else 0.014, loc=(math.cos(a) * (R + 0.005), math.sin(a) * (R + 0.005), z), rot=(0, 0, a + math.pi / 2), mat=tick, name="tick")
    # 바깥 배관·장비 실루엣
    for k in range(5):
        L.cyl(0.05, 6.5, loc=(rnd.uniform(-3, 3), rnd.uniform(2.5, 4), 3.25), verts=16, mat=steel, name="pipe")
    for k in range(10):
        L.box(rnd.uniform(0.3, 0.8), 0.4, rnd.uniform(0.4, 1.2), loc=(rnd.uniform(-4, 4), rnd.uniform(3, 5), rnd.uniform(0.3, 4)), mat=L.principled(f"rack{k}", (0.05, 0.06, 0.07), rough=0.4), name="rack")
        L.sphere(0.02, loc=(rnd.uniform(-4, 4), 2.8, rnd.uniform(0.5, 5)), mat=L.glow(f"ind{k}", rnd.choice([(0.2, 1, 0.4), (1, 0.4, 0.2), (0.3, 0.6, 1)]), 20), name="ind", seg=8)
    J = PT.Jelly("hj", loc=(0, 0, 0.8), scale=0.55, device=True, hat=True, ntent=220, dev_v=-2.0)
    ah = L.empty("a_hat", loc=(0, 0, 0.6), parent=J.root)
    L.empty("a_tank", loc=(math.cos(math.radians(-120)) * R, math.sin(math.radians(-120)) * R, 3.0))
    top = L.area("top", (0, 0, 7.5), (0, 0, 0), 600, 1.6, (0.7, 0.85, 1.0), shape="DISK"); top.visible_camera = False
    side = L.area("side", (-3, -3, 3), (0, 0, 3), 150, 2, (1.0, 0.75, 0.55)); side.visible_camera = False; side.visible_glossy = False; side.visible_transmission = False
    # 기포
    bm_ = L.principled("bub", (1, 1, 1), rough=0.0, transm=1.0, ior=1.0)
    B = []
    for k in range(120):
        c = Vector((rnd.uniform(-0.7, 0.7), rnd.uniform(-0.7, 0.7), rnd.uniform(0, 6)))
        if c.xy.length > 0.75: continue
        o = L.sphere(rnd.uniform(0.006, 0.018), loc=tuple(c), mat=bm_, name="bub", seg=12); B.append((o, c, rnd.uniform(0.004, 0.012)))
    cam = L.camera((1.2, -2.6, 0.6), (0, 0, 1.0), lens=35, fstop=2.8, focus=2.8)
    N = s["frames"]
    states = []; phase = 0.0; z = 0.0
    for f in range(N + 1):
        phase += 1 / 22.0
        x = phase % 1.0
        c = math.sin(math.pi * min(1.0, x / 0.35)) ** 2 if x < 0.35 else 0.0
        z += 0.0105 * c + 0.002
        states.append((c, z, x))

    def update(f):
        c, z, x = states[min(f, N)]
        J.root.location = (0.05 * math.sin(f * 0.02), 0.0, 0.8 + z)
        J.root.rotation_euler = (0.05 * math.sin(f * 0.03), 0.04 * math.cos(f * 0.025), 0.0)
        J.update(f, c, 1.4 * c)
        spark = 1.0 if x < 0.1 else 0.0
        J.spark_m.node_tree.nodes["Emission"].inputs[1].default_value = 60 * spark
        J.led_m.node_tree.nodes["Emission"].inputs[1].default_value = 25
        for o, c0, sp in B:
            o.location = Vector((c0.x + 0.01 * math.sin(f * 0.1 + c0.z), c0.y, (c0.z + sp * f) % 6.0))
        jz = 0.8 + z
        t = f / (N - 1)
        ang = math.radians(-25 + 35 * t)
        tgt = Vector((0, 0, jz + 0.1))
        p = Vector((1.55 * math.sin(ang), -1.55 * math.cos(ang), jz - 0.35 + 0.3 * t))
        L.aim(cam, p, tgt); cam.data.dof.focus_distance = (p - tgt).length
    return update
