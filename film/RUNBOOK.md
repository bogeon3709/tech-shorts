# film 새 편 자동 제작 순서 (예약 작업이 하루 2번 따라 함)

대상: 유튜브 쇼츠 '테키의 테크해부'. 하루 2편, 공개 목표 시각 12:30 / 20:00 KST.
업로드는 비공개로만 됨 (API 심사 전) → 사용자가 Studio 에서 공개. 업로드 끝나면 ntfy 알림이 자동으로 감.
사용자 기본 결정·말투·금지 사항은 stock-shorts 의 CLAUDE.md 와 PLAN.md 맨 아래가 기준. 시작할 때 꼭 읽는다.

## 0. 준비 (10분)
1. 저장소 둘을 붙이고 받는다: bogeon3709/tech-shorts (코드, 공개), bogeon3709/stock-shorts (PLAN.md, 비공개).
2. stock-shorts 의 CLAUDE.md, PLAN.md 맨 아래 40줄, tech-shorts 의 history/film_styles.md 를 읽는다.
3. 도구 설치 (백그라운드): `pip install --break-system-packages bpy -r requirements.txt` , `cd remotion && npm ci`. 크롬은 /usr/bin/google-chrome.
4. 이미 돌고 있는 film 실행이 있으면 (gh run list -w film.yml) 조각 수를 줄이거나(chunks 20) 겹치지 않게 한다. 직전 예약이 만든 편이 아직 안 끝났으면 새 편은 만들되 렌더 조각은 20 으로.


## 0-1. 채널 방향 (12/13 사용자 확정, 반드시 따름)
- **자극적인 주제 + 자극적인 제목·썸네일 + 압도적인 무거운 3D**. 조회수가 실제로 이 조합에서 잘 나옴 (하드디스크·EUV 편).
- 단 사실 왜곡 금지: 숫자·주장은 모두 검색으로 확인, 출처를 script.json sources 에. 과장 비교(예: "40배")는 계산이 맞을 때만.
- 3D 가 화면의 주인공: 거의 모든 장면을 3D 로, 글씨 카드는 최소. 장면 4~7개, 슬로모션·다이브·폭발·빛 번짐(lib3d.bloom) 적극 사용.
- 제목은 짧고 세게 (예: "태양보다 뜨거운 빛", "먼지 한 톨에 하드디스크가 죽는 이유"). 썸네일 큰 글씨 2줄 + 아래 띠 1줄.
- 시간: 무거운 3D 는 서버 렌더 6~8시간 (로컬 50% 실측 합 × 약 2 ÷ 병렬 20 보다 늘 길게 잡기). 하루 1편이 현실적, 두 편을 겹쳐 돌리면 병렬 20칸을 나눠 써서 둘 다 늦어짐.
- 비용 관리: bounces 제한(max 5/glossy 3), 샘플 48~64 + 디노이즈, 수천 개 물체는 메시 공유.
- **댓글 유도 마무리 (12/13 사용자 요청, 문구 고정)**: 마지막 줄은 항상 똑같이 — cap "*좋아요 누르시고, 궁금한 기술은 *댓글로 남겨 주세요. 다음 영상으로 만들어 드릴게요.", tts "좋아요 누르시고, 궁금한 기술은 댓글로 남겨 주세요. 다음 영상으로 만들어 드릴게요.", en "Hit like, and drop a tech question in the comments — I might make it next." 바꾸지 말 것. 화면은 kit.tsx 의 <CommentCTA f at lang/> 카드("👍 좋아요 / 다음 주제는 댓글로") + 첫 장면으로 돌아가는 고리(루프) 유지.
- 약속을 지키려고, 주제를 고를 때 history/comments_log.jsonl(stock-shorts)과 최근 영상 댓글에서 주제 요청을 먼저 찾아 보고, 쓸 만하면 그걸로 만든다 (영상 설명에 "댓글 요청으로 만든 편" 한 줄).
- 채널 휴대폰 인증 완료(12/13) → 한국어 썸네일은 API 로 올라감. 영어 썸네일만 사용자가 Studio 언어 탭에서.

