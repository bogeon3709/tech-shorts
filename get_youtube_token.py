"""YouTube 연결 토큰을 한 번 만드는 스크립트 (내 컴퓨터에서 실행).

사용법:
    1) client_secret.json 을 이 파일과 같은 폴더에 둔다
    2) python -m pip install google-auth-oauthlib google-api-python-client
    3) python get_youtube_token.py
    4) 브라우저에서 "테키의 테크해부" 채널을 고르고 허용
    5) 생긴 youtube_token.json 내용을 GitHub Secrets 의 YOUTUBE_TOKEN_JSON 에 붙여넣기
       (채팅에는 절대 붙여넣지 말 것)
"""
import json
import sys
from pathlib import Path

from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",       # 영상 업로드
    "https://www.googleapis.com/auth/youtube.force-ssl",    # 댓글 읽기·답글·숨김, 영상 정보 수정
    "https://www.googleapis.com/auth/yt-analytics.readonly",  # 조회수 통계 읽기
]

HERE = Path(__file__).resolve().parent
SECRET = HERE / "client_secret.json"
OUT = HERE / "youtube_token.json"


def main():
    if not SECRET.exists():
        sys.exit(f"client_secret.json 이 없어요. 이 폴더에 넣어주세요: {HERE}")

    flow = InstalledAppFlow.from_client_secrets_file(str(SECRET), SCOPES)
    print("브라우저가 열리면 '테키의 테크해부' 채널을 골라 허용해 주세요.")
    creds = flow.run_local_server(port=0, prompt="consent", access_type="offline")

    if not creds.refresh_token:
        sys.exit("refresh token 을 못 받았어요. 다시 실행해 주세요.")

    yt = build("youtube", "v3", credentials=creds)
    items = yt.channels().list(part="snippet", mine=True).execute().get("items", [])
    if not items:
        sys.exit("이 계정에 연결된 채널이 없어요. 로그인할 때 채널을 다시 골라주세요.")
    ch = items[0]
    title = ch["snippet"]["title"]
    handle = ch["snippet"].get("customUrl", "")

    OUT.write_text(creds.to_json(), encoding="utf-8")
    print()
    print(f"연결된 채널: {title} {handle}")
    print(f"토큰 저장: {OUT}")
    if "장마감" not in title:
        print("주의: 채널 이름이 '테키의 테크해부'가 아니에요. 다른 채널로 연결됐을 수 있어요.")
        print("      youtube_token.json 을 지우고 다시 실행해서 올바른 채널을 고르세요.")
    else:
        print("다음: youtube_token.json 내용을 GitHub Secrets 의 YOUTUBE_TOKEN_JSON 에 넣으세요.")


if __name__ == "__main__":
    main()
