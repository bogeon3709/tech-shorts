"""우유 장면: 홀로그램 두 머리 개 앞 받침대 위에 빛나는 우유 그릇 두 개. 두 머리가 고개를 숙여 혀로 핥음(분홍 혀가 들락날락, 우유 표면 물결).
강아지 쪽은 목 아래(가슴 끝)에서 하얀 우유 방울이 줄줄 떨어져 바닥에 고임(식도가 이어지지 않음). 340~ 떨어지는 줄기가 굵어짐.
카메라: 오른쪽 앞 낮게 → 강아지 가슴 아래 떨어지는 우유 쪽으로 다가감. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm
from film import lib3d as L
from mathutils import Vector
import bpy

ANCHORS = []


def build(s):
    P.reset(s)
    P.look(exposure=0.0, bloom=0.9)
    F = 720
    rnd = random.Random(9)
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.0, 0.002, 0.006, 1)
    P.lab_floor()
    hb = P.holo("hb", (1.0, 0.45, 0.15), 2.0)
    hp = P.holo("hp", (0.3, 0.75, 1.0), 3.2)
    eye_m = L.glow("eye", (1.0, 1.0, 1.0), 25.0)
    D = P.two_head_dog(hb, hp, eye_m)
    # 받침대 + 그릇
    metal = L.principled("steel", (0.5, 0.52, 0.55), metal=1.0, rough=0.2)
    stm = L.principled("stand", (0.03, 0.03, 0.035), metal=0.8, rough=0.25)
    L.box(0.62, 0.26, 0.02, loc=(0.12, 0.72, 0.55), mat=stm, name="top")
    L.box(0.63, 0.27, 0.006, loc=(0.12, 0.72, 0.537), mat=L.glow("standedge", (0.3, 0.8, 1.0), 2.0), name="edge")
    for lx in (-0.17, 0.41):
        for ly in (0.6, 0.84):
            L.cyl(0.012, 0.54, loc=(lx, ly, 0.27), mat=stm, name="leg", verts=12)
    milk = P.NT("milk")
    tc = milk.n("ShaderNodeTexCoord")
    wv = milk.n("ShaderNodeTexWave", "wave", Scale=18.0, Distortion=2.0); wv.wave_type = "RINGS"; milk.l(tc.outputs["Object"], wv.inputs["Vector"])
    bump = milk.n("ShaderNodeBump", Strength=0.4); milk.l(wv.outputs["Fac"], bump.inputs["Height"])
    pb = milk.n("ShaderNodeBsdfPrincipled", Roughness=0.15); pb.inputs["Base Color"].default_value = (0.95, 0.95, 0.92, 1)
    pb.inputs["Emission Color"].default_value = (1, 1, 0.95, 1); pb.inputs["Emission Strength"].default_value = 1.5
    pb.inputs["Subsurface Weight"].default_value = 0.5
    milk.l(bump.outputs[0], pb.inputs["Normal"]); milk.l(pb.outputs[0], milk.out.inputs[0])
    bowls = []
    for (x, y) in ((0.0, 0.73), (0.27, 0.68)):
        L.cyl(0.1, 0.035, loc=(x, y, 0.578), mat=metal, name="bowl", verts=64)
        m = L.cyl(0.088, 0.005, loc=(x, y, 0.593), mat=milk.m, name="milk", verts=64)
        bowls.append(m)
    # 혀 (분홍 빛)
    tm = L.glow("tongue", (1.0, 0.35, 0.45), 4.0)
    tongues = []
    for jaw, k in ((D["bjaw"], 1.0), (D["pjaw"], 0.8)):
        tr = L.empty("troot", loc=(0, 0.06 * k, -0.01 * k)); tr.parent = jaw
        tg = P.mb("tongue", [P._cap((0, 0, 0), (0, 0.07 * k, -0.01 * k), 0.025 * k)], res=0.003, thr=0.6, mat=tm); tg.parent = tr
        tongues.append(tr)
    # 떨어지는 우유 방울 (강아지 가슴 아래)
    dm = L.glow("drop", (1.0, 1.0, 0.96), 3.0)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=1.0)
    dp = bpy.context.object; dp.data.materials.append(dm); dp.hide_render = True
    drops = []
    for k in range(90):
        o = bpy.data.objects.new("dr", dp.data); bpy.context.collection.objects.link(o)
        o.visible_shadow = False
        drops.append((o, rnd.uniform(0, 1), rnd.uniform(-0.01, 0.01), rnd.uniform(-0.01, 0.01), rnd.uniform(0.004, 0.008)))
    puddle = L.cyl(0.12, 0.004, loc=(0.24, 0.47, 0.004), mat=milk.m, name="puddle", verts=48)
    dust = P.dust(200, (1.0, 1.0, 1.2), rnd)
    rim = L.area("rim", (1.0, 1.6, 1.4), (0.1, 0.6, 0.6), 5, 0.8, (0.5, 0.8, 1.0)); rim.visible_camera = False
    L.area("key", (0.6, 1.4, 1.2), (0.1, 0.8, 0.55), 6, 0.4, (1.0, 0.95, 0.85)).visible_camera = False
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=50, fstop=2.0, focus=1.0)
    cam.data.clip_start = 0.01
    P.portrait_lens(cam, s, 0.7)
    big_root, ph_root, pup_root = D["big_root"], D["ph_root"], D["pup_root"]
    bpy.context.view_layer.update()
    src0 = pup_root.matrix_world @ Vector((0, 0.0, -0.17))

    def update(f):
        t = f / (F - 1)
        hb.t.nodes["sc"].inputs[1].default_value = f * 0.0006; hp.t.nodes["sc"].inputs[1].default_value = f * 0.0006
        milk.t.nodes["wave"].inputs["Phase Offset"].default_value = f * 0.25
        # 고개 숙여 핥기
        lb = 0.5 + 0.5 * math.sin(f * 0.32)
        lp = 0.5 + 0.5 * math.sin(f * 0.38 + 1.3)
        big_root.rotation_euler = (-0.7 - 0.08 * lb, 0, -0.05)
        big_root.location = (0, 0.5, 0.74 - 0.02 * lb)
        ph_root.rotation_euler = (-0.55 - 0.1 * lp, 0.0, 0.6)
        D["bjaw"].rotation_euler = (0.25 + 0.15 * lb, 0, 0)
        D["pjaw"].rotation_euler = (0.3 + 0.2 * lp, 0, 0)
        tongues[0].location = (0, 0.03 + 0.07 * lb, -0.01)
        tongues[1].location = (0, 0.02 + 0.06 * lp, -0.01)
        for i, b in enumerate(bowls):
            b.location.z = 0.593 - 0.003 * t * (1 + i)
        # 강아지 가슴 끝에서 떨어지는 우유
        src = src0
        rate = 0.6 + 0.8 * sm((f - 340) / 60)
        for o, ph, dx, dy, r in drops:
            u = (f * 0.012 * rate + ph) % 1.0
            on = 1.0 if (ph < rate / 1.4) else 0.0
            z = src.z - (src.z - 0.0) * u * u
            o.location = (src.x + dx * (1 + u), src.y + dy, z)
            sc = r * on * (0.6 + 0.6 * rate)
            o.scale = (sc, sc, sc * (1.0 + 2.5 * u))
        puddle.scale = (0.2 + 0.6 * sm(t), 0.2 + 0.6 * sm(t), 1)
        puddle.location = (src.x, src.y, 0.004)
        a = math.radians(35 + 45 * sm(t))
        r = 1.3 - 0.35 * sm(t)
        cp = Vector((0.15 + math.sin(a) * r, 0.6 + math.cos(a) * r, 0.8 - 0.15 * sm(t)))
        tg = Vector((0.13, 0.58, 0.62 - 0.14 * sm((t - 0.3) / 0.6)))
        L.aim(cam, cp, tg)
        cam.data.dof.focus_distance = (cp - tg).length
    return lambda f: update(f * 719.0 / max(1, s["frames"] - 1))
