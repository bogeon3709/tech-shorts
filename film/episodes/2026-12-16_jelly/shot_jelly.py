"""주인공 해파리 (훅·클라이맥스): 깊은 바다 빛줄기 속, 박동기를 단 보름달물해파리. 0~140 느긋한 박동(장치 꺼짐),
140~ 장치 LED 켜지고 박동마다 금 전극 끝에서 파란 전기 번쩍 + 박동 3배 빨라지며 위로 쭉쭉 솟음.
카메라: 해파리 옆을 천천히 돌며 함께 올라감, 중간에 장치 쪽으로 다가감. 0~359."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as PT
from film import lib3d as L
from mathutils import Vector
import bpy

ANCHORS = ["a_device", "a_jelly"]


def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def build(s):
    L.reset(1080, 1920)
    PT.setup_look(exposure=0.0, bloom=0.7)
    S = PT.ocean(haze=0.018, snow=260, size=10)
    J = PT.Jelly("jelly", loc=(0, 0, -1.2), device=True, ntent=280, dev_v=-2.1)
    adv = L.empty("a_device", parent=J.device)
    ajl = L.empty("a_jelly", loc=(0, 0, 0.1), parent=J.root)
    rim = L.area("rim", (-2.5, 2.5, 1.0), (0, 0, 0), 300, 2, (0.4, 0.7, 1.0)); rim.visible_camera = False; rim.visible_glossy = False; rim.visible_transmission = False
    key = L.area("key", (2.5, -2.0, 0.5), (0, 0, 0), 120, 2, (0.7, 0.85, 1.0)); key.visible_camera = False; key.visible_transmission = False; key.visible_glossy = False
    flash = bpy.data.lights.new("flash", "POINT"); flash.color = (0.4, 0.75, 1.0); flash.shadow_soft_size = 0.05
    fo = bpy.data.objects.new("flash", flash); bpy.context.collection.objects.link(fo); fo.parent = J.device; fo.location = (0, 0, 0.05)
    cam = L.camera((1.8, -2.6, -0.9), (0, 0, -1.2), lens=40, fstop=2.8, focus=3.0)
    N = s["frames"]
    # 박동 위상 누적 (느림 → 3배)
    ph = [0.0]; zz = [0.0]
    states = []
    phase = 0.0; z = 0.0; prev_c = 0.0
    for f in range(N + 1):
        on = sm((f - 140) / 20)
        rate = (1 / 75.0) * (1 + 2 * on)
        phase += rate
        x = phase % 1.0
        c = math.sin(math.pi * min(1.0, x / 0.35)) ** 2 if x < 0.35 else 0.0
        z += 0.004 * c * (1 + 0.6 * on) + 0.0003
        states.append((c, z, on, x))

    def update(f):
        PT.snow_drift(S, f)
        c, z, on, x = states[min(f, N)]
        vel = c * (0.5 + on)
        J.root.location = (0, 0, -1.2 + z)
        J.root.rotation_euler = (0.06 * math.sin(f * 0.011), 0.05 * math.cos(f * 0.009), 0.0)
        J.update(f, c, vel)
        spark = on * (1.0 if x < 0.08 else 0.0)
        J.spark_m.node_tree.nodes["Emission"].inputs[1].default_value = 60 * spark
        J.led_m.node_tree.nodes["Emission"].inputs[1].default_value = 25 * on * (0.6 + 0.4 * (x < 0.5))
        flash.energy = 25 * spark
        t = f / (N - 1)
        ang = math.radians(-35 + 60 * sm(t))
        d = 2.8 - 1.0 * sm((t - 0.3) / 0.3) + 0.6 * sm((t - 0.75) / 0.25)
        tgt = Vector((0, 0, -1.2 + z + 0.05))
        p = tgt + Vector((d * math.sin(ang), -d * math.cos(ang), 0.55 + 0.25 * math.sin(t * 3)))
        L.aim(cam, p, tgt); cam.data.dof.focus_distance = (p - tgt).length
    return update
