"""새 방식(film): 편마다 전용 디자인·전용 3D 장면으로 만드는 영상.

python -m pipeline.film voice EP          # 음성 + 줄·단어 시각 → film/episodes/EP/voice/
python -m pipeline.film plan EP N         # 3D 렌더를 N 조각으로 나눈 목록 (JSON)
python -m pipeline.film render EP OUT --chunk k/N [--res 100 --samples 64]
python -m pipeline.film final EP FRAMES [--upload]   # 화면 합치기(Remotion) + 비공개 업로드

편 폴더 film/episodes/EP/:
  script.json   대본 (lines: cap/tts)
  shots.json    3D 장면 목록 [{"id": "hero", "script": "shot_hero.py", "frames": 240, "transparent": true}, ...]
  shot_*.py     블렌더 장면: build() → update(frame) 를 돌려줌
  voice/        음성·시각 (voice 단계 결과)
화면 코드: remotion/src/film/EP.tsx (Root 에 Film-EP 로 등록)
"""
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILM = ROOT / "film"
RDIR = ROOT / "remotion"
FPS = 30


def ep_dir(ep):
    return FILM / "episodes" / ep


def load(ep):
    return json.loads((ep_dir(ep) / "script.json").read_text(encoding="utf-8"))


# ---------------------------------------------------------------- 음성
def voice(ep):
    from . import tts
    from .tech_render import word_times
    from .remotion_util import mouth_curve
    sp = load(ep)
    d = ep_dir(ep) / "voice"
    d.mkdir(parents=True, exist_ok=True)
    tts.VOICES = [sp.get("voice", "ko-KR-HyunsuMultilingualNeural")]
    tts.RATE = sp.get("rate", "+12%")
    tts.SPEED = sp.get("speed", 1.12)
    tts.GAP = sp.get("gap", 0.22)
    lines = sp["lines"]
    wav, starts, total = tts.synthesize([ln["tts"] for ln in lines], str(d / "raw.mp3"))
    ends = starts[1:] + [total]
    if not any(tts.LAST_WORDS):  # 단어 시각을 안 주는 목소리(Supertonic) → 음성 인식으로 단어 시각 맞춤
        al = align_words(wav, starts, ends, " ".join(ln["tts"] for ln in lines), [ln["tts"] for ln in lines])
        tts.LAST_WORDS[:] = al if al else [[] for _ in lines]
    out = []
    for k, (ln, a, b) in enumerate(zip(lines, starts, ends)):
        spoken = (tts.LAST_WORDS[k] if k < len(tts.LAST_WORDS) else None) or None
        end_speech = spoken[-1][2] if spoken else b - tts.GAP
        out.append({"i": k, "start": round(a, 3), "end": round(end_speech, 3), "next": round(b, 3), "tts": ln["tts"],
                    "words": word_times(ln["cap"], a, end_speech, spoken),
                    "spoken": [[w, round(x, 3), round(y, 3)] for w, x, y in (spoken or [])]})
    if any(ln["spoken"] for ln in out):
        realign_caps(out, [ln["cap"] for ln in lines])
    env = mouth_curve(wav, total)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", wav, "-ar", "48000", "-ac", "1", str(d / "voice.flac")], check=True)
    fixed, _ = sync_caps({"lines": out}, [ln["cap"] for ln in lines], d / "voice.flac")
    if fixed:
        print(f"[film] 자막 시각 고침 (소리와 어긋난 줄): {fixed}")
    (d / "timing.json").write_text(json.dumps({"duration": round(total, 3), "lines": out, "env": env}, ensure_ascii=False, indent=1))
    for f in d.glob("raw*"):
        f.unlink()
    print(f"[film] 음성 {total:.1f}초, {len(out)}줄")
    for ln in out:
        print(f"  {ln['start']:6.2f}~{ln['end']:6.2f}  {ln['tts']}")
    import re as _re
    clipped = []
    for ln in out:
        last = _re.sub(r"[^가-힣a-zA-Z0-9]", "", ln["tts"].split()[-1])[:2]
        heard = _re.sub(r"[^가-힣a-zA-Z0-9]", "", "".join(w for w, a_, b_ in ln.get("spoken", [])))
        if last and heard and not heard.endswith(last[:1]) and last not in heard[-6:]:
            clipped.append(f"{ln['i']}: '{ln['tts']}' → 들림 '…{heard[-8:]}'")
    if clipped:
        print("[film] ⚠ 줄 끝 글자가 안 들림 (잘림 의심) — 직접 확인하고 고칠 것:")
        for c in clipped:
            print("   ", c)


