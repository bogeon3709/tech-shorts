"""대본 줄 시각 → 컷 표(cuts.json)와 shots.json. python film/three/cuts.py EP"""
import json, sys, math
from pathlib import Path
EP = sys.argv[1]; D = Path(__file__).resolve().parents[1] / "episodes" / EP; FPS = 30
C = json.loads((D / "plan.json").read_text()); T = json.loads((D / "voice/timing.json").read_text()); LN = T["lines"]; n = len(LN)
at = lambda i: 0 if i <= 0 else (math.ceil((LN[i]["start"] - .05) * FPS) if i < n else int((T["duration"] + 1.2) * FPS))
cuts, need = [], {}
for a, b, L in C["cuts"]:           # [첫 줄, 끝 줄, [[장면, 시작 장] ...]]
    f0, f1 = at(a), at(b + 1); m = len(L)
    for j, (sid, off) in enumerate(L):
        x, y = f0 + round((f1 - f0) * j / m), f0 + round((f1 - f0) * (j + 1) / m)
        cuts.append({"id": sid, "f": x, "n": y - x, "off": off, "line": a})
        if not off or m == 1: need[sid] = max(need.get(sid, 0), off + y - x)
        else: need.setdefault(sid, 0)
for c in cuts: need[c["id"]] = max(need[c["id"]], c["off"] + c["n"])
main = {s: v for s, v in need.items()}
cost = C.get("cost", {})
json.dump({"cuts": cuts, "frames": main, "q": C.get("q", {})}, open(D / "cuts.json", "w"), ensure_ascii=False)
json.dump([{"id": s, "frames": v + 10, "cost": cost.get(s.split("-")[0], 1)} for s, v in main.items()], open(D / "shots.json", "w"), indent=0)
print(len(cuts), "컷", len(main), "장면", sum(v + 10 for v in main.values()), "장, 영상", at(n), "장")
