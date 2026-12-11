"""닻·갈고리·사슬 모양 (오리지널 단순화)."""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from film import lib3d as L
from mathutils import Vector


def anchor(M, name="anchor"):
    """배 닻: XZ 평면에 그림. 원점 = 아래 머리(크라운). 막대는 +Z 로 6, 갈퀴 두 개는 머리에서 ±X 위로 벌어짐."""
    r = L.empty(name)
    m = M["rust"]
    L.box(0.6, 0.6, 5.6, loc=(0, 0, 3.1), mat=m, parent=r, bevel=0.14, name=name + "_shank")
    L.torus(0.6, 0.16, loc=(0, 0, 6.2), rot=(math.radians(90), 0, 0), mat=m, parent=r, name=name + "_ring")
    L.box(2.2, 1.0, 0.9, loc=(0, 0, 0.3), mat=m, parent=r, bevel=0.25, name=name + "_crown")
    for sgn in (-1, 1):
        # 갈퀴 팔: 머리 끝에서 위로 40도 벌어짐
        arm = L.box(0.7, 1.3, 2.8, loc=(sgn * 1.75, 0, 1.25), mat=m, parent=r, bevel=0.18, name=name + f"_arm{sgn}")
        arm.rotation_euler = (0, sgn * math.radians(35), 0)
        # 갈퀴 끝 (넓적한 삽 모양)
        tip = L.box(0.3, 1.9, 1.3, loc=(sgn * 2.45, 0, 2.35), mat=m, parent=r, bevel=0.12, name=name + f"_tip{sgn}")
        tip.rotation_euler = (0, sgn * math.radians(35), 0)
    return r


def chain(M, p0, p1, n=24, link=0.55, name="chain"):
    """p0 → p1 직선을 따라 번갈아 돌아간 사슬 고리."""
    r = L.empty(name)
    p0, p1 = Vector(p0), Vector(p1)
    d = (p1 - p0)
    ln = d.length
    n = max(2, int(ln / (link * 0.95)))
    ax = d.normalized()
    for k in range(n):
        c = p0 + ax * (k + 0.5) * ln / n
        t = L.torus(link * 0.5, link * 0.12, loc=tuple(c), mat=M["rust"], parent=r, name=f"{name}{k}", seg=32)
        t.scale = (1.0, 0.62, 1.0)
        rot = ax.to_track_quat("Y", "Z").to_euler()
        t.rotation_euler = rot
        t.rotation_mode = "XYZ"
        t.rotation_euler.rotate_axis("Y", math.radians(90 if k % 2 else 0))
        t.rotation_euler.rotate_axis("X", math.radians(90))
    return r


def grapnel(M, name="grapnel"):
    """수리용 갈고리: 가운데 막대 + 아래로 휘어 올라간 갈고리 5개. 원점 = 아래 끝."""
    r = L.empty(name)
    m = M["steel"]
    L.cyl(0.18, 4.0, loc=(0, 0, 2.2), mat=m, parent=r, name=name + "_shaft", verts=24)
    L.torus(0.4, 0.1, loc=(0, 0, 4.4), rot=(math.radians(90), 0, 0), mat=m, parent=r, name=name + "_eye")
    for k in range(5):
        a = k * math.tau / 5
        d = Vector((math.cos(a), math.sin(a), 0))
        pts = [tuple(Vector((0, 0, 0.6))), tuple(d * 0.5 + Vector((0, 0, 0.15))), tuple(d * 1.1 + Vector((0, 0, 0.35))), tuple(d * 1.35 + Vector((0, 0, 1.1)))]
        L.curve_tube(pts, radius=0.12, name=f"{name}_t{k}", mat=m, parent=r)
    return r
