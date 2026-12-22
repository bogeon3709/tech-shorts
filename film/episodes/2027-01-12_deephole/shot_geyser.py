"""물기둥 (1장): 호숫가 광산 건물과 수직갱 철탑. 갱도에서 밀려난 공기와 물이 120m 높이로 터져 나옴 (100부터).
카메라: 낮은 풀밭에서 올려다보며 옆으로 흐름. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def build(s):
    P.reset(s); P.look(exposure=0.4, bloom=0.3)
    rnd = random.Random(31); M = P.steel_set()
    P.day_sky(elev=34, rot=250, strength=0.13, haze=0.9); P.sun(direction=Vector((-0.35, 0.7, -0.6)).normalized(), energy=5.0, angle=0.8, color=(1, 0.95, 0.86))
    n, size = 260, 900.0; H = (5 * P.fbm(n, 6, 4, 5)).astype(np.float32); m = n // 2; yy, xx = np.mgrid[0:n, 0:n]; H *= np.clip((np.hypot(xx - m, yy - m) - 14) / 20, 0, 1).astype(np.float32)
    P.heightfield(H, size, mat=P.ground_mat("g", (0.09, 0.14, 0.035), (0.21, 0.2, 0.08), 0.06, 0.6, 0.3).m)
    pr = P.tree_protos(2); P.forest(H, size, 2600, pr, rnd, lambda x, y, z: math.hypot(x, y) > 75 and not (y < -20 and abs(x) < 75), 13, 25)
    L.box(26, 15, 12, loc=(-27, 10, 6), mat=M["white"], bevel=0.2); L.box(28, 17, 1, loc=(-27, 10, 12.4), mat=M["red"]); L.box(16, 30, 9, loc=(27, 16, 4.5), mat=M["steel"], bevel=0.2); L.box(17.5, 31.5, 1, loc=(27, 16, 9.4), mat=M["red"])
    for k in range(6): L.box(2.6, 0.2, 2, loc=(-37 + k * 4, 2.4, 7), mat=M["glass"])
    P.struts([((-14, 10, 11), (-1, 0, 27)), ((-14, 13, 11), (-1, 3, 27))] + [((-14 + 13 * i / 10, 10 - i, 11 + 1.6 * i), (-14 + 13 * i / 10, 13 - i, 11 + 1.6 * i)) for i in range(11)], 0.3, M["steel"], "conv")
    P.derrick(34, 13, 6, 7, M["red"], None, 0.28); wh = L.torus(3, 0.25, loc=(0, 0, 35.5), rot=(math.pi / 2, 0, 0), mat=M["dark"], seg=40); L.box(9, 9, 1, loc=(0, 0, 33.6), mat=M["steel"])
    tk = P.truck(M, "tk", "yel"); tk.location = (14, -16, 0); tk.rotation_euler = (0, 0, 1.1)
    fw = P.fallwater("col", 0.45, 0.045, (0.42, 0.38, 0.3)); jet = L.lathe([(1.8, 0), (2.2, 0.25), (3.0, 0.55), (4.6, 0.8), (6.2, 0.93), (4.2, 1.02), (0.1, 1.06)], mat=fw.m, steps=40)
    sb = jet.modifiers.new("s", "SUBSURF"); sb.levels = sb.render_levels = 3; tx = bpy.data.textures.new("t", "CLOUDS"); tx.noise_scale = 3; e = L.empty("e"); d = jet.modifiers.new("d", "DISPLACE"); d.texture = tx; d.strength = 2.4; d.texture_coords = "OBJECT"; d.texture_coords_object = e
    wm = L.principled("wd", (0.9, 0.9, 0.86), rough=0.35); sp = P.spray(6500, wm, rnd, 0.06, 0.26)
    mist = P.cloud_volume("mist", density=0.03, scale=2.0, aniso=0.4); mv = L.sphere(1, mat=mist.m, seg=16); mv.scale = (30, 30, 44)
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=20); cam.data.clip_end = 9000; P.portrait_lens(cam, s, 0.7)

    def update(f):
        k = sm((f - 90) / 110); pul = 1 + 0.07 * math.sin(f * 0.13) + 0.04 * math.sin(f * 0.31); hh = 120 * k * pul; on = k > 0.01
        jet.hide_render = mv.hide_render = not on; jet.scale = (0.6 + 0.9 * k, 0.6 + 0.9 * k, max(0.1, hh)); e.location = (0, 0, f * 1.4); fw.t.nodes["mp"].inputs["Location"].default_value = (0, 0, -f * 0.035); fw.t.nodes["mp"].inputs["Scale"].default_value = (0.45, 0.45, 0.045 * max(1, hh))
        mv.location = (6 * k, 0, hh * 0.82); mist.t.nodes["mp"].inputs["Location"].default_value = (0, 0, -f * 0.006); mist.t.nodes["dens"].inputs[1].default_value = 0.03 * k
        for o, a, b, c, d_ in sp:
            u = (f * 0.0125 * (0.7 + 0.6 * c) + b) % 1; o.hide_render = not on; th = a * 6.283; r = (1.5 + 30 * d_ * u ** 1.4) * (0.4 + 0.6 * k); top = hh * (0.55 + 0.5 * c)
            o.location = (math.cos(th) * r + 9 * u * u, math.sin(th) * r, max(0.1, top * 4 * u * (1 - u) if u > 0.5 else top * (1 - (1 - 2 * u) ** 2)))
        t = f / 719.0; sh = 0.12 * k * math.sin(f * 2.1); L.aim(cam, Vector((-62 + 40 * t + sh, -120 - 26 * sm((f - 90) / 170), 3.2 + sh)), Vector((4, 0, 18 + 40 * sm((f - 90) / 170))))
    return P.at720(update, s)
