"""반전 장면: 피·피부 세포 → 줄기세포 → 신경세포.
0~90: 붉은 원반 모양 적혈구와 납작한 피부 세포가 떠다님 / 90~150: 그 세포들이 작아지고 가운데에 둥근 줄기세포가 나타남 /
150~240: 줄기세포에서 가지가 자라 나와 신경세포가 됨 (어두운 바탕, 얕은 심도)."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from film import lib3d as L
from mathutils import Vector

ANCHORS = ["a_cell"]


def sm(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def build(s):
    L.reset(1080, 1920)
    L.world("studio_small_09", strength=0.35, rot=2.5, bg=(0.012, 0.012, 0.022))
    rnd = random.Random(5)
    rbc = L.principled("rbc", (0.75, 0.05, 0.06), rough=0.35, sss=0.6, sss_radius=(1.0, 0.2, 0.1), coat=0.4, coat_rough=0.15)
    skin = L.add_bump(L.principled("skin", (0.95, 0.78, 0.68), rough=0.5, sss=0.7, sss_radius=(1.0, 0.6, 0.4)), "noise", 3, 0.3, 0.05)
    stem = L.add_bump(L.principled("stem", (0.8, 0.86, 0.95), rough=0.3, sss=0.8, sss_radius=(0.6, 0.8, 1.0), transm=0.2, coat=0.5, coat_rough=0.1), "noise", 2.5, 0.25, 0.06)
    rbc_n = L.principled("skn", (0.55, 0.35, 0.4), rough=0.5, sss=0.3)
    nmat = L.pulse_mat("neuron", base=(0.98, 0.66, 0.48))
    # 적혈구: 가운데가 오목한 원반 (단면을 돌린 모양)
    prof = [(0.0, 0.28), (0.5, 0.33), (0.9, 0.48), (1.15, 0.42), (1.28, 0.2), (1.3, 0.0), (1.28, -0.2), (1.15, -0.42), (0.9, -0.48), (0.5, -0.33), (0.0, -0.28)]
    olds = []
    for k in range(14):
        a = k * math.tau / 14 + rnd.uniform(-0.2, 0.2)
        r = rnd.uniform(3.2, 7.5)
        loc = (r * math.cos(a), r * math.sin(a), rnd.uniform(-2.5, 2.5))
        root = L.empty(f"old{k}", loc=loc)
        if k % 3 == 2:  # 피부 세포: 납작하고 울퉁불퉁한 다각형
            L.sphere(1.0, scale=(1.9, 1.5, 0.38), mat=skin, parent=root, name=f"skin{k}", seg=32)
            L.sphere(0.45, loc=(0.2, 0.1, 0.12), scale=(1, 0.9, 0.6), mat=rbc_n, parent=root, name=f"skn{k}", seg=16)
        else:
            L.lathe(prof, name=f"rbc{k}", mat=rbc, parent=root, steps=64)
        root.rotation_euler = (rnd.uniform(0.6, 1.3), rnd.uniform(-0.5, 0.5), rnd.uniform(0, 3))
        olds.append((root, Vector(loc), Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized()))
    # 줄기세포 (둥근) → 신경세포 (가지가 자람)
    stem_ob = L.sphere(2.1, loc=(0, 0, 0), mat=stem, name="stem", seg=64)
    nr, tubes = L.make_neuron(random.Random(11), (0, 0, 0), nmat, name="newn", size=0.9, n_dend=7, reach=9, flat=0.6)
    curves = [t for t in tubes if t.type == "CURVE"]
    soma = [t for t in tubes if t.type == "MESH"]
    L.empty("a_cell", loc=(0, 0, 0))
    L.area("key", (-12, -14, 16), (0, 0, 0), 5000, 10, (1.0, 0.93, 0.86))
    L.area("rim", (14, 12, 6), (0, 0, 0), 6000, 6, (0.6, 0.8, 1.0))
    L.area("back", (0, 18, -4), (0, 0, 0), 3000, 10, (1.0, 0.5, 0.6))
    cam = L.camera((0, -26, 8), (0, 0, 0), lens=50, fstop=2.8, focus=27)
    N = s["frames"]

    def update(f):
        t = f
        # 옛 세포: 천천히 돌며 떠다니다가 90~140 에 가운데로 빨려 들며 작아짐
        shrink = sm((t - 90) / 50)
        for k, (root, p0, ax) in enumerate(olds):
            p = p0 + ax * 0.6 * math.sin(t / 40 + k)
            root.location = p * (1 - 0.45 * shrink)
            root.rotation_euler.x += 0.0  # (고정)
            root.rotation_euler = (root.rotation_euler.x, root.rotation_euler.y, k + t * 0.01)
            sc = max(0.001, 1 - shrink)
            root.scale = (sc, sc, sc)
        # 줄기세포: 110~150 에 커지며 등장, 180~220 에 신경세포 몸체로 바뀌며 사라짐
        st = sm((t - 105) / 40) * (1 - sm((t - 175) / 40))
        stem_ob.scale = (max(0.001, st),) * 3
        stem_ob.rotation_euler = (0, 0, t * 0.01)
        grow = sm((t - 160) / 70)
        for c in curves:
            c.data.bevel_factor_end = max(0.001, grow)
        for m_ in soma:
            sc = max(0.001, sm((t - 165) / 30))
            m_.scale = (sc, sc, sc)
        L.set_phase([nmat], t * 0.03, gain=6.0 * sm((t - 200) / 20), spread=1.0)
        e = sm(t / (N - 1))
        p = Vector((lerp(-3, 3, e), lerp(-19, -15, e), lerp(5, 11, e)))
        L.aim(cam, p, (0, 0, 0))
        cam.data.dof.focus_distance = p.length
    return update


def lerp(a, b, t):
    return a + (b - a) * t
