"""지옥의 문 (2장): 밤 사막 한가운데 불타는 구덩이. 가장자리에 선 사람들과 지프. 카메라: 멀리 낮게 다가와 → 구덩이 위로 솟아 돌며 내려다봄. 0~719.
shots.json "dim": true 면 불이 점점 약해짐(3분의 1)."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P, pit
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def build(s):
    P.reset(s); P.look(exposure=0.9, bloom=0.5); rnd = random.Random(4); M = P.steel_set()
    H, size, anim, sp = pit.make(rnd); P.sun(direction=Vector((0.3, 0.5, -0.6)).normalized(), energy=0.8, angle=2, color=(0.6, 0.7, 1))
    for k, (a, r) in enumerate(((-2.0, 40.5), (-1.93, 41.5), (-1.86, 40.8), (-2.35, 41), (-0.3, 41), (0.9, 41.3))):
        x, y = r * math.cos(a), r * math.sin(a); z = float(H[int((y / size + 0.5) * 519), int((x / size + 0.5) * 519)]); P.suit_person((x, y, z), 1.78, a + math.pi / 2, ((0.12, 0.14, 0.2), (0.35, 0.1, 0.06), (0.2, 0.2, 0.18))[k % 3], seed=k)
    j = P.truck(M, "jp", "white"); j.scale = (0.75,) * 3; j.location = (-30, -44, 0.2); j.rotation_euler = (0, 0, 0.5)
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=26); cam.data.clip_end = 9000; P.portrait_lens(cam, s, 0.7); dim = s.get("dim")

    def update(f):
        t = f / 719.0; anim(f, 1 - 0.67 * sm(t * 1.25 - 0.1) if dim else 1.0)
        if dim: a = -0.4 + 0.5 * t; L.aim(cam, Vector((math.cos(a) * 64, math.sin(a) * 64, 34 + 10 * t)), Vector((0, 0, -11))); return
        k = sm((t - 0.2) / 0.42); a = -1.95 + 1.0 * sm((t - 0.15) / 0.85); r = 92 - 38 * sm(t / 0.5); L.aim(cam, Vector((math.cos(a) * r, math.sin(a) * r, 13 + 27 * k - 8 * sm((t - 0.65) / 0.35))), Vector((0, 0, 0 - 14 * k)))
    return P.at720(update, s)
