"""원숭이 머리 이식 편의 홀로그램 원숭이 장면을 그대로 불러 씀 (화이트 언급 줄)."""
import sys, importlib.util
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import parts  # noqa: F401  (원숭이 부품 별칭 포함)
_spec = importlib.util.spec_from_file_location("hs_holo", Path(__file__).resolve().parent.parent / "2027-01-06_headswap" / "shot_holo.py")
_m = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_m)
ANCHORS = []
build = _m.build
