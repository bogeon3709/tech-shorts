"""로컬 미리보기: python pv3d.py EP SHOT_ID frame1,frame2 [res] [samples] → /tmp/pv/SHOT/####"""
import sys, json, time
sys.path.insert(0, __import__("os").path.abspath(__import__("os").path.join(__file__, "../../..")))
from pipeline import film
ep, sid, frames = sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3].split(",")]
res = int(sys.argv[4]) if len(sys.argv) > 4 else 25
samp = int(sys.argv[5]) if len(sys.argv) > 5 else 16
t = time.time()
film.render(ep, "/tmp/pv", res=res, samples=samp, only=[(sid, f) for f in frames])
print("TIME", time.time() - t)
