"""장면 그림 고르기: 여러 곳에서 후보를 모으고, Claude 가 직접 보고 대사와 맞는 것만 고른다.

후보 출처
- Pixabay 사진·영상 (PIXABAY_API_KEY, 상업적 무료)
- Openverse (위키미디어·플리커 등 공개 라이선스 사진, 키 없음. CC0·공공 영역·CC BY 만, 출처 표시)
- AI 그림 (Cloudflare FLUX)

흐름: 후보 모으기 → 장면마다 후보를 번호 붙인 한 장으로 합침 → Claude 가 보고 고름
      → 안 맞는 장면은 Claude 가 새 검색어·새 그림 설명을 줌 → 한 번 더 모아서 고름 → 그래도 없으면 3D 장면
최근 편에서 쓴 사진·영상(id)은 다시 쓰지 않는다 (scripts/tech/*.json 의 media 기록).
"""
import json
import os
import subprocess
import urllib.parse
import urllib.request
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
UA = {"User-Agent": "Mozilla/5.0 tech-shorts"}
OV_LICENSES = "cc0,pdm,by"  # 상업적 사용 가능 + 변형 가능 (BY 는 출처 표시)


def _get(url, timeout=60):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout).read()


def used_recently(n=12):
    """최근 n편에서 쓴 사진·영상 id 모음."""
    d = ROOT / "scripts" / "tech"
    ids = set()
    for f in sorted(d.glob("*.json"))[-n:]:
        try:
            for m in json.loads(f.read_text(encoding="utf-8")).get("media", []):
                ids.add(m.get("id"))
        except Exception:
            pass
    return ids


# ---------------------------------------------------------------- 후보 찾기
def pixabay_photos(query, n=3, avoid=()):
    key = (os.environ.get("PIXABAY_API_KEY") or "").strip()
    if not key:
        return []
    try:
        u = "https://pixabay.com/api/?" + urllib.parse.urlencode({"key": key, "q": query[:90], "image_type": "photo", "per_page": 20,
                                                               "safesearch": "true", "order": "popular"})
        hits = json.loads(_get(u)).get("hits", [])
    except Exception as e:
        print(f"[visuals] pixabay 사진 검색 실패: {str(e)[:120]}")
        return []
    out = []
    for h in hits:
        mid = f"pixabay:{h['id']}"
        if mid in avoid:
            continue
        out.append({"id": mid, "url": h.get("largeImageURL") or h.get("webformatURL"), "kind": "photo",
                    "credit": "Pixabay", "tags": h.get("tags", "")})
        if len(out) >= n:
            break
    return out


def openverse_photos(query, n=3, avoid=()):
    try:
        u = "https://api.openverse.org/v1/images/?" + urllib.parse.urlencode(
            {"q": query[:90], "license": OV_LICENSES, "page_size": 20, "mature": "false"})
        res = json.loads(_get(u, timeout=40)).get("results", [])
    except Exception as e:
        print(f"[visuals] openverse 검색 실패: {str(e)[:120]}")
        return []
    out = []
    for r in res:
        mid = f"openverse:{r['id']}"
        if mid in avoid or (r.get("width") or 0) < 700:
            continue
        lic = f"CC {str(r.get('license', '')).upper()} {r.get('license_version') or ''}".strip()
        if r.get("license") in ("cc0", "pdm"):
            lic = "Public Domain" if r.get("license") == "pdm" else "CC0"
        out.append({"id": mid, "url": r.get("url"), "kind": "photo", "tags": r.get("title", ""),
                    "credit": f"\"{(r.get('title') or 'photo')[:60]}\" by {(r.get('creator') or 'unknown')[:40]} ({lic}, {r.get('source', '')})",
                    "page": r.get("foreign_landing_url", "")})
        if len(out) >= n:
            break
    return out


def pixabay_videos(query, n=2, avoid=()):
    key = (os.environ.get("PIXABAY_API_KEY") or "").strip()
    if not key:
        return []
    try:
        u = "https://pixabay.com/api/videos/?" + urllib.parse.urlencode({"key": key, "q": query[:90], "per_page": 20,
                                                                      "safesearch": "true", "order": "popular"})
        hits = json.loads(_get(u)).get("hits", [])
    except Exception as e:
        print(f"[visuals] pixabay 영상 검색 실패: {str(e)[:120]}")
        return []
    out = []
    for h in hits:
        mid = f"pixabay-v:{h['id']}"
        if mid in avoid or not 3 <= h.get("duration", 0) <= 40:
            continue
        v = h["videos"].get("medium") or h["videos"].get("large") or h["videos"].get("small")
        out.append({"id": mid, "url": v["url"], "kind": "video", "credit": "Pixabay", "tags": h.get("tags", "")})
        if len(out) >= n:
            break
    return out


