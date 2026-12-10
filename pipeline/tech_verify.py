"""테크 대본(JSON) 형식 검사. 사실은 factcheck.py, 화면 잘림은 tech_render 의 QAScan 이 따로 본다."""
import re

TYPES = {"hero", "device", "stats", "bars", "compare2", "flow", "timeline2", "grid", "quote", "summary",
         "keyboard", "layers", "pixels", "phone", "waves", "wiregrid", "terminal",
         "x_hero", "x_build", "x_explode", "x_macro", "x_signal", "x_globe", "x_board", "x_gpu", "x_laptop", "x_wafer", "x_route", "x_server", "photo", "photo2", "video", "m_wave", "m_graph", "m_bits"}
TEXTBOX = {"hero", "device", "stats", "bars", "compare2", "flow", "timeline2", "grid", "quote", "summary", "terminal"}
OBJ3D = {"phone", "earbuds", "card", "chip", "watch", "laptop", "router", "tower", "battery", "lens", "gpu"}
LAYER3D = {"glass", "touch", "oled", "frame", "battery", "board", "camera", "coil", "back",
           "tip", "driver", "mic", "coin", "shell", "chip"}
POSES = {"point", "open", "think", "wow"}
KINDS = {"phone", "chip", "gpu", "laptop", "watch", "headset", "ai", "box"}
KCITY = {"서울", "부산", "대전", "대구", "광주", "인천", "강릉", "제주", "울산", "수원", "전주", "목포"}
WCITY = {"서울", "도쿄", "베이징", "싱가포르", "뉴욕", "LA", "샌프란시스코", "런던", "파리", "시드니", "타이베이", "두바이", "하와이", "시애틀", "프랑크푸르트"}
FORMATS = {"상황극", "오해깨기", "대결", "숫자추적", "만약에", "순위", "역사", "조립", "1인칭", "퀴즈", "슬로모션"}
LOOKS = {"classic", "editorial", "chapter"}
# 영상마다 반복되기 쉬운 장면 모양 (주인공 물체 장면·사진·영상은 주제마다 내용이 달라 빼고 셈)
REPEATABLE = {"x_macro", "x_board", "x_signal", "x_explode", "x_server", "x_wafer", "x_globe", "x_route", "waves", "m_wave", "m_graph", "m_bits",
              "pixels", "layers", "wiregrid", "keyboard", "phone", "terminal"}


def signature(sc):
    """장면의 '모양' 이름 (반복 검사용). 예: x_macro:chip, x_board, x_explode:phone"""
    t, v = sc.get("type"), sc.get("v") or {}
    if t not in REPEATABLE:
        return None
    if t == "x_macro":
        return f"x_macro:{v.get('mode', 'chip')}"
    if t == "x_explode":
        return f"x_explode:{v.get('object', 'phone')}"
    if t == "x_signal":
        return f"x_signal:{v.get('from', 'phone')}>{v.get('to', 'card')}"
    return t
ICONS = {"check", "wifi", "lock", "bolt", "heart", "signal", "thermo", "clock", "x", "arrow"}
SFX = {"beep", "tap", "pay", "shutter", "pop", "boom", "whoosh", "ding"}
LITERAL = ["소금", "잘게 썰"]  # 전문 용어 직역 (salt, hash)
BANNED = ["사세요", "사야 해", "무조건 사", "꼭 사", "투자하세요", "구독", "좋아요 눌러"]
OPENING_BAN = ["안녕하세요", "여러분 안녕", "오늘은 ", "테키입니다"]


