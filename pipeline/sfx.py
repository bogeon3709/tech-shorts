"""효과음·배경음악을 코드로 직접 만든다 (외부 음원 없음 -> 저작권 문제 없음).

- whoosh: 장면이 바뀔 때 "슉"
- ding:   첫 장면 큰 숫자, 막대·종목 수가 다 올라왔을 때 "띵"
- bgm:    잔잔한 배경 패드 + 은은한 박자 (목소리가 나올 때 자동으로 작아진다)
mix(voice_wav, events, dur, out_wav) 로 최종 소리를 만든다.
"""
import subprocess
import wave

import numpy as np

SR = 44100


def _write(path, x):
    x = np.clip(x, -1, 1)
    pcm = (x * 32767).astype(np.int16)
    if pcm.ndim == 1:
        pcm = np.stack([pcm, pcm], axis=1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def _env(n, attack, release):
    e = np.ones(n)
    a, r = int(attack * SR), int(release * SR)
    if a:
        e[:a] = np.linspace(0, 1, a)
    if r:
        e[-r:] *= np.linspace(1, 0, r)
    return e


def whoosh(dur=0.38, seed=1):
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    noise = rng.standard_normal(n)
    # 공진 필터가 위로 쓸고 올라가는 느낌: 이동 평균 길이를 줄여가며 고음을 열어준다
    out = np.zeros(n)
    acc = 0.0
    for i in range(n):
        k = 0.02 + 0.5 * (i / n) ** 1.5
        acc += k * (noise[i] - acc)
        out[i] = acc
    shape = np.sin(np.linspace(0, np.pi, n)) ** 1.6
    return out / (np.abs(out).max() + 1e-9) * shape * 0.55


def ding(freq=1318.5, dur=0.9):
    t = np.arange(int(dur * SR)) / SR
    tone = (np.sin(2 * np.pi * freq * t) + 0.45 * np.sin(2 * np.pi * freq * 2.01 * t)
            + 0.2 * np.sin(2 * np.pi * freq * 3.02 * t))
    return tone * np.exp(-t * 6.0) * _env(len(t), 0.004, 0.05) * 0.32


def _tone(freq, dur, vol=0.3, decay=18.0):
    t = np.arange(int(dur * SR)) / SR
    return np.sin(2 * np.pi * freq * t) * np.exp(-t * decay) * _env(len(t), 0.002, 0.01) * vol


def beep():  # "띡" 지문·인식 성공
    return _tone(2093, 0.09, 0.3, 8)


def tap():  # "톡" 화면 터치
    rng = np.random.default_rng(3)
    n = int(0.05 * SR)
    x = rng.standard_normal(n) * np.exp(-np.arange(n) / SR * 120)
    return x * 0.35 + _tone(900, 0.05, 0.25, 60)


def pay():  # "삐빅" 카드 결제
    a, b = _tone(1760, 0.08, 0.28, 6), _tone(2349, 0.12, 0.28, 6)
    gap = np.zeros(int(0.03 * SR))
    return np.concatenate([a, gap, b])


def shutter():  # "찰칵"
    rng = np.random.default_rng(7)
    def click(n_ms, vol):
        n = int(n_ms / 1000 * SR)
        return rng.standard_normal(n) * np.exp(-np.arange(n) / SR * 200) * vol
    return np.concatenate([click(30, 0.5), np.zeros(int(0.06 * SR)), click(40, 0.4)])


def pop():  # "뽁" 등장
    t = np.arange(int(0.12 * SR)) / SR
    f = 300 + 900 * np.exp(-t * 40)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 30) * 0.35


def boom():  # "쿵" 강조
    t = np.arange(int(0.5 * SR)) / SR
    f = 110 * np.exp(-t * 4) + 40
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7) * 0.6


SOUNDS = {"beep": beep, "tap": tap, "pay": pay, "shutter": shutter, "pop": pop, "boom": boom}


def _note(freq, dur, vol):
    t = np.arange(int(dur * SR)) / SR
    x = (np.sin(2 * np.pi * freq * t) + 0.3 * np.sin(2 * np.pi * freq * 2 * t) * np.exp(-t * 3)
         + 0.15 * np.sin(2 * np.pi * freq * 0.5 * t))
    return x * _env(len(t), 0.25, 0.6) * vol


