import sys, json
sys.path.insert(0, __import__("os").path.abspath(__import__("os").path.join(__file__, "../../..")))
from pipeline import film
ep = sys.argv[1]; step = int(sys.argv[2])
jobs = []
for s in film.shots(ep):
    fs = list(range(0, s["frames"], step)) + [s["frames"] - 1]
    jobs += [(s["id"], f) for f in sorted(set(fs))]
film.render(ep, sys.argv[3] if len(sys.argv) > 3 else "/tmp/pvall", res=25, samples=12, only=jobs)
