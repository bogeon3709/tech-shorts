"""롱폼 '지구 개조'의 gibraltar 장면을 세로(쇼츠)로 다시 렌더 — 장면 코드는 2027-01-08_geohack/shot_gibraltar.py."""
import sys
from pathlib import Path
_D = Path(__file__).resolve().parents[1] / "2027-01-08_geohack"
sys.path.insert(0, str(_D))
import importlib.util
_spec = importlib.util.spec_from_file_location("gh_gibraltar", _D / "shot_gibraltar.py")
_m = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_m)
ANCHORS = []
build = _m.build
