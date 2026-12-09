"""Remotion 렌더링 도우미: 입 모양 곡선, 글자 잘림 예외."""
import wave

FPS = 30


class TextOverflow(Exception):
    """화면 밖으로 나가거나, 칸보다 길거나, 다른 그림에 가려진 글자가 있음"""

    def __init__(self, problems):
        super().__init__("; ".join(problems))
        self.problems = problems


def mouth_curve(voice_wav, dur):
    """목소리 크기 -> 프레임마다 0~1 (진행자 입 모양)."""
    import numpy as np
    with wave.open(voice_wav) as w:
        sr, ch = w.getframerate(), w.getnchannels()
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32)
    if ch > 1:
        x = x.reshape(-1, ch).mean(axis=1)
    hop = sr // FPS
    n = int(dur * FPS)
    rms = np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2)) if i * hop < len(x) else 0.0 for i in range(n)])
    peak = np.percentile(rms[rms > 0], 95) if (rms > 0).any() else 1.0
    m = np.clip(rms / (peak + 1e-9), 0, 1)
    m = np.convolve(m, [0.25, 0.5, 0.25], mode="same")
    return [round(float(v), 3) for v in m]
