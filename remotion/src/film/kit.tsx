// film 디자인 시스템: 참고 영상(어두운 남색 바탕 + 단어 선택 상자 자막 + 3D 편집 타임라인 + 단계 배지)의 조각들.
// 각 편(EP.tsx)이 이 조각들을 골라 그 편만의 구성으로 쓴다.
import React from "react";
import { AbsoluteFill, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";

export const W = 1080, H = 1920, SAFE = 110, FPS = 30;
export const SANS = "'Noto Sans CJK KR', 'Noto Sans KR', 'Apple SD Gothic Neo', sans-serif";
export const MONO = "'DejaVu Sans Mono', 'Noto Sans Mono CJK KR', monospace";
export const T = {
  bg: "#0b0e14", bg2: "#121722", line: "#ffffff14", text: "#f4f5f7", dim: "#6c7280", dim2: "#9aa0ab",
  gold: "#d9b45a", gold2: "#f2d27a", blue: "#3d7bff", spark: "#ff6b4a", cool: "#9cc7ff",
};

export type Word = { t0: number; t1: number; text: string; key: boolean };
export type Line = { i: number; start: number; end: number; next: number; tts: string; words: Word[] };
export type Timing = { duration: number; lines: Line[]; env: number[] };
export type FilmProps = { timing: Timing; shots: Record<string, { n: number; png: boolean }>; anchors: Record<string, Record<string, number[][]>>; audio: string; durationInFrames: number };

export const ease = (x: number) => { const t = Math.min(1, Math.max(0, x)); return t * t * (3 - 2 * t); };
export const eo = (x: number) => { const t = Math.min(1, Math.max(0, x)); return 1 - Math.pow(1 - t, 3); };
export const sp = (f: number, at: number, fps = FPS, damping = 16, stiffness = 150) => spring({ frame: f - at, fps, config: { damping, stiffness } });
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));

// 줄 시각 도우미
export const lineAt = (tm: Timing, t: number) => [...tm.lines].reverse().find((l) => l.start <= t + 0.03);
export const L = (tm: Timing, i: number) => tm.lines[Math.min(i, tm.lines.length - 1)];
export const fr = (sec: number) => Math.round(sec * FPS);

const _cv = typeof document !== "undefined" ? document.createElement("canvas").getContext("2d") : null;
export const textW = (t: string, px: number, weight = 800, font = SANS) => {
  if (!_cv) return t.length * px * 0.9;
  _cv.font = `${weight} ${px}px ${font}`;
  return _cv.measureText(t).width;
};

// ---------------------------------------------------------------- 바탕: 어두운 남색 + 은은한 빛
export const Backdrop: React.FC<{ hue?: string }> = ({ hue = "#1b2a4a" }) => {
  const f = useCurrentFrame();
  const x = 50 + 6 * Math.sin(f / 140), y = 38 + 4 * Math.cos(f / 170);
  return (
    <AbsoluteFill style={{ background: T.bg }}>
      <AbsoluteFill style={{ background: `radial-gradient(ellipse 90% 60% at ${x}% ${y}%, ${hue}88 0%, transparent 70%)` }} />
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 50%, transparent 55%, rgba(0,0,0,0.6) 100%)" }} />
    </AbsoluteFill>
  );
};

// 미세한 필름 결 (화면이 너무 깨끗해 보이지 않게)
export const Grain: React.FC<{ o?: number }> = ({ o = 0.05 }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ pointerEvents: "none", opacity: o, mixBlendMode: "overlay" }}>
      <svg width={W} height={H}>
        <filter id="gr"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed={f % 30} /></filter>
        <rect width={W} height={H} filter="url(#gr)" />
      </svg>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- 위쪽 자막: 짧은 구절씩, 지난 단어 회색, 지금 단어 흰색, 핵심어는 선택 상자
type Phrase = { words: Word[]; t0: number; t1: number };
export const phrases = (tm: Timing, maxChars = 11, maxWords = 3): Phrase[] => {
  const out: Phrase[] = [];
  for (const ln of tm.lines) {
    let cur: Word[] = [];
    const push = () => { if (cur.length) out.push({ words: cur, t0: cur[0].t0, t1: 0 }); cur = []; };
    for (const w of ln.words) {
      const len = cur.reduce((s, x) => s + x.text.length + 1, 0) + w.text.length;
      if (cur.length && (len > maxChars || cur.length >= maxWords)) push();
      cur.push(w);
      if (/[,.?!]$/.test(w.text)) push();
    }
    push();
  }
  for (let i = 0; i < out.length; i++) out[i].t1 = i + 1 < out.length ? out[i + 1].t0 : out[i].words[out[i].words.length - 1].t1 + 0.6;
  return out;
};

