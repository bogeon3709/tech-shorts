"""부푸는 손 (4장): 성층권, 까만 하늘과 푸른 지평선 앞에서 오른손 장갑이 두 배로 부풀어 오름. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def build(s):
    P.reset(s); P.look(exposure=0.15, bloom=0.4); M = P.smats(); P.high_sky(rot=(0.4, 0.6, 1.0)); lt = L.add_bump(L.principled("lth", (0.3, 0.13, 0.055), rough=0.42, coat=0.25), "noise", 26, 0.5, 0.004); su = P.cloth("gs", (0.16, 0.2, 0.09)); H = L.empty("hand"); FG = []; pm = L.sphere(1, loc=(0, 0, 0), mat=lt, parent=H, seg=64); pm.scale = (0.05, 0.026, 0.06)
    for k in range(4):
        x = -0.036 + k * 0.024; r = 0.0125 - 0.0014 * (k == 3); ln = (0.036, 0.042, 0.039, 0.03)[k]; a = L.empty("f", (x, 0, 0.045), H); a.rotation_euler = (0, (k - 1.5) * 0.12, 0); seg = [L.sphere(1, loc=(0, 0, 0.0), mat=lt, parent=a, seg=36)]; b = L.empty("g", (0, 0, ln), a); seg.append(L.sphere(1, loc=(0, 0, 0), mat=lt, parent=b, seg=36)); c = L.empty("h", (0, 0, ln * 0.72), b); seg.append(L.sphere(1, loc=(0, 0, 0), mat=lt, parent=c, seg=36)); FG.append((a, b, c, seg, r, ln, k))
    th = L.empty("th", (-0.045, -0.006, -0.012), H); th.rotation_euler = (0, -0.85, 0); ts = [L.sphere(1, loc=(0, 0, z), mat=lt, parent=th, seg=36) for z in (0.018, 0.052)]; cf = L.torus(0.046, 0.009, loc=(0, 0, -0.068), mat=M["steel"], parent=H, seg=64); [setattr(L.torus(0.05 + 0.004 * math.sin(k * 2), 0.014, loc=(0, 0.002 * k, -0.092 - k * 0.024), mat=su, parent=H, seg=56), "scale", (1, 0.92, 1)) for k in range(11)]; L.cyl(0.05, 0.3, loc=(0, 0.01, -0.22), mat=su, parent=H, verts=48); L.box(0.035, 0.012, 0.028, loc=(0, -0.05, -0.11), mat=M["steel"], parent=H, bevel=0.004)
    L.area("k", (-0.5, -0.7, 0.5), (0, 0, 0), 9, 0.4, (1, 0.93, 0.85)); cam = L.camera((0, 0, 0), (0, 0, 0), lens=50, fstop=5.6, focus=0.5); cam.data.clip_start = 0.01; cam.data.clip_end = 20000; P.portrait_lens(cam, s, 0.72)

    def update(f):
        t = f / 719.0; e = sm(t); k = sm((f - 60) / 480); w = 0.02 * math.sin(f * 0.2) * k; pm.scale = (0.05 * (1 + 0.42 * k), 0.026 * (1 + 1.25 * k + w), 0.06 * (1 + 0.2 * k)); st = 1 - k
        for a, b, c, sg, r, ln, i in FG:
            rr = r * (1 + 0.75 * k + w); q = 0.35 * st * (1 + 0.5 * math.sin(f * 0.05 + i)); a.rotation_euler = (q, (i - 1.5) * (0.1 + 0.16 * k), 0); b.rotation_euler = (q, 0, 0); c.rotation_euler = (q, 0, 0)
            for o, l, z in zip(sg, (ln, ln * 0.72, ln * 0.55), (0.5, 0.5, 0.45)): o.scale = (rr, rr, l * 0.72 + rr * 0.3); o.location = (0, 0, l * z)
        for o, l in zip(ts, (0.024, 0.02)): q = 0.0145 * (1 + 0.7 * k + w); o.scale = (q, q, l + 0.004 * k)
        H.rotation_euler = (0.08 * math.sin(f * 0.02), 0.06 * math.sin(f * 0.017), -0.55 + 0.8 * e); H.location = (0.004 * math.sin(f * 0.11), 0, 0.003 * math.sin(f * 0.13)); R = 0.72 - 0.17 * e; L.aim(cam, Vector((-0.12 + 0.16 * e, -R, 0.07)), Vector((0, 0, 0.012))); cam.data.dof.focus_distance = R - 0.03
    return P.at720(update, s)
