"""31km 발판 (훅·4장): 까만 하늘, 발밑 멀리 구름과 둥근 지평선. 열린 곤돌라 끝에 사람이 서 있다가(~300) 한 발을 내딛고 떨어짐. wait: 서서 아래를 내려다봄. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def build(s):
    wt = s.get("wait"); P.reset(s); P.look(exposure=0.1, bloom=0.5); M = P.smats(); E = P.high_sky(rot=(0.9, 0.2, 2.6) if wt else (1.5, 0.2, 2.2), cover=0.08); G = P.gondola(M); r, J = P.jumper(M); bal = P.balloon(22, 1.1); bal.location = (0, 0.65, 46); [setattr(q, 'visible_shadow', False) for q in bal.children_recursive]; cam = L.camera((0, 0, 0), (0, 0, 0), lens=24 if not wt else 30); cam.data.clip_end = 20000; P.portrait_lens(cam, s, 0.75)

    def update(f):
        t = f / 719.0; e = sm(t); r.scale = (1, 1, 1); G.rotation_euler = (0.012 * math.sin(f * 0.02), 0.015 * math.sin(f * 0.015), 0)
        if wt: P.pose(J, sl=(0.05, 0.22, 0), sr=(0.05, -0.22, 0), el=(-0.3, 0, 0), er=(-0.3, 0, 0), neck=(-0.35 - 0.2 * sm(math.sin(f * 0.02) * 0.5 + 0.5), 0, 0.15 * math.sin(f * 0.013)), hl=(0, 0.06, 0), hr=(0, -0.06, 0)); r.location = (0, 0.24, 0.98); a = -2.45 + 1.0 * e; tg = Vector((0, 0.35, 1.15 - 0.2 * e)); L.aim(cam, tg + Vector((3.9 * math.cos(a), 3.9 * math.sin(a), 0.55 + 0.9 * e)), tg - Vector((0, 0.25 * e, 0.35 * e)))
        else:
            st = sm((f - 215) / 70); u = max(0.0, f - 285) / 24.0; fall = 0.55 * u * u; tip = 1.25 * sm((f - 275) / 150); P.pose(J, hl=(-0.75 * st * (1 - 0.6 * sm((f - 300) / 90)), 0.06, 0), kl=(0.45 * st, 0, 0), hr=(0.25 * st, -0.06, 0), kr=(0.1 + 0.5 * sm((f - 300) / 100), 0, 0), sl=(-0.25 * st, 0.25 + 1.0 * sm((f - 280) / 110), 0), sr=(-0.25 * st, -0.25 - 1.0 * sm((f - 280) / 110), 0), el=(-0.35, 0, 0), er=(-0.35, 0, 0), neck=(-0.4, 0, 0))
            r.location = (0, 0.2 - 0.34 * st - 1.25 * u, 0.98 - fall); r.rotation_euler = (tip, 0, 0.25 * tip); h = sm((f - 230) / 200); cp = Vector((0.5 - 0.35 * h, 1.55 - 0.35 * h - 1.9 * sm((f - 385) / 200), 2.75 + 0.15 * h - 0.5 * sm((f - 385) / 200))); L.aim(cam, cp, Vector((0, -0.25, 1.25)).lerp(Vector(r.location) + Vector((0, 0, 0.25)), h))
    return P.at720(update, s)
