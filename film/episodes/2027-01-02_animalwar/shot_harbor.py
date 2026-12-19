"""해군 항구의 돌고래 (돌고래 장·마무리): 해 질 녘 군항. 오른쪽에 거대한 회색 군함 옆구리, 왼쪽 멀리 부두와 크레인 실루엣.
고무보트에 탄 조련사 둘 옆에서 돌고래가 물 위로 크게 뛰어올랐다 들어가기를 반복(물보라). 카메라: 수면 가까이 낮게 천천히 옆으로 흐름. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm
from film import lib3d as L
from mathutils import Vector
import bpy
from shot_glide import ship

ANCHORS = []


def build(s):
    P.reset(s)
    P.look(exposure=0.2, bloom=0.4)
    F = 720
    rnd = random.Random(4)
    w, _ = P.day_sky(elev=5, rot=250, strength=0.08, haze=3.0)
    sdir = Vector((0.7, 0.55, -0.12)).normalized()
    P.sun(direction=sdir, energy=3.5, angle=2.0, color=(1.0, 0.7, 0.45))
    sea, wvc = P.ocean(size=20000, loc=(0, 0, 0), sub=800)
    sea.modifiers["wv"].strength = 0.5
    sea.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.01, 0.035, 0.045, 1)
    navy = L.add_bump(L.principled("navy", (0.2, 0.22, 0.24), rough=0.55), "noise", 1.5, 0.4, 0.03)
    dark = L.principled("dark", (0.04, 0.04, 0.05), rough=0.5)
    sh = ship((70, 260, 0), navy, dark); sh.scale = (1.6, 1.6, 1.6); sh.rotation_euler = (0, 0, 0.15)
    # 부두 + 크레인
    conc = L.principled("pier", (0.25, 0.24, 0.22), rough=0.8)
    L.box(200, 14, 3, loc=(-60, 170, 1.0), mat=conc, name="pier")
    steel = L.principled("crane", (0.12, 0.1, 0.08), metal=0.6, rough=0.5)
    for k in range(3):
        x = -120 + k * 45
        L.box(2, 2, 40, loc=(x, 172, 20), mat=steel, name="tower")
        L.box(40, 1.6, 1.6, loc=(x + 12, 172, 40), mat=steel, name="boom")
    # 고무보트 + 조련사 둘
    boat = L.empty("boat", loc=(-6, 14, 0.25))
    rub = L.principled("rubber", (0.06, 0.06, 0.07), rough=0.6)
    for sx in (-0.8, 0.8):
        L.cyl(0.32, 4.2, loc=(sx, 0, 0.1), rot=(math.pi / 2, 0, 0), mat=rub, parent=boat, name="tube", verts=16)
    L.box(1.6, 4.0, 0.1, loc=(0, 0, -0.1), mat=rub, parent=boat, name="hull")
    coat = L.principled("vest", (0.15, 0.16, 0.12), rough=0.8)
    for k, (x, y) in enumerate(((-0.3, 0.8), (0.35, -0.9))):
        o = P.person((x, y, -0.05), h=1.75, rot=0.4 + k, mat=coat, seed=40 + k, arm_up=(k == 0)); o.parent = boat
    # 돌고래 + 물보라
    dm = P.dolphin_mat()
    dol, tail = P.dolphin(dm, "harbor_dolphin")
    spm = L.principled("spray", (0.9, 0.95, 1.0), rough=0.1)
    spm.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 0.6
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1.0)
    dp = bpy.context.object; dp.data.materials.append(spm); dp.hide_render = True
    drops = []
    for k in range(260):
        o = bpy.data.objects.new("drop", dp.data); bpy.context.collection.objects.link(o)
        o.scale = (rnd.uniform(0.02, 0.06),) * 3; o.visible_shadow = False
        drops.append((o, Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(0.8, 2.2))).normalized() * rnd.uniform(2, 6), rnd.randrange(2)))
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=30, fstop=4, focus=14)
    cam.data.clip_end = 30000
    P.portrait_lens(cam, s, 0.7)
    JUMP = 150   # 한 번 뛰는 주기(프레임)

    def dpos(f):
        k = int(f // JUMP); u = (f % JUMP) / JUMP
        x0 = -2 + 6 * ((k % 3) - 1)
        y = 12 + 2.5 * (k % 2)
        # 물속 (u<0.35) → 뛰어오름 (0.35~0.75) → 다시 물속
        if u < 0.35:
            v = u / 0.35
            return Vector((x0 - 6 + 4 * v, y, -1.5 + 0.8 * v)), k, u
        if u < 0.75:
            v = (u - 0.35) / 0.4
            return Vector((x0 - 2 + 5 * v, y, -0.7 + 4.6 * 4 * v * (1 - v))), k, u
        v = (u - 0.75) / 0.25
        return Vector((x0 + 3 + 3 * v, y, -0.7 - 1.0 * v)), k, u

    def update(f):
        t = f / (F - 1)
        wvc.location = (f * 0.03, f * 0.02, 0)
        p, k, u = dpos(f); q, _, _ = dpos(f + 1.5)
        d = (q - p)
        d = d.normalized() if d.length > 1e-6 else Vector((1, 0, 0))
        dol.location = p
        dol.rotation_euler = d.to_track_quat("Y", "Z").to_euler()
        tail.rotation_euler = (0.4 * math.sin(f * 0.3), 0, 0)
        # 물보라: 나올 때(u≈0.35), 들어갈 때(u≈0.75)
        for o, v, which in drops:
            u0 = 0.35 if which == 0 else 0.75
            ft = (u - u0) * JUMP / 30.0
            if ft < 0 or ft > 1.0:
                o.hide_render = True; continue
            src, _, _ = dpos(k * JUMP + u0 * JUMP)
            src = Vector((src.x, src.y, 0.0))
            o.hide_render = False
            o.location = src + v * ft + Vector((0, 0, -0.5 * 9.8 * ft * ft))
        boat.location = (-6, 14, 0.25 + 0.05 * math.sin(f * 0.05)); boat.rotation_euler = (0.02 * math.sin(f * 0.04), 0.03 * math.sin(f * 0.05), 0.3)
        cp = Vector((-12 + 8 * t, -1 + 1.5 * t, 1.1 + 0.3 * math.sin(t * 2)))
        tg = Vector((-1 + 4 * t, 16, 1.6))
        L.aim(cam, cp, tg)
        cam.data.dof.focus_distance = (cp - Vector((p.x, p.y, 1))).length
    return lambda f: update(f * 719.0 / max(1, s["frames"] - 1))
