// film 디자인 시스템: 참고 영상(어두운 남색 바탕 + 단어 선택 상자 자막 + 3D 편집 타임라인 + 단계 배지)의 조각들.
// 각 편(EP.tsx)이 이 조각들을 골라 그 편만의 구성으로 쓴다.
import React from "react";
import { AbsoluteFill, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { ACC, useBlink, useLook } from "./styles";
import { FilmQA } from "./FilmQA";
export { FilmStyle, LOOKS } from "./styles";
export type { Look } from "./styles";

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
export type FilmProps = { timing: Timing; shots: Record<string, { n: number; png: boolean }>; anchors: Record<string, Record<string, number[][]>>; audio: string; durationInFrames: number; style?: string; lang?: string };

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
const plen = (ws: Word[]) => ws.reduce((s, x) => s + x.text.length + 1, 0) - 1;
// 줄마다 2~3단어 묶음으로 나눔. 한 단어만 남는 묶음은 옆 묶음에 붙여서 "한 단어만 뜨는 순간"이 없게 한다.
export const phrases = (tm: Timing, maxChars = 13, maxWords = 3): Phrase[] => {
  const out: Phrase[] = [];
  for (const ln of tm.lines) {
    const groups: Word[][] = [];
    let cur: Word[] = [];
    const push = () => { if (cur.length) groups.push(cur); cur = []; };
    for (const w of ln.words) {
      const len = plen(cur) + 1 + w.text.length;
      if (cur.length && (len > maxChars || cur.length >= maxWords)) push();
      cur.push(w);
      if (/[,.?!]$/.test(w.text) && cur.length >= 2) push();
    }
    push();
    for (let i = 0; i < groups.length; i++) {
      if (groups[i].length !== 1 || groups.length === 1) continue;
      const prev = groups[i - 1], next = groups[i + 1];
      const canNext = next && plen(groups[i]) + 1 + plen(next) <= maxChars + 6;
      const canPrev = prev && plen(prev) + 1 + plen(groups[i]) <= maxChars + 6;
      if (canNext && (!canPrev || /[,.?!]$/.test(prev?.[prev.length - 1]?.text || ""))) { groups[i + 1] = [...groups[i], ...next]; groups.splice(i, 1); i--; }
      else if (canPrev) { prev.push(...groups[i]); groups.splice(i, 1); i--; }
      else if (next) { groups[i + 1] = [...groups[i], ...next]; groups.splice(i, 1); i--; }
    }
    for (const g of groups) out.push({ words: g, t0: g[0].t0, t1: 0 });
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

export const Captions: React.FC<{ tm: Timing; top?: number; size?: number; hide?: (t: number) => boolean }> = (p) => (
  <>
    <FilmQA starts={p.tm.lines.map((l) => l.start)} end={p.tm.duration} />
    <CaptionsInner {...p} />
  </>
);
const CaptionsInner: React.FC<{ tm: Timing; top?: number; size?: number; hide?: (t: number) => boolean }> = ({ tm, top = 150, size = 76, hide }) => {
  const f = useCurrentFrame();
  const look = useLook();
  const blink = useBlink();
  const t = f / FPS;
  const ps = React.useMemo(() => phrases(tm), [tm]);
  const p = [...ps].reverse().find((x) => x.t0 <= t + 0.02);
  if (!p || t > p.t1 || (hide && hide(t))) return null;
  const inP = sp(f, fr(p.t0), FPS, 18, 220);
  const acc = ACC[look].key;
  const lastShown = p.words.reduce((k, w, i) => (t >= w.t0 - 0.03 ? i : k), -1);
  return (
    <div style={{ position: "absolute", left: SAFE, top, width: W - 2 * SAFE, display: "flex", flexWrap: "wrap", justifyContent: "center",
      gap: look === "marker" ? "10px 22px" : "4px 20px", fontFamily: SANS, fontSize: size, fontWeight: look === "pop" ? 800 : 700, lineHeight: 1.28, letterSpacing: -1,
      transform: look === "pop" ? "none" : `translateY(${(1 - inP) * 14}px)`, opacity: look === "pop" ? 1 : Math.min(1, inP * 1.5) }}>
      {look === "terminal" && (
        <span style={{ fontFamily: MONO, color: acc, fontWeight: 700, marginRight: -6, textShadow: `0 0 18px ${acc}88`, opacity: Math.min(1, inP * 2) }}>›</span>
      )}
      {p.words.map((w, i) => {
        const shown = t >= w.t0 - 0.03;
        const now = t >= w.t0 - 0.03 && (t < w.t1 || i === p.words.length - 1);
        const ps_ = sp(f, fr(w.t0), FPS, 20, 260);
        const shadow = shown ? "0 2px 18px rgba(0,0,0,0.85)" : "none";
        if (look === "marker") {
          const col = !shown ? "rgba(244,245,247,0.28)" : now ? T.text : T.dim2;
          return (
            <span key={i} style={{ position: "relative", color: col, padding: w.key ? "0 14px" : 0, textShadow: w.key ? "none" : shadow }}>
              {w.key && shown && (
                <span data-qa-skip="1" style={{ position: "absolute", left: 0, right: 0, top: "16%", bottom: "6%", background: acc, borderRadius: "10px 4px 12px 5px",
                  transform: `skewX(-8deg) rotate(-1.2deg) scaleX(${ps_})`, transformOrigin: "0 50%", boxShadow: `0 6px 24px ${acc}55` }} />
              )}
              <span style={{ position: "relative", color: w.key && shown ? T.text : col }}>{w.text}</span>
              {w.key && shown && (
                <span style={{ position: "absolute", left: 14, top: 0, color: "#14161c", clipPath: `inset(-10% ${Math.max(0, (1 - ps_) * 100)}% -10% -10%)` }}>{w.text}</span>
              )}
            </span>
          );
        }
        if (look === "terminal") {
          const col = !shown ? "rgba(244,245,247,0.22)" : w.key ? acc : now ? T.text : T.dim2;
          const br = (side: "l" | "r") => (
            <span style={{ position: "absolute", top: "10%", bottom: "4%", width: 14, [side === "l" ? "left" : "right"]: -2,
              borderTop: `3px solid ${acc}`, borderBottom: `3px solid ${acc}`, [side === "l" ? "borderLeft" : "borderRight"]: `3px solid ${acc}`,
              opacity: ps_, transform: `translateX(${(1 - ps_) * (side === "l" ? 10 : -10)}px)` } as React.CSSProperties} />
          );
          return (
            <span key={i} style={{ position: "relative", color: col, padding: w.key ? "0 16px" : 0,
              textShadow: shown ? (w.key ? `0 0 22px ${acc}66, 0 2px 14px rgba(0,0,0,0.9)` : shadow) : "none" }}>
              {w.key && shown && <>{br("l")}{br("r")}</>}
              <span style={{ position: "relative" }}>{w.text}</span>
              {i === lastShown && blink && (
                <span data-qa-skip="1" style={{ position: "absolute", right: -30, top: "18%", width: 18, height: "66%", background: acc, opacity: 0.9 }} />
              )}
            </span>
          );
        }
        if (look === "pop") {
          const up = shown ? ps_ : 0;
          const col = !shown ? "rgba(244,245,247,0)" : w.key ? acc : now ? T.text : T.dim2;
          return (
            <span key={i} style={{ position: "relative", color: col, display: "inline-block", textShadow: shadow,
              transform: `translateY(${(1 - up) * 46}px) scale(${(0.7 + 0.3 * up) * (now ? 1.06 : 1)})`, opacity: Math.min(1, up * 1.6) }}>
              {w.text}
              {w.key && shown && (
                <span style={{ position: "absolute", left: 2, right: 2, bottom: 2, height: 10, borderRadius: 5, background: acc,
                  transform: `scaleX(${sp(f, fr(w.t0) + 3, FPS, 18, 240)})`, transformOrigin: "0 50%", boxShadow: `0 0 16px ${acc}88` }} />
              )}
            </span>
          );
        }
        const col = !shown ? "rgba(244,245,247,0.28)" : now || w.key ? T.text : T.dim2;
        return (
          <span key={i} style={{ position: "relative", color: col, padding: w.key ? "0 12px" : 0, textShadow: shadow }}>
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
      transform: `perspective(1400px) rotateX(14deg) rotateY(-12deg) scale(${0.85 + 0.15 * on})`, filter: "drop-shadow(0 40px 50px rgba(0,0,0,0.65))" }}>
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
        <path d={`M${r * 0.22},${r * 0.7} A${r * 0.86},${r * 0.86} 0 0 1 ${r * 1.5},${r * 0.24} Q${r * 0.9},${r * 0.36} ${r * 0.22},${r * 0.7} Z`} fill="#ffffff" opacity={0.09} />
        <circle cx={r} cy={r} r={r * 0.92} fill="none" stroke="#000" strokeOpacity={0.5} strokeWidth={r * 0.05} />
        {unit && <text x={r} y={r * 1.42} textAnchor="middle" fontFamily={MONO} fontSize={r * 0.17} fill="#ffffffcc">{unit}</text>}
      </svg>
      {label && <div style={{ position: "absolute", left: 0, width: 2 * r, top: 2 * r * 1.18 + 8, textAlign: "center", fontFamily: MONO, fontSize: 26, color: T.dim2 }}>{label}</div>}
    </div>
  );
};

// ---------------------------------------------------------------- 고정폭 라벨 + 지시선 (glass.layer 처럼)
export const MonoTag: React.FC<{ ax: number; ay: number; x: number; y: number; text: string; sub?: string; on: number; color?: string; align?: "left" | "right"; size?: number }> =
  ({ ax, ay, x, y, text, sub, on, color: color0, align = "left", size = 42 }) => {
    const look = useLook();
    if (on <= 0.01) return null;
    const color = color0 && look === "select" ? color0 : ACC[look].tag;
    const subSize = Math.round(size * 0.78);
    const label = look === "terminal" ? `// ${text}` : text;
    const tFont = look === "marker" || look === "pop" ? SANS : MONO;
    const tWeight = look === "marker" || look === "pop" ? 800 : 700;
    const padX = look === "terminal" ? 30 : 22;
    const tw = Math.max(textW(label, size, tWeight, tFont), sub ? textW(sub, subSize, 600, SANS) : 0) + 2 * padX + (look === "pop" ? 8 : 0);
    const bx = Math.max(SAFE, Math.min(W - SAFE - tw, align === "left" ? x : x - tw));
    const lx = bx + (ax < bx ? 0 : tw);
    const ly = y + size * 0.75;
    const dash = 900;
    const lineC = look === "marker" ? "#ffffff" : look === "pop" ? T.spark : color;
    // 지시선 모양: select = 꺾인 사선 / marker = 점선 곡선 / terminal = 직각 / pop = 곧은 선
    const midX = (ax + lx) / 2;
    const d = look === "terminal" ? `M${ax},${ay} L${ax},${ly} L${lx},${ly}`
      : look === "marker" ? `M${ax},${ay} Q${ax},${ly} ${lx},${ly}`
      : look === "pop" ? `M${ax},${ay} L${lx},${ly}`
      : `M${ax},${ay} L${midX},${ly} L${lx},${ly}`;
    const box: React.CSSProperties =
      look === "marker" ? { borderRadius: 60, background: "#f6f4ee", border: "none", boxShadow: "0 14px 36px rgba(0,0,0,0.55)" }
      : look === "terminal" ? { borderRadius: 6, background: "rgba(8,14,14,0.84)", border: `1.5px solid ${color}44`, borderLeft: `6px solid ${color}`, boxShadow: `0 16px 40px rgba(0,0,0,0.55), 0 0 30px ${color}22` }
      : look === "pop" ? { borderRadius: 14, background: T.spark, border: "3px solid #fff", boxShadow: "0 16px 36px rgba(0,0,0,0.55)" }
      : { borderRadius: 16, background: "rgba(12,14,20,0.78)", border: `1.5px solid ${color}55`, boxShadow: "0 16px 40px rgba(0,0,0,0.5)" };
    const enter = look === "pop" ? `translateY(${(1 - on) * 30}px) rotate(${-2.5 * on}deg) scale(${0.7 + 0.3 * on})`
      : look === "terminal" ? `translateX(${(1 - on) * (ax < bx ? -20 : 20)}px)` : `translateY(${(1 - on) * 14}px)`;
    const shownChars = look === "terminal" ? Math.round(label.length * clamp01(on * 1.25)) : label.length;
    return (
      <div style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>
        <svg width={W} height={H} style={{ position: "absolute", left: 0, top: 0 }}>
          {look === "terminal"
            ? <rect x={ax - 9 * on} y={ay - 9 * on} width={18 * on} height={18 * on} fill="none" stroke={lineC} strokeWidth={3} />
            : look === "marker" ? <circle cx={ax} cy={ay} r={11 * on} fill="none" stroke={lineC} strokeWidth={4} />
            : <circle cx={ax} cy={ay} r={9 * on} fill={lineC} />}
          {look === "select" && <circle cx={ax} cy={ay} r={24 * on} fill="none" stroke={lineC} strokeWidth={2.5} opacity={0.5} />}
          {look === "terminal" && <circle cx={ax} cy={ay} r={3} fill={lineC} />}
          <path d={d} stroke={lineC} strokeWidth={look === "pop" ? 4 : 2.5} fill="none" strokeLinecap="round"
            strokeDasharray={look === "marker" ? "2 12" : dash} strokeDashoffset={look === "marker" ? 0 : dash * (1 - on)} opacity={look === "marker" ? on : 1} />
        </svg>
        <div style={{ position: "absolute", left: bx, top: y, width: tw, padding: `12px ${padX}px 14px`, boxSizing: "border-box", ...box, opacity: Math.min(1, on * 1.3), transform: enter }}>
          <div style={{ fontFamily: tFont, fontSize: size, fontWeight: tWeight, color, whiteSpace: "nowrap", lineHeight: 1.1, letterSpacing: tFont === SANS ? -1 : 0 }}>
            {label.slice(0, shownChars)}
          </div>
          {sub && <div style={{ fontFamily: SANS, fontSize: subSize, fontWeight: 600, color: ACC[look].tagSub, marginTop: 6, whiteSpace: "nowrap", opacity: look === "terminal" ? clamp01(on * 2 - 0.8) : 1 }}>{sub}</div>}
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

// ---------------------------------------------------------------- 매끈하게 흘러드는 빛줄기 (흩어진 곡선 대신): 바깥 → 목표점으로 모임
export const FlowLines: React.FC<{ to: number[]; from?: number[][]; on: number; color?: string; n?: number; spread?: number; width?: number; speed?: number }> =
  ({ to, from, on, color = T.gold2, n = 9, spread = 520, width = 3, speed = 1 }) => {
    const f = useCurrentFrame();
    if (on <= 0.01) return null;
    const src = from || Array.from({ length: n }).map((_, k) => [to[0] + (k - (n - 1) / 2) * (spread / Math.max(1, n - 1)) * 2, 300]);
    return (
      <svg width={W} height={H} style={{ position: "absolute", inset: 0, opacity: on, filter: `drop-shadow(0 0 10px ${color})` }}>
        <defs>
          <linearGradient id="flg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={color} stopOpacity={0} /><stop offset="0.55" stopColor={color} stopOpacity={0.55} /><stop offset="1" stopColor={color} stopOpacity={1} /></linearGradient>
        </defs>
        {src.map(([x1, y1], k) => {
          const cx = x1 + (to[0] - x1) * 0.15, cy = y1 + (to[1] - y1) * 0.62;
          const d = `M${x1},${y1} Q${cx},${cy} ${to[0]},${to[1]}`;
          return (
            <g key={k}>
              <path d={d} fill="none" stroke="url(#flg)" strokeWidth={width * 0.6} strokeLinecap="round" opacity={0.45} />
              <path d={d} fill="none" stroke={color} strokeWidth={width} strokeLinecap="round" strokeDasharray="60 420" strokeDashoffset={-f * 8 * speed + k * 53} />
            </g>
          );
        })}
      </svg>
    );
  };

// ---------------------------------------------------------------- 입체 판 (2D 그림을 비스듬히 세워 깊이감)
export const Tilt: React.FC<{ rx?: number; ry?: number; rz?: number; z?: number; on?: number; children: React.ReactNode; style?: React.CSSProperties }> =
  ({ rx = 18, ry = -10, rz = 0, z = 0, on = 1, children, style }) => (
    <AbsoluteFill style={{ perspective: 1800, ...style }}>
      <AbsoluteFill style={{ transform: `translateZ(${z}px) rotateX(${rx * on}deg) rotateY(${ry * on}deg) rotateZ(${rz}deg) translateY(${(1 - on) * 80}px)`,
        transformStyle: "preserve-3d", opacity: Math.min(1, on * 1.4) }}>{children}</AbsoluteFill>
    </AbsoluteFill>
  );

// ---------------------------------------------------------------- 편집 타임라인 (고침: 단어 줄 겹침 없음·글씨 크게·FRAMES 썸네일 칸)
export type RigTrack = { name: string; fn: (u: number) => number; color: string; on?: number; h?: number };
export const TimelineRig: React.FC<{ t: number; f: number; tracks: RigTrack[]; words: { t: number; text: string }[]; thumbs?: string[]; label?: string;
  on: number; top?: number; tilt?: number; pxs?: number; region?: { a: number; b: number; text: string; on: number } }> =
  ({ t, f, tracks, words, thumbs = [], label, on, top = 520, tilt = 1, pxs = 300, region }) => {
    const x0 = SAFE - 40, w = W - 2 * x0, gutter = 200;
    const rows = tracks.map((tr) => tr.h ?? 150);
    const ytr = rows.map((_, i) => rows.slice(0, i).reduce((a, b) => a + b, 0));
    const trH = rows.reduce((a, b) => a + b, 0);
    const thumbH = thumbs.length ? 150 : 0;
    // 단어 줄: 지금 단어를 먼저 놓고, 겹치는 단어는 건너뜀
    const px = (tt: number) => w / 2 + (tt - t) * pxs;
    const cur = words.findIndex((wd, i) => wd.t <= t + 0.02 && (words[i + 1] ? words[i + 1].t > t + 0.02 : true));
    const order = words.map((_, i) => i).sort((a, b) => (a === cur ? -1 : b === cur ? 1 : Math.abs(a - cur) - Math.abs(b - cur)));
    const placed: [number, number][] = [];
    const wordEls: React.ReactNode[] = [];
    for (const i of order) {
      const wd = words[i], now = i === cur;
      const x = px(wd.t), fs = now ? 44 : 34;
      const ww = textW(wd.text, fs, now ? 800 : 600);
      if (x < gutter || x + ww > w - 10) continue;
      if (placed.some(([l, r]) => x < r + 24 && x + ww > l - 24)) continue;
      placed.push([x, x + ww]);
      wordEls.push(<text key={i} x={x} y={62} fontFamily={SANS} fontSize={fs} fontWeight={now ? 800 : 600} fill={now ? "#fff" : "#ffffff70"}>{wd.text}</text>);
    }
    const rx = lerp(0, 22, tilt), rz = lerp(0, -2.5, tilt);
    return (
      <div style={{ position: "absolute", left: x0, top, width: w, height: trH + 330, perspective: 1700, opacity: Math.min(1, on * 1.3) }}>
        <div style={{ position: "absolute", inset: 0, transform: `rotateX(${rx}deg) rotateZ(${rz}deg) translateY(${(1 - on) * 70}px)`, transformStyle: "preserve-3d" }}>
          <div style={{ position: "absolute", inset: "-40px -20px -20px -20px", borderRadius: 28, background: "linear-gradient(180deg, rgba(24,28,38,0.86), rgba(12,14,20,0.92))",
            border: "1.5px solid #ffffff18", boxShadow: "0 60px 120px rgba(0,0,0,0.6)" }} />
          {label && <div style={{ position: "absolute", left: 44, top: -30, fontFamily: MONO, fontSize: 26, color: T.dim2, letterSpacing: 1 }}>{label}</div>}
          {thumbs.length > 0 && (
            <div style={{ position: "absolute", left: 0, top: 30, width: w, height: thumbH }}>
              <div style={{ position: "absolute", left: 44, top: 52, fontFamily: MONO, fontSize: 26, color: T.dim, letterSpacing: 2 }}>FRAMES</div>
              <div style={{ position: "absolute", left: gutter, right: 10, top: 6, height: thumbH - 24, overflow: "hidden", borderRadius: 10 }}>
                {thumbs.map((src, k) => {
                  const tw = 118, gap = 10;
                  const xx = ((k * (tw + gap) - (t * pxs * 0.5)) % (thumbs.length * (tw + gap)) + thumbs.length * (tw + gap)) % (thumbs.length * (tw + gap)) - tw;
                  return <Img key={k} src={src} style={{ position: "absolute", left: xx, top: 0, width: tw, height: thumbH - 24, objectFit: "cover", borderRadius: 8,
                    border: "1.5px solid #ffffff22", background: "#0e1118" }} />;
                })}
              </div>
            </div>
          )}
          {tracks.map((tr, k) => {
            const h = rows[k], yy = 30 + thumbH + ytr[k];
            return (
              <div key={k} style={{ position: "absolute", left: 0, top: yy, width: w, height: h, opacity: tr.on ?? 1 }}>
                <div style={{ position: "absolute", left: 44, top: 14, width: gutter - 50, fontFamily: MONO, fontSize: 26, fontWeight: 700, color: tr.color, letterSpacing: 1, lineHeight: 1.25, whiteSpace: "pre-line" }}>{tr.name}</div>
                <div style={{ position: "absolute", left: gutter - 10, right: 0, top: 0, borderTop: `1px solid ${T.line}` }} />
                <svg width={w - gutter} height={h} style={{ position: "absolute", left: gutter, top: 0 }}>
                  <path d={wavePath(w - gutter, h - 28, (u) => tr.fn(u * ((w - gutter) / pxs) + t - (w / 2 - gutter) / pxs))} fill="none" stroke={tr.color} strokeWidth={4.5}
                    strokeLinejoin="round" transform="translate(0,14)" style={{ filter: `drop-shadow(0 0 7px ${tr.color}aa)` }} />
                </svg>
              </div>
            );
          })}
          <div style={{ position: "absolute", left: 0, top: 30 + thumbH + trH, width: w, height: 90 }}>
            <div style={{ position: "absolute", left: 44, top: 30, fontFamily: MONO, fontSize: 26, color: T.dim, letterSpacing: 2 }}>WORDS</div>
            <div style={{ position: "absolute", left: gutter - 10, right: 0, top: 0, borderTop: `1px solid ${T.line}` }} />
            <svg width={w - 150} height={90} viewBox={`75 0 ${w - 150} 90`} style={{ position: "absolute", left: 75, top: 0, overflow: "hidden" }}>{wordEls}</svg>
          </div>
          {region && region.on > 0.01 && (
            <div style={{ position: "absolute", left: px(region.a), width: (region.b - region.a) * pxs, top: 30 + thumbH - 6, height: trH + 12,
              border: `3px solid ${T.gold2}`, background: "rgba(242,210,122,0.10)", borderRadius: 12, opacity: region.on }}>
              <div style={{ position: "absolute", left: 12, top: 8, padding: "2px 10px", borderRadius: 6, background: "rgba(12,14,20,0.85)", fontFamily: MONO, fontSize: 28, fontWeight: 700, color: T.gold2, whiteSpace: "nowrap" }}>{region.text}</div>
            </div>
          )}
          <div data-qa-skip="1" style={{ position: "absolute", left: w / 2 - 1.5, top: 0, width: 3, height: 30 + thumbH + trH + 90, background: "#ffffffd8", boxShadow: "0 0 14px #fff8" }} />
          <Spark x={w / 2} y={-6} f={f} s={1.0} />
          <div style={{ position: "absolute", left: w / 2 + 14, top: 36 + thumbH + trH - 44, fontFamily: MONO, fontSize: 26, color: T.dim2 }}>{t.toFixed(2)} s</div>
        </div>
      </div>
    );
  };

// 댓글 유도 카드 (12/13~ 모든 편 마지막 줄에): <CommentCTA f={f} at={마지막 줄 시작 프레임} lang={P.lang} />
export const CommentCTA: React.FC<{ f: number; at: number; lang?: string; y?: number; out?: number }> = ({ f, at, lang, y = 1330, out = 1 }) => {
  const on = sp(f, at + 4) * out;
  const en = lang === "en";
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: y, display: "flex", justifyContent: "center", opacity: on, transform: `translateY(${(1 - on) * 30}px)` }}>
      <div style={{ display: "flex", alignItems: "center", gap: 18, padding: "20px 36px", borderRadius: 20, background: "#ffffff", boxShadow: "0 24px 60px rgba(0,0,0,0.55)",
        transform: `rotate(-1.5deg) scale(${0.9 + 0.1 * on})` }}>
        <svg width={64} height={64} viewBox="0 0 24 24" fill="none" stroke="#111" strokeWidth={2.2} strokeLinejoin="round"><path d="M4 5h16v11H9l-5 4z" /><circle cx={9} cy={10.5} r={0.9} fill="#111" /><circle cx={12.5} cy={10.5} r={0.9} fill="#111" /><circle cx={16} cy={10.5} r={0.9} fill="#111" /></svg>
        <div style={{ fontFamily: SANS, fontWeight: 900, fontSize: en ? 50 : 58, color: "#111", lineHeight: 1.1 }}>{en ? "Next topic? Comment!" : "다음 주제는 댓글로"}</div>
      </div>
    </div>
  );
};
