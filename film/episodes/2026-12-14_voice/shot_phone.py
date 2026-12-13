"""가짜 목소리 사기: 한밤 어두운 나무 식탁 위, 폰이 '엄마' 수신 화면으로 부르르 떨림. 화면 위로 붉은 홀로그램 음성
파형 막대가 솟아 지지직 깨지고(글리치) 다시 붙음 — 목소리가 진짜처럼 보이지만 조각난 가짜. 붉은 빛이 맥박처럼 테이블을
훑고, 옆 머그·열쇠가 진동에 미세하게 떨림. 카메라: 낮게 옆에서 들어와 폰 위로 천천히 올라감. 0~239."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from film import lib3d as L
from mathutils import Vector
import bpy

HERE = Path(__file__).resolve().parent
ANCHORS = ["a_phone", "a_wave"]


def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def build(s):
    L.reset(1080, 1920)
    sc = bpy.context.scene
    c = sc.cycles; c.max_bounces = 6; c.glossy_bounces = 3; c.diffuse_bounces = 2; c.transmission_bounces = 4
    try: sc.view_settings.look = "AgX - Punchy"
    except Exception: pass
    L.bloom(threshold=0.9, strength=0.6, size=0.6)
    L.world("studio_small_09", strength=0.015, rot=0.0, bg=(0.002, 0.002, 0.003))
    rnd = random.Random(5)
    wood = L.add_bump(L.principled("table", (0.12, 0.06, 0.03), rough=0.3, coat=0.6, coat_rough=0.05), "lines", 40, 0.4, 0.0008)
    L.box(3, 3, 0.05, loc=(0, 0, -0.025), mat=wood, name="table")
    ph = L.empty("phone", loc=(0, 0, 0.0045))
    ph.rotation_euler = (0, 0, math.radians(18))
    body = L.principled("body", (0.05, 0.05, 0.06), metal=0.9, rough=0.25)
    L.rrect(0.074, 0.154, 0.01, 0.008, mat=body, parent=ph, name="ph_body", edge=0.002)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0.0042))
    scr = bpy.context.object; scr.name = "screen"; scr.scale = (0.068, 0.147, 1); scr.parent = ph
    sm_ = bpy.data.materials.new("scr"); sm_.use_nodes = True; nt = sm_.node_tree
    pb = nt.nodes["Principled BSDF"]; pb.inputs["Base Color"].default_value = (0, 0, 0, 1); pb.inputs["Roughness"].default_value = 0.05; pb.inputs["Coat Weight"].default_value = 1.0
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(str(HERE / "phone_screen.png"))
    nt.links.new(tx.outputs["Color"], pb.inputs["Emission Color"]); pb.inputs["Emission Strength"].default_value = 2.6
    scr.data.materials.append(sm_)
    # 머그 + 열쇠
    mug = L.lathe([(0.0, 0.0), (0.04, 0.0), (0.042, 0.004), (0.043, 0.1), (0.039, 0.1), (0.038, 0.008), (0.0, 0.008)], name="mug", mat=L.principled("mug", (0.7, 0.68, 0.62), rough=0.25, coat=0.6), loc=(-0.17, 0.16, 0.0)) if hasattr(L, "lathe") else None
    keys = L.empty("keys", loc=(0.13, -0.12, 0.002))
    km = L.principled("key", (0.75, 0.65, 0.4), metal=1.0, rough=0.25)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.016, minor_radius=0.0015, location=(0, 0, 0.0015)); bpy.context.object.parent = keys; bpy.context.object.data.materials.append(km)
    for k in range(2):
        L.box(0.045, 0.012, 0.002, loc=(0.03 + 0.005 * k, -0.005 + 0.012 * k, 0.001 + 0.002 * k), rot=(0, 0, 0.5 * k - 0.2), mat=km, parent=keys, name="key")
    # 붉은 홀로그램 파형 막대
    hm = bpy.data.materials.new("holo"); hm.use_nodes = True; hn = hm.node_tree
    for n_ in list(hn.nodes): hn.nodes.remove(n_)
    ho = hn.nodes.new("ShaderNodeOutputMaterial"); he = hn.nodes.new("ShaderNodeEmission"); ht = hn.nodes.new("ShaderNodeBsdfTransparent"); hmx = hn.nodes.new("ShaderNodeMixShader")
    he.inputs[0].default_value = (1.0, 0.08, 0.05, 1); he.inputs[1].default_value = 5
    hmx.inputs[0].default_value = 0.75
    hn.links.new(ht.outputs[0], hmx.inputs[1]); hn.links.new(he.outputs[0], hmx.inputs[2]); hn.links.new(hmx.outputs[0], ho.inputs[0])
    bars = []
    NB = 48
    for i in range(NB):
        b = L.box(0.0014, 0.0014, 1.0, loc=(0, 0, 0), mat=hm, name=f"bar{i}")
        bars.append((b, (i - NB / 2) * 0.0026, rnd.uniform(0, 6.28), rnd.random()))
    aph = L.empty("a_phone", loc=(0, 0.0, 0.01)); aph.parent = ph
    awv = L.empty("a_wave", loc=(0, 0.0, 0.09))
    red = bpy.data.lights.new("red", "POINT"); red.color = (1.0, 0.1, 0.06); red.shadow_soft_size = 0.02
    ro = bpy.data.objects.new("red", red); bpy.context.collection.objects.link(ro); ro.location = (0, 0, 0.08); ro.visible_glossy = False
    L.area("cool", (-0.6, 0.5, 0.7), (0, 0, 0.05), 6, 0.6, (0.4, 0.5, 1.0)); bpy.data.objects["cool"].visible_camera = False; bpy.data.objects["cool"].visible_glossy = False
    L.area("rimr", (0.5, 0.6, 0.25), (0, 0, 0.03), 5, 0.4, (1.0, 0.2, 0.15)); bpy.data.objects["rimr"].visible_camera = False; bpy.data.objects["rimr"].visible_glossy = False
    cam = L.camera((0.35, -0.3, 0.06), (0, 0, 0.04), lens=40, fstop=2.8, focus=0.45)
    N = s["frames"]

    def update(f):
        buzz = (math.sin(f * 0.21) > -0.2)                      # 진동 켜짐/꺼짐 리듬
        j = 0.0012 if buzz else 0.0
        r_ = random.Random(f)
        ph.location = (r_.uniform(-j, j), r_.uniform(-j, j), 0.0045)
        ph.rotation_euler = (0, 0, math.radians(18) + r_.uniform(-j, j) * 3)
        keys.location = (0.13 + r_.uniform(-j, j) * 0.3, -0.12, 0.002)
        grow = sm((f - 15) / 40)
        glitch = 1.0 if (f % 37) in (0, 1, 2, 3) or (f % 53) in (0, 1) else 0.0
        for b, x, ph_, rr in bars:
            env = math.exp(-((x / 0.05) ** 2) * 1.2)
            h = 0.003 + 0.06 * env * grow * (0.35 + 0.65 * abs(math.sin(f * 0.18 + ph_)))
            off = Vector((0.0, 0.0, 0.0))
            if glitch:
                off = Vector((r_.uniform(-0.012, 0.012), r_.uniform(-0.006, 0.006), r_.uniform(-0.01, 0.01)))
                h *= r_.uniform(0.3, 1.6)
            b.scale = (1, 1, h)
            b.location = Vector((x * 0.95, x * 0.31, 0.065)) + off
        hm.node_tree.nodes["Emission"].inputs[1].default_value = 5 * grow * (1.6 if glitch else 1.0)
        red.energy = (0.4 + 0.6 * (0.5 + 0.5 * math.sin(f * 0.25))) * 1.6 * grow
        t = f / (N - 1); e = sm(t)
        d = Vector((0.31, -0.95, 0.0))
        side = Vector((0.95, 0.31, 0.0))
        p = d * (0.3 - 0.08 * e) + side * (0.12 - 0.12 * e) + Vector((0, 0, 0.07 + 0.13 * e))
        tgt = Vector((0, 0, 0.03)) + d * 0.01
        L.aim(cam, p, tgt); cam.data.dof.focus_distance = (p - Vector((0, 0, 0.0))).length
    return update
