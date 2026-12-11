"""와이파이 편 공통: 단순한 사람 모형(마네킹, 실존 인물 아님)과 24개 부위, 공유기, 방.
사람은 관절 빈 물체(empty) 계층으로 만들어 팔·다리를 돌려 자세를 바꿀 수 있음. 1 단위 = 1 m."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import bpy
from mathutils import Vector
from film import lib3d as L

# DensePose 처럼 부위마다 다른 색 (24 부위를 12쌍 색으로)
PART_COLORS = [(0.95, 0.35, 0.35), (0.98, 0.6, 0.25), (0.98, 0.85, 0.3), (0.55, 0.9, 0.35), (0.3, 0.85, 0.6), (0.3, 0.8, 0.95),
               (0.35, 0.55, 1.0), (0.6, 0.4, 1.0), (0.9, 0.4, 0.9), (1.0, 0.45, 0.65), (0.75, 0.75, 0.75), (0.95, 0.95, 0.6)]


def ell(r, scale, loc, mat, parent, name, seg=32):
    return L.sphere(r, loc=loc, scale=scale, mat=mat, parent=parent, name=name, seg=seg)


def person(name, loc=(0, 0, 0), mats=None, base=None, h=1.75):
    """마네킹. mats 가 있으면 부위마다 다른 재질(24개를 돌려 씀), 없으면 base 하나.
    반환 dict: root, joints{이름: empty}, parts[(물체, 부위번호)]"""
    k = h / 1.75
    root = L.empty(name, loc=loc)
    J = {}
    parts = []

    def M(i):
        return mats[i % len(mats)] if mats else base

    def part(r, sc, lc, par, i, nm):
        ob = ell(r * k, sc, tuple(v * k for v in lc), M(i), par, f"{name}_{nm}")
        parts.append((ob, i))
        return ob

    hips = L.empty(name + "_hips", loc=(0, 0, 0.98 * k), parent=root); J["hips"] = hips
    part(0.17, (1.0, 0.7, 0.75), (0, 0, 0.02), hips, 0, "pelvis")
    chest = L.empty(name + "_chest", loc=(0, 0, 0.22 * k), parent=hips); J["chest"] = chest
    part(0.2, (1.0, 0.62, 1.25), (0, 0, 0.12), chest, 1, "torso")
    part(0.17, (1.05, 0.65, 0.8), (0, 0, 0.3), chest, 2, "upperchest")
    neck = L.empty(name + "_neck", loc=(0, 0, 0.43 * k), parent=chest); J["neck"] = neck
    part(0.05, (1, 1, 1.4), (0, 0, 0.04), neck, 3, "neck")
    part(0.11, (0.9, 1.0, 1.15), (0, 0.01, 0.17), neck, 4, "head")
    for s, side in ((1, "R"), (-1, "L")):
        sh = L.empty(f"{name}_sh{side}", loc=(s * 0.2 * k, 0, 0.36 * k), parent=chest); J["sh" + side] = sh
        part(0.055, (1, 1, 2.6), (0, 0, -0.14), sh, 5 + (0 if s > 0 else 12), f"uarm{side}")
        part(0.06, (1, 1, 1), (0, 0, 0), sh, 5 + (0 if s > 0 else 12), f"shj{side}")
        el = L.empty(f"{name}_el{side}", loc=(0, 0, -0.29 * k), parent=sh); J["el" + side] = el
        part(0.05, (1, 1, 1), (0, 0, 0), el, 6 + (0 if s > 0 else 12), f"elj{side}")
        part(0.045, (1, 1, 2.6), (0, 0, -0.12), el, 6 + (0 if s > 0 else 12), f"farm{side}")
        part(0.045, (0.7, 1.0, 1.3), (0, 0, -0.28), el, 7 + (0 if s > 0 else 12), f"hand{side}")
        hp = L.empty(f"{name}_hp{side}", loc=(s * 0.1 * k, 0, -0.04 * k), parent=hips); J["hp" + side] = hp
        part(0.08, (1, 1, 2.7), (0, 0, -0.2), hp, 8 + (0 if s > 0 else 12), f"thigh{side}")
        part(0.085, (1, 1, 1), (0, 0, 0), hp, 8 + (0 if s > 0 else 12), f"hpj{side}")
        kn = L.empty(f"{name}_kn{side}", loc=(0, 0, -0.44 * k), parent=hp); J["kn" + side] = kn
        part(0.065, (1, 1, 1), (0, 0, 0), kn, 9 + (0 if s > 0 else 12), f"knj{side}")
        part(0.06, (1, 1, 3.2), (0, 0, -0.2), kn, 9 + (0 if s > 0 else 12), f"shin{side}")
        part(0.05, (0.9, 2.1, 0.7), (0, 0.06, -0.43), kn, 10 + (0 if s > 0 else 12), f"foot{side}")
    return {"root": root, "J": J, "parts": parts, "k": k}


def pose(P, t, kind="wave"):
    """시간 t(초)에 따른 자세. wave = 손 흔들기, walk = 제자리 걷기, raise = 두 팔 들기, idle = 숨쉬기."""
    J = P["J"]
    s = math.sin
    for nm in J:
        J[nm].rotation_euler = (0, 0, 0)
    J["shR"].rotation_euler = (0, 0, 0)
    br = 0.02 * s(t * 2.0)
    J["chest"].rotation_euler = (br, 0, 0)
    if kind == "wave":
        J["shR"].rotation_euler = (0, math.radians(-150), 0)
        J["elR"].rotation_euler = (0, math.radians(-25 + 30 * s(t * 7)), 0)
        J["shL"].rotation_euler = (0, math.radians(8), 0)
    elif kind == "walk":
        a = s(t * 4.0)
        J["hpR"].rotation_euler = (math.radians(28 * a), 0, 0)
        J["hpL"].rotation_euler = (math.radians(-28 * a), 0, 0)
        J["knR"].rotation_euler = (math.radians(-30 * max(0, -a)), 0, 0)
        J["knL"].rotation_euler = (math.radians(-30 * max(0, a)), 0, 0)
        J["shR"].rotation_euler = (math.radians(-22 * a), 0, math.radians(0))
        J["shL"].rotation_euler = (math.radians(22 * a), 0, 0)
        J["elR"].rotation_euler = (math.radians(-15), 0, 0)
        J["elL"].rotation_euler = (math.radians(-15), 0, 0)
    elif kind == "raise":
        u = 0.5 + 0.5 * s(t * 2.2)
        J["shR"].rotation_euler = (0, math.radians(-60 - 100 * u), 0)
        J["shL"].rotation_euler = (0, math.radians(60 + 100 * u), 0)
    elif kind == "squat":
        u = 0.5 + 0.5 * s(t * 2.4)
        J["hpR"].rotation_euler = (math.radians(70 * u), 0, 0)
        J["hpL"].rotation_euler = (math.radians(70 * u), 0, 0)
        J["knR"].rotation_euler = (math.radians(-110 * u), 0, 0)
        J["knL"].rotation_euler = (math.radians(-110 * u), 0, 0)
        J["hips"].location.z = (0.98 - 0.32 * u) * P["k"]
        J["shR"].rotation_euler = (math.radians(80 * u), 0, 0)
        J["shL"].rotation_euler = (math.radians(80 * u), 0, 0)
    else:
        J["shR"].rotation_euler = (0, math.radians(-8), 0)
        J["shL"].rotation_euler = (0, math.radians(8), 0)
    if kind != "squat":
        J["hips"].location.z = 0.98 * P["k"]


def part_mats(prefix="dp", emit=0.6):
    mats = []
    for i in range(24):
        c = PART_COLORS[i % 12]
        if i >= 12:
            c = tuple(min(1.0, v * 0.82 + 0.12) for v in c)
        mats.append(L.principled(f"{prefix}{i}", c, rough=0.35, coat=0.5, coat_rough=0.1, emit=c, estr=emit))
    return mats


def router(name="router", loc=(0, 0, 0), mat_body=None, mat_ant=None, led=None):
    """일반 공유기 (특정 제품 아님): 납작한 몸통 + 뒤쪽 안테나 3개 + 앞 LED 줄. 반환 (root, 안테나 끝 위치 empty 3개)"""
    r = L.empty(name, loc=loc)
    L.rrect(0.26, 0.17, 0.03, 0.04, loc=(0, 0, 0.02), mat=mat_body, parent=r, name=name + "_body", edge=0.006)
    tips = []
    for i, x in enumerate((-0.09, 0.0, 0.09)):
        a = L.empty(f"{name}_ant{i}", loc=(x, 0.075, 0.04), parent=r)
        a.rotation_euler = (math.radians(-8), math.radians((i - 1) * 12), 0)
        L.rrect(0.018, 0.008, 0.004, 0.17, loc=(0, 0, 0.085), mat=mat_ant, parent=a, name=f"{name}_a{i}", edge=0.003)
        tips.append(L.empty(f"{name}_tip{i}", loc=(0, 0, 0.17), parent=a))
    if led is not None:
        for i in range(4):
            L.box(0.012, 0.003, 0.004, loc=(-0.06 + i * 0.04, -0.086, 0.03), mat=led, parent=r, name=f"{name}_led{i}")
    return r, tips


def wave_mat(name, color=(0.35, 0.85, 1.0)):
    """전파 껍질: 가장자리만 빛나는 투명 구 (Fresnel). 'fade' 값으로 사라지게."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs[0].default_value = (*color, 1)
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.12
    pw = nt.nodes.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 2.5
    nt.links.new(lw.outputs["Facing"], pw.inputs[0])
    fade = nt.nodes.new("ShaderNodeValue"); fade.name = "fade"; fade.outputs[0].default_value = 1.0
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
    nt.links.new(pw.outputs[0], mul.inputs[0]); nt.links.new(fade.outputs[0], mul.inputs[1])
    g = nt.nodes.new("ShaderNodeMath"); g.operation = "MULTIPLY"; g.inputs[1].default_value = 4.0
    nt.links.new(mul.outputs[0], g.inputs[0])
    nt.links.new(g.outputs[0], em.inputs[1])
    add = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(tr.outputs[0], add.inputs[0]); nt.links.new(em.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], o.inputs["Surface"])
    return m


