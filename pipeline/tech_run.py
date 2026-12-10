"""테크 쇼츠 한 편 만들기.

python -m pipeline.tech_run --slot am|noon|pm [--date YYYY-MM-DD] [--no-upload] [--scheduled]
주제 조사·대본(Claude) → 형식 검사 → 사실 공격 검사 → 음성·화면(글자 잘림 검사) → 업로드(비공개)
"""
import argparse
import json
import os
import subprocess
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from . import buzz, claude_cli, factcheck, tech_render, tech_verify, youtube
from .remotion_util import TextOverflow

ROOT = Path(__file__).resolve().parents[1]
KST = timezone(timedelta(hours=9))
HIST = ROOT / "history" / "tech_uploads.jsonl"
VOICE, RATE = "ko-KR-HyunsuMultilingualNeural", "+20%"
SLOTS = {
    "am": ((8, 0), "아침 8시", "휴대폰 속 원리 (가장 우선): 최신 폰 화면·카메라·칩·배터리·충전·발열·지문·얼굴 인식·통신·키보드 등. 최근 출시·발표된 폰 기능과 엮으면 더 좋다"),
    "noon": ((12, 30), "점심 12시 반", "그래픽카드·PC 부품 원리 (가장 우선): 그래픽카드가 하는 일, GPU 칩·메모리·쿨러·전력, CPU·SSD·램, 게임 그래픽, AI 가 그래픽카드를 쓰는 이유 등. 최근 출시·가격 소식과 엮으면 더 좋다"),
    "life": ((17, 30), "저녁 5시 반", "일상 속 재미난 테크 궁금증: 교통카드는 왜 지갑째 찍어도 될까, 노이즈 캔슬링, 전자레인지, 엘리베이터, 셀프 계산대, 편의점 바코드, 와이파이 비번, 배달앱 도착 시간, 카톡 1 사라지는 원리, 에어컨·냉장고, 자동문 등 퇴근길에 '오 그렇구나' 하는 소재"),
    "pm": ((20, 0), "저녁 8시", "노트북·태블릿 원리 또는 AI 원리: 노트북 발열·배터리·화면·칩, 챗봇이 답하는 법, AI 사진 등. 노트북·기기 쪽을 우선"),
}
WEEK = "월화수목금토일"
MAX_LATE_MIN = 120


def history():
    if not HIST.exists():
        return []
    return [json.loads(x) for x in HIST.read_text(encoding="utf-8").splitlines() if x.strip()]


def previous(day, days=7):
    rows = [h for h in history() if h.get("date", "") >= (day - timedelta(days=days)).isoformat()]
    return "\n".join(f"- {h['date']} {h.get('title', '')} ({h.get('topic', '')}) [방식: {h.get('format', '분해→확대→원리')}]" for h in rows) or "(없음)"