def _num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def check(spec, recent=None):
    e = []
    sc = spec.get("scenes") or []
    if not isinstance(spec.get("title"), str) or not spec["title"].strip():
        e.append("title 없음")
    elif len(spec["title"]) > 60:
        e.append(f"제목이 너무 김 ({len(spec['title'])}자, 40자 안팎으로)")
    src = [s for s in spec.get("sources") or [] if isinstance(s, str) and s.startswith("http")]
    if not src:
        e.append("sources 에 출처 URL 이 없음")
    if not 13 <= len(sc) <= 23:
        e.append(f"장면 수 {len(sc)}개 (14~22개로)")
    types = [s.get("type") for s in sc]
    if len(set(types)) < 8:
        e.append("장면 종류가 8가지 미만")
    from collections import Counter
    for t_, k in Counter(types).items():
        lim = 2 if t_ in ("x_macro", "x_board", "x_signal", "x_hero", "x_build", "x_explode") else 3
        if str(t_).startswith("x_") and k > lim:
            e.append(f"{'' if k > 3 else 'SOFT '}{t_} 를 {k}번 씀 ({lim}번 이하로, 다른 3D 장면을 섞기)")
    # 최근 편과 같은 화면 반복 막기
    if recent:
        sigs = Counter(x for x in (signature(s_) for s_ in sc) if x)
        for sg, k in sigs.items():
            if recent.get(sg, 0) >= 2 and k > 1:
                e.append(f"SOFT '{sg}' 장면을 {k}번 씀: 최근 3편에서 이미 {recent[sg]}번 나온 화면이라 이번엔 1번 이하로 (주제 물체의 x_explode·x_build, 다른 원리 그림, 실사 영상으로 바꾸기)")
        stale = sum(k for sg, k in sigs.items() if recent.get(sg, 0) >= 2)
        if stale > 4:
            e.append(f"SOFT 최근 편에서 반복된 화면이 이번에도 {stale}개 → 4개 이하로 (새 장면으로 바꾸기)")
    if spec.get("look") == "chapter":
        chs = [s_ for s_ in sc if s_.get("chapter")]
        if not 4 <= len(chs) <= 6:
            e.append(f"SOFT look=chapter: chapter 가 붙은 장면이 {len(chs)}개 (4~6개로, 첫 장면 포함)")
        elif not sc[0].get("chapter"):
            e.append("SOFT look=chapter: 첫 장면에도 chapter 를 붙이기")
        for s_ in chs:
            if len(str(s_["chapter"])) > 10:
                e.append(f"SOFT chapter '{s_['chapter']}' 가 김 (8자 이내로)")
            if len(str(s_.get("sub", ""))) > 22:
                e.append(f"SOFT sub '{s_.get('sub')}' 가 김 (20자 이내로)")
    nph = types.count("photo")
    if nph > 7:
        e.append(f"photo 장면 {nph}개 (6개 이하로)")
    n3d = sum(1 for t in types if str(t).startswith("x_"))
    if n3d < 5:
        e.append(f"3D 장면(x_)이 {n3d}개 (6개 이상으로)")
    if spec.get("format") not in FORMATS:
        e.append(f"format 은 {sorted(FORMATS)} 중 하나")
    for i_, s_ in enumerate(sc, 1):
        if s_.get("icon") and s_["icon"] not in ICONS:
            e.append(f"{i_}장면 icon 은 {sorted(ICONS)} 중 하나")
        if s_.get("sfx") and s_["sfx"] not in SFX:
            e.append(f"{i_}장면 sfx 는 {sorted(SFX)} 중 하나")
    run2d = 0
    for t in types:
        run2d = 0 if str(t).startswith("x_") else run2d + 1
        if t in ("photo", "photo2", "video"):
            run2d = 0
        if run2d > 2:
            e.append("2D 장면이 3개 넘게 연달아 나옴 (사이에 3D·사진 장면을 넣기)")
            break
    if types and not (str(types[0]).startswith("x_") or types[0] == "photo"):
        e.append("첫 장면은 3D(x_) 또는 photo 장면으로")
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
        if not 1 <= len(lines) <= 2:
            e.append(f"{i}장면: 대사 {len(lines)}줄 (1~2줄, 대부분 1줄)")
        for ln in lines:
            cap, tts = str(ln.get("cap", "")), str(ln.get("tts", ""))
            if len(cap.replace("*", "")) > 24:
                e.append(f"{i}장면 자막이 김 ({len(cap.replace('*', ''))}자): {cap}")
            if cap.count("*") > 2:
                e.append(f"{i}장면 자막 강조(*)가 2개 넘음: {cap}")
            if len(tts) > 38:
                e.append(f"{i}장면 tts 가 김 ({len(tts)}자): {tts}")
            if re.search(r"[A-Za-z0-9%$]", tts):
                e.append(f"{i}장면 tts 에 영어·숫자·기호가 있음 (한글 발음으로): {tts}")
            if any(b in tts or b in cap for b in LITERAL):
                e.append(f"{i}장면 전문 용어를 직역함 (실제 쓰는 말 + 쉬운 풀이로): {tts}")
            if any(b in tts or b in cap for b in BANNED):
                e.append(f"{i}장면 금지 표현: {tts}")
            total += len(tts)
        # v 데이터
        if t in ("x_hero", "x_signal") and any(v.get(k) and v[k] not in OBJ3D for k in ("object", "from", "to")):
            e.append(f"{i}장면 {t}: 물체는 {sorted(OBJ3D)} 중 하나")
        if t == "x_hero" and len(str(v.get("title", ""))) > 14:
            e.append(f"{i}장면 x_hero: title 14자 이내")
        if t in ("x_explode", "x_build") and v.get("object") not in OBJ3D:
            e.append(f"SOFT {i}장면 {t}: object 필요 ({sorted(OBJ3D)} 중, 이 편 주제 기기로. 이어폰 편이면 earbuds)")
        if t == "x_build":
            st = v.get("steps") or []
            if not 2 <= len(st) <= 5 or any(len(str(x)) > 8 for x in st):
                e.append(f"{i}장면 x_build: steps 2~5개, 각 8자 이내")
        if t == "x_explode":
            ls = v.get("layers") or []
            if not 3 <= len(ls) <= 6 or any(L.get("kind") not in LAYER3D or not L.get("label") for L in ls):
                e.append(f"{i}장면 x_explode: layers 3~6개, kind 는 {sorted(LAYER3D)}, label 필요")
        if t == "x_route" and not (v.get("from") in KCITY and v.get("to") in KCITY):
            e.append(f"{i}장면 x_route: from/to 는 {sorted(KCITY)} 중에서")
        if t == "x_globe" and (v.get("from") or v.get("to")) and not (v.get("from") in WCITY and v.get("to") in WCITY):
            e.append(f"{i}장면 x_globe: from/to 는 {sorted(WCITY)} 중에서")
        if t in TEXTBOX:
            e.append(f"{i}장면 {t}: 글자 박스 장면은 쓰지 않음 (3D·photo·photo2·원리 그림으로)")
        if t == "video" and (len(str(v.get("query", ""))) < 4 or re.search(r"[가-힣]", str(v.get("query", "")))):
            e.append(f"{i}장면 video: query 는 영어 검색어로 (예: 'hand touching smartphone screen')")
        if t == "photo2" and not all(len(str((v.get(k) or {}).get("prompt", ""))) >= 15 for k in ("top", "bottom")):
            e.append(f"{i}장면 photo2: top·bottom 에 영어 prompt 필요")
        if t == "photo":
            pr = str(v.get("prompt", ""))
            if len(pr) < 15 or re.search(r"[가-힣]", pr):
                e.append(f"{i}장면 photo: prompt 는 영어 사진 설명으로")
        if t == "x_gpu" and v.get("mode") not in ("spin", "explode"):
            e.append(f"{i}장면 x_gpu: mode 는 spin/explode")
        if t == "x_laptop" and v.get("mode") not in ("open", "inside"):
            e.append(f"{i}장면 x_laptop: mode 는 open/inside")
        if t == "x_macro" and v.get("mode") not in ("oled", "sensor", "chip"):
            e.append(f"{i}장면 x_macro: mode 는 oled/sensor/chip")
        if t == "x_board" and not 1 <= len(v.get("labels") or []) <= 3:
            e.append(f"{i}장면 x_board: labels 1~3개")
        for L in (v.get("layers") or []) + [{"label": x} for x in (v.get("labels") or []) if isinstance(x, str)]:
            if len(str(L.get("label", ""))) > 10:
                e.append(f"{i}장면 {t}: 이름표 '{L.get('label')}' 가 김 (10자 이내로)")
        for k in ("label", "fromLabel", "toLabel", "kicker"):
            if len(str(v.get(k, ""))) > 14:
                e.append(f"{i}장면 {t}: {k} 가 김 (12자 이내로)")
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
    if not 300 <= total <= 540:
        e.append(f"{'SOFT ' if total <= 620 else ''}전체 tts {total}자 (320~500자로)")
    ends = [re.sub(r"[\s.!…~,]+$", "", str(ln.get("tts", ""))) for s_ in sc for ln in (s_.get("lines") or [])]
    yo_lines = [x for x in ends if x.endswith("요")]
    if ends and len(yo_lines) / len(ends) > 0.45:
        bad = " / ".join(yo_lines[:8])
        e.append(f"SOFT '~요'로 끝나는 줄이 {len(yo_lines)}/{len(ends)}줄 → 이 중 절반 이상을 '~죠'·'~입니다'·'~습니다'·'~거든요'·명사 끝으로 바꾸기 (연결 어미로 문장을 늘이지 말 것): {bad}")
    # 문장 리듬: 끝없이 이어지는 문장(~는데, ~는데, ~해서,) 막기
    raw = [str(ln.get("tts", "")).strip() for s_ in sc for ln in (s_.get("lines") or [])]
    cont = [x.endswith(",") or re.search(r"(는데|해서|하고|하며|면서|으면|니까)$", x) is not None for x in raw]
    for k in range(1, len(cont)):
        if cont[k] and cont[k - 1]:
            e.append(f"SOFT 연결 줄이 연달아 나옴 → 둘째 줄에서 문장을 끝내기: '{raw[k - 1]}' / '{raw[k]}'")
            break
    if raw and sum(cont) / len(raw) > 0.5:
        e.append(f"SOFT 문장이 안 끝나는 줄이 {sum(cont)}/{len(raw)}줄 → 절반 이상을 마침표로 끝나는 완결 문장으로")
    nde = sum(x.count("는데") for x in raw)
    if nde > 2:
        e.append(f"SOFT '~는데'를 {nde}번 씀 (2번 이하로, 문장을 끝내거나 다른 어미로)")
    if sc and sc[0].get("lines"):
        first = sc[0]["lines"][0].get("tts", "")
        if any(first.startswith(b) or b in first[:12] for b in OPENING_BAN):
            e.append(f"첫 줄이 인사로 시작함: {first}")
    if sc and sc[-1].get("lines"):
        last = re.sub(r"[\s.!…~,]+$", "", sc[-1]["lines"][-1].get("tts", ""))
        if last.endswith("?") or re.search(r"(까요|나요|일까|할까|될까|바로|과연)$", last):
            e.append(f"마지막 줄이 질문·말끊기로 끝남: {last}")
    return e
