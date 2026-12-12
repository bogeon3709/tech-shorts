"""데이터 알갱이: 원판 표면을 아주 크게 키운 모습. 자성 알갱이(작은 다각형 결정)들이 줄(트랙)을 이루고, 비트마다
빨강/파랑 방향이 다름. 위로 읽기 소자가 지나가며 읽은 비트가 하얗게 빛남. 0~179."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from film import lib3d as L
from mathutils import Vector
import bpy


def build(s):
    L.reset(1080, 1920)
    L.world("studio_small_09", strength=0.06, rot=1.2, bg=(0.002, 0.003, 0.006))
    rnd = random.Random(7)
    red = L.principled("gr", (0.5, 0.08, 0.06), rough=0.3, metal=0.6, coat=0.6)
    blu = L.principled("gb", (0.06, 0.16, 0.55), rough=0.3, metal=0.6, coat=0.6)
    red.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1.0, 0.2, 0.1, 1)
    blu.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (0.2, 0.45, 1.0, 1)
    hot = L.glow("hot", (0.9, 0.95, 1.0), 0.0)
    base = L.principled("base", (0.04, 0.04, 0.045), rough=0.4, metal=0.8)
    L.box(80, 40, 0.2, loc=(0, 0, -0.15), mat=base, name="under")
    # 알갱이 원형 2개 (메시 공유 → 3천 개도 빨리 만들어짐)
    t1 = L.cyl(0.185, 0.2, loc=(0, 0, 0.1), verts=6, bevel=0.02, mat=red, name="tmplr")
    t2 = L.cyl(0.185, 0.2, loc=(0, 0, 0.1), verts=6, bevel=0.02, mat=blu, name="tmplb")
    import bmesh as _bm
    for t in (t1, t2):
        for m in list(t.modifiers):
            bpy.context.view_layer.objects.active = t
            bpy.ops.object.modifier_apply(modifier=m.name)
        t.data.transform(t.matrix_world); t.matrix_world.identity()
    tmpl_r, tmpl_b = t1.data, t2.data
    t1.location = (0, 0, -50); t2.location = (0, 0, -50)
    grains = []
    bits = [rnd.random() < 0.5 for _ in range(40)]
    for tr in range(-3, 4):
        y0 = tr * 1.6
        for i in range(110 * 4):
            x = -14 + (i // 4) * 0.34 + rnd.uniform(-0.06, 0.06)
            y = y0 - 0.6 + (i % 4) * 0.36 + rnd.uniform(-0.06, 0.06)
            b = bits[(int((x + 14) / 1.4) + tr * 7) % 40]
            h = rnd.uniform(0.12, 0.26)
            o = bpy.data.objects.new(f"g{tr}_{i}", tmpl_r if b else tmpl_b)
            bpy.context.collection.objects.link(o)
            o.location = (x, y, 0); r_ = rnd.uniform(0.9, 1.1)
            o.scale = (r_, r_, h / 0.2)
            o.rotation_euler = (0, 0, rnd.uniform(0, 1))
            o["h"] = h / 0.2
            grains.append((o, x, tr))
    # 읽기 소자 (위에 떠 있는 금빛 블록 + 짐벌 판)
    head = L.empty("rhead", loc=(0, 0, 0))
    L.box(0.4, 1.2, 3.0, loc=(0, 0, 1.9), bevel=0.05, mat=L.principled("rw", (1.0, 0.72, 0.32), rough=0.2, metal=1.0), parent=head, name="reader")
    L.box(6, 3.5, 2.6, loc=(3.3, 0, 2.0), bevel=0.1, mat=L.principled("cer2", (0.035, 0.034, 0.036), rough=0.25, metal=0.3, coat=0.5), parent=head, name="slbody")
    L.area("key", (-8, -10, 9), (0, 0, 0), 3000, 6, (0.9, 0.93, 1.0))
    L.area("rim", (10, 8, 3), (0, 0, 0), 1500, 5, (1.0, 0.7, 0.45))
    L.area("glowup", (0, 0, 0.6), (0, 0, 0), 60, 1.0, (0.8, 0.9, 1.0))
    cam = L.camera((-9, -9, 4), (0, 0, 0.3), lens=35, fstop=2.0, focus=12)
    N = s["frames"]
    for o, x, tr in grains:
        o["bx"] = x

    def update(f):
        off = -10 + f * 0.09
        for o, x, tr in grains:
            near = tr == 0 and abs(x - off) < 0.5
            o.scale.z = o["h"] * (1.3 if near else 1.0)
        for m in (bpy.data.materials["gr"], bpy.data.materials["gb"]):
            m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.15 + 0.08 * math.sin(f * 0.2)
        head.location = (off, 0, 0.02 * math.sin(f * 0.3))
        u = f / (N - 1); e = u * u * (3 - 2 * u)
        p = Vector((off - 9 + 5 * e, -9 + 3 * e, 4 - 2.4 * e))
        tgt = Vector((off + 0.5 * e, 0, 0.4))
        L.aim(cam, p, tgt); cam.data.dof.focus_distance = (p - tgt).length
    return update
