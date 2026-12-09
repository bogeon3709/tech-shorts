"""해외 테크 커뮤니티 최근 반응 (last30days 조사 엔진, 키 없이). 실패하면 건너뜀."""
import os
import re
import subprocess
import sys
from pathlib import Path

SCRIPT = Path(os.environ.get("LAST30DAYS_DIR", Path.home() / "last30days")) / "skills/last30days/scripts/last30days.py"
TOPIC = ("new gadgets smartphones GPU AI launch", "technology,gadgets,hardware,apple,Android,nvidia,LocalLLaMA")


def collect(timeout=180, max_chars=6000):
    if not SCRIPT.exists():
        return None
    cmd = [sys.executable, "-I", str(SCRIPT), TOPIC[0], "--research-only", "--quick", "--days", "2",
           "--emit", "compact", "--no-browser-cookies", "--subreddits", TOPIC[1]]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, cwd=SCRIPT.parent)
    except Exception as e:
        print(f"[buzz] 건너뜀: {e}")
        return None
    text = re.sub(r"\x1b\[[0-9;]*m", "", r.stdout or "")
    start = text.find("# last30days")
    text = re.sub(r"<!--.*?-->", "", text[start:] if start >= 0 else text, flags=re.S).strip()
    if r.returncode != 0 or len(text) < 200:
        print(f"[buzz] 쓸 만한 결과 없음 ({len(text)}자)")
        return None
    print(f"[buzz] {len(text)}자 수집")
    return text[:max_chars]
