"""3D 장면 계산·렌더 (블렌더 bpy 모듈).

  python -m pipeline.b3d.run anchors PROPS            # 라벨 위치(화면 좌표)를 props 에 넣음 (렌더 없음, 빠름)
  python -m pipeline.b3d.run plan PROPS N             # 렌더를 N 조각으로 나눈 목록 출력 (JSON)
  python -m pipeline.b3d.run render PROPS OUT --chunk i/N
  python -m pipeline.b3d.run preview PROPS OUT        # 장면마다 3장씩 작게 (확인용)

프레임 파일: OUT/s{장면번호}/{프레임:04d}.jpg  (장면 시작 = 0)
환경 변수: B3D_RES(해상도 %, 기본 67), B3D_SAMPLES(기본 20)
"""
import json
import math
import os
import sys
import time
from pathlib import Path

FPS = 30


def scenes3d(props):
    out = []
    for i, s in enumerate(props["scenes"]):
        if str(s["type"]).startswith("x_"):
            n = max(1, int(round((s["end"] - s["start"]) * FPS)) + 2)
            out.append((i, s, n))
    return out


def _build(s, n):
    from .scenes import SCENES
    return SCENES[s["type"]](s.get("v") or {}, n, s.get("marks") or [])


def _setup_render(res=None, samples=None):
    import bpy
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = int(samples or os.environ.get("B3D_SAMPLES", 20))
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.03
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    sc.cycles.max_bounces = 6
    sc.cycles.transmission_bounces = 6
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 3
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.render.use_persistent_data = True
    sc.render.resolution_percentage = int(res or os.environ.get("B3D_RES", 67))
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 93
    sc.render.film_transparent = False
    return sc


def anchors(props_path):
    import bpy
    from bpy_extras.object_utils import world_to_camera_view
    props = json.loads(Path(props_path).read_text())
    for i, s, n in scenes3d(props):
        try:
            update, names = _build(s, n)
        except Exception as e:  # 한 장면이 고장 나도 영상 전체가 멈추지 않게: 칩 확대 장면으로 바꿈
            obj = (s.get("v") or {}).get("object") or next((x.get("v", {}).get("object") for x in props["scenes"] if x.get("v", {}).get("object")), "phone")
            print(f"[b3d] 장면 {i} {s['type']} 만들기 실패({e}) → 주인공 물체({obj}) 장면으로 대신")
            s["type"], s["v"] = "x_hero", {"object": obj, "title": "", "kicker": "", "label": (s.get("v") or {}).get("label", "")}
            update, names = _build(s, n)
        sc = bpy.context.scene
        cam = sc.camera
        track = {nm: [] for nm in names}
        for f in range(0, n, 2):
            update(f)
            bpy.context.view_layer.update()
            for nm in names:
                ob = bpy.data.objects[nm]
                p = world_to_camera_view(sc, cam, ob.matrix_world.translation)
                track[nm].append([round(p.x * 1080, 1), round((1 - p.y) * 1920, 1), 1 if p.z > 0 else 0])
        s["anchors"] = [track[nm] for nm in names]
        print(f"[b3d] 장면 {i} {s['type']}: 라벨 위치 {len(names)}개 x {len(track[names[0]]) if names else 0}")
    Path(props_path).write_text(json.dumps(props, ensure_ascii=False))


COST = {"x_server": 3.0, "x_explode": 4.0, "x_build": 1.8, "x_board": 2.5, "x_hero": 1.5, "x_signal": 1.2, "x_globe": 1.0}


def _cost(s):
    if s["type"] == "x_macro":
        return 3.0 if (s.get("v") or {}).get("mode") == "sensor" else 1.0
    return COST.get(s["type"], 1.0)


def plan(props, n_chunks):
    """장면별 무게(유리·반사가 많을수록 느림)를 고려해 비슷한 시간이 걸리게 나눈다."""
    jobs = [(i, f, _cost(s)) for i, s, n in scenes3d(props) for f in range(n)]
    if not jobs:
        return []
    total = sum(c for _, _, c in jobs)
    per = total / max(1, n_chunks)
    parts, curp, acc = [], [], 0.0
    for i, f, c in jobs:
        curp.append((i, f))
        acc += c
        if acc >= per and len(parts) < n_chunks - 1:
            parts.append(curp)
            curp, acc = [], 0.0
    if curp:
        parts.append(curp)
    return parts


HDRIS = ["studio_small_09", "studio_small_08", "studio_small_03", "photo_studio_loft_hall"]


def render(props_path, out, chunk="0/1", res=None, samples=None, only=None):
    import bpy
    props = json.loads(Path(props_path).read_text())
    if "B3D_HDRI" not in os.environ:  # 영상마다 다른 스튜디오 조명 (같은 영상 안에서는 같게)
        import zlib
        os.environ["B3D_HDRI"] = HDRIS[zlib.crc32(json.dumps(props["scenes"][0].get("v", {}), ensure_ascii=False).encode()) % len(HDRIS)]
    k, n_chunks = (int(x) for x in chunk.split("/"))
    parts = plan(props, n_chunks)
    if k >= len(parts):
        print("[b3d] 이 조각은 할 일이 없음")
        return
    todo = parts[k] if only is None else only
    info = {i: (s, n) for i, s, n in scenes3d(props)}
    cur, update = None, None
    t0 = time.time()
    for j, (i, f) in enumerate(todo):
        if i != cur:
            s, n = info[i]
            update, _ = _build(s, n)
            _setup_render(res, samples)
            cur = i
        d = Path(out) / f"s{i}"
        d.mkdir(parents=True, exist_ok=True)
        update(f)
        bpy.context.view_layer.update()
        bpy.context.scene.render.filepath = str(d / f"{f:04d}.jpg")
        bpy.ops.render.render(write_still=True)
        if j % 10 == 0:
            el = time.time() - t0
            print(f"[b3d] {j + 1}/{len(todo)} 장 ({el / (j + 1):.1f}초/장)", flush=True)
    print(f"[b3d] 끝: {len(todo)}장 {time.time() - t0:.0f}초")


def preview(props_path, out, res=30, samples=12):
    props = json.loads(Path(props_path).read_text())
    only = []
    for i, s, n in scenes3d(props):
        only += [(i, 0), (i, n // 2), (i, n - 1)]
    render(props_path, out, "0/1", res=res, samples=samples, only=only)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "anchors":
        anchors(sys.argv[2])
    elif cmd == "plan":
        props = json.loads(Path(sys.argv[2]).read_text())
        print(json.dumps(list(range(len(plan(props, int(sys.argv[3])))))))
    elif cmd == "render":
        ck = sys.argv[sys.argv.index("--chunk") + 1] if "--chunk" in sys.argv else "0/1"
        render(sys.argv[2], sys.argv[3], ck)
    elif cmd == "preview":
        preview(sys.argv[2], sys.argv[3])
