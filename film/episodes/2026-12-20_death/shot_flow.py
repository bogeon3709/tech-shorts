"""혈관 속 (2장·훅 보조): 카메라가 굽이진 혈관 안을 지나감. 0~120 피가 멈춘 상태: 벽은 창백한 회보라, 적혈구들이
가라앉아 멈춰 있음 → 120~ 펌프 박동에 맞춰 적혈구가 쏟아지듯 흐르기 시작, 벽이 붉게 살아나며 박동마다 살짝 부풂.
0~419."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as PT
from film import lib3d as L
from mathutils import Vector
import bpy, bmesh

ANCHORS = ["a_rbc"]


def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def cpath(u):
    """혈관 중심선 (u: 0~1 → 길이 약 12)."""
    return Vector((0.8 * math.sin(u * 7.0), u * 12.0, 0.5 * math.sin(u * 5.0 + 1)))


def build(s):
    PT.reset()
    PT.look(exposure=0.0, bloom=0.4)
    L.world("studio_small_09", strength=0.0, rot=0.0, bg=(0.0, 0.0, 0.0))
    rnd = random.Random(7)
    R = 0.55
    # 혈관 벽 (관 메시)
    me = bpy.data.meshes.new("vessel"); bm = bmesh.new()
    NU, NV = 300, 48
    rows = []
    for i in range(NU + 1):
        u = i / NU; c = cpath(u); t = (cpath(min(1, u + 0.001)) - cpath(max(0, u - 0.001))).normalized()
        a = t.orthogonal().normalized(); b = t.cross(a)
        row = []
        for j in range(NV):
            th = j * 2 * math.pi / NV
            rr = R * (1 + 0.06 * math.sin(u * 40 + th * 3))
            row.append(bm.verts.new(c + (a * math.cos(th) + b * math.sin(th)) * rr))
        rows.append(row)
    for i in range(NU):
        for j in range(NV):
            bm.faces.new((rows[i][j], rows[i][(j + 1) % NV], rows[i + 1][(j + 1) % NV], rows[i + 1][j]))
    bm.normal_update(); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    wall = L.principled("wall", (0.55, 0.45, 0.5), rough=0.35, coat=0.8, coat_rough=0.1, sss=0.7, sss_radius=(1, 0.3, 0.25), emit=(1.0, 0.25, 0.2), estr=0.0)
    wall.node_tree.nodes["Principled BSDF"].inputs["Subsurface Scale"].default_value = 0.1
    L.add_bump(wall, "noise", 6, 0.4, 0.01)
    me.materials.append(wall)
    vo = bpy.data.objects.new("vessel", me); bpy.context.collection.objects.link(vo)
    wb = wall.node_tree.nodes["Principled BSDF"]
    # 적혈구 (오목한 원반) 메시 공유
    rme = bpy.data.meshes.new("rbc"); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=1.0)
    for v in bm.verts:
        r = math.hypot(v.co.x, v.co.y)
        v.co.z *= 0.35 * (0.35 + 1.4 * r * r)
    bm.to_mesh(rme); bm.free()
    for p in rme.polygons: p.use_smooth = True
    rm = L.principled("rbcm", (0.7, 0.04, 0.04), rough=0.3, coat=0.6, sss=0.8, sss_radius=(1, 0.15, 0.1))
    rm.node_tree.nodes["Principled BSDF"].inputs["Subsurface Scale"].default_value = 0.05
    rme.materials.append(rm)
    C = []
    for k in range(700):
        u = rnd.random(); th = rnd.uniform(0, 6.28); rr = R * 0.8 * math.sqrt(rnd.random())
        o = bpy.data.objects.new("c", rme); bpy.context.collection.objects.link(o)
        sc = rnd.uniform(0.07, 0.09); o.scale = (sc, sc, sc)
        o.rotation_euler = (rnd.uniform(0, 3), rnd.uniform(0, 3), rnd.uniform(0, 3))
        C.append(dict(o=o, u=u, th=th, rr=rr, sp=rnd.uniform(0.8, 1.2), spin=Vector((rnd.uniform(-2, 2), rnd.uniform(-2, 2), rnd.uniform(-2, 2))), rot0=o.rotation_euler.copy()))
    L.empty("a_rbc", loc=tuple(cpath(0.12) + Vector((0.1, 0, 0))))
    lamp = bpy.data.lights.new("headlamp", "SPOT"); lamp.energy = 120; lamp.spot_size = math.radians(80); lamp.spot_blend = 0.8; lamp.color = (1.0, 0.85, 0.8); lamp.shadow_soft_size = 0.2
    lo = bpy.data.objects.new("headlamp", lamp); bpy.context.collection.objects.link(lo)
    cam = L.camera((0, 0, 0), (0, 1, 0), lens=22, fstop=2.0, focus=1.5)
    N = s["frames"]
    # 흐름 누적 위치
    S = []; pos = 0.0
    for f in range(N + 1):
        on = sm((f - 120) / 30)
        pulse = 0.6 + 0.4 * max(0.0, math.sin(f * 2 * math.pi / 26)) ** 2
        pos += 0.0022 * on * pulse
        S.append((pos, on, pulse))

    def update(f):
        pos, on, pulse = S[min(f, N)]
        for c in C:
            u = c["u"] + pos * c["sp"]
            u = u % 1.0
            cc = cpath(u); t = (cpath(min(1, u + 0.001)) - cpath(max(0, u - 0.001))).normalized()
            a = t.orthogonal().normalized(); b = t.cross(a)
            sink = (1 - on) * 0.6        # 멈춰 있을 땐 아래로 가라앉음
            th = c["th"]
            off = (a * math.cos(th) + b * math.sin(th)) * c["rr"] * (1 - 0.3 * sink) + Vector((0, 0, -R * 0.45 * sink))
            c["o"].location = cc + off
            c["o"].rotation_euler = (c["rot0"].x + c["spin"].x * pos * 3, c["rot0"].y + c["spin"].y * pos * 3, c["rot0"].z)
        wb.inputs["Base Color"].default_value = (0.55 + 0.25 * on, 0.45 - 0.3 * on, 0.5 - 0.32 * on, 1)
        wb.inputs["Emission Strength"].default_value = 0.08 * on * pulse
        vo.scale = (1 + 0.02 * on * pulse, 1, 1 + 0.02 * on * pulse)
        t = f / (N - 1)
        cu = 0.03 + 0.09 * sm(t) + pos * 0.25
        p = cpath(cu) + Vector((0.08, 0, 0.12))
        tgt = cpath(cu + 0.05)
        L.aim(cam, p, tgt); lo.location = p; L.aim(lo, p, tgt)
        cam.data.dof.focus_distance = 1.2
    return update
