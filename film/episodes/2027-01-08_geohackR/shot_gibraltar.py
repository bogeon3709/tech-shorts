"""지브롤터 댐 (2장): 맑은 한낮, 양쪽 높은 바위 해안(위 = 유럽, 아래 = 아프리카) 사이 해협을 거대한 콘크리트 댐이 가로막음.
왼쪽(대서양)은 댐 꼭대기 가까이 물이 차 있고, 오른쪽(지중해)은 수십 미터 아래로 낮아져 바닥이 드러남.
댐 지중해 쪽 면에선 발전용 물줄기 수십 개가 폭포처럼 쏟아지며 하얀 물안개. 댐 한가운데 높은 탑.
카메라: 대서양 쪽 물 위 낮게 → 댐 꼭대기를 넘어 위로 솟으며 낮아진 지중해와 폭포를 내려다봄. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm
from film import lib3d as L
from mathutils import Vector
import bpy
import numpy as np

ANCHORS = []
DROP = 150.0
W = 3000.0


def build(s):
    P.reset(s)
    P.look(exposure=0.0, bloom=0.5)
    bpy.context.scene.cycles.volume_bounces = 1
    F = 720
    rnd = random.Random(8)
    w, _ = P.day_sky(elev=20, rot=160, strength=0.1, haze=1.4)
    P.sun(direction=Vector((0.35, 0.75, -0.35)).normalized(), energy=5.5, angle=0.8, color=(1.0, 0.85, 0.65))
    # 지형: 해협 (x 방향으로 흐름), 가운데 폭 W, 양쪽 높은 바위
    n, size = 520, 16000.0
    xs = np.linspace(-size / 2, size / 2, n); X, Y = np.meshgrid(xs, xs)
    halfw = W / 2 + 900 * np.clip(np.abs(X) / 7000, 0, 1) ** 2 + 220 * P.fbm(n, 5, seed=4, base=4)
    d = np.abs(Y) - halfw
    land = np.clip(d / 300, 0, 1)
    bed = -60 - 200 * np.clip(-d / 1200, 0, 1) ** 0.8 + 25 * P.fbm(n, 6, seed=2, base=10)
    H = (land * (90 + 420 * np.clip(P.fbm(n, 8, seed=7, base=6) + 0.35, 0, None)) + (1 - land) * bed).astype(np.float32)
    rock = P.NT("rock")
    geo = rock.n("ShaderNodeNewGeometry"); tc = rock.n("ShaderNodeTexCoord")
    sz = rock.n("ShaderNodeSeparateXYZ"); rock.l(geo.outputs["Normal"], sz.inputs[0])
    sp = rock.n("ShaderNodeSeparateXYZ"); rock.l(geo.outputs["Position"], sp.inputs[0])
    nz = rock.n("ShaderNodeTexNoise", Scale=0.004, Detail=10.0); rock.l(tc.outputs["Object"], nz.inputs["Vector"])
    c1 = rock.n("ShaderNodeMix", _data_type="RGBA"); rock.l(nz.outputs["Fac"], c1.inputs[0])
    c1.inputs[6].default_value = (0.45, 0.38, 0.3, 1); c1.inputs[7].default_value = (0.62, 0.55, 0.45, 1)
    veg = rock.math("MULTIPLY", rock.mr(sz.outputs["Z"], 0.8, 0.95), rock.mr(sp.outputs["Z"], 10, 40))
    c2 = rock.n("ShaderNodeMix", _data_type="RGBA"); rock.l(veg, c2.inputs[0]); rock.l(c1.outputs[2], c2.inputs[6]); c2.inputs[7].default_value = (0.16, 0.2, 0.08, 1)
    wet = rock.mr(sp.outputs["Z"], -2, -DROP, 0.0, 1.0)
    c3 = rock.n("ShaderNodeMix", _data_type="RGBA"); rock.l(wet, c3.inputs[0]); rock.l(c2.outputs[2], c3.inputs[6]); c3.inputs[7].default_value = (0.75, 0.72, 0.62, 1)
    pb = rock.n("ShaderNodeBsdfPrincipled", Roughness=0.9); rock.l(c3.outputs[2], pb.inputs["Base Color"])
    nb = rock.n("ShaderNodeTexNoise", Scale=0.05, Detail=8.0); rock.l(tc.outputs["Object"], nb.inputs["Vector"])
    bp = rock.n("ShaderNodeBump", Strength=0.7, Distance=4.0); rock.l(nb.outputs["Fac"], bp.inputs["Height"]); rock.l(bp.outputs[0], pb.inputs["Normal"])
    rock.l(pb.outputs[0], rock.out.inputs[0])
    ter, _ = P.heightfield(H, size, mat=rock.m, name="coast")
    # 바다 두 개: 대서양(x<0, 높음), 지중해(x>0, 낮음)
    sea_m = L.principled("sea", (0.005, 0.03, 0.05), rough=0.06)
    L.add_bump(sea_m, "noise", 0.05, 0.25, 0.6)
    atl = L.box(size / 2, size, 0.1, loc=(-size / 4 - 30, 0, 0), mat=sea_m, name="atlantic")
    med = L.box(size / 2, size, 0.1, loc=(size / 4 + 30, 0, -DROP), mat=sea_m, name="med")
    # 댐
    conc = L.principled("conc", (0.62, 0.6, 0.56), rough=0.75)
    L.add_bump(conc, "noise", 0.3, 0.2, 0.3)
    dam = L.box(60, W + 900, 300, loc=(0, 0, -128), mat=conc, name="dam")
    crest = L.box(70, W + 900, 6, loc=(0, 0, 22), mat=L.principled("road", (0.2, 0.2, 0.21), rough=0.6), name="crest")
    for k in range(40):
        y = -W / 2 + 60 + k * (W - 120) / 39
        L.box(64, 4, 26, loc=(0, y, 8), mat=conc, name="pier")
    tower = L.box(80, 80, 380, loc=(0, 0, 190), mat=conc, name="tower")
    L.box(110, 110, 20, loc=(0, 0, 390), mat=conc, name="towertop")
    for k in range(18):
        L.box(82, 82, 2.5, loc=(0, 0, 30 + k * 20), mat=L.principled(f"band{k}", (0.15, 0.17, 0.2), metal=0.4, rough=0.3), name="band")
    # 폭포 (지중해 쪽 면)
    fall = P.NT("fall")
    tcf = fall.n("ShaderNodeTexCoord"); mpf = fall.n("ShaderNodeMapping", "mp"); fall.l(tcf.outputs["Object"], mpf.inputs[0])
    nzf = fall.n("ShaderNodeTexNoise", Scale=2.0, Detail=6.0); fall.l(mpf.outputs[0], nzf.inputs["Vector"])
    st = fall.n("ShaderNodeMapping"); st.inputs["Scale"].default_value = (6, 6, 0.4); fall.l(tcf.outputs["Object"], st.inputs[0])
    nzs = fall.n("ShaderNodeTexNoise", "nzs", Scale=3.0, Detail=4.0); fall.l(st.outputs[0], nzs.inputs["Vector"])
    a = fall.mr(fall.math("MULTIPLY", nzf.outputs["Fac"], nzs.outputs["Fac"]), 0.08, 0.22, 0.0, 1.0)
    wh = fall.n("ShaderNodeBsdfPrincipled", Roughness=0.4); wh.inputs["Base Color"].default_value = (0.9, 0.95, 0.97, 1)
    wh.inputs["Emission Color"].default_value = (0.8, 0.9, 1.0, 1); wh.inputs["Emission Strength"].default_value = 0.15
    tr = fall.n("ShaderNodeBsdfTransparent"); mx = fall.n("ShaderNodeMixShader"); fall.l(a, mx.inputs[0]); fall.l(tr.outputs[0], mx.inputs[1]); fall.l(wh.outputs[0], mx.inputs[2])
    fall.l(mx.outputs[0], fall.out.inputs[0])
    for k in range(24):
        y = -W / 2 + 150 + k * (W - 300) / 23
        if abs(y) < 90:
            continue
        o = L.box(1, 60, DROP + 14, loc=(32, y, -DROP / 2 + 2), mat=fall.m, name="fall"); o.visible_shadow = False
    mist = P.cloud_volume("mist", density=0.03, scale=2.0, dark=0.0, aniso=0.4)
    mv = L.sphere(1.0, loc=(110, 0, -DROP + 10), mat=mist.m, name="mist", seg=24); mv.scale = (120, W / 2 + 200, 45)
    # 배 몇 척 (대서양 쪽)
    ships = []
    for k in range(4):
        sh = P.cargo_ship(name=f"s{k}", L_=110)
        sh.location = (-900 - k * 500, rnd.uniform(-900, 900), 2); sh.rotation_euler = (0, 0, math.radians(rnd.uniform(70, 110)))
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=24)
    cam.data.clip_end = 60000
    P.portrait_lens(cam, s, 0.7)

    def update(f):
        t = f / (F - 1)
        fall.t.nodes["mp"].inputs["Location"].default_value = (0, 0, f * 0.08)
        mist.t.nodes["mp"].inputs["Location"].default_value = (f * 0.004, 0, f * 0.003)
        u = sm(t)
        cp = Vector((-1500 + 2200 * u, -1100 + 300 * u, 25 + 420 * sm((t - 0.15) / 0.85)))
        tg = Vector((60 + 200 * u, 100 * u, 60 - 210 * u))
        L.aim(cam, cp, tg)
    return lambda f: update(f * 719.0 / max(1, s["frames"] - 1))
