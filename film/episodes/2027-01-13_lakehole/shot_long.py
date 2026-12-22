"""롱폼 '땅을 잘못 팠더니'(2027-01-12_deephole)의 장면을 세로로 다시 렌더. shots.json 의 "src" = 롱폼 장면 파일 이름."""
import sys, importlib.util
from pathlib import Path
_D = Path(__file__).resolve().parents[1] / "2027-01-12_deephole"
sys.path.insert(0, str(_D))
ANCHORS = []


def build(s):
    spec = importlib.util.spec_from_file_location("dh_" + s["src"], _D / f"shot_{s['src']}.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m.build(s)
