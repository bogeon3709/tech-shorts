"""다음 과제 — 진짜 피부의 층: 공중에 떠서 벌어지는 피부 층 단면. 위 표피(옅은 분홍 반투명) / 가운데 진피(분홍, 속에 붉은 혈관 그물,
노랗게 빛나는 신경 가닥, 땀샘 관) / 아래 지방(노란 방울). 0~60 붙어 있다가 60~150 층이 위아래로 벌어지고, 혈관에 붉은 빛이 흐름,
신경엔 빛 펄스. 카메라 천천히 돌며 다가감. 0~239."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as PT
from film import lib3d as L
from mathutils import Vector
import bpy

ANCHORS = ["a_sweat", "a_vessel", "a_nerve"]


def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def build(s):
    L.reset(1080, 1920)
    PT.setup_look(bloom=True)
    L.world("studio_small_09", strength=0.04, rot=1.0, bg=(0.004, 0.003, 0.005))
    rnd = random.Random(6)
    epi = PT.skin_mat("epi", tint=(0.95, 0.72, 0.68), wet=0.8)
    der = PT.skin_mat("der", tint=(0.88, 0.42, 0.45), wet=0.3)
    fat = L.principled("fat", (0.95, 0.8, 0.35), rough=0.3, coat=0.8)
    ves = L.glow("ves", (1.0, 0.1, 0.12), 0.0)
    nerv = L.glow("nerve", (1.0, 0.85, 0.3), 0.0)
    swe = L.principled("sweat", (0.75, 0.9, 1.0), rough=0.05, coat=1.0)
    E_ = L.box(4, 4, 0.35, loc=(0, 0, 0.9), bevel=0.06, mat=epi, name="epi"); E_.modifiers.new("s", "SUBSURF").levels = 2
    D = L.empty("dermis")
    L.box(4, 4, 1.0, loc=(0, 0, 0), bevel=0.06, mat=der, parent=D, name="der")
    F = L.empty("fatl")
    for k in range(45):
        L.sphere(rnd.uniform(0.18, 0.32), loc=(rnd.uniform(-1.8, 1.8), rnd.uniform(-1.8, 1.8), -1.0 + rnd.uniform(-0.25, 0.25)), mat=fat, parent=F, name=f"fat{k}", seg=24)
    # 혈관 (진피 앞면 근처에 보이게 약간 앞으로)
    vessels = []
    for k in range(9):
        y = -2.02
        pts = [(-1.9, y, rnd.uniform(-0.4, 0.4))]
        x = -1.9
        while x < 1.9:
            x += rnd.uniform(0.3, 0.6); pts.append((x, y + rnd.uniform(-0.02, 0.02), max(-0.45, min(0.45, pts[-1][2] + rnd.uniform(-0.25, 0.25)))))
        vessels.append(L.curve_tube(pts, radius=0.035 + 0.02 * (k % 3), name=f"v{k}", mat=ves, parent=D))
    nerves = []
    for k in range(5):
        pts = [(rnd.uniform(-1.5, 1.5), -2.03, -0.45)]
        for j in range(5):
            pts.append((pts[-1][0] + rnd.uniform(-0.3, 0.3), -2.03, pts[-1][2] + 0.2))
        nerves.append(L.curve_tube(pts, radius=0.02, name=f"n{k}", mat=nerv, parent=D))
    # 땀샘: 진피 속 꼬인 관 → 표피 구멍
    for k in range(4):
        cx = -1.5 + k
        pts = []
        for j in range(30):
            a = j * 0.6
            pts.append((cx + 0.12 * math.cos(a), -2.02, -0.35 + 0.012 * j * 0 + 0.08 * math.sin(a) + 0.02 * j))
        L.curve_tube(pts, radius=0.025, name=f"sw{k}", mat=swe, parent=D)
    L.empty("a_sweat", loc=(-1.5, -2.05, -0.2)); L.empty("a_vessel", loc=(0.4, -2.05, 0.1)); L.empty("a_nerve", loc=(1.0, -2.05, -0.3))
    L.area("key", (-4, -6, 5), (0, 0, 0), 300, 3, (1.0, 0.9, 0.85))
    L.area("rim", (5, 4, 2), (0, 0, 0), 220, 2, (0.55, 0.7, 1.0))
    for n in ("key", "rim"):
        bpy.data.objects[n].visible_camera = False
    cam = L.camera((4, -9, 3), (0, 0, 0), lens=45, fstop=5.6, focus=10)
    N = s["frames"]

    def update(f):
        sp_ = sm((f - 30) / 80)
        E_.location.z = 0.9 + 1.1 * sp_
        F.location.z = -1.2 * sp_
        ves.node_tree.nodes["Emission"].inputs[1].default_value = 2.0 + 2.0 * sp_ * (0.7 + 0.3 * math.sin(f * 0.25))
        nerv.node_tree.nodes["Emission"].inputs[1].default_value = 6.0 * sp_ * (0.5 + 0.5 * math.sin(f * 0.6))
        u = f / (N - 1); e = sm(u)
        ang = math.radians(25 - 30 * e)
        r = 10 - 3 * e
        p = Vector((r * math.sin(ang), -r * math.cos(ang), 2.8 - 1.4 * e))
        L.aim(cam, p, Vector((0, 0, 0.1)))
    return update
