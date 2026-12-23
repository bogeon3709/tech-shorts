"""반물질 덫 (3장): 금빛 고리 전극들을 잘라 본 원통, 푸른 자기장 선 사이로 붉은 빛 알갱이 구름이 어디에도 닿지 않고 떠서 맴돎. count: 알갱이 92개가 하나하나 또렷이 보임 → 카메라가 멀어짐. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []


def build(s):
    ct = s.get("count"); P.reset(s); P.look(exposure=0.1, bloom=0.8); L.world("studio_small_09", 0.35, 0.8, bg=(0.004, 0.006, 0.012)); M = P.smats(); rnd = random.Random(92); au = L.principled("au", (0.95, 0.62, 0.2), metal=1, rough=0.16); cu = L.principled("cu", (0.85, 0.38, 0.2), metal=1, rough=0.2); wt = L.principled("ins", (0.85, 0.86, 0.88), rough=0.35)
    def half(R, r, w, x, mt):   # 반으로 자른 고리 (위·앞이 열림)
        n = 72; A = np.linspace(math.radians(-105), math.radians(100), n); vs = []; [vs.extend([(x - w / 2, r * math.cos(a), r * math.sin(a)), (x - w / 2, R * math.cos(a), R * math.sin(a)), (x + w / 2, R * math.cos(a), R * math.sin(a)), (x + w / 2, r * math.cos(a), r * math.sin(a))]) for a in A]; me = bpy.data.meshes.new("hf"); me.from_pydata(vs, [], [(i * 4 + j, i * 4 + 4 + j, i * 4 + 4 + (j + 1) % 4, i * 4 + (j + 1) % 4) for i in range(n - 1) for j in range(4)] + [(0, 1, 2, 3), tuple((n - 1) * 4 + k for k in (3, 2, 1, 0))]); me.materials.append(mt); o = bpy.data.objects.new("hf", me); bpy.context.collection.objects.link(o); b = o.modifiers.new("b", "BEVEL"); b.width = 0.015; b.segments = 3; return o
    for k in range(-4, 5): half(1.15, 0.92, 0.52, k * 0.62, au if k % 2 == 0 else cu); half(1.12, 0.97, 0.07, k * 0.62 + 0.31, wt)
    half(1.75, 1.4, 6.2, 0, M["steel"]); [half(1.38, 1.2, 0.34, x, cu) for x in np.linspace(-2.8, 2.8, 13)]; FL = []
    for r in (0.3, 0.62):
        for a in np.arange(8) * 0.785: FL.append(L.curve_tube([(x, r * (1 + 0.32 * (abs(x) / 3.2) ** 2.2) * math.cos(a), r * (1 + 0.32 * (abs(x) / 3.2) ** 2.2) * math.sin(a)) for x in np.linspace(-3.4, 3.4, 15)], radius=0.006, mat=P.holo("fld", (0.25, 0.6, 1), 1.6, 0.0).m))
    N = 92 if ct else 320; pm = L.glow("ap", (1, 0.28, 0.14), 22 if ct else 12); PT = P.spray(N, pm, rnd, 0.016, 0.026, 2); pul = P.spray(60, L.glow("pl", (0.5, 0.8, 1), 10), rnd, 0.012, 0.018, 1); lt = P.point("c", (0, 0, 0), 26, (1, 0.35, 0.2), 0.2); L.area("k", (-3, -5, 4), (0, 0, 0), 240, 2, (1, 0.94, 0.86)); L.area("r", (4, 2, 3), (0, 0, 0), 200, 2, (0.5, 0.7, 1)); cam = L.camera((0, 0, 0), (0, 0, 0), lens=34); P.portrait_lens(cam, s, 0.62)

    def update(f):
        bpy.context.scene.cycles.transparent_max_bounces = 40; t = f / 719.0; e = sm(t); lt.data.energy = 26 * (1 + 0.15 * math.sin(f * 0.15))
        for i, (o, a, b, c, d) in enumerate(PT): R = (0.05 + 0.3 * math.sqrt(a)) * (1.35 if ct else 1); th = 6.28 * b + f * (0.05 + 0.03 * c); x = (0.75 if ct else 0.55) * (d - 0.5) * 2 * math.cos(f * 0.02 * (0.6 + c) + 6 * a); o.location = (x, R * math.cos(th), R * math.sin(th)); k = (0.024 if ct else 0.018) * (1 + 0.35 * math.sin(f * 0.2 + 20 * a)); o.scale = (k, k, k)
        for o, a, b, c, d in pul: r = (0.3, 0.62)[int(c * 2) % 2]; an = int(b * 8) * 0.785; x = -3.4 + 6.8 * ((f * 0.004 * (0.6 + d) + a) % 1); w = r * (1 + 0.32 * (abs(x) / 3.2) ** 2.2); o.location = (x, w * math.cos(an), w * math.sin(an))
        if ct: a_ = -1.75 + 0.35 * e; R = 2.0 + 3.6 * sm((f - 220) / 440)
        else: a_ = -2.2 + 1.0 * e; R = 5.6 - 2.3 * e
        L.aim(cam, Vector((R * math.cos(a_), R * math.sin(a_), 0.32 * R)), Vector((0, 0, 0)))
    return P.at720(update, s)
