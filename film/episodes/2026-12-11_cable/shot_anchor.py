"""범인 장면: 배의 닻이 바닥을 긁으며 끌려오다 케이블에 걸려 케이블을 끌어당김.
0~110 닻이 모래를 긁으며 다가옴 (모래 먼지) / 110 걸림 (화면 살짝 흔들림) / 110~240 케이블이 V 자로 끌려 들림."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ocean as O
import parts as P
from film import lib3d as L
from mathutils import Vector

ANCHORS = ["a_anchor", "a_hook", "a_cable"]


def sm(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def build(s):
    L.reset(1080, 1920)
    M = O.ocean(seed=5, size=(70, 120))
    xo = lambda y: 0.0
    pts = O.cable_points(xo, -45, 75, n=120, r=0.14)
    cab = L.curve_tube(pts, radius=0.14, name="cable", mat=M["cable"])
    an = P.anchor(M)
    an.rotation_euler = (0, math.radians(58), 0)  # 막대가 +x 위로 기울고, -x 쪽 갈퀴가 모래를 긁음
    ch = P.chain(M, (0, 0, 0), (0, 0, 30), name="chain")
    rnd = random.Random(8)
    dust_m = L.principled("dust", (0.45, 0.42, 0.35), rough=1.0, alpha=0.35)
    dust = []
    for k in range(70):
        ob = L.sphere(1.0, loc=(0, 0, -5), mat=dust_m, name=f"dust{k}", seg=12)
        dust.append((ob, rnd.uniform(0, 1), Vector((rnd.uniform(0.5, 2.5), rnd.uniform(-1.6, 1.6), rnd.uniform(0.1, 1.4))), rnd.uniform(0.15, 0.5)))
    for nm in ANCHORS:
        L.empty(nm)
    cam = L.camera((-7, -11, 2.2), (0, 0, 0.8), lens=35, fstop=3.5, focus=13)
    N = s["frames"]
    HOOK = 110

    def ax_at(f):
        """닻 갈퀴 위치 x: 오른쪽(+x 9) 에서 케이블(x 0) 쪽으로 오다 걸린 뒤 더 끌려감."""
        if f <= HOOK:
            return 9.0 - 9.0 * (f / HOOK) ** 0.9
        return -6.0 * sm((f - HOOK) / 120)

    def update(f):
        O.tick(M, f)
        x = ax_at(f)
        lift = 0.0 if f <= HOOK else 1.6 * sm((f - HOOK) / 110)
        z = O.floor_h(x, 0) + 0.2 + lift
        an.location = (x, 0.0, z)
        an.rotation_euler = (math.radians(3 * math.sin(f / 9)), math.radians(58 + 8 * sm((f - HOOK) / 60)), 0)
        # 사슬: 닻 고리에서 위 오른쪽 멀리(배 쪽)로
        ring = Vector((x + 6.2 * math.sin(math.radians(58)), 0, z + 6.2 * math.cos(math.radians(58))))
        top = Vector((x + 26, 3, 34))
        d = top - ring
        for k, lk in enumerate(sorted(ch.children, key=lambda o: int(o.name[5:]))):
            u = (k + 0.5) / len(ch.children)
            sag = Vector((0, 0, -3.5 * math.sin(math.pi * u)))
            lk.location = ring + d * u + sag
        # 케이블: 걸린 뒤 닻을 따라 -x 로 V 자, 살짝 들림
        if f > HOOK:
            D = -x
            w = 3.0 + 2.2 * D
            def disp(y):
                g = math.exp(-(y / w) ** 2)
                return g
            newp = []
            for (px, py, pz) in pts:
                g = disp(py)
                newp.append((px - D * g, py, pz + lift * 0.9 * g))
            O.set_points(cab, newp)
        else:
            O.set_points(cab, pts)
        # 모래 먼지: 닻 뒤쪽(+x)으로 피어오름
        for ob, ph, off, sc in dust:
            age = ((f / 60.0) + ph) % 1.0
            on = 1.0 if f > 8 else 0.0
            ob.location = (x + off.x * (0.6 + age * 1.6), off.y * (1 + age), O.floor_h(x, 0) + off.z * age * 2.2)
            r = max(0.001, sc * (0.3 + age * 1.6) * (1 - age) * on * (1.6 if f > HOOK - 6 and f < HOOK + 40 else 1.0))
            ob.scale = (r, r, r)
        L.bpy.data.objects["a_anchor"].location = (x + 3.0, 0, z + 2.2)
        L.bpy.data.objects["a_hook"].location = (x - 0.8, 0, O.floor_h(x, 0) + 0.4)
        L.bpy.data.objects["a_cable"].location = (0, 10, O.floor_h(0, 10) + 0.15)
        # 카메라: 낮게, 닻을 따라 천천히 / 걸릴 때 흔들림
        t = f / (N - 1)
        shake = 0.12 * math.exp(-max(0, f - HOOK) / 10) * math.sin(f * 2.3) if f >= HOOK else 0.0
        p = Vector((lerp(-4, -7, t) + x * 0.35, lerp(-14, -12, t), 2.6 + shake))
        tgt = Vector((x * 0.6 + 1.5, 0.5, 1.6 + shake * 0.5))
        L.aim(cam, p, tgt)
        cam.data.dof.focus_distance = (p - Vector((x, 0, z))).length
    return update


def lerp(a, b, t):
    return a + (b - a) * t