const Handles: React.FC<{ c: string }> = ({ c }) => (
  <>
    {[[-6, -6], ["calc(100% - 6px)", "calc(100% - 6px)"]].map(([l, t], k) => (
      <span key={k} style={{ position: "absolute", left: l as any, top: t as any, width: 12, height: 12, borderRadius: 6, background: "#fff", border: `2.5px solid ${c}` }} />
    ))}
  </>
);

export const Captions: React.FC<{ tm: Timing; top?: number; size?: number; hide?: (t: number) => boolean }> = ({ tm, top = 150, size = 76, hide }) => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const ps = React.useMemo(() => phrases(tm), [tm]);
  const p = [...ps].reverse().find((x) => x.t0 <= t + 0.02);
  if (!p || t > p.t1 || (hide && hide(t))) return null;
  const inP = sp(f, fr(p.t0), FPS, 18, 220);
  return (
    <div style={{ position: "absolute", left: SAFE, top, width: W - 2 * SAFE, display: "flex", flexWrap: "wrap", justifyContent: "center",
      gap: "4px 20px", fontFamily: SANS, fontSize: size, fontWeight: 700, lineHeight: 1.28, letterSpacing: -1,
      transform: `translateY(${(1 - inP) * 14}px)`, opacity: Math.min(1, inP * 1.5) }}>
      {p.words.map((w, i) => {
        const shown = t >= w.t0 - 0.03;
        const now = t >= w.t0 - 0.03 && (t < w.t1 || i === p.words.length - 1);
        const ps_ = sp(f, fr(w.t0), FPS, 20, 260);
        const col = !shown ? "transparent" : now || w.key ? T.text : T.dim;
        return (
          <span key={i} style={{ position: "relative", color: col, padding: w.key && shown ? "0 12px" : 0, opacity: shown ? 1 : 0,
            textShadow: "0 2px 18px rgba(0,0,0,0.8)" }}>
            {w.key && shown && (
              <span style={{ position: "absolute", inset: "6px 0 2px 0", border: `2.5px solid ${T.blue}`, background: "rgba(61,123,255,0.14)",
                transform: `scaleX(${ps_})`, transformOrigin: "0 50%" }}>
                <Handles c={T.blue} />
              </span>
            )}
            <span style={{ position: "relative" }}>{w.text}</span>
          </span>
        );
      })}
    </div>
  );
};

// ---------------------------------------------------------------- 3D 렌더 이미지 묶음 재생
export const Shot: React.FC<{ id: string; shots: FilmProps["shots"]; from: number; to?: number; local: number; dur: number;
  style?: React.CSSProperties; loop?: boolean }> = ({ id, shots, from, to, local, dur, style, loop }) => {
  const s = shots[id];
  if (!s || !s.n) return <div style={{ position: "absolute", inset: 0, ...style }} />;
  const end = Math.min(s.n - 1, to ?? s.n - 1);
  const span = end - from;
  let k = from + Math.round(local);
  if (loop) k = from + (Math.round(local) % Math.max(1, span + 1));
  k = Math.max(from, Math.min(end, k));
  const src = staticFile(`film/3d/${id}/${String(k).padStart(4, "0")}.${s.png ? "png" : "jpg"}`);
  return <Img src={src} style={{ position: "absolute", left: 0, top: 0, width: W, height: H, ...style }} />;
};

