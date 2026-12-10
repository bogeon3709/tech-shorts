"""뉴런 초접사 (어두운 바탕): 금색 전극이 깔린 칩 위에 신경세포들이 가지를 뻗고, 몸체에서 전기 신호 빛이 퍼져 나감.
카메라는 낮은 각도로 미끄러지듯 다가감 (얕은 심도). 신호 빛은 앞부분은 제각각(잡음), 뒤로 갈수록 박자가 맞음."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from film import lib3d as L
from mathutils import Vector

ANCHORS = ["a_main", "a_left", "a_pad"]


def build(s):
    L.reset(1080, 1920)
    L.world("studio_small_08", strength=0.25, rot=1.2)
    M = L.bio_materials()
    rnd = random.Random(7)
    # 바닥: 칩 표면 + 전극 (간격 6, 패드 1.6)
    L.box(500, 500, 1.0, loc=(0, 0, -1.0), mat=M["sub"], name="floor")
    L.make_electrode_grid(M, n=12, pitch=6.0, pad=1.7, z=-0.5)
    mats = []
    # 신경세포: 가운데 주인공 하나 + 주변 여럿 (재질을 몇 개로 나눠 신호 박자를 다르게)
    for k in range(4):
        mats.append(L.pulse_mat(f"cell{k}", base=(0.98, 0.66, 0.48) if k % 2 == 0 else (0.95, 0.6, 0.52)))
    L.make_neuron(rnd, (0, 0, 0.6), mats[0], name="main", size=1.35, n_dend=6, reach=10)
    spots = []
    while len(spots) < 22:
        p = (rnd.uniform(-34, 34), rnd.uniform(-20, 46))
        if math.hypot(*p) < 9 or any(math.hypot(p[0] - q[0], p[1] - q[1]) < 8.5 for q in spots):
            continue
        spots.append(p)
    for k, (x, y) in enumerate(spots):
        L.make_neuron(rnd, (x, y, 0.5), mats[1 + k % 3], name=f"n{k}", size=rnd.uniform(0.8, 1.15), n_dend=rnd.randint(4, 6), reach=rnd.uniform(7, 10))
    # 떠다니는 작은 입자 (배양액 속 먼지): 깊이감
    dust = L.principled("dust", (0.9, 0.85, 0.8), rough=0.5, transm=0.6)
    for k in range(40):
        L.sphere(rnd.uniform(0.06, 0.16), loc=(rnd.uniform(-30, 30), rnd.uniform(-30, 40), rnd.uniform(1.5, 9)), mat=dust, name=f"dust{k}", seg=12)
    L.empty("a_main", loc=(0, 0, 0.8))
    L.empty("a_left", loc=(-15, 6, 0))
    L.empty("a_pad", loc=(-3, -3, -0.45))
    L.area("key", (-30, -40, 40), (0, 0, 0), 16000, 20, (1.0, 0.92, 0.84))
    L.area("rim", (30, 40, 10), (0, 0, 0), 26000, 12, (0.6, 0.85, 1.0))
    L.area("under", (0, 0, 60), (0, 0, 0), 1500, 80, (0.9, 0.95, 1.0))
    cam = L.camera((0, -38, 14), (0, 0, 0.5), lens=50, fstop=2.8, focus=40)
    N = s["frames"]

    def update(f):
        t = f / (N - 1)
        e = t * t * (3 - 2 * t)
        p = Vector((lerp(-9, 7, e), lerp(-40, -22, e), lerp(26, 13, e)))
        tgt = Vector((lerp(-1.5, 1.0, e), lerp(2.0, 0.5, e), 0.4))
        L.aim(cam, p, tgt)
        cam.data.dof.focus_distance = (p - Vector((0, 0, 0.6))).length
        # 신호: 앞쪽 절반은 재질마다 다른 빠르기(제각각) → 뒤로 가면 같은 박자
        sync = min(1.0, max(0.0, (t - 0.45) / 0.3))
        for k, m in enumerate(mats):
            own = f * (0.018 + 0.011 * k) + k * 0.37
            common = f * 0.022
            L.set_phase([m], own * (1 - sync) + common * sync, gain=5.0 + 4.0 * sync, spread=1.0 - 0.9 * sync)
    return update


def lerp(a, b, t):
    return a + (b - a) * t
