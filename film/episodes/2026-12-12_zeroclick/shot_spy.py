"""몰래 켜진 폰: 폰이 세워진 채 천천히 돌고 (뒷면 보임) 40~ 카메라 옆 붉은 불빛이 켜지고, 80~ 폰에서 빛나는 데이터 조각
(작은 카드: 메시지·사진·위치 색)이 줄지어 위로 빠져나감. 0~239."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import props as PR
from film import lib3d as L
from mathutils import Vector

ANCHORS = ["a_phone", "a_cam", "a_out"]


def sm(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def build(s):
    L.reset(1080, 1920)
    L.world("studio_small_09", strength=0.05, rot=2.0, bg=(0.003, 0.004, 0.007))
    P = PR.phone(loc=(0, 0, 0))
    PR.set_screen(P["screen"], on=0.8, red=0.0)
    r = P["root"]
    cols = [(0.25, 0.85, 0.45), (0.95, 0.65, 0.2), (0.3, 0.6, 1.0)]
    mats = [L.glow(f"dat{i}", c, 6.0) for i, c in enumerate(cols)]
    rnd = random.Random(8)
    bits = []
    for k in range(36):
        b = L.rrect(0.009, 0.0065, 0.002, 0.0008, loc=(0, 0, -5), mat=mats[k % 3], name=f"bit{k}", edge=0.0004)
        bits.append((b, rnd.uniform(0, 1), rnd.uniform(-0.03, 0.03), rnd.uniform(-0.02, 0.02)))
    L.empty("a_phone", loc=(0, 0, 0)); L.empty("a_cam", loc=(-0.016, 0.052, 0)); L.empty("a_out", loc=(0, 0.25, 0))
    L.area("key", (-0.4, -0.5, 0.5), (0, 0, 0), 14, 0.4, (0.85, 0.9, 1.0))
    L.area("rim", (0.4, 0.4, -0.3), (0, 0, 0), 10, 0.3, (0.6, 0.7, 1.0))
    cam = L.camera((0, -0.5, 0.0), (0, 0, 0.02), lens=50, fstop=5.6, focus=0.42)
    N = s["frames"]

    def update(f):
        # 세워진 폰(화면이 카메라 반대쪽 → 뒷면이 보이게)
        r.rotation_euler = (math.radians(-90), math.radians(180), math.radians(18 * math.sin(f * 0.02) - 10))
        r.location = (0, 0, -0.01 + 0.003 * math.sin(f * 0.05))
        blink = 1.0 if (f // 12) % 2 == 0 else 0.35
        P["spy"].node_tree.nodes["Emission"].inputs[1].default_value = 40 * sm((f - 40) / 8) * blink
        t0 = 80
        for b, ph, dx, dy in bits:
            t = (f - t0) / 70.0 - ph
            if t < 0 or f < t0:
                b.location = (0, 0, -5); continue
            t = t % 1.0
            b.location = (dx * (1 + 3 * t), -0.025 + dy, 0.0 + t * 0.22)
            sc = 1.0 - 0.6 * t
            b.scale = (sc, sc, sc)
            b.rotation_euler = (math.radians(90), t * 2 + ph * 6, ph * 3)
        u = f / (N - 1); e = u * u * (3 - 2 * u)
        L.aim(cam, Vector((0.05 * math.sin(u * 2), -0.42 + 0.1 * e, 0.03)), Vector((0, 0, 0.035 + 0.01 * e)))
    return update
