"""테크 쇼츠 화면 만들기: 대본(JSON) → 음성·효과음 → Remotion TechShort → mp4 + 썸네일.

render(spec, mp4, work, fake=False) → 길이(초). 글자가 잘리거나 가려지면 TextOverflow.
"""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from .remotion_util import TextOverflow

ROOT = Path(__file__).resolve().parents[1]
RDIR = ROOT / "remotion"


def word_times(cap, a, b, spoken=None):
    """자막 단어별 등장 시각. spoken = 목소리의 실제 단어 시각 [(단어, 시작, 끝)] 이 있으면 그걸 따라감."""
    words = cap.split()
    if spoken and len(spoken) >= 1 and words:
        n, m = len(spoken), len(words)
        out = []
        for j, w in enumerate(words):
            k = 0 if m == 1 else round(j * (n - 1) / (m - 1))
            t0 = max(a, min(b - 0.05, spoken[k][1]))
            out.append({"t0": round(t0, 3), "t1": 0, "text": w.replace("*", ""), "key": "*" in w})
        for j in range(m):
            out[j]["t1"] = round(out[j + 1]["t0"] if j + 1 < m else b, 3)
        return out
    wts = [max(1, len(w.replace("*", ""))) + 1 for w in words]
    tot = sum(wts) or 1
    out, t = [], a
    for w, k in zip(words, wts):
        d = (b - a) * k / tot
        out.append({"t0": round(t, 3), "t1": round(t + d, 3), "text": w.replace("*", ""), "key": "*" in w})
        t += d
    return out


def main_object(spec):
    """이 편의 주인공 물체 (첫 x_hero / x_build / x_explode 에서)."""
    for sc in spec["scenes"]:
        v = sc.get("v") or {}
        if sc.get("type") in ("x_hero", "x_build", "x_explode") and v.get("object"):
            return v["object"]
    return "phone"


GUESS = [("earbud", "earbuds"), ("earphone", "earbuds"), ("이어폰", "earbuds"), ("battery", "battery"), ("배터리", "battery"), ("셀", "battery"),
         ("graphics card", "gpu"), ("gpu", "gpu"), ("그래픽카드", "gpu"), ("watch", "watch"), ("시계", "watch"), ("card", "card"), ("카드", "card"),
         ("lens", "lens"), ("camera", "lens"), ("렌즈", "lens"), ("카메라", "lens"), ("router", "router"), ("공유기", "router"), ("와이파이", "router"),
         ("tower", "tower"), ("기지국", "tower"), ("chip", "chip"), ("cpu", "chip"), ("칩", "chip"), ("ssd", "chip"), ("laptop", "laptop"),
         ("노트북", "laptop"), ("phone", "phone"), ("휴대폰", "phone"), ("스마트폰", "phone")]


def guess_object(sc, default):
    """장면이 실제로 말하는 물체 (대사·이름표·그림 설명에서). 못 찾으면 그 편 주인공 물체."""
    v = sc.get("v") or {}
    text = " ".join([str(v.get(k, "")) for k in ("label", "prompt", "query")] + [ln.get("tts", "") for ln in sc.get("lines", [])]).lower()
    for k, o in GUESS:
        if k in text:
            return o
    return default


def fallback(spec, label="", sc=None):
    """그림·영상이 실패한 장면을 대신할 3D 장면. 장면이 말하는 물체로, 같은 장면이 반복되지 않게 돌려 가며 고른다."""
    obj = guess_object(sc, main_object(spec)) if sc else main_object(spec)
    n = spec.setdefault("_fb", 0)
    spec["_fb"] = n + 1
    opts = [("x_hero", {"object": obj, "kicker": "", "title": "", "color": ["teal", "orange", "purple"][n % 3]}),
            ("x_build", {"object": obj, "steps": ["뼈대", "모형", "완성"]}),
            ("x_explode", {"object": obj})]
    t, v = opts[n % len(opts)]
    if label:
        v["label"] = label
    return t, v


def fix_objects(spec):
    """x_explode·x_build 에 물체가 없으면 이 편 주인공 물체를 따른다 (이어폰 편에 휴대폰 분해도가 나오지 않게)."""
    obj = main_object(spec)
    for sc in spec["scenes"]:
        if sc.get("type") in ("x_explode", "x_build"):
            sc.setdefault("v", {})
            sc["v"].setdefault("object", obj)