FORMAT_GUIDE = {
    "상황극": "실제 생활 한 장면을 시간 순서로 따라간다 (\"편의점에서 카드를 대는 순간, 0.1초 동안 벌어지는 일\"). 실사 영상·사진이 많이 나온다.",
    "오해깨기": "흔한 믿음 3개를 하나씩 깨며 진짜 원리를 보여 준다. 믿음마다 icon x → 진짜는 icon check.",
    "대결": "A와 B를 붙여 3라운드로 승부. 라운드마다 photo2 로 이미지 비교, 마지막에 승자 발표.",
    "숫자추적": "놀라운 숫자 하나를 끝까지 풀어 간다. 숫자가 처음·중간·끝에 다시 나온다.",
    "만약에": "\"이게 없다면?\"에서 출발해 하나씩 빼 보며 왜 필요한지 보여 준다.",
    "순위": "\"○○ 속 신기한 것 TOP 3\"를 3위부터 1위까지. 순위마다 chapter 를 붙인다.",
    "역사": "옛날 방식 → 지금 방식으로 어떻게 바뀌었나 (photo2 로 옛날과 지금 비교, 연도가 나온다).",
    "조립": "빈 껍데기에서 부품을 하나씩 넣으며 기기를 완성해 간다 (\"이어폰을 처음부터 만들어 보면\"). 부품 하나 = 단계 하나, x_build 를 꼭 쓴다. 마지막에 다 넣으면 왜 이렇게 작동하는지 정리.",
    "1인칭": "기기 속 부품 하나가 직접 자기 일을 말한다 (\"저는 이어폰 속 마이크입니다. 1초에 수만 번 소리를 듣죠.\"). 존댓말 1인칭, 처음부터 끝까지 그 부품의 시점.",
    "퀴즈": "처음에 문제를 낸다 (\"이어폰이 소음을 지우는 데 걸리는 시간은? 1초, 0.1초, 0.0001초\"). 보기마다 힌트를 주고, 중간쯤 정답 공개 후 왜 그런지 원리.",
    "슬로모션": "눈 깜빡할 사이(1초 이하)에 벌어지는 일을 아주 느리게 늘려 단계별로 보여 준다 (\"버튼을 누른 뒤 0.03초\" → \"0.06초\"...). 시간 표시가 계속 나온다.",
}
LOOKS = ["classic", "editorial", "chapter"]
LOOK_GUIDE = {
    "classic": "진행자 로봇 '테키'가 왼쪽 아래에 나오고, 위쪽 자막의 핵심어에 파란 상자.",
    "editorial": "진행자 없음. 위쪽 자막은 지금 말하는 단어만 흰 글씨+선택 상자, 아래쪽엔 편집 프로그램처럼 장면 칸·목소리 파형·단어가 흐르는 타임라인. 화면 가운데(세로 350~1300)에 그림이 집중된다.",
    "chapter": "진행자 없음. 위에 진행 막대(01/05), 왼쪽 아래에 '① 단계 이름' 배지. **scenes 4~6곳에 \"chapter\": \"단계 이름(8자 이내)\" 와 \"sub\": \"짧은 기술 메모(20자 이내, 예: '부품 6개 · 무게 5g', '0.00003초 안에')\" 를 넣어** 영상을 4~6단계로 나눈다 (첫 장면에도 하나).",
}


def _recent_specs(n=3):
    d = ROOT / "scripts" / "tech"
    fs = sorted(d.glob("*.json"), key=lambda x: (x.stem.split("_")[0], ["am", "noon", "life", "pm"].index(x.stem.split("_")[1]) if x.stem.split("_")[1] in ("am", "noon", "life", "pm") else 9))
    out = []
    for f in fs[-n:]:
        try:
            out.append(json.loads(f.read_text(encoding="utf-8")))
        except Exception:
            pass
    return out


def recent_visuals(n=3):
    """최근 n편에서 반복된 장면 모양 → {모양: 횟수}"""
    from collections import Counter
    c = Counter()
    for sp in _recent_specs(n):
        for sc in sp.get("scenes", []):
            sig = tech_verify.signature(sc)
            if sig:
                c[sig] += 1
    return dict(c)


def pick_style(day, slot):
    """이야기 방식·화면 스타일을 코드가 고른다: 최근 편과 겹치지 않게 돌림."""
    import random
    rnd = random.Random(f"{day.isoformat()}-{slot}")
    hist = history()
    recent_f = [h.get("format", "") for h in hist[-4:]]
    fmts = [f for f in FORMAT_GUIDE if f not in recent_f]
    fmt = rnd.choice(fmts or list(FORMAT_GUIDE))
    last_look = next((h.get("look") for h in reversed(hist) if h.get("look")), None)
    looks = [x for x in LOOKS if x != last_look]
    look = "chapter" if fmt in ("조립", "순위") and last_look != "chapter" else rnd.choice(looks)
    return fmt, look


