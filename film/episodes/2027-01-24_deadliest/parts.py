"""'인간이 만든 가장 위험한 물질' 롱폼 공통 부품: 자기 실험 편 parts(관절 사람·살결·홀로그램)와 땅 편(불꽃·트럭)을 불러 씀. 단위 m."""
import math, random, sys, importlib.util
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
_spec = importlib.util.spec_from_file_location("se_parts", HERE.parent / "2027-01-20_selftest" / "parts.py")
E_ = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(E_)
from film import lib3d as L
import bpy
import numpy as np
from mathutils import Vector
for _k in dir(E_):
    if not _k.startswith("__") and _k not in ("HERE", "Path"): globals().setdefault(_k, getattr(E_, _k))
D_ = E_.S_.D


def concrete(name="conc", col=(0.36, 0.35, 0.33), scale=1.2, bump=0.5):
    """얼룩진 콘크리트."""
    nt = NT(name); tc = nt.n("ShaderNodeTexCoord").outputs["Object"]; a = noise(nt, tc, scale, 8.0); b = noise(nt, tc, scale * 14, 6.0); pb = nt.n("ShaderNodeBsdfPrincipled", "pb", Roughness=0.85)
    nt.l(mixc(nt, nt.mr(a, 0.35, 0.68), col, tuple(c * 0.55 for c in col)), pb.inputs["Base Color"]); bp = nt.n("ShaderNodeBump", Strength=bump, Distance=0.02); nt.l(nt.math("ADD", a, nt.math("MULTIPLY", b, 0.5)), bp.inputs["Height"]); nt.l(bp.outputs[0], pb.inputs["Normal"]); nt.l(pb.outputs[0], nt.out.inputs[0]); return nt


def hot(name="hot", crust=(0.02, 0.016, 0.014), glow=(1.0, 0.24, 0.03), scale=1.6, strength=9.0):
    """검은 껍질 사이로 빛나는 용암. 'st' 세기 0~1, 'mp' 흐름."""
    nt = NT(name); tc = nt.n("ShaderNodeTexCoord").outputs["Object"]; mp = nt.n("ShaderNodeMapping", "mp"); nt.l(tc, mp.inputs[0]); a = noise(nt, mp.outputs[0], scale, 7.0, 0.6); v = nt.n("ShaderNodeTexVoronoi", Scale=scale * 1.7); v.feature = "DISTANCE_TO_EDGE"; nt.l(mp.outputs[0], v.inputs["Vector"])
    k = nt.math("MULTIPLY", nt.mr(nt.math("ADD", v.outputs["Distance"], nt.math("MULTIPLY", a, 0.35)), 0.34, 0.16), nt.mr(a, 0.3, 0.6)); st = nt.n("ShaderNodeValue", "st"); st.outputs[0].default_value = 1.0
    pb = nt.n("ShaderNodeBsdfPrincipled", "pb", Roughness=0.6); pb.inputs["Base Color"].default_value = (*crust, 1); pb.inputs["Emission Color"].default_value = (*glow, 1); nt.l(nt.math("MULTIPLY", nt.math("MULTIPLY", k, strength), st.outputs[0]), pb.inputs["Emission Strength"]); bp = nt.n("ShaderNodeBump", Strength=0.7, Distance=0.05); nt.l(nt.math("SUBTRACT", a, k), bp.inputs["Height"]); nt.l(bp.outputs[0], pb.inputs["Normal"]); nt.l(pb.outputs[0], nt.out.inputs[0]); return nt


def flames(n, strength=3.0, tint=None):
    """불꽃 판 n개 [(obj, 난수)] 와 재질."""
    fm = D_.flame_mat("fl", strength); me = D_.flame_mesh(fm.m); rnd = random.Random(4); out = []
    if tint:
        rp = [q for q in fm.t.nodes if q.type == "VALTORGB"][0].color_ramp.elements
        for e, c in zip(sorted(rp, key=lambda e: e.position), tint): e.color = (*c, 1)
    for _ in range(n): o = inst(me, (0, 0, -999), 1, (0, 0, rnd.uniform(0, 3))); o.visible_shadow = False; o.visible_diffuse = False; out.append((o, rnd.random(), rnd.random(), rnd.random()))
    return out, fm


