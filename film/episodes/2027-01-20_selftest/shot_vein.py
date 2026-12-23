"""혈관 속 (훅·2장): 붉은 혈관 터널, 적혈구가 쏟아져 흐르고 노란 관 끝이 벽을 스치며 앞으로 나아감. tear: 벽이 부풀고 붉게 번쩍이며 찢어질 듯 흔들림. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []
C = lambda u: Vector((0.9 * math.sin(u * 6.0) + 0.3 * math.sin(u * 15), u * 16.0, 0.6 * math.sin(u * 5.0 + 1)))


def frame(u):
    c = C(u); t = (C(u + 0.002) - C(u - 0.002)).normalized(); a = t.cross(Vector((0, 0, 1))).normalized(); return c, t, a, a.cross(t).normalized()


def build(s):
    te = s.get("tear"); P.reset(s); P.look(exposure=0.0, bloom=0.5); P.dark_world((0, 0, 0)); rnd = random.Random(7); R = 0.62; NU, NV = 420, 72; vs = []
    for i in range(NU + 1):
        u = i / NU; c, t, a, b = frame(u)
        for j in range(NV): th = j * 6.28319 / NV; rr = R * (1 + 0.05 * math.sin(u * 60 + 2 * math.sin(th * 2)) + 0.035 * math.sin(th * 5 + u * 30)); vs.append(tuple(c + (a * math.cos(th) + b * math.sin(th)) * rr))
    me = bpy.data.meshes.new("vs"); me.from_pydata(vs, [], [(i * NV + j, i * NV + (j + 1) % NV, (i + 1) * NV + (j + 1) % NV, (i + 1) * NV + j) for i in range(NU) for j in range(NV)]); [setattr(p, "use_smooth", True) for p in me.polygons]; wl = P.flesh("wall", (0.55, 0.07, 0.055), (0.78, 0.26, 0.19), 3.0, 0.5, 0.04, 0.32, 0.6, (1.0, 0.12, 0.06), 0.06); me.materials.append(wl.m); vo = bpy.data.objects.new("vs", me); bpy.context.collection.objects.link(vo)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=14, radius=1.0); o = bpy.context.object
    for v in o.data.vertices: r = math.hypot(v.co.x, v.co.y); v.co.z *= 0.3 * (0.35 + 1.5 * r * r)
    [setattr(p, "use_smooth", True) for p in o.data.polygons]; o.data.materials.append(L.principled("rbc", (0.72, 0.03, 0.025), rough=0.28, coat=0.2)); o.hide_render = True; B = [(P.inst(o.data, (0, 0, 0), rnd.uniform(0.055, 0.075)), rnd.random(), rnd.uniform(0, 6.28), R * 0.82 * math.sqrt(rnd.random()), rnd.uniform(0.7, 1.3), rnd.uniform(-1, 1)) for _ in range(950)]
    cm = L.principled("cat", (0.95, 0.66, 0.2), rough=0.25, coat=0.6, emit=(1, 0.55, 0.12), estr=0.35); cu = bpy.data.curves.new("cat", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.085; cu.bevel_resolution = 8; sp = cu.splines.new("POLY"); sp.points.add(59); co = bpy.data.objects.new("cat", cu); bpy.context.collection.objects.link(co); cu.materials.append(cm); tp = L.sphere(0.0855, mat=cm, seg=40); hd = L.cyl(0.036, 0.02, mat=L.principled("hole", (0.02, 0.01, 0.0), rough=0.6), verts=24)
    lp = P.spot((0, 0, 0), (0, 1, 0), 60, 95, (1, 0.86, 0.78), 0.12, 0.9); gl = P.point("ahead", (0, 0, 0), 26, (1, 0.45, 0.3), 0.3); cam = L.camera((0, 0, 0), (0, 1, 0), lens=20, fstop=2.8, focus=1.4); P.portrait_lens(cam, s, 0.85)

    def update(f):
        t = f / 719.0; ps = 0.55 + 0.45 * max(0.0, math.sin(f * 6.283 / 62)) ** 2; pos = f * 0.00026 + 0.0012 * math.sin(f * 6.283 / 62) * 0.3; ut = 0.16 + 0.42 * t; ex = 0.0
        if te: ex = sm(t) * (0.6 + 0.4 * math.sin(f * 0.35)); wl.t.nodes["pb"].inputs["Emission Strength"].default_value = 0.06 + 0.5 * ex; vo.scale = (1, 1, 1)
        sd = 0.26 + (0.2 if te else 0.0) * sm(t * 1.6)
        def cp_(u): c, tn, a, b = frame(u); k = 0.6 * math.sin(u * 26 + f * 0.01); return c + a * (sd * math.cos(k * 1.4 - 0.4)) + b * (sd * math.sin(k) - 0.12)
        for i in range(60): sp.points[i].co = (*cp_(ut - 0.2 * (1 - i / 59)), 1)
        e = cp_(ut); d = (e - cp_(ut - 0.004)).normalized(); tp.location = e; hd.location = e + d * 0.078; hd.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); uc = ut - 0.062 - 0.03 * sm(t); c, tn, a, b = frame(uc); cp = c + a * (-0.2 + 0.12 * t) + b * (0.2 + 0.03 * math.sin(f * 0.02)); tg = e.lerp(C(ut + 0.05), 0.45); L.aim(cam, cp, tg); cam.data.dof.focus_distance = (e - cp).length; lp.location = cp + b * 0.12; lp.rotation_euler = (tg - cp).to_track_quat("-Z", "Y").to_euler(); gl.location = C(ut + 0.09); gl.data.energy = 26 + 40 * ex
        for o, u0, th, rr, v, q in B:
            u = 0.02 + (u0 - pos * 6 * v * (1.0) - 0.0) % 0.96; c, tn, a, b = frame(u); th2 = th + f * 0.002 * q; o.location = c + (a * math.cos(th2) + b * math.sin(th2)) * rr; o.rotation_euler = (q * 3 + f * 0.012 * v, th + f * 0.009 * q, 0); w = (o.location - e).length; o.hide_render = (o.location - cp).length < 0.62 or w < 0.24
    return P.at720(update, s)
