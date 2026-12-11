"""와이파이로 그린 몸 (어두운 실험실 공간): 신호 점들이 날아와 사람 모양으로 모이고 → 24개 부위가 색으로 칠해진 몸이 됨 →
옆에 두 사람이 더 나타나 각자 다른 자세 (여러 사람도 구분). 0~299."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import body as B
from film import lib3d as L
from mathutils import Vector

ANCHORS = ["a_p1", "a_p2", "a_p3", "a_head"]


def sm(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def build(s):
    L.reset(1080, 1920)
    L.world("studio_small_09", strength=0.05, rot=1.0, bg=(0.004, 0.007, 0.014))
    # 바닥: 어두운 반사면 + 빛나는 격자선
    L.box(30, 30, 0.1, loc=(0, 0, -0.05), mat=L.principled("lab_floor", (0.02, 0.025, 0.035), rough=0.5, coat=0.3, coat_rough=0.3), name="floor")
    gl = L.glow("grid", (0.2, 0.55, 0.9), 0.8)
    for i in range(-10, 11):
        L.box(0.008, 20, 0.002, loc=(i * 0.5, 0, 0.002), mat=gl, name=f"gx{i}")
        L.box(20, 0.008, 0.002, loc=(0, i * 0.5, 0.002), mat=gl, name=f"gy{i}")
    people = [B.michelle("p1", loc=(0, 0, 0), rot_z=math.radians(10), colored=True, height=1.68, offset=0),
              B.michelle("p2", loc=(-1.5, 1.3, 0), rot_z=math.radians(35), colored=True, height=1.62, offset=120),
              B.michelle("p3", loc=(1.2, 1.4, 0), rot_z=math.radians(-20), colored=True, height=1.74, offset=260)]
    mats = [P["mesh"].data.materials[0] for P in people]
    rnd = random.Random(3)
    dot = L.glow("dot", (0.5, 0.95, 1.0), 6.0)
    dots = []
    nv = len(people[0]["mesh"].data.vertices)
    for i in range(520):
        vi = rnd.randrange(nv)
        start = Vector((rnd.uniform(-3, 3), rnd.uniform(-2, 3), rnd.uniform(0.2, 3.2)))
        d = L.sphere(0.012, loc=tuple(start), mat=dot, name=f"dot{i}", seg=8)
        dots.append((d, vi, start, rnd.uniform(0, 0.25)))
    for nm in ANCHORS:
        L.empty(nm)
    L.area("key", (-2.0, -2.0, 5.5), (0, 0, 1), 260, 3, (0.85, 0.9, 1.0))
    L.area("rim", (2.5, 3, 2.5), (0, 0, 1), 260, 2, (0.5, 0.8, 1.0))
    cam = L.camera((0.6, -4.6, 1.5), (0, 0, 1.0), lens=40, fstop=4.0, focus=4.6)
    N = s["frames"]
    import bpy

    def update(f):
        t = f / 30.0
        B.set_time(t)
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        m1 = people[0]["mesh"]
        ev = m1.evaluated_get(dg)
        me = ev.to_mesh()
        mw = m1.matrix_world.copy()
        grow = sm((f - 120) / 50)
        m1.hide_render = grow < 0.02
        for mm in mats:
            mm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.25 + 1.0 * (1 - grow) * (grow > 0)
        for d, vi, start, dl in dots:
            u = sm((f - 20 - dl * 120) / 90)
            tgt = mw @ me.vertices[vi].co
            d.location = start.lerp(tgt, u)
            sc = (1 - sm((f - 150) / 30)) * min(1.0, f / 10)
            d.scale = (max(0.001, sc),) * 3
        ev.to_mesh_clear()
        for P, a0 in ((people[1], 190), (people[2], 210)):
            on = sm((f - a0) / 35)
            P["mesh"].hide_render = on < 0.02
            P["root"].scale = (P["root"].scale.x, P["root"].scale.y, P["root"].scale.x * max(0.001, on))
        for k_, P in enumerate(people):
            r = P["root"].location
            L.bpy.data.objects[f"a_p{k_ + 1}"].location = (r.x, r.y, 1.0)
        r = people[0]["root"].location
        L.bpy.data.objects["a_head"].location = (r.x, r.y, 1.68)
        # 카메라: 천천히 돌고, 2·3번이 나올 때 물러남
        u = f / (N - 1)
        a = math.radians(lerp(-12, 14, u))
        R = lerp(3.6, 6.8, sm((f - 170) / 90))
        p = Vector((R * math.sin(a), -R * math.cos(a), lerp(1.35, 1.7, u)))
        L.aim(cam, p, Vector((-0.15 * sm((f - 170) / 90), 0.7 * sm((f - 170) / 90), 0.95)))
        cam.data.dof.focus_distance = p.length
    return update


def lerp(a, b, t):
    return a + (b - a) * t
