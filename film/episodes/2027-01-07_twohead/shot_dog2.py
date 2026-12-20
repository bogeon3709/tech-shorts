"""두 머리 정면 가까이: shot_dog 와 같은 장면·같은 움직임(220 강아지 눈 뜸, 하품, 고개 흔듦, 610~ 귀 깨묾)을
두 머리 바로 앞에서 올려다보는 카메라로. 카메라가 두 얼굴 사이를 천천히 좌우로 훑음. 0~719."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import shot_dog
from parts import sm
from film import lib3d as L
from mathutils import Vector
import bpy

ANCHORS = []


def build(s):
    upd = shot_dog.build(s)
    cam = bpy.context.scene.camera
    cam.data.dof.aperture_fstop = 1.8

    def update(f):
        upd(f)
        g = f * 719.0 / max(1, s["frames"] - 1)
        t = g / 719
        a = math.radians(-15 + 45 * sm(t))
        r = 0.95 - 0.2 * sm(t)
        cp = Vector((0.1 + math.sin(a) * r, 0.45 + math.cos(a) * r, 0.62 + 0.04 * math.sin(g * 0.01)))
        tg = Vector((0.1, 0.5, 0.8))
        L.aim(cam, cp, tg)
        cam.data.dof.focus_distance = (cp - tg).length
    return update
