"""롱폼 '인간이 만든 가장 위험한 물질'(2027-01-24_deadliest)의 장면을 세로로 다시 렌더. shots.json 의 "src" = 롱폼 장면 파일 이름."""
import sys, importlib.util
from pathlib import Path
_D = Path(__file__).resolve().parents[1] / "2027-01-24_deadliest"
sys.path.insert(0, str(_D))
ANCHORS = []


def build(s):
    spec = importlib.util.spec_from_file_location("de_" + s["src"], _D / f"shot_{s['src']}.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m.build(s)