def realign_caps(out, caps):
    """자막 단어 시각을 글자 단위로 맞춤: 전체 대본 글자 ↔ 음성 인식 글자를 한 번에 대응시켜
    (줄 경계에서 단어가 옆 줄로 넘어가도, 숫자 표기가 달라도) 각 단어가 실제로 들리는 순간에 뜨게 함."""
    import difflib
    sp_c, sp_t = [], []
    for ln in out:
        for w, a, b in ln["spoken"]:
            w = "".join(ch for ch in w if ch.isalnum())
            for k, ch in enumerate(w):
                sp_c.append(ch)
                sp_t.append(a + (b - a) * k / max(1, len(w)))
    if not sp_c:
        return
    cw = []  # (줄, 단어 번호, 글자 시작 위치)
    cc = []
    for li, cap in enumerate(caps):
        for wi, w in enumerate(cap.split()):
            cw.append((li, wi, len(cc)))
            cc.extend(ch for ch in w.replace("*", "") if ch.isalnum())
    tmap = [None] * len(cc)
    for blk in difflib.SequenceMatcher(None, cc, sp_c, autojunk=False).get_matching_blocks():
        for k in range(blk.size):
            tmap[blk.a + k] = sp_t[blk.b + k]
    # 맞춘 글자가 없는 곳은 앞뒤로 보간
    known = [i for i, v in enumerate(tmap) if v is not None]
    for i in range(len(tmap)):
        if tmap[i] is None:
            lo = max((k for k in known if k < i), default=None)
            hi = min((k for k in known if k > i), default=None)
            if lo is not None and hi is not None:
                tmap[i] = tmap[lo] + (tmap[hi] - tmap[lo]) * (i - lo) / (hi - lo)
            else:
                tmap[i] = tmap[lo] if lo is not None else tmap[hi]
    for n, (li, wi, c0) in enumerate(cw):
        ln = out[li]
        t = tmap[c0] if c0 < len(tmap) else ln["end"]
        lo = out[li]["start"] - 0.05
        hi = out[li]["end"] - 0.05
        ln["words"][wi]["t0"] = round(max(lo, min(hi, t)), 3)
    for ln in out:
        ws = ln["words"]
        for j in range(1, len(ws)):  # 앞 단어보다 먼저 뜨지 않게
            ws[j]["t0"] = max(ws[j]["t0"], ws[j - 1]["t0"] + 0.04)
        for j in range(len(ws)):
            ws[j]["t1"] = round(ws[j + 1]["t0"] if j + 1 < len(ws) else ln["end"], 3)


def realign(ep):
    """저장된 timing.json 의 인식 결과로 자막 시각만 다시 맞춤 (음성은 그대로)."""
    sp = load(ep)
    p = ep_dir(ep) / "voice" / "timing.json"
    tm = json.loads(p.read_text())
    realign_caps(tm["lines"], [ln["cap"] for ln in sp["lines"]])
    p.write_text(json.dumps(tm, ensure_ascii=False, indent=1))
    for ln in tm["lines"]:
        print(" ".join(f"{w['text']}@{w['t0']:.2f}" for w in ln["words"]))


def _sound(x):
    """한글을 소리 단위로 풀기 (이어 읽기로 표기만 다른 말을 같게: 고이아니아 = 고이안이야)."""
    cho, jung, jong = "ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ", "ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ", ["", *"ㄱㄲㄳㄴㄵㄶㄷㄹㄺㄻㄼㄽㄾㄿㅀㅁㅂㅄㅅㅆㅇㅈㅊㅋㅌㅍㅎ"]
    out = ""
    for ch in x:
        k = ord(ch) - 0xAC00
        if 0 <= k < 11172:   # 잃어요 = 이러요 = 이뤄요
            out += cho[k // 588].replace("ㅇ", "") + jung[k % 588 // 28].translate(str.maketrans("ㅑㅕㅛㅠㅝ", "ㅏㅓㅗㅜㅓ")) + jong[k % 28].replace("ㅀ", "ㄹ")
    for x, y in (("ㅍㅂ", "ㅃ"), ("ㅂㅂ", "ㅃ")):   # 앞바다 = 아빠다
        out = out.replace(x, y)
    return out


def _like(want, words):
    """대사와 들린 말이 얼마나 비슷한지 (숫자는 표기가 달라 빼고 비교)."""
    import difflib
    c = lambda x: "".join(ch for ch in x if "가" <= ch <= "힣")
    return difflib.SequenceMatcher(None, c(want), c("".join(w[0] for w in words)), autojunk=False).ratio() if want else 1.0


def align_words(wav, starts, ends, script, lines=None):
    """Whisper(무료, CPU)로 단어별 실제 발음 시각을 찾아 줄마다 [(단어, 시작, 끝)] 로 나눔. 실패하면 None."""
    try:
        from faster_whisper import WhisperModel
        model = WhisperModel(os.environ.get("WHISPER_MODEL", "small"), device="cpu", compute_type="int8")
        # 파일 대신 소리 데이터를 직접 넘김 (faster-whisper 와 av 판 차이로 파일 열기가 실패하는 경우가 있음)
        import numpy as np
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", wav, "-ar", "16000", "-ac", "1", "-f", "f32le", "-"],
                             capture_output=True, check=True).stdout
        audio = np.frombuffer(raw, dtype=np.float32)
        segs, _ = model.transcribe(audio, language="ko", word_timestamps=True, initial_prompt=script[:800],
                                   vad_filter=False, beam_size=5)
        words = [(w.word.strip(), float(w.start), float(w.end)) for sg in segs for w in (sg.words or []) if w.word.strip()]
    except Exception as e:
        print(f"[film] 단어 시각 맞추기 실패(글자 수 비율로 대신): {str(e)[:200]}")
        return None
    LINES = [x for x in (l.strip() for l in (lines or [])) if x]
    if len(LINES) != len(starts):
        LINES = []
    out = []
    for a, b in zip(starts, ends):
        out.append([w for w in words if a - 0.08 <= (w[1] + w[2]) / 2 < b - 0.02])
    # 통째로 들을 때 놓친 줄은 그 줄만 잘라 다시 들음 (12/27 촛불 쇼츠: 앞 여덟 줄을 통째로 놓쳤음)
    dur = [b - a for a, b in zip(starts, ends)]
    for i, (a, b) in enumerate(zip(starts, ends)):
        n = sum(1 for w in out[i] for ch in w[0] if ch.isalnum())
        want = LINES[i] if i < len(LINES) else ""
        r0 = _like(want, out[i])
        if n >= dur[i] * 2.2 and r0 >= 0.6:
            continue
        try:
            i0 = max(0, int((a - 0.10) * 16000))
            clip = np.concatenate([np.zeros(4800, np.float32), audio[i0:int((b + 0.05) * 16000)], np.zeros(8000, np.float32)])
            sg2, _ = model.transcribe(clip, language="ko", word_timestamps=True, vad_filter=False, beam_size=5, condition_on_previous_text=False)
            off = i0 / 16000 - 0.3
            got = [(w.word.strip(), float(w.start) + off, float(w.end) + off) for sg in sg2 for w in (sg.words or []) if w.word.strip()]
            got = [w for w in got if a - 0.12 <= (w[1] + w[2]) / 2 < b + 0.02]
            m = sum(1 for w in got for ch in w[0] if ch.isalnum())
            print(f"[film] {i}번 줄 다시 들음: 글자 {n} → {m}")
            if (_like(want, got) > r0) if want else m > n:
                out[i] = got
        except Exception as e:
            print(f"[film] {i}번 줄 다시 듣기 실패: {str(e)[:120]}")
    print(f"[film] 단어 시각 맞춤: 인식 단어 {len(words)}개")
    return out


