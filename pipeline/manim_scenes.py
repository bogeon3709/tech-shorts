"""manim(3Blue1Brown 의 애니메이션 엔진, MIT)으로 원리 애니메이션 만들기. 글자 없이 그림만.

render(kind, v, dur, out_webm) → out_webm (배경 투명 webm) 또는 None
kind: m_wave(파동 합치기) / m_graph(그래프 그리기) / m_bits(디지털 신호)
"""
import shutil
import tempfile
from pathlib import Path

TEAL, ORANGE, WHITE, PURPLE, GREEN = "#2dd4bf", "#fb923c", "#f5f5f7", "#c084fc", "#4ade80"


def _setup(out_dir, name):
    from manim import config
    config.pixel_width, config.pixel_height = 1080, 1080
    config.frame_width = config.frame_height = 8.0
    config.frame_rate = 30
    config.transparent = True
    config.movie_file_extension = ".webm"
    config.media_dir = str(out_dir)
    config.output_file = name
    config.disable_caching = True
    config.verbosity = "ERROR"
    config.progress_bar = "none"


def _wave(v, dur):
    from manim import (FunctionGraph, Scene, Create, ReplacementTransform, VGroup, linear, UP, DOWN, np)
    mode = v.get("mode", "cancel")

    class S(Scene):
        def construct(self):
            k = 2.2
            a = FunctionGraph(lambda x: 0.9 * np.sin(k * x), x_range=[-3.8, 3.8], color=ORANGE, stroke_width=10).shift(UP * 2.3)
            sgn = -1 if mode == "cancel" else 1
            b = FunctionGraph(lambda x: sgn * 0.9 * np.sin(k * x), x_range=[-3.8, 3.8], color=TEAL, stroke_width=10)
            amp = 0.0 if mode == "cancel" else 1.8
            c = FunctionGraph(lambda x: amp * np.sin(k * x) + 0.001 * x, x_range=[-3.8, 3.8], color=WHITE, stroke_width=12).shift(DOWN * 2.3)
            t1 = dur * 0.3
            self.play(Create(a), run_time=t1, rate_func=linear)
            self.play(Create(b), run_time=t1, rate_func=linear)
            self.play(ReplacementTransform(VGroup(a.copy(), b.copy()), c), run_time=dur * 0.3)
            self.wait(max(0.1, dur - 3 * t1 - 0.05))
    return S


def _graph(v, dur):
    from manim import (Axes, Create, Dot, Scene, MoveAlongPath, linear, AnimationGroup, Flash, np)
    pts = [float(x) for x in (v.get("points") or [1, 2, 3, 5, 8, 13])][:12]
    top = max(pts) * 1.15 or 1

    class S(Scene):
        def construct(self):
            ax = Axes(x_range=[0, len(pts) - 1, 1], y_range=[0, top, top / 4], x_length=6.6, y_length=6.0,
                      axis_config={"color": "#55556a", "stroke_width": 4, "include_ticks": False})
            line = ax.plot_line_graph(list(range(len(pts))), pts, line_color=TEAL, stroke_width=10,
                                      vertex_dot_radius=0.09, vertex_dot_style={"color": WHITE})
            self.play(Create(ax), run_time=dur * 0.15)
            self.play(Create(line), run_time=dur * 0.6, rate_func=linear)
            d = Dot(ax.c2p(len(pts) - 1, pts[-1]), radius=0.16, color=ORANGE)
            self.add(d)
            self.play(Flash(d, color=ORANGE, line_length=0.4, num_lines=12), run_time=min(0.8, dur * 0.15))
            self.wait(max(0.1, dur * 0.1))
    return S


def _bits(v, dur):
    from manim import (Create, Line, Scene, VGroup, linear, Square, FadeIn, LEFT, RIGHT, UP, DOWN)
    bits = [int(c) for c in str(v.get("bits", "10110010")) if c in "01"][:12] or [1, 0, 1]

    class S(Scene):
        def construct(self):
            w = 7.0 / len(bits)
            segs, x = [], -3.5
            prev = bits[0]
            for b in bits:
                y = 1.2 if b else -1.2
                if b != prev:
                    segs.append(Line([x, -1.2 if b else 1.2, 0], [x, y, 0]))
                segs.append(Line([x, y, 0], [x + w, y, 0]))
                x += w
                prev = b
            wave = VGroup(*segs).set_stroke(GREEN, 10)
            boxes = VGroup(*[Square(side_length=w * 0.8).set_stroke(ORANGE if b else "#55556a", 6)
                             .set_fill(ORANGE if b else "#000000", 0.5 if b else 0).move_to([-3.5 + w * (i + 0.5), -2.9, 0])
                             for i, b in enumerate(bits)])
            self.play(Create(wave), run_time=dur * 0.55, rate_func=linear)
            self.play(FadeIn(boxes, lag_ratio=0.15), run_time=dur * 0.3)
            self.wait(max(0.1, dur * 0.15 - 0.05))
    return S


KINDS = {"m_wave": _wave, "m_graph": _graph, "m_bits": _bits}


def render(kind, v, dur, out_webm):
    try:
        tmp = Path(tempfile.mkdtemp())
        _setup(tmp, "clip")
        S = KINDS[kind](v or {}, max(1.0, float(dur)))
        S().render()
        found = list(tmp.rglob("clip.webm")) + list(tmp.rglob("clip.mov"))
        if not found:
            print(f"[manim] {kind} 결과 파일 없음")
            return None
        if found[0].suffix == ".webm":
            shutil.copy(found[0], out_webm)
        else:  # 투명 mov → 투명 webm (브라우저용)
            import subprocess
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(found[0]), "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p",
                            "-b:v", "3M", "-an", out_webm], check=True)
        print(f"[manim] {kind} {dur:.1f}초 완료")
        return out_webm
    except Exception as e:
        print(f"[manim] {kind} 실패: {str(e)[:200]}")
        return None
