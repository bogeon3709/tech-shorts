"""탐험가 하강 (2장): 은색 방열복을 입은 사람이 줄에 매달려 불구덩이 속으로 내려가 바닥에 닿음. 사방이 불꽃.
카메라: 어깨 높이로 함께 내려가며 돌다가 바닥에서 뒤로 물러남. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P, pit
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def build(s):
    P.reset(s); P.look(exposure=0.7, bloom=0.45); rnd = random.Random(4); M = P.steel_set()
    H, size, anim, sp = pit.make(rnd, 560, clear=(3.7, -13.5, 7.5))
    bpy.data.materials['fl'].node_tree.nodes['st'].inputs[1].default_value = 1.3
    al = P.NT("alu"); tc = al.n("ShaderNodeTexCoord").outputs["Object"]; n1 = P.noise(al, tc, 9, 7.0, 0.65); pb = al.n("ShaderNodeBsdfPrincipled", Roughness=0.24, Metallic=1.0); pb.inputs["Base Color"].default_value = (0.86, 0.86, 0.88, 1); bp = al.n("ShaderNodeBump", Strength=0.9, Distance=0.06); al.l(n1, bp.inputs["Height"]); al.l(bp.outputs[0], pb.inputs["Normal"]); al.l(pb.outputs[0], al.out.inputs[0])
    g = L.empty("man"); o = P.person((0, 0, 0), 1.85, 0, mat=al.m, seed=2, arm_up=True); o.parent = g
    L.box(0.36, 0.3, 0.42, loc=(0, 0.01, 1.76), mat=al.m, parent=g, bevel=0.12); L.box(0.27, 0.06, 0.17, loc=(0, -0.155, 1.78), mat=L.principled("vis", (0.5, 0.22, 0.03), metal=1, rough=0.08), parent=g, bevel=0.03); L.box(0.36, 0.22, 0.5, loc=(0, 0.25, 1.25), mat=M["yel"], parent=g, bevel=0.06)
    st = [((-0.2, -0.16, 1.45), (0.2, -0.16, 1.0)), ((0.2, -0.16, 1.45), (-0.2, -0.16, 1.0)), ((-0.25, -0.12, 0.95), (0.25, -0.12, 0.95)), ((0, 0.1, 1.45), (0, 0, 2.6))]; P.struts(st, 0.022, L.principled("stp", (0.75, 0.3, 0.03), rough=0.7), "har", g)
    rp = L.principled("rope", (0.85, 0.8, 0.65), rough=0.8); L.cyl(0.02, 60, loc=(0, 0, 32.5), mat=rp, parent=g, verts=8); P.struts([((-60, 0, 3), (0, 0, 1.4)), ((0, 0, 1.4), (60, 0, 3))], 0.03, rp, "main")
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=30, fstop=2.8, focus=5); cam.data.clip_end = 9000; P.portrait_lens(cam, s, 0.75); m = H.shape[0]; zf = float(H[m // 2 - 20, m // 2 + 6]) + 0.05; X0, Y0 = 6 / m * size, -20 / m * size

    def update(f):
        t = f / 719.0; anim(f); d = sm(t / 0.62); z = -4 + (zf + 4) * d; hang = 1 - sm((t - 0.58) / 0.08)
        g.location = (X0, Y0, z); g.rotation_euler = (0.1 * hang * math.sin(f * 0.03), 0.07 * hang * math.sin(f * 0.041), 0.5 * hang * math.sin(f * 0.012) + 0.3)
        a = -1.15 - 0.7 * t; r = 4.3 + 2.4 * sm((t - 0.62) / 0.38); cx, cy = X0 + math.cos(a) * r, Y0 + math.sin(a) * r; gz = max(float(H[int(((cy + q) / size + 0.5) * (m - 1)), int(((cx + p) / size + 0.5) * (m - 1))]) for p in (-1, 0, 1) for q in (-1, 0, 1)); cp = Vector((cx, cy, max(z + 1.9 - 0.9 * d, gz + 1.5))); tg = Vector((X0, Y0, z + 1.25)); L.aim(cam, cp, tg); cam.data.dof.focus_distance = (cp - tg).length
    return P.at720(update, s)
