"""지구 단면 (3장 끝·마무리): 우주에 뜬 지구가 4분의 1 잘려 맨틀·외핵·내핵이 드러남. 표면엔 바늘 자국 하나뿐.
카메라: 표면 가까이 → 물러나며 빛나는 핵까지 드러남. 0~719. 지구 반지름 6.371."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts as P
from parts import sm, L, Vector, np, bpy
ANCHORS = []
RR = 6.371


def cutdisc(rot):
    nt = P.NT("cutm"); tc = nt.n("ShaderNodeTexCoord").outputs["Object"]; ln = nt.n("ShaderNodeVectorMath", _operation="LENGTH"); nt.l(tc, ln.inputs[0]); n1 = P.noise(nt, tc, 0.9, 8.0, 0.6); n2 = P.noise(nt, tc, 3.5, 7.0, 0.6); q = nt.math("ADD", ln.outputs["Value"], nt.math("MULTIPLY", nt.math("SUBTRACT", n1, 0.5), 0.16)); r = nt.n("ShaderNodeValToRGB"); nt.l(nt.math("DIVIDE", q, RR), r.inputs[0]); e = r.color_ramp.elements
    cs = [(0.0, (1.0, 0.86, 0.5)), (0.185, (1.0, 0.72, 0.28)), (0.2, (1.0, 0.42, 0.06)), (0.535, (0.95, 0.24, 0.02)), (0.555, (0.62, 0.09, 0.015)), (0.86, (0.34, 0.05, 0.015)), (0.975, (0.16, 0.05, 0.03)), (0.99, (0.22, 0.17, 0.13))]
    e[0].color = (*cs[0][1], 1); e[1].position = cs[1][0]; e[1].color = (*cs[1][1], 1); [setattr(e.new(p), "color", (*c, 1)) for p, c in cs[2:]]
    s2 = nt.n("ShaderNodeValToRGB"); nt.l(nt.math("DIVIDE", q, RR), s2.inputs[0]); g = s2.color_ramp.elements; g[0].color = (1, 1, 1, 1); g[1].position = 1.0; g[1].color = (0.02,) * 3 + (1,); x = g.new(0.19); x.color = (0.8,) * 3 + (1,); x = g.new(0.54); x.color = (0.34,) * 3 + (1,); x = g.new(0.56); x.color = (0.15,) * 3 + (1,)
    st = nt.math("MULTIPLY", nt.math("MULTIPLY", s2.outputs[0], nt.mr(n2, 0.3, 0.7, 0.55, 1.35)), 4.2); pb = nt.n("ShaderNodeBsdfPrincipled", Roughness=0.8); nt.l(r.outputs[0], pb.inputs["Base Color"]); nt.l(r.outputs[0], pb.inputs["Emission Color"]); nt.l(st, pb.inputs["Emission Strength"]); nt.l(pb.outputs[0], nt.out.inputs[0]); bpy.ops.mesh.primitive_circle_add(vertices=256, radius=RR * 0.9985, fill_type="NGON", rotation=rot); o = bpy.context.object; o.data.materials.append(nt.m); return o


def build(s):
    P.reset(s); P.look(exposure=0.35, bloom=0.7); P.space_world(star_strength=0.8); d = Vector((0.55, 0.75, -0.35)).normalized(); P.sun(direction=d, energy=4.5); P.point("fill", (4, -26, 9), 16000, (0.8, 0.88, 1), 4)
    g, e_ = P.earth(RR, sun_dir=tuple(d), rot=(0.12, 0.0, 1.0), lights=0.6)
    import bmesh
    bpy.context.view_layer.update()
    for o in g.children:   # 8분의 1 조각만 겉껍질을 도려냄 (속은 비어 있고 단면 원판이 보임)
        bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world)
        for no in ((1, 0, 0), (0, 1, 0), (0, 0, 1)): bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=no)
        kill = [q for q in bm.faces if q.calc_center_median().x > 0 and q.calc_center_median().y < 0 and q.calc_center_median().z > 0]; bmesh.ops.delete(bm, geom=kill, context="FACES"); bm.transform(o.matrix_world.inverted()); bm.to_mesh(o.data); bm.free()
    cutdisc((math.pi / 2, 0, 0)); cutdisc((0, math.pi / 2, 0)); cutdisc((0, 0, 0))
    L.sphere(1.22, mat=P.NT("ic").m, seg=64); ic = bpy.data.materials["ic"].node_tree; nt = ic; em = nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (1, 0.8, 0.42, 1); em.inputs[1].default_value = 3.2; nt.links.new(em.outputs[0], [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"][0].inputs[0])
    # 바늘 자국: 단면 가장자리의 아주 짧은 흰 선 (실제 비율보다 굵게 표시)
    a = math.radians(52); u = Vector((math.cos(a), 0, math.sin(a))); mk = L.glow("mk", (0.5, 0.95, 1.0), 22); P.struts([(u * (RR - 0.02) + Vector((0, -0.02, 0)), u * (RR + 0.5) + Vector((0, -0.02, 0)))], 0.018, mk, "pin"); L.sphere(0.06, loc=u * (RR + 0.52) + Vector((0, -0.02, 0)), mat=mk, seg=16)
    cam = L.camera((0, 0, 0), (0, 0, 0), lens=38); cam.data.clip_end = 900; P.portrait_lens(cam, s, 0.6)

    def update(f):
        t = f / 719.0; k = sm(t / 0.75); b = -0.95 + 0.28 * t; far = Vector((math.cos(b) * 21, math.sin(b) * 21, 9.5)); near = u * (RR + 1.6) + Vector((0.9, -3.4, 0.5)); L.aim(cam, near.lerp(far, k), (u * (RR - 0.3)).lerp(Vector((0.6, -0.4, 0.7)), k))
    return P.at720(update, s)
