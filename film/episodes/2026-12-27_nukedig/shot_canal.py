"""롱폼 '미친 핵 계획들'의 canal 장면을 세로(쇼츠)로 다시 렌더 — 장면 코드는 2026-12-24_nuke/shot_canal.py."""
import sys
from pathlib import Path
_D = Path(__file__).resolve().parents[1] / "2026-12-24_nuke"
sys.path.insert(0, str(_D))
import importlib.util
_spec = importlib.util.spec_from_file_location("nuke_canal", _D / "shot_canal.py")
_m = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_m)
ANCHORS = []
build = _m.build
