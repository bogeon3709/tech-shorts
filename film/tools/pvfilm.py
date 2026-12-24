"""로컬 미리보기: film.final 과 같은 props·소리로, 작은 크기 영상 + 장면 모음."""
import sys, json, shutil, subprocess, os
from pathlib import Path
sys.path.insert(0, __import__("os").path.abspath(__import__("os").path.join(__file__, "../../..")))
from pipeline import film, sfx
ep, frames = sys.argv[1], sys.argv[2]
scale = sys.argv[3] if len(sys.argv) > 3 else "0.33"
sp = film.load(ep); d = film.ep_dir(ep)
tm = json.loads((d / "voice" / "timing.json").read_text())
print("[자막 시각 고침]", film.sync_caps(tm, [l["cap"] for l in sp["lines"]], d / "voice" / "voice.flac")[0])
pub = film.RDIR / "public" / "film"
shutil.rmtree(pub, ignore_errors=True); pub.mkdir(parents=True)
work = Path("/tmp/pvwork"); work.mkdir(exist_ok=True)
vw = work / "voice.wav"
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(d / "voice" / "voice.flac"), str(vw)], check=True)
ev = [(0.05, "ding")] + [(max(0.0, tm["lines"][li]["start"] + off), kind) for li, off, kind in sp.get("sfx", []) if li < len(tm["lines"])]
mixed = sfx.mix(str(vw), ev, tm["duration"] + 1.2, str(work / "mix.wav"), str(work), amb=(d / "voice" / "amb.flac") if (d / "voice" / "amb.flac").exists() else None)
shutil.copy(mixed, pub / "audio.wav")
(pub / "3d").symlink_to(Path(frames).resolve())
counts = {p.name: len(list(p.glob("*.*"))) for p in Path(frames).glob("*") if p.is_dir()}
anc = json.loads((d / "voice" / "anchors.json").read_text())
props = {"timing": tm, "shots": {s["id"]: {"n": counts.get(s["id"], 0), "png": bool(s.get("transparent"))} for s in film.shots(ep)},
         "anchors": anc, "audio": "film/audio.wav", "style": sp.get("style", "select"), "durationInFrames": int((tm["duration"] + 1.2) * 30), "caps": [l.get("cap", "") for l in sp.get("lines", [])]}
(work / "props.json").write_text(json.dumps(props, ensure_ascii=False))
comp = "Film-" + ep.replace("_", "-")
br = ["--browser-executable", "/usr/bin/google-chrome"]
if "--still" in sys.argv:
    for fr_ in sys.argv[sys.argv.index("--still") + 1].split(","):
        subprocess.run(["npx", "remotion", "still", "src/index.ts", comp, f"/tmp/pvwork/s{int(fr_):05d}.jpg", "--frame", fr_, "--props", str(work / "props.json"),
                        "--image-format", "jpeg", "--scale", scale] + br, cwd=film.RDIR, check=True, capture_output=True)
    sys.exit()
if "--thumb" in sys.argv:
    subprocess.run(["npx", "remotion", "still", "src/index.ts", "Thumb-" + ep.replace("_", "-"), "/tmp/pvwork/thumb.jpg", "--frame", "0", "--props", str(work / "props.json"),
                    "--image-format", "jpeg"] + br, cwd=film.RDIR, check=True)
    sys.exit()
r = subprocess.run(["npx", "remotion", "render", "src/index.ts", comp, str(work / "pv.mp4"), "--props", str(work / "props.json"), "--scale", scale,
                "--codec", "h264", "--crf", "26", "--concurrency", "2", "--log", "verbose"] + br, cwd=film.RDIR, capture_output=True, text=True)
if r.returncode != 0:
    print("\n".join((r.stdout + r.stderr).splitlines()[-30:])); sys.exit(1)
qa = film.qa_problems(r.stdout + r.stderr)
print("[QA]", "통과" if not qa else f"{len(qa)}건")
for q in qa: print("  ", q)
film.sheet(work / "pv.mp4", work / "sheet.jpg", n=48, per_row=8)
print("done")
