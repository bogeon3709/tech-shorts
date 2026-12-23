"""엑스레이 사진 (2장): 어두운 방, 빛나는 판에 갈비뼈·척추·심장 그림자가 떠 있고, 팔에서 들어온 하얀 관이 심장 안까지 이어짐(200~440 밝아짐). 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def build(s):
    P.reset(s); P.look(exposure=0.1, bloom=0.7); P.dark_world((0.002, 0.004, 0.007)); M = P.smats(); g = L.empty("film"); bn = P.holo("bone", (0.62, 0.82, 1.0), 0.95, 0.7); so = P.holo("soft", (0.3, 0.5, 0.75), 0.28, 0.9); hs = P.holo("hs", (0.55, 0.72, 0.95), 0.6, 0.35)
    L.box(3.5, 0.05, 3.9, loc=(0, 0.75, 0), mat=L.principled("scr", (0.004, 0.012, 0.02), rough=0.35, emit=(0.02, 0.06, 0.1), estr=0.6), parent=g); [L.box(a, 0.5, b, loc=(x, 0.6, z), mat=M["steel"], parent=g, bevel=0.03) for a, b, x, z in ((3.8, 0.14, 0, 2.02), (3.8, 0.14, 0, -2.02), (0.14, 4.0, 1.83, 0), (0.14, 4.0, -1.83, 0))]
    for k in range(11): z = 1.35 - k * 0.27; o = L.sphere(1, loc=(0, 0.35, z), mat=bn.m, parent=g, seg=24); o.scale = (0.13, 0.1, 0.1); [setattr(L.sphere(1, loc=(sx * 0.16, 0.4, z + 0.02), mat=bn.m, parent=g, seg=16), "scale", (0.09, 0.05, 0.04)) for sx in (-1, 1)]
    for k in range(10):
        w = 0.62 + 0.62 * math.sin((k + 1.2) / 11.5 * math.pi) ** 0.8; z = 1.35 - k * 0.27
        for sx in (-1, 1): L.curve_tube([(sx * 0.1, 0.4, z), (sx * w * 0.55, 0.52, z + 0.06), (sx * w, 0.25, z - 0.18), (sx * w * 0.92, -0.12, z - 0.42), (sx * w * 0.55, -0.34, z - 0.56 + 0.02 * k)], radius=0.042, mat=bn.m, parent=g)
    for sx in (-1, 1): L.curve_tube([(sx * 0.12, -0.2, 1.35), (sx * 0.6, -0.05, 1.5), (sx * 1.25, 0.1, 1.45)], radius=0.05, mat=bn.m, parent=g); L.curve_tube([(sx * 1.28, 0.1, 1.38), (sx * 1.52, 0.1, 0.4), (sx * 1.62, 0.1, -1.9)], radius=0.075, mat=bn.m, parent=g); q = L.sphere(1, loc=(sx * 0.62, 0.1, 0.3), mat=so.m, parent=g, seg=40); q.scale = (0.5, 0.35, 1.05)
    ht, beat, _ = P.heart("ht", hs); [setattr(c.data.materials, "x", 0) if 0 else (c.data.materials.clear(), c.data.materials.append(hs.m)) for c in ht.children_recursive if hasattr(c.data, "materials")]; hr = L.empty("hr", (0.12, 0.0, 0.0), g); ht.parent = hr; hr.scale = (0.52,) * 3
    pts = [Vector(p) for p in ((-1.72, -0.1, -1.7), (-1.55, -0.1, 0.2), (-1.3, -0.1, 1.15), (-0.8, -0.12, 1.32), (-0.25, -0.14, 1.15), (-0.13, -0.15, 0.6), (-0.13, -0.15, 0.15), (0.02, -0.16, -0.08))]; cm = L.glow("cat", (1.0, 0.95, 0.85), 2.0); q = L.curve_tube(pts, radius=0.028, mat=cm, parent=g); tip = L.sphere(0.055, loc=pts[-1], mat=L.glow("tip", (1, 0.9, 0.7), 12), parent=g, seg=24); L.add_bump(L.principled("wall", (0.05, 0.06, 0.07), rough=0.8), "noise", 8, 0.2, 0.02)
    P.point("room", (-3, -4, 2), 25, (0.5, 0.7, 1), 0.5); cam = L.camera((0, 0, 0), (0, 0, 0), lens=38); P.portrait_lens(cam, s, 0.72)

    def update(f):
        t = f / 719.0; e = sm(t); beat(f); on = sm((f - 160) / 140); fl = 1.0 if f > 40 else (0.25 + 0.75 * (math.sin(f * 1.3) > 0.1)); em = cm.node_tree.nodes["Emission"].inputs["Strength"]; em.default_value = (0.5 + 5.5 * on) * fl; bn.t.nodes["st"].inputs[1].default_value = 0.95 * fl * (1 - 0.35 * on); k = (0.2 + on) * (1 + 0.22 * math.sin(f * 0.2)); tip.scale = (k,) * 3
        L.aim(cam, Vector((-1.3 + 1.25 * e, -6.0 + 2.6 * e, 0.4 - 0.3 * e)), Vector((-0.1 + 0.08 * e, 0, 0.1 + 0.05 * e)))
    return P.at720(update, s)
