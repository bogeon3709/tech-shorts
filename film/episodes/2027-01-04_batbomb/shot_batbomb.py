"""롱폼 '동물 무기'의 batbomb 장면을 세로(쇼츠)로 다시 렌더 — 장면 코드는 2027-01-02_animalwar/shot_batbomb.py."""
import sys
from pathlib import Path
_D = Path(__file__).resolve().parents[1] / "2027-01-02_animalwar"
sys.path.insert(0, str(_D))
import importlib.util
_spec = importlib.util.spec_from_file_location("aw_batbomb", _D / "shot_batbomb.py")
_m = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_m)
ANCHORS = []
build = _m.build
