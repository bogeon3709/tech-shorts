"""빈 프레임을 가장 가까운 렌더 프레임으로 채움 (미리보기용 심볼릭 링크)."""
import sys, json, os
from pathlib import Path
src = Path(sys.argv[1]); shots = json.load(open(sys.argv[2]))
for s in shots:
    d = src / s["id"]
    ext = "png" if s.get("transparent") else "jpg"
    have = sorted(int(p.stem) for p in d.glob(f"*.{ext}") if not p.is_symlink())
    if not have: continue
    for f in range(s["frames"]):
        p = d / f"{f:04d}.{ext}"
        if p.exists(): continue
        near = min(have, key=lambda h: abs(h - f))
        os.symlink(d / f"{near:04d}.{ext}", p)
    print(s["id"], len(have), "rendered")
