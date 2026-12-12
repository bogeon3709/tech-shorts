"""헬륨 밀봉: 뚜껑이 내려와 닫히고, 테두리를 따라 빛나는 용접 점이 한 바퀴 돌며 이음매를 막음. 안쪽은 옅은 푸른 빛.
0~179."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as PT
from film import lib3d as L
from mathutils import Vector
import bpy

ANCHORS = ["a_lid"]


def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def build(s):
    L.reset(1080, 1920)
    L.world("studio_small_09", strength=0.05, rot=0.8, bg=(0.002, 0.0025, 0.004))
    M = PT.materials()
    D = PT.drive(M)
    M["lid"].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.3, 0.31, 0.33, 1)
    he = L.glow("he", (0.35, 0.65, 1.0), 0.0)
    inner = L.box(0.138, 0.094, 0.0005, loc=(0.012, -0.004, 0.0035), mat=he, name="heglow")
    weld_m = L.glow("weld", (1.0, 0.75, 0.4), 300.0)
    bead = L.sphere(0.0012, mat=weld_m, name="bead", seg=16)
    seam_m = L.glow("seam", (1.0, 0.45, 0.15), 0.0)
    seam = L.curve_tube([(0.087, 0.049, 0.0069), (-0.063, 0.049, 0.0069), (-0.063, -0.057, 0.0069), (0.087, -0.057, 0.0069), (0.087, 0.0489, 0.0069)], radius=0.0004, name="seam", mat=seam_m)
    for bp in seam.data.splines[0].bezier_points:
        bp.handle_left_type = bp.handle_right_type = "VECTOR"
    L.empty("a_lid", loc=(0.012, -0.004, 0.007))
    L.area("strip1", (-0.05, 0.16, 0.13), (0, 0, 0), 0.4, 0.3, (0.8, 0.88, 1.0), size_y=0.012)
    L.area("warm", (0.16, -0.12, 0.05), (0, 0, 0), 0.08, 0.08, (1.0, 0.62, 0.35))
    L.area("top", (0.0, -0.05, 0.35), (0, 0, 0), 0.08, 0.25, (0.8, 0.85, 1.0))
    cam = L.camera((0.18, -0.2, 0.14), (0.01, -0.005, 0), lens=45, fstop=5.6, focus=0.28)
    N = s["frames"]
    pts = [Vector((0.087, 0.049)), Vector((-0.063, 0.049)), Vector((-0.063, -0.057)), Vector((0.087, -0.057)), Vector((0.087, 0.049))]
    lens_ = [(b - a).length for a, b in zip(pts, pts[1:])]
    tot = sum(lens_)

    def along(t):
        d = t * tot
        for (a, b), l in zip(zip(pts, pts[1:]), lens_):
            if d <= l:
                return a.lerp(b, d / l)
            d -= l
        return pts[-1]

    def update(f):
        D["platter"].rotation_euler = (0, 0, -f * 0.6)
        c = sm(f / 50.0)
        D["lid"].location = (0.012, -0.004, 0.0062 + 0.05 * (1 - c))
        D["lid"].rotation_euler = (math.radians(8) * (1 - c), 0, 0)
        he.node_tree.nodes["Emission"].inputs[1].default_value = 3.0 * sm((f - 5) / 30) * (1 - 0.7 * c)
        w = (f - 60) / 100.0
        if 0 <= w <= 1:
            q = along(w)
            bead.location = (q.x, q.y, 0.007)
            bead.scale = (1, 1, 1)
        else:
            bead.scale = (0.001, 0.001, 0.001)
        seam.data.bevel_factor_end = max(0.001, min(1, w))
        seam_m.node_tree.nodes["Emission"].inputs[1].default_value = 25.0 if w > 0 else 0.0
        u = f / (N - 1); e = sm(u)
        p = Vector((0.14 - 0.03 * e, -0.16 + 0.03 * e, 0.11 - 0.03 * e))
        L.aim(cam, p, Vector((0.01, -0.005, 0.003)))
    return update