# ---------------------------------------------------------------- 게임 캐릭터 느낌의 사람 (12/12 사용자 선택)
# three.js 예제의 Mixamo 캐릭터 'Michelle'(춤 동작 포함)을 렌더할 때 내려받아 씀. 저장소에는 넣지 않음 (재배포 안 함, 영상에만 사용).
import os
import subprocess

CACHE = Path(os.environ.get("FILM_ASSET_CACHE", str(Path.home() / ".cache" / "film_assets")))


def ensure_three_models():
    d = CACHE / "threejs"
    f = d / "examples" / "models" / "gltf" / "Michelle.glb"
    if f.exists():
        return f.parent
    CACHE.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "clone", "-q", "--depth", "1", "--filter=blob:none", "--sparse", "https://github.com/mrdoob/three.js", str(d)], check=True, timeout=900)
    subprocess.run(["git", "-C", str(d), "sparse-checkout", "set", "--no-cone", "/examples/models/gltf/Michelle.glb"], check=True, timeout=900)
    return f.parent


# 뼈 이름 → 24 부위 번호 (DensePose 처럼 색칠할 때)
_BONE_PART = [
    ("Head", 4), ("Neck", 3), ("Spine2", 2), ("Spine1", 1), ("Spine", 1), ("Hips", 0),
    ("RightShoulder", 2), ("LeftShoulder", 14), ("RightArm", 5), ("LeftArm", 17), ("RightForeArm", 6), ("LeftForeArm", 18),
    ("RightHand", 7), ("LeftHand", 19), ("RightUpLeg", 8), ("LeftUpLeg", 20), ("RightLeg", 9), ("LeftLeg", 21),
    ("RightFoot", 10), ("LeftFoot", 22), ("RightToe", 11), ("LeftToe", 23),
]


