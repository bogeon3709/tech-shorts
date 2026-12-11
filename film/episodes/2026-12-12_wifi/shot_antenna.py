"""공유기 초근접: 안테나 3개 끝이 차례로 빛나며 신호를 받음. 바깥에서 되돌아오는 전파 껍질이 안테나로 모여듦 (받는 느낌).
카메라는 낮게 옆에서 안테나 끝을 따라 올라감. 0~239."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import body as B
from film import lib3d as L
from mathutils import Vector

ANCHORS = ["a_tip0", "a_tip1", "a_tip2", "a_router"]


def build(s):
    L.reset(1080, 1920)
    L.world("studio_small_09", strength=0.15, rot=2.0, bg=(0.005, 0.008, 0.014))
    wood = L.add_bump(L.principled("wood", (0.3, 0.2, 0.13), rough=0.4, coat=0.3, coat_rough=0.1), "lines", 30, 0.25, 0.0008)
    L.box(2.0, 1.0, 0.04, loc=(0, 0.1, -0.02), mat=wood, name="shelf")
    rbody = L.add_bump(L.principled("rbody", (0.9, 0.91, 0.93), rough=0.28, coat=0.5, coat_rough=0.08), "noise", 300, 0.05, 0.0003)
    ant = L.add_bump(L.principled("ant", (0.08, 0.08, 0.09), rough=0.35), "noise", 400, 0.1, 0.0002)
    led = L.glow("led", (0.35, 0.95, 0.6), 10.0)
    rt, tips = B.router(loc=(0, 0, 0), mat_body=rbody, mat_ant=ant, led=led)
    caps = []
    for i, tp in enumerate(tips):
        m = L.glow(f"cap{i}", (0.4, 0.9, 1.0), 0.0)
        c = L.sphere(0.012, loc=(0, 0, 0), mat=m, parent=tp, name=f"cap{i}", seg=16)
        caps.append(m)
    waves = []
    for i in range(0):  # 전파 고리는 화면(2D)에서 그림 — 3D 고리는 옆에서 보면 막대처럼 보여서 뺌
        m = L.glow(f"rw{i}", (0.4, 0.9, 1.0), 0.0)
        sh = L.torus(1.0, 0.004, loc=(0, 0.075, 0.2), mat=m, name=f"rw{i}", seg=128)
        sh.visible_shadow = sh.visible_diffuse = sh.visible_glossy = False
        waves.append((sh, m))
    for nm in ANCHORS:
        L.empty(nm)
    L.area("key", (-0.8, -0.9, 0.9), (0, 0, 0.1), 40, 0.5, (1.0, 0.95, 0.9))
    L.area("rim", (0.7, 0.8, 0.5), (0, 0, 0.15), 30, 0.3, (0.5, 0.8, 1.0))
    cam = L.camera((0.35, -0.55, 0.12), (0, 0.05, 0.12), lens=55, fstop=2.8, focus=0.65)
    N = s["frames"]
    import bpy

    def update(f):
        u = f / (N - 1)
        # 되돌아오는 전파: 반지름 1.2 → 0.02 로 줄어들며 밝아짐 (받는 신호)
        for i, (sh, m) in enumerate(waves):
            ph = ((f + i * 48) % 240) / 240.0
            r = 1.2 * (1 - ph) + 0.03
            sh.scale = (r, r, 1.0)
            sh.location.z = 0.2 + 0.05 * math.sin(ph * 6 + i)
            m.node_tree.nodes["Emission"].inputs[1].default_value = 25.0 * min(1.0, ph * 3) * (1 - max(0.0, ph - 0.85) * 6.6)
        # 안테나 끝: 전파가 닿을 때마다 차례로 번쩍
        for i, m in enumerate(caps):
            ph = ((f + i * 16) % 48) / 48.0
            m.node_tree.nodes["Emission"].inputs[1].default_value = 4.0 + 30.0 * math.exp(-ph * 8)
        bpy.context.view_layer.update()
        for i, tp in enumerate(tips):
            L.bpy.data.objects[f"a_tip{i}"].location = tp.matrix_world.translation
        L.bpy.data.objects["a_router"].location = (0, 0, 0.04)
        e = u * u * (3 - 2 * u)
        p = Vector((lerp(0.42, -0.22, e), lerp(-0.6, -0.62, e), lerp(0.08, 0.22, e)))
        tgt = Vector((0, 0.06, lerp(0.08, 0.16, e)))
        L.aim(cam, p, tgt)
        cam.data.dof.focus_distance = (p - tgt).length
    return update


def lerp(a, b, t):
    return a + (b - a) * t