# ---------------------------------------------------------------- 자막 시각 검사·고침
def _speech_env(media):
    """소리 → 0.01초마다 말소리가 있는지 (True/False)."""
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(media), "-vn", "-ar", "16000", "-ac", "1", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, dtype=np.float32)
    n = len(x) // 160
    return np.sqrt((x[: n * 160].reshape(n, 160) ** 2).mean(axis=1)) > 0.012


def _estimate_words(cap, a, b, v):
    """줄의 실제 소리 구간 [a,b] 안에서 단어 시각 추정: 쉼표는 실제 쉬는 곳에 맞추고, 그 안은 글자 수(숫자는 읽는 길이) 비율."""
    import re
    ws = cap.replace("*", "").split()
    wt = [max(1.0, sum((0.3 if c == '0' else 1.9) if c.isdigit() else 1.0 for c in w if c.isalnum())) for w in ws]
    groups, cur = [], []
    for i, w in enumerate(ws):
        cur.append(i)
        if re.search(r"[,.?!]$", w) and i < len(ws) - 1:
            groups.append(cur); cur = []
    groups.append(cur)
    # 줄 안의 쉬는 구간 (0.1초 이상 조용)
    i0, i1 = int(a * 100), min(len(v), int(b * 100))
    pauses, q = [], None
    for i in range(i0, i1):
        if not v[i]:
            q = i if q is None else q
        else:
            if q is not None and i - q >= 10:
                pauses.append((q / 100, i / 100))
            q = None
    tot = sum(wt)
    bounds, acc, used = [], 0.0, 0.0
    for g in groups[:-1]:
        acc += sum(wt[i] for i in g)
        want = a + (b - a) * acc / tot
        cand = [p for p in pauses if p[0] > used and abs((p[0] + p[1]) / 2 - want) < 0.9]
        p = max(cand, key=lambda p: (p[1] - p[0]) - 0.25 * abs((p[0] + p[1]) / 2 - want)) if cand else (want, want)
        bounds.append(p); used = p[1]
    out = [0.0] * len(ws)
    st = a
    for k, g in enumerate(groups):
        en = bounds[k][0] if k < len(bounds) else b
        gt = sum(wt[i] for i in g); c = 0.0
        for i in g:
            out[i] = st + max(0.05, en - st) * c / gt; c += wt[i]
        if k < len(bounds):
            st = bounds[k][1]
    return out


