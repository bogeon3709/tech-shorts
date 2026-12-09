"""유튜브 업로드 (비공개로 올리고, 썸네일 지정)."""
import json
import os


def _token_info():
    """Secret 값 앞뒤에 따옴표·공백·코드 표시가 붙어 있어도 { ... } 부분만 읽는다. (값 자체는 출력하지 않음)"""
    raw = os.environ.get("YOUTUBE_TOKEN_JSON", "")
    txt = raw.strip().strip("`").strip()
    for cand in (txt, txt[txt.find("{"): txt.rfind("}") + 1] if "{" in txt else ""):
        try:
            v = json.loads(cand)
            if isinstance(v, str):
                v = json.loads(v)
            if isinstance(v, dict) and v.get("refresh_token"):
                return v
        except Exception:
            pass
    dec = json.JSONDecoder()
    for i, ch in enumerate(txt):  # 여러 덩어리가 붙어 있으면 refresh_token 있는 덩어리를 찾음
        if ch == "{":
            try:
                v, _ = dec.raw_decode(txt[i:])
                if isinstance(v, dict) and v.get("refresh_token"):
                    return v
            except Exception:
                pass
    try:
        import ast
        v = ast.literal_eval(txt[txt.find("{"): txt.rfind("}") + 1])
        if isinstance(v, dict) and v.get("refresh_token"):
            return v
    except Exception:
        pass
    shape = f"길이 {len(raw)}자, 중괄호 {'있음' if '{' in raw else '없음'}, refresh_token 글자 {'있음' if 'refresh_token' in raw else '없음'}"
    raise SystemExit("YOUTUBE_TOKEN_JSON Secret 값이 올바른 토큰 파일 내용이 아닙니다 (" + shape + "). "
                     "get_youtube_token.py 가 만든 youtube_token.json 파일 내용을 통째로 넣어 주세요.")


def upload(video_path, meta, privacy="private", thumbnail=None, category="28"):
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload

    creds = Credentials.from_authorized_user_info(_token_info())
    yt = build("youtube", "v3", credentials=creds, cache_discovery=False)
    body = {
        "snippet": {"title": meta["title"], "description": meta["description"], "tags": meta["tags"],
                    "categoryId": category, "defaultLanguage": "ko", "defaultAudioLanguage": "ko"},
        "status": {"privacyStatus": privacy, "selfDeclaredMadeForKids": False, "containsSyntheticMedia": False},
    }
    req = yt.videos().insert(part="snippet,status", body=body,
                             media_body=MediaFileUpload(video_path, mimetype="video/mp4", resumable=True))
    resp = None
    while resp is None:
        _, resp = req.next_chunk()
    vid = resp["id"]
    print(f"[upload] https://youtube.com/shorts/{vid} ({resp['status']['privacyStatus']})")
    if thumbnail and os.path.exists(thumbnail):
        try:
            yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(thumbnail, mimetype="image/jpeg")).execute()
            print("[upload] 썸네일 지정 완료")
        except Exception as e:
            print(f"[upload] 썸네일 지정 실패 (첫 화면이 썸네일로 쓰임): {str(e)[:200]}")
    return vid
