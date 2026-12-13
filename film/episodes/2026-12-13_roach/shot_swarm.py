"""무리 수색 (위에서 비스듬히): 어두운 잔해 구역(부스러기·콘크리트 조각), 바퀴벌레 4마리가 서로 다른 방향으로 흩어지며
지나간 자리에 하늘빛 빛줄(궤적)이 남아 구역이 점점 덮임. 한쪽 구석 틈에 따뜻한 빛(생존자 신호)이 번쩍. 0~239."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as PT
from film import lib3d as L
from mathutils import Vector
import bpy

ANCHORS = ["a_area", "a_found"]


def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def build(s):
    L.reset(1080, 1920)
    PT.setup_look()
    L.world("studio_small_09", strength=0.03, rot=1.0, bg=(0.003, 0.003, 0.004))
    rnd = random.Random(31)
    floor = L.add_bump(L.principled("fl", (0.13, 0.125, 0.12), rough=1.0), "noise", 0.6, 1.0, 0.15)
    L.box(400, 400, 1, loc=(0, 0, -0.5), mat=floor, name="floor")
    conc = L.add_bump(L.principled("conc", (0.2, 0.195, 0.185), rough=0.95), "noise", 1.5, 1.0, 0.1)
    tex = bpy.data.textures.new("rock", "VORONOI"); tex.noise_scale = 1.2
    for k in range(70):
        sz = rnd.uniform(3, 12); x = rnd.uniform(-60, 60); y = rnd.uniform(-90, 90)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=sz * 0.5, location=(x, y, sz * 0.12))
        o = bpy.context.object; o.name = f"rock{k}"; o.data.materials.append(conc)
        o.scale = (1, rnd.uniform(0.6, 1.3), rnd.uniform(0.3, 0.6)); o.rotation_euler = (0, 0, rnd.uniform(0, 3))
        d1 = o.modifiers.new("d1", "DISPLACE"); d1.texture = tex; d1.strength = sz * 0.2
    trail_m = L.glow("trail", (0.3, 0.85, 1.0), 4.0)
    roaches, paths, trails = [], [], []
    starts = [(-5, -70), (5, -70), (0, -72), (-2, -68)]
    for i in range(4):
        R = PT.make_roach(f"r{i}", pack=True, seed=40 + i)
        pts = [Vector((starts[i][0], starts[i][1], 0.3))]
        ang = math.radians(60 + i * 20)
        for j in range(10):
            ang += rnd.uniform(-0.7, 0.7)
            nxt = pts[-1] + Vector((math.cos(ang) * 16, math.sin(ang) * 16, 0))
            nxt.x = max(-55, min(55, nxt.x)); nxt.y = max(-80, min(80, nxt.y))
            pts.append(nxt)
        tr = L.curve_tube([tuple(p) for p in pts], radius=0.35, name=f"trail{i}", mat=trail_m)
        roaches.append(R); paths.append(pts); trails.append(tr)
    found_m = L.glow("found", (1.0, 0.6, 0.3), 0.0)
    L.sphere(1.2, loc=(38, 52, 0.8), mat=found_m, name="found", seg=24)
    L.empty("a_area", loc=(0, 0, 0)); L.empty("a_found", loc=(38, 52, 1))
    L.area("key", (-60, -80, 120), (0, 0, 0), 300000, 60, (0.8, 0.85, 1.0))
    bpy.data.objects["key"].visible_camera = False
    cam = L.camera((0, -140, 120), (0, 0, 0), lens=45, fstop=8, focus=170)
    N = s["frames"]

    def along(pts, t):
        seg = [(pts[i + 1] - pts[i]).length for i in range(len(pts) - 1)]
        d = t * sum(seg)
        for i, l in enumerate(seg):
            if d <= l:
                return pts[i].lerp(pts[i + 1], d / l), (pts[i + 1] - pts[i]).normalized()
            d -= l
        return pts[-1], (pts[-1] - pts[-2]).normalized()

    def update(f):
        t = sm(f / 230.0)
        for R, pts, tr in zip(roaches, paths, trails):
            p, dv = along(pts, t)
            R["root"].location = (p.x, p.y, 0)
            R["root"].rotation_euler = (0, 0, math.atan2(dv.y, dv.x))
            R["root"].scale = (2.2, 2.2, 2.2)
            PT.gait(R, f * 0.8, amp=1.0)
            R["led"].node_tree.nodes["Emission"].inputs[1].default_value = 20.0 if (f // 9) % 2 == 0 else 2.0
            tr.data.bevel_factor_end = max(0.001, t)
        found_m.node_tree.nodes["Emission"].inputs[1].default_value = 40.0 * sm((f - 190) / 10) * (0.6 + 0.4 * math.sin(f * 0.5))
        u = f / (N - 1); e = sm(u)
        p = Vector((0 + 20 * e, -150 + 40 * e, 130 - 20 * e))
        L.aim(cam, p, Vector((5 * e, 5 + 10 * e, 0)))
    return update
