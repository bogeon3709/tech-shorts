"""달 핵폭발 (1장 훅·1장): 검은 우주에 반쯤 빛나는 거대한 달(울퉁불퉁 구덩이). 카메라가 밝은 쪽과 어두운 쪽 경계로
천천히 다가가고, 230 에 경계선 위에서 하얀 섬광 — 달 표면이 한순간 하얗게 밝혀지고, 반구 모양 빛나는 먼지 껍질이
사방으로 부풀며 퍼져 나감(공기가 없어 버섯구름 없음). 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as PT
from parts import sm
from film import lib3d as L
from mathutils import Vector
import bpy

ANCHORS = []
T0 = 230
R = 17.37   # 1 = 100km


def build(s):
    PT.reset(s)
    PT.look(exposure=0.0, bloom=0.7)
    PT.space_world(star_strength=0.5)
    F = 720   # 장면 시간표는 720프레임 기준 — 실제 프레임 수(s["frames"])로 늘이고 줄임
    n = Vector((0.12, -0.97, 0.2)).normalized()
    u = n.cross(Vector((0, 0, 1))).normalized(); v = n.cross(u).normalized()
    sun_dir = -(u * 0.3 - v * 0.95).normalized()
    PT.sun(direction=sun_dir, energy=4.5, angle=0.5)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=256, ring_count=128, radius=R)
    moon = bpy.context.object; moon.name = "moon"; bpy.ops.object.shade_smooth()
    tex = bpy.data.textures.new("mcr", "VORONOI"); tex.noise_scale = 0.06; tex.distance_metric = "DISTANCE"
    d = moon.modifiers.new("d", "DISPLACE"); d.texture = tex; d.strength = 0.12; d.mid_level = 0.3
    moon.data.materials.append(PT.moon_mat("moon", scale=R * 0.5))
    # 폭발 지점: 밝음/어둠 경계 근처, 카메라 쪽
    site = n * R
    fb = PT.fireball_mat("mfb", 0.0)
    core = L.sphere(1.0, loc=site, mat=fb.m, name="core", seg=32); core.scale = (0.001,) * 3; core.visible_shadow = False
    pl = PT.plasma_volume("dust", inner=(1.0, 0.95, 0.85), outer=(0.85, 0.75, 0.62), streaks=9.0)
    dome = L.sphere(1.0, loc=site, mat=pl.m, name="dome", seg=32); dome.scale = (0.001,) * 3; dome.visible_shadow = False
    dome.rotation_euler = n.to_track_quat("Z", "Y").to_euler()
    flash = PT.point("flash", site + n * 0.6, 0, (1.0, 0.95, 0.88), r=0.2)
    glowp = PT.point("glow", site + n * 2.0, 0, (1.0, 0.85, 0.7), r=1.0)
    # 먼지 바닥 고리 (표면에 깔리며 퍼지는 밝은 원)
    def ring_alpha(nt):
        tc = nt.n("ShaderNodeTexCoord")
        ln = nt.n("ShaderNodeVectorMath", _operation="LENGTH"); nt.l(tc.outputs["Object"], ln.inputs[0])
        nz = nt.n("ShaderNodeTexNoise", Scale=6.0, Detail=4.0); nt.l(tc.outputs["Object"], nz.inputs["Vector"])
        r = ln.outputs["Value"]
        a = nt.math("MULTIPLY", nt.mr(r, 0.4, 0.95, 0.0, 1.0, "SMOOTHSTEP"), nt.mr(r, 1.0, 0.92))
        return nt.math("MULTIPLY", a, nt.mr(nz.outputs["Fac"], 0.35, 0.7))
    rg = PT.emit_alpha("ring", (1.0, 0.92, 0.8), 0.0, ring_alpha)
    bpy.ops.mesh.primitive_circle_add(vertices=96, radius=1.0, fill_type="TRIFAN", location=(0, 0, 0))
    ring = bpy.context.object; ring.name = "ring"; ring.data.materials.append(rg.m)
    ring.location = site + n * 0.05; ring.rotation_euler = n.to_track_quat("Z", "Y").to_euler(); ring.scale = (0.001,) * 3
    ring.visible_shadow = False
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=50)
    cam.data.clip_end = 2000
    PT.portrait_lens(cam, s, 0.6)

    def update(f):
        t = f / max(1, F - 1)
        # 멀리(달 전체) → 폭발 지점 쪽으로 다가감
        e = sm(t / 0.75)
        dist = 95 - 62 * e
        c = (n * (0.25 + 0.35 * e) + u * 0.92 + v * 0.1 * (1 - e)).normalized()
        p = c * (R + dist)
        tgt = Vector((0, 0, 0)).lerp(site, 0.3 + 0.55 * e)
        L.aim(cam, p, tgt)
        dd = f - T0
        if dd < 0:
            core.scale = (0.001,) * 3; dome.scale = (0.001,) * 3; ring.scale = (0.001,) * 3
            flash.data.energy = 0; glowp.data.energy = 0
            return
        sp = math.exp(-dd / 8.0)
        flash.data.energy = 6e5 * sp + 2e3 * math.exp(-dd / 120)
        core.scale = (0.15 + 0.5 * sm(dd / 20),) * 3
        core.hide_render = dd > 70
        fb.t.nodes["em"].inputs["Strength"].default_value = 60 * sp + 6 * math.exp(-dd / 40)
        fb.t.nodes["nz"].inputs["W"].default_value = dd * 0.03
        rd = 0.3 + 5.5 * (1 - math.exp(-dd / 110.0))
        dome.scale = (rd,) * 3
        pl.t.nodes["k"].inputs[1].default_value = (60 * math.exp(-dd / 15) + 6.0 * math.exp(-dd / 260)) / rd
        pl.t.nodes["nz"].inputs["W"].default_value = dd * 0.003
        pl.t.nodes["cr"].inputs[0].default_value = 0.8 * sm(dd / 100)
        rr = 0.5 + 11.0 * (1 - math.exp(-dd / 160.0))
        ring.scale = (rr,) * 3; ring.hide_render = True
        rg.t.nodes["em"].inputs["Strength"].default_value = 6.0 * math.exp(-dd / 25) + 0.8 * math.exp(-dd / 300)
        glowp.data.energy = 8e3 * math.exp(-dd / 60)
    return lambda f: update(f * 719.0 / max(1, s["frames"] - 1))
