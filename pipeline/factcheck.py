"""사실 공격 검사 (crash-out 방식).

대본을 다 쓴 뒤, 대본의 핵심 주장(사건·원인·날짜·누가 무엇을 했는지·제품 사실)을 하나씩 뽑아
'틀렸다는 증거'를 찾아 공격한다. 살아남은 것만 내보낸다.
- SURVIVED: 공격했는데 버팀 (근거 URL)
- SHAKY: 확인 불가 → 빼거나 '~로 알려졌다/전망'처럼 단정하지 않게
- BUSTED: 틀림 → 고치거나 삭제
숫자(시세·등락률)는 verify.py 가 데이터로 따로 검사하므로 여기서는 공격하지 않는다.

단독 실행: python -m pipeline.factcheck 대본.json   (BUSTED 가 있으면 종료 코드 1)
"""
import json
import os
import re
import sys

PROMPT = """너는 사실 검증 담당이다. 아래 한국어 쇼츠 대본이 틀렸다는 걸 증명하는 게 네 유일한 목표다.

## 방법
1. 대본에서 '핵심 주장'을 뽑는다: 사건, 원인·이유, 날짜·시기, 누가 무엇을 말했고 했는지, 제품·회사 사실, 비교("처음", "최대", "없다").
   - 제외: [데이터] 시세·지수·등락률·거래대금 숫자 (따로 검사됨), 감탄·비유·인사 같은 말맛 표현.
   - 최대 8개, 영상이 그 주장에 기대는 정도가 큰 것부터.
2. 각 주장을 WebSearch / WebFetch 로 공격한다. 맞다는 근거가 아니라 **틀렸다는 근거**를 찾는다.
   중요한 주장은 서로 다른 출처 두 곳 이상으로 본다. 기사 날짜도 확인한다(오래된 기사로 지금 일을 말하면 BUSTED).
3. 판정:
   - SURVIVED: 공격했는데 버팀. 근거 URL 하나.
   - SHAKY: 맞는지 틀린지 확인 못 함 (출처 없음, 출처끼리 엇갈림, 소문·전망을 사실처럼 말함).
   - BUSTED: 틀렸다는 근거가 있음 (사실과 다름, 과장, 날짜 틀림, 범위를 넓혀 말함 예: '중급 신제품이 있는데 신제품 0개').
4. SHAKY·BUSTED 는 고칠 문장을 한국어로 제안한다 (짧게, 대본 말투로). 고칠 수 없으면 "삭제".

## 출력 (JSON 만, 다른 말 없이)
{{"claims": [{{"claim": "대본 속 주장 요약", "verdict": "SURVIVED|SHAKY|BUSTED", "why": "한 줄 근거", "url": "근거 URL", "fix": "고친 문장 또는 삭제 (SURVIVED 는 빈 문자열)"}}]}}

## 참고: 오늘 날짜 {today}

## 대본
{script}
"""


def _texts(script):
    out = []
    up = script.get("upload") or {}
    if up.get("title") or script.get("title"):
        out.append(("제목", up.get("title") or script.get("title")))
    for i, sc in enumerate(script.get("scenes", [])):
        v = sc.get("visual") or sc.get("v") or {}
        for k in ("band", "headline", "punch", "kicker", "title", "teaser"):
            if isinstance(v.get(k), str) and v.get(k):
                out.append((f"{i + 1}장면 화면", v[k]))
        for ln in sc.get("lines", []):
            # 주식 대본은 tts 가 온전한 문장, 테크 대본은 tts 가 발음용이라 자막(cap)이 원문
            t = ln.get("tts") if "upload" in script else (ln.get("cap") or ln.get("tts"))
            out.append((f"{i + 1}장면", (t or "").replace("*", "")))
        if sc.get("note"):
            out.append((f"{i + 1}장면 출처표시", sc["note"]))
    return out


def review(script, today, log_path=None):
    """→ {"busted": [...], "shaky": [...], "survived": n} 또는 검사 실패 시 None (영상 제작은 계속)."""
    from . import claude_cli
    body = "\n".join(f"[{w}] {t}" for w, t in _texts(script))
    try:
        text = claude_cli.call_claude(PROMPT.format(today=today, script=body), log_path=log_path)
        m = re.search(r"\{.*\}", text, re.S)
        claims = json.loads(m.group(0))["claims"]
    except Exception as e:
        print(f"[factcheck] 검사 실패 → 건너뜀: {str(e)[:200]}")
        return None
    res = {"busted": [c for c in claims if c.get("verdict") == "BUSTED"],
           "shaky": [c for c in claims if c.get("verdict") == "SHAKY"],
           "survived": sum(1 for c in claims if c.get("verdict") == "SURVIVED")}
    print(f"[factcheck] 주장 {len(claims)}개: 통과 {res['survived']} · 불확실 {len(res['shaky'])} · 틀림 {len(res['busted'])}")
    for c in res["busted"] + res["shaky"]:
        print(f"   - {c.get('verdict')}: {c.get('claim')} | {c.get('why')} | → {c.get('fix')} ({c.get('url', '')})")
    return res


def as_errors(res, include_shaky=True):
    errs = [f"사실 검사 BUSTED: '{c.get('claim')}' — {c.get('why')} → 이렇게 고칠 것: {c.get('fix')}" for c in res["busted"]]
    if include_shaky:
        errs += [f"사실 검사 SHAKY(확인 안 됨): '{c.get('claim')}' — {c.get('why')} → 빼거나 단정하지 않게: {c.get('fix')}"
                 for c in res["shaky"]]
    return errs


def enabled():
    return os.environ.get("FACT_CHECK", "on").lower() not in ("off", "0", "false")


if __name__ == "__main__":
    from datetime import date
    spec = json.load(open(sys.argv[1], encoding="utf-8"))
    r = review(spec, date.today().isoformat())
    sys.exit(1 if r and r["busted"] else 0)
