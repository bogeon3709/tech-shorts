"""코끼리 발 (훅·2장): 어두운 지하 복도 끝, 주름진 검은 덩어리가 벽에서 흘러내려 굳어 있음. cool: 붉게 빛나다 검게 굳음 / cart: 바퀴 달린 카메라가 불빛을 비추며 다가감 / stand: 방호복 입은 사람이 옆에 섬, 공기에 빛 알갱이 / shot: 총알이 꽂혀 불꽃이 튀고 조각이 떨어짐(200, 330, 460). 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def build(s):
    md = s.get("mode", "cart"); P.reset(s); P.look(exposure=0.2, bloom=0.5); P.dark_world((0.003, 0.004, 0.005)); M = P.smats(); rnd = random.Random(5); cc = P.concrete("cc", (0.3, 0.31, 0.29), 0.8, 0.6).m; L.box(5.4, 16, 0.2, loc=(0, -3, -0.1), mat=cc); [L.box(0.2, 16, 3.2, loc=(x, -3, 1.6), mat=cc) for x in (-2.7, 2.7)]; L.box(5.4, 0.2, 3.2, loc=(0, 2.4, 1.6), mat=cc); L.box(5.4, 16, 0.2, loc=(0, -3, 3.25), mat=cc); ru = P.rusty("pip", (0.24, 0.25, 0.25), 0.5); P.struts([((x, -11, 2.85), (x, 2.3, 2.85)) for x in (-2.2, -1.8, 2.2)], 0.12, ru, "pp", None, 6); [L.box(rnd.uniform(0.1, 0.4), rnd.uniform(0.1, 0.35), rnd.uniform(0.04, 0.16), loc=(rnd.uniform(-2.5, 2.5), rnd.uniform(-6, 1.8), 0.05), rot=(rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), rnd.uniform(0, 3)), mat=cc, bevel=0.01) for _ in range(70)]
    # 덩어리: 주름지며 흘러내린 산 모양
    n, m = 260, 170; vs = []; nz = P.fbm(256, 6, 3, 4)
    for j in range(m + 1):
        v = j / m; z = 1.95 * (1 - v) ** 0.75
        for i in range(n):
            th = 6.28319 * i / n; R = 0.42 + 1.15 * v ** 1.5 + 0.12 * math.sin(v * 9); w = nz[int(i / n * 255), int(v * 200)]; ring = 0.05 * abs(math.sin(v * 34 + 2.2 * math.sin(3 * th) + 3 * w)) + 0.075 * math.sin(7 * th + 4 * w + 2 * v) * v; R = R * (1 + 0.16 * math.sin(2 * th + 1) + 0.3 * w) + ring; vs.append((R * math.cos(th) * 1.12, R * math.sin(th) * 0.95 + 0.75 - 0.35 * (1 - v), z + 0.03 * w))
    me = bpy.data.meshes.new("foot"); me.from_pydata(vs + [(0, 0.4, 1.97)], [], [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(m) for i in range(n)] + [((m + 1) * n, i, (i + 1) % n) for i in range(n)]); [setattr(p, "use_smooth", True) for p in me.polygons]; hm = P.hot("cor", crust=(0.045, 0.04, 0.036), glow=(1, 0.22, 0.03), scale=1.5, strength=8.0); hm.t.nodes["pb"].inputs["Roughness"].default_value = 0.42; hm.t.nodes["pb"].inputs["Coat Weight"].default_value = 0.35; st = hm.t.nodes["st"].outputs[0]; st.default_value = 0.0; me.materials.append(hm.m); fo = bpy.data.objects.new("foot", me); bpy.context.collection.objects.link(fo)
    P.point("dim", (-1.7, -2.2, 2.8), 90, (0.7, 0.85, 0.75), 0.15); P.point("bk", (1.9, 1.6, 2.6), 40, (0.5, 0.9, 0.55), 0.2); gl = P.point("gl", (0, -0.9, 0.6), 0, (1, 0.35, 0.1), 0.5); pt = P.spray(420, L.glow("rad", (0.75, 1.0, 0.6), 7), rnd, 0.0035, 0.009, 1); C = None
    if md == "cart":
        C = L.empty("cart"); L.box(0.42, 0.62, 0.06, loc=(0, 0, 0.17), mat=M["frame"], parent=C, bevel=0.015); WH = [L.empty("w", (x, y, 0.1), C) for x in (-0.25, 0.25) for y in (-0.22, 0.22)]; [L.torus(0.075, 0.028, rot=(0, math.pi / 2, 0), mat=M["dark"], parent=w, seg=36) for w in WH]; [L.box(0.03, 0.13, 0.02, mat=M["steel"], parent=w) for w in WH]; P.struts([((x, 0.0, 0.2), (0, 0.02, 0.62)) for x in (-0.16, 0.16)] + [((0, -0.2, 0.2), (0, 0.02, 0.62))], 0.013, M["steel"], "tp", C); L.box(0.13, 0.24, 0.13, loc=(0, 0.03, 0.7), mat=M["dark"], parent=C, bevel=0.015); L.cyl(0.045, 0.1, loc=(0, 0.19, 0.7), rot=(math.pi / 2, 0, 0), mat=M["steel"], parent=C, verts=32); L.cyl(0.036, 0.012, loc=(0, 0.245, 0.7), rot=(math.pi / 2, 0, 0), mat=L.principled("ln", (0.03, 0.05, 0.12), rough=0.02, coat=1), parent=C, verts=32); L.cyl(0.05, 0.06, loc=(0.13, 0.1, 0.72), rot=(math.pi / 2, 0, 0), mat=L.glow("lp", (1, 0.95, 0.8), 14), parent=C, verts=32); L.curve_tube([(0, -0.3, 0.18), (0.1, -1.2, 0.03), (-0.2, -2.6, 0.02), (0.1, -5, 0.02)], radius=0.014, mat=M["dark"], parent=C); sp = P.spot((0, 0, 0), (0, 1, 0), 420, 60, (1, 0.94, 0.8), 0.05, 0.6)
    g = None
    if md == "stand": su = P.cloth("hz", (0.72, 0.73, 0.68)); g, J = P.figure(su, M["skin"], "helmet", su, M["visor"], M["boot"], L.principled("rg", (0.03, 0.03, 0.035), rough=0.5), "liq", 1.12); g.location = (-1.55, -0.55, 0.96); g.rotation_euler = (0, 0, 2.35); L.cyl(0.03, 0.2, loc=(0, -0.05, -0.36), rot=(math.pi / 2, 0, 0), mat=M["dark"], parent=J["er"], verts=24); P.spot((1.2, -5.0, 2.6), (-0.7, 0, 0.9), 420, 45, (0.9, 0.97, 1), 0.15, 0.7); ls = P.spot((-1.5, -0.7, 1.3), (0, 0.8, 0.8), 500, 60, (1, 0.93, 0.8), 0.04, 0.6)
    SH = []
    if md == "shot":
        T = (200, 330, 460); HP = [Vector((-0.25, -0.12, 1.15)), Vector((0.3, -0.2, 0.95)), Vector((0.02, -0.2, 1.05))]; bpy.context.view_layer.update()
        HP = [Vector((p.x, min(v[1] for v in vs if abs(v[0] - p.x) < 0.08 and abs(v[2] - p.z) < 0.08) - 0.01, p.z)) for p in HP]; bu = L.principled("bul", (0.8, 0.5, 0.2), metal=1, rough=0.2, emit=(1, 0.6, 0.2), estr=2); BU = [L.sphere(1, mat=bu, seg=20) for _ in T]; sk = [P.spray(110, L.glow("sk", (1, 0.7, 0.3), 26), rnd, 0.004, 0.011, 1) for _ in T]; ck = [P.spray(34, L.principled("ck", (0.05, 0.045, 0.04), rough=0.4), rnd, 0.015, 0.05, 1) for _ in T]; big = L.metaball_mesh("chunk", [dict(type="ELLIPSOID", co=(0.05 * math.cos(k * 2.1), 0.05 * math.sin(k * 1.7), 0.05 * math.cos(k * 2.9)), r=0.11, size=(1, 0.6, 0.8)) for k in range(6)], resolution=0.015, threshold=0.5, mat=hm.m); fx = P.point("fx", (0, 0, 0), 0, (1, 0.7, 0.35), 0.03)
    if md == "shot": P.spot((1.6, -4.5, 2.3), (0, 0.4, 0.9), 900, 45, (1, 0.94, 0.82), 0.08, 0.7)
    if md == "cool": P.spot((-1.2, -4.0, 2.6), (0, 0.4, 0.9), 200, 42, (0.85, 0.95, 1), 0.1, 0.7)
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=32, fstop=5.6, focus=3); P.portrait_lens(cam, s, 0.68)

    def update(f):
        t = f / 719.0; e = sm(t)
        for o, a, b, c, d in pt: o.location = ((a - 0.5) * 5 + 0.1 * math.sin(f * 0.02 + d * 9), -4.5 + 6.5 * b, ((c + f * 0.0007 * (0.5 + d)) % 1) * 3); k = max(0, math.sin(f * 0.09 * (0.6 + a) + d * 20)) ** 3; o.hide_render = k < 0.15; o.scale = (0.008 * k,) * 3
        if md == "cool": k = 1 - 0.97 * sm((f - 40) / 560); st.default_value = k; gl.data.energy = 130 * k; cp = Vector((-1.7 + 1.5 * e, -4.4 + 1.2 * e, 1.25)); tg = Vector((0, 0.4, 0.92))
        elif md == "cart": y = -4.6 + 2.6 * sm(f / 560); C.location = (0.55 - 0.35 * t, y, 0); C.rotation_euler = (0, 0, 0.05 * math.sin(f * 0.02)); [setattr(w, "rotation_euler", (-(y + 5) / 0.1, 0, 0)) for w in WH]; sp.location = C.location + Vector((0.13, 0.2, 0.72)); sp.rotation_euler = (Vector((0, 0.6, 0.9)) - sp.location).to_track_quat("-Z", "Y").to_euler(); cp = Vector((1.75 - 0.5 * e, -5.7 + 1.9 * e, 0.62 + 0.55 * e)); tg = Vector((0.05, 0.2, 0.75))
        elif md == "stand": P.pose(J, sl=(-0.15, 0.1, 0), el=(-0.3, 0, 0), sr=(-0.85 + 0.03 * math.sin(f * 0.04), -0.08, -0.1), er=(-0.55, 0, -0.1), neck=(-0.1, 0, 0.12 * math.sin(f * 0.015)), hl=(0, 0.07, 0), hr=(0, -0.07, 0)); ls.data.energy = 500 * (0.9 + 0.1 * (math.sin(f * 1.3) > -0.9)); cp = Vector((1.5 - 1.3 * e, -4.2 + 0.7 * e, 1.25 + 0.15 * e)); tg = Vector((-0.45, 0.2, 0.95))
        else:
            en = 0.0
            for i, (tt, p) in enumerate(zip(T, HP)):
                u = (f - tt + 7) / 7.0; BU[i].hide_render = not 0 <= u <= 1; BU[i].location = p + Vector((0.5, -3.4, 0.25)) * (1 - u); BU[i].scale = (0.012, 0.09, 0.012); q = max(0.0, f - tt) / 24.0; en += 260 * math.exp(-q / 0.12) * (f >= tt)
                if f >= tt and q < 0.5: fx.location = p + Vector((0, -0.15, 0))
                for lst, sp_, gr in ((sk[i], 3.6, 5), (ck[i], 1.5, 5)):
                    for o, a, b, c, d in lst: th = 6.28 * b; v = sp_ * (0.25 + a); z = p.z + v * 0.7 * math.sin(th) * q + 0.5 * q - gr * 0.5 * q * q; o.hide_render = f < tt or (gr and z < 0.0) or (lst is sk[i] and q > 0.5 + 0.5 * d); o.location = (p.x + v * 0.8 * math.cos(th) * q, p.y - v * (0.4 + 0.6 * c) * q, max(0.02, z))
            fx.data.energy = en; q = max(0.0, f - T[2]) / 24.0; p = HP[2]; big.location = p + Vector((0.12 * min(q, 1.6), 0.02 - 0.42 * min(q, 0.62 + 0.3), -min(p.z - 0.1, 2.2 * q * q))); big.rotation_euler = (3.0 * min(q, 0.75), 1.4 * min(q, 0.75), 0); cp = Vector((-1.3 + 0.8 * e, -3.6 + 0.9 * e, 1.05 - 0.15 * e)) + Vector((rnd.uniform(-1, 1), 0, rnd.uniform(-1, 1))) * 0.00008 * en; tg = Vector((0.03, 0, 0.95 - 0.4 * sm((f - 500) / 110)))
        L.aim(cam, cp, tg); cam.data.dof.focus_distance = (cp - Vector((0, -0.3, 0.9))).length
    return P.at720(update, s)
