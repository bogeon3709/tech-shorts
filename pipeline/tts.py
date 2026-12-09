"""내레이션 음성.

줄마다 따로 읽힌 뒤 앞뒤 무음을 잘라내고, 줄 사이에 짧은 쉼(GAP)만 넣어 이어 붙인다.
-> 각 줄이 몇 초에 시작하는지 정확히 알 수 있어 화면 전환이 목소리와 맞는다.
영어 약자·기호는 읽기 쉬운 한글로 바꿔 읽힌다 (자막은 그대로).
기본: Edge TTS (무료·비공식). 실패하면 gTTS 로 대신 만든다.
"""
import asyncio
import os
import re
import subprocess

VOICES = ["ko-KR-InJoonNeural", "ko-KR-HyunsuMultilingualNeural"]  # 앞에서부터 시도 (한국어 전용 음성 우선)
RATE = "+10%"
GAP = 0.18   # 줄 사이 쉼(초)
LEAD = 0.3   # 첫 대사 전 쉼 (시작 효과음과 겹치지 않게)
SR = 24000

# 음성에서만 바꿔 읽기 (긴 것부터 바꾼다)
SAY = {
    "S&P500": "에스앤피 오백", "S&P 500": "에스앤피 오백", "S&P": "에스앤피",
    "SK하이닉스": "에스케이하이닉스", "SK스퀘어": "에스케이스퀘어", "SK": "에스케이", "LG": "엘지",
    "AMD": "에이엠디", "TSMC": "티에스엠씨", "ASML": "에이에스엠엘", "ARM": "암홀딩스", "VIX": "빅스",
    "ETF": "이티에프", "AI": "에이아이", "GDP": "지디피", "CPI": "씨피아이", "PCE": "피씨이",
    "FOMC": "에프오엠씨", "Fed": "연준", "IPO": "아이피오", "JP모건": "제이피모건", "KRX": "한국거래소",
    "BTC": "비트코인", "ETH": "이더리움", "XRP": "리플", "%p": "퍼센트포인트", "&": " 앤 ",
    "↑": " 상승", "↓": " 하락", "→": ", ", "·": " ", "美": "미국", "中": "중국", "日": "일본",
}
_KEYS = sorted(SAY, key=len, reverse=True)


def speakable(text):
    for k in _KEYS:
        text = text.replace(k, SAY[k])
    text = re.sub(r"(?<![\d.])-(\d)", r"마이너스 \1", text)   # -6.4% -> 마이너스 6.4%
    text = re.sub(r"(?<![\d.])\+(\d)", r"플러스 \1", text)
    return re.sub(r"\s+", " ", text).strip()


def _duration(path):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", path]).decode())


WORDS = {}  # 파일 경로 -> [(단어, 시작초, 끝초)] (Edge 가 알려 주는 단어별 시간)
LAST_WORDS = []  # synthesize 후: 줄마다 [(단어, 시작초, 끝초)] (전체 음성 기준)


async def _edge_one(text, voice, path):
    import edge_tts
    proxy = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
    try:
        com = edge_tts.Communicate(text, voice, rate=RATE, proxy=proxy, boundary="WordBoundary")
    except TypeError:
        com = edge_tts.Communicate(text, voice, rate=RATE, proxy=proxy)
    words = []
    with open(path, "wb") as fh:
        async for ch in com.stream():
            if ch["type"] == "audio":
                fh.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                words.append((ch["text"], ch["offset"] / 1e7, (ch["offset"] + ch["duration"]) / 1e7))
    WORDS[path] = words


async def _edge_all(texts, voice, paths):
    sem = asyncio.Semaphore(4)

    async def one(t, p):
        async with sem:
            last = None
            for attempt in range(3):
                try:
                    await _edge_one(t, voice, p)
                    if os.path.getsize(p) > 1000:
                        return
                except Exception as e:
                    last = e
                await asyncio.sleep(2)
            raise RuntimeError(f"Edge TTS 실패: {t[:30]} ({last})")
    await asyncio.gather(*(one(t, p) for t, p in zip(texts, paths)))


def _trim(src, dst):
    """앞뒤 무음 제거 -> wav"""
    sil = "silenceremove=start_periods=1:start_threshold=-48dB:start_silence=0.03"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-af", f"{sil},areverse,{sil},areverse",
                    "-ar", str(SR), "-ac", "1", dst], check=True)
    return _duration(dst)


def _join(wavs, out):
    gap = out.replace(".wav", "_gap.wav")
    lead = out.replace(".wav", "_lead.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=mono",
                    "-t", str(GAP), gap], check=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=mono",
                    "-t", str(LEAD), lead], check=True)
    seq = [lead]
    for i, w in enumerate(wavs):
        seq.append(w)
        if i < len(wavs) - 1:
            seq.append(gap)
    lst = out.replace(".wav", "_list.txt")
    with open(lst, "w") as fh:
        fh.writelines(f"file '{os.path.abspath(p)}'\n" for p in seq)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out],
                   check=True)


def synthesize(lines, path):
    """lines: 읽을 문장 목록 -> (음성 파일 경로, 줄별 시작 시각, 전체 길이)"""
    base = os.path.splitext(path)[0]
    texts = [speakable(t) for t in lines]
    raws = [f"{base}_{i:02d}.mp3" for i in range(len(texts))]
    ok = False
    for voice in VOICES:
        try:
            asyncio.run(_edge_all(texts, voice, raws))
            print(f"[tts] Edge TTS {voice} {RATE}")
            ok = True
            break
        except Exception as e:
            print(f"[tts] {voice} 실패: {str(e)[:200]}")
    if not ok:
        print("[tts] 예비 음성(gTTS)으로 전환")
        from gtts import gTTS
        for t, p in zip(texts, raws):
            gTTS(t, lang="ko").save(p + ".slow.mp3")
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", p + ".slow.mp3", "-filter:a", "atempo=1.2", p],
                           check=True)
    wavs, starts, t = [], [], LEAD
    for i, r in enumerate(raws):
        w = f"{base}_{i:02d}.wav"
        d = _trim(r, w)
        wavs.append(w)
        starts.append(t)
        t += d + GAP
    LAST_WORDS.clear()
    for r, st in zip(raws, starts):
        ws = WORDS.get(r) or []
        z = ws[0][1] if ws else 0.0  # 앞 무음을 잘라냈으니 첫 단어를 0초로 맞춤
        LAST_WORDS.append([(w, st + a - z, st + b - z) for w, a, b in ws])
    out = base + ".wav"
    _join(wavs, out)
    total = _duration(out)
    for s, txt in zip(starts, texts):
        print(f"  [tts] {s:5.2f}s {txt}")
    return out, starts, total