// ---------------------------------------------------------------- 큰 숫자 상자 (아이콘 + 숫자)
export const CounterBox: React.FC<{ x: number; y: number; text: string; icon?: React.ReactNode; on: number; size?: number; color?: string }> =
  ({ x, y, text, icon, on, size = 112, color = T.text }) => {
    const tw = textW(text, size, 700, MONO) + (icon ? size * 0.9 : 0) + 70;
    return (
      <div style={{ position: "absolute", left: x - tw / 2, top: y, width: tw, height: size * 1.32, borderRadius: 26,
        background: "linear-gradient(180deg, rgba(30,34,44,0.92), rgba(14,16,22,0.94))", border: "2px solid #ffffff22",
        boxShadow: "0 20px 60px rgba(0,0,0,0.6), inset 0 1px 0 #ffffff22", display: "flex", alignItems: "center", justifyContent: "center", gap: 18,
        transform: `scale(${0.8 + 0.2 * on}) translateY(${(1 - on) * 30}px)`, opacity: Math.min(1, on * 1.4) }}>
        {icon}
        <span style={{ fontFamily: MONO, fontWeight: 700, fontSize: size, color, letterSpacing: -2 }}>{text}</span>
      </div>
    );
  };

export const IconSpeaker: React.FC<{ s?: number }> = ({ s = 80 }) => (
  <svg width={s} height={s} viewBox="0 0 24 24" fill="none" stroke="#f4f5f7" strokeWidth={2} strokeLinecap="round" strokeLinejoin="round">
    <path d="M11 5 6 9H3v6h3l5 4z" fill="#f4f5f7" /><path d="M15.5 8.5a5 5 0 0 1 0 7" /><path d="M18.5 5.5a9 9 0 0 1 0 13" />
  </svg>
);
export const IconTimer: React.FC<{ s?: number }> = ({ s = 80 }) => (
  <svg width={s} height={s} viewBox="0 0 24 24" fill="none" stroke="#f4f5f7" strokeWidth={2} strokeLinecap="round">
    <circle cx="12" cy="13" r="8" /><path d="M12 9v4l2.5 2" /><path d="M10 2h4" />
  </svg>
);
export const IconAngle: React.FC<{ s?: number }> = ({ s = 80 }) => (
  <svg width={s} height={s} viewBox="0 0 24 24" fill="none" stroke="#f4f5f7" strokeWidth={2} strokeLinecap="round">
    <path d="M4 20h16" /><path d="M4 20 16 6" /><path d="M10 20a6 6 0 0 0-1.8-4.3" />
  </svg>
);

// ---------------------------------------------------------------- 스톱워치 (사실적인 다이얼)
export const Stopwatch: React.FC<{ x: number; y: number; r: number; p: number; label?: string; unit?: string; on: number }> = ({ x, y, r, p, label, unit, on }) => {
  const ticks = Array.from({ length: 60 }).map((_, k) => {
    const a = (k / 60) * Math.PI * 2 - Math.PI / 2, long = k % 5 === 0;
    const r1 = r * 0.86, r2 = r * (long ? 0.72 : 0.79);
    return <line key={k} x1={r + r1 * Math.cos(a)} y1={r + r1 * Math.sin(a)} x2={r + r2 * Math.cos(a)} y2={r + r2 * Math.sin(a)}
      stroke={long ? "#fff" : "#ffffff88"} strokeWidth={long ? 3.5 : 1.6} />;
  });
  const a = p * Math.PI * 2 - Math.PI / 2;
  return (
    <div style={{ position: "absolute", left: x - r, top: y - r - r * 0.18, width: 2 * r, height: 2 * r * 1.18, opacity: Math.min(1, on * 1.4),
      transform: `scale(${0.85 + 0.15 * on})` }}>
      <svg width={2 * r} height={2 * r * 1.18} viewBox={`0 ${-r * 0.18 * 2} ${2 * r} ${2 * r * 1.18}`} style={{ overflow: "visible" }}>
        <defs>
          <radialGradient id="swf" cx="50%" cy="40%" r="60%"><stop offset="0" stopColor="#2a2f3a" /><stop offset="1" stopColor="#0d0f14" /></radialGradient>
          <linearGradient id="swr" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#e9ecf2" /><stop offset="0.5" stopColor="#7d838f" /><stop offset="1" stopColor="#d5d9e0" /></linearGradient>
        </defs>
        <rect x={r - r * 0.1} y={-r * 0.3} width={r * 0.2} height={r * 0.22} rx={4} fill="url(#swr)" />
        <circle cx={r} cy={r} r={r} fill="url(#swr)" />
        <circle cx={r} cy={r} r={r * 0.92} fill="url(#swf)" />
        {ticks}
        <line x1={r} y1={r} x2={r + r * 0.78 * Math.cos(a)} y2={r + r * 0.78 * Math.sin(a)} stroke={T.spark} strokeWidth={4} strokeLinecap="round" />
        <circle cx={r} cy={r} r={r * 0.06} fill={T.spark} />
        {unit && <text x={r} y={r * 1.42} textAnchor="middle" fontFamily={MONO} fontSize={r * 0.17} fill="#ffffffcc">{unit}</text>}
      </svg>
      {label && <div style={{ position: "absolute", left: 0, width: 2 * r, top: 2 * r * 1.18 + 8, textAlign: "center", fontFamily: MONO, fontSize: 26, color: T.dim2 }}>{label}</div>}
    </div>
  );
};

