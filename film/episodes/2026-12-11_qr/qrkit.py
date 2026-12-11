"""QR코드 편 공용: qr.json(25x25, 오류 정정 H) 을 3D 블록으로.
한 칸 = 1.0 (단위 cm 정도로 생각). 코드 가운데가 원점, +Y 가 코드의 위쪽(행 0)."""
import json
import math
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
Q = json.loads((HERE / "qr.json").read_text())
N = Q["size"]
GRID = [[c == "1" for c in row] for row in Q["rows"]]


def cell_xy(r, c):
    """행 r, 열 c → 칸 가운데 (x, y)."""
    return (c - (N - 1) / 2, (N - 1) / 2 - r)


def is_finder(r, c):
    for r0, c0 in ((0, 0), (0, N - 7), (N - 7, 0)):
        if r0 - 1 <= r <= r0 + 7 and c0 - 1 <= c <= c0 + 7:
            return True
    return False


def shared_block(name="mod", w=0.96, h=0.35, bevel=0.06):
    """칸 하나 크기의 둥근 모서리 블록 메시 (모든 칸이 같이 씀)."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * w, v.co.y * w, (v.co.z + 0.5) * h))
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=3, affect="EDGES", profile=0.5)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return me


def obj(name, me, loc, mat=None, parent=None):
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    if parent is not None:
        ob.parent = parent
    if mat is not None and not me.materials:
        me.materials.append(mat)
    return ob


def tiles_mesh(name, cells, size=1.0, th=0.3, z=-0.3):
    """여러 칸을 한 덩어리 판(종이)으로: cells = [(r, c), ...] (QR 밖 여백 칸도 됨)."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    for r, c in cells:
        x, y = cell_xy(r, c)
        ret = bmesh.ops.create_cube(bm, size=1.0)
        for v in ret["verts"]:
            v.co = Vector((x + v.co.x * size, y + v.co.y * size, z + (v.co.z + 0.5) * th))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bm.to_mesh(me)
    bm.free()
    return me


def materials():
    from film import lib3d as L
    ink = L.add_bump(L.principled("ink", (0.012, 0.013, 0.016), rough=0.38, coat=0.3, coat_rough=0.25), "noise", 8, 0.08, 0.01)
    paper = L.add_bump(L.principled("paper", (0.86, 0.86, 0.84), rough=0.75, sss=0.05), "noise", 30, 0.12, 0.01)
    mint = L.principled("mintmod", (0.15, 0.95, 0.75), rough=0.3, emit=(0.2, 1.0, 0.75), estr=0.0)
    return {"ink": ink, "paper": paper, "mint": mint}


def sm(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def lerp(a, b, t):
    return a + (b - a) * t
