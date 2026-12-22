"""미르 충돌 (3장): 7톤 화물선이 우주정거장으로 다가옴(0~360) → 태양 전지판을 뚫고(380) 옆 모듈을 들이받음(420). 파편과 하얀 공기 분출, 정거장이 돌기 시작.
"dark": true 면 불 꺼진 정거장이 지구 그림자 속에서 빙글빙글 돌다가, 붙어 있던 탈출선 엔진이 불을 뿜어 회전이 멎음. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def build(s):
    dk = s.get("dark"); P.reset(s); P.look(exposure=1.15 if dk else 0.15, bloom=0.5); M = P.mats(); rnd = random.Random(12); sd = Vector((0.55, 0.6, -0.5)).normalized(); E = P.leo(sd if not dk else Vector((-0.2, -0.75, 0.62)).normalized(), rot=(1.3, 0.2, 0.9) if not dk else (0.75, 0.3, 4.0), lights=0.7); su = P.sun(direction=sd if not dk else Vector((-0.5, 0.75, -0.3)).normalized(), energy=5.0 if not dk else 0.22, angle=0.5, color=(1, 0.97, 0.92) if not dk else (0.55, 0.7, 1)); P.point("b", (6, -26, -26), 22000 if not dk else 900, (0.5, 0.72, 1), 10)
    g, arm = P.mir(M); so = [c for c in g.children if c.name.startswith("life")][0]; cg = P.soyuz(M, "cargo", True); hit = Vector((10.4, 2.35, 0.4)); d0 = Vector((0.62, 0.72, 0.2)).normalized()
    db = [(o, a, b, c, d) for o, a, b, c, d in P.spray(420, M["solar"], rnd, 0.03, 0.2)] ; ws = P.spray(1300, L.principled("ice", (0.95, 0.97, 1), rough=0.2, emit=(0.85, 0.92, 1), estr=0.6), rnd, 0.01, 0.045); jet, nt = P.jet("leak", (0.85, 0.93, 1.0), 0.5, 9.0, 2.0); jet.parent = g; jet.location = hit - d0 * 0.2; jet.rotation_euler = d0.to_track_quat("Z", "Y").to_euler()
    ep, en = P.jet("eng", (1.0, 0.72, 0.42), 2.2, 6.0, 0.9); ep.parent = so; ep.location = (0, 0, -3.0); ep.rotation_euler = (math.pi, 0, 0); el = P.point("el", (0, 0, 14), 0, (1, 0.7, 0.4), 0.5); el.parent = g; fl = P.point("fl", hit + d0 * 2, 0, (1, 0.85, 0.6), 0.5); cam = L.camera((0, 0, 0), (0, 0, 0), lens=30); cam.data.clip_end = 9000; P.portrait_lens(cam, s, 0.62); ax = Vector((0.35, 0.3, 0.88)).normalized()

    def update(f):
        t = f / 719.0; T0 = 420; d = f - T0; g.rotation_mode = "AXIS_ANGLE"
        if dk:
            k = sm((f - 430) / 220); ang = 0.9 + 0.0062 * (f if f < 430 else 430 + 110 * (1 - (1 - (f - 430) / 220.0) ** 2) if f < 650 else 540); g.rotation_axis_angle = (ang, *ax); cg.hide_render = True; [setattr(c, "hide_render", True) for c in cg.children_recursive]; jet.hide_render = True; [setattr(q[0], "hide_render", True) for q in db + ws]
            on = 1.0 if 430 < f < 650 else 0.0; ep.hide_render = on < 0.5; en.t.nodes["st"].inputs[1].default_value = 1.5 * (0.9 + 0.1 * math.sin(f * 1.9)); el.data.energy = 5000 * on; a = -1.1 + 0.5 * t; L.aim(cam, Vector((31 * math.cos(a), 31 * math.sin(a), 9 - 3 * t)), Vector((0, 0, -3.5))); return
        ep.hide_render = True; ang = 0.0011 * max(0, d) if d > 0 else 0; g.rotation_axis_angle = (ang, *ax); E.rotation_euler = (1.3 + 0.05 * t, 0.2 + 0.05 * t, 0.9)
        dist = 4.3 + (T0 - f) * 0.135 if d < 0 else 4.3 + 0.012 * d; cg.location = hit + d0 * dist + (Vector((0.01, 0.006, 0.02)) * d if d > 0 else Vector((0, 0, 0))); q = (-d0).to_track_quat("Z", "Y").to_euler(); cg.rotation_euler = q; cg.rotation_euler.rotate_axis("X", 0.0022 * max(0, d)); cg.rotation_euler.rotate_axis("Y", 0.0016 * max(0, d))
        for o, a, b, c, e in db: tt = (f - 385 - 45 * a) / 24.0; o.hide_render = tt < 0; v = d0 * (0.6 + 2.2 * b) + Vector((c - 0.5, e - 0.5, a - 0.5)) * 3.6; o.location = hit + Vector((0.8 * (b - 0.5), 1.0, 1.6 * (e - 0.5))) + v * tt * 0.62; o.rotation_euler = (tt * 5 * a, tt * 4 * b, tt * 3); w = 0.05 + 0.26 * c; o.scale = (w, 0.02, w * 0.7)
        on = sm(d / 14) if d > 0 else 0; jet.hide_render = on < 0.02; nt.t.nodes["st"].inputs[1].default_value = 0.16 * on * (0.85 + 0.15 * math.sin(f * 0.8))
        for o, a, b, c, e in ws: u = (d * 0.012 * (0.5 + c) + b) % 1; o.hide_render = d < 0 or b * 40 > d; r = 11 * u; o.location = hit + d0 * r + Vector((a - 0.5, c - 0.5, e - 0.5)) * r * 0.5
        fl.data.energy = 26000 * math.exp(-d / 5) if d >= 0 else 0; j = Vector((math.sin(f * 2.1), math.cos(f * 2.7), math.sin(f * 1.7))) * 0.22 * math.exp(-max(0, d) / 26) * (1 if d >= 0 else 0); e = sm((f - 60) / 340); e = 0.0 if f < 256 else 1.0
        if 256 <= f < 344:   # 화물선 뒤에서 따라가며 정거장으로 다가감
            L.aim(cam, cg.location + d0 * 9.5 + Vector((-3.4, 3.0, 3.6 - 0.012 * (f - 256))), hit + Vector((-4.0, 0.5, 0.2))); return
        L.aim(cam, Vector((36 - 0.03 * f, 25 - 0.05 * f, 11)).lerp(Vector((21.5, -10.5, 6.5)), e) + j, Vector((7, 5, 0.0)).lerp(hit + d0 * 1.6, e))
    return P.at720(update, s)
