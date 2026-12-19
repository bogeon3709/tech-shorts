"""고양이 투시 (고양이 장): 어두운 실험실 같은 검은 배경, 고양이 몸이 푸른 엑스레이처럼 반투명하게 빛나며 천천히 돎. 몸속에 장치가
밝게 보임 — 귓속 작은 마이크(금속 원통), 머리 아래 송신기(작은 상자), 등을 따라 꼬리 끝까지 이어진 가는 안테나 선. 장치가 차례로
켜지며 신호 파동(동심원)이 퍼짐. 카메라: 고양이 둘레를 천천히 돌다가 머리 쪽으로 다가감. 0~719."""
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
    P.look(exposure=0.0, bloom=0.8)
    F = 720
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.0, 0.004, 0.01, 1)
    # 엑스레이 재질: 가장자리일수록 밝은 푸른 빛, 속은 투명
    def xr_alpha(nt):
        lw = nt.n("ShaderNodeLayerWeight", Blend=0.5)
        return nt.math("POWER", lw.outputs["Facing"], 1.6)
    xr = P.emit_alpha("xray", (0.35, 0.75, 1.0), 2.0, xr_alpha)
    M = dict(fur=xr.m, fur_d=xr.m, eye=xr.m, pupil=xr.m, nose=xr.m)
    root, legs, tail, head, parts_ = P.cat(M, name="xcat", fur=False)
    for o in bpy.data.objects:
        if o.type in ("MESH", "CURVE"):
            o.visible_shadow = False
    # 뼈 (희미한 흰 선: 척추)
    bone = P.emit_alpha("bone", (0.85, 0.95, 1.0), 1.2)
    spine = [(0, 0.24, 0.31), (0, 0.17, 0.26), (0, 0.05, 0.25), (0, -0.07, 0.245), (0, -0.17, 0.235)]
    L.curve_tube(spine, radius=0.008, mat=bone.m, name="spine")
    for k in range(14):
        p = Vector(spine[1]).lerp(Vector(spine[-1]), k / 13)
        L.sphere(0.012, loc=p, mat=bone.m, name="vert", seg=8)
    # 장치
    dev = L.glow("dev", (1.0, 0.55, 0.15), 0.0)
    metal = L.principled("devm", (0.8, 0.8, 0.82), metal=1.0, rough=0.2)
    mic = L.cyl(0.006, 0.022, loc=(-0.03, 0.005, 0.05), rot=(0.3, 0, 0), mat=dev, parent=head, name="mic", verts=12)
    tx = L.box(0.03, 0.022, 0.012, loc=(0, -0.02, -0.035), mat=dev, parent=head, name="transmitter", bevel=0.002)
    wire = L.glow("wire", (1.0, 0.65, 0.25), 0.0)
    wpts = [(0, 0.2, 0.27), (0, 0.14, 0.27), (0, 0.0, 0.27), (0, -0.12, 0.26), (0, -0.2, 0.25), (0, -0.3, 0.32), (0, -0.36, 0.47)]
    L.curve_tube(wpts, radius=0.0025, mat=wire, name="antenna")
    L.curve_tube([(-0.03, 0.225, 0.35), (-0.015, 0.21, 0.3), (0, 0.2, 0.27)], radius=0.002, mat=wire, name="micwire")
    # 신호 파동 (머리 위로 퍼지는 고리)
    ring_m = P.emit_alpha("ringm", (1.0, 0.6, 0.2), 0.0)
    rings = []
    for k in range(3):
        o = L.torus(1.0, 0.004, loc=(0, -0.36, 0.47), mat=ring_m.m, name="ring"); o.scale = (0.001,) * 3
        rings.append(o)
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=50, fstop=4, focus=1)
    P.portrait_lens(cam, s, 0.6)

    def update(f):
        t = f / (F - 1)
        P.walk(legs, tail, head, root, f * 0.4, speed=0.6)
        tail.rotation_euler = (0.0, 0, 0)
        on_mic = sm((f - 120) / 30); on_tx = sm((f - 220) / 30); on_w = sm((f - 320) / 60)
        dev.node_tree.nodes["Emission"].inputs["Strength"].default_value = 25 * max(on_mic, on_tx)
        wire.node_tree.nodes["Emission"].inputs["Strength"].default_value = 18 * on_w * (0.8 + 0.2 * math.sin(f * 0.3))
        for k, o in enumerate(rings):
            ph = ((f - 380) / 60.0 + k / 3.0)
            if f < 380 or s.get("portrait"):   # 세로(쇼츠)에선 카메라에 너무 가까워 빛줄기처럼 보여서 뺌
                o.scale = (0.001,) * 3; continue
            u = ph % 1.0
            o.scale = (0.02 + 0.18 * u,) * 3
        ring_m.t.nodes["em"].inputs["Strength"].default_value = 6.0 * sm((f - 380) / 30)
        a = math.radians(30 + 100 * t)
        r = 1.3 - 0.4 * sm((t - 0.3) / 0.6)
        cp = Vector((math.sin(a) * r, math.cos(a) * r * -1 + 0.05, 0.38 + 0.12 * math.sin(t * 3)))
        tg = Vector((0, 0.02 + 0.15 * sm((t - 0.3) / 0.6), 0.25 + 0.05 * sm(t)))
        L.aim(cam, cp, tg)
        cam.data.dof.focus_distance = (cp - tg).length
    return lambda f: update(f * 719.0 / max(1, s["frames"] - 1))
