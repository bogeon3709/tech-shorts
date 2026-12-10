// 테크 쇼츠 (시험): 검은 배경 + 위쪽 낱말 자막 + 가운데 설명 그림 + 아래쪽 진행자 캐릭터
import React from "react";
import { AbsoluteFill, Audio, Sequence, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { TechBot, Pose } from "./TechBot";
import { QAScan } from "./QAScan";
import { EXPLAIN } from "./Explain";
import { X3D, PhotoScene, Photo2Scene, VideoScene, ManimScene } from "./X3D";
import { AnimIcon } from "./Icons";

const W = 1080;
const SAFE = 110;
const SANS = "'Noto Sans CJK KR', 'Noto Sans KR', 'NanumGothic', sans-serif";
const MONO = "'Noto Sans Mono CJK KR', 'DejaVu Sans Mono', monospace";
const C = { bg: "#050506", white: "#f5f5f7", dim: "#6b6b75", line: "#26262c", blue: "#2f7bff", green: "#4ade80",
  yellow: "#facc15", purple: "#c084fc", orange: "#fb923c", teal: "#2dd4bf", red: "#ff5a5a" };

type Word = { t0: number; t1: number; text: string; key: boolean };
type Line = { start: number; end: number; words: Word[] };
type Scene = { type: string; pose: Pose; note: string; start: number; end: number; marks: number[]; v?: any; frames?: string; nframes?: number; anchors?: number[][][]; chapter?: string; sub?: string };
// look: 영상마다 바뀌는 화면 스타일. classic(진행자 테키) / editorial(위 단어 선택 상자 + 아래 타임라인) / chapter(단계 번호 + 진행 막대)
export type TechProps = { durationInFrames: number; audio: string; mouth: number[]; scenes: Scene[]; lines: Line[]; look?: string };
export const techDefault: TechProps = { durationInFrames: 300, audio: "", mouth: [], scenes: [], lines: [] };


const _cv = typeof document !== "undefined" ? document.createElement("canvas").getContext("2d") : null;
const fitSz = (t: string, maxW: number, base: number, weight = 900, min = 26) => {
  if (!_cv) return base;
  _cv.font = `${weight} ${base}px ${SANS}`;
  const w = _cv.measureText(t).width;
  return Math.max(min, Math.min(base, Math.floor((base * maxW) / Math.max(1, w))));
};

// 기기 그림 (실제 제품·로고가 아닌 일반적인 모양)
const DeviceIcon: React.FC<{ kind: string; size: number; f: number; label?: string }> = ({ kind, size, f }) => {
  const S = size, line = "#8b8b96", acc = C.teal;
  if (kind === "phone") return (
    <div style={{ width: S, height: S, position: "relative" }}>
      <div style={{ position: "absolute", left: S * 0.27, top: 0, width: S * 0.46, height: S, borderRadius: S * 0.08, border: `6px solid ${line}`, background: "#0c0c10" }}>
        <div style={{ position: "absolute", left: "34%", top: 14, width: "32%", height: 22, borderRadius: 11, background: "#000", border: "2px solid #33333a" }} />
        <div style={{ position: "absolute", inset: "60px 18px 30px", borderRadius: 18, background: `linear-gradient(160deg, ${acc}33, transparent)` }} />
      </div>
    </div>);
  if (kind === "chip") return (
    <div style={{ width: S, height: S, position: "relative" }}>
      {Array.from({ length: 8 }).map((_, i) => (
        <React.Fragment key={i}>
          {[["left", -0.06], ["right", -0.06]].map(([side]) => <div key={String(side)} style={{ position: "absolute", [side as string]: 0, top: S * (0.15 + i * 0.1), width: S * 0.08, height: S * 0.035, background: line, borderRadius: 3 }} />)}
          {[["top"], ["bottom"]].map(([side]) => <div key={side} style={{ position: "absolute", [side]: 0, left: S * (0.15 + i * 0.1), height: S * 0.08, width: S * 0.035, background: line, borderRadius: 3 }} />)}
        </React.Fragment>
      ))}
      <div style={{ position: "absolute", inset: S * 0.09, borderRadius: S * 0.07, background: "linear-gradient(145deg,#2a2a31,#121216)", border: "4px solid #3a3a44" }}>
        <div style={{ position: "absolute", inset: "22%", borderRadius: 12, border: `3px solid ${acc}88`, background: `repeating-linear-gradient(90deg, ${acc}22 0 6px, transparent 6px 14px)` }} />
      </div>
    </div>);
  if (kind === "gpu") return (
    <div style={{ width: S, height: S, position: "relative", perspective: 1200 }}>
      <div style={{ position: "absolute", left: 0, top: S * 0.3, width: S, height: S * 0.4, borderRadius: 24, background: "linear-gradient(160deg,#3a3a44,#17171c 60%)",
        border: "3px solid #55555f", transform: `rotateY(${-22 + Math.sin(f / 40) * 10}deg) rotateX(10deg)` }}>
        {[0.04, 0.36, 0.68].map((x) => (
          <div key={x} style={{ position: "absolute", left: S * x, top: S * 0.04, width: S * 0.28, height: S * 0.28, borderRadius: "50%", background: "#0d0d11", border: "5px solid #2b2b33" }}>
            <svg width="100%" height="100%" viewBox="-50 -50 100 100" style={{ transform: `rotate(${f * 14}deg)` }}>
              {Array.from({ length: 9 }).map((_, k) => <path key={k} transform={`rotate(${k * 40})`} d="M 6 -3 Q 32 -18 44 -3 Q 28 2 6 3 Z" fill="#3c3c46" />)}
              <circle r={11} fill="#1a1a20" stroke={acc} strokeWidth={2} />
            </svg>
          </div>
        ))}
      </div>
    </div>);
  if (kind === "laptop") return (
    <div style={{ width: S, height: S, position: "relative" }}>
      <div style={{ position: "absolute", left: S * 0.1, top: S * 0.18, width: S * 0.8, height: S * 0.5, borderRadius: 18, border: `6px solid ${line}`, background: "#0c0c10" }}>
        <div style={{ position: "absolute", inset: 14, borderRadius: 10, background: `linear-gradient(160deg, ${acc}33, transparent)` }} />
      </div>
      <div style={{ position: "absolute", left: 0, top: S * 0.69, width: S, height: S * 0.07, borderRadius: "0 0 20px 20px", background: line }} />
    </div>);
  if (kind === "watch") return (
    <div style={{ width: S, height: S, position: "relative" }}>
      <div style={{ position: "absolute", left: S * 0.36, top: 0, width: S * 0.28, height: S, borderRadius: 30, background: "#1c1c22" }} />
      <div style={{ position: "absolute", left: S * 0.22, top: S * 0.25, width: S * 0.56, height: S * 0.5, borderRadius: S * 0.12, border: `6px solid ${line}`, background: "#0c0c10" }}>
        <div style={{ position: "absolute", inset: 20, borderRadius: S * 0.08, border: `4px solid ${acc}`, borderRightColor: "transparent", transform: `rotate(${f * 3}deg)` }} />
      </div>
    </div>);
  if (kind === "headset") return (
    <div style={{ width: S, height: S, position: "relative" }}>
      <div style={{ position: "absolute", left: S * 0.05, top: S * 0.3, width: S * 0.9, height: S * 0.38, borderRadius: S * 0.19, background: "linear-gradient(180deg,#2a2a31,#111115)", border: `5px solid ${line}` }}>
        <div style={{ position: "absolute", left: "8%", right: "8%", top: "18%", bottom: "18%", borderRadius: 999, background: `linear-gradient(90deg, ${acc}33, transparent, ${acc}33)` }} />
      </div>
    </div>);
  if (kind === "ai") return (
    <div style={{ width: S, height: S, position: "relative" }}>
      {Array.from({ length: 3 }).map((_, r) => Array.from({ length: 4 - (r % 2) }).map((__, k) => {
        const x = S * (0.15 + k * 0.23 + (r % 2) * 0.115), y = S * (0.2 + r * 0.3);
        return <div key={`${r}${k}`} style={{ position: "absolute", left: x - 18, top: y - 18, width: 36, height: 36, borderRadius: 18,
          background: (f / 6 + r + k) % 4 < 1 ? acc : "#2b2b33", border: `3px solid ${line}` }} />;
      }))}
    </div>);
  // 그 밖: 둥근 상자
  return <div style={{ width: S, height: S * 0.7, marginTop: S * 0.15, borderRadius: 40, border: `6px solid ${line}`, background: "linear-gradient(160deg,#2a2a31,#121216)" }} />;
};

const pop = (f: number, at: number, fps: number) => spring({ frame: f - at, fps, config: { damping: 14, stiffness: 170 } });

// ---------- 위쪽 자막: 말하는 낱말이 하나씩 나오고, 핵심어는 파란 선택 상자 ----------
const Captions: React.FC<{ lines: Line[] }> = ({ lines }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = f / fps;
  const ln = [...lines].reverse().find((l) => l.start <= t + 0.05);
  if (!ln || t > ln.end + 0.4) return null;
  return (
    <div style={{ position: "absolute", top: 190, left: SAFE, width: W - 2 * SAFE, display: "flex", flexWrap: "wrap",
      justifyContent: "center", gap: "6px 18px", fontFamily: SANS, fontWeight: 800, fontSize: 64, lineHeight: 1.3 }}>
      {ln.words.map((w, i) => {
        const shown = t >= w.t0 - 0.02;
        const now = t >= w.t0 && t < w.t1 + 0.15;
        const p = pop(f, Math.round(w.t0 * fps), fps);
        return (
          <span key={i} style={{ position: "relative", color: !shown ? "transparent" : now || w.key ? C.white : "#b4b4be",
            textShadow: shown ? "0 0 16px rgba(0,0,0,.95), 0 0 6px rgba(0,0,0,.95), 0 3px 8px rgba(0,0,0,.9)" : "none",
            transform: `translateY(${(1 - p) * 14}px)`, opacity: shown ? 1 : 0, padding: w.key ? "0 10px" : 0 }}>
            {w.key && shown && (
              <span style={{ position: "absolute", inset: "4px 0", border: `3px solid ${C.blue}`, background: "rgba(47,123,255,.18)",
                transform: `scaleX(${p})`, transformOrigin: "0 50%" }}>
                {[["-7px", "-7px"], ["calc(100% - 5px)", "calc(100% - 5px)"]].map(([l, tp], k) => (
                  <span key={k} style={{ position: "absolute", left: l, top: tp, width: 12, height: 12, borderRadius: 6, background: C.blue,
                    border: "2px solid #fff" }} />
                ))}
              </span>
            )}
            <span style={{ position: "relative" }}>{w.text}</span>
          </span>
        );
      })}
    </div>
  );
};

// ---------- editorial 자막: 지금 말하는 단어만 흰 글자 + 선택 상자, 지나간 단어는 회색 ----------
const CaptionsEditorial: React.FC<{ lines: Line[] }> = ({ lines }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = f / fps;
  const ln = [...lines].reverse().find((l) => l.start <= t + 0.05);
  if (!ln || t > ln.end + 0.4) return null;
  return (
    <div style={{ position: "absolute", top: 170, left: SAFE, width: W - 2 * SAFE, display: "flex", flexWrap: "wrap",
      justifyContent: "center", gap: "4px 16px", fontFamily: SANS, fontWeight: 800, fontSize: 66, lineHeight: 1.3 }}>
      {ln.words.map((w, i) => {
        const shown = t >= w.t0 - 0.02;
        const now = t >= w.t0 && (t < w.t1 + 0.15 || i === ln.words.length - 1);
        const p = pop(f, Math.round(w.t0 * fps), fps);
        if (!shown) return <span key={i} style={{ color: "transparent", opacity: 0 }}>{w.text}</span>;
        return (
          <span key={i} style={{ position: "relative", padding: now ? "0 10px" : 0, color: now ? "#fff" : w.key ? "#9cc3ff" : "#7d7f8c",
            textShadow: "0 0 14px rgba(0,0,0,.95)", transform: `translateY(${(1 - p) * 10}px)` }}>
            {now && (
              <span style={{ position: "absolute", inset: "4px 0", border: "3px solid #3b82f6", background: "rgba(59,130,246,.16)",
                transform: `scaleX(${p})`, transformOrigin: "0 50%" }}>
                {[["-7px", "-7px"], ["calc(100% - 5px)", "calc(100% - 5px)"]].map(([l, tp], k) => (
                  <span key={k} style={{ position: "absolute", left: l, top: tp, width: 12, height: 12, borderRadius: 6, background: "#3b82f6", border: "2px solid #fff" }} />
                ))}
              </span>
            )}
            <span style={{ position: "relative" }}>{w.text}</span>
          </span>
        );
      })}
    </div>
  );
};

// ---------- chapter 자막: 굵은 흰 글자 + 검은 테두리, 핵심어는 노란색 (상자 없음) ----------
const CaptionsChapter: React.FC<{ lines: Line[] }> = ({ lines }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = f / fps;
  const ln = [...lines].reverse().find((l) => l.start <= t + 0.05);
  if (!ln || t > ln.end + 0.4) return null;
  return (
    <div style={{ position: "absolute", top: 210, left: SAFE, width: W - 2 * SAFE, display: "flex", flexWrap: "wrap",
      justifyContent: "center", gap: "2px 18px", fontFamily: SANS, fontWeight: 900, fontSize: 70, lineHeight: 1.25 }}>
      {ln.words.map((w, i) => {
        const shown = t >= w.t0 - 0.02;
        const p = spring({ frame: f - Math.round(w.t0 * fps), fps, config: { damping: 11, stiffness: 220 } });
        return (
          <span key={i} style={{ color: w.key ? "#ffd84a" : "#fff", opacity: shown ? 1 : 0, transform: `scale(${shown ? 0.7 + 0.3 * p : 1})`,
            display: "inline-block", WebkitTextStroke: "10px #000", paintOrder: "stroke fill",
            filter: "drop-shadow(0 6px 10px rgba(0,0,0,.7))" } as any}>{w.text}</span>
        );
      })}
    </div>
  );
};

// ---------- editorial 아래 타임라인: 장면 칸·목소리 파형·단어가 흘러가고 가운데 재생선 ----------
const Timeline: React.FC<{ mouth: number[]; scenes: Scene[]; lines: Line[] }> = ({ mouth, scenes, lines }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = f / fps;
  const x0 = SAFE, w = W - 2 * SAFE, top = 1360, cx = w / 2;
  const pxs = 150;  // 1초 = 150px
  const X = (sec: number) => cx + (sec - t) * pxs;
  const words = lines.flatMap((l) => l.words);
  const bars: React.ReactNode[] = [];
  for (let d = -Math.ceil(cx / 5); d <= Math.ceil(cx / 5); d++) {
    const fr = f + d;
    if (fr < 0 || fr >= mouth.length) continue;
    const a = Math.max(0.04, Math.min(1, (mouth[fr] || 0) * 1.6));
    const x = cx + d * 5;
    bars.push(<rect key={d} x={x - 1.6} y={150 - a * 55} width={3.2} height={a * 110} rx={1.6} fill={d <= 0 ? "#d9b45a" : "#d9b45a88"} />);
  }
  const mono = { fontFamily: "'DejaVu Sans Mono', monospace", fontSize: 20, letterSpacing: 2, color: "#ffffff88" } as React.CSSProperties;
  const cur = scenes.findIndex((s, i) => s.start <= t && t < (scenes[i + 1]?.start ?? 1e9));
  const star = Array.from({ length: 8 }).map((_, k) => {
    const a = (k / 8) * Math.PI * 2 + f * 0.03;
    return <line key={k} x1={cx} y1={-6} x2={cx + Math.cos(a) * 20} y2={-6 + Math.sin(a) * 20} stroke="#ff7a59" strokeWidth={5} strokeLinecap="round" />;
  });
  return (
    <div style={{ position: "absolute", left: x0, top, width: w, height: 330, pointerEvents: "none" }}>
      <div style={{ ...mono, position: "absolute", left: 0, top: 0 }}>FRAMES</div>
      <div style={{ ...mono, position: "absolute", left: 0, top: 104 }}>VOICE</div>
      <div style={{ ...mono, position: "absolute", left: 0, top: 236 }}>WORDS</div>
      <svg width={w} height={330} style={{ position: "absolute", left: 0, top: 0, overflow: "hidden" }}>
        <defs>
          <linearGradient id="tlfade" x1="0" x2="1">
            <stop offset="0" stopColor="#fff" stopOpacity="0" /><stop offset="0.15" stopColor="#fff" stopOpacity="1" />
            <stop offset="0.85" stopColor="#fff" stopOpacity="1" /><stop offset="1" stopColor="#fff" stopOpacity="0" />
          </linearGradient>
          <mask id="tlm"><rect x={0} y={-40} width={w} height={400} fill="url(#tlfade)" /></mask>
        </defs>
        <g mask="url(#tlm)">
          {scenes.map((s, i) => {
            const a = X(s.start) + 4, b = X(scenes[i + 1]?.start ?? s.end) - 4;
            if (b < 0 || a > w) return null;
            return <rect key={i} x={a} y={30} width={Math.max(4, b - a)} height={64} rx={8} fill={i === cur ? "#d9b45a22" : "#ffffff0d"}
              stroke={i === cur ? "#d9b45a" : "#ffffff33"} strokeWidth={i === cur ? 3 : 1.5} />;
          })}
          {bars}
          {words.map((wd, i) => {
            const x = X(wd.t0);
            if (x < -80 || x > w + 80) return null;
            const now = t >= wd.t0 && t < wd.t1 + 0.1;
            return <text key={i} x={x} y={282} fontFamily={SANS} fontSize={now ? 30 : 24} fontWeight={now ? 800 : 500}
              fill={now ? "#fff" : "#ffffff66"}>{wd.text}</text>;
          })}
          {Array.from({ length: 40 }).map((_, k) => {
            const sec = Math.floor(t) - 6 + k * 0.5;
            const x = X(sec);
            return x < 0 || x > w ? null : <line key={k} x1={x} y1={318} x2={x} y2={k % 2 ? 324 : 330} stroke="#ffffff44" strokeWidth={2} />;
          })}
        </g>
        <line x1={cx} y1={0} x2={cx} y2={330} stroke="#ffffffcc" strokeWidth={2} />
        {star}
        <text x={cx + 12} y={214} fontFamily="DejaVu Sans Mono, monospace" fontSize={20} fill="#ffffffaa">{t.toFixed(2)} s</text>
      </svg>
    </div>
  );
};

// ---------- chapter: 위 진행 막대 + 왼쪽 아래 단계 배지 ----------
const Chapters: React.FC<{ scenes: Scene[] }> = ({ scenes }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = f / fps;
  const chs = scenes.map((s, i) => ({ i, s })).filter((x) => x.s.chapter);
  if (!chs.length) return null;
  let k = -1;
  chs.forEach((c, j) => { if (c.s.start <= t + 0.01) k = j; });
  const total = chs.length;
  const mono = { fontFamily: "'DejaVu Sans Mono', monospace", fontSize: 24, letterSpacing: 2, color: "#ffffffaa" } as React.CSSProperties;
  const bar = (
    <div style={{ position: "absolute", left: SAFE, top: 118, width: W - 2 * SAFE, pointerEvents: "none" }}>
      <div style={{ ...mono, marginBottom: 10 }}>{String(Math.max(1, k + 1)).padStart(2, "0")}/{String(total).padStart(2, "0")}</div>
      <div style={{ display: "flex", gap: 8 }}>
        {chs.map((c, j) => {
          const end = chs[j + 1]?.s.start ?? scenes[scenes.length - 1].end;
          const fill = Math.max(0, Math.min(1, (t - c.s.start) / Math.max(0.1, end - c.s.start)));
          return <div key={j} style={{ flex: 1, height: 6, borderRadius: 3, background: "#ffffff30", overflow: "hidden" }}>
            <div style={{ width: `${fill * 100}%`, height: 6, background: j === k ? "#ff6a3d" : "#ffffffdd" }} /></div>;
        })}
      </div>
    </div>
  );
  const now = scenes.find((s, i) => s.start <= t && t < (scenes[i + 1]?.start ?? 1e9));
  if (k < 0 || now?.type === "x_build") return bar;  // 조립 장면은 자기 단계 배지가 있으니 겹치지 않게
  const c = chs[k].s;
  const p = spring({ frame: f - Math.round(c.start * fps), fps, config: { damping: 15, stiffness: 160 } });
  const txt = String(c.chapter);
  const fs = fitSz(txt, W - 2 * SAFE - 150, 60);
  return (
    <>
      {bar}
      <div style={{ position: "absolute", left: SAFE, top: 1440, width: W - 2 * SAFE, pointerEvents: "none",
        transform: `translateX(${(1 - p) * -60}px)`, opacity: Math.min(1, p * 1.3) }}>
        <div style={{ display: "inline-flex", alignItems: "center", gap: 20, padding: "12px 34px 12px 12px", borderRadius: 60,
          background: "rgba(24,24,28,0.82)", border: "2px solid #ffffff22" }}>
          <div style={{ width: 72, height: 72, borderRadius: 36, background: "#ff6a3d", color: "#fff", display: "flex", alignItems: "center",
            justifyContent: "center", fontFamily: SANS, fontWeight: 900, fontSize: 40 }}>{k + 1}</div>
          <div style={{ fontFamily: SANS, fontWeight: 900, fontSize: fs, color: "#fff", whiteSpace: "nowrap" }}>{txt}</div>
        </div>
        {c.sub && <div style={{ ...mono, marginTop: 14, fontSize: 24, color: "#ff8a66", whiteSpace: "nowrap" }}>{c.sub}</div>}
      </div>
    </>
  );
};

// ---------- 공통 조각 ----------
const Label: React.FC<{ x: number; y: number; text: string; color?: string; size?: number; align?: "left" | "center" | "right"; w?: number }> =
  ({ x, y, text, color = C.dim, size = 38, align = "left", w = 400 }) => (
    <div style={{ position: "absolute", left: align === "center" ? x - w / 2 : align === "right" ? x - w : x, top: y, width: w, textAlign: align,
      fontFamily: MONO, fontSize: size, letterSpacing: 3, color, textTransform: "uppercase", whiteSpace: "nowrap" }}>{text}</div>
  );

const Phone: React.FC<{ x: number; y: number; w: number; tint: string; label: string; glow?: number }> = ({ x, y, w, tint, label, glow = 0 }) => {
  const h = w * 2.05;
  return (
    <div style={{ position: "absolute", left: x, top: y, width: w, height: h }}>
      <div style={{ position: "absolute", inset: 0, borderRadius: w * 0.17, border: `6px solid ${tint}`, background: "#0c0c10",
        boxShadow: `0 0 ${40 * glow}px ${tint}` }} />
      <div style={{ position: "absolute", left: w * 0.1, top: w * 0.1, width: w * 0.42, height: w * 0.42, borderRadius: w * 0.1,
        border: `4px solid ${tint}`, opacity: 0.8 }}>
        {[[0.08, 0.08], [0.52, 0.08], [0.3, 0.5]].map(([a, b], i) => (
          <div key={i} style={{ position: "absolute", left: `${a * 100}%`, top: `${b * 100}%`, width: "38%", height: "38%", borderRadius: "50%",
            border: `3px solid ${tint}` }} />
        ))}
      </div>
      <Label x={w / 2} y={h + 22} text={label} align="center" w={w + 200} size={36} color={C.white} />
    </div>
  );
};

const Bar: React.FC<{ x: number; y: number; w: number; pct: number; color: string; label: string; value: string }> = ({ x, y, w, pct, color, label, value }) => (
  <div style={{ position: "absolute", left: x, top: y, width: w }}>
    <div style={{ fontFamily: MONO, fontSize: 34, color: C.dim, letterSpacing: 2, marginBottom: 10 }}>{label}</div>
    <div style={{ height: 26, background: C.line, borderRadius: 13, overflow: "hidden" }}>
      <div style={{ width: `${Math.max(0, Math.min(1, pct)) * 100}%`, height: "100%", background: color, borderRadius: 13 }} />
    </div>
    <div style={{ fontFamily: MONO, fontSize: 56, fontWeight: 700, color, marginTop: 8 }}>{value}</div>
  </div>
);

const Tile: React.FC<{ x: number; y: number; s: number; color: string; on: number; text?: string }> = ({ x, y, s, color, on, text }) => (
  <div style={{ position: "absolute", left: x, top: y, width: s, height: s, borderRadius: 18, border: `4px solid ${color}`,
    background: on > 0.5 ? `${color}33` : "transparent", transform: `scale(${0.6 + 0.4 * on})`, opacity: on,
    display: "flex", alignItems: "center", justifyContent: "center", fontFamily: MONO, fontSize: s * 0.22, fontWeight: 700, color, letterSpacing: 1 }}>{text}</div>
);

// ---------- 장면들 ----------
const SceneView: React.FC<{ s: Scene }> = ({ s }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const m = (i: number) => Math.round((s.marks[i] ?? 0) * fps);
  const at = (i: number) => pop(f, m(i), fps);
  const ramp = (a: number, b: number) => interpolate(f, [a, b], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const cx = W / 2;

  if (s.type === "compare") {
    const a = at(0), b = at(1), g = ramp(m(3), m(3) + 24);
    return (
      <>
        <div style={{ opacity: a, transform: `translateY(${(1 - a) * 40}px)` }}>
          <Phone x={170} y={470} w={280} tint="#8b8b96" label="17 Pro" />
        </div>
        <div style={{ opacity: b, transform: `translateY(${(1 - b) * 40}px)` }}>
          <Phone x={630} y={470} w={280} tint={C.orange} label="18 Pro Max" glow={g} />
        </div>
        {g > 0 && <>
          <Bar x={150} y={1150} w={320} pct={(100 / 140) * g} color="#8b8b96" label="지속 성능" value={`${Math.round(100 * g)}`} />
          <Bar x={610} y={1150} w={320} pct={g} color={C.orange} label="지속 성능" value={`${Math.round(140 * g)}`} />
        </>}
      </>
    );
  }

  if (s.type === "chip") {
    const a = at(0), b = at(1);
    const sz = 500;
    return (
      <>
        <div style={{ position: "absolute", left: cx - sz / 2, top: 560, width: sz, height: sz, transform: `scale(${0.7 + 0.3 * a}) rotate(${(1 - a) * -8}deg)`, opacity: a }}>
          {Array.from({ length: 10 }).map((_, i) => (
            <React.Fragment key={i}>
              <div style={{ position: "absolute", left: 30 + i * 38, top: -34, width: 14, height: 30, background: "#9a9aa4", borderRadius: 3 }} />
              <div style={{ position: "absolute", left: 30 + i * 38, bottom: -34, width: 14, height: 30, background: "#9a9aa4", borderRadius: 3 }} />
              <div style={{ position: "absolute", top: 30 + i * 38, left: -34, height: 14, width: 30, background: "#9a9aa4", borderRadius: 3 }} />
              <div style={{ position: "absolute", top: 30 + i * 38, right: -34, height: 14, width: 30, background: "#9a9aa4", borderRadius: 3 }} />
            </React.Fragment>
          ))}
          <div style={{ position: "absolute", inset: 0, borderRadius: 36, background: "linear-gradient(145deg,#2a2a31,#121216)",
            border: "4px solid #3a3a44", display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center" }}>
            <div style={{ fontFamily: SANS, fontWeight: 900, fontSize: 120, color: C.white, letterSpacing: -2 }}>A20</div>
            <div style={{ fontFamily: MONO, fontSize: 44, color: C.orange, letterSpacing: 10 }}>PRO</div>
          </div>
        </div>
        <div style={{ opacity: b }}>
          <div style={{ position: "absolute", left: cx + 150, top: 1010, width: 3, height: 80 * b, background: C.green }} />
          <Label x={cx + 40} y={1110} text="2nm 공정" color={C.green} size={56} w={380} />
          <Label x={cx + 40} y={1185} text="더 작게·더 촘촘히" size={34} w={380} />
        </div>
      </>
    );
  }

  if (s.type === "cores") {
    const a = at(0), b = at(1), c = at(2);
    const big = 230, small = 165;
    return (
      <>
        <Label x={cx} y={560} text="6-CORE CPU" align="center" w={600} size={34} color={a > 0.5 ? C.white : C.dim} />
        {[0, 1].map((i) => <Tile key={i} x={cx - big - 15 + i * (big + 30)} y={660} s={big} color={C.orange} on={b} text="SUPER" />)}
        {[0, 1, 2, 3].map((i) => <Tile key={i} x={cx - 2 * small - 36 + i * (small + 24)} y={950} s={small} color={C.teal} on={c} text="EFF" />)}
        <Label x={cx} y={1150} text={c > 0.5 ? "슈퍼 2 + 효율 4" : ""} align="center" w={700} size={46} color={C.white} />
      </>
    );
  }

  if (s.type === "memory") {
    const side = ramp(m(2), m(2) + 20);
    const wide = ramp(m(3) + 10, m(3) + 40);
    const soc = { x: interpolate(side, [0, 1], [cx - 180, cx - 375]), y: 820 };
    const ram = { x: interpolate(side, [0, 1], [cx - 180, cx + 15]), y: interpolate(side, [0, 1], [690, 820]) };
    const heat = 1 - side;
    return (
      <>
        <Label x={cx} y={540} text={side < 0.5 ? "예전: 위에 쌓기" : "이제: 옆에 두기"} align="center" w={700} size={34} color={side < 0.5 ? C.red : C.green} />
        {/* 열 */}
        {heat > 0.05 && [0, 1, 2].map((i) => (
          <div key={i} style={{ position: "absolute", left: cx - 90 + i * 70, top: 610 - ((f * 2 + i * 20) % 50), width: 10, height: 60,
            borderRadius: 5, background: C.red, opacity: heat * 0.8 }} />
        ))}
        <div style={{ position: "absolute", left: soc.x, top: soc.y, width: 360, height: 230, borderRadius: 26, background: "#1d1d23",
          border: `4px solid ${C.orange}`, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: SANS, fontWeight: 800, fontSize: 52, color: C.orange }}>칩</div>
        <div style={{ position: "absolute", left: ram.x, top: ram.y, width: 360, height: 120 + 110 * side, borderRadius: 26, background: "#16212b",
          border: `4px solid ${C.blue}`, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: SANS, fontWeight: 800, fontSize: 48, color: C.blue,
          boxShadow: heat > 0.3 ? `0 0 40px ${C.red}` : "none" }}>메모리</div>
        {wide > 0 && <>
          {[0, 1, 2, 3, 4, 5].map((i) => (
            <div key={i} style={{ position: "absolute", left: cx - 10, top: 845 + i * 28, width: 40, height: 8 + 6 * wide, borderRadius: 4,
              background: i < 4 ? C.green : `rgba(74,222,128,${wide})` }} />
          ))}
          <Label x={cx} y={1110} text={`대역폭 +${Math.round(50 * wide)}%`} align="center" w={760} size={60} color={C.green} />
        </>}
      </>
    );
  }

  if (s.type === "gpu") {
    const a = at(0), g = ramp(m(1), m(1) + 26);
    const s7 = 145;
    return (
      <>
        <Label x={cx} y={540} text="7-CORE GPU" align="center" w={600} size={34} color={C.white} />
        {Array.from({ length: 7 }).map((_, i) => (
          <Tile key={i} x={cx - (4 * s7 + 3 * 20) / 2 + (i % 4) * (s7 + 20) + (i >= 4 ? (s7 + 20) / 2 : 0)} y={630 + Math.floor(i / 4) * (s7 + 20)}
            s={s7} color={C.purple} on={pop(f, i * 3, fps) * a} />
        ))}
        {g > 0 && <>
          <Bar x={SAFE + 40} y={980} w={W - 2 * SAFE - 80} pct={(100 / 140)} color="#8b8b96" label="A19 PRO" value="100" />
          <Bar x={SAFE + 40} y={1140} w={W - 2 * SAFE - 80} pct={(100 + 40 * g) / 140} color={C.purple} label="A20 PRO" value={`${Math.round(100 + 40 * g)}`} />
        </>}
      </>
    );
  }

  if (s.type === "aperture") {
    const a = at(0);
    const L2 = m(2), half = L2 + Math.round(((s.marks[3] ?? s.end - s.start) * fps - L2) / 2);
    // 0 = 거의 닫힘, 1 = 활짝
    let open = 0.35 + 0.1 * Math.sin(f / 10);
    if (f >= m(1)) open = 0.35 + 0.3 * (0.5 + 0.5 * Math.sin((f - m(1)) / 7));
    if (f >= L2) open = interpolate(f, [L2, L2 + 15, half, half + 15], [0.4, 1, 1, 0.15], { extrapolateRight: "clamp" });
    const R = 230;
    const hole = 40 + 150 * open;
    return (
      <>
        <div style={{ position: "absolute", left: cx - R, top: 560, width: 2 * R, height: 2 * R, transform: `scale(${0.6 + 0.4 * a})`, opacity: a }}>
          <svg width={2 * R} height={2 * R} viewBox={`${-R} ${-R} ${2 * R} ${2 * R}`}>
            <circle r={R - 6} fill="#0b0b0f" stroke="#55555f" strokeWidth={10} />
            {Array.from({ length: 6 }).map((_, i) => {
              const ang = (i * 60 + open * 40) * (Math.PI / 180);
              const x = Math.cos(ang) * hole, y = Math.sin(ang) * hole;
              return (
                <path key={i} transform={`rotate(${i * 60 + open * 40})`}
                  d={`M ${hole} 0 L ${R} ${-R * 0.2} L ${R} ${R * 0.75} Z`} fill={i % 2 ? "#2c2c34" : "#3a3a44"} stroke="#0b0b0f" strokeWidth={4}
                  data-x={x} data-y={y} />
              );
            })}
            <circle r={hole} fill="#0d1a2b" />
            <circle r={hole * 0.35} cx={-hole * 0.25} cy={-hole * 0.25} fill="rgba(255,255,255,.18)" />
          </svg>
        </div>
        <Label x={cx} y={1050} text={f < L2 ? "48MP · 날개 6장" : f < half ? "어두움 → 활짝" : "밝음 → 좁게"} align="center" w={700} size={40}
          color={f < L2 ? C.white : f < half ? C.yellow : C.teal} />
      </>
    );
  }

  if (s.type === "island") {
    const a = at(0), shrink = ramp(m(0) + 10, m(0) + 30), b = at(1);
    const pw = interpolate(shrink, [0, 1], [300, 190]);
    return (
      <>
        <div style={{ position: "absolute", left: cx - 300, top: 560, width: 600, height: 560, borderRadius: "90px 90px 0 0", border: "6px solid #8b8b96",
          borderBottom: "none", opacity: a }}>
          <div style={{ position: "absolute", left: 300 - pw / 2 - 6, top: 34, width: pw, height: 70, borderRadius: 35, background: "#000",
            border: "3px solid #3a3a44" }} />
          <Label x={300} y={130} text={shrink > 0.5 ? "더 작아진 섬" : "다이내믹 아일랜드"} align="center" w={500} size={30} color={C.white} />
          {[0, 1, 2].map((i) => {
            const p = pop(f, m(1) + 8 + i * 6, fps) * b;
            const col = [C.green, C.orange, C.blue][i];
            return (
              <div key={i} style={{ position: "absolute", left: 60, top: 220 + i * 105, width: 480, height: 84, borderRadius: 42,
                background: "#15151a", border: `3px solid ${col}`, opacity: p, transform: `translateY(${(1 - p) * -30}px)`,
                display: "flex", alignItems: "center", gap: 18, padding: "0 26px", fontFamily: SANS, fontWeight: 700, fontSize: 32, color: C.white }}>
                <div style={{ width: 34, height: 34, borderRadius: 17, background: col }} />{["배달 도착 3분", "경기 2 : 1", "택시 5분 거리"][i]}
              </div>
            );
          })}
        </div>
      </>
    );
  }

  if (s.type === "price") {
    const a = at(0), b = at(1);
    return (
      <>
        <div style={{ position: "absolute", top: 640, width: W, textAlign: "center", fontFamily: MONO, fontWeight: 700, fontSize: 190, color: C.white,
          opacity: a, transform: `scale(${0.8 + 0.2 * a})` }}>$1,199</div>
        <Label x={cx} y={905} text="18 PRO · 256GB부터" align="center" w={700} size={32} />
        <div style={{ position: "absolute", left: cx - 150, top: 1000, width: 320, height: 110, borderRadius: 55, background: `${C.red}22`,
          border: `4px solid ${C.red}`, opacity: b, transform: `rotate(-4deg) scale(${b})`, display: "flex", alignItems: "center", justifyContent: "center",
          fontFamily: MONO, fontWeight: 700, fontSize: 56, color: C.red }}>+$100</div>
      </>
    );
  }

  if (s.type === "nonew") {
    const a = at(0), b = at(1);
    const years = ["2023", "2024", "2025", "2026"];
    return (
      <>
        <Label x={cx} y={540} text="새 최상급 게이밍 그래픽카드" align="center" w={860} size={36} color={C.white} />
        {years.map((y, i) => {
          const last = i === 3;
          const p = pop(f, i * 6, fps) * a;
          return (
            <div key={y} style={{ position: "absolute", left: SAFE + 20 + i * 205, top: 640, width: 180, opacity: p, transform: `translateY(${(1 - p) * 30}px)` }}>
              <div style={{ height: 300, borderRadius: 26, border: `4px ${last ? "dashed" : "solid"} ${last ? C.red : "#5a5a66"}`,
                background: last ? `${C.red}14` : "#121217", display: "flex", alignItems: "center", justifyContent: "center",
                fontFamily: SANS, fontWeight: 900, fontSize: last ? 120 * Math.max(0.01, b) : 70, color: last ? C.red : "#8b8b96" }}>{last ? "0" : "NEW"}</div>
              <div style={{ textAlign: "center", fontFamily: MONO, fontSize: 40, color: last ? C.red : C.dim, marginTop: 16 }}>{y}</div>
            </div>
          );
        })}
      </>
    );
  }

  if (s.type === "gpucard") {
    const a = at(0), b = at(1), c = at(2);
    const ry = -28 + Math.sin(f / 40) * 14, rx = 12;
    const L = 760, H = 300, D = 70;
    const fan = (x: number) => (
      <div key={x} style={{ position: "absolute", left: x, top: 40, width: 220, height: 220, borderRadius: 110, background: "#0d0d11", border: "6px solid #2b2b33" }}>
        <svg width={220} height={220} viewBox="-110 -110 220 220" style={{ transform: `rotate(${f * 14}deg)` }}>
          {Array.from({ length: 9 }).map((_, k) => (
            <path key={k} transform={`rotate(${k * 40})`} d="M 14 -6 Q 70 -40 96 -6 Q 60 4 14 6 Z" fill="#3c3c46" />
          ))}
          <circle r={26} fill="#1a1a20" stroke={C.green} strokeWidth={3} />
        </svg>
      </div>
    );
    return (
      <>
        <div style={{ position: "absolute", left: cx - L / 2, top: 600, width: L, height: H, perspective: 1600, opacity: a }}>
          <div style={{ position: "absolute", inset: 0, transformStyle: "preserve-3d",
            transform: `rotateX(${rx}deg) rotateY(${ry}deg) scale(${0.75 + 0.25 * a})` }}>
            {/* 앞면 */}
            <div style={{ position: "absolute", inset: 0, borderRadius: 30, background: "linear-gradient(160deg,#3a3a44,#17171c 60%)",
              border: "3px solid #55555f", transform: `translateZ(${D / 2}px)`, boxShadow: `0 0 60px ${C.green}22` }}>
              {[22, 270, 518].map(fan)}
              <div style={{ position: "absolute", left: 24, bottom: 14, fontFamily: MONO, fontSize: 26, color: C.green, letterSpacing: 4 }}>RTX 5090</div>
            </div>
            {/* 위 옆면 */}
            <div style={{ position: "absolute", left: 0, top: 0, width: L, height: D, background: "#2a2a31", borderRadius: 12,
              transform: `rotateX(90deg) translateZ(${D / 2}px)`, transformOrigin: "50% 50%" }} />
            {/* 오른쪽 옆면 */}
            <div style={{ position: "absolute", left: L / 2 - D / 2, top: 0, width: D, height: H, background: "#202026",
              transform: `rotateY(90deg) translateZ(${L / 2}px)` }} />
            {/* 아래 녹색 기판 줄 */}
            <div style={{ position: "absolute", left: 40, top: H - 8, width: L - 80, height: 20, background: "#1f5135",
              transform: `translateZ(${-D / 2}px)` }} />
          </div>
        </div>
        <div style={{ position: "absolute", left: SAFE, top: 1010, width: W - 2 * SAFE, display: "flex", justifyContent: "space-between" }}>
          {[{ p: b, n: Math.round(21760 * Math.min(1, b)).toLocaleString(), l: "CUDA 코어", col: C.green },
            { p: c, n: `${Math.round(32 * Math.min(1, c))}GB`, l: "GDDR7 메모리", col: C.purple }].map((r, i) => (
            <div key={i} style={{ width: 400, opacity: Math.min(1, r.p * 1.5), textAlign: "center" }}>
              <div style={{ fontFamily: MONO, fontWeight: 700, fontSize: 78, color: r.col }}>{r.n}</div>
              <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: 34, color: C.dim }}>{r.l}</div>
            </div>
          ))}
        </div>
      </>
    );
  }

  if (s.type === "krw") {
    const g1 = ramp(m(1), m(1) + 20), g2 = ramp(m(2), m(2) + 26), d = at(3);
    const maxH = 520, base = 1180;
    const bars = [{ x: cx - 300, v: 367, g: g1, label: "2025.01 출시", col: "#8b8b96" }, { x: cx + 60, v: 730, g: g2, label: "2026.08", col: C.red }];
    return (
      <>
        <Label x={cx} y={540} text="RTX 5090 국내 판매가" align="center" w={860} size={36} color={C.white} />
        {bars.map((b, i) => {
          const h = (maxH * b.v) / 730 * b.g;
          return (
            <div key={i}>
              <div style={{ position: "absolute", left: b.x, top: base - h, width: 240, height: h, borderRadius: "22px 22px 0 0", background: b.col }} />
              {b.g > 0.05 && <div style={{ position: "absolute", left: b.x - 40, top: base - h - 84, width: 320, textAlign: "center", fontFamily: SANS,
                fontWeight: 900, fontSize: 62, color: i ? C.red : C.white }}>{Math.round(b.v * b.g)}만{i ? "+" : ""}</div>}
              <div style={{ position: "absolute", left: b.x - 40, top: base + 16, width: 320, textAlign: "center", fontFamily: MONO, fontSize: 32, color: C.dim }}>{b.label}</div>
            </div>
          );
        })}
        <div style={{ position: "absolute", left: SAFE, top: base, width: W - 2 * SAFE, height: 4, background: "#3a3a44" }} />
        <div style={{ position: "absolute", left: cx - 360, top: 600, width: 300, height: 110, borderRadius: 55, border: `5px solid ${C.yellow}`,
          background: `${C.yellow}1a`, transform: `rotate(-6deg) scale(${d})`, opacity: d, display: "flex", alignItems: "center", justifyContent: "center",
          fontFamily: SANS, fontWeight: 900, fontSize: 60, color: C.yellow }}>×2</div>
      </>
    );
  }

  if (s.type === "factory") {
    const a = at(0), b = at(2), c = at(3);
    // 메모리 칩들이 컨베이어를 따라 오다가 AI 서버 쪽으로 빨려 간다
    const chips = Array.from({ length: 7 });
    return (
      <>
        <div style={{ position: "absolute", left: SAFE, top: 600, width: 300, height: 200, borderRadius: 24, border: `4px solid ${C.blue}`,
          background: "#121a26", opacity: a, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center" }}>
          <div style={{ fontFamily: MONO, fontSize: 30, color: C.blue, letterSpacing: 3 }}>GDDR7</div>
          <div style={{ fontFamily: SANS, fontWeight: 800, fontSize: 44, color: C.white }}>메모리 공장</div>
        </div>
        <div style={{ position: "absolute", right: SAFE, top: 540, width: 300, height: 220, borderRadius: 24, border: `4px solid ${C.purple}`,
          background: "#1a1226", opacity: b, transform: `scale(${0.7 + 0.3 * b})`, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center" }}>
          <div style={{ display: "flex", flexDirection: "column", gap: 8, marginBottom: 10 }}>{[0, 1, 2].map((k) => <div key={k} style={{ width: 150, height: 22, borderRadius: 6, background: "#2a1d3d", border: `2px solid ${C.purple}`, display: "flex", alignItems: "center", paddingLeft: 10 }}><div style={{ width: 8, height: 8, borderRadius: 4, background: (f + k * 7) % 20 < 10 ? C.green : "#334" }} /></div>)}</div>
          <div style={{ fontFamily: SANS, fontWeight: 800, fontSize: 44, color: C.purple }}>AI 서버</div>
        </div>
        <div style={{ position: "absolute", right: SAFE, top: 960, width: 300, height: 190, borderRadius: 24, border: "4px solid #5a5a66",
          background: "#141418", opacity: Math.max(a * 0.6, c), display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center" }}>
          <div style={{ fontFamily: MONO, fontSize: 30, color: "#6b6b75", letterSpacing: 4 }}>PC</div>
          <div style={{ fontFamily: SANS, fontWeight: 800, fontSize: 40, color: "#8b8b96" }}>게이머</div>
          {c > 0.5 && <div style={{ fontFamily: SANS, fontWeight: 800, fontSize: 30, color: C.red }}>대기 중…</div>}
        </div>
        {chips.map((_, i) => {
          const t = ((f - m(1)) / 40 + i / chips.length) % 1;
          if (f < m(1)) return null;
          const toAI = f >= m(2);
          const x0 = SAFE + 300, x1 = W - SAFE - 300;
          const x = x0 + (x1 - x0) * t;
          const y = toAI ? interpolate(t, [0, 1], [690, 640]) : 690;
          return <div key={i} style={{ position: "absolute", left: x - 26, top: y, width: 52, height: 36, borderRadius: 6, background: C.blue,
            border: "3px solid #9cc2ff", opacity: Math.sin(t * Math.PI) }} />;
        })}
        {c > 0 && <Label x={cx} y={1220} text="우선순위: AI > 게이머" align="center" w={860} size={44} color={C.yellow} />}
      </>
    );
  }

  if (s.type === "timeline") {
    const a = at(0), b = at(1), c = at(2);
    const pts = [{ y: "2025.01", t: "RTX 50 출시", col: C.green, p: a }, { y: "2026", t: "신제품 없음", col: C.red, p: a },
      { y: "2027.01?", t: "RTX 50 슈퍼", col: C.yellow, p: b }, { y: "2027~", t: "RTX 60", col: C.purple, p: c }];
    return (
      <>
        <div style={{ position: "absolute", left: SAFE + 60, top: 560, width: 6, height: 700, background: "#3a3a44" }} />
        {pts.map((q, i) => (
          <div key={i} style={{ position: "absolute", left: SAFE + 36, top: 560 + i * 180, opacity: q.p, transform: `translateX(${(1 - q.p) * -40}px)`,
            display: "flex", alignItems: "center", gap: 34 }}>
            <div style={{ width: 54, height: 54, borderRadius: 27, background: C.bg, border: `8px solid ${q.col}` }} />
            <div>
              <div style={{ fontFamily: MONO, fontSize: 34, color: C.dim }}>{q.y}</div>
              <div style={{ fontFamily: SANS, fontWeight: 900, fontSize: 56, color: q.col }}>{q.t}</div>
            </div>
          </div>
        ))}
      </>
    );
  }

  // 블렌더 3D 장면 (X3D.tsx)
  if (s.type.startsWith("x_")) return <X3D s={s} f={f} fps={fps} />;
  if (s.type === "photo") return <PhotoScene s={s as any} f={f} fps={fps} />;
  if (s.type === "photo2") return <Photo2Scene s={s as any} f={f} fps={fps} />;
  if (s.type === "video") return <VideoScene s={s as any} f={f} fps={fps} />;
  if (s.type.startsWith("m_")) return <ManimScene s={s as any} f={f} fps={fps} />;

  // 원리 해부 장면 (Explain.tsx)
  const EX = EXPLAIN[s.type];
  if (EX) return <EX c={{ f, fps, marks: s.marks }} v={s.v || {}} />;

  // ================= 자동 제작용 범용 장면 (v 데이터로 그림) =================
  const L = Math.max(1, s.marks.length - 1);
  const ap = (i: number, n: number) => pop(f, m(Math.min(L - 1, Math.floor((i * L) / Math.max(1, n)))), fps);
  const col = (c?: string, d = C.teal) => ((C as any)[c || ""] as string) || d;
  const v = s.v || {};

  if (s.type === "hero") {
    const a = at(0);
    return (
      <>
        {v.icon && <div style={{ position: "absolute", left: cx - 200, top: 500, opacity: a, transform: `scale(${0.7 + 0.3 * a})` }}>
          <DeviceIcon kind={v.icon} size={400} f={f} /></div>}
        {v.kicker && <Label x={cx} y={v.icon ? 920 : 600} text={v.kicker} align="center" w={W - 2 * SAFE} size={36} color={C.teal} />}
        <div style={{ position: "absolute", left: SAFE, top: v.icon ? 975 : 660, width: W - 2 * SAFE, textAlign: "center", fontFamily: SANS, fontWeight: 900,
          fontSize: fitSz(String(v.title || ""), W - 2 * SAFE, 104), color: C.white, letterSpacing: -2, opacity: a }}>{v.title}</div>
        {v.big && <div style={{ position: "absolute", left: SAFE, top: v.icon ? 1110 : 800, width: W - 2 * SAFE, textAlign: "center", fontFamily: MONO,
          fontWeight: 700, fontSize: fitSz(String(v.big), W - 2 * SAFE, 120), color: col(v.color, C.orange), opacity: at(1) }}>{v.big}</div>}
      </>
    );
  }

  if (s.type === "device") {
    const a = at(0);
    const tags: string[] = v.tags || [];
    return (
      <>
        <div style={{ position: "absolute", left: cx - 230, top: 500, opacity: a, transform: `scale(${0.75 + 0.25 * a})` }}>
          <DeviceIcon kind={v.kind || "box"} size={460} f={f} label={v.label} /></div>
        {v.label && <Label x={cx} y={990} text={v.label} align="center" w={W - 2 * SAFE} size={44} color={C.white} />}
        {tags.slice(0, 3).map((t, i) => {
          const p = ap(i + 1, tags.length + 1);
          return <div key={i} style={{ position: "absolute", left: SAFE, top: 1060 + i * 74, width: W - 2 * SAFE, textAlign: "center", opacity: p,
            transform: `translateY(${(1 - p) * 20}px)`, fontFamily: SANS, fontWeight: 800, fontSize: fitSz(t, W - 2 * SAFE, 46),
            color: [C.teal, C.orange, C.yellow][i] }}>{t}</div>;
        })}
      </>
    );
  }

  if (s.type === "stats") {
    const items: any[] = (v.items || []).slice(0, 3);
    return (
      <>
        {v.title && <Label x={cx} y={540} text={v.title} align="center" w={W - 2 * SAFE} size={36} color={C.white} />}
        {items.map((it, i) => {
          const p = ap(i, items.length);
          const num = Number(it.value) || 0;
          const dec = String(it.value).includes(".") ? String(it.value).split(".")[1].length : 0;
          const shown = (num * Math.min(1, p)).toLocaleString("ko-KR", { minimumFractionDigits: dec, maximumFractionDigits: dec });
          const txt = `${it.prefix || ""}${shown}${it.unit || ""}`;
          return (
            <div key={i} style={{ position: "absolute", left: SAFE, top: 640 + i * 230, width: W - 2 * SAFE, textAlign: "center", opacity: Math.min(1, p * 1.4) }}>
              <div style={{ fontFamily: MONO, fontWeight: 700, fontSize: fitSz(txt, W - 2 * SAFE, 120, 700), color: col(it.color, [C.teal, C.orange, C.purple][i]) }}>{txt}</div>
              <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: 38, color: C.dim, marginTop: -6 }}>{it.label}</div>
            </div>
          );
        })}
      </>
    );
  }

  if (s.type === "bars") {
    const items: any[] = (v.items || []).slice(0, 4);
    const mx = Math.max(1e-9, ...items.map((it) => Math.abs(Number(it.value) || 0)));
    const n = items.length, bw = Math.min(220, (W - 2 * SAFE - (n - 1) * 40) / n), base = 1200, maxH = 520;
    const x0 = cx - (n * bw + (n - 1) * 40) / 2;
    return (
      <>
        {v.title && <Label x={cx} y={540} text={v.title} align="center" w={W - 2 * SAFE} size={36} color={C.white} />}
        {items.map((it, i) => {
          const g = interpolate(ap(i, n), [0, 1], [0, 1]);
          const h = (maxH * Math.abs(Number(it.value) || 0)) / mx * Math.min(1, g);
          const x = x0 + i * (bw + 40);
          const c = col(it.color, i === n - 1 ? C.orange : "#8b8b96");
          const disp = String(it.display ?? it.value);
          return (
            <div key={i}>
              <div style={{ position: "absolute", left: x, top: base - h, width: bw, height: h, borderRadius: "18px 18px 0 0", background: c }} />
              {g > 0.05 && <div style={{ position: "absolute", left: x - 30, top: base - h - 76, width: bw + 60, textAlign: "center", fontFamily: SANS,
                fontWeight: 900, fontSize: fitSz(disp, bw + 60, 56), color: c === "#8b8b96" ? C.white : c }}>{disp}</div>}
              <div style={{ position: "absolute", left: x - 20, top: base + 16, width: bw + 40, textAlign: "center", fontFamily: SANS, fontWeight: 700,
                fontSize: fitSz(String(it.label), bw + 40, 32, 700), color: C.dim }}>{it.label}</div>
            </div>
          );
        })}
        <div style={{ position: "absolute", left: SAFE, top: base, width: W - 2 * SAFE, height: 4, background: "#3a3a44" }} />
      </>
    );
  }

  if (s.type === "compare2") {
    const sides = [v.left || {}, v.right || {}];
    const colW = (W - 2 * SAFE - 70) / 2;
    return (
      <div style={{ position: "absolute", left: SAFE, width: W - 2 * SAFE, top: 380, height: 900, display: "flex", alignItems: "center", justifyContent: "space-between" }}>
        {sides.map((sd: any, k: number) => {
          const p = ap(k, 2);
          const c = k ? C.orange : C.teal;
          const pts: string[] = (sd.points || []).slice(0, 3);
          return (
            <React.Fragment key={k}>
              {k === 1 && <div style={{ fontFamily: SANS, fontWeight: 900, fontSize: 40, color: C.white, opacity: ap(1, 2) }}>VS</div>}
              <div style={{ width: colW, borderRadius: 28, border: `4px solid ${c}`, background: "rgba(10,12,18,0.88)", opacity: p,
                transform: `translateY(${(1 - p) * 30}px) scale(${0.92 + 0.08 * p})`, padding: "30px 26px", boxSizing: "border-box",
                boxShadow: `0 0 40px ${c}33` }}>
                <div style={{ fontFamily: SANS, fontWeight: 900, fontSize: fitSz(String(sd.label || ""), colW - 52, 64), color: c, textAlign: "center" }}>{sd.label}</div>
                {pts.map((t, i) => (
                  <div key={i} style={{ marginTop: 22, fontFamily: SANS, fontWeight: 800, fontSize: fitSz(t, colW - 52, 44, 800), color: C.white, textAlign: "center",
                    opacity: interpolate(f, [m(0) + 8 + i * 6, m(0) + 16 + i * 6], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) }}>{t}</div>
                ))}
              </div>
            </React.Fragment>
          );
        })}
      </div>
    );
  }

  if (s.type === "flow") {
    const steps: any[] = (v.steps || []).slice(0, 4);
    const n = steps.length, bh = 150, gap = 70, total = n * bh + (n - 1) * gap, top0 = 560 + Math.max(0, (640 - total) / 2);
    return (
      <>
        {steps.map((st, i) => {
          const p = ap(i, n);
          const c = col(st.color, [C.blue, C.purple, C.orange, C.teal][i]);
          return (
            <div key={i} style={{ opacity: p }}>
              <div style={{ position: "absolute", left: SAFE, width: W - 2 * SAFE, top: top0 + i * (bh + gap), height: bh, display: "flex", justifyContent: "center", alignItems: "center" }}>
                <div style={{ maxWidth: W - 2 * SAFE, padding: "14px 44px", borderRadius: 26, border: `4px solid ${c}`, background: "rgba(10,12,18,0.88)",
                  display: "flex", flexDirection: "column", alignItems: "center", transform: `translateX(${(1 - p) * -40}px) scale(${0.9 + 0.1 * p})`,
                  boxShadow: `0 0 30px ${c}33` }}>
                  <div style={{ fontFamily: SANS, fontWeight: 900, fontSize: fitSz(String(st.label), W - 2 * SAFE - 100, 58), color: C.white, whiteSpace: "nowrap" }}>{st.label}</div>
                  {st.sub && <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: fitSz(String(st.sub), W - 2 * SAFE - 100, 36, 700), color: c, whiteSpace: "nowrap" }}>{st.sub}</div>}
                </div>
              </div>
              {i < n - 1 && <div style={{ position: "absolute", left: cx - 3, top: top0 + i * (bh + gap) + bh + 8, width: 6, height: gap - 16, background: "#55555f" }} />}
            </div>
          );
        })}
      </>
    );
  }

  if (s.type === "timeline2") {
    const pts: any[] = (v.points || []).slice(0, 5);
    return (
      <>
        <div style={{ position: "absolute", left: SAFE + 60, top: 560, width: 6, height: 150 * pts.length, background: "#3a3a44" }} />
        {pts.map((q, i) => {
          const p = ap(i, pts.length);
          const c = col(q.color, [C.green, C.teal, C.yellow, C.orange, C.purple][i]);
          return (
            <div key={i} style={{ position: "absolute", left: SAFE + 36, top: 545 + i * 150, opacity: p, transform: `translateX(${(1 - p) * -40}px)`,
              display: "flex", alignItems: "center", gap: 34 }}>
              <div style={{ width: 54, height: 54, borderRadius: 27, background: C.bg, border: `8px solid ${c}`, flex: "none" }} />
              <div>
                <div style={{ fontFamily: MONO, fontSize: 32, color: C.dim }}>{q.when}</div>
                <div style={{ fontFamily: SANS, fontWeight: 900, fontSize: fitSz(String(q.what), W - 2 * SAFE - 120, 52), color: c }}>{q.what}</div>
              </div>
            </div>
          );
        })}
      </>
    );
  }

  if (s.type === "grid") {
    const n = Math.max(1, Math.min(12, Number(v.count) || 4));
    const perRow = n <= 4 ? n : n <= 6 ? 3 : 4;
    const sz = Math.min(200, (W - 2 * SAFE - (perRow - 1) * 24) / perRow);
    const rows = Math.ceil(n / perRow);
    const c = col(v.color, C.purple);
    return (
      <>
        {v.title && <Label x={cx} y={540} text={v.title} align="center" w={W - 2 * SAFE} size={36} color={C.white} />}
        {Array.from({ length: n }).map((_, i) => {
          const r = Math.floor(i / perRow), k = i % perRow, inRow = Math.min(perRow, n - r * perRow);
          const x = cx - (inRow * sz + (inRow - 1) * 24) / 2 + k * (sz + 24);
          return <Tile key={i} x={x} y={630 + r * (sz + 24)} s={sz} color={c} on={pop(f, i * 3, fps) * at(0)} text={v.tile || ""} />;
        })}
        {v.label && <Label x={cx} y={650 + rows * (sz + 24)} text={v.label} align="center" w={W - 2 * SAFE} size={44} color={C.white} />}
      </>
    );
  }

  if (s.type === "quote") {
    const a = at(0), b = at(Math.min(1, L - 1));
    return (
      <>
        <div style={{ position: "absolute", left: SAFE, top: 470, fontFamily: SANS, fontWeight: 900, fontSize: 200, color: `${C.teal}55`, lineHeight: 1 }}>“</div>
        <div style={{ position: "absolute", left: SAFE + 20, top: 700, width: W - 2 * SAFE - 40, fontFamily: SANS, fontWeight: 900, fontSize: 64, lineHeight: 1.35,
          color: C.white, opacity: a, transform: `translateY(${(1 - a) * 20}px)` }}>{v.text}</div>
        <Label x={SAFE + 20} y={1120} text={`— ${v.who || ""}`} size={40} w={W - 2 * SAFE - 40} color={C.teal} />
        <div style={{ opacity: b }} />
      </>
    );
  }

  // summary
  const a = at(0), b = s.marks.length > 2 ? at(1) : pop(f, m(0) + 14, fps);
  return (
    <>
      {(s.v?.rows ? s.v.rows.map((r: string[], i: number) => ({ p: i ? b : a, icon: r[0], text: r[1], col: (C as any)[r[2]] || C.teal }))
        : [{ p: a, icon: "❄", text: "칩: 메모리 옆으로 → 덜 뜨겁게", col: C.teal }, { p: b, icon: "◎", text: "카메라: 가변 조리개", col: C.yellow }]).map((r: any, i: number) => (
        <div key={i} style={{ position: "absolute", left: SAFE, width: W - 2 * SAFE, top: 600 + i * 170, height: 140, display: "flex", justifyContent: "center", alignItems: "center",
          opacity: r.p, transform: `translateX(${(1 - r.p) * -60}px)` }}>
          <div style={{ maxWidth: W - 2 * SAFE, borderRadius: 28, border: `4px solid ${r.col}`, background: "rgba(10,12,18,0.88)", boxShadow: `0 0 30px ${r.col}33`,
            display: "flex", alignItems: "center", gap: 22, padding: "18px 34px", fontFamily: SANS, fontWeight: 800,
            fontSize: fitSz(String(r.text), W - 2 * SAFE - 150, 52, 800), color: C.white, whiteSpace: "nowrap" }}>
            <span style={{ fontSize: 56, color: r.col, fontWeight: 900 }}>{r.icon}</span>{r.text}
          </div>
        </div>
      ))}
    </>
  );
};

// 화면이 쉬지 않게: 장면 시작에 살짝 밀고 들어오고(push-in), 이후 아주 천천히 다가간다.
// (안전 여백 검사를 넘지 않도록 확대 폭은 작게)
const CameraMove: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const inP = spring({ frame: f, fps, config: { damping: 20, stiffness: 120 } });
  const scale = 1.12 - 0.12 * inP + Math.min(0.02, f * 0.0004);
  const dy = (1 - inP) * 40 - Math.min(14, f * 0.25);
  return <AbsoluteFill style={{ transform: `translateY(${dy}px) scale(${scale})`, transformOrigin: "50% 48%" }}>{children}</AbsoluteFill>;
};

// 장면 전환: 장면마다 번쩍·확 줌·밀어내기·휙 중 하나
const TRANS_SET: Record<string, number[]> = { classic: [0, 1, 2, 3, 4, 5], editorial: [1, 2, 2, 1], chapter: [0, 3, 5, 0, 3] };
const Trans: React.FC<{ i: number; look?: string; children: React.ReactNode }> = ({ i, look = "classic", children }) => {
  const f = useCurrentFrame();
  if (i === 0) return <>{children}</>;
  const set = TRANS_SET[look] || TRANS_SET.classic;
  const kind = set[(i * 7 + 3) % set.length];
  const p = interpolate(f, [0, 9], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const e = 1 - Math.pow(1 - p, 3);
  let style: React.CSSProperties = {};
  if (kind === 1) style = { transform: `scale(${1.25 - 0.25 * e})`, filter: `blur(${(1 - e) * 14}px)` };
  if (kind === 2) style = { transform: `translateX(${(1 - e) * 260}px)`, filter: `blur(${(1 - e) * 8}px)` };
  if (kind === 3) style = { transform: `translateY(${(1 - e) * -220}px) rotate(${(1 - e) * -3}deg)`, filter: `blur(${(1 - e) * 10}px)` };
  if (kind === 4 && f < 8) {  // 지지직: 색이 어긋났다가 맞춰짐
    const g = (8 - f) * 2.2, jx = ((f * 37) % 7) - 3;
    style = { transform: `translateX(${jx * 4}px)`, filter: `drop-shadow(${g}px 0 0 rgba(255,0,90,0.85)) drop-shadow(${-g}px 0 0 rgba(0,230,255,0.85))` };
  }
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ ...style, transformOrigin: "50% 45%" }}>{children}</AbsoluteFill>
      {kind === 0 && f < 8 && <AbsoluteFill style={{ background: "#fff", opacity: 0.55 * (1 - f / 8), pointerEvents: "none" }} />}
      {kind === 4 && f < 6 && <AbsoluteFill style={{ background: `repeating-linear-gradient(0deg, rgba(255,255,255,0.08) 0 2px, transparent 2px ${6 + f}px)`, pointerEvents: "none" }} />}
      {kind === 5 && f < 16 && <AbsoluteFill style={{ pointerEvents: "none", mixBlendMode: "screen", opacity: Math.sin((f / 16) * Math.PI) * 0.9,
        background: `radial-gradient(ellipse at ${-20 + f * 9}% 40%, rgba(255,170,60,0.95) 0%, rgba(255,60,120,0.5) 25%, transparent 55%)` }} />}
    </AbsoluteFill>
  );
};

const IconAt: React.FC<{ name: string }> = ({ name }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  return <AnimIcon name={name} f={f} fps={fps} at={8} x={W - SAFE - 170} y={330} />;
};

// 입자 터짐 (뽁·쿵·띡 장면)
const Burst: React.FC<{ at: number; color?: string }> = ({ at, color = "#5eead4" }) => {
  const f = useCurrentFrame() - at;
  if (f < 0 || f > 22) return null;
  const p = f / 22, e = 1 - Math.pow(1 - p, 3);
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      {Array.from({ length: 22 }).map((_, k) => {
        const ang = (k / 22) * Math.PI * 2 + k * 0.3, dist = 120 + (k % 5) * 70;
        const x = W / 2 + Math.cos(ang) * dist * e, y = 820 + Math.sin(ang) * dist * e, r = 5 + (k % 3) * 3;
        return <div key={k} style={{ position: "absolute", left: x - r, top: y - r, width: r * 2, height: r * 2, borderRadius: r,
          background: k % 2 ? color : "#fff", opacity: 1 - p, boxShadow: `0 0 ${r * 3}px ${color}` }} />;
      })}
      <div style={{ position: "absolute", left: W / 2 - 200 * e, top: 820 - 200 * e, width: 400 * e, height: 400 * e, borderRadius: "50%",
        border: `6px solid ${color}`, opacity: (1 - p) * 0.8 }} />
    </AbsoluteFill>
  );
};

