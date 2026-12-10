"""분해도: 완성된 이어폰 → 부품이 위로 솟아 층층이 쌓임 → 천천히 돌며 유지 (투명 배경)."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from film import lib3d as L
from mathutils import Vector

ANCHORS = ["a_tip", "a_filter", "a_imic", "a_driver", "a_board", "a_dsp", "a_battery", "a_omic", "a_shell"]
GAP = 0.78


def build(s):
    L.reset(1080, 1920)
    L.world("studio_small_09", strength=0.5, rot=0.8)
    M = L.earbud_materials()
    root = L.empty("root")
    n = len(L.PART_LIST)
    top = 3.1
    holders, finals = [], []
    for i, (nm, fn) in enumerate(L.PART_LIST):
        h = L.empty("h_" + nm, parent=root)
        res = fn(M, h)
        chip = res[1] if isinstance(res, tuple) else None
        h.scale = (1.55, 1.55, 1.55)
        z = top - i * GAP
        finals.append(z)
        holders.append(h)
        L.empty("a_" + nm, loc=(0.85, 0.0, 0.0), parent=h)
        if chip is not None:
            L.empty("a_dsp", loc=(-0.08, 0.02, 0.08), parent=h)
    # 아래: 이어폰 껍데기 (이어팁 없이)
    shell_h = L.empty("h_shell", parent=root)
    bud = L.make_earbud(M, parent=shell_h, tip=False)
    bud.rotation_euler = (math.radians(8), math.radians(-10), math.radians(200))
    shell_h.scale = (0.72, 0.72, 0.72)
    shell_z = top - n * GAP - 0.55
    L.empty("a_shell", loc=(0.9, 0, 0.2), parent=shell_h)
    L.area("key", (-6, -5, 9), (0, 0, 0.5), 2200, 6)
    L.area("rim", (6, 6, 4), (0, 0, 0), 1800, 2, (0.85, 0.92, 1.0), size_y=10)
    L.area("rim2", (-6, 6, 2), (0, 0, 0), 900, 2, (1.0, 0.9, 0.8), size_y=10)
    L.area("fill", (4, -8, -4), (0, 0, 0), 60, 8)
    cam = L.camera((0, -12, 5), (0, 0, 0), lens=50, fstop=11, focus=12.5)
    N = s["frames"]

    def update(f):
        o = L_ease((f - 20) / 70.0)  # 20~90 프레임 동안 벌어짐
        for i, h in enumerate(holders):
            d = L_ease((f - 20 - i * 4) / 70.0)
            h.location = (0, 0, L_lerp(shell_z + 0.6, finals[i], d))
            sc = 1.55 * L_lerp(0.5, 1.0, d) * (0.72 if i == 0 else 1.0)
            h.scale = (sc, sc, sc)
            tilt = math.radians(-38) if i == 0 else 0.0   # 이어팁은 비스듬히 (종 모양이 보이게)
            h.rotation_euler = (tilt, 0, math.radians(L_lerp(-40, 0, d) + 6 * math.sin(f / 60 + i)))
            h.hide_render = d < 0.02
        shell_h.location = (0, 0, L_lerp(0.6, shell_z, o))
        t = f / (N - 1)
        ang = math.radians(-18 + 30 * t)
        dist = L_lerp(6.5, 12.2, L_ease(f / 90.0)) - 0.5 * t
        tgt = Vector((0, 0, L_lerp(0.6, (top + shell_z) / 2 + 0.1, L_ease(f / 90.0))))
        el = math.radians(L_lerp(16, 22, L_ease(f / 90.0)))
        p = Vector((dist * math.sin(ang) * math.cos(el), -dist * math.cos(ang) * math.cos(el), dist * math.sin(el))) + tgt
        L.aim(cam, p, tgt)
        cam.data.dof.focus_distance = (p - tgt).length
    return update


def L_ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def L_lerp(a, b, t):
    return a + (b - a) * t
