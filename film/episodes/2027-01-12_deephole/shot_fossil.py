"""플랑크톤 화석 (3장): 현미경으로 본 듯한 아주 작은 공 모양·종 모양 유리질 껍데기(방산충)들이 떠다님. 파란·호박색 빛.
카메라: 가운데 껍데기 주위를 돌며 다가감. 0~719."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
import bmesh
ANCHORS = []


def lattice(mat, sub=3, th=0.055, sq=(1, 1, 1), spikes=20, sp=0.7, rnd=None):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1); dual = bpy.data.meshes.new("rad")
    bm.faces.ensure_lookup_table(); bm.verts.ensure_lookup_table(); V = [f.calc_center_median().normalized() for f in bm.faces]; E = [(e.link_faces[0].index, e.link_faces[1].index) for e in bm.edges]
    pts = [Vector((v.x * sq[0], v.y * sq[1], v.z * sq[2])) for v in V]; g = L.empty("r"); P.struts([(pts[a], pts[b]) for a, b in E], th * 0.5, mat, "lat", g, 2)
    for k in range(spikes):
        z = 1 - 2 * (k + 0.5) / spikes; a = k * 2.39996; r = math.sqrt(1 - z * z); d = Vector((r * math.cos(a), r * math.sin(a), z)); b = Vector((d.x * sq[0], d.y * sq[1], d.z * sq[2])); o = L.lathe([(0.055, 0), (0.035, sp * 0.4), (0.0, sp)], mat=mat, parent=g, steps=10); o.location = b * 0.98; o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    bm.free(); return g


def build(s):
    P.reset(s); P.look(exposure=0.35, bloom=0.6); rnd = random.Random(3); bpy.context.scene.cycles.transmission_bounces = 6
    w = P.NT("wd", "world"); tc = w.n("ShaderNodeTexCoord"); sp = w.n("ShaderNodeSeparateXYZ"); w.l(tc.outputs["Generated"], sp.inputs[0]); bg = w.n("ShaderNodeBackground"); w.l(P.mixc(w, w.mr(sp.outputs["Z"], -0.6, 0.8), (0.02, 0.09, 0.16), (0.06, 0.32, 0.46)), bg.inputs[0]); w.l(bg.outputs[0], w.out.inputs[0])
    m = L.principled("sil", (0.86, 0.93, 0.95), rough=0.12, sss=0.35, coat=0.5); m2 = L.principled("amb", (0.95, 0.68, 0.34), rough=0.18, sss=0.3, coat=0.4)
    A = lattice(m, 3, 0.06, spikes=26, sp=0.75); core = lattice(m2, 2, 0.06, spikes=0); core.scale = (0.5,) * 3; core.parent = A; B = []
    for k in range(9):
        q = lattice((m, m2)[k % 2], 2, 0.075, ((1, 1, 1.55), (1, 1, 1), (1.2, 1.2, 0.6))[k % 3], 12, 0.5); a = 0.75 + k * 0.4; r = rnd.uniform(3.4, 7.5); q.location = (r * math.cos(a), r * math.sin(a), rnd.uniform(-2, 2)); q.scale = (rnd.uniform(0.45, 0.95),) * 3; B.append((q, rnd.uniform(-1, 1), Vector(q.location)))
    mote = P.spray(500, L.principled("mt", (0.9, 0.85, 0.7), rough=0.5, emit=(0.8, 0.9, 1), estr=0.4), rnd, 0.008, 0.035)
    L.area("a1", (4, -5, 6), (0, 0, 0), 900, 4, (1, 0.94, 0.85)); L.area("a2", (-6, 4, -1), (0, 0, 0), 700, 3, (0.35, 0.75, 1)); L.area("a3", (3, 6, 3), (0, 0, 0), 600, 2, (1, 0.6, 0.3))
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=42, fstop=1.4, focus=5); P.portrait_lens(cam, s, 0.7)

    def update(f):
        t = f / 719.0; A.rotation_euler = (0.2, 0.1, f * 0.006)
        for q, v, p in B: q.rotation_euler = (v * f * 0.006, 0.3, f * 0.005 * v); q.location = p + Vector((0, 0, 0.5 * math.sin(f * 0.008 + v * 5)))
        for i, (o, a, b, c, d) in enumerate(mote): o.location = ((a - 0.5) * 14 + 0.3 * math.sin(f * 0.01 + i), (b - 0.5) * 14, ((c + f * 0.0004) % 1 - 0.5) * 9)
        a = -1.2 + 0.9 * t; r = 6.4 - 2.6 * sm(t); cp = Vector((r * math.cos(a), r * math.sin(a), 1.5 - 0.7 * t)); L.aim(cam, cp, Vector((0, 0, 0))); cam.data.dof.focus_distance = r - 0.8
    return P.at720(update, s)
