"""잠수복: 물속(푸른빛, 바닥에 일렁이는 빛무늬, 떠오르는 기포). 바퀴벌레가 투명한 얇은 잠수복(유리 같은 막)을 입고 배낭을 멘 채
물속 바닥 자갈 위를 걸음. 숨구멍 쪽에서 작은 기포가 가끔 새어 오름. 0~179."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as PT
from film import lib3d as L
from mathutils import Vector
import bpy

ANCHORS = ["a_suit"]


def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def build(s):
    L.reset(1080, 1920)
    PT.setup_look()
    L.world("studio_small_09", strength=0.02, rot=1.0, bg=(0.0, 0.03, 0.06))
    rnd = random.Random(51)
    # 바닥: 일렁이는 빛무늬(코스틱 흉내) 발광 + 자갈
    fl = bpy.data.materials.new("caust"); fl.use_nodes = True
    nt = fl.node_tree; pb = nt.nodes["Principled BSDF"]
    pb.inputs["Base Color"].default_value = (0.42, 0.4, 0.33, 1); pb.inputs["Roughness"].default_value = 0.9
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.name = "flow"
    vor = nt.nodes.new("ShaderNodeTexVoronoi"); vor.feature = "DISTANCE_TO_EDGE"; vor.inputs["Scale"].default_value = 0.35
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs[0], vor.inputs["Vector"])
    rr = nt.nodes.new("ShaderNodeMapRange"); rr.inputs[1].default_value = 0.0; rr.inputs[2].default_value = 0.035; rr.inputs[3].default_value = 1.2; rr.inputs[4].default_value = 0.0
    nt.links.new(vor.outputs["Distance"], rr.inputs[0])
    pb.inputs["Emission Color"].default_value = (0.4, 0.85, 1.0, 1)
    nt.links.new(rr.outputs[0], pb.inputs["Emission Strength"])
    L.box(200, 200, 1, loc=(0, 0, -0.5), mat=fl, name="floor")
    peb = L.principled("peb", (0.3, 0.32, 0.3), rough=0.6)
    for k in range(120):
        o = L.sphere(rnd.uniform(0.2, 0.8), loc=(rnd.uniform(-20, 20), rnd.uniform(-10, 30), 0.0), mat=peb, name=f"peb{k}", seg=16)
        o.scale = (1, rnd.uniform(0.7, 1.2), 0.5)
    R = PT.make_roach("roach", pack=True, seed=9)
    # 잠수복: 몸을 감싸는 투명 막
    suit = bpy.data.materials.new("suit"); suit.use_nodes = True
    sp = suit.node_tree.nodes["Principled BSDF"]; sp.inputs["Transmission Weight"].default_value = 1.0; sp.inputs["Roughness"].default_value = 0.08
    sp.inputs["IOR"].default_value = 1.4; sp.inputs["Base Color"].default_value = (0.85, 0.95, 1.0, 1)
    sh = L.sphere(1.0, loc=(0.1, 0, 0.12), mat=suit, name="suit", seg=64); sh.parent = R["body"]; sh.scale = (3.1, 1.35, 0.85)
    asu = L.empty("a_suit", loc=(0.1, 0, 0.9)); asu.parent = R["body"]
    bub_m = bpy.data.materials.new("bub"); bub_m.use_nodes = True
    bp = bub_m.node_tree.nodes["Principled BSDF"]; bp.inputs["Transmission Weight"].default_value = 1.0; bp.inputs["IOR"].default_value = 1.0; bp.inputs["Roughness"].default_value = 0.0
    bubs = []
    for k in range(60):
        o = L.sphere(rnd.uniform(0.05, 0.25), mat=bub_m, name=f"bub{k}", seg=12)
        bubs.append((o, rnd.uniform(-15, 15), rnd.uniform(-5, 25), rnd.uniform(0, 1), rnd.uniform(0.5, 1.5)))
    small = []
    for k in range(10):
        o = L.sphere(0.06, mat=bub_m, name=f"sb{k}", seg=10); small.append(o)
    sun = bpy.data.lights.new("sun", "SUN"); sun.energy = 2.0; sun.color = (0.6, 0.85, 1.0)
    so = bpy.data.objects.new("sun", sun); bpy.context.collection.objects.link(so); so.rotation_euler = (math.radians(15), 0, 0)
    L.area("key", (4, -8, 6), (0, 0, 0.6), 900, 3, (0.7, 0.9, 1.0))
    bpy.data.objects["key"].visible_camera = False
    cam = L.camera((6, -9, 2.5), (0, 0, 0.6), lens=50, fstop=3.2, focus=11)
    N = s["frames"]

    def update(f):
        bpy.data.materials["caust"].node_tree.nodes["flow"].inputs["Location"].default_value = (0.02 * f, 0.013 * f, 0.01 * f)
        R["root"].location = (0.035 * f - 3, 0.01 * f, 0)
        R["root"].rotation_euler = (0, 0, 0.1)
        PT.gait(R, f * 0.35, amp=0.8)
        R["led"].node_tree.nodes["Emission"].inputs[1].default_value = 20.0 if (f // 10) % 2 == 0 else 2.0
        for o, x, y, ph, sp_ in bubs:
            z = ((f * 0.06 * sp_ + ph * 20) % 20)
            o.location = (x + 0.3 * math.sin(f * 0.1 + ph * 9), y, z)
        rp = R["root"].location
        for k, o in enumerate(small):
            t = ((f + k * 17) % 60) / 60.0
            o.location = rp + Vector((-2.3, 0.2 * math.sin(k), 0.8 + t * 6))
        u = f / (N - 1); e = sm(u)
        p = rp + Vector((9 - 3 * e, -12 + 3 * e, 3.4 - 0.8 * e))
        L.aim(cam, p, rp + Vector((0, 0, 0.6)))
        cam.data.dof.focus_distance = (p - rp).length
    return update
