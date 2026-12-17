"""롱폼 '죽음을 되돌리는 기술'의 brain 장면을 세로(쇼츠)로 다시 렌더 — 장면 코드는 2026-12-20_death/shot_brain.py."""
import sys
from pathlib import Path
_D = Path(__file__).resolve().parents[1] / "2026-12-20_death"
sys.path.insert(0, str(_D))
import importlib.util
_spec = importlib.util.spec_from_file_location("death_brain", _D / "shot_brain.py")
_m = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_m)
ANCHORS = []
build = _m.build