## 1. 주제 (10분)
- 원칙: **도파민·재미·흥미가 먼저, 정보는 간간히.** 첫 3초에 "어? 진짜?" 하는 문장. 중간에 반전 하나, 끝은 궁금증 질문.
- 지난 편과 겹치지 않게: film/episodes/ 폴더 이름과 PLAN.md 의 편 목록을 본다.
- 3D 로 보여 주기 좋고, 사실이 안정적인 주제를 고른다. 최신 소식 주제면 웹 검색으로 숫자·날짜를 확인하고 출처를 script.json "sources" 에 적는다.
- 실존 기업·인물의 로고·얼굴·제품 모양을 그대로 그리지 않는다 (이름은 자막·대사 OK). 남의 게임·영상 화면은 오리지널 그림으로 + "재현 그림" 표기.
- 과장·사실 왜곡 금지. 추정은 "추정"이라고 말한다.

## 2. 대본 (15분) — film/episodes/YYYY-MM-DD_slug/script.json
- 앞 편(2026-12-11_neuron/script.json) 형식 그대로. 18~22줄, 55~65초. voice "supertonic:M5", speed 1.12.
- cap = 화면 자막(핵심어 앞에 *), tts = 읽는 글. **숫자·영어 약자·기호는 tts 에 한글로 풀어 쓴다** (1993년 → 천구백구십삼 년, CPU → 씨피유, 20W → 이십 와트, e스포츠 → 이스포츠).
- 음성은 **한 번만** 만든다: film.yml stage=voice (서버, 약 2분. 이 세션에선 TTS 모델 다운로드가 막힘). 받아쓰기(whisper)가 '뇌→내', '뉴런→유론' 처럼 **글자를 바꿔** 적는 건 받아쓰기 오류라 무시한다. 단 **줄 끝 단어가 통째로 없거나 앞 글자만 남으면 진짜 잘림**이다 (12/12 '와이파이 전파'의 '파' 잘림) — voice 로그의 '⚠ 줄 끝 글자가 안 들림' 경고가 나오면 그 줄을 '~입니다'처럼 끝맺어 다시 만든다. 짧은 명사로 끝나는 줄은 처음부터 피한다. 다시 만드는 건 숫자 읽기가 실제로 틀렸을 때만.
- "style": 직전 편과 다른 세트 (select / marker / terminal / pop). history/film_styles.md 에 한 줄 추가.
- **"en"**: 영어 제목·설명·줄마다 영어 번역 (앞 편 script.json 참고). 업로드 때 영어 제목·설명 + 한국어·영어 자막이 자동으로 붙고, 영어 썸네일(thumb_en.jpg)은 film-qa 가지에 올라감 → 사용자가 Studio 언어 탭에 올림. 썸네일 컴포넌트는 P.lang === "en" 이면 영어 글자.
- sfx 큐: 앞 편처럼 [줄, 초, 종류] (whoosh, pop, tap, beep, boom, ding).

## 3. 3D 장면 (40분) — shot_*.py + shots.json
- 3~4장면, 장면당 240~330프레임. film/lib3d.py 의 도우미 사용 (부품·재질·카메라·표시 점 ANCHORS).
- **무게 관리 (중요)**: 서버는 한 번에 20대. 초근접+얕은 심도+투명·반투명 재질 장면은 서버에서 1장 5~10분. 그런 장면은 하나만, 프레임 수 줄이기(≤240).
  로컬에서 50% 해상도·32샘플로 장면마다 1장 시간을 재서 shots.json cost 를 그 비율로 적는다 (box 류 1.0 기준).
  목표: 서버 렌더 전체 3시간 이내.
- 로컬 미리보기 도구 film/tools/: `python film/tools/pv3d.py EP SHOT 0,120,239 25 16` → /tmp/pv/SHOT/ (장면 1장 시간 재기: res 50, samples 32). strip.py 로 여러 장 나란히. 이미지를 직접 보고 바닥 끝·까만 배경 빈칸·빛 반사 줄무늬·물체가 안 보이는 것(물체 안에 들어간 부품 등)을 고친다.

