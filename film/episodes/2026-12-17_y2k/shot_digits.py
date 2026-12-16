"""숫자판: 검은 유리 바닥 위 거대한 크롬 숫자. 0~200: '1999' → 뒤 두 자리가 뒤집혀 '00' → 앞 '19'가 붉게 깜빡이며
컴퓨터가 읽은 '1900'. 200~419: 숫자가 사라지고 32칸 빛 큐브(4줄×8)가 차례로 차오름(2038년까지 세는 초) →
330 꽉 찬 순간 전부 꺼지고 맨 앞 칸만 빨갛게 켜짐(넘침) → 거대한 빨간 '1901' 이 튀어나옴."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from film import lib3d as L
from mathutils import Vector
import bpy

ANCHORS = ["a_digits", "a_bits"]


def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def text(body, loc, size=1.4, mat=None, name="t"):
    bpy.ops.object.text_add(location=loc); o = bpy.context.object; o.name = name
    o.data.body = body; o.data.align_x = "CENTER"; o.data.align_y = "CENTER"; o.data.size = size
    o.data.extrude = 0.12; o.data.bevel_depth = 0.025; o.data.bevel_resolution = 3
    o.rotation_euler = (math.radians(90), 0, 0)
    if mat: o.data.materials.append(mat)
    return o


def build(s):
    L.reset(1080, 1920)
    sc = bpy.context.scene
    c = sc.cycles; c.max_bounces = 8; c.glossy_bounces = 5; c.diffuse_bounces = 2
    try: sc.view_settings.look = "AgX - Punchy"
    except Exception: pass
    L.bloom(threshold=0.9, strength=0.8, size=0.6)
    L.world("studio_small_09", strength=0.35, rot=0.5, bg=(0.0, 0.0, 0.0))
    fl = L.principled("floor", (0.005, 0.005, 0.006), rough=0.06, coat=1.0)
    L.box(40, 40, 0.1, loc=(0, 0, -0.05), mat=fl, name="floor")
    blk = L.principled("blackwall", (0.0, 0.0, 0.0), rough=0.9)
    L.box(40, 0.2, 20, loc=(0, 6, 10), mat=blk, name="bwall")
    for k, (x, z, w, h, e) in enumerate(((0, 6, 14, 1.2, 4.0), (-6, 2.5, 1.0, 5, 3.0), (6, 2.5, 1.0, 5, 3.0), (0, 0.8, 14, 0.4, 2.0))):
        cd = L.box(w, 0.1, h, loc=(x, -14, z), mat=L.glow(f"card{k}", (1, 1, 1), e), name="card"); cd.visible_camera = False
    top = L.box(10, 3, 0.1, loc=(0, -2, 7), mat=L.glow("topcard", (0.9, 0.95, 1.0), 2.0), name="topcard"); top.visible_camera = False
    chrome = L.principled("chrome", (0.9, 0.92, 0.95), metal=1.0, rough=0.08)
    red = bpy.data.materials.new("redd"); red.use_nodes = True; rb = red.node_tree.nodes["Principled BSDF"]
    rb.inputs["Base Color"].default_value = (0.9, 0.9, 0.95, 1); rb.inputs["Metallic"].default_value = 1.0; rb.inputs["Roughness"].default_value = 0.1
    rb.inputs["Emission Color"].default_value = (1.0, 0.06, 0.03, 1); rb.inputs["Emission Strength"].default_value = 0.0
    xs = [-1.65, -0.55, 0.55, 1.65]
    first = [text(ch, (x, 0, 1.25), mat=(red if i < 2 else chrome), name=f"d{i}") for i, (x, ch) in enumerate(zip(xs, "1999"))]
    new = [text("0", (x, 0, 1.25), mat=chrome, name=f"n{i}") for i, x in enumerate(xs[2:])]
    L.empty("a_digits", loc=(0, 0, 1.25))
    # 비트 큐브
    bm = bpy.data.materials.new("bit"); bm.use_nodes = True; bnt = bm.node_tree; bb = bnt.nodes["Principled BSDF"]
    bb.inputs["Transmission Weight"].default_value = 0.6; bb.inputs["Roughness"].default_value = 0.1; bb.inputs["Coat Weight"].default_value = 1.0
    at = bnt.nodes.new("ShaderNodeAttribute"); at.attribute_type = "OBJECT"; at.attribute_name = "col"
    ae = bnt.nodes.new("ShaderNodeAttribute"); ae.attribute_type = "OBJECT"; ae.attribute_name = "em"
    bnt.links.new(at.outputs["Color"], bb.inputs["Base Color"]); bnt.links.new(at.outputs["Color"], bb.inputs["Emission Color"]); bnt.links.new(ae.outputs["Fac"], bb.inputs["Emission Strength"])
    bits = []
    for k in range(32):
        r_, c_ = divmod(k, 8)
        o = L.box(0.42, 0.42, 0.42, loc=(-1.6 + c_ * 0.46, 0, 2.6 - r_ * 0.46), mat=bm, name=f"bit{k}", bevel=0.04)
        o["col"] = (0.15, 0.6, 1.0); o["em"] = 0.0
        bits.append(o)
    L.empty("a_bits", loc=(0, 0, 1.9))
    big = text("1901", (0, -0.8, 1.2), size=1.3, mat=L.glow("r1901", (1.0, 0.08, 0.04), 6.0), name="y1901")
    key = L.area("key", (-3, -4, 5), (0, 0, 1.2), 400, 3, (1.0, 0.95, 0.9)); key.visible_camera = False; key.visible_glossy = False
    rim = L.area("rim", (3, 3, 4), (0, 0, 1.2), 300, 3, (0.4, 0.6, 1.0)); rim.visible_camera = False; rim.visible_glossy = False
    
    cam = L.camera((2.0, -6.5, 0.6), (0, 0, 1.3), lens=35, fstop=4.0, focus=10)
    N = s["frames"]

    def update(f):
        A = f < 200
        flip = sm((f - 60) / 30)
        for i, o in enumerate(first):
            o.hide_render = not A
            if i >= 2:
                o.rotation_euler = (math.radians(90 + 90 * flip), 0, 0); o.hide_render = (not A) or flip > 0.98
        for o in new:
            o.rotation_euler = (math.radians(-90 + 180 - 90 * (1 - flip) - 90 + 90), 0, 0)
            o.rotation_euler = (math.radians(90 - 90 * (1 - flip)), 0, 0)
            o.hide_render = (not A) or flip < 0.02
        blink = sm((f - 110) / 10) * (1 if (f // 7) % 2 == 0 or f > 150 else 0.3)
        rb.inputs["Emission Strength"].default_value = 6.0 * blink
        # 비트
        for k, o in enumerate(bits):
            o.hide_render = A
            if not A:
                pos = 31 - k                      # 오른쪽 아래부터 차오름
                filled = (f - 210) / 110.0 * 31
                on = 1.0 if (pos < filled and pos < 31) else 0.0
                over = f >= 330
                if over:
                    on = 1.0 if k == 0 else 0.0
                    o["col"] = (1.0, 0.06, 0.03) if k == 0 else (0.15, 0.6, 1.0)
                else:
                    o["col"] = (0.15, 0.6, 1.0)
                o["em"] = 2.2 * on + (8.0 if (over and k == 0 and (f // 6) % 2 == 0) else 0.0)
        pop = sm((f - 340) / 14)
        big.hide_render = pop < 0.01
        big.scale = (0.6 + 0.4 * pop + 0.08 * math.sin(min(1, (f - 340) / 20) * math.pi),) * 3
        t = f / (N - 1)
        if A:
            u = f / 199.0
            p = Vector((2.2 - 3.6 * sm(u), -8.6 + 1.6 * sm(u), 0.9 + 0.5 * sm(u)))
            tgt = Vector((0, 0, 1.3))
        else:
            u = (f - 200) / (N - 200.0)
            p = Vector((-1.5 + 2.8 * sm(u), -9.5 + 1.2 * sm(u), 1.6 + 0.5 * sm(u)))
            tgt = Vector((0, 0, 1.9 - 0.5 * pop))
        L.aim(cam, p, tgt); cam.data.dof.focus_distance = (p - tgt).length
    return update
