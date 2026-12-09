"""무료 실사 영상 (Pixabay API, Pixabay Content License: 상업적 무료, 출처 표시 권장).

search_video(query, out_path) → 성공하면 out_path (mp4), 실패하면 None.
세로 화면에 맞게 가로 영상이면 가운데를 잘라 쓴다 (Remotion 에서 objectFit: cover).
"""
import json
import os
import urllib.parse
import urllib.request

UA = {"User-Agent": "Mozilla/5.0 tech-shorts"}
_used = set()


def _get(url, timeout=60):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout).read()


def search_video(query, out_path, min_sec=3, max_sec=40):
    key = (os.environ.get("PIXABAY_API_KEY") or "").strip()
    if not key:
        print("[stock] Pixabay 키 없음")
        return None
    try:
        u = "https://pixabay.com/api/videos/?" + urllib.parse.urlencode(
            {"key": key, "q": query[:90], "per_page": 20, "safesearch": "true", "order": "popular"})
        hits = json.loads(_get(u)).get("hits", [])
    except Exception as e:
        print(f"[stock] 검색 실패: {str(e)[:150]}")
        return None
    hits = [h for h in hits if min_sec <= h.get("duration", 0) <= max_sec and h["id"] not in _used]
    # 검색어와 상관없는 영상(나비·은하수 등)이 섞이지 않게: 태그에 검색어 핵심 단어가 있어야 함
    stop = {"a", "an", "the", "of", "on", "in", "with", "and", "to", "at", "for", "from", "person", "people", "using", "close", "up", "closeup"}
    keys = [w for w in query.lower().replace("-", " ").split() if w not in stop and len(w) > 2]
    def rel(h):
        tags = h.get("tags", "").lower()
        return sum(1 for w in keys if w.rstrip("s") in tags)
    need = 2 if len(keys) >= 3 else 1
    hits = [h for h in hits if rel(h) >= need]
    if not hits:
        print(f"[stock] '{query}' 결과 없음")
        return None
    # 세로 영상 우선, 그다음 인기순
    def score(h):
        v = h["videos"].get("medium") or h["videos"].get("small") or {}
        portrait = v.get("height", 0) > v.get("width", 1)
        return (rel(h), portrait, h.get("downloads", 0))
    h = sorted(hits, key=score, reverse=True)[0]
    v = h["videos"].get("medium") or h["videos"].get("large") or h["videos"].get("small")
    try:
        data = _get(v["url"], timeout=120)
        open(out_path, "wb").write(data)
        _used.add(h["id"])
        print(f"[stock] '{query}' → 영상 {h['id']} ({v.get('width')}x{v.get('height')}, {h.get('duration')}초)")
        return out_path
    except Exception as e:
        print(f"[stock] 내려받기 실패: {str(e)[:150]}")
        return None