def _download(c, path):
    try:
        Path(path).write_bytes(_get(c["url"], timeout=120))
        if c["kind"] == "video":  # 고르기용 대표 그림: 영상 가운데쯤 한 장
            thumb = str(path) + ".jpg"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "1.5", "-i", str(path), "-frames:v", "1", "-vf", "scale=640:-1", thumb],
                           check=True, timeout=60)
            c["thumb"] = thumb
        else:
            im = Image.open(path).convert("RGB")
            im.thumbnail((2048, 2048))
            im.save(path, quality=92)
            c["thumb"] = str(path)
        c["file"] = str(path)
        return True
    except Exception as e:
        print(f"[visuals] 내려받기 실패 {c['id']}: {str(e)[:120]}")
        return False


def _font(sz):
    for f in ("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        if os.path.exists(f):
            return ImageFont.truetype(f, sz)
    return ImageFont.load_default()


def sheet(cands, path):
    """후보들을 A, B, C… 번호를 붙여 한 장으로 (Claude 가 한 번에 비교)."""
    tw = 420
    ims = []
    for c in cands:
        im = Image.open(c["thumb"]).convert("RGB")
        im.thumbnail((tw, tw))
        ims.append(im)
    cols = min(3, len(ims))
    rows = (len(ims) + cols - 1) // cols
    out = Image.new("RGB", (cols * (tw + 10), rows * (tw + 10)), (30, 30, 30))
    d = ImageDraw.Draw(out)
    for k, im in enumerate(ims):
        x, y = (k % cols) * (tw + 10), (k // cols) * (tw + 10)
        out.paste(im, (x + (tw - im.width) // 2, y + (tw - im.height) // 2))
        tag = chr(65 + k) + (" 영상" if cands[k]["kind"] == "video" else " AI" if cands[k]["kind"] == "ai" else "")
        d.rectangle([x, y, x + 120, y + 50], fill=(255, 210, 0))
        d.text((x + 8, y + 4), tag, fill=(0, 0, 0), font=_font(36))
    out.save(path, quality=85)
    return path


# ---------------------------------------------------------------- 한 장면의 후보 모으기
def gather(sc, i, d, avoid, query=None, prompt=None, fake=False, ai=True):
    v = sc.get("v") or {}
    t = sc["type"]
    q = query or v.get("query") or v.get("search") or ""
    ai_prompt = prompt or v.get("prompt") or q
    if not q:  # 사진 장면: 그림 설명에서 검색어를 짧게 뽑음
        q = " ".join([w for w in ai_prompt.replace(",", " ").split() if w.isalpha()][:6])
    cands = []
    if not fake:
        if t == "video":
            cands += pixabay_videos(q, 3, avoid)
        cands += pixabay_photos(q, 3, avoid) + openverse_photos(q, 3, avoid)
    got = []
    for k, c in enumerate(cands):
        ext = ".mp4" if c["kind"] == "video" else ".jpg"
        if _download(c, Path(d) / f"cand_s{i}_{len(got)}{'_' + str(abs(hash(q)) % 999)}{ext}"):
            got.append(c)
    # AI 그림은 무료 한도(하루 1만 뉴런, 4편이 나눠 씀)가 있어: 실제 사진이 2장 미만이거나 2차(사진이 안 맞았을 때)에만 그린다
    if not fake and (ai or len(got) < 2):
        from . import images
        img = images.generate(ai_prompt, style_idx=i)
        if img is not None:
            fp = Path(d) / f"cand_s{i}_ai{abs(hash(ai_prompt)) % 999}.jpg"
            img.save(fp, quality=92)
            got.append({"id": f"ai:{fp.name}", "kind": "ai", "file": str(fp), "thumb": str(fp), "credit": "", "tags": ai_prompt})
    return got[:9]


# ---------------------------------------------------------------- Claude 가 보고 고르기
JUDGE = """너는 유튜브 테크 쇼츠의 화면 편집자다. 장면마다 후보 그림을 번호(A, B, C…)를 붙여 한 장으로 모아 두었다.
Read 도구로 각 장면의 후보 그림 파일을 직접 열어 보고, 그 장면의 대사·설명과 **정확히 맞는** 후보 하나를 고른다.

고르는 기준 (중요한 순서)
1. 대사가 말하는 바로 그 물건·상황이 보여야 한다. 이어폰 속을 말하는데 휴대폰이 보이면 탈락. 비슷한 다른 물건도 탈락.
2. 실제 사진(영상·사진)이 AI 그림보다 낫다. 단 내용이 맞을 때만. AI 그림이 더 정확하면 AI.
3. 탈락: 브랜드 로고·제품 이름 글씨가 또렷이 보임, 사람 얼굴이 크게 나옴, 화질이 나쁨, 이상하게 일그러진 AI 그림, 글자가 많은 그림.
4. "그나마 가깝다", "비슷한 분위기" 수준이면 고르지 않는다. 시청자가 보고 바로 "아 그거" 할 만큼 맞을 때만 고른다.
5. 맞는 게 하나도 없으면 고르지 말고(pick: null) 더 잘 찾을 **영어 검색어**(2~4단어, 구체적인 물건 이름)와 **AI 그림 설명**(영어, 구체적으로)을 새로 준다.

장면 목록:
{items}

JSON 하나만 출력:
{{"scenes": [{{"i": 장면번호, "pick": "A" 또는 null, "why": "한 줄", "query": "pick 이 null 일 때 새 검색어", "prompt": "pick 이 null 일 때 새 AI 그림 설명"}}]}}
"""


def judge(jobs, log_dir, tag=""):
    from . import claude_cli
    items = []
    for j in jobs:
        lines = " / ".join(ln.get("tts", "") for ln in j["sc"].get("lines", []))
        v = j["sc"].get("v") or {}
        items.append(f"- 장면 {j['i']} ({'실사 영상 자리' if j['sc']['type'] == 'video' else '사진 자리'}): 대사 \"{lines}\" / 이름표 \"{v.get('label', '')}\" "
                     f"/ 원래 설명 \"{v.get('prompt') or v.get('query', '')}\"\n  후보 그림: {j['sheet']} (후보 {len(j['cands'])}개: "
                     + ", ".join(f"{chr(65 + k)}={c['kind']}" for k, c in enumerate(j["cands"])) + ")")
    text = claude_cli.call_claude(JUDGE.format(items="\n".join(items)), log_path=f"{log_dir}/visual_judge{tag}.log",
                                  tools=("Read",), max_turns=10 + 2 * len(jobs), timeout=900)
    res = claude_cli.extract_json(text)
    return {int(r["i"]): r for r in res.get("scenes", []) if "i" in r}


def _take(sc, i, c, d):
    """고른 후보를 장면 그림 파일 자리로 옮기고 장면 종류를 맞춘다."""
    if c["kind"] == "video":
        os.replace(c["file"], Path(d) / f"s{i}.mp4")
        sc["type"] = "video"
    else:
        Image.open(c["file"]).convert("RGB").save(Path(d) / f"s{i}.jpg", quality=92)
        sc["type"] = "photo"
        v = sc.setdefault("v", {})
        v.setdefault("prompt", v.get("query", ""))
        if c["kind"] == "ai" and not sc.get("note"):
            sc["note"] = "AI로 만든 이미지예요"
        elif c["kind"] != "ai" and sc.get("note") == "AI로 만든 이미지예요":
            sc["note"] = ""
    return {"scene": i, "id": c["id"], "kind": c["kind"], "credit": c.get("credit", ""), "page": c.get("page", "")}


def choose(spec, d, fallback, fake=False):
    """photo·video 장면 그림을 골라 d/s{i}.jpg|mp4 로 둔다. 못 고른 장면은 fallback(spec) 3D 장면으로."""
    d = Path(d)
    d.mkdir(parents=True, exist_ok=True)
    avoid = used_recently()
    todo = [i for i, sc in enumerate(spec["scenes"]) if sc.get("type") in ("photo", "video")
            and not (d / f"s{i}.jpg").exists() and not (d / f"s{i}.mp4").exists()]
    media = spec.setdefault("media", [])
    hints = {}
    for rnd in (1, 2):
        if not todo:
            break
        jobs = []
        for i in todo:
            sc = spec["scenes"][i]
            h = hints.get(i, {})
            cands = gather(sc, i, d, avoid, h.get("query"), h.get("prompt"), fake, ai=rnd > 1)
            if cands:
                jobs.append({"i": i, "sc": sc, "cands": cands, "sheet": sheet(cands, d / f"sheet_s{i}_{rnd}.jpg")})
        if not jobs:
            break
        try:
            verdict = judge(jobs, d, f"_{rnd}") if not fake else {j["i"]: {"pick": "A"} for j in jobs}
        except Exception as e:  # 판정이 안 되면: 실사 사진 대신 AI 그림(설명대로 그린 것)을 쓴다
            print(f"[visuals] 판정 실패({str(e)[:150]}) → AI 그림 우선")
            verdict = {j["i"]: {"pick": next((chr(65 + k) for k, c in enumerate(j["cands"]) if c["kind"] == "ai"), None)} for j in jobs}
        left = []
        for j in jobs:
            r = verdict.get(j["i"]) or {}
            p = r.get("pick")
            k = ord(p.strip().upper()[0]) - 65 if isinstance(p, str) and p.strip() else -1
            if 0 <= k < len(j["cands"]):
                c = j["cands"][k]
                media.append(_take(j["sc"], j["i"], c, d))
                avoid.add(c["id"])
                print(f"[visuals] 장면 {j['i']}: {chr(65 + k)} ({c['kind']}, {c['id']}) — {r.get('why', '')}")
            else:
                print(f"[visuals] 장면 {j['i']}: 맞는 그림 없음 — {r.get('why', '')} → 새 검색어 '{r.get('query', '')}'")
                hints[j["i"]] = {"query": r.get("query"), "prompt": r.get("prompt")}
                left.append(j["i"])
        todo = left + [i for i in todo if i not in {j["i"] for j in jobs} and i not in left]
    for i in todo:  # 두 번 다 못 고름 → 그 편 물체의 3D 장면
        sc = spec["scenes"][i]
        sc["type"], sc["v"] = fallback(spec, (sc.get("v") or {}).get("label", ""), sc=sc)
        sc["note"] = ""
        print(f"[visuals] 장면 {i}: 끝내 맞는 그림이 없어 3D 장면 {sc['type']} 로")
    for f in d.glob("cand_*"):
        f.unlink(missing_ok=True)