// ---------------------------------------------------------------- 고정폭 라벨 + 지시선 (glass.layer 처럼)
export const MonoTag: React.FC<{ ax: number; ay: number; x: number; y: number; text: string; sub?: string; on: number; color?: string; align?: "left" | "right" }> =
  ({ ax, ay, x, y, text, sub, on, color = T.gold2, align = "left" }) => {
    if (on <= 0.01) return null;
    const tw = Math.max(textW(text, 30, 700, MONO), sub ? textW(sub, 24, 500, SANS) : 0) + 8;
    const bx = align === "left" ? x : x - tw;
    const lx = align === "left" ? x - 12 : x + 12;
    const dash = 600;
    return (
      <div style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>
        <svg width={W} height={H} style={{ position: "absolute", left: 0, top: 0 }}>
          <circle cx={ax} cy={ay} r={7 * on} fill={color} />
          <circle cx={ax} cy={ay} r={18 * on} fill="none" stroke={color} strokeWidth={2} opacity={0.5} />
          <path d={`M${ax},${ay} L${lx},${y + 20} `} stroke={color} strokeWidth={2} fill="none" strokeDasharray={dash} strokeDashoffset={dash * (1 - on)} />
        </svg>
        <div style={{ position: "absolute", left: bx, top: y, opacity: on, transform: `translateX(${(1 - on) * (align === "left" ? 16 : -16)}px)` }}>
          <div style={{ fontFamily: MONO, fontSize: 30, fontWeight: 700, color, whiteSpace: "nowrap", textAlign: align }}>{text}</div>
          {sub && <div style={{ fontFamily: SANS, fontSize: 25, fontWeight: 500, color: T.dim2, marginTop: 4, whiteSpace: "nowrap", textAlign: align }}>{sub}</div>}
        </div>
      </div>
    );
  };

// ---------------------------------------------------------------- 단계 배지 + 진행 막대 (첫 번째 참고 영상)
export const StepPill: React.FC<{ n: number; title: string; sub?: string; on: number; y?: number; color?: string }> = ({ n, title, sub, on, y = 1330, color = T.spark }) => (
  <div style={{ position: "absolute", left: SAFE, top: y, opacity: Math.min(1, on * 1.5), transform: `translateY(${(1 - on) * 24}px)` }}>
    <div style={{ display: "inline-flex", alignItems: "center", gap: 22, padding: "14px 40px 14px 14px", borderRadius: 70,
      background: "rgba(30,31,36,0.86)", border: "1.5px solid #ffffff1c", boxShadow: "0 18px 50px rgba(0,0,0,0.5)", backdropFilter: "blur(6px)" }}>
      <div style={{ width: 70, height: 70, borderRadius: 35, background: color, display: "flex", alignItems: "center", justifyContent: "center",
        fontFamily: SANS, fontWeight: 800, fontSize: 38, color: "#fff" }}>{n}</div>
      <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: 58, color: "#fff", letterSpacing: -1, whiteSpace: "nowrap" }}>{title}</div>
    </div>
    {sub && <div style={{ marginTop: 16, marginLeft: 10, fontFamily: MONO, fontSize: 25, color: "#ff8f73", whiteSpace: "nowrap" }}>{sub}</div>}
  </div>
);

