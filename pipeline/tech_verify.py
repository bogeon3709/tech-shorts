"""테크 대본(JSON) 형식 검사. 사실은 factcheck.py, 화면 잘림은 tech_render 의 QAScan 이 따로 본다."""
import re

TYPES = {"hero", "device", "stats", "bars", "compare2", "flow", "timeline2", "grid", "quote", "summary"}
POSES = {"point", "open", "think", "wow"}
KINDS = {"phone", "chip", "gpu", "laptop", "watch", "headset", "ai", "box"}
BANNED = ["사세요", "사야 해", "무조건 사", "꼭 사", "투자하세요", "구독", "좋아요 눌러"]
OPENING_BAN = ["안녕하세요", "여러분 안녕", "오늘은 ", "테키입니다"]


def _num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def check(spec):
    e = []
    sc = spec.get("scenes") or []
    if not isinstance(spec.get("title"), str) or not spec["title"].strip():
        e.append("title 없음")
    elif len(spec["title"]) > 60:
        e.append(f"제목이 너무 김 ({len(spec['title'])}자, 40자 안팎으로)")
    src = [s for s in spec.get("sources") or [] if isinstance(s, str) and s.startswith("http")]
    if not src:
        e.append("sources 에 출처 URL 이 없음")
    if not 6 <= len(sc) <= 10:
        e.append(f"장면 수 {len(sc)}개 (6~9개로)")
    types = [s.get("type") for s in sc]
    if len(set(types)) < 4:
        e.append("장면 종류가 4가지 미만")
    for i in range(1, len(types)):
        if types[i] == types[i - 1]:
            e.append(f"{i + 1}장면: 같은 종류({types[i]})를 연달아 씀")
    total = 0
    for i, s in enumerate(sc, 1):
        t, v = s.get("type"), s.get("v") or {}
        if t not in TYPES:
            e.append(f"{i}장면: 모르는 type '{t}'")
            continue
        if s.get("pose") not in POSES:
            e.append(f"{i}장면: pose 는 {sorted(POSES)} 중 하나")
        lines = s.get("lines") or []
        if not 1 <= len(lines) <= 4:
            e.append(f"{i}장면: 대사 {len(lines)}줄 (1~4줄)")
        for ln in lines:
            cap, tts = str(ln.get("cap", "")), str(ln.get("tts", ""))
            if len(cap.replace("*", "")) > 24:
                e.append(f"{i}장면 자막이 김 ({len(cap.replace('*', ''))}자): {cap}")
            if cap.count("*") > 2:
                e.append(f"{i}장면 자막 강조(*)가 2개 넘음: {cap}")
            if len(tts) > 45:
                e.append(f"{i}장면 tts 가 김 ({len(tts)}자): {tts}")
            if re.search(r"[A-Za-z0-9%$]", tts):
                e.append(f"{i}장면 tts 에 영어·숫자·기호가 있음 (한글 발음으로): {tts}")
            if any(b in tts or b in cap for b in BANNED):
                e.append(f"{i}장면 금지 표현: {tts}")
            total += len(tts)
        # v 데이터
        if t == "hero" and not v.get("title"):
            e.append(f"{i}장면 hero: v.title 필요")
        if t == "hero" and v.get("icon") and v["icon"] not in KINDS:
            e.append(f"{i}장면 hero: icon 은 {sorted(KINDS)} 중 하나")
        if t == "device" and v.get("kind") not in KINDS:
            e.append(f"{i}장면 device: kind 는 {sorted(KINDS)} 중 하나")
        if t == "stats":
            items = v.get("items") or []
            if not 1 <= len(items) <= 3 or not all(_num(it.get("value")) for it in items):
                e.append(f"{i}장면 stats: items 1~3개, value 는 숫자")
        if t == "bars":
            items = v.get("items") or []
            if not 2 <= len(items) <= 4 or not all(_num(it.get("value")) for it in items):
                e.append(f"{i}장면 bars: items 2~4개, value 는 숫자")
        if t == "compare2" and not (v.get("left") and v.get("right")):
            e.append(f"{i}장면 compare2: left·right 필요")
        if t == "flow" and not 2 <= len(v.get("steps") or []) <= 4:
            e.append(f"{i}장면 flow: steps 2~4개")
        if t == "timeline2" and not 2 <= len(v.get("points") or []) <= 5:
            e.append(f"{i}장면 timeline2: points 2~5개")
        if t == "grid" and not (_num(v.get("count")) and 1 <= v["count"] <= 12):
            e.append(f"{i}장면 grid: count 1~12 숫자")
        if t == "quote" and not (v.get("who") and v.get("text")):
            e.append(f"{i}장면 quote: who·text 필요")
        if t == "summary" and not v.get("rows"):
            e.append(f"{i}장면 summary: rows 필요")
    if not 200 <= total <= 340:
        e.append(f"전체 tts {total}자 (230~320자로)")
    if sc and sc[0].get("lines"):
        first = sc[0]["lines"][0].get("tts", "")
        if any(first.startswith(b) or b in first[:12] for b in OPENING_BAN):
            e.append(f"첫 줄이 인사로 시작함: {first}")
    if sc and sc[-1].get("lines"):
        last = re.sub(r"[\s.!…~,]+$", "", sc[-1]["lines"][-1].get("tts", ""))
        if last.endswith("?") or re.search(r"(까요|나요|일까|할까|될까|바로|과연)$", last):
            e.append(f"마지막 줄이 질문·말끊기로 끝남: {last}")
    return e
