"""스타피시 프라임, 우주에서 본 장면 (훅·2장): 밤의 태평양 위 지구 궤도. 존스턴 섬에서 빛나는 점(미사일)이 솟아 0~60,
고도 400km 에서 하얀 섬광 60, 빛 껍질이 부풀어 오르며 아래 구름·바다를 대낮처럼 밝히고, 지구 자기장선을 따라 붉은
빛 띠가 남북으로 뻗고 양 끝(하와이 근처·남태평양)에 오로라 커튼이 피어남. 지평선 끝엔 새벽 대기 띠. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as PT
from parts import sm
from film import lib3d as L
from mathutils import Vector
import bpy

ANCHORS = []
R = 6.371


def build(s):
    PT.reset(s)
    PT.look(exposure=0.0, bloom=0.8)
    PT.space_world(star_strength=0.6)
    F = 720   # 장면 시간표는 720프레임 기준 — 실제 프레임 수(s["frames"])로 늘이고 줄임
    J = PT.latlon(16.7, -169.5)
    north = Vector((0, 0, 1)); east = north.cross(J).normalized(); nloc = J.cross(east).normalized()
    sun_dir = (J * 0.82 - nloc * 0.55 + east * 0.15).normalized()   # 빛이 가는 방향: 지구 뒤에서 → 지평선 위쪽이 새벽
    PT.earth(R, sun_dir=sun_dir, lights=1.4)
    PT.sun(direction=sun_dir, energy=5.0)
    P = J * (R + 0.4)
    # 미사일 빛점 + 꼬리
    rk = L.sphere(0.012, mat=L.glow("rk", (1.0, 0.75, 0.4), 60), name="rk", seg=12)
    trail_m = PT.emit_alpha("trail", (1.0, 0.6, 0.3), 6.0)
    # 섬광: 불덩이 + 빛 껍질
    fb = PT.fireball_mat("fb", 80.0)
    core = L.sphere(1.0, loc=P, mat=fb.m, name="core", seg=48); core.scale = (0.001,) * 3
    core.visible_shadow = False

    sh = PT.plasma_volume("shell")
    shell = L.sphere(1.0, loc=P, mat=sh.m, name="shell", seg=32); shell.scale = (0.001,) * 3
    shell.visible_shadow = False
    flash = PT.point("flash", P, 0, (1.0, 0.95, 0.9), r=0.05)
    glowl = PT.point("glow", P, 0, (1.0, 0.4, 0.45), r=0.3)
    # 자기장선 (쌍극자: r = L cos²λ) — 존스턴 자오선 주변 여러 가닥
    fl_m = PT.emit_alpha("fline", (1.0, 0.25, 0.35), 0.0)
    lines = []
    rnd = random.Random(4)
    for k in range(31):
        dlon = -12 + 24 * k / 30 + rnd.uniform(-0.4, 0.4)
        Lv = (R + 0.4 + rnd.uniform(-0.12, 0.12)) / (R * math.cos(math.radians(16.7)) ** 2)
        lat_f = math.degrees(math.acos(math.sqrt(1 / Lv)))
        pts = []
        for i in range(61):
            lam = -lat_f + 2 * lat_f * i / 60
            r = Lv * R * math.cos(math.radians(lam)) ** 2
            pts.append(PT.latlon(lam, -169.5 + dlon, r))
        lines.append(L.curve_tube(pts, radius=0.0018, mat=fl_m.m, name="fl"))
    for o in lines:
        o.visible_shadow = False
    # 오로라 커튼: 양 끝 발자국 위도에서
    Lc = (R + 0.4) / (R * math.cos(math.radians(16.7)) ** 2)
    latf = math.degrees(math.acos(math.sqrt(1 / Lc)))
    aur = []
    for sgn, sd in ((1, 1), (-1, 2)):
        am = PT.aurora_mat(f"aur{sd}", 0.0)
        path, ups = [], []
        for i in range(80):
            lo = -169.5 - 16 + 32 * i / 79
            la = sgn * latf + 1.2 * math.sin(i * 0.25 + sd)
            p = PT.latlon(la, lo, R + 0.09)
            path.append(p); ups.append(p.normalized())
        aur.append((PT.ribbon(path, 0.32, am.m, name=f"aur{sd}", res=300, up=ups), am))
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=30)
    cam.data.clip_start = 0.01; cam.data.clip_end = 100
    PT.portrait_lens(cam, s, 0.6)
    ground = J * R

    def update(f):
        t = f / max(1, F - 1)
        # 카메라: 섬 위 높은 궤도에서 천천히 남쪽으로 미끄러지며 고개 듦
        p = J * (R + 1.6 + 0.3 * t) - nloc * (3.3 - 0.7 * t) + east * (1.1 - 1.6 * t)
        tgt = J * (R + 0.45) + nloc * (0.7 + 0.3 * t)
        L.aim(cam, p, tgt)
        fd = f - 60
        # 미사일
        u = sm(f / 60.0)
        rk.location = ground.lerp(P, u ** 0.8)
        rk.hide_render = f >= 60
        # 섬광
        if fd < 0:
            core.scale = (0.001,) * 3; shell.scale = (0.001,) * 3; flash.data.energy = 0; glowl.data.energy = 0
        else:
            e = math.exp(-fd / 10.0)
            flash.data.energy = 400 * e + 6
            rc = 0.02 + 0.08 * sm(fd / 25) * math.exp(-fd / 500)
            core.scale = (rc,) * 3
            fb.t.nodes["em"].inputs["Strength"].default_value = 25 * math.exp(-fd / 20) + 1.2
            fb.t.nodes["nz"].inputs["W"].default_value = fd * 0.02
            rs = 0.03 + 0.75 * (1 - math.exp(-fd / 70.0))
            shell.scale = (rs,) * 3
            sh.t.nodes["k"].inputs[1].default_value = (60 * math.exp(-fd / 12) + 6.0 * math.exp(-fd / 300)) / rs
            sh.t.nodes["nz"].inputs["W"].default_value = fd * 0.004
            sh.t.nodes["nz2"].inputs["W"].default_value = fd * 0.006
            sh.t.nodes["cr"].inputs[0].default_value = 0.85 * sm((fd - 10) / 120)
            glowl.data.energy = 12 * sm(fd / 30) * math.exp(-fd / 400)
        # 자기장선 + 오로라
        fl = sm((fd - 25) / 90) * (0.55 + 0.45 * math.exp(-max(0, fd - 120) / 300))
        fl_m.t.nodes["em"].inputs["Strength"].default_value = 1.3 * fl if fd > 0 else 0
        for o, am in aur:
            a = sm((fd - 40) / 120) * (0.6 + 0.4 * math.exp(-max(0, fd - 200) / 300)) if fd > 0 else 0
            am.t.nodes["em"].inputs[1].default_value = 8.0 * a
            am.t.nodes["nz"].inputs["W"].default_value = f * 0.004
    return lambda f: update(f * 719.0 / max(1, s["frames"] - 1))