export const Progress: React.FC<{ k: number; n: number; fill: number; on: number; y?: number }> = ({ k, n, fill, on, y = 96 }) => (
  <div style={{ position: "absolute", left: SAFE - 30, top: y, width: W - 2 * SAFE + 60, opacity: on }}>
    <div style={{ display: "flex", alignItems: "center", gap: 18, padding: "14px 22px", borderRadius: 30, background: "rgba(22,23,28,0.82)", border: "1.5px solid #ffffff14" }}>
      <div style={{ fontFamily: MONO, fontSize: 22, color: "#fff", whiteSpace: "nowrap" }}>{String(k + 1).padStart(2, "0")}/{String(n).padStart(2, "0")}</div>
      <div style={{ flex: 1, display: "flex", gap: 8 }}>
        {Array.from({ length: n }).map((_, i) => (
          <div key={i} style={{ flex: 1, height: 5, borderRadius: 3, background: "#ffffff26", overflow: "hidden" }}>
            <div style={{ width: `${i < k ? 100 : i === k ? fill * 100 : 0}%`, height: 5, background: i === k ? T.spark : "#ffffffdd" }} />
          </div>
        ))}
      </div>
    </div>
  </div>
);

// ---------------------------------------------------------------- 빛 쓸기 전환 (단계가 바뀔 때)
export const LightSweep: React.FC<{ at: number; dur?: number }> = ({ at, dur = 16 }) => {
  const f = useCurrentFrame() - at;
  if (f < 0 || f > dur) return null;
  const p = f / dur;
  const x = lerp(-30, 130, eo(p));
  return (
    <AbsoluteFill style={{ pointerEvents: "none", mixBlendMode: "screen",
      background: `linear-gradient(100deg, transparent ${x - 22}%, rgba(255,240,210,0.0) ${x - 12}%, rgba(255,236,200,0.85) ${x}%, rgba(255,240,210,0.0) ${x + 6}%, transparent ${x + 14}%)`,
      opacity: Math.sin(p * Math.PI) }} />
  );
};

// ---------------------------------------------------------------- 불꽃 표시 (재생선 위): 주황 점 + 퍼지는 고리 (로고 아님)
export const Spark: React.FC<{ x: number; y: number; s?: number; f: number }> = ({ x, y, s = 1, f }) => {
  const rays = Array.from({ length: 10 }).map((_, k) => {
    const a = (k / 10) * Math.PI * 2;
    const L1 = 10 * s, L2 = (k % 2 ? 22 : 30) * s * (0.85 + 0.15 * Math.sin(f / 5 + k));
    return <line key={k} x1={Math.cos(a) * L1} y1={Math.sin(a) * L1} x2={Math.cos(a) * L2} y2={Math.sin(a) * L2} stroke={T.spark} strokeWidth={4 * s} strokeLinecap="round" />;
  });
  return (
    <svg width={100} height={100} style={{ position: "absolute", left: x - 50, top: y - 50, overflow: "visible", filter: `drop-shadow(0 0 ${12 * s}px ${T.spark})` }}>
      <g transform="translate(50,50)">{rays}<circle r={7 * s} fill={T.spark} /></g>
    </svg>
  );
};

// ---------------------------------------------------------------- 파형 (SVG path)
export const wavePath = (w: number, h: number, fn: (x: number) => number, n = 300) => {
  let d = "";
  for (let i = 0; i <= n; i++) {
    const x = (i / n) * w;
    const y = h / 2 - fn(i / n) * h / 2;
    d += (i ? "L" : "M") + x.toFixed(1) + "," + y.toFixed(1);
  }
  return d;
};

// 금색 막대 파형 (음성 봉투에서)
export const EnvBars: React.FC<{ env: number[]; f: number; w: number; h: number; pxPerFrame?: number; color?: string; gain?: number }> =
  ({ env, f, w, h, pxPerFrame = 6, color = T.gold, gain = 1.5 }) => {
    const bars: React.ReactNode[] = [];
    const half = Math.ceil(w / 2 / pxPerFrame);
    for (let d = -half; d <= half; d++) {
      const k = f + d;
      if (k < 0 || k >= env.length) continue;
      const a = Math.max(0.03, Math.min(1, (env[k] || 0) * gain * (0.75 + 0.25 * Math.sin(k * 2.7))));
      const x = w / 2 + d * pxPerFrame;
      bars.push(<rect key={d} x={x - 1.5} y={h / 2 - (a * h) / 2} width={3} height={a * h} rx={1.5} fill={color} opacity={d <= 0 ? 1 : 0.55} />);
    }
    return <svg width={w} height={h} style={{ overflow: "visible" }}>{bars}</svg>;
  };
