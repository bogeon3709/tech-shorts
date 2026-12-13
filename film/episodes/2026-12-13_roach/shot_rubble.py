"""주인공 장면: 지진으로 무너진 콘크리트 잔해 속 (매크로, 크기 단위 cm). 깨진 콘크리트 덩어리, 휜 철근, 먼지 알갱이가 떠다니는
빛줄기(손전등). 전자 배낭을 멘 바퀴벌레가 어두운 틈에서 카메라 쪽으로 기어 나오며 배낭 초록 LED 가 깜빡임. 중간에
잠깐 멈추고 더듬이를 휘젓다 방향을 틀어 다시 걸음. 카메라는 바닥에 바짝 붙어 천천히 뒤로 물러남. 0~299."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as PT
from film import lib3d as L
from mathutils import Vector
import bpy

ANCHORS = ["a_roach", "a_pack", "a_crack"]


def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def build(s):
    L.reset(1080, 1920)
    PT.setup_look()
    L.world("studio_small_09", strength=0.02, rot=0.5, bg=(0.004, 0.004, 0.005))
    rnd = random.Random(21)
    conc = L.add_bump(L.principled("conc", (0.2, 0.195, 0.185), rough=0.9), "noise", 0.8, 0.9, 0.12)
    conc2 = L.add_bump(L.principled("conc2", (0.22, 0.21, 0.2), rough=0.95), "noise", 1.5, 1.0, 0.1)
    rust = L.add_bump(L.principled("rust", (0.25, 0.09, 0.03), rough=0.75, metal=0.6), "noise", 6, 0.6, 0.02)
    dust_floor = L.add_bump(L.principled("dfl", (0.15, 0.145, 0.135), rough=1.0), "noise", 1.2, 1.0, 0.08)
    L.box(200, 200, 1, loc=(0, 0, -0.5), mat=dust_floor, name="floor")
    tex = bpy.data.textures.new("rock", "VORONOI"); tex.noise_scale = 1.2; tex.distance_metric = "MINKOVSKY_FOUR"
    tex2 = bpy.data.textures.new("rock2", "CLOUDS"); tex2.noise_scale = 0.6; tex2.noise_depth = 4
    for k in range(34):
        sz = rnd.uniform(3, 14)
        x = rnd.uniform(-40, 30); y = rnd.uniform(-10, 60)
        if abs(y - 12) < 6 and -25 < x < 18:
            continue  # 바퀴벌레 길
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=sz * 0.5, location=(x, y, sz * 0.15))
        o = bpy.context.object; o.name = f"rock{k}"; o.data.materials.append(conc if k % 3 else conc2)
        o.scale = (1, rnd.uniform(0.6, 1.3), rnd.uniform(0.35, 0.7))
        o.rotation_euler = (rnd.uniform(-0.4, 0.4), rnd.uniform(-0.4, 0.4), rnd.uniform(0, 3))
        d1 = o.modifiers.new("d1", "DISPLACE"); d1.texture = tex; d1.strength = sz * 0.22
        d2 = o.modifiers.new("d2", "DISPLACE"); d2.texture = tex2; d2.strength = sz * 0.08
    # 큰 슬래브 두 장이 기대어 만든 틈 (바퀴벌레가 나오는 곳)
    for sx, rz in ((-1, 0.35), (1, -0.35)):
        o = L.box(30, 3, 22, loc=(-28 + sx * 7, 34, 8), bevel=0.4, mat=conc, name=f"slab{sx}")
        o.rotation_euler = (0, sx * 0.5, rz)
    for k in range(9):
        p0 = Vector((rnd.uniform(-35, 25), rnd.uniform(5, 50), rnd.uniform(1, 10)))
        pts = [tuple(p0)]
        for j in range(4):
            p0 = p0 + Vector((rnd.uniform(-6, 6), rnd.uniform(-6, 6), rnd.uniform(-2, 4)))
            pts.append(tuple(p0))
        L.curve_tube(pts, radius=0.45, name=f"rebar{k}", mat=rust)
    # 작은 부스러기
    for k in range(400):
        x = rnd.uniform(-26, 16); y = rnd.uniform(-6, 30)
        o = L.box(rnd.uniform(0.15, 0.8), rnd.uniform(0.2, 1.0), rnd.uniform(0.15, 0.6), loc=(x, y, 0.1), mat=conc2, name=f"grit{k}")
        o.rotation_euler = (rnd.uniform(0, 3), rnd.uniform(0, 3), rnd.uniform(0, 3))
    # 바퀴벌레
    R = PT.make_roach("roach", pack=True, seed=3)
    root = R["root"]
    ap = L.empty("a_pack"); ap.parent = R["pack"]
    ar = L.empty("a_roach", loc=(0, 0, 1.0)); ar.parent = root
    L.empty("a_crack", loc=(-22, 24, 4))
    # 손전등 빛줄기 + 먼지
    spot = bpy.data.lights.new("torch", "SPOT"); spot.energy = 60000; spot.spot_size = math.radians(28); spot.spot_blend = 0.6
    spot.color = (1.0, 0.92, 0.8); spot.shadow_soft_size = 1.0
    so = bpy.data.objects.new("torch", spot); bpy.context.collection.objects.link(so)
    so.location = (30, -30, 45); L.aim(so, Vector((30, -30, 45)), Vector((-8, 12, 0)))
    dust_m = L.glow("dust", (1.0, 0.92, 0.8), 3.0)
    motes = []
    for k in range(140):
        c = Vector((rnd.uniform(-14, 12), rnd.uniform(-4, 22), rnd.uniform(0.5, 9)))
        off = Vector((0, 0, 0))
        o = L.sphere(rnd.uniform(0.012, 0.03), loc=tuple(c + off), mat=dust_m, name=f"mote{k}", seg=8)
        motes.append((o, c + off, rnd.uniform(0, 6)))
    rk = L.area("rimk", (0, 0, 0), (0, 0, 0), 900, 3, (1.0, 0.75, 0.55))
    bpy.data.objects["rimk"].visible_camera = False
    L.area("fill", (-30, -20, 15), (0, 10, 0), 9000, 20, (0.45, 0.55, 0.8))
    L.area("rimr", (-10, 50, 8), (-5, 10, 2), 6000, 10, (1.0, 0.6, 0.4))
    for n_ in ("fill", "rimr"):
        bpy.data.objects[n_].visible_camera = False
    cam = L.camera((8, -8, 1.6), (-6, 12, 1.0), lens=35, fstop=2.8, focus=20)
    N = s["frames"]

    def update(f):
        # 경로: 틈(-22,24) → 앞으로(4,2), 120~150 멈춤 후 살짝 방향 틀기
        def pos(tt):
            a = Vector((-22, 24, 0)); b = Vector((-10, 13, 0)); c = Vector((4, 3, 0))
            if tt < 0.5:
                return a.lerp(b, tt / 0.5)
            return b.lerp(c, (tt - 0.5) / 0.5)
        if f < 120:
            tt = 0.5 * (f / 120.0)
        elif f < 150:
            tt = 0.5
        else:
            tt = 0.5 + 0.5 * sm((f - 150) / 150.0) * 0.9
        p = pos(tt)
        nxt = pos(min(1.0, tt + 0.01))
        dirv = (nxt - p)
        yaw = math.atan2(dirv.y, dirv.x) if dirv.length > 1e-4 else root.rotation_euler.z
        if 120 <= f < 150:
            yaw = root.rotation_euler.z + 0.004 * math.sin(f * 0.3)
        root.location = p
        root.rotation_euler = (0, 0, yaw)
        hd0 = Vector((math.cos(yaw), math.sin(yaw), 0))
        rko = bpy.data.objects["rimk"]; rko.location = p - hd0 * 8 + Vector((0, 0, 4)); L.aim(rko, rko.location, p)
        moving = not (120 <= f < 150)
        PT.gait(R, f * 0.55 if moving else 120 * 0.55, amp=1.0 if moving else 0.0)
        if not moving:
            for a, sy in R["ants"]:
                a.rotation_euler = (0.25 * math.sin(f * 0.25 + sy), 0.15 * math.sin(f * 0.4), sy * 0.35 * math.sin(f * 0.18))
        R["led"].node_tree.nodes["Emission"].inputs[1].default_value = 25.0 if (f // 10) % 2 == 0 else 2.0
        R["sig"].node_tree.nodes["Emission"].inputs[1].default_value = 0.0
        for o, c, ph in motes:
            o.location = c + Vector((math.sin(f * 0.02 + ph) * 1.2, math.cos(f * 0.015 + ph) * 1.0, math.sin(f * 0.01 + ph * 2) * 0.8 - 0.01 * f))
        u = f / (N - 1); e = sm(u)
        rp = root.location.copy()
        hd = Vector((math.cos(yaw), math.sin(yaw), 0))
        sd = Vector((-hd.y, hd.x, 0))
        cp = rp + hd * (7.5 - 1.5 * e) + sd * (5.0 - 2.0 * e) + Vector((0, 0, 3.6 - 1.4 * e))
        L.aim(cam, cp, rp + Vector((0, 0, 0.7)))
        cam.data.dof.focus_distance = (cp - rp).length
    return update
