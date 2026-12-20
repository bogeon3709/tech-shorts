"""구름 씨 뿌리기 (3·4장): 햇빛 밝은 구름 바다 위, 4발 프로펠러 수송기(표식 없음)가 날아가며 날개 밑에서 빛나는 불꽃통을 줄줄이 떨어뜨림.
불꽃 꼬리가 아래 뭉게구름 속으로 파고들고(100~), 구름은 점점 부풀어 오르고 아래가 어두워지며 속에서 번개가 번쩍(450~).
카메라: 비행기 옆 뒤에서 따라가다 → 아래로 떨어지는 불꽃을 보며 구름 쪽으로. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm
from film import lib3d as L
from mathutils import Vector
import bpy

ANCHORS = []
ALT = 3200.0


def build(s):
    P.reset(s)
    P.look(exposure=0.0, bloom=0.7)
    bpy.context.scene.cycles.volume_bounces = 2
    F = 720
    rnd = random.Random(61)
    w, _ = P.day_sky(elev=18, rot=250, strength=0.12, haze=0.8)
    P.sun(direction=Vector((-0.6, 0.6, -0.35)).normalized(), energy=6.0, angle=0.6, color=(1.0, 0.88, 0.72))
    clouds = []
    for k in range(16):
        cv = P.cloud_volume(f"cu{k}", density=0.0035, scale=1.3, dark=0.0, aniso=0.55)
        x, y = rnd.uniform(-5000, 5000), rnd.uniform(-1500, 9000)
        r = rnd.uniform(900, 1600)
        o = L.sphere(1.0, loc=(x, y, 1700), mat=cv.m, name="cu", seg=24)
        o.scale = (r, r * rnd.uniform(0.8, 1.2), r * 0.7)
        clouds.append((o, cv, r, Vector((x, y, 1700))))
    # 아래 구름 바다 (넓고 얇은 층)
    deck = P.cloud_volume("deck", density=0.004, scale=2.2, dark=0.0, aniso=0.5)
    dv = L.sphere(1.0, loc=(0, 3000, 1000), mat=deck.m, name="deck", seg=32); dv.scale = (70000, 70000, 500)
    plane, props = P.plane_c130(name="c130", scale=1.0)
    flare_m = L.glow("flare", (1.0, 0.75, 0.4), 40.0)
    smoke_m = L.principled("smk", (0.9, 0.9, 0.9), rough=0.9)
    smoke_m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.35
    flares = []
    for k in range(40):
        o = L.sphere(1.6, mat=flare_m, name="flare", seg=12); o.visible_shadow = False
        tr = L.cyl(0.3, 1.0, mat=smoke_m, name="ftrail", verts=8); tr.visible_shadow = False
        flares.append((o, tr, 60 + k * 11, rnd.choice((-13, -6.5, 6.5, 13)) * 0.8, rnd.uniform(-2, 2)))
    bolt = P.point("bolt", (0, 4000, 1500), 0, (0.75, 0.8, 1.0), r=300)
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=35, fstop=8, focus=80)
    cam.data.clip_end = 200000
    P.portrait_lens(cam, s, 0.72)
    v = 0.14 * 30

    def ppos(f):
        return Vector((0, -600 + f * v, ALT + 30 * math.sin(f * 0.01)))

    def update(f):
        t = f / (F - 1)
        pp = ppos(f)
        plane.location = pp; plane.rotation_euler = (0.02 * math.sin(f * 0.02), 0.05 * math.sin(f * 0.013), 0)
        for h in props:
            h.rotation_euler.y = f * 1.7
        grow = sm((f - 150) / 500)
        dark = sm((f - 300) / 300)
        for o, cv, r, c in clouds:
            o.scale = (r * (1 + 0.2 * grow), r * (1 + 0.2 * grow), r * 0.7 * (1 + 0.45 * grow))
            o.location = c + Vector((0, 0, r * 0.15 * grow))
            cv.t.nodes["dk"].inputs[1].default_value = 0.9 * dark
            cv.t.nodes["mp"].inputs["Location"].default_value = (0, 0, -f * 0.0015)
        deck.t.nodes["mp"].inputs["Location"].default_value = (f * 0.0008, 0, 0)
        for o, tr, t0, dx, dy in flares:
            e = f - t0
            o.hide_render = e < 0 or e > 260; tr.hide_render = o.hide_render
            if e < 0:
                continue
            p0 = ppos(t0) + Vector((dx, 2 + dy, -1))
            g = e / 30.0
            p = p0 + Vector((0, v * 0.6 * g * 30 * (1 - math.exp(-g)) / max(g, 1e-3) * g * 0.03, -0.5 * 9.8 * g * g * 30))
            p = p0 + Vector((0, v * 25 * (1 - math.exp(-g * 0.8)), -140 * g * g))
            o.location = p
            vel = Vector((0, v * 25 * 0.8 * math.exp(-g * 0.8), -280 * g)).normalized()
            ln = 6 + 40 * min(1.0, g)
            tr.location = p - vel * ln / 2; tr.scale = (1 + g, 1 + g, ln)
            tr.rotation_euler = vel.to_track_quat("Z", "Y").to_euler()
        fl = 0.0
        for tb in (470, 478, 560, 640):
            if 0 <= f - tb < 5:
                fl = 1.0
        bolt.data.energy = 3e11 * fl
        k = sm((t - 0.35) / 0.35)
        c1 = pp + Vector((-55, -70, 14))
        tg1 = pp + Vector((0, 10, -2))
        c2 = pp + Vector((-140, -200, 40))
        tg2 = pp + Vector((0, 300, -700))
        cp = c1.lerp(c2, k); tg = tg1.lerp(tg2, k)
        L.aim(cam, cp, tg)
        cam.data.dof.focus_distance = (cp - (pp)).length
    return lambda f: update(f * 719.0 / max(1, s["frames"] - 1))
