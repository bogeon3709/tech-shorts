"""외국 시청자용: 영어 제목·설명(유튜브 언어별 정보), 한국어·영어 자막 파일, 영어 썸네일.
script.json 의 "en": {"title", "description", "lines": [줄마다 영어 한 문장]} 을 씀.
  python -m pipeline.intl thumb EP FRAMES_DIR        → out/film_EP/thumb_en.jpg
  python -m pipeline.intl apply EP VIDEO_ID          → 유튜브에 영어 제목·설명 + 자막(ko, en) 붙임"""
import json
import os
import subprocess
import sys
from pathlib import Path

from . import film


def _ts(t):
    t = max(0.0, t)
    h, r = divmod(int(t * 1000), 3600000)
    m, r = divmod(r, 60000)
    s, ms = divmod(r, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def srt(tm, texts):
    out = []
    for k, (ln, tx) in enumerate(zip(tm["lines"], texts)):
        end = min(ln["end"] + 0.25, tm["lines"][k + 1]["start"] - 0.02) if k + 1 < len(tm["lines"]) else ln["end"] + 0.6
        out.append(f"{k + 1}\n{_ts(ln['start'])} --> {_ts(end)}\n{tx.strip()}\n")
    return "\n".join(out)


def files(ep):
    sp = film.load(ep)
    d = film.ep_dir(ep)
    tm = json.loads((d / "voice" / "timing.json").read_text())
    work = film.ROOT / "out" / f"film_{ep}"
    work.mkdir(parents=True, exist_ok=True)
    ko = [l["cap"].replace("*", "") for l in sp["lines"]]
    (work / "ko.srt").write_text(srt(tm, ko), encoding="utf-8")
    en = sp.get("en") or {}
    if en.get("lines") and len(en["lines"]) == len(sp["lines"]):
        (work / "en.srt").write_text(srt(tm, en["lines"]), encoding="utf-8")
    return sp, work


def thumb(ep, frames):
    """영어 썸네일: Thumb-EP 컴포지션에 lang=en 을 넘겨 그림 (컴포지션이 lang 을 모르면 건너뜀)."""
    sp, work = files(ep)
    pj = work / "props.json"
    if not pj.exists():
        film.final(ep, frames, upload=False, only_props=True)
    props = json.loads(pj.read_text())
    props["lang"] = "en"
    pe = work / "props_en.json"
    pe.write_text(json.dumps(props, ensure_ascii=False))
    br = ["--browser-executable", os.environ["REMOTION_BROWSER"]] if os.environ.get("REMOTION_BROWSER") else []
    r = subprocess.run(["npx", "remotion", "still", "src/index.ts", "Thumb-" + ep.replace("_", "-"), str((work / "thumb_en.jpg").resolve()), "--frame", "0",
                        "--props", str(pe.resolve()), "--image-format", "jpeg", "--jpeg-quality", "92"] + br, cwd=film.RDIR, timeout=600)
    print("[intl] 영어 썸네일", "완료" if r.returncode == 0 else "실패")
    # 한국어 썸네일도 다시 그림 (업로드 뒤 썸네일 글씨를 바꾼 경우 apply 가 올림)
    pk = work / "props_ko.json"
    props["lang"] = "ko"
    pk.write_text(json.dumps(props, ensure_ascii=False))
    r = subprocess.run(["npx", "remotion", "still", "src/index.ts", "Thumb-" + ep.replace("_", "-"), str((work / "thumb.jpg").resolve()), "--frame", "0",
                        "--props", str(pk.resolve()), "--image-format", "jpeg", "--jpeg-quality", "92"] + br, cwd=film.RDIR, timeout=600)
    print("[intl] 한국어 썸네일", "완료" if r.returncode == 0 else "실패")


def apply(ep, vid):
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload
    from .youtube import _token_info
    sp, work = files(ep)
    yt = build("youtube", "v3", credentials=Credentials.from_authorized_user_info(_token_info()), cache_discovery=False)
    en = sp.get("en") or {}
    if en.get("title"):
        cur = yt.videos().list(part="snippet,localizations", id=vid).execute()["items"][0]
        sn = cur["snippet"]
        # 대본의 한국어 제목이 바뀌었으면(업로드 뒤 제목 변경) 그것으로 맞춤
        ko_title = (os.environ.get("TITLE_PREFIX", "") + sp.get("title", "")).strip()[:95] or sn["title"]
        body = {"id": vid, "snippet": {"title": ko_title, "description": sn.get("description", ""), "categoryId": sn.get("categoryId", "28"),
                                       "tags": sn.get("tags", []), "defaultLanguage": "ko", "defaultAudioLanguage": "ko"},
                "localizations": {**cur.get("localizations", {}), "en": {"title": en["title"][:95], "description": en.get("description", "")[:4800]}}}
        yt.videos().update(part="snippet,localizations", body=body).execute()
        print("[intl] 영어 제목·설명 붙임:", en["title"])
    have = {c["snippet"]["language"] for c in yt.captions().list(part="snippet", videoId=vid).execute().get("items", [])
            if c["snippet"].get("trackKind", "standard").lower() != "asr"}  # 유튜브 자동 인식 자막은 따로 셈
    for lang, name in (("ko", "한국어"), ("en", "English")):
        f = work / f"{lang}.srt"
        if not f.exists() or lang in have:
            continue
        yt.captions().insert(part="snippet", body={"snippet": {"videoId": vid, "language": lang, "name": name, "isDraft": False}},
                             media_body=MediaFileUpload(str(f), mimetype="application/octet-stream")).execute()
        print(f"[intl] 자막 올림: {lang}")
    tk = work / "thumb.jpg"
    if tk.exists():
        try:
            yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(str(tk), mimetype="image/jpeg")).execute()
            print("[intl] 한국어 썸네일 올림")
        except Exception as ex:
            print("[intl] 썸네일 올리기 실패(채널 인증 전이면 Studio 에서 직접):", str(ex)[:200])


if __name__ == "__main__":
    cmd, ep = sys.argv[1], sys.argv[2]
    if cmd == "thumb":
        thumb(ep, sys.argv[3])
    elif cmd == "apply":
        apply(ep, sys.argv[3])
    elif cmd == "files":
        files(ep)