def make_photos(spec, work, fake=False):
    """photo·video 장면: 여러 곳에서 후보를 모아 Claude 가 보고 맞는 것만 고름 (visuals.py).
    photo2 장면은 AI 그림 두 장. 실패한 장면은 그 편 물체의 3D 장면으로 바꾼다."""
    from . import images, visuals
    d = Path(work) / "photos"
    d.mkdir(parents=True, exist_ok=True)
    visuals.choose(spec, d, fallback, fake)
    for i, sc in enumerate(spec["scenes"]):
        if sc.get("type") == "photo2":
            ok = True
            for k in ("top", "bottom"):
                fp = d / f"s{i}_{k}.jpg"
                if fp.exists():
                    continue
                img = None if fake else images.generate(((sc.get("v") or {}).get(k) or {}).get("prompt", "computer chip"), style_idx=i)
                if img is None:
                    ok = False
                    break
                img.save(fp, quality=92)
            if not ok:
                sc["type"], sc["v"] = fallback(spec, sc=sc)
                print(f"[photo] 장면 {i} 비교 그림 실패 → 3D 장면 {sc['type']}")
            continue
        if sc.get("type") != "photo":
            continue
        fp = d / f"s{i}.jpg"
        if fp.exists() or not fake:
            continue
        img = None if fake else images.generate((sc.get("v") or {}).get("prompt", "computer chip close-up"), style_idx=i)
        if img is None:
            print(f"[photo] 장면 {i} 그림 실패 → 3D 장면으로 대신")
            sc["type"], sc["v"] = fallback(spec, (sc.get("v") or {}).get("label", ""))
            continue
        img.save(fp, quality=92)
        print(f"[photo] 장면 {i} 그림 완료")


def build(spec, work, fake=False):
    fix_objects(spec)
    make_photos(spec, work, fake)
    items = [(si, ln) for si, sc in enumerate(spec["scenes"]) for ln in sc["lines"]]
    work = Path(work)
    work.mkdir(parents=True, exist_ok=True)
    if fake:
        starts, t = [], 0.3
        for _, ln in items:
            starts.append(t)
            t += 0.15 * len(ln["tts"]) + 0.18
        dur, audio_rel, mouth = t + 0.6, "", []
    else:
        from . import sfx, tts
        from .remotion_util import mouth_curve
        if spec.get("voice"):
            tts.VOICES = [spec["voice"]] + [v for v in tts.VOICES if v != spec["voice"]]
        if spec.get("rate"):
            tts.RATE = spec["rate"]
        wav, starts, dur = tts.synthesize([ln["tts"] for _, ln in items], str(work / "voice.mp3"))
        dur += 0.8
        first = {}
        for (si, _), a in zip(items, starts):
            first.setdefault(si, a)
        events = [(0.05, "ding")] + [(max(0, a - 0.12), "whoosh") for si, a in first.items() if si]
        for si, a in first.items():  # 장면 소리 (띡·톡·삐빅·찰칵·뽁·쿵): 대사 시작 직후
            snd = spec["scenes"][si].get("sfx")
            if snd:
                events.append((a + 0.25, snd))
        mixed = sfx.mix(wav, events, dur, str(work / "mix.wav"), str(work))
        pub = RDIR / "public" / "tech"
        pub.mkdir(parents=True, exist_ok=True)
        shutil.copy(mixed, pub / "audio.wav")
        audio_rel = "tech/audio.wav"
        mouth = mouth_curve(wav, dur)

    ends = starts[1:] + [dur]
    lines, scenes, first = [], [], {}
    for (si, ln), a, b in zip(items, starts, ends):
        first.setdefault(si, a)
        sp_ = None
        if not fake:
            from . import tts as _tts
            k_ = len(lines)
            sp_ = _tts.LAST_WORDS[k_] if k_ < len(_tts.LAST_WORDS) else None
        lines.append({"start": a, "end": b - 0.12, "words": word_times(ln["cap"], a, b - 0.25, sp_)})
    order = sorted(first)
    for k, si in enumerate(order):
        sc = spec["scenes"][si]
        s0 = 0.0 if k == 0 else first[si] - 0.1
        s1 = first[order[k + 1]] - 0.1 if k + 1 < len(order) else dur
        marks = [a - s0 for (sj, _), a in zip(items, starts) if sj == si] + [s1 - s0]
        scenes.append({"type": sc["type"], "pose": sc.get("pose", "open"), "note": sc.get("note", ""), "sfx": sc.get("sfx", ""), "icon": sc.get("icon", ""),
                       "chapter": sc.get("chapter", ""), "sub": sc.get("sub", ""),
                       "start": s0, "end": s1, "marks": marks, "v": sc.get("v", {})})
    if not fake:  # manim 원리 애니메이션은 장면 길이가 정해진 뒤 만든다
        from . import manim_scenes
        pd = work / "photos"
        pd.mkdir(exist_ok=True)
        for i, sc_ in enumerate(scenes):
            if str(sc_["type"]).startswith("m_"):
                if not manim_scenes.render(sc_["type"], sc_.get("v") or {}, sc_["end"] - sc_["start"], str(pd / f"s{i}.webm")):
                    sc_["type"], sc_["v"] = fallback(spec)
    return {"durationInFrames": int(dur * 30), "audio": audio_rel, "mouth": mouth, "scenes": scenes, "lines": lines,
            "look": spec.get("look", "classic")}, dur


