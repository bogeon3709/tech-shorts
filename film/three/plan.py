"""shots.json → 조각 목록 (조각마다 장면 하나, 무게를 고르게). python plan.py EP 조각수 [장면,장면]"""
import json, sys
from pathlib import Path
ep, n = sys.argv[1], int(sys.argv[2]); only = [x for x in (sys.argv[3] if len(sys.argv) > 3 else "").split(",") if x]
S = [s for s in json.loads((Path(__file__).resolve().parents[1] / "episodes" / ep / "shots.json").read_text()) if not only or s["id"] in only]
per = sum(s["frames"] * s["cost"] for s in S) / n; G = {}
for s in S: G.setdefault(s["id"].split("-")[0], []).append(s)
out = []
for sc, L in G.items():
    tot = sum(s["frames"] * s["cost"] for s in L); m = max(1, round(tot / per)); each = tot / m; cur, acc = [], 0
    for s in L:
        a = 0; name = s["id"].split("-", 1)[1]
        while a < s["frames"]:
            k = min(s["frames"] - a, max(1, round((each - acc) / s["cost"]))); cur.append(f"{name}:{a}-{a+k}"); a += k; acc += k * s["cost"]
            if acc >= each - .5: out.append({"k": f"{sc}-{len(out)}", "s": sc, "l": " ".join(cur)}); cur, acc = [], 0
    if cur: out.append({"k": f"{sc}-{len(out)}", "s": sc, "l": " ".join(cur)})
print("m=" + json.dumps(out))