## 4. 화면 (30분) — remotion/src/film/E<날짜><slug>.tsx + Thumb + Root.tsx 등록
- 앞 편 E20261211neuron.tsx 를 틀로. 이 편만의 2D 그림(설명 도형·비교 막대·인용 카드 등)을 새로 그린다. 같은 그림 반복 금지.
- `<FilmStyle look={P.style}>` 로 감싼다. 글자는 좌우 110px 안 (SAFE).
- 썸네일: 큰 글씨 2줄 + 빨간 원/딱지, 클릭 유도하되 사실 그대로.
- `npx tsc --noEmit -p .` 통과.

## 4-1. 끝까지 보게 하는 장치 (필수, 12/12 사용자 "사람들이 흥미있게 계속 볼 수 있게")
- 첫 2초 안에 결과(가장 신기한 장면)를 먼저 보여 줌 → 그다음 "어떻게?" 설명. 0초부터 화면이 있어야 함 (첫 줄 시작 전 빈 화면 금지).
- 자막 핵심 단어(*)마다 화면이 살짝 툭 다가옴(punch), 장면 안에서 천천히 다가감(drift) — E20261212wifi.tsx 의 punch·drift 참고.
- 3초 넘게 그대로인 장면 금지: 2D 그림 장면도 움직임·등장 순서를 넣음.
- 끝 장면은 첫 화면으로 되돌아가 반복 재생이 이어지게 (끝 프레임 ≈ 0프레임).

## 5. 전체 미리보기 (20분)
- `python film/tools/pvall.py EP 15` (3D 15프레임마다 25%) → `python film/tools/fill.py /tmp/pvall film/episodes/EP/shots.json` 후 /tmp/pvall 안 심볼릭 링크를 복사본으로 바꿈 (Remotion 이 링크를 못 읽음: `find . -type l` 로 cp).
- `python -m pipeline.film anchors EP` → `python film/tools/pvfilm.py EP /tmp/pvall 0.25` → /tmp/pvwork/sheet.jpg 장면 모음을 보고 고친다 (겹침·빈 화면·글자 잘림·작은 글씨). `--thumb` 로 썸네일, `--still 1580` 로 한 장.

## 5-1. 화면 자동 검사 (필수, 12/12 추가)
- 모든 film 화면에 FilmQA 가 들어 있음 (Captions 안). 5프레임마다 글자가 ① 좌우 안전 여백 밖 ② 화면 위·아래 밖 ③ 다른 그림·글자에 덮임 ④ 그림이 글자를 반쯤 걸침 을 찾음.
- `film/tools/pvfilm.py` 미리보기 끝에 `[QA] 통과` 가 나와야 push 한다. 몇 건이라도 나오면 고친다 (일부러 겹치는 표시만 data-qa-skip).
- 서버 film.final 도 같은 검사를 하고, 하나라도 있으면 **업로드하지 않고 실패**한다 (qa.txt). 3D 그림이 98% 미만이어도 업로드 안 함.
- 자동 검사가 못 보는 것 (✕·화살표가 엉뚱한 곳을 가리킴, 숫자·그림이 말과 안 맞음)은 사람 눈 대신 내가 본다: 장면마다 핵심 단어 시각의 정지 화면을 50% 크기로 뽑아 하나씩 크게 보고, "이 표시가 가리키는 곳이 맞나 / 말과 그림이 맞나" 를 확인한 뒤에 올린다.

## 6. 올리기
- 커밋 메시지 끝에 Co-Authored-By 줄. main 에 push.
- `gh api repos/bogeon3709/tech-shorts/actions/workflows/film.yml/dispatches -X POST -f ref=main -f 'inputs[ep]=<편>' -f 'inputs[stage]=full' -f 'inputs[upload]=true' -f 'inputs[chunks]=40'`
- prep 이 성공하고 render3d 가 시작되는 것까지 확인 (약 5분).
- stock-shorts PLAN.md 맨 아래에 한 단락: 편 이름·제목·주제·스타일·실행 번호·배운 점. 커밋·push.
- 끝. 렌더 결과를 기다리지 않는다 (업로드되면 ntfy 알림). 실패하면 다음 예약 때 확인해 다시 올린다 (frames_run 재사용).

## 다음 예약 때 먼저 할 일
- 직전 film 실행 결과 확인: 실패한 조각이 있으면 원인 고쳐 다시 실행, 업로드 주소를 PLAN.md 에 기록.