def style_block(fmt, look):
    rv = recent_visuals()
    heavy = sorted(((k, v) for k, v in rv.items() if v >= 2), key=lambda x: -x[1])
    rep = ", ".join(f"{k} {v}번" for k, v in heavy) or "(없음)"
    return (f"\n## 이번 편 방식 (코드가 정함, 꼭 따름)\n"
            f"- **이야기 방식(format) = \"{fmt}\"**: {FORMAT_GUIDE[fmt]}\n"
            f"- **화면 스타일(look) = \"{look}\"**: {LOOK_GUIDE[look]}\n"
            f"- 최근 3편에서 이미 여러 번 쓴 장면: {rep}\n"
            f"  → 시청자가 \"또 그 화면이네\" 하지 않게 **이 장면들은 이번 편에 각각 1번 이하**. 대신 이번 주제에만 맞는 장면 "
            f"(x_build 조립 단계, 주제 물체의 x_explode, 원리 그림, 실사 영상)을 쓴다.\n")


def already_uploaded(day, slot):
    try:
        subprocess.run(["git", "fetch", "-q", "--depth=1", "origin", "main"], cwd=ROOT, check=True, timeout=60)
        text = subprocess.run(["git", "show", "origin/main:history/tech_uploads.jsonl"], cwd=ROOT,
                              capture_output=True, text=True, timeout=30).stdout
    except Exception:
        text = HIST.read_text(encoding="utf-8") if HIST.exists() else ""
    return any((r := json.loads(x)).get("date") == day and r.get("slot") == slot and r.get("video_id")
               for x in text.splitlines() if x.strip())


def topic_ideas(slot):
    """prompts/topic_ideas.md 에서 이 시간대 태그가 붙은 후보만 골라 프롬프트에 붙인다."""
    p = ROOT / "prompts" / "topic_ideas.md"
    if not p.exists():
        return ""
    rows = [x.split("]", 1)[1].strip() for x in p.read_text(encoding="utf-8").splitlines()
            if x.startswith(f"[{slot}]")]
    if not rows:
        return ""
    return ("\n## 주제 후보 (사용자가 좋다고 한 주제. 시간대 방향의 생활 원리 주제와 이 후보 중 더 끌리는 쪽을 고른다."
            " 최근에 다룬 것과 겹치면 건너뛴다. 제목은 더 끌리게 다듬어도 된다)\n" + "\n".join(f"- {r}" for r in rows) + "\n")


def write(day, slot, out, errors=None, spec=None, tag=""):
    (_, label, guide) = SLOTS[slot]
    tmpl = (ROOT / "prompts" / "tech_script.md").read_text(encoding="utf-8")
    fix = ""
    if errors:
        fix = ("\n## 고쳐야 할 점 (아래 이전 대본을 이대로 고쳐서 다시 출력)\n" + "\n".join(f"- {e}" for e in errors)
               + "\n\n## 이전 대본\n" + json.dumps(spec, ensure_ascii=False))
    prompt = tmpl.format(date=day.isoformat(), weekday=WEEK[day.weekday()], slot_label=label, slot_guide=guide,
                         previous=previous(day), fix=fix)
    fmt, look = pick_style(day, slot)
    prompt += style_block(fmt, look)
    if not errors:
        prompt += topic_ideas(slot)
    try:
        b = buzz.collect() if not errors else None
        if b:
            prompt += ("\n## 참고: 해외 테크 커뮤니티 최근 반응 (주제 고르기 참고용, 사실 확인은 따로)\n"
                       "<overseas_buzz>\n" + b + "\n</overseas_buzz>\n")
    except Exception as e:
        print(f"[buzz] 건너뜀: {e}")
    text = claude_cli.call_claude(prompt, log_path=f"{out}/claude{tag}.log", max_turns=30)
    return claude_cli.extract_json(text)


