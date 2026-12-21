"""지구 (마무리): 우주에서 본 지구 — 낮쪽엔 유럽·아프리카·지중해, 가장자리 푸른 대기, 밤쪽 도시 불빛.
지구와 해 사이에 얇게 반짝이는 거울 조각 수천 개가 띠를 이루며 천천히 펼쳐짐(지구를 식히는 기술의 상징, 300~).
카메라: 지중해 위에서 천천히 뒤로 빠지며 지구 전체. 단위 1 = 1000km. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm
from film import lib3d as L
from mathutils import Vector
import bpy

ANCHORS = []


def build(s):
    P.reset(s)
    P.look(exposure=0.0, bloom=0.8)
    F = 720
    rnd = random.Random(2)
    P.space_world(stars=True, star_strength=0.8)
    med = Vector(P.NP.latlon(36, 18, 1.0)).normalized()
    side = med.cross(Vector((0, 0, 1))).normalized()
    sd = -(med * 0.75 + side * 0.66).normalized()
    P.sun(direction=sd, energy=6.0, angle=0.5)
    # 지중해 쪽이 카메라를 보게 돌림 (텍스처 +X = 경도 180)
    g, e = P.earth(R=6.371, sun_dir=tuple(sd), rot=(0, 0, 0), lights=1.0, atmo=1.2)
    for ch in g.children:
        if ch.name.startswith("clouds"):
            ch.hide_render = True
    mir = L.principled("mirror", (0.95, 0.85, 0.6), metal=1.0, rough=0.1)
    mb = mir.node_tree.nodes["Principled BSDF"]; mb.inputs["Emission Color"].default_value = (1.0, 0.8, 0.5, 1); mb.inputs["Emission Strength"].default_value = 2.5
    bpy.ops.mesh.primitive_plane_add(size=1.0)
    mp = bpy.context.object; mp.data.materials.append(mir); mp.hide_render = True
    shards = []
    for k in range(2500):
        o = bpy.data.objects.new("m", mp.data); bpy.context.collection.objects.link(o)
        o.visible_shadow = False
        a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(7.8, 9.2)
        up = Vector((0, 0, 1)); ax1 = med.cross(up).normalized(); ax2 = ax1.cross(med).normalized()
        ring_n = (med * 0.3 + ax2).normalized()
        q1 = ring_n.cross(Vector((1, 0, 0))).normalized(); q2 = ring_n.cross(q1).normalized()
        base = (q1 * math.cos(a) + q2 * math.sin(a)) * r + ring_n * rnd.uniform(-0.15, 0.15)
        o.scale = (0.06,) * 3
        o.rotation_euler = (rnd.uniform(-0.3, 0.3) + math.pi / 2, rnd.uniform(-0.3, 0.3), rnd.uniform(0, 3))
        shards.append((o, base, rnd.uniform(0, 1)))
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=35)
    cam.data.clip_end = 1000
    P.portrait_lens(cam, s, 0.7)
    tgt0 = med * 6.371

    def update(f):
        t = f / (F - 1)
        g.rotation_euler.z = f * 0.0002
        for o, b, ph in shards:
            u = sm((f - 300 - ph * 160) / 120)
            o.hide_render = u <= 0.001
            o.location = b * (0.6 + 0.4 * u)
            o.scale = (0.06 * u,) * 3
            o.rotation_euler.z += 0.0
        u = sm(t)
        d = 9.5 + 22 * u
        cp = (med + side * 0.15 + Vector((0, 0, 0.1))).normalized() * d
        tg = tgt0.lerp(Vector((0, 0, 0)), u)
        L.aim(cam, cp, tg)
    return lambda f: update(f * 719.0 / max(1, s["frames"] - 1))
