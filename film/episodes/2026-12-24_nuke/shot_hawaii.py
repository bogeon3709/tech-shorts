"""하와이 해변 구경 파티 (훅·2장): 한밤 호놀룰루 해변, 모래 위 사람들 실루엣이 남서쪽 바다 하늘을 봄. 왼쪽으로 휘어진
해안선을 따라 주황 가로등·호텔 창 불빛. 100 에 하늘 전체가 대낮처럼 하얗게 터지고(바다·모래·사람이 환해짐),
초록빛 → 핏빛 붉은 하늘로 바뀌며 붉은·초록 오로라 커튼이 피어남. 그사이 가로등이 하나둘 깜빡이다 꺼짐. 카메라:
사람들 뒤에서 천천히 다가가며 하늘로 고개를 듦. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as PT
from parts import sm
from film import lib3d as L
from mathutils import Vector
import bpy
import numpy as np

ANCHORS = []
T0 = 100


def build(s):
    PT.reset(s)
    PT.look(exposure=0.0, bloom=0.7)
    F = 720   # 장면 시간표는 720프레임 기준 — 실제 프레임 수(s["frames"])로 늘이고 줄임
    rnd = random.Random(7)
    fdir = Vector((0.35, 1.0, 0.27)).normalized()
    sky = PT.night_sky(fdir)
    # 모래 (바다 쪽으로 기울고, 왼쪽으로 해안선이 휘어 나감)
    n = 260; size = 260.0
    xs = np.linspace(-size / 2, size / 2, n)
    X, Y = np.meshgrid(xs, xs)
    shore = 3.0 + 0.0022 * np.minimum(X, 0) ** 2 * 1.0 + 0.25 * np.minimum(X, 0)   # 왼쪽으로 갈수록 바다선이 앞으로(+y) 휘어짐
    shore = 3.0 + 2.2 * np.maximum(-X - 8, 0)
    Hh = np.clip((shore - Y) * 0.06, -0.6, 1.2) + 0.04 * PT.fbm(n, 5, seed=2) * 4
    Hh = Hh - 0.3
    sand_m = L.add_bump(L.principled("sand", (0.55, 0.48, 0.38), rough=0.85), "noise", 30, 0.4, 0.01)
    PT.heightfield(Hh.astype(np.float32), size, mat=sand_m, name="sand")
    oc, wvc = PT.ocean(size=900, loc=(0, 300, -0.35), sub=500)
    # 거품선
    foam = PT.emit_alpha("foam", (0.8, 0.85, 0.9), 0.0, lambda nt: nt.mr(nt.n("ShaderNodeTexNoise", Scale=2.0, Detail=4.0).outputs["Fac"], 0.5, 0.7, 0.0, 0.8))
    foam_b = L.principled("foamb", (0.85, 0.88, 0.9), rough=0.6)
    # 해안 가로등 (주황 나트륨등) + 호텔 불빛
    pole_m = L.principled("pole", (0.05, 0.05, 0.055), metal=0.6, rough=0.5)
    lamps = []
    for k in range(18):
        u = k / 17.0
        x = -13 - 55 * u - 20 * u * u; y = -6 + 150 * u
        g = L.empty("lamp", loc=(x, y, 0.4))
        L.cyl(0.08, 6.0, loc=(0, 0, 3.0), mat=pole_m, parent=g, name="pole", verts=10)
        L.box(0.9, 0.1, 0.08, loc=(0.4, 0, 6.0), mat=pole_m, parent=g, name="arm")
        bm = L.glow(f"bulb{k}", (1.0, 0.55, 0.18), 30.0)
        L.box(0.45, 0.22, 0.1, loc=(0.75, 0, 5.92), mat=bm, parent=g, name="bulb")
        lt = PT.point(f"lt{k}", (x + 0.75, y, 0.4 + 5.6), 900, (1.0, 0.55, 0.2), r=0.15)
        lamps.append((bm, lt, T0 + 8 + rnd.uniform(0, 70), rnd.random()))
    # 호텔 건물 (먼 해안, 창 불빛)
    win = PT.NT("win")
    tcw = win.n("ShaderNodeTexCoord")
    br = win.n("ShaderNodeTexBrick", Scale=1.0); br.inputs["Mortar Size"].default_value = 0.25; br.inputs["Brick Width"].default_value = 1.2; br.inputs["Row Height"].default_value = 1.0
    br.inputs["Color1"].default_value = (1, 1, 1, 1); br.inputs["Color2"].default_value = (0, 0, 0, 1); br.inputs["Mortar"].default_value = (0, 0, 0, 1)
    br.inputs["Scale"].default_value = 0.6
    win.l(tcw.outputs["Object"], br.inputs["Vector"])
    wnz = win.n("ShaderNodeTexWhiteNoise");
    fl = win.n("ShaderNodeMath", _operation="FLOOR")
    sc3 = win.n("ShaderNodeVectorMath", _operation="SCALE"); win.l(tcw.outputs["Object"], sc3.inputs[0]); sc3.inputs["Scale"].default_value = 0.6
    vf = win.n("ShaderNodeVectorMath", _operation="FLOOR"); win.l(sc3.outputs[0], vf.inputs[0]); win.l(vf.outputs[0], wnz.inputs["Vector"])
    on = win.math("MULTIPLY", win.math("GREATER_THAN", wnz.outputs["Value"], 0.45), br.outputs["Fac"])
    on = win.math("MULTIPLY", on, win.math("LESS_THAN", br.outputs["Fac"], 0.99))
    wb = win.n("ShaderNodeBsdfPrincipled"); wb.inputs["Base Color"].default_value = (0.05, 0.05, 0.06, 1); wb.inputs["Roughness"].default_value = 0.6
    wb.inputs["Emission Color"].default_value = (1.0, 0.75, 0.45, 1)
    wk = win.n("ShaderNodeMath", "wk", _operation="MULTIPLY"); win.l(on, wk.inputs[0]); wk.inputs[1].default_value = 4.0
    win.l(wk.outputs[0], wb.inputs["Emission Strength"]); win.l(wb.outputs[0], win.out.inputs[0])
    for k in range(10):
        u = 0.15 + 0.85 * k / 9
        x = -70 - 90 * u - 40 * u * u + rnd.uniform(-3, 3); y = 60 + 260 * u + rnd.uniform(-4, 4)
        h = rnd.uniform(20, 55)
        L.box(rnd.uniform(10, 16), rnd.uniform(10, 14), h, loc=(x, y, h / 2), mat=win.m, name="hotel")
    # 멀리 산 능선 (다이아몬드 헤드 느낌 실루엣, 왼쪽 먼 곳)
    rock = L.principled("rock", (0.06, 0.07, 0.05), rough=0.9)
    ridge, _ = PT.heightfield((np.clip(PT.fbm(120, 5, seed=5) * 3 + 0.6, 0, None) * 60 * np.exp(-((np.linspace(-1, 1, 120)[None, :]) ** 2) * 2)).astype(np.float32), 400, loc=(-380, 700, -5), mat=rock, name="ridge")
    # 야자수
    trunk = L.add_bump(L.principled("trunk", (0.12, 0.09, 0.06), rough=0.8), "noise", 8, 0.6, 0.02)
    leaf = L.principled("leaf", (0.03, 0.08, 0.02), rough=0.6, sss=0.0)
    leaf.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 0.0
    for (x, y, h, sd) in ((-9, -3, 10, 1), (-13, 2, 12, 2), (8, -5, 9, 3), (13, 1, 11, 4), (-22, 9, 13, 5), (20, 6, 10, 6)):
        PT.palm((x, y, 0.3), h=h, lean=(rnd.uniform(-1, 1), rnd.uniform(0.5, 1.5)), seed=sd, mat_trunk=trunk, mat_leaf=leaf)
    # 사람들 (실루엣) — 바다 쪽을 봄
    skin = L.principled("ppl", (0.06, 0.05, 0.05), rough=0.6)
    spots = []
    while len(spots) < 30:
        x = rnd.uniform(-12, 18); y = rnd.uniform(-4.0, 2.5)
        if all((x - a) ** 2 + (y - b) ** 2 > 1.4 for a, b in spots):
            spots.append((x, y))
    for k, (x, y) in enumerate(spots):
        PT.person((x, y, 0.06 * (3 - y) - 0.33), h=rnd.uniform(1.55, 1.9), rot=math.pi + rnd.uniform(-0.3, 0.3) + math.atan2(fdir.x, fdir.y) * 0.5,
                  mat=skin, seed=k, arm_up=rnd.random() < 0.15)
    # 오로라 커튼 (높은 하늘)
    aur = []
    for k in range(3):
        am = PT.aurora_mat(f"aur{k}", 0.0, rays=70.0)
        path = []
        for i in range(60):
            u = i / 59
            ang = math.radians(-50 + 110 * u)
            rr = 26000 + 3000 * k + 2000 * math.sin(u * 7 + k)
            path.append((math.sin(ang) * rr, math.cos(ang) * rr, 4500 + 1200 * k))
        aur.append((PT.ribbon(path, 9000 + 1500 * k, am.m, name=f"aur{k}", res=240), am))
    # 섬광 빛 (태양 램프)
    fl_sun = PT.sun(direction=-fdir, energy=0.0, color=(1, 1, 1), angle=3.0)
    moon = PT.sun(direction=(0.3, -0.6, -0.4), energy=0.03, color=(0.6, 0.7, 1.0), angle=1.0)
    cam = L.camera((0, -10, 1.7), (2, 30, 6), lens=24, fstop=4.0, focus=12)
    cam.data.clip_end = 200000
    PT.portrait_lens(cam, s, 0.7)

    def update(f):
        t = f / max(1, F - 1)
        p = Vector((-0.8 + 1.4 * t, -12 + 3.0 * sm(t), 1.75 + 0.25 * t))
        tgt = Vector((-4 + 10 * t, 40, 3 + 11 * sm((f - T0 - 30) / 400)))
        L.aim(cam, p, tgt)
        wvc.location = (f * 0.03, f * 0.02, f * 0.01)
        d = f - T0
        N = sky.t.nodes
        if d < 0:
            fv, bv, col, sun_e = 0.0, 0.0, (1, 1, 1), 0.0
            ab = 0.0
        else:
            spike = math.exp(-d / 9.0)
            fv = 3.5 * spike + 0.7 * math.exp(-d / 60.0) + 0.12 * sm(d / 120) * math.exp(-max(0, d - 300) / 500)
            bv = 40 * spike + 6 * math.exp(-d / 50.0)
            c1 = Vector((1.0, 1.0, 1.0)).lerp(Vector((0.75, 1.0, 0.65)), sm(d / 25))
            col = tuple(c1.lerp(Vector((0.9, 0.06, 0.05)), sm((d - 30) / 110)))
            sun_e = 6.0 * spike + 0.6 * math.exp(-d / 60.0) + 0.1 * sm(d / 120)
            ab = sm((d - 70) / 150)
        N["flash"].inputs[1].default_value = fv
        N["blob"].inputs[1].default_value = bv
        N["fcol"].outputs[0].default_value = (*col, 1)
        N["stars"].inputs[1].default_value = 3.0 * max(0.0, 1 - fv * 2)
        fl_sun.data.energy = sun_e; fl_sun.data.color = col
        for o, am in aur:
            am.t.nodes["em"].inputs[1].default_value = 1.7 * ab
            am.t.nodes["nz"].inputs["W"].default_value = f * 0.003
        for bm, lt, toff, ph in lamps:
            if f < toff:
                v = 1.0
            elif f < toff + 14:
                v = 1.0 if math.sin((f - toff) * (2.1 + ph)) > 0.1 else 0.15
            else:
                v = 0.0
            bm.node_tree.nodes["Emission"].inputs["Strength"].default_value = 30.0 * v if "Emission" in bm.node_tree.nodes else 0
            lt.data.energy = 900 * v
    return lambda f: update(f * 719.0 / max(1, s["frames"] - 1))