def sync_caps(tm, caps, media, fix=True):
    """자막 단어 시각을 실제 소리와 비교 (12/23 얼음 항공모함 쇼츠: 음성 인식 실패로 단어가 줄 끝에 몰려 자막이 2~3초 밀린 일).
    어긋난 줄은 소리에서 다시 추정한 시각으로 바꿈. 반환: (고친 줄 번호, 아직 어긋난 줄 설명)."""
    v = _speech_env(media)
    fixed, bad = [], []
    lines = tm["lines"]
    for i, ln in enumerate(lines):
        nx = lines[i + 1]["start"] if i + 1 < len(lines) else len(v) / 100
        i0, i1 = max(0, int((ln["start"] - 0.1) * 100)), min(len(v), int((nx - 0.12) * 100))
        on = [k for k in range(i0, i1) if v[k]]
        if not on:
            bad.append(f"{i}번 줄: 소리가 없음"); continue
        a, b = on[0] / 100, on[-1] / 100 + 0.01
        ws = ln["words"]
        est = _estimate_words(caps[i], a, b, v)
        if len(est) != len(ws):
            bad.append(f"{i}번 줄: 단어 수가 다름"); continue
        t0 = [w["t0"] for w in ws]
        clump = sum(1 for x, y in zip(t0, t0[1:]) if y - x < 0.07)
        off = max(abs(x - y) for x, y in zip(t0, est))
        wrong = abs(t0[0] - a) > 0.25 or off > 0.7 or (off > 0.4 and clump >= max(2, len(ws) // 3))
        if wrong and fix:
            for k, w in enumerate(ws):
                w["t0"] = round(est[k], 3)
                w["t1"] = round(est[k + 1] if k + 1 < len(ws) else b, 3)
            ln["end"] = round(b, 3)
            fixed.append(i)
        elif wrong:
            bad.append(f"{i}번 줄 자막 밀림: 첫 단어 {t0[0] - a:+.2f}초, 가장 큰 차이 {off:.2f}초")
    return fixed, bad


# ---------------------------------------------------------------- 3D
def shots(ep):
    p = ep_dir(ep) / "shots.json"
    return json.loads(p.read_text()) if p.exists() else []


def plan(ep, n):
    """(장면 id, 프레임) 목록을 무게(장면별 cost)를 고려해 n 조각으로."""
    jobs = [(s["id"], f, s.get("cost", 1.0)) for s in shots(ep) for f in range(s["frames"])]
    if not jobs:
        return []
    total = sum(c for *_, c in jobs)
    per = total / max(1, n)
    parts, cur, acc = [], [], 0.0
    for sid, f, c in jobs:
        cur.append((sid, f))
        acc += c
        if acc >= per and len(parts) < n - 1:
            parts.append(cur)
            cur, acc = [], 0.0
    if cur:
        parts.append(cur)
    return parts


def _load_shot(ep, s):
    import importlib.util
    spec = importlib.util.spec_from_file_location(f"shot_{s['id']}", ep_dir(ep) / s["script"])
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def render(ep, out, chunk="0/1", res=100, samples=None, only=None, sub="0/1"):
    import bpy
    sys.path.insert(0, str(ROOT))
    from film import lib3d
    k, n = (int(x) for x in chunk.split("/"))
    parts = plan(ep, n)
    todo = only if only is not None else (parts[k] if k < len(parts) else [])
    sj, sm_ = (int(x) for x in sub.split("/"))
    if sm_ > 1:
        todo = todo[sj::sm_]   # 너무 무거운 조각을 sm_ 개로 다시 나눔 (교대로)
    info = {s["id"]: s for s in shots(ep)}
    cur, update = None, None
    t0 = time.time()
    for j, (sid, f) in enumerate(todo):
        s = info[sid]
        if sid != cur:
            mod = _load_shot(ep, s)
            update = mod.build(s)
            lib3d.render_setup(samples=samples or s.get("samples", 64), transparent=s.get("transparent", False), res=res)
            cur = sid
        d = Path(out) / sid
        d.mkdir(parents=True, exist_ok=True)
        update(f)
        bpy.context.view_layer.update()
        ext = "png" if s.get("transparent") else "jpg"
        bpy.context.scene.render.filepath = str(d / f"{f:04d}.{ext}")
        bpy.ops.render.render(write_still=True)
        if j % 5 == 0:
            el = time.time() - t0
            print(f"[film3d] {j + 1}/{len(todo)} ({el / (j + 1):.1f}초/장)", flush=True)
    print(f"[film3d] 끝 {len(todo)}장 {time.time() - t0:.0f}초")


def anchors(ep):
    """3D 장면의 표시 점(부품 위치 등)을 화면 좌표로 → voice/anchors.json (Remotion 라벨용)."""
    import bpy
    from bpy_extras.object_utils import world_to_camera_view
    out = {}
    for s in shots(ep):
        if "script" not in s:   # Three.js 장면은 표시 점이 없음
            continue
        mod = _load_shot(ep, s)
        update = mod.build(s)
        names = getattr(mod, "ANCHORS", [])
        if not names:
            continue
        sc = bpy.context.scene
        W, H = sc.render.resolution_x, sc.render.resolution_y
        OW = 1920 if load(ep).get("format") == "long" else 1080   # 화면(Remotion) 가로 픽셀
        tr = {nm: [] for nm in names}
        for f in range(s["frames"]):
            update(f)
            bpy.context.view_layer.update()
            for nm in names:
                ob = bpy.data.objects[nm]
                p = world_to_camera_view(sc, sc.camera, ob.matrix_world.translation)
                tr[nm].append([round(p.x * OW, 1), round((1 - p.y) * OW * H / W, 1)])
        out[s["id"]] = tr
    (ep_dir(ep) / "voice" / "anchors.json").write_text(json.dumps(out))
    print(f"[film] 표시 점: {', '.join(f'{k}({len(v)})' for k, v in out.items())}")


# ---------------------------------------------------------------- 합치기·올리기
def wait_long_link(ep, sp):
    """쇼츠가 롱폼 링크를 기다림: script.json "wait_long": "<롱폼 ep>" 이면, 롱폼 final 이 올린 가지 film-id-<롱폼 ep> 에서
    영상 번호를 받아(최대 5시간, 2분 간격) desc·en.description 맨 앞에 '▶ 전체 이야기' 링크를 넣고 script.json 에 씀."""
    le = sp.get("wait_long")
    if not le or sp.get("long_link"):
        return sp
    import time
    for k in range(150):
        r = subprocess.run(["git", "ls-remote", "origin", f"refs/heads/film-id-{le}"], capture_output=True, text=True, cwd=ROOT)
        if r.stdout.strip():
            subprocess.run(["git", "fetch", "-q", "origin", f"+refs/heads/film-id-{le}:refs/remotes/origin/film-id-{le}"], cwd=ROOT, check=True)
            vid = subprocess.run(["git", "show", f"origin/film-id-{le}:video_id.txt"], capture_output=True, text=True, cwd=ROOT, check=True).stdout.strip()
            link = f"https://youtube.com/watch?v={vid}"
            f = ep_dir(ep) / "script.json"
            d = json.loads(f.read_text())
            d["long_link"] = link
            d["desc"] = f"▶ 전체 이야기 (6분 롱폼): {link}" + (("\n\n" + d["desc"]) if d.get("desc") else "")
            if d.get("en"):
                d["en"]["description"] = f"▶ Full story (6-min video): {link}" + (("\n\n" + d["en"]["description"]) if d["en"].get("description") else "")
            f.write_text(json.dumps(d, ensure_ascii=False, indent=1))
            print(f"[film] 롱폼 링크 받음: {link}")
            return load(ep)
        if k % 10 == 0:
            print(f"[film] 롱폼({le}) 업로드 기다리는 중… {k * 2}분")
        time.sleep(120)
    raise SystemExit(f"[film] 롱폼 {le} 링크를 5시간 동안 못 받음 — 업로드 안 함")


def audio_check(media, sp, tm):
    """완성 영상의 소리를 다시 들어(Whisper) 줄마다 자막과 비교. 말이 잘리거나 빠진 줄을 돌려줌 (12/21 박쥐 쇼츠 잘린 말 사건).
    반환: (문제 목록, 들은 단어 수). 인식 자체가 실패하면 문제 1건."""
    import difflib, re
    import numpy as np
    try:
        from faster_whisper import WhisperModel
        model = WhisperModel(os.environ.get("WHISPER_MODEL", "small"), device="cpu", compute_type="int8")
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(media), "-vn", "-ar", "16000", "-ac", "1", "-f", "f32le", "-"],
                             capture_output=True, check=True).stdout
        audio = np.frombuffer(raw, dtype=np.float32)
        words = []
        for prompt in (None, " ".join(l.get("cap", "").replace("*", "") for l in sp["lines"])[:800]):
            segs, _ = model.transcribe(audio, language="ko", word_timestamps=True, initial_prompt=prompt, vad_filter=False, beam_size=5)
            words = [(w.word.strip(), float(w.start), float(w.end)) for sg in segs for w in (sg.words or []) if w.word.strip()]
            if len(words) >= 3 * len(sp["lines"]):
                break
    except Exception as e:
        return [f"소리 검사 실패: {str(e)[:150]}"], 0
    clean = lambda x: re.sub(r"[^가-힣0-9a-zA-Z]", "", x)
    probs = []
    if len(words) < 3 * len(sp["lines"]):
        probs.append(f"소리 인식 단어가 너무 적음 ({len(words)}개) — 소리가 비었거나 깨졌을 수 있음")
    for i, (ln, tl) in enumerate(zip(sp["lines"], tm["lines"])):
        ref = ln.get("cap", "").replace("*", "")
        for u, k in (("km", "킬로미터"), ("%", "퍼센트"), ("m", "미터")):
            ref = re.sub(r"(?<=[0-9])\s*" + re.escape(u), k, ref)
        ref = clean(ref)
        if not ref:
            continue
        def score(heard):
            for u, k in (("km", "킬로미터"), ("%", "퍼센트"), ("m", "미터")):
                heard = re.sub(r"(?<=[0-9])\s*" + re.escape(u), k, heard)
            heard = clean(heard)
            r_ = re.sub(r"[0-9]", "", ref); h_ = re.sub(r"[0-9]", "", heard)   # 숫자는 들리는 모양이 달라 뺌
            ratio = difflib.SequenceMatcher(None, r_, h_).ratio()
            sm_ = difflib.SequenceMatcher(None, r_[-4:], h_[-12:])
            if len(r_) >= 4 and _sound(h_).endswith(_sound(r_[-4:])):   # 표기는 달라도 끝 네 글자 소리가 똑같음
                return heard, max(ratio, difflib.SequenceMatcher(None, _sound(r_), _sound(h_)).ratio()), True
            return heard, ratio, bool(h_) and sm_.find_longest_match(0, len(r_[-4:]), 0, len(h_[-12:])).size >= min(2, len(r_[-4:]))
        heard, ratio, tail_ok = score("".join(w for w, a, b in words if tl["start"] - 0.15 <= (a + b) / 2 < tl["end"] + 0.35))
        if ratio < 0.6 or not tail_ok:
            # 긴 영상 인식에서 줄이 통째로 빠지는 일이 있음 → 그 줄만 잘라 다시 들어 봄 (정말 잘린 말이면 여기서도 걸림)
            nx = tm["lines"][i + 1]["start"] if i + 1 < len(tm["lines"]) else tm["duration"] + 0.8
            clip = audio[max(0, int((tl["start"] - 0.2) * 16000)): int((nx - 0.03) * 16000)]
            clip = np.concatenate([np.zeros(4800, np.float32), clip, np.zeros(8000, np.float32)])
            segs, _ = model.transcribe(clip, language="ko", vad_filter=False, beam_size=5)
            heard2, r2, t2 = score("".join(g.text for g in segs))
            print(f"[film] {i}번 줄 따로 다시 들음: 일치 {ratio:.2f} → {r2:.2f} '{heard2[:40]}'")
            if r2 > ratio or t2:
                heard, ratio, tail_ok = heard2, r2, t2
        if ratio < 0.6 or not tail_ok:
            probs.append(f"{i}번 줄 소리 의심 (일치 {ratio:.2f}, 끝말 {'있음' if tail_ok else '없음'}): 자막 '{ln.get('cap', '')[:30]}' / 들림 '{heard[:30]}'")
    end_words = [w for w in words if w[2] > tm["lines"][-1]["start"]]
    if end_words and end_words[-1][2] > tm["duration"] + 1.1:
        probs.append("마지막 말이 영상 끝에 걸려 잘렸을 수 있음")
    return probs, len(words)


