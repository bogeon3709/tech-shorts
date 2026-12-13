"""배낭 초근접: 어두운 배경, 바퀴벌레 등 위 전자 배낭(칩·금핀·배터리)과 배 위의 얇은 무지갯빛 태양전지 필름.
LED 깜빡 → 빛나는 신호 알갱이가 전선을 타고 꽁무니 감각기로 달려가고(30~60, 140~170), 감각기가 번쩍 →
바퀴벌레가 몸을 왼쪽(첫 신호), 오른쪽(둘째 신호)으로 틂. 카메라는 등 위를 낮게 미끄러지며 머리→꼬리 방향. 0~239."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as PT
from film import lib3d as L
from mathutils import Vector
import bpy

ANCHORS = ["a_pack", "a_cerci", "a_solar"]


def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def build(s):
    L.reset(1080, 1920)
    PT.setup_look()
    L.world("studio_small_09", strength=0.03, rot=2.0, bg=(0.003, 0.004, 0.006))
    floor = L.add_bump(L.principled("fl", (0.05, 0.05, 0.055), rough=0.6), "noise", 2, 0.6, 0.05)
    L.box(200, 200, 1, loc=(0, 0, -0.5), mat=floor, name="floor")
    R = PT.make_roach("roach", pack=True, solar=True, seed=5)
    root = R["root"]
    ap = L.empty("a_pack"); ap.parent = R["pack"]
    ac = L.empty("a_cerci", loc=(-2.4, 0, 0.1)); ac.parent = R["body"]
    asol = L.empty("a_solar", loc=(-0.8, 0, 0.5)); asol.parent = R["body"]
    # 신호 알갱이 (전선 경로를 따라 이동)
    path = [Vector(p) for p in [(1.0, 0.3, 0.57), (0.0, 0.4, 0.58), (-1.2, 0.38, 0.46), (-2.2, 0.26, 0.17)]]
    pul_m = L.glow("pulse", (0.4, 0.9, 1.0), 60.0)
    pulses = []
    for sy in (-1, 1):
        for k in range(4):
            o = L.sphere(0.05, mat=pul_m, name=f"pul{sy}{k}", seg=12); o.parent = R["body"]
            pulses.append((o, sy, k))
    flash_m = L.glow("flash", (0.5, 0.9, 1.0), 0.0)
    fl = L.sphere(0.12, loc=(-2.45, 0, 0.05), mat=flash_m, name="cflash", seg=16); fl.parent = R["body"]
    L.area("key", (4, -6, 6), (0, 0, 0.5), 400, 3, (1.0, 0.88, 0.78))
    L.area("rimb", (-6, 5, 3), (0, 0, 0.5), 300, 2, (0.4, 0.6, 1.0))
    L.area("top", (0, 0, 8), (0, 0, 0), 120, 4, (0.9, 0.9, 1.0))
    for n_ in ("key", "rimb", "top"):
        bpy.data.objects[n_].visible_camera = False
    cam = L.camera((4, -3, 2.5), (1, 0, 0.6), lens=50, fstop=3.2, focus=7)
    N = s["frames"]

    def along(t, sy):
        seg = [(path[i + 1] - path[i]).length for i in range(3)]
        d = t * sum(seg)
        for i in range(3):
            if d <= seg[i]:
                p = path[i].lerp(path[i + 1], d / seg[i]); return Vector((p.x, sy * abs(p.y), p.z))
            d -= seg[i]
        p = path[-1]; return Vector((p.x, sy * abs(p.y), p.z))

    def update(f):
        R["led"].node_tree.nodes["Emission"].inputs[1].default_value = 30.0 if (f // 8) % 2 == 0 else 3.0
        R["sig"].node_tree.nodes["Emission"].inputs[1].default_value = 0.0
        for w in R["sigw"]:
            w.hide_render = True
        sig_on = None
        for (a0, sy) in ((30, 1), (140, -1)):
            if a0 <= f < a0 + 30:
                sig_on = (a0, sy)
        for o, sy, k in pulses:
            if sig_on and sy == sig_on[1]:
                t = (f - sig_on[0]) / 30.0 - k * 0.08
                if 0 <= t <= 1:
                    o.location = along(t, sy); o.scale = (1, 1, 1)
                    continue
            o.location = (0, 0, -50)
        fl_on = 0.0
        for a0 in (60, 170):
            if a0 <= f < a0 + 12:
                fl_on = 1 - (f - a0) / 12
        flash_m.node_tree.nodes["Emission"].inputs[1].default_value = 80 * fl_on
        # 방향 틀기
        yaw = math.radians(28) * sm((f - 62) / 30) - math.radians(50) * sm((f - 172) / 30)
        root.rotation_euler = (0, 0, yaw)
        root.location = (0.02 * f * math.cos(yaw), 0.02 * f * math.sin(yaw), 0)
        PT.gait(R, f * 0.4, amp=0.6)
        u = f / (N - 1); e = sm(u)
        rp = root.location
        p = rp + Vector((6.0 - 9.0 * e, -5.5 + 0.8 * math.sin(e * 3), 3.4 - 0.8 * e))
        tgt = rp + Vector((1.2 - 3.2 * e, 0, 0.6))
        L.aim(cam, p, tgt); cam.data.dof.focus_distance = (p - tgt).length
    return update