def bgm(dur, bpm=96, seed=0):
    """Am - F - C - G 진행의 잔잔한 패드 + 낮은 킥 + 부드러운 하이햇."""
    n = int(dur * SR)
    beat = 60 / bpm
    out = np.zeros(n + int(SR * (60 / bpm * 4 + 3)))   # 마지막 마디 꼬리가 넘쳐도 되게
    bar = beat * 4
    chords = [[220.0, 261.63, 329.63], [174.61, 220.0, 261.63], [196.0, 261.63, 329.63], [196.0, 246.94, 293.66]]
    bass = [110.0, 87.31, 130.81, 98.0]
    rng = np.random.default_rng(seed)
    t0, i = 0.0, 0
    while t0 < dur:
        s = int(t0 * SR)
        for f in chords[i % 4]:
            x = _note(f, bar + 0.6, 0.07)
            out[s:s + len(x)] += x
        b = _note(bass[i % 4], bar, 0.09)
        out[s:s + len(b)] += b
        for k in range(4):  # 박자마다 낮은 킥, 반박자마다 하이햇
            ks = int((t0 + k * beat) * SR)
            kt = np.arange(int(0.25 * SR)) / SR
            kick = np.sin(2 * np.pi * (55 + 60 * np.exp(-kt * 30)) * kt) * np.exp(-kt * 14) * 0.22
            out[ks:ks + len(kick)] += kick
            for h in (0.5,):
                hs = int((t0 + (k + h) * beat) * SR)
                hl = int(0.05 * SR)
                hat = rng.standard_normal(hl) * np.exp(-np.arange(hl) / SR * 80) * 0.03
                hat = np.diff(np.concatenate([[0], hat]))  # 고음만
                out[hs:hs + hl] += hat
        t0 += bar
        i += 1
    out = out[:n]
    fade = int(1.0 * SR)
    out[:fade] *= np.linspace(0, 1, fade)
    out[-fade:] *= np.linspace(1, 0, fade)
    return out / (np.abs(out).max() + 1e-9) * 0.5


def mix(voice_wav, events, dur, out_wav, workdir, amb=None):
    """events: [(초, "whoosh"|"ding")]. 배경음은 목소리가 나오면 자동으로 줄어든다(사이드체인)."""
    fx = np.zeros(int((dur + 1) * SR))
    for t, kind in events:
        x = whoosh(seed=int(t * 10)) if kind == "whoosh" else SOUNDS[kind]() if kind in SOUNDS else ding()
        s = int(max(0, t) * SR)
        e = min(len(fx), s + len(x))
        fx[s:e] += x[:e - s]
    _write(f"{workdir}/fx.wav", fx * 0.9)
    _write(f"{workdir}/bgm.wav", bgm(dur + 0.5))
    flt = ("[0:a]aresample=44100,aformat=channel_layouts=stereo,asplit=2[v][vkey];"
           "[2:a]volume=0.32,aformat=channel_layouts=stereo[b];"
           "[b][vkey]sidechaincompress=threshold=0.02:ratio=8:attack=20:release=400[bd];"
           "[1:a]volume=1.0[f];"
           "[v][bd][f]amix=inputs=3:normalize=0:duration=longest,alimiter=limit=0.95[out]")
    extra = []
    if amb:  # 현장 소리(엔진·바다·기차 등): 말할 때는 작게, 쉴 때는 크게. 12/25 엔진 소리가 말과 같은 크기라 말이 묻힘 → 말이 13dB 이상 크게
        extra = ["-i", str(amb)]
        flt = flt.replace("asplit=2[v][vkey];", "asplit=3[v][vkey][akey];").replace("volume=0.32", "volume=0.22").replace("[v][bd][f]amix=inputs=3", "[v][bd][f][ad]amix=inputs=4")
        flt = "[3:a]aresample=44100,acompressor=threshold=0.12:ratio=4:attack=30:release=400,volume=0.32,equalizer=f=1800:t=o:w=2.4:g=-8,aformat=channel_layouts=stereo[a0];[a0][akey]sidechaincompress=threshold=0.01:ratio=12:attack=8:release=500[ad];" + flt
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", voice_wav, "-i", f"{workdir}/fx.wav",
                    "-i", f"{workdir}/bgm.wav", *extra, "-filter_complex", flt, "-map", "[out]", "-t", f"{dur:.3f}",
                    out_wav], check=True)
    return out_wav