VIOLET = ((0.35, 0.05, 0.9), (1.0, 0.3, 0.35), (1.0, 0.85, 0.7))


def fume(name="fume", col=(0.6, 0.75, 0.1), density=0.2, scale=1.4, glow=0.35):
    """색 있는 안개 볼륨."""
    nt = cloud_volume(name, density=density, scale=scale, color=col, aniso=0.2); pv = [q for q in nt.t.nodes if q.type == "PRINCIPLED_VOLUME"][0]; pv.inputs["Color"].default_value = (*col, 1); pv.inputs["Emission Color"].default_value = (*col, 1); nt.l(nt.math("MULTIPLY", nt.t.nodes["dens"].outputs[0], glow), pv.inputs["Emission Strength"]); nt.m.cycles.volume_step_rate = 30.0
    for q in nt.t.nodes:
        if q.type == "MIX":
            try: q.inputs[6].default_value = (*col, 1)
            except Exception: pass
    return nt


def lab(M, dark=True):
    """어둑한 실험실 벽·벤치·선반 (병 여러 개)."""
    rnd = random.Random(6); L.box(9, 0.1, 5, loc=(0, 2.2, 1.0), mat=concrete("wl", (0.16, 0.2, 0.2), 0.7, 0.2).m); L.box(6, 1.7, 0.09, loc=(0, 0.4, -0.045), mat=L.add_bump(L.principled("bench", (0.05, 0.045, 0.04), rough=0.22, coat=0.5), "noise", 14, 0.1, 0.005)); cs = [L.principled(f"bt{k}", c, rough=0.08, coat=0.7) for k, c in enumerate(((0.35, 0.14, 0.03), (0.05, 0.16, 0.2), (0.3, 0.3, 0.28), (0.1, 0.18, 0.06)))]
    for z in (0.75, 1.35):
        L.box(5.4, 0.32, 0.05, loc=(0, 1.95, z), mat=L.principled(f"sh{z}", (0.15, 0.08, 0.04), rough=0.5))
        for k in range(26):
            x = -2.6 + k * 0.205 + rnd.uniform(-0.03, 0.03); h = rnd.uniform(0.14, 0.3); r = rnd.uniform(0.045, 0.08); L.lathe([(0, 0), (r, 0), (r, h * 0.7), (r * 0.4, h * 0.85), (r * 0.4, h), (0, h)], mat=rnd.choice(cs), loc=(x, 1.93, z + 0.025), steps=28)


def coatman(M, head="cap", goggles=True, name="chem"):
    """실험복 입은 사람 (표식 없음)."""
    wh = cloth("coat", (0.78, 0.8, 0.82)); g, J = figure(wh, M["skin"], head, L.principled("hair", (0.05, 0.03, 0.02), rough=0.6) if head == "hair" else wh, None, M["boot"], L.principled("glv", (0.86, 0.84, 0.74), rough=0.4, coat=0.2), name)
    L.lathe([(0.17, 0.05), (0.19, -0.2), (0.225, -0.5)], mat=wh, parent=g, steps=48, thickness=0.012).scale = (1, 0.72, 1)
    if goggles: q = L.torus(0.05, 0.012, loc=(0, -0.105, 0.205), rot=(math.pi / 2, 0, 0), mat=M["dark"], parent=J["neck"], seg=40); q.scale = (1.35, 0.8, 1); v = L.sphere(1, loc=(0, -0.095, 0.205), mat=L.principled("gog", (0.1, 0.2, 0.24), rough=0.05, metal=0.3, coat=1), parent=J["neck"], seg=32); v.scale = (0.062, 0.022, 0.036)
    return g, J
