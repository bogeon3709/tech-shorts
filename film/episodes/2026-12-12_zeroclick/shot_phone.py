"""책상 위 폰 (어두운 밤): 0~40 꺼진 폰 → 40 문자 알림(초록 말풍선이 화면 위에 뜸) → 120~ 화면이 붉게 감염되며 지지직 →
붉은 균열선이 화면 가장자리에서 퍼짐. 카메라는 비스듬히 위에서 천천히 다가감. 0~299."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import props as PR
from film import lib3d as L
from mathutils import Vector

ANCHORS = ["a_screen", "a_bubble", "a_phone"]


def sm(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def build(s):
    L.reset(1080, 1920)
    L.world("studio_small_09", strength=0.06, rot=1.0, bg=(0.003, 0.004, 0.008))
    PR.desk(size=(2.0, 1.4))
    P = PR.phone(loc=(0, 0, 0.0045))
    P["root"].rotation_euler = (0, 0, math.radians(-14))
    # 말풍선 (화면 위 살짝 떠 있는 둥근 판)
    bm = PR.bubble_mat()
    bub = L.rrect(0.05, 0.016, 0.005, 0.0004, loc=(0.003, 0.035, 0.0052), mat=bm, parent=P["root"], name="bubble", edge=0.0002)
    # 붉은 균열선 (화면 위, 가장자리에서 가운데로)
    rnd = random.Random(4)
    crack = L.glow("crack", (1.0, 0.1, 0.05), 0.0)
    cracks = []
    for k in range(9):
        x0, y0 = rnd.choice([(-0.033, rnd.uniform(-0.07, 0.07)), (0.033, rnd.uniform(-0.07, 0.07)), (rnd.uniform(-0.03, 0.03), -0.072), (rnd.uniform(-0.03, 0.03), 0.072)])
        pts = [(x0, y0, 0.0049)]
        x, y = x0, y0
        for j in range(7):
            x += (-x) * 0.18 + rnd.uniform(-0.006, 0.006)
            y += (-y) * 0.18 + rnd.uniform(-0.008, 0.008)
            pts.append((x, y, 0.0049))
        c = L.curve_tube(pts, radius=0.00035, name=f"crack{k}", mat=crack, parent=P["root"])
        cracks.append(c)
    L.empty("a_screen", loc=(0, 0, 0.01))
    L.empty("a_bubble", loc=(0.003, 0.035, 0.01))
    L.empty("a_phone", loc=(0, 0, 0.01))
    L.area("key", (-0.5, -0.6, 0.8), (0, 0, 0), 25, 0.5, (0.8, 0.85, 1.0))
    L.area("rim", (0.5, 0.5, 0.25), (0, 0, 0), 12, 0.3, (0.5, 0.7, 1.0))
    cam = L.camera((0.12, -0.32, 0.26), (0, 0, 0), lens=50, fstop=2.8, focus=0.42)
    N = s["frames"]
    import bpy

    def update(f):
        on = sm((f - 30) / 12)
        red = sm((f - 120) / 40)
        PR.set_screen(P["screen"], on=on * (1 + 0.6 * red), red=red, glitch=(f * 0.37) % 7 if red > 0 else 0)
        bm.node_tree.nodes["Emission"].inputs[1].default_value = 4.0 * sm((f - 42) / 10) * (1 - red)
        bub.scale = (1, 1, 1) if 40 < f and red < 0.5 else (0.001, 0.001, 0.001)
        grow = sm((f - 140) / 100)
        for k, c in enumerate(cracks):
            c.data.bevel_factor_end = max(0.001, min(1.0, grow * 1.3 - k * 0.04))
        crack.node_tree.nodes["Emission"].inputs[1].default_value = 30.0 * (grow > 0) * (0.7 + 0.3 * math.sin(f * 0.9))
        # 감염되면 뒤에서 붉은 빛이 책상을 물들임
        u = f / (N - 1)
        e = u * u * (3 - 2 * u)
        p = Vector((lerp(0.14, 0.05, e), lerp(-0.34, -0.17, e), lerp(0.28, 0.2, e)))
        tgt = Vector((0, lerp(0.0, 0.01, e), 0))
        L.aim(cam, p, tgt)
        cam.data.dof.focus_distance = (p - tgt).length
        # 화면이 붉어질 때 살짝 떨림
        if red > 0.2:
            cam.location.x += 0.0008 * math.sin(f * 2.7)
    return update


def lerp(a, b, t):
    return a + (b - a) * t
