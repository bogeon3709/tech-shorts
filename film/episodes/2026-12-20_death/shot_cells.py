"""현미경 속 뇌세포 (1장): 검은 배경에 형광으로 빛나는 신경세포(초록, 가지 뻗은 몸통)·별세포(빨강)·세포핵(파랑) 숲.
0~150 망가진 상태: 가지가 끊겨 조각나고 흐릿하게 흩어져 있음 → 150~330 조각들이 제자리로 모여 가지가 다시 이어지고
밝아짐(브레인엑스로 보존된 상태) → 330~ 신경 신호처럼 빛이 가지를 따라 흐르진 않음(의식 없음) — 잔잔한 반짝임.
카메라: 세포 숲 사이를 천천히 미끄러지듯 지나감."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as PT
from film import lib3d as L
from mathutils import Vector
import bpy

ANCHORS = ["a_neuron", "a_astro"]


def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def branch(rnd, start, d, length, depth, out):
    pts = [start]; p = Vector(start); dd = Vector(d).normalized()
    for k in range(6):
        dd = (dd + Vector((rnd.gauss(0, 0.35), rnd.gauss(0, 0.35), rnd.gauss(0, 0.35)))).normalized()
        p = p + dd * length / 6
        pts.append(p.copy())
    out.append((pts, depth))
    if depth < 2:
        for _ in range(2):
            j = rnd.randint(2, 5)
            branch(rnd, pts[j], dd + Vector((rnd.gauss(0, 0.8), rnd.gauss(0, 0.8), rnd.gauss(0, 0.8))), length * 0.6, depth + 1, out)


def build(s):
    PT.reset(s)
    PT.look(exposure=0.0, bloom=0.9)
    L.world("studio_small_09", strength=0.0, rot=0.0, bg=(0.0, 0.0, 0.0))
    rnd = random.Random(11)
    G = L.glow("neu", (0.25, 1.0, 0.35), 0.0); R = L.glow("ast", (1.0, 0.2, 0.25), 0.0); Bm = L.glow("nuc", (0.25, 0.4, 1.0), 0.0)
    items = []
    def cell(c, kind):
        mat = G if kind == "n" else R
        body = L.sphere(rnd.uniform(0.05, 0.08), loc=tuple(c), mat=mat, name="soma", seg=16)
        nuc = L.sphere(0.03, loc=tuple(c), mat=Bm, name="nuc", seg=12)
        out = []
        for _ in range(rnd.randint(4, 6) if kind == "n" else rnd.randint(6, 9)):
            branch(rnd, c, (rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1)), rnd.uniform(0.5, 1.0) if kind == "n" else rnd.uniform(0.25, 0.45), 0 if kind == "n" else 1, out)
        segs = []
        for pts, depth in out:
            for a, b in zip(pts, pts[1:]):
                mid = (a + b) / 2
                o = L.curve_tube([tuple(a), tuple(b)], radius=(0.012 if depth == 0 else 0.007 if depth == 1 else 0.004) * (1 if kind == "n" else 0.8), mat=mat, name="seg")
                segs.append((o, mid, Vector((rnd.gauss(0, 0.5), rnd.gauss(0, 0.5), rnd.gauss(0, 0.5))), Vector((rnd.uniform(-2, 2), rnd.uniform(-2, 2), rnd.uniform(-2, 2))), rnd.random()))
        items.append((body, nuc, segs))
    for k in range(16):
        c = Vector((rnd.uniform(-3, 3), rnd.uniform(-1.5, 4), rnd.uniform(-1.2, 1.2)))
        cell(c, "n" if k % 3 else "a")
    L.empty("a_neuron", loc=tuple(items[1][0].location)); L.empty("a_astro", loc=tuple(items[0][0].location))
    cam = L.camera((-1.2, -3.0, 0.3), (0, 0, 0), lens=35, fstop=1.4, focus=3.0)
    N = 420
    if s.get("portrait"): cam.data.lens *= s.get("lens_mul", 0.8)

    def update(f):
        heal = sm((f - 150) / 180)
        for body, nuc, segs in items:
            for o, mid, drift, spin, d in segs:
                h = sm((f - 150 - d * 80) / 120)
                br = (1 - h)
                o.location = drift * br * 0.6 + Vector((0, 0, -0.15 * br * d))
                o.rotation_euler = tuple(spin * 0.4 * br)
                o.scale = (1.0,) * 3
        G.node_tree.nodes["Emission"].inputs[1].default_value = 1.2 + 4.5 * heal + 0.4 * math.sin(f * 0.07)
        R.node_tree.nodes["Emission"].inputs[1].default_value = 1.0 + 3.5 * heal
        Bm.node_tree.nodes["Emission"].inputs[1].default_value = 2.0 + 3.0 * heal
        t = f / (N - 1); e = sm(t)
        p = Vector((-1.2 + 1.6 * e, -3.0 + 1.3 * e, 0.3 + 0.2 * math.sin(t * 3)))
        tgt = Vector((0.3 * e, 1.0 + 1.0 * e, 0.0))
        L.aim(cam, p, tgt); cam.data.dof.focus_distance = max(1.0, (p - tgt).length * 0.7)
    return lambda f: update(f * 419.0 / max(1, s["frames"] - 1))