// 2D 장면 뒤에 깔리는 은은한 빛·떠다니는 입자 (3D 장면에선 가려짐)
const Ambient: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / 30;
  const dots = Array.from({ length: 34 }).map((_, i) => {
    const sx = (i * 197.3) % W, sy = (i * 311.7) % 1920, sp = 8 + (i % 5) * 5;
    const y = (sy - t * sp + 1920 * 4) % 1920, x = sx + Math.sin(t * 0.6 + i) * 24;
    const r = 2 + (i % 4) * 1.6, o = 0.12 + 0.18 * (0.5 + 0.5 * Math.sin(t * 1.3 + i * 2.1));
    return <div key={i} style={{ position: "absolute", left: x, top: y, width: r * 2, height: r * 2, borderRadius: r,
      background: i % 3 === 0 ? "#2dd4bf" : i % 3 === 1 ? "#c084fc" : "#60a5fa", opacity: o, boxShadow: `0 0 ${r * 5}px currentColor` }} />;
  });
  const gx = 50 + 18 * Math.sin(t * 0.25), gy = 45 + 10 * Math.cos(t * 0.2);
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <AbsoluteFill style={{ background: `radial-gradient(circle at ${gx}% ${gy}%, rgba(45,212,191,0.16) 0%, transparent 42%), radial-gradient(circle at ${100 - gx}% ${100 - gy}%, rgba(192,132,252,0.14) 0%, transparent 45%)` }} />
      {dots}
    </AbsoluteFill>
  );
};