def _part_of(bone):
    b = bone.replace("mixamorig:", "")
    for key, i in _BONE_PART:
        if b.startswith(key):
            return i
    return 1


def michelle(name, loc=(0, 0, 0), rot_z=0.0, colored=False, emit=0.5, height=1.7, offset=0):
    """Mixamo 'Michelle' 캐릭터를 불러옴. colored=True 면 뼈 무게로 24 부위 색칠 (와이파이가 본 몸).
    반환 dict(arm, mesh, action). 높이는 height(m) 에 맞춤."""
    folder = ensure_three_models()
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(folder / "Michelle.glb"))
    new = [o for o in bpy.data.objects if o not in before]
    arm = next(o for o in new if o.type == "ARMATURE")
    mesh = next(o for o in new if o.type == "MESH" and o.name.startswith("Ch"))
    for o in new:
        if o.type == "MESH" and o is not mesh:
            bpy.data.objects.remove(o, do_unlink=True)
    arm.name = name
    mesh.name = name + "_mesh"
    # 크기·위치: 실제 화면 속 키를 재서 height 에 맞춤
    root = L.empty(name + "_root", loc=(0, 0, 0))
    arm.parent = root
    bpy.context.view_layer.update()
    zs = [(mesh.matrix_world @ Vector(c)).z for c in mesh.bound_box]
    hh = max(zs) - min(zs)
    k = height / max(1e-4, hh)
    root.scale = (k, k, k)
    bpy.context.view_layer.update()
    zs = [(mesh.matrix_world @ Vector(c)).z for c in mesh.bound_box]
    root.location = (loc[0], loc[1], loc[2] - min(zs))
    root.rotation_euler = (0, 0, rot_z)
    act = next((a for a in bpy.data.actions if a.name.startswith("SambaDance")), None)
    if arm.animation_data is None:
        arm.animation_data_create()
    if act and not act.get("no_root"):
        # 춤 동작이 앞뒤·옆으로 미끄러지지 않게 골반 이동 곡선을 뺌 (제자리 춤)
        bags = []
        if hasattr(act, "fcurves"):
            bags = [act.fcurves]
        else:  # 블렌더 5: 층·조각·채널 묶음 안에 곡선이 있음
            for ly in act.layers:
                for stp in ly.strips:
                    for cb in getattr(stp, "channelbags", []):
                        bags.append(cb.fcurves)
        for fcs in bags:
            for fc in list(fcs):
                if "Hips" in fc.data_path and fc.data_path.endswith("location") and fc.array_index in (0, 2):
                    fcs.remove(fc)
        act["no_root"] = 1
    if act:
        # 캐릭터마다 동작 시작점을 다르게 (NLA 조각을 offset 프레임만큼 당겨 놓고 여러 번 반복)
        arm.animation_data.action = None
        tr = arm.animation_data.nla_tracks.new()
        st = tr.strips.new("dance", int(act.frame_range[0]) - int(offset), act)
        st.repeat = 12
    for m in mesh.data.materials:
        if m and m.use_nodes:
            b = m.node_tree.nodes.get("Principled BSDF")
            if b:
                b.inputs["Roughness"].default_value = 0.55
    if colored:
        me = mesh.data
        names = {g.index: g.name for g in mesh.vertex_groups}
        attr = me.color_attributes.new("part", "FLOAT_COLOR", "POINT")
        for v in me.vertices:
            best, w = None, -1
            for g in v.groups:
                if g.weight > w:
                    best, w = g.group, g.weight
            i = _part_of(names.get(best, "Spine")) if best is not None else 1
            c = PART_COLORS[i % 12]
            if i >= 12:
                c = tuple(min(1.0, x * 0.82 + 0.12) for x in c)
            attr.data[v.index].color = (*c, 1.0)
        m = bpy.data.materials.new(name + "_dp")
        m.use_nodes = True
        nt = m.node_tree
        b = nt.nodes["Principled BSDF"]
        at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "part"
        nt.links.new(at.outputs["Color"], b.inputs["Base Color"])
        nt.links.new(at.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emit * 0.5
        b.inputs["Roughness"].default_value = 0.35
        b.inputs["Coat Weight"].default_value = 0.4
        me.materials.clear()
        me.materials.append(m)
    return {"root": root, "arm": arm, "mesh": mesh, "action": act}


def set_time(t):
    """장면의 모든 캐릭터 동작을 시간 t(초)로 (30fps). 캐릭터마다 offset 은 NLA 로 이미 다름."""
    fr_ = 1.0 + t * 30.0
    bpy.context.scene.frame_set(int(fr_), subframe=fr_ - int(fr_))


def anim_frame(P, t, offset=0.0):
    set_time(t + offset)