def make_script(day, slot, out):
    errors, spec, fc_runs = None, None, 0
    for attempt in (1, 2, 3):
        try:
            spec = write(day, slot, out, errors, spec, tag=f"_{attempt}")
        except ValueError as e:
            errors = [f"JSON 형식 오류: {e}"]
            continue
        fmt, look = pick_style(day, slot)
        spec["format"], spec["look"] = fmt, look  # 코드가 정한 방식·스타일로 고정
        json.dump(spec, open(f"{out}/script_{attempt}.json", "w"), ensure_ascii=False, indent=1)
        errors = tech_verify.check(spec, recent=recent_visuals())
        print(f"[verify] {attempt}차 형식 검사: 문제 {len(errors)}개", *[f"\n   - {e}" for e in errors])
        hard = [e for e in errors if not e.startswith("SOFT")]
        if hard or (errors and attempt < 3):
            continue
        errors = None  # 3차까지 말투·길이(SOFT)만 남으면 통과
        if not factcheck.enabled():
            return spec
        fc = factcheck.review(spec, day.isoformat(), log_path=f"{out}/factcheck_{attempt}.log")
        fc_runs += 1
        if fc is None or (not fc["busted"] and not fc["shaky"]):
            return spec
        if not fc["busted"] and (fc_runs >= 2 or attempt == 3):
            return spec
        errors = factcheck.as_errors(fc, include_shaky=fc_runs == 1)
    raise SystemExit("대본이 검사를 통과하지 못해 중단합니다:\n" + "\n".join(errors or []))


def meta(spec):
    tags = [t.lstrip("#") for t in spec.get("hashtags", [])][:12] + ["테크", "IT", "테키랩"]
    desc = "\n".join([
        spec.get("topic", spec["title"]),
        "",
        "📌 출처",
        *[f"- {u}" for u in spec.get("sources", [])[:6]],
        "",
        "숫자와 사실은 공식 발표·기사로 확인한 내용이며, 특정 제품의 구매를 권하지 않습니다.",
        *(["실사 사진·영상 일부: Pixabay (pixabay.com)"] if any(m.get("credit") == "Pixabay" for m in spec.get("media", []))
          or any(x.get("type") == "video" for x in spec.get("scenes", [])) and not spec.get("media") else []),
        *[f"사진: {m['credit']} {m.get('page', '')}".strip() for m in spec.get("media", []) if str(m.get("id", "")).startswith("openverse:")],
        "",
        " ".join(spec.get("hashtags", [])[:8] + ["#shorts"]),
    ])
    return {"title": spec["title"][:95], "description": desc[:4800], "tags": list(dict.fromkeys(tags))[:20]}


def out_dir(day, slot):
    return str(ROOT / "out" / f"tech_{day.isoformat()}_{slot}")


def stage_prep(day, slot, out, reuse=False):
    """대본 → 음성 → 3D 라벨 위치 → 글자 검사(3D 그림 없이). 통과하면 out/ 에 props.json 등이 남는다."""
    saved = ROOT / "scripts" / "tech" / f"{day.isoformat()}_{slot}.json"
    if reuse and saved.exists():  # 이미 검사를 통과한 대본으로 화면만 다시 만들기
        spec = json.load(open(saved))
        print(f"[reuse] {saved.name} 대본을 다시 씁니다")
    else:
        spec = make_script(day, slot, out)
    spec["voice"], spec["rate"] = VOICE, RATE
    for rnd in (1, 2):
        json.dump(spec, open(f"{out}/script.json", "w"), ensure_ascii=False, indent=1)
        try:
            tech_render.prepare(spec, out)
            tech_render.compose(out, f"{out}/draft.mp4")
            return spec
        except TextOverflow as e:
            print(f"[qa] 화면 글자 문제 {len(e.problems)}건:", *e.problems, sep="\n   - ")
            if rnd == 2:
                raise SystemExit("화면 글자 문제가 고쳐지지 않아 중단합니다")
            errs = [f"화면 글자 문제: {p} → 이 문구를 더 짧게" for p in e.problems]
            keep = (spec.get("format"), spec.get("look"))
            spec = write(day, slot, out, errs, spec, tag="_fix")
            spec["format"], spec["look"] = keep
            spec["voice"], spec["rate"] = VOICE, RATE