export const TechShort: React.FC<TechProps> = ({ audio, mouth, scenes, lines, look = "classic" }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const cur = [...scenes].reverse().find((s) => s.start <= f / fps + 0.001) || scenes[0];
  const m = mouth[f] ?? 0;
  const classic = look !== "editorial" && look !== "chapter";
  const bg = look === "editorial" ? "#090c15" : look === "chapter" ? "#0a0a0b" : C.bg;
  return (
    <AbsoluteFill style={{ background: bg }} {...({ "data-qa-root": "1" } as any)}>
      <QAScan scenes={scenes} />
      {/* 아주 옅은 격자 (classic) */}
      {classic && <AbsoluteFill style={{ backgroundImage: `linear-gradient(${C.line}55 1px, transparent 1px), linear-gradient(90deg, ${C.line}55 1px, transparent 1px)`,
        backgroundSize: "90px 90px", opacity: 0.5 }} />}
      {classic && <Ambient />}
      {scenes.map((s, i) => (
        <Sequence key={i} from={Math.round(s.start * fps)} durationInFrames={Math.max(1, Math.round((s.end - s.start) * fps))}>
          <Trans i={i} look={look}>{s.type.startsWith("x_") || s.type.startsWith("photo") || s.type === "video" ? <SceneView s={s} /> : <CameraMove><SceneView s={s} /></CameraMove>}</Trans>
          {(s as any).icon && <IconAt name={(s as any).icon} />}
          {["pop", "boom", "beep"].includes((s as any).sfx) && <Burst at={Math.round((s.marks[0] ?? 0) * fps + 0.35 * fps)} color={(s as any).sfx === "boom" ? "#fb923c" : "#5eead4"} />}
          {s.note && <div style={{ position: "absolute", left: 500, top: look === "editorial" ? 1735 : 1650, width: W - SAFE - 500, textAlign: "right", fontFamily: SANS, fontSize: 24, color: "#8a8a96" }}>{s.note}</div>}
        </Sequence>
      ))}
      {look === "editorial" && <AbsoluteFill style={{ pointerEvents: "none", background: "linear-gradient(transparent 62%, rgba(9,12,21,0.92) 72%, #090c15 100%)" }} />}
      {look === "chapter" && <AbsoluteFill style={{ pointerEvents: "none", background: "radial-gradient(ellipse at 50% 45%, transparent 55%, rgba(0,0,0,0.55) 100%)" }} />}
      {look === "editorial" ? <CaptionsEditorial lines={lines} /> : look === "chapter" ? <CaptionsChapter lines={lines} /> : <Captions lines={lines} />}
      {look === "editorial" && <Timeline mouth={mouth} scenes={scenes} lines={lines} />}
      {look === "chapter" && <Chapters scenes={scenes} />}
      {classic && cur && <div style={{ position: "absolute", left: SAFE - 40, top: 1330 }}>
        <TechBot size={400} pose={cur.pose} mouth={m} frame={f} talking={m > 0.08} react={pop(f, Math.round(cur.start * fps), fps)} />
      </div>}
      {audio ? <Audio src={staticFile(audio)} /> : null}
    </AbsoluteFill>
  );
};