def qa_problems(log):
    """Remotion 로그의 QA_OVERFLOW 줄 (FilmQA) → 문제 목록 (프레임 번호 포함, 같은 글자·같은 문제는 한 번)."""
    import re as _re
    out, seen = [], set()
    if "QA_CHECK " not in log:  # 검사가 아예 안 돌았는데 통과로 나오는 일 막기 (12/26)
        out.append("화면 검사가 한 번도 돌지 않음 (FilmQA 확인)")
    for line in log.splitlines():
        if "QA_OVERFLOW " not in line:
            continue
        body = _re.sub(r"\x1b\[[0-9;]*m", "", line).split("QA_OVERFLOW ", 1)[1]
        try:
            d = json.loads(body[: body.rindex("}") + 1])
        except Exception:
            out.append(body[-200:])
            continue
        for b in d.get("bad", []):
            if b not in seen:
                seen.add(b)
                out.append(f"{d.get('frame')}프레임: {b}")
    return out


def final(ep, frames, upload=False, only_props=False):
    sp = load(ep)
    d = ep_dir(ep)
    tm = json.loads((d / "voice" / "timing.json").read_text())
    caps_ = [l.get("cap", "") for l in sp["lines"]]
    fixed, _ = sync_caps(tm, caps_, d / "voice" / "voice.flac")
    if fixed:
        print(f"[film] 자막 시각 고침 (소리와 어긋난 줄): {fixed}")
    pub = RDIR / "public" / "film"
    if pub.exists():
        shutil.rmtree(pub)
    pub.mkdir(parents=True)
    work = ROOT / "out" / f"film_{ep}"
    work.mkdir(parents=True, exist_ok=True)
    # 소리: 목소리 + 잔잔한 배경음 (목소리 나올 때 작아짐)
    from . import sfx
    if (d / "cuts.json").exists() and not (d / "voice" / "amb.flac").exists():  # Three.js 편: 현장 소리 합성
        subprocess.run([sys.executable, str(ROOT / "film" / "three" / "amb.py"), ep], check=True)
    vw = work / "voice.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(d / "voice" / "voice.flac"), str(vw)], check=True)
    ev = [(0.05, "ding")]
    for li, off, kind in sp.get("sfx", []):  # [줄 번호, 그 줄 시작에서 몇 초 뒤, 소리 종류]
        if li < len(tm["lines"]):
            ev.append((max(0.0, tm["lines"][li]["start"] + off), kind))
    mixed = sfx.mix(str(vw), ev, tm["duration"] + 1.2, str(work / "mix.wav"), str(work), amb=(d / "voice" / "amb.flac") if (d / "voice" / "amb.flac").exists() else None)
    shutil.copy(mixed, pub / "audio.wav")
    if frames and Path(frames).is_dir():
        (pub / "3d").symlink_to(Path(frames).resolve())
    counts = {p.name: len(list(p.glob("*.*"))) for p in Path(frames or "/nonexistent").glob("*") if p.is_dir()}
    anc = json.loads((d / "voice" / "anchors.json").read_text()) if (d / "voice" / "anchors.json").exists() else {}
    props = {"timing": tm, "shots": {s["id"]: {"n": counts.get(s["id"], 0), "png": bool(s.get("transparent"))} for s in shots(ep)},
             "anchors": anc, "audio": "film/audio.wav", "style": sp.get("style", "select"), "durationInFrames": int((tm["duration"] + 1.2) * FPS),
             "caps": [l.get("cap", "") for l in sp.get("lines", [])]}
    pj = work / "props.json"
    # 3D 그림이 빠졌으면 올리지 않음 (12/11 조각 실패 상태로 빈 영상이 올라간 일)
    for sh in shots(ep):
        have = props["shots"].get(sh["id"], {}).get("n", 0)
        if have < sh["frames"] * 0.98:
            raise SystemExit(f"[film] 3D 그림 부족: {sh['id']} {have}/{sh['frames']}장 — 렌더가 덜 끝남, 업로드 안 함")
    pj.write_text(json.dumps(props, ensure_ascii=False))
    if only_props:
        return
    comp = "Film-" + ep.replace("_", "-")
    mp4 = work / "video.mp4"
    cmd = ["npx", "remotion", "render", "src/index.ts", comp, str(mp4), "--props", str(pj), "--codec", "h264", "--crf", "16",
           "--concurrency", os.environ.get("RCONC", "4")]
    if os.environ.get("REMOTION_BROWSER"):
        cmd += ["--browser-executable", os.environ["REMOTION_BROWSER"]]
    cmd += ["--log", "verbose"]
    r = subprocess.run(cmd, cwd=RDIR, capture_output=True, text=True, timeout=5400 if sp.get("format") != "long" else 4 * 3600)
    if r.returncode != 0:
        print("\n".join((r.stdout + r.stderr).splitlines()[-40:]))
        raise subprocess.CalledProcessError(r.returncode, "remotion render")
    problems = qa_problems(r.stdout + r.stderr)
    (work / "qa.txt").write_text("\n".join(problems) or "OK", encoding="utf-8")
    if problems:
        print("[film] 화면 검사 실패 — 업로드 안 함:")
        for p_ in problems[:40]:
            print("   ", p_)
        raise SystemExit(f"[film] 화면 검사 {len(problems)}건 (글자 잘림·겹침). 고친 뒤 다시 실행")
    print("[film] 화면 검사 통과 (글자 잘림·겹침 없음)")
    if os.environ.get("AUDIO_CHECK", "on") != "off":
        ap, nw = audio_check(mp4, sp, tm)
        (work / "audio_qa.txt").write_text("\n".join(ap) or "OK", encoding="utf-8")
        if ap:
            print("[film] 소리 검사 실패 — 업로드 안 함:")
            for p_ in ap[:40]:
                print("   ", p_)
            raise SystemExit(f"[film] 소리 검사 {len(ap)}건 (말 잘림·빠짐 의심). 확인 뒤 다시 실행 (오탐이면 film.yml 합치기 단계에 AUDIO_CHECK=off)")
        print(f"[film] 소리 검사 통과 (단어 {nw}개, 모든 줄 끝말까지 들림)")
    # 완성 영상에 실제로 들어간 자막 시각(props)이 목소리와 맞는지 — 어긋나면 업로드 안 함
    _, late = sync_caps(json.loads(pj.read_text())["timing"], caps_, d / "voice" / "voice.flac", fix=False)
    if late:
        print("[film] 자막 시각 검사 실패 — 업로드 안 함:")
        for p_ in late:
            print("   ", p_)
        raise SystemExit(f"[film] 자막 밀림 {len(late)}줄")
    print("[film] 자막 시각 검사 통과 (모든 줄이 목소리와 맞음)")
    thumb = work / "thumb.jpg"
    br = ["--browser-executable", os.environ["REMOTION_BROWSER"]] if os.environ.get("REMOTION_BROWSER") else []
    # 편 전용 썸네일(Thumb-EP)이 있으면 그걸, 없으면 영상 1.5초 장면
    r = subprocess.run(["npx", "remotion", "still", "src/index.ts", "Thumb-" + ep.replace("_", "-"), str(thumb), "--frame", "0", "--props", str(pj),
                        "--image-format", "jpeg", "--jpeg-quality", "92"] + br, cwd=RDIR, timeout=600)
    if r.returncode != 0:
        subprocess.run(["npx", "remotion", "still", "src/index.ts", comp, str(thumb), "--frame", "45", "--props", str(pj),
                        "--image-format", "jpeg"] + br, cwd=RDIR, check=True, timeout=600)
    sheet(mp4, work / "review.jpg")
    from . import intl
    try:
        intl.thumb(ep, frames)  # 영어 썸네일 (Studio 언어 탭에 올림)
    except Exception as e:
        print("[intl] 영어 썸네일 실패:", e)
    if upload:
        from . import youtube
        sp = wait_long_link(ep, sp)
        long_ = sp.get("format") == "long"
        chap = []
        if long_ and sp.get("chapters"):
            for c in sp["chapters"]:
                sec = 0 if c["at"] == 0 else int(tm["lines"][c["at"]]["start"])
                chap.append(f"{sec // 60}:{sec % 60:02d} {c['name']}")
        desc = "\n".join(([sp.get("desc", ""), ""] if sp.get("desc") else []) + (["⏱ 챕터", *chap, ""] if chap else []) +
                         ([] if long_ else [sp["topic"], ""]) + ["📌 출처", *[f"- {u}" for u in sp.get("sources", [])], "",
                          "숫자와 사실은 공개 자료로 확인한 내용이며, 특정 제품의 구매를 권하지 않습니다.", "",
                          " ".join(sp.get("hashtags", []) + ([] if long_ else ["#shorts"]))])
        tags = [t.lstrip("#") for t in sp.get("hashtags", [])] + ["테크", "IT", "테키랩"]
        vid = youtube.upload(str(mp4), {"title": (os.environ.get("TITLE_PREFIX", "") + sp["title"])[:95], "description": desc[:4800], "tags": tags[:20]},
                             privacy=os.environ.get("YT_PRIVACY", "private"), thumbnail=str(thumb), category="28")
        print(f"[film] 업로드 완료: https://youtube.com/{'watch?v=' if sp.get('format') == 'long' else 'shorts/'}{vid} (비공개)")
        (work / "video_id.txt").write_text(str(vid))
        if long_:   # 쇼츠들이 기다리는 롱폼 영상 번호를 가지로 알림
            try:
                env = dict(os.environ, GIT_AUTHOR_NAME="tech-bot", GIT_AUTHOR_EMAIL="tech-bot@users.noreply.github.com",
                           GIT_COMMITTER_NAME="tech-bot", GIT_COMMITTER_EMAIL="tech-bot@users.noreply.github.com")
                b = subprocess.run(["git", "hash-object", "-w", str(work / "video_id.txt")], capture_output=True, text=True, cwd=ROOT, check=True).stdout.strip()
                t = subprocess.run(["git", "mktree"], input=f"100644 blob {b}\tvideo_id.txt\n", capture_output=True, text=True, cwd=ROOT, check=True).stdout.strip()
                c = subprocess.run(["git", "commit-tree", t, "-m", f"long video id {ep}"], capture_output=True, text=True, cwd=ROOT, check=True, env=env).stdout.strip()
                subprocess.run(["git", "push", "-qf", "origin", f"{c}:refs/heads/film-id-{ep}"], cwd=ROOT, check=True)
                print(f"[film] 롱폼 번호 알림: film-id-{ep}")
            except Exception as e:
                print("[film] 롱폼 번호 알림 실패:", e)
        try:
            intl.apply(ep, vid)  # 영어 제목·설명 + 한국어·영어 자막
        except Exception as e:
            print("[intl] 영어 정보·자막 실패:", e)


