"""Claude Code CLI 를 한 번 부르고 결과 글을 돌려준다."""
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def call_claude(prompt, log_path=None, tools=("WebSearch", "WebFetch"), max_turns=40, timeout=900):
    exe = shutil.which("claude")
    if not exe:
        raise SystemExit("claude 명령이 없습니다 (npm i -g @anthropic-ai/claude-code)")
    if not os.environ.get("CLAUDE_CODE_OAUTH_TOKEN") and not os.environ.get("ANTHROPIC_API_KEY"):
        raise SystemExit("CLAUDE_CODE_OAUTH_TOKEN 이 없습니다 (GitHub Secrets 확인)")
    cmd = [exe, "-p", "--output-format", "json", "--max-turns", str(max_turns),
           "--model", os.environ.get("CLAUDE_MODEL", "sonnet")] + (["--allowedTools", *tools] if tools else [])
    import time
    for attempt in range(3):  # 잠깐 막힘(한도·네트워크)이면 기다렸다 다시
        p = subprocess.run(cmd, input=prompt, text=True, capture_output=True, timeout=timeout, cwd=ROOT)
        if p.returncode == 0:
            break
        print(f"[claude] 실패 {attempt + 1}/3: {(p.stderr or p.stdout)[-300:]}")
        time.sleep(90 * (attempt + 1))
    if log_path:
        Path(log_path).write_text(p.stdout + "\n--- stderr ---\n" + p.stderr, encoding="utf-8")
    if p.returncode != 0:
        raise RuntimeError(f"claude 실행 실패 ({p.returncode}): {p.stderr[-800:] or p.stdout[-800:]}")
    res = json.loads(p.stdout)
    if res.get("is_error"):
        raise RuntimeError(f"claude 오류: {str(res.get('result'))[:800]}")
    return res["result"]


def extract_json(text):
    m = re.search(r"```(?:json)?\s*(\{.*\})\s*```", text, re.S)
    if m:
        text = m.group(1)
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end < 0:
        raise ValueError("JSON 을 찾지 못했습니다:\n" + text[:500])
    return json.loads(text[start:end + 1])