def stage_final(day, slot, out, frames, upload, compose=True):
    spec = json.load(open(f"{out}/script.json"))
    video, thumb = f"{out}/video.mp4", f"{out}/thumb.jpg"
    if compose:
        tech_render.compose(out, video, thumb=thumb, frames=frames)
        review_sheet(video, f"{out}/review.jpg")
    vid = None
    if upload:
        vid = youtube.upload(video, meta(spec), privacy=os.environ.get("YT_PRIVACY", "private"), thumbnail=thumb, category="28")
    rec = {"date": day.isoformat(), "slot": slot, "title": spec["title"], "topic": spec.get("topic", ""),
           "format": spec.get("format", ""), "look": spec.get("look", ""), "video_id": vid}
    if vid:
        HIST.parent.mkdir(exist_ok=True)
        with open(HIST, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    sd = ROOT / "scripts" / "tech"
    sd.mkdir(parents=True, exist_ok=True)
    json.dump(spec, open(sd / f"{day.isoformat()}_{slot}.json", "w"), ensure_ascii=False, indent=1)
    print(f"[done] {rec}")


def review_sheet(video, path, per_row=6):
    """장면마다 2장씩 뽑아 한 장에 모은 확인용 그림."""
    try:
        from PIL import Image
        props = json.load(open(Path(video).parent / "props.json"))
        ts = []
        for sc in props["scenes"]:
            d = sc["end"] - sc["start"]
            ts += [sc["start"] + d * 0.4, sc["start"] + d * 0.9]
        tmp = Path(video).parent / "_rv"
        tmp.mkdir(exist_ok=True)
        ims = []
        for i, t in enumerate(ts):
            fp = tmp / f"{i:03d}.jpg"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", video, "-frames:v", "1",
                            "-vf", "scale=270:-1", str(fp)], check=True)
            ims.append(Image.open(fp).convert("RGB"))
        w, h = ims[0].size
        rows = (len(ims) + per_row - 1) // per_row
        sheet = Image.new("RGB", (w * per_row, h * rows))
        for i, im in enumerate(ims):
            sheet.paste(im, ((i % per_row) * w, (i // per_row) * h))
        sheet.save(path, quality=80)
    except Exception as e:  # 확인용이라 실패해도 진행
        print("[review] 확인용 그림 실패:", e)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slot", required=True, choices=list(SLOTS))
    ap.add_argument("--date")
    ap.add_argument("--no-upload", action="store_true")
    ap.add_argument("--scheduled", action="store_true")
    ap.add_argument("--stage", choices=["all", "prep", "final", "upload"], default="all")
    ap.add_argument("--frames", help="3D 그림 폴더 (final 단계)")
    ap.add_argument("--reuse", action="store_true", help="저장된 대본으로 다시 만들기")
    a = ap.parse_args()

    if a.scheduled and a.stage != "final":
        now = datetime.now(KST)
        hh, mm = SLOTS[a.slot][0]
        planned = now.replace(hour=hh, minute=mm, second=0, microsecond=0)
        late = (now - planned).total_seconds() / 60
        if late > MAX_LATE_MIN:
            print(f"[skip] {a.slot} 편이 {late:.0f}분 늦어 건너뜁니다")
            return
        a.date = planned.date().isoformat()
        if already_uploaded(a.date, a.slot):
            print(f"[skip] {a.date} {a.slot} 편은 이미 올라갔습니다")
            return

    day = date.fromisoformat(a.date) if a.date else datetime.now(KST).date()
    out = out_dir(day, a.slot)
    os.makedirs(out, exist_ok=True)
    print(f"=== 테크 {day} {a.slot} ({a.stage}) ===")
    if a.stage in ("all", "prep"):
        stage_prep(day, a.slot, out, reuse=a.reuse)
        Path(out, "READY").write_text(day.isoformat())
    if a.stage == "all":
        frames = None
        if tech_render.has3d(json.load(open(f"{out}/props.json"))):
            frames = f"{out}/b3d"
            subprocess.run([sys.executable, "-m", "pipeline.b3d.run", "render", f"{out}/props.json", frames], cwd=ROOT, check=True)
        stage_final(day, a.slot, out, frames, not a.no_upload)
    elif a.stage == "final":
        stage_final(day, a.slot, out, a.frames, not a.no_upload)
    elif a.stage == "upload":  # 이미 만든 video.mp4 를 올리기만
        stage_final(day, a.slot, out, None, True, compose=False)


if __name__ == "__main__":
    main()