def sheet(video, path, n=24, per_row=6):
    from PIL import Image
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(video)]).decode())
    tmp = Path(path).parent / "_sh"
    tmp.mkdir(exist_ok=True)
    ims = []
    for i in range(n):
        fp = tmp / f"{i:02d}.jpg"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{dur * (i + 0.5) / n:.2f}", "-i", str(video), "-frames:v", "1",
                        "-vf", "scale=270:-1", str(fp)], check=True)
        ims.append(Image.open(fp).convert("RGB"))
    w, h = ims[0].size
    out = Image.new("RGB", (w * per_row, h * ((n + per_row - 1) // per_row)))
    for i, im in enumerate(ims):
        out.paste(im, ((i % per_row) * w, (i // per_row) * h))
    out.save(path, quality=85)


if __name__ == "__main__":
    cmd, ep = sys.argv[1], sys.argv[2]
    arg = lambda k, d=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
    if cmd == "voice":
        voice(ep)
    elif cmd == "plan":
        redo = arg("--redo", "")
        if redo:   # 예전 실행에서 실패한 조각만 SUB 개로 다시 나눠 그리기: "k.j" 목록
            sub = int(arg("--sub", 1))
            out = []
            for k in redo.split(","):
                k = k.strip()
                if not k:
                    continue
                if "." in k:          # "6.3" = 조각 6 의 4등분 중 3번만 (그 조각 하나만 빠졌을 때)
                    out.append(k)
                else:
                    out += [f"{int(k)}.{j}" for j in range(sub)]
            print(json.dumps(out))
        else:
            print(json.dumps(list(range(len(plan(ep, int(sys.argv[3])))))))
    elif cmd == "render":
        render(ep, sys.argv[3], arg("--chunk", "0/1"), int(arg("--res", 100)), int(arg("--samples", 0)) or None, sub=arg("--sub", "0/1"))
    elif cmd == "realign":
        realign(ep)
    elif cmd == "anchors":
        anchors(ep)
    elif cmd == "final":
        final(ep, sys.argv[3] if len(sys.argv) > 3 and not sys.argv[3].startswith("--") else None, "--upload" in sys.argv)
