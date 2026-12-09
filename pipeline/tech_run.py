"""테크 쇼츠 한 편 만들기.

python -m pipeline.tech_run --slot am|noon|pm [--date YYYY-MM-DD] [--no-upload] [--scheduled]
주제 조사·대본(Claude) → 형식 검사 → 사실 공격 검사 → 음성·화면(글자 잘림 검사) → 업로드(비공개)
"""
import argparse
import json
import os
import subprocess
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from . import buzz, claude_cli, factcheck, tech_render, tech_verify, youtube
from .remotion_util import TextOverflow

ROOT = Path(__file__).resolve().parents[1]
KST = timezone(timedelta(hours=9))
HIST = ROOT / "history" / "tech_uploads.jsonl"
VOICE, RATE = "ko-KR-SunHiNeural", "+8%"
SLOTS = {
    "am": ((8, 0), "아침 8시", "출근길: 오늘 가장 큰 테크 뉴스 하나를 해부 (발표·출시·가격 변화)"),
    "noon": ((12, 30), "점심 12시 반", "기기 해부: 스마트폰·PC 부품·노트북·웨어러블 중 하나의 속을 뜯어보기 (스펙의 의미, 전작 대비)"),
    "pm": ((20, 0), "저녁 8시", "AI·서비스·생활 테크 또는 A vs B 비교 (실제로 뭘 할 수 있는지, 얼마인지)"),
}
WEEK = "월화수목금토일"
MAX_LATE_MIN = 120


def history():
    if not HIST.exists():
        return []
    return [json.loads(x) for x in HIST.read_text(encoding="utf-8").splitlines() if x.strip()]


def previous(day, days=7):
    rows = [h for h in history() if h.get("date", "") >= (day - timedelta(days=days)).isoformat()]
    return "\n".join(f"- {h['date']} {h.get('title', '')} ({h.get('topic', '')})" for h in rows) or "(없음)"


def already_uploaded(day, slot):
    try:
        subprocess.run(["git", "fetch", "-q", "--depth=1", "origin", "main"], cwd=ROOT, check=True, timeout=60)
        text = subprocess.run(["git", "show", "origin/main:history/tech_uploads.jsonl"], cwd=ROOT,
                              capture_output=True, text=True, timeout=30).stdout
    except Exception:
        text = HIST.read_text(encoding="utf-8") if HIST.exists() else ""
    return any((r := json.loads(x)).get("date") == day and r.get("slot") == slot and r.get("video_id")
               for x in text.splitlines() if x.strip())


def write(day, slot, out, errors=None, spec=None, tag=""):
    (_, label, guide) = SLOTS[slot]
    tmpl = (ROOT / "prompts" / "tech_script.md").read_text(encoding="utf-8")
    fix = ""
    if errors:
        fix = ("\n## 고쳐야 할 점 (아래 이전 대본을 이대로 고쳐서 다시 출력)\n" + "\n".join(f"- {e}" for e in errors)
               + "\n\n## 이전 대본\n" + json.dumps(spec, ensure_ascii=False))
    prompt = tmpl.format(date=day.isoformat(), weekday=WEEK[day.weekday()], slot_label=label, slot_guide=guide,
                         previous=previous(day), fix=fix)
    try:
        b = buzz.collect() if not errors else None
        if b:
            prompt += ("\n## 참고: 해외 테크 커뮤니티 최근 반응 (주제 고르기 참고용, 사실 확인은 따로)\n"
                       "<overseas_buzz>\n" + b + "\n</overseas_buzz>\n")
    except Exception as e:
        print(f"[buzz] 건너뜀: {e}")
    text = claude_cli.call_claude(prompt, log_path=f"{out}/claude{tag}.log")
    return claude_cli.extract_json(text)


def make_script(day, slot, out):
    errors, spec, fc_runs = None, None, 0
    for attempt in (1, 2, 3):
        try:
            spec = write(day, slot, out, errors, spec, tag=f"_{attempt}")
        except ValueError as e:
            errors = [f"JSON 형식 오류: {e}"]
            continue
        json.dump(spec, open(f"{out}/script_{attempt}.json", "w"), ensure_ascii=False, indent=1)
        errors = tech_verify.check(spec)
        print(f"[verify] {attempt}차 형식 검사: 문제 {len(errors)}개", *[f"\n   - {e}" for e in errors])
        if errors:
            continue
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
    tags = [t.lstrip("#") for t in spec.get("hashtags", [])][:12] + ["테크", "IT", "테키의테크해부"]
    desc = "\n".join([
        spec.get("topic", spec["title"]),
        "",
        "📌 출처",
        *[f"- {u}" for u in spec.get("sources", [])[:6]],
        "",
        "숫자와 사실은 공식 발표·기사로 확인한 내용이며, 특정 제품의 구매를 권하지 않습니다.",
        "",
        " ".join(spec.get("hashtags", [])[:8] + ["#shorts"]),
    ])
    return {"title": spec["title"][:95], "description": desc[:4800], "tags": list(dict.fromkeys(tags))[:20]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slot", required=True, choices=list(SLOTS))
    ap.add_argument("--date")
    ap.add_argument("--no-upload", action="store_true")
    ap.add_argument("--scheduled", action="store_true")
    a = ap.parse_args()

    if a.scheduled:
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
    out = str(ROOT / "out" / f"tech_{day.isoformat()}_{a.slot}")
    os.makedirs(out, exist_ok=True)
    print(f"=== 테크 {day} {a.slot} ===")
    spec = make_script(day, a.slot, out)
    spec["voice"], spec["rate"] = VOICE, RATE
    video, thumb = f"{out}/video.mp4", f"{out}/thumb.jpg"
    for rnd in (1, 2):
        json.dump(spec, open(f"{out}/script.json", "w"), ensure_ascii=False, indent=1)
        try:
            tech_render.render(spec, video, out, thumb=thumb)
            break
        except TextOverflow as e:
            print(f"[qa] 화면 글자 문제 {len(e.problems)}건:", *e.problems, sep="\n   - ")
            if rnd == 2:
                raise SystemExit("화면 글자 문제가 고쳐지지 않아 중단합니다")
            errs = [f"화면 글자 문제: {p} → 이 문구를 더 짧게" for p in e.problems]
            spec = write(day, a.slot, out, errs, spec, tag="_fix")
            spec["voice"], spec["rate"] = VOICE, RATE

    vid = None
    if not a.no_upload:
        vid = youtube.upload(video, meta(spec), privacy=os.environ.get("YT_PRIVACY", "private"), thumbnail=thumb, category="28")
    rec = {"date": day.isoformat(), "slot": a.slot, "title": spec["title"], "topic": spec.get("topic", ""), "video_id": vid}
    if vid:
        HIST.parent.mkdir(exist_ok=True)
        with open(HIST, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    sd = ROOT / "scripts" / "tech"
    sd.mkdir(parents=True, exist_ok=True)
    json.dump(spec, open(sd / f"{day.isoformat()}_{a.slot}.json", "w"), ensure_ascii=False, indent=1)
    print(f"[done] {rec}")


if __name__ == "__main__":
    main()
