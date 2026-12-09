"""진행자 '테키' 3D 그림 만들기 (블렌더). 자세 4개 x 입 모양 3개 = 12장, 배경 투명 PNG.

python tools/make_bot.py  → remotion/public/bot/{pose}_{0|1|2}.png
"""
import math
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import bpy  # noqa: E402

from pipeline.b3d.scenes import (COL, camera, cyl, emission, empty, look, material, rbox, reset,  # noqa: E402
                                 sphere)

OUT = Path(__file__).resolve().parents[1] / "remotion" / "public" / "bot"
POSES = {  # (왼팔 어깨, 왼팔 팔꿈치, 오른팔 어깨, 오른팔 팔꿈치) 도
    "point": (12, 10, -140, -10),
    "open": (70, 25, -70, -25),
    "think": (12, 10, -35, -125),
    "wow": (150, 20, -150, -20),
}


def build(pose, mouth):
    reset()
    os.environ.setdefault("B3D_HDRI", "studio_small_09")
    body_m = material("body", (0.92, 0.93, 0.95), rough=0.25, coat=0.8)
    dark = material("screen", (0.01, 0.015, 0.03), rough=0.05, coat=1.0)
    glow = emission("glow", (0.2, 0.95, 0.8), 2.5)
    acc = emission("acc", COL["orange"], 3)
    joint = material("joint", (0.2, 0.21, 0.24), metal=0.6, rough=0.35)
    root = empty("bot")
    # 머리 (모니터)
    head = empty("head", loc=(0, 0, 1.55), parent=root)
    rbox(1.5, 0.8, 1.05, 0.22, mat=body_m, parent=head, seg_n=10)
    rbox(1.22, 0.1, 0.8, 0.16, loc=(0, -0.37, 0), mat=dark, parent=head, seg_n=8)
    eh = 0.3 if pose == "wow" else 0.22
    for x in (-0.27, 0.27):
        e = rbox(0.13, 0.04, eh, 0.06, loc=(x, -0.43, 0.08), mat=glow, parent=head)
    mw, mh = [(0.26, 0.04), (0.24, 0.1), (0.22, 0.18)][mouth]
    rbox(mw, 0.04, mh, min(mw, mh) * 0.48, loc=(0, -0.43, -0.2), mat=glow, parent=head)
    for x in (-0.48, 0.48):  # 볼 빛
        sphere(0.06, loc=(x, -0.42, -0.12), mat=emission("cheek", (1, 0.45, 0.45), 1.2), parent=head, scale=(1, 0.3, 0.7), seg_n=16)
    cyl(0.03, 0.35, loc=(0, 0, 0.68), mat=joint, parent=head, verts=16)
    sphere(0.09, loc=(0, 0, 0.88), mat=acc, parent=head, seg_n=24)
    # 목·몸
    cyl(0.14, 0.2, loc=(0, 0, 0.95), mat=joint, parent=root)
    rbox(1.0, 0.7, 0.95, 0.3, loc=(0, 0, 0.42), mat=body_m, parent=root, seg_n=10)
    rbox(0.42, 0.06, 0.26, 0.06, loc=(0, -0.34, 0.45), mat=dark, parent=root)
    sphere(0.045, loc=(-0.09, -0.38, 0.45), mat=acc, parent=root, seg_n=16)
    sphere(0.045, loc=(0.09, -0.38, 0.45), mat=glow, parent=root, seg_n=16)
    # 다리
    for x in (-0.25, 0.25):
        cyl(0.1, 0.3, loc=(x, 0, -0.15), mat=joint, parent=root, verts=24)
        rbox(0.3, 0.42, 0.14, 0.07, loc=(x, -0.06, -0.33), mat=body_m, parent=root)
    # 팔
    ls, le, rs, re_ = POSES[pose]
    for side, sh, el in ((-1, ls, le), (1, rs, re_)):
        s = empty(f"sh{side}", loc=(side * 0.56, 0, 0.72), parent=root)
        s.rotation_euler = (0, math.radians(sh), 0)
        sphere(0.12, mat=joint, parent=s, seg_n=24)
        cyl(0.09, 0.42, loc=(0, 0, -0.24), mat=body_m, parent=s, verts=24, bevel=0.03)
        e = empty(f"el{side}", loc=(0, 0, -0.46), parent=s)
        e.rotation_euler = (0, math.radians(el), 0)
        sphere(0.09, mat=joint, parent=e, seg_n=20)
        cyl(0.085, 0.36, loc=(0, 0, -0.2), mat=body_m, parent=e, verts=24, bevel=0.03)
        sphere(0.13, loc=(0, 0, -0.44), mat=body_m, parent=e, seg_n=24)
    root.rotation_euler = (0, 0, math.radians(-12))
    cam = camera(lens=60)
    cam.data.shift_y = 0
    look(cam, (0, -7.6, 1.6), (0, 0, 0.75))
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = 600, 720
    sc.render.film_transparent = True
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 64
    sc.cycles.use_denoising = True
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    from pipeline.b3d.scenes import area_light
    area_light((3, -4, 5), 500, (1, 0.97, 0.94), 3)
    area_light((-4, 1, 2), 300, COL["teal"], 3)
    area_light((4, 2, 2), 300, COL["purple"], 3)
    OUT.mkdir(parents=True, exist_ok=True)
    sc.render.filepath = str(OUT / f"{pose}_{mouth}.png")
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    only = sys.argv[1:] or list(POSES)
    for p in only:
        for m in (0, 1, 2):
            build(p, m)
            print("만듦", p, m)
