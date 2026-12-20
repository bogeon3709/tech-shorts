"""스무 번 넘게: 긴 어두운 복도 양쪽에 유리 칸 24개, 칸마다 홀로그램 두 머리 개(푸른 빛). 시간이 지나며 칸이 하나씩 붉게 바뀌고 꺼짐(며칠 만에 죽음).
복도 끝 한 칸만 오래 버팀 — 그 위에 떠 있는 숫자가 1 → 29 로 올라가다(380~600) 29 에서 붉게 멈춤.
카메라: 복도 입구에서 천천히 끝 칸으로 전진. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm
from film import lib3d as L
from mathutils import Vector
import bpy

ANCHORS = []
N = 12
GAP = 1.6


def to_mesh(objs):
    """메타볼들을 하나의 메시로 굳힘 (월드 좌표 그대로)."""
    import bmesh
    dg = bpy.context.evaluated_depsgraph_get()
    bm = bmesh.new()
    for o in objs:
        ev = o.evaluated_get(dg)
        try:
            me = bpy.data.meshes.new_from_object(ev)
        except Exception:
            continue
        if len(me.vertices) == 0:
            continue
        me.transform(o.matrix_world)
        bm.from_mesh(me)
    out = bpy.data.meshes.new("dogmesh"); bm.to_mesh(out); bm.free()
    for p in out.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new("proto", out); bpy.context.collection.objects.link(ob)
    ob.data.materials.append(objs[0].active_material if objs[0].active_material else None)
    return ob


def build(s):
    P.reset(s)
    P.look(exposure=0.0, bloom=0.9)
    F = 720
    rnd = random.Random(24)
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.0, 0.001, 0.004, 1)
    alive = P.holo("alive", (0.3, 0.8, 1.0), 2.4)
    dead = P.holo("dead", (1.0, 0.08, 0.05), 1.6)
    eye = L.glow("eye", (1, 1, 1), 10.0)
    # 원본 개 하나 → 메시로 굳혀 복제
    D = P.two_head_dog(alive, alive, eye, "k")
    bpy.context.view_layer.update()
    src = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("k")]
    proto = to_mesh(src)
    for o in list(bpy.data.objects):
        if (o.name.startswith("k") or o.name.startswith("eye") or o.name.startswith("seam")) and o is not proto:
            bpy.data.objects.remove(o, do_unlink=True)
    proto.hide_render = True; proto.hide_viewport = True
    P.lab_floor()
    glass = L.principled("glass", (0.7, 0.85, 1.0), rough=0.05)
    glass.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 1.0
    glass.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.25
    base_m = L.principled("base", (0.03, 0.03, 0.035), metal=0.85, rough=0.25)
    cells = []
    order = [(r, c) for r in range(4) for c in range(6)]
    for (r, c) in order:
        x = (c - 2.5) * 1.25
        y = 1.0 + r * 1.4
        last = (r == 0 and c == 3)
        L.cyl(0.5, 0.08, loc=(x, y, 0.04), mat=base_m, name="base", verts=48)
        rm = L.glow(f"ring{r}{c}", (0.3, 0.8, 1.0), 4.0)
        L.torus(0.5, 0.01, loc=(x, y, 0.085), mat=rm, name="ring", seg=64)
        L.torus(0.5, 0.008, loc=(x, y, 1.3), mat=rm, name="ringtop", seg=64)
        gc = L.cyl(0.49, 1.2, loc=(x, y, 0.69), mat=glass, name="pod", verts=48); gc.visible_shadow = False
        dg = bpy.data.objects.new("dog", proto.data); bpy.context.collection.objects.link(dg)
        dg.location = (x, y + 0.08, 0.09); dg.rotation_euler = (0, 0, math.radians(-150 + 20 * ((r + c) % 3)))
        dg.scale = (0.62,) * 3; dg.visible_shadow = False
        dg.material_slots[0].link = "OBJECT"; dg.material_slots[0].material = alive.m
        die = 9999 if last else 60 + (len(cells) * 17 + rnd.uniform(0, 40)) % 470
        cells.append(dict(dog=dg, panel=rm, die=die, last=last, y=y, x=x))
    lc = [c for c in cells if c["last"]][0]
    bpy.ops.object.text_add(location=(lc["x"], lc["y"], 1.45))
    txt = bpy.context.object; txt.data.body = "1"; txt.data.align_x = "CENTER"; txt.data.size = 0.5; txt.data.extrude = 0.02
    txt.rotation_euler = (math.pi / 2, 0, 0)
    tm = L.glow("txt", (0.4, 0.85, 1.0), 6.0); txt.data.materials.append(tm)
    txt.visible_shadow = False
    rnd2 = random.Random(5)
    dust = P.dust(260, (4.0, 4.0, 2.0), rnd2)
    for o, p, ph in dust:
        p.y += 3.0
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=28, fstop=2.8, focus=4.0)
    P.portrait_lens(cam, s, 0.7)

    def update(f):
        t = f / (F - 1)
        alive.t.nodes["sc"].inputs[1].default_value = f * 0.0006
        for c in cells:
            d = f >= c["die"]
            flick = (f >= c["die"] - 14) and (f < c["die"]) and (int(f) % 4 < 2)
            c["dog"].material_slots[0].material = dead.m if (d or flick) else alive.m
            em = c["panel"].node_tree.nodes["Emission"]
            em.inputs["Color"].default_value = (1.0, 0.08, 0.05, 1) if d else (0.3, 0.8, 1.0, 1)
            em.inputs["Strength"].default_value = (12 * math.exp(-max(0, f - c["die"]) / 40) + 1.0) if d else 4.0
        day = 1 + int(28 * sm((f - 380) / 220))
        txt.data.body = str(day)
        end = f >= 610
        if end:
            lc["dog"].material_slots[0].material = dead.m if int(f) % 6 < 3 or f > 640 else alive.m
            if f > 640:
                lc["panel"].node_tree.nodes["Emission"].inputs["Color"].default_value = (1.0, 0.08, 0.05, 1)
        tm.node_tree.nodes["Emission"].inputs["Color"].default_value = (1.0, 0.1, 0.06, 1) if end else (0.4, 0.85, 1.0, 1)
        tm.node_tree.nodes["Emission"].inputs["Strength"].default_value = (6 + 14 * math.exp(-max(0, f - 610) / 20)) * (f >= 360)
        for o, p, ph in dust:
            o.location = p + Vector((0.02 * math.sin(f * 0.01 + ph), 0.0, 0.02 * math.cos(f * 0.012 + ph)))
        u = sm(t)
        a = math.radians(-25 + 25 * u)
        r = 7.5 - 4.6 * u
        cp = Vector((lc["x"] + math.sin(a) * r, lc["y"] - math.cos(a) * r, 3.6 - 2.5 * u))
        tg = Vector((lc["x"] * u, 2.6 * (1 - u) + lc["y"] * u, 0.3 + 0.7 * u))
        L.aim(cam, cp, tg)
        cam.data.dof.focus_distance = (cp - tg).length
    return lambda f: update(f * 719.0 / max(1, s["frames"] - 1))
