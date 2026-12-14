"""면역 공격 → 위장: 핏속에 떠 있는 돼지 세포(표면에 설탕 사슬 숲). 0~60 Y자 항체 떼가 몰려옴 → 60~170 설탕 사슬에
달라붙고 세포 표면이 붉게 달아오름(공격) → 170~230 설탕 사슬이 사그라지며 금빛 '사람 단백질' 점들이 돋아남,
항체가 떨어져 나감 → 230~299 매끈해진 세포 옆을 항체가 그냥 스쳐 지나감. 주변엔 흐릿한 적혈구."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as PT
from film import lib3d as L
from mathutils import Vector, Euler, Quaternion
import bpy, bmesh

ANCHORS = ["a_cell", "a_sugar", "a_gold"]


def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def rdir(rnd):
    while True:
        v = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1)))
        if v.length > 1e-6: return v.normalized()


def build(s):
    L.reset(1080, 1920)
    PT.setup_look(exposure=0.0, bloom=0.6)
    L.world("studio_small_09", strength=0.05, rot=0.0, bg=(0.03, 0.002, 0.004))
    rnd = random.Random(8)
    # 세포
    cm = L.principled("cell", (0.75, 0.38, 0.36), rough=0.4, coat=0.5, sss=0.6, sss_radius=(1, 0.35, 0.25), emit=(1.0, 0.18, 0.04), estr=0.0)
    cm.node_tree.nodes["Principled BSDF"].inputs["Subsurface Scale"].default_value = 0.3
    L.add_bump(cm, "noise", 6, 0.4, 0.02)
    cell = L.sphere(1.0, mat=cm, name="cell", seg=96)
    t = bpy.data.textures.new("blob", "CLOUDS"); t.noise_scale = 0.5
    d = cell.modifiers.new("d", "DISPLACE"); d.texture = t; d.strength = 0.08
    # 설탕 사슬 (줄기 + 구슬 3개) — 메시 공유
    stem_m = L.principled("stem", (0.9, 0.8, 0.85), rough=0.3, sss=0.5)
    sug_m = L.principled("sugar", (1.0, 0.75, 0.9), rough=0.08, transm=0.5, coat=1.0, emit=(1.0, 0.45, 0.8), estr=1.5)
    sme = bpy.data.meshes.new("stem"); bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=1.0, radius2=0.6, depth=1.0)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, 0.5)); bm.to_mesh(sme); bm.free(); sme.materials.append(stem_m)
    bme = bpy.data.meshes.new("sug"); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0); bm.to_mesh(bme); bm.free()
    for p in bme.polygons: p.use_smooth = True
    bme.materials.append(sug_m)
    G = []
    for k in range(700):
        n = rdir(rnd)
        root = L.empty("g", loc=tuple(n * 1.02))
        root.rotation_mode = "QUATERNION"; root.rotation_quaternion = n.to_track_quat("Z", "Y") @ Quaternion((1, 0, 0), rnd.uniform(-0.3, 0.3))
        h = rnd.uniform(0.07, 0.14)
        st = bpy.data.objects.new("st", sme); bpy.context.collection.objects.link(st); st.parent = root; st.scale = (0.006, 0.006, h)
        for j in range(3):
            b = bpy.data.objects.new("sg", bme); bpy.context.collection.objects.link(b); b.parent = root
            b.location = (rnd.uniform(-0.015, 0.015), rnd.uniform(-0.015, 0.015), h + 0.012 + j * 0.016); b.scale = (0.015,) * 3
        G.append(dict(root=root, n=n, h=h))
    # 금빛 사람 단백질 점
    gm = L.principled("gold", (1.0, 0.75, 0.3), rough=0.2, metal=0.6, emit=(1.0, 0.7, 0.3), estr=0.0)
    gme = bpy.data.meshes.new("gd"); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0); bm.to_mesh(gme); bm.free()
    for p in gme.polygons: p.use_smooth = True
    gme.materials.append(gm)
    GD = []
    for k in range(260):
        n = rdir(rnd)
        o = bpy.data.objects.new("gd", gme); bpy.context.collection.objects.link(o); o.location = n * 1.04; o.scale = (0.0,) * 3
        GD.append((o, rnd.random(), rnd.uniform(0.012, 0.024)))
    # 항체 (Y자)
    am = L.principled("ab", (0.55, 0.8, 1.0), rough=0.15, coat=1.0, sss=0.4, emit=(0.4, 0.7, 1.0), estr=0.6)
    # Y자 항체 메시 하나 만들어 공유 (빌드 빠르게)
    yme = bpy.data.meshes.new("Y"); bm = bmesh.new()
    def seg(a_, b_, r):
        a_ = Vector(a_); b_ = Vector(b_); dd = b_ - a_
        ret = bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=r, radius2=r, depth=dd.length)
        q = dd.to_track_quat("Z", "Y").to_matrix().to_4x4()
        from mathutils import Matrix
        bmesh.ops.transform(bm, matrix=Matrix.Translation((a_ + b_) / 2) @ q, verts=ret["verts"])
        for e_ in (a_, b_):
            r2 = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r)
            bmesh.ops.translate(bm, verts=r2["verts"], vec=e_)
    seg((0, 0, 0), (0, 0, -0.07), 0.011)
    for sx in (-1, 1): seg((0, 0, 0), (sx * 0.05, 0, 0.055), 0.01)
    bm.to_mesh(yme); bm.free()
    for p_ in yme.polygons: p_.use_smooth = True
    yme.materials.append(am)
    AB = []
    for k in range(180):
        root = bpy.data.objects.new("ab", yme); bpy.context.collection.objects.link(root)
        g = G[rnd.randrange(len(G))]
        start = rdir(rnd) * rnd.uniform(3.0, 4.5)
        AB.append(dict(o=root, g=g, start=start, d=rnd.random(), sp=Vector((rnd.uniform(-2, 2), rnd.uniform(-2, 2), rnd.uniform(-2, 2))),
                       away=rdir(rnd), pass_off=rdir(rnd)))
    # 적혈구 (흐릿한 배경)
    rbc_m = L.principled("rbc", (0.6, 0.04, 0.04), rough=0.4, sss=0.6, sss_radius=(1, 0.2, 0.1))
    for k in range(16):
        c = Vector((rnd.uniform(-4, 4), rnd.uniform(2.5, 6), rnd.uniform(-4, 4)))
        o = L.lathe([(0.0, 0.05), (0.25, 0.08), (0.42, 0.14), (0.5, 0.0), (0.42, -0.14), (0.25, -0.08), (0.0, -0.05)], name="rbc", mat=rbc_m, loc=tuple(c), rot=(rnd.uniform(0, 3), rnd.uniform(0, 3), 0))
    L.empty("a_cell", loc=(0, -0.6, 0.6)); L.empty("a_sugar", loc=tuple(G[5]["n"] * 1.15)); L.empty("a_gold", loc=tuple(GD[3][0].location))
    L.area("key", (-3, -4, 3), (0, 0, 0), 300, 3, (1.0, 0.9, 0.85)); L.area("rim", (3, 3, 1), (0, 0, 0), 300, 3, (1.0, 0.35, 0.3)); L.area("blue", (0, -3, -3), (0, 0, 0), 80, 3, (0.4, 0.6, 1.0))
    for nm in ("key", "rim", "blue"): bpy.data.objects[nm].visible_camera = False
    cam = L.camera((0.6, -3.6, 1.0), (0, 0, 0.1), lens=40, fstop=2.4, focus=3.2)
    N = s["frames"]

    def update(f):
        bpy.context.view_layer.update()
        fade = sm((f - 170) / 45)           # 설탕 사슬 사라짐
        for g in G:
            sc = 1 - fade
            g["root"].scale = (max(sc, 0.001),) * 3
        for o, dd, r in GD:
            gg = sm((f - 185 - dd * 30) / 20); o.scale = (r * gg,) * 3
        gm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 2.0 * sm((f - 190) / 30)
        attack = sm((f - 70) / 50) * (1 - sm((f - 170) / 40))
        cm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 2.2 * attack * (0.6 + 0.4 * math.sin(f * 0.4))
        for a in AB:
            o = a["o"]; tgt = a["g"]["n"] * (1.02 + a["g"]["h"] + 0.09)
            arrive = sm((f - 0 - a["d"] * 70) / 55)
            leave = sm((f - 175 - a["d"] * 30) / 50)
            p = a["start"].lerp(tgt, arrive)
            p = p + a["away"] * leave * 2.8 + a["away"].cross(Vector((0, 0, 1))) * leave * 0.6
            # 230~ 세포 옆을 스쳐 지나가는 무리
            o.location = p; o.scale = (1.7,) * 3
            o.rotation_mode = "QUATERNION"
            look = (-a["g"]["n"]).to_track_quat("Z", "Y")
            spin = Quaternion(a["sp"].normalized(), (1 - arrive + leave) * f * 0.05)
            o.rotation_quaternion = spin @ look
        t = f / (N - 1)
        ang = math.radians(-10 + 40 * sm(t))
        dist = 4.3 - 0.9 * sm(t / 0.5) + 0.7 * sm((t - 0.6) / 0.4)
        p = Vector((dist * math.sin(ang), -dist * math.cos(ang), 0.6 + 0.4 * t))
        L.aim(cam, p, Vector((0, 0, 0.1))); cam.data.dof.focus_distance = (p.length - 0.8)
    return update