def has3d(spec_or_props):
    return any(str(s.get("type", "")).startswith("x_") for s in spec_or_props["scenes"])


def prepare(spec, work, fake=False):
    """음성·시간표·3D 라벨 위치까지 계산해 work/props.json 에 저장."""
    props, dur = build(spec, work, fake)
    pj = Path(work) / "props.json"
    pj.write_text(json.dumps(props, ensure_ascii=False))
    if has3d(props):
        r = subprocess.run([sys.executable, "-m", "pipeline.b3d.run", "anchors", str(pj)], cwd=ROOT,
                           capture_output=True, text=True, timeout=1200)
        print("\n".join(x for x in (r.stdout + r.stderr).splitlines() if "[b3d]" in x or "Error" in x or "Traceback" in x)[-3000:])
        if r.returncode != 0:
            raise RuntimeError("3D 라벨 위치 계산 실패")
    return pj


def compose(work, mp4, thumb=None, frames=None):
    """props.json → mp4 (글자 잘림 검사 포함). frames = 3D 이미지 폴더 (없으면 바탕만)."""
    work = Path(work)
    pj = work / "props.json"
    props = json.loads(pj.read_text())
    pub = RDIR / "public" / "tech"
    pub.mkdir(parents=True, exist_ok=True)
    if (work / "mix.wav").exists():
        shutil.copy(work / "mix.wav", pub / "audio.wav")
        props["audio"] = "tech/audio.wav"
    link = pub / "b3d"
    if link.is_symlink() or link.exists():
        link.unlink() if link.is_symlink() else shutil.rmtree(link)
    if frames:
        link.symlink_to(Path(frames).resolve())
    plink = pub / "photo"
    if plink.is_symlink() or plink.exists():
        plink.unlink() if plink.is_symlink() else shutil.rmtree(plink)
    if (work / "photos").is_dir():
        plink.symlink_to((work / "photos").resolve())
    for i, s in enumerate(props["scenes"]):
        s.pop("frames", None)
        if s["type"] == "photo" and (work / "photos" / f"s{i}.jpg").exists():
            s["photo"] = f"tech/photo/s{i}.jpg"
        if str(s["type"]).startswith("m_") and (work / "photos" / f"s{i}.webm").exists():
            s["clip"] = f"tech/photo/s{i}.webm"
        if s["type"] == "video" and (work / "photos" / f"s{i}.mp4").exists():
            s["video"] = f"tech/photo/s{i}.mp4"
        if s["type"] == "photo2":
            s["photos"] = [f"tech/photo/s{i}_top.jpg", f"tech/photo/s{i}_bottom.jpg"]
        d = Path(frames or "/nonexistent") / f"s{i}"
        if frames and d.is_dir():
            s["frames"] = f"tech/b3d/s{i}"
            s["nframes"] = len(list(d.glob("*.jpg")))
    rp = work / "props_render.json"
    rp.write_text(json.dumps(props, ensure_ascii=False))
    dur = props["durationInFrames"] / 30
    common = ["--props", str(rp)]
    if os.environ.get("REMOTION_BROWSER"):
        common += ["--browser-executable", os.environ["REMOTION_BROWSER"]]
    r = subprocess.run(["npx", "remotion", "render", "src/index.ts", "TechShort", str(Path(mp4).resolve()),
                        "--codec", "h264", "--crf", "18", "--log", "verbose"] + common,
                       cwd=RDIR, capture_output=True, text=True, timeout=3000)
    if r.returncode != 0:
        print("\n".join([x for x in (r.stdout + r.stderr).splitlines() if "rror" in x][-20:]))
        raise subprocess.CalledProcessError(r.returncode, "remotion render")
    problems = []
    for line in (r.stdout + r.stderr).splitlines():
        if "QA_OVERFLOW " in line:
            body = re.sub(r"\x1b\[[0-9;]*m", "", line).split("QA_OVERFLOW ", 1)[1]
            try:
                problems += json.loads(body[: body.rindex("}") + 1])["bad"]
            except Exception:
                problems.append(body[-200:])
    if problems:
        raise TextOverflow(sorted(set(problems)))
    print(f"[qa] 화면 글자 잘림 검사 통과 ({dur:.1f}초)")
    if thumb:  # 첫 장면이 자리 잡은 화면을 썸네일로 (자막 포함)
        subprocess.run(["npx", "remotion", "still", "src/index.ts", "TechShort", str(Path(thumb).resolve()),
                        "--frame", "40", "--image-format", "jpeg", "--log", "error"] + common, cwd=RDIR, check=True, timeout=300)
    return dur


def render(spec, mp4, work, fake=False, thumb=None, frames=None):
    prepare(spec, work, fake)
    return compose(work, mp4, thumb, frames)
