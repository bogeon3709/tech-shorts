// 2026-12-11 뇌세포 컴퓨터 편: 이 편만의 구성. 자막·라벨 세트 = terminal (직전 OIS 편은 select).
// 게임 화면은 둠을 떠올리게 하는 오리지널 그림 (실제 게임 화면·캐릭터·로고 아님).
import React from "react";
import { AbsoluteFill, Audio, staticFile, useCurrentFrame } from "remotion";
import {
  Backdrop, Captions, CounterBox, FilmProps, FilmStyle, FPS, Grain, H, IconTimer, L, LightSweep, Look, MONO, MonoTag,
  Progress, SANS, SAFE, Shot, StepPill, T, Tilt, TimelineRig, W, clamp01, eo, ease, fr, lerp, sp, textW,
} from "./kit";

const MINT = "#5cf2c2";
const PINK = "#ff7a92";
const pick = (tr: number[][] | undefined, k: number) => (tr && tr.length ? tr[Math.max(0, Math.min(tr.length - 1, Math.round(k)))] : undefined);
const rnd = (k: number) => { const x = Math.sin(k * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

// ---------------------------------------------------------------- 오리지널 옛날식 1인칭 게임 화면 (돌 복도 + 괴물 + 총 + 아래 상태판)
// mx: 괴물 가로 위치(-1 왼쪽 ~ 1 오른쪽), mOn: 괴물 보임, fire: 총구 불꽃(0~1), hit: 괴물 맞음, dead: 화면 붉게, aim: 조준점 표시, sway: 시점 좌우
const GameScreen: React.FC<{ w: number; h: number; f: number; mx?: number; mOn?: number; fire?: number; hit?: number; dead?: number; aim?: number; sway?: number; hiLeft?: number }> =
  ({ w, h, f, mx = 0, mOn = 1, fire = 0, hit = 0, dead = 0, aim = 0, sway = 0, hiLeft = 0 }) => {
    const hud = Math.round(h * 0.17), vh = h - hud;
    const cx = w / 2 + sway * 60, hy = vh * 0.5;
    const bob = Math.sin(f / 6) * 4;
    // 복도: 바깥 사각형 → 안쪽 사각형 (원근)
    const o = { l: -40, r: w + 40, t: -20, b: vh + 20 };
    const i = { l: cx - w * 0.13, r: cx + w * 0.13, t: hy - vh * 0.16, b: hy + vh * 0.16 };
    const bricks: React.ReactNode[] = [];
    for (let k = 1; k < 9; k++) {
      const u = k / 9;
      const yl = lerp(o.t, i.t, u), yb = lerp(o.b, i.b, u);
      const xl = lerp(o.l, i.l, u), xr = lerp(o.r, i.r, u);
      bricks.push(<line key={"l" + k} x1={xl} y1={lerp(o.t, i.t, u)} x2={xl} y2={yb} stroke="#00000055" strokeWidth={3} />);
      bricks.push(<line key={"r" + k} x1={xr} y1={yl} x2={xr} y2={yb} stroke="#00000055" strokeWidth={3} />);
    }
    for (let k = 1; k < 7; k++) {
      const v = k / 7;
      bricks.push(<line key={"hl" + k} x1={o.l} y1={lerp(o.t, o.b, v)} x2={i.l} y2={lerp(i.t, i.b, v)} stroke="#00000040" strokeWidth={2} />);
      bricks.push(<line key={"hr" + k} x1={o.r} y1={lerp(o.t, o.b, v)} x2={i.r} y2={lerp(i.t, i.b, v)} stroke="#00000040" strokeWidth={2} />);
    }
    // 괴물 (오리지널: 웅크린 붉은 덩어리 + 빛나는 눈 두 개 + 짧은 뿔)
    const mX = cx + mx * w * 0.3, mY = hy + vh * 0.07, ms = w * 0.17 * (1 + 0.04 * Math.sin(f / 4));
    const mHit = hit > 0.01 ? Math.sin(hit * Math.PI) : 0;
    return (
      <svg width={w} height={h} viewBox={`0 0 ${w} ${h}`} style={{ display: "block" }}>
        <defs>
          <linearGradient id="gs_ceil" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#2a2622" /><stop offset="1" stopColor="#4a4238" /></linearGradient>
          <linearGradient id="gs_floor" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#3b3226" /><stop offset="1" stopColor="#1e1912" /></linearGradient>
          <linearGradient id="gs_wl" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stopColor="#5c5a52" /><stop offset="1" stopColor="#2c2b27" /></linearGradient>
          <linearGradient id="gs_wr" x1="1" y1="0" x2="0" y2="0"><stop offset="0" stopColor="#5c5a52" /><stop offset="1" stopColor="#2c2b27" /></linearGradient>
          <radialGradient id="gs_end"><stop offset="0" stopColor="#ff9a3a" /><stop offset="1" stopColor="#5a1e08" /></radialGradient>
          <radialGradient id="gs_flash"><stop offset="0" stopColor="#fff6c8" /><stop offset="0.4" stopColor="#ffb02e" /><stop offset="1" stopColor="#ff5a00" stopOpacity={0} /></radialGradient>
          <radialGradient id="gs_mon" cx="45%" cy="35%"><stop offset="0" stopColor="#e2563c" /><stop offset="0.7" stopColor="#8a1f16" /><stop offset="1" stopColor="#3d0a06" /></radialGradient>
        </defs>
        <polygon points={`${o.l},${o.t} ${o.r},${o.t} ${i.r},${i.t} ${i.l},${i.t}`} fill="url(#gs_ceil)" />
        <polygon points={`${o.l},${o.b} ${o.r},${o.b} ${i.r},${i.b} ${i.l},${i.b}`} fill="url(#gs_floor)" />
        <polygon points={`${o.l},${o.t} ${i.l},${i.t} ${i.l},${i.b} ${o.l},${o.b}`} fill="url(#gs_wl)" />
        <polygon points={`${o.r},${o.t} ${i.r},${i.t} ${i.r},${i.b} ${o.r},${o.b}`} fill="url(#gs_wr)" />
        <rect x={i.l} y={i.t} width={i.r - i.l} height={i.b - i.t} fill="url(#gs_end)" />
        {bricks}
        {/* 벽 횃불 빛 */}
        {[0.35, 0.7].map((u, k) => <circle key={k} cx={lerp(o.l, i.l, u) + 6} cy={lerp(o.t, i.t, u) + vh * 0.12} r={18} fill="#ffb347" opacity={0.6 + 0.3 * Math.sin(f / 3 + k)} style={{ filter: "blur(6px)" }} />)}
        {/* 왼쪽 강조 (왼쪽 전극 장면) */}
        {hiLeft > 0.01 && <rect x={0} y={0} width={w / 2} height={vh} fill={MINT} opacity={0.12 * hiLeft} />}
        {hiLeft > 0.01 && <rect x={8} y={8} width={w / 2 - 16} height={vh - 16} fill="none" stroke={MINT} strokeWidth={6} strokeDasharray="22 14" opacity={hiLeft} />}
        {/* 괴물 */}
        {mOn > 0.01 && (
          <g transform={`translate(${mX},${mY}) scale(${ms / 100})`} opacity={mOn}>
            <ellipse cx={0} cy={58} rx={70} ry={12} fill="#000" opacity={0.5} />
            <path d="M-60,50 C-80,0 -55,-55 0,-58 C55,-55 80,0 60,50 Z" fill="url(#gs_mon)" />
            <path d="M-38,-40 L-52,-78 L-22,-50 Z M38,-40 L52,-78 L22,-50 Z" fill="#d8c8a0" />
            <path d="M-60,30 L-88,52 L-62,44 Z M60,30 L88,52 L62,44 Z" fill="#6a160f" />
            <ellipse cx={-20} cy={-14} rx={12} ry={9} fill="#ffe35a" /><ellipse cx={20} cy={-14} rx={12} ry={9} fill="#ffe35a" />
            <circle cx={-20} cy={-14} r={4} fill="#300" /><circle cx={20} cy={-14} r={4} fill="#300" />
            <path d="M-26,14 Q0,30 26,14 L20,22 L10,16 L0,24 L-10,16 L-20,22 Z" fill="#2a0503" />
            {mHit > 0 && <circle cx={0} cy={0} r={70} fill="#fff" opacity={0.65 * mHit} />}
          </g>
        )}
        {/* 조준점 */}
        {aim > 0.01 && (
          <g transform={`translate(${lerp(cx, mX, aim)},${lerp(hy, mY, aim)})`} stroke={MINT} strokeWidth={4} fill="none" opacity={Math.min(1, aim * 1.5)}>
            <circle r={34} /><line x1={-52} y1={0} x2={-20} y2={0} /><line x1={20} y1={0} x2={52} y2={0} /><line x1={0} y1={-52} x2={0} y2={-20} /><line x1={0} y1={20} x2={0} y2={52} />
          </g>
        )}
        {/* 총 (오리지널 뭉툭한 권총) */}
        <g transform={`translate(${w / 2 + sway * 20},${vh + bob + 10 + fire * 14})`}>
          {fire > 0.01 && <circle cx={0} cy={-vh * 0.25} r={90 * fire} fill="url(#gs_flash)" />}
          <path d={`M-44,0 L-36,${-vh * 0.2} L36,${-vh * 0.2} L44,0 Z`} fill="#3a3d44" />
          <rect x={-22} y={-vh * 0.24} width={44} height={vh * 0.06} rx={6} fill="#555a63" />
          <path d={`M-70,0 Q-60,${-vh * 0.1} -36,${-vh * 0.12} L-30,0 Z`} fill="#b07a55" />
        </g>
        {/* 아래 상태판 */}
        <rect x={0} y={vh} width={w} height={hud} fill="#2b2b2e" />
        <rect x={0} y={vh} width={w} height={4} fill="#5a5a60" />
        {[["HP", "100%"], ["AMMO", "50"], ["ARMOR", "0%"]].map(([a, b], k) => (
          <g key={k} transform={`translate(${w * (0.17 + k * 0.33)},${vh + hud * 0.62})`}>
            <text textAnchor="middle" fontFamily={MONO} fontWeight={700} fontSize={hud * 0.38} fill="#d6352a">{b}</text>
            <text y={hud * 0.28} textAnchor="middle" fontFamily={MONO} fontSize={hud * 0.16} fill="#9a9aa2">{a}</text>
          </g>
        ))}
        {/* 죽음: 붉은 화면 */}
        {dead > 0.01 && <rect x={0} y={0} width={w} height={vh} fill="#b00000" opacity={0.55 * dead} />}
        {/* 주사선 (옛날 화면 느낌) */}
        {Array.from({ length: Math.ceil(h / 6) }).map((_, k) => <rect key={k} x={0} y={k * 6} width={w} height={2} fill="#000" opacity={0.18} />)}
      </svg>
    );
  };

// 화면 카드 (기울어진 모니터 틀)
const GameCard: React.FC<{ on: number; f: number; y?: number; w?: number; rx?: number; ry?: number; badge?: string; children?: React.ReactNode } & Omit<React.ComponentProps<typeof GameScreen>, "w" | "h">> =
  ({ on, f, y = 560, w = 860, rx = 10, ry = -12, badge, children, ...g }) => {
    const h = Math.round(w * 0.75);
    return (
      <Tilt rx={rx} ry={ry} on={on}>
        <div style={{ position: "absolute", left: (W - w) / 2 - 18, top: y - 18, width: w + 36, height: h + 36, borderRadius: 26, background: "linear-gradient(160deg, #2c3038, #0d0f13)",
          boxShadow: `0 60px 120px rgba(0,0,0,0.7), 0 0 80px ${MINT}22, inset 0 0 0 2px #ffffff1c` }}>
          <div style={{ position: "absolute", left: 18, top: 18, width: w, height: h, overflow: "hidden", borderRadius: 10 }}>
            <GameScreen w={w} h={h} f={f} {...g} />
          </div>
          {badge && (
            <div style={{ position: "absolute", left: 34, top: 34, padding: "8px 18px", borderRadius: 8, background: "rgba(0,0,0,0.7)", border: `2px solid ${MINT}`,
              fontFamily: MONO, fontWeight: 700, fontSize: 30, color: MINT, display: "flex", alignItems: "center", gap: 12 }}>
              <span style={{ width: 16, height: 16, borderRadius: 8, background: f % 30 < 18 ? "#ff4040" : "#5a1010" }} />{badge}
            </div>
          )}
          <div style={{ position: "absolute", inset: 0, borderRadius: 26, background: "linear-gradient(115deg, rgba(255,255,255,0.09) 0%, transparent 30%)", pointerEvents: "none" }} />
          {children}
        </div>
      </Tilt>
    );
  };

// ---------------------------------------------------------------- 전극 격자 (2D, 비스듬히): 켜진 쪽 패드가 민트로 빛나며 물결이 퍼짐
const ElectrodeGrid: React.FC<{ on: number; f: number; act: (i: number, j: number) => number; y?: number; n?: number }> = ({ on, f, act, y = 1080, n = 8 }) => {
  const size = 720, pitch = size / n, pad = pitch * 0.42;
  const cells: React.ReactNode[] = [];
  for (let i = 0; i < n; i++)
    for (let j = 0; j < n; j++) {
      const a = clamp01(act(i, j));
      const x = i * pitch + pitch / 2, yy = j * pitch + pitch / 2;
      const ring = ((f + i * 3) % 24) / 24;
      cells.push(
        <g key={`${i}-${j}`}>
          <line x1={x + pad / 2} y1={yy} x2={i < n / 2 ? -40 : size + 40} y2={yy + (i - n / 2) * 2} stroke="#b08a52" strokeWidth={2} opacity={0.35} />
          {a > 0.02 && <circle cx={x} cy={yy} r={pad * (0.8 + ring * 1.4)} fill="none" stroke={MINT} strokeWidth={3} opacity={a * (1 - ring)} />}
          <rect x={x - pad / 2} y={yy - pad / 2} width={pad} height={pad} rx={4} fill={a > 0.02 ? MINT : "#d9b45a"} opacity={a > 0.02 ? 0.55 + 0.45 * a : 0.9}
            style={a > 0.02 ? { filter: `drop-shadow(0 0 ${14 * a}px ${MINT})` } : undefined} />
        </g>,
      );
    }
  return (
    <Tilt rx={52} ry={0} rz={-8} on={on}>
      <div style={{ position: "absolute", left: (W - size) / 2, top: y, width: size, height: size, borderRadius: 24, background: "radial-gradient(circle at 50% 40%, #1a2a2a, #0a0f10)",
        boxShadow: "0 80px 120px rgba(0,0,0,0.7), inset 0 0 0 2px #ffffff14" }}>
        <svg width={size} height={size} style={{ overflow: "visible" }}>{cells}</svg>
      </div>
    </Tilt>
  );
};

// ---------------------------------------------------------------- 발화 기록 (점 그래프): mode 0 = 위쪽 무리 동시 발화(쏘기), 1 = 아래쪽 대각선 흐름(이동)
const Raster: React.FC<{ on: number; f: number; t: number; mode: number; y?: number }> = ({ on, f, t, mode, y = 1180 }) => {
  const w = W - 2 * SAFE + 40, rows = 14, h = 420, cols = 70;
  const dots: React.ReactNode[] = [];
  for (let c = 0; c < cols; c++) {
    const tt = (c - cols) / 24 + t; // 오른쪽 끝 = 지금
    const fk = Math.floor(tt * 24);
    for (let r = 0; r < rows; r++) {
      const top = r < rows / 2;
      let p = rnd(fk * 31 + r * 7) < 0.06 ? 1 : 0; // 평소 잡음
      if (mode === 0 && top && fk % 10 === 0) p = 1;
      if (mode === 1 && !top && (fk - (r - rows / 2) * 2) % 14 === 0) p = 1;
      if (!p) continue;
      const x = (c / cols) * w;
      const strong = (mode === 0 && top && fk % 10 === 0) || (mode === 1 && !top && (fk - (r - rows / 2) * 2) % 14 === 0);
      dots.push(<rect key={`${c}-${r}`} x={x} y={r * (h / rows) + 6} width={6} height={h / rows - 12} rx={2} fill={strong ? (mode === 0 ? T.spark : MINT) : "#ffffff55"} />);
    }
  }
  return (
    <div style={{ position: "absolute", left: SAFE - 20, top: y, width: w, height: h + 90, opacity: on, transform: `perspective(1600px) rotateX(16deg) translateY(${(1 - on) * 40}px)` }}>
      <div style={{ position: "absolute", inset: "-24px -24px", borderRadius: 22, background: "rgba(10,14,16,0.86)", border: "1.5px solid #ffffff18", boxShadow: "0 40px 80px rgba(0,0,0,0.6)" }} />
      <div style={{ position: "absolute", left: 0, top: -8, fontFamily: MONO, fontSize: 24, color: T.dim2 }}>SPIKES · 14 ch</div>
      <div style={{ position: "absolute", left: 0, top: 30, width: w, height: h }}>
        <div style={{ position: "absolute", left: 0, right: 0, top: h / 2, borderTop: "1px dashed #ffffff22" }} />
        <svg width={w} height={h}>{dots}</svg>
      </div>
    </div>
  );
};

// 행동 딱지 (FIRE / MOVE)
const ActChip: React.FC<{ x: number; y: number; text: string; color: string; on: number; icon: string }> = ({ x, y, text, color, on, icon }) => {
  if (on < 0.01) return null;
  const tw = textW(text, 54, 800, MONO) + 140;
  return (
    <div style={{ position: "absolute", left: x - tw / 2, top: y, width: tw, height: 100, borderRadius: 18, background: color, display: "flex", alignItems: "center", justifyContent: "center", gap: 16,
      fontFamily: MONO, fontWeight: 800, fontSize: 54, color: "#0b0e14", transform: `scale(${0.7 + 0.3 * on}) rotate(${(1 - on) * -6}deg)`, opacity: Math.min(1, on * 1.5),
      boxShadow: `0 20px 50px rgba(0,0,0,0.5), 0 0 40px ${color}88` }}>
      <span style={{ fontSize: 50 }}>{icon}</span>{text}
    </div>
  );
};

// 단계 줄 (피·피부 → 줄기세포 → 뉴런)
const StageRow: React.FC<{ k: number; on: number; y?: number }> = ({ k, on, y = 1490 }) => {
  const items = ["피·피부 세포", "줄기세포", "뉴런"];
  return (
    <div style={{ position: "absolute", left: SAFE - 20, width: W - 2 * SAFE + 40, top: y, display: "flex", alignItems: "center", justifyContent: "space-between", opacity: on,
      transform: `translateY(${(1 - on) * 30}px)` }}>
      {items.map((s, i) => (
        <React.Fragment key={i}>
          <div style={{ padding: "16px 22px", borderRadius: 10, background: i === k ? "rgba(92,242,194,0.16)" : "rgba(12,16,18,0.8)", borderLeft: `6px solid ${i <= k ? MINT : "#ffffff30"}`,
            border: `1.5px solid ${i === k ? MINT : "#ffffff22"}`, fontFamily: SANS, fontWeight: 800, fontSize: 40, color: i <= k ? "#fff" : "#ffffff66", whiteSpace: "nowrap",
            boxShadow: i === k ? `0 0 30px ${MINT}55` : "none", transform: `scale(${i === k ? 1.06 : 1})` }}>{s}</div>
          {i < items.length - 1 && <div style={{ fontFamily: MONO, fontSize: 44, color: i < k ? MINT : "#ffffff55", fontWeight: 700 }}>→</div>}
        </React.Fragment>
      ))}
    </div>
  );
};

// 인용 카드
const QuoteCard: React.FC<{ on: number; f: number }> = ({ on, f }) => (
  <Tilt rx={6} ry={-10} on={on}>
    <div style={{ position: "absolute", left: SAFE, width: W - 2 * SAFE, top: 640, padding: "56px 54px 48px", boxSizing: "border-box", borderRadius: 14, background: "rgba(8,14,14,0.9)",
      borderLeft: `10px solid ${MINT}`, boxShadow: `0 50px 100px rgba(0,0,0,0.7), 0 0 60px ${MINT}22` }}>
      <div style={{ fontFamily: MONO, fontSize: 30, color: MINT, marginBottom: 22 }}>{"> quote --source=interview"}</div>
      <div style={{ fontFamily: SANS, fontWeight: 800, fontSize: 70, color: "#fff", lineHeight: 1.2, letterSpacing: -2 }}>“e스포츠 챔피언?<br /><span style={{ color: MINT }}>절대 아닙니다.</span>”</div>
      <div style={{ fontFamily: SANS, fontWeight: 600, fontSize: 32, color: T.dim2, marginTop: 30 }}>— 브렛 케이건 · Cortical Labs 과학 책임자</div>
      {/* 트로피에 금지 표시 */}
      <svg width={170} height={170} viewBox="0 0 24 24" style={{ position: "absolute", right: 40, top: -60, transform: `rotate(${8 + Math.sin(f / 10) * 3}deg)`, filter: "drop-shadow(0 10px 20px rgba(0,0,0,0.6))" }}>
        <path d="M7 4h10v4a5 5 0 0 1-10 0z M7 5H4v2a3 3 0 0 0 3 3 M17 5h3v2a3 3 0 0 1-3 3 M12 13v4 M8 20h8" fill="none" stroke="#f2d27a" strokeWidth={1.6} strokeLinecap="round" />
        <circle cx={12} cy={12} r={10.5} fill="none" stroke="#ff4a4a" strokeWidth={1.8} /><line x1={4.6} y1={4.6} x2={19.4} y2={19.4} stroke="#ff4a4a" strokeWidth={1.8} />
      </svg>
    </div>
  </Tilt>
);

// 전기 비교 막대: 뇌 20W ↔ 칩 ×1,000,000 (추정) — 큰 막대는 화면 밖으로 뻗음
const PowerBars: React.FC<{ on: number; big: number }> = ({ on, big }) => {
  const x0 = SAFE, w = W - 2 * SAFE;
  return (
    <Tilt rx={14} ry={-14} on={on}>
      <div style={{ position: "absolute", left: x0, top: 760, width: w }}>
        <div style={{ fontFamily: MONO, fontSize: 50, fontWeight: 700, color: MINT, marginBottom: 18 }}>BRAIN · 20 W</div>
        <div style={{ height: 120, width: 34, borderRadius: 8, background: MINT, boxShadow: `0 0 30px ${MINT}` }} />
        <div style={{ fontFamily: MONO, fontSize: 50, fontWeight: 700, color: T.spark, marginTop: 90, marginBottom: 18, opacity: big > 0.01 ? 1 : 0.3 }}>SILICON · ≥ ×1,000,000</div>
        <div style={{ position: "relative", height: 120, width: lerp(34, w * 3.2, eo(big)), borderRadius: 8, background: `linear-gradient(90deg, ${T.spark}, #ffb15a)`, boxShadow: `0 0 40px ${T.spark}aa`,
          opacity: big > 0.01 ? 1 : 0.3 }} />
        <div style={{ fontFamily: SANS, fontSize: 40, color: T.dim2, marginTop: 34, opacity: big }}>연구자 추정 · 비슷한 계산 기준</div>
      </div>
    </Tilt>
  );
};

const IconBolt: React.FC<{ s?: number }> = ({ s = 80 }) => (
  <svg width={s} height={s} viewBox="0 0 24 24"><path d="M13 2 4 14h7l-1 8 9-12h-7z" fill={MINT} /></svg>
);
const IconCell: React.FC<{ s?: number }> = ({ s = 80 }) => (
  <svg width={s} height={s} viewBox="0 0 24 24" fill="none" stroke={MINT} strokeWidth={1.8} strokeLinecap="round">
    <circle cx={12} cy={12} r={3.5} /><path d="M12 8.5V3M15 10l5-3M15.5 13.5 21 16M12 15.5V21M9 13.5 3 17M8.8 10.3 4 6" />
  </svg>
);

export const E20261211neuron: React.FC<FilmProps> = (P) => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const tm = P.timing;
  const n = tm.lines.length;
  const s = (i: number) => L(tm, i).start;
  const at = (i: number) => fr(s(i));
  const inLine = (a: number, b: number) => t >= s(a) - 0.05 && (b + 1 >= n ? true : t < s(b + 1) - 0.05);
  const words = tm.lines.flatMap((l) => l.words.map((w) => ({ t: w.t0, text: w.text })));
  const anc = P.anchors || {};
  const wordT = (li: number, needle: string) => { const w = L(tm, li).words.find((x) => x.text.includes(needle)); return w ? w.t0 : s(li); };

  const SC = {
    hook: [0, 0], play: [1, 2], count: [3, 3], twist: [4, 6], q: [7, 8], stim: [9, 9], act: [10, 10], reward: [11, 11], adapt: [12, 12],
    die: [13, 13], quote: [14, 14], learn: [15, 15], watt: [16, 16], mega: [17, 17], sum: [18, 18], end: [19, 19],
  } as const;
  type K = keyof typeof SC;
  const scene = (k: K) => inLine(SC[k][0], SC[k][1]);
  const local = (k: K) => f - at(SC[k][0]);
  const len = (k: K) => fr((SC[k][1] + 1 < n ? s(SC[k][1] + 1) : tm.duration) - s(SC[k][0]));
  const cuts = (Object.keys(SC) as K[]).map((k) => at(SC[k][0])).filter((x) => x > 0);
  const look = (P.style as Look) || "terminal";

  return (
    <FilmStyle look={look}>
      <AbsoluteFill style={{ background: T.bg, fontFamily: SANS }}>
        <Backdrop hue={scene("twist") ? "#3a1a2a" : scene("die") ? "#3a1414" : scene("watt") || scene("mega") ? "#14302a" : "#14283a"} />

        {/* 1. 상자 컴퓨터 → 창 안의 칩: "CPU 대신 살아 있는 뇌세포" */}
        {scene("hook") && (() => {
          const l = local("hook");
          const k = Math.min(149, l * (150 / Math.max(1, len("hook"))));
          const chip = pick(anc.box?.a_chip, k) || [540, 1000];
          const sc = 1.25;
          const cx = 540 + (chip[0] - 540) * sc, cy = 960 + (chip[1] - 960) * sc + 80;
          return (
            <>
              <AbsoluteFill style={{ background: `radial-gradient(circle at ${cx}px ${cy}px, rgba(255,110,140,${0.25 * clamp01(l / 40)}) 0px, transparent 420px)` }} />
              <Shot id="box" shots={P.shots} from={0} to={149} local={k} dur={0} style={{ transform: `translateY(80px) scale(${sc})`, transformOrigin: "540px 960px" }} />
              <MonoTag ax={cx} ay={cy} x={cx - 470} y={cy + 260} text="cpu → neurons" sub="살아 있는 인간 뇌세포" on={sp(f, at(0) + fr(1.3))} />
            </>
          );
        })()}

        {/* 2. 게임 중: 오리지널 옛날식 슈팅 화면 + 1993 */}
        {scene("play") && (() => {
          const l = local("play");
          const two = t >= s(2) - 0.05;
          const mx = Math.sin(l / 22) * 0.55;
          const fire = (l % 36) < 5 ? 1 - (l % 36) / 5 : 0;
          return (
            <>
              <GameCard on={sp(f, at(1))} f={f} mx={mx} fire={fire} hit={(l % 36) < 8 ? (l % 36) / 8 : 0} sway={Math.sin(l / 30) * 0.3} badge="LIVE · CELLS PLAYING" y={two ? 470 : 560} />
              {two && <CounterBox x={540} y={1300} text="1993 · DOOM" on={sp(f, at(2) + 4)} size={86} />}
              {two && <div style={{ position: "absolute", left: SAFE, width: W - 2 * SAFE, top: 1460, textAlign: "center", fontFamily: SANS, fontSize: 30, color: T.dim2, opacity: sp(f, at(2) + 14) }}>※ 실제 게임 화면이 아닌 재현 그림</div>}
            </>
          );
        })()}

        {/* 3. 20만 개: 뉴런 초접사 */}
        {scene("count") && (() => {
          const l = local("count");
          const k = Math.min(99, l * 0.9);
          const m = pick(anc.neurons?.a_main, k) || [540, 1100];
          const cnt = Math.round(200000 * eo((t - wordT(3, "20만") + 0.2) / 1.0));
          return (
            <>
              <Shot id="neurons" shots={P.shots} from={0} to={99} local={k} dur={0} />
              <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(11,14,20,0.82) 0%, transparent 26%, transparent 70%, rgba(11,14,20,0.85) 100%)" }} />
              <MonoTag ax={m[0]} ay={m[1]} x={m[0] + 90} y={m[1] - 330} text="neuron" sub="신경세포 1개" on={sp(f, at(3) + 8)} />
              {t >= wordT(3, "20만") - 0.3 && <CounterBox x={540} y={1500} text={`≈ ${cnt.toLocaleString("en-US")}`} icon={<IconCell s={84} />} on={sp(f, fr(wordT(3, "20만")) - 8)} size={96} />}
            </>
          );
        })()}

        {/* 4. 반전: 피·피부 세포 → 줄기세포 → 뉴런 */}
        {scene("twist") && (() => {
          const l = local("twist");
          const k = Math.min(239, l * (240 / Math.max(1, len("twist"))) * 1.0);
          const c = pick(anc.grow?.a_cell, k) || [540, 960];
          const stage = t < s(5) - 0.05 ? -1 : t < s(6) - 0.05 ? 1 : 2;
          const no = t < s(5) - 0.05;
          return (
            <>
              <Shot id="grow" shots={P.shots} from={0} to={239} local={k} dur={0} />
              {no && (
                <div style={{ position: "absolute", left: 0, right: 0, top: 1330, display: "flex", justifyContent: "center", opacity: sp(f, fr(wordT(4, "뇌에서")) - 4) }}>
                  <div style={{ padding: "18px 36px", borderRadius: 12, border: "5px solid #ff4a4a", fontFamily: MONO, fontWeight: 800, fontSize: 52, color: "#ff4a4a", transform: `rotate(-4deg) scale(${0.8 + 0.2 * sp(f, fr(wordT(4, "뇌에서")) - 4)})`,
                    background: "rgba(40,6,8,0.7)", boxShadow: "0 0 40px #ff4a4a55" }}>✕ 뇌에서 꺼낸 것 아님</div>
                </div>
              )}
              {!no && <StageRow k={stage === 1 ? 1 : 2} on={sp(f, at(5))} y={1500} />}
              {t >= s(5) - 0.05 && t < s(6) - 0.05 && <MonoTag ax={c[0]} ay={c[1]} x={c[0] - 520} y={c[1] - 420} text="stem.cell" sub="무엇이든 될 수 있는 세포" on={sp(f, at(5) + fr(1.0))} />}
              {t >= s(6) - 0.05 && <MonoTag ax={c[0]} ay={c[1]} x={c[0] + 60} y={c[1] - 450} text="neuron" sub="전기 신호를 주고받음" on={sp(f, at(6) + fr(1.0))} />}
            </>
          );
        })()}

        {/* 5. 눈 없는 세포가 화면을? → 전극 칩 */}
        {scene("q") && (() => {
          const l = local("q");
          const k = Math.min(239, l * (240 / Math.max(1, len("q"))));
          const g = pick(anc.chip?.a_grid, k) || [540, 1100];
          const isQ = t < s(8) - 0.05;
          const gOn = isQ ? sp(f, at(7) + 4) : 1 - sp(f, at(8));
          return (
            <>
              <Shot id="chip" shots={P.shots} from={0} to={239} local={k} dur={0} />
              <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(11,14,20,0.85) 0%, transparent 30%, transparent 75%, rgba(11,14,20,0.8) 100%)" }} />
              {gOn > 0.01 && (
                <div style={{ position: "absolute", left: 0, top: 0, width: W, height: H, transform: `translate(250px, -330px) scale(0.42)`, transformOrigin: "540px 960px", opacity: gOn }}>
                  <GameCard on={1} f={f} mx={-0.3} sway={0} rx={0} ry={0} y={560} />
                </div>
              )}
              {isQ && (
                <svg width={W} height={H} style={{ position: "absolute", inset: 0, opacity: sp(f, at(7) + 10) }}>
                  <path d={`M790,760 Q820,${(760 + g[1]) / 2} ${g[0] + 30},${g[1] - 60}`} fill="none" stroke={MINT} strokeWidth={5} strokeDasharray="14 12" strokeDashoffset={-f * 2} />
                  <text x={700} y={900} fontFamily={MONO} fontWeight={800} fontSize={160} fill={MINT} opacity={0.5 + 0.5 * Math.sin(f / 5)} style={{ filter: `drop-shadow(0 0 20px ${MINT})` }}>?</text>
                </svg>
              )}
              {!isQ && <MonoTag ax={g[0]} ay={g[1]} x={g[0] - 520} y={g[1] + 230} text="MEA" sub="전극이 촘촘히 깔린 칩" on={sp(f, at(8) + fr(0.8))} size={48} />}
            </>
          );
        })()}

        {/* 6. 왼쪽 적 → 왼쪽 전극 자극 */}
        {scene("stim") && (() => {
          const l = local("stim");
          const tE = wordT(9, "왼쪽") + 0.0;
          const mOn = sp(f, at(9) + 4);
          const zap = t >= wordT(9, "전기를") - 0.25 ? sp(f, fr(wordT(9, "전기를")) - 6) : t >= tE + 1.0 ? 0.35 : 0;
          return (
            <>
              <GameCard on={sp(f, at(9))} f={f} mx={-0.75} mOn={mOn} hiLeft={zap} y={300} w={760} rx={6} ry={-8} badge="INPUT" />
              <ElectrodeGrid on={sp(f, at(9) + 8)} f={f} act={(i) => (i < 4 ? zap * (1 - i * 0.12) : 0)} y={1000} />
              <svg width={W} height={H} style={{ position: "absolute", inset: 0, opacity: zap }}>
                <path d="M300,900 C260,980 260,1080 330,1180" fill="none" stroke={MINT} strokeWidth={6} strokeDasharray="16 12" strokeDashoffset={-l * 3} style={{ filter: `drop-shadow(0 0 10px ${MINT})` }} />
              </svg>
              <MonoTag ax={360} ay={1300} x={560} y={1640} text="stim.left" sub="왼쪽 전극에 전기 자극" on={zap > 0.5 ? sp(f, fr(wordT(9, "전기를")) + 6) : 0} />
            </>
          );
        })()}

        {/* 7. 발화 패턴 → 쏘기 / 이동 */}
        {scene("act") && (() => {
          const tMove = wordT(10, "다른");
          const mode = t < tMove - 0.1 ? 0 : 1;
          const tFire = wordT(10, "총을");
          const fireOn = t >= tFire - 0.1 && mode === 0;
          const lf = f - fr(tFire);
          const fire = fireOn && lf % 12 < 4 ? 1 - (lf % 12) / 4 : 0;
          const sway = mode === 1 ? Math.sin((t - tMove) * 2.2) * 0.8 : 0;
          return (
            <>
              <GameCard on={sp(f, at(10))} f={f} mx={mode === 0 ? -0.1 : -0.1 - sway * 0.5} fire={fire} hit={fireOn ? clamp01((lf % 12) / 6) : 0} aim={fireOn ? 1 : 0} sway={sway} y={300} w={760} rx={6} ry={-8} badge="OUTPUT" />
              <Raster on={sp(f, at(10) + 6)} f={f} t={t} mode={mode} y={1130} />
              {mode === 0 && <ActChip x={540} y={1000} text="FIRE" icon="✦" color={T.spark} on={t >= tFire - 0.2 ? sp(f, fr(tFire) - 4) : 0} />}
              {mode === 1 && <ActChip x={540} y={1000} text="MOVE" icon="⇄" color={MINT} on={sp(f, fr(tMove))} />}
            </>
          );
        })()}

        {/* 8. 잘하면 규칙 신호 / 못하면 무작위 잡음 */}
        {scene("reward") && (() => {
          const tBad = wordT(11, "못하면");
          const tracks = [
            { name: "GOOD\n규칙 신호", fn: (u: number) => (Math.sin(u * 2 * Math.PI * 3) > 0.6 ? 0.85 : -0.15) * 0.9, color: MINT, h: 230 },
            { name: "BAD\n무작위 잡음", fn: (u: number) => (rnd(Math.floor(u * 90)) * 2 - 1) * 0.9 * (0.6 + 0.4 * rnd(Math.floor(u * 37) + 5)), color: T.spark, h: 230, on: t >= tBad - 0.1 ? 1 : 0.25 },
          ];
          return (
            <TimelineRig t={t} f={f} tracks={tracks} words={words} on={sp(f, at(11))} top={560} label="FEEDBACK · 정답이면 예측 가능, 오답이면 예측 불가"
              region={{ a: t - 0.6, b: t + 0.6, text: t >= tBad - 0.1 ? "noise" : "reward", on: 1 }} />
          );
        })()}

        {/* 9. 잡음을 줄이는 쪽으로: 뉴런 신호가 제각각 → 박자가 맞아 감 */}
        {scene("adapt") && (() => {
          const l = local("adapt");
          const k = 145 + l * (105 / Math.max(1, len("adapt")));
          const m = pick(anc.neurons?.a_main, k) || [540, 1100];
          const noise = 1 - ease(l / Math.max(1, len("adapt")));
          return (
            <>
              <Shot id="neurons" shots={P.shots} from={100} to={260} local={k - 100} dur={0} />
              <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(11,14,20,0.82) 0%, transparent 26%, transparent 70%, rgba(11,14,20,0.85) 100%)" }} />
              <div style={{ position: "absolute", left: SAFE, width: W - 2 * SAFE, top: 1500, opacity: sp(f, at(12) + 6) }}>
                <div style={{ fontFamily: MONO, fontSize: 32, fontWeight: 700, color: T.dim2, marginBottom: 14 }}>NOISE {Math.round(noise * 100)}%</div>
                <div style={{ height: 26, borderRadius: 13, background: "#ffffff14", overflow: "hidden" }}>
                  <div style={{ width: `${noise * 100}%`, height: 26, borderRadius: 13, background: `linear-gradient(90deg, ${MINT}, ${T.spark})` }} />
                </div>
              </div>
              <MonoTag ax={m[0]} ay={m[1]} x={m[0] - 520} y={m[1] - 360} text="adapt" sub="반응이 점점 바뀜" on={sp(f, at(12) + 12)} />
            </>
          );
        })()}

        {/* 10. 자주 죽습니다 */}
        {scene("die") && (() => {
          const l = local("die");
          const tD = wordT(13, "자주");
          const dl = f - fr(tD);
          const dead = t >= tD - 0.1 ? (dl % 16 < 10 ? 1 : 0.3) : 0;
          return (
            <>
              <GameCard on={sp(f, at(13))} f={f} mx={0.1} dead={dead} sway={Math.sin(l / 5) * 0.2} y={520} badge="RETRY" />
              {t >= tD - 0.1 && (
                <div style={{ position: "absolute", left: 0, right: 0, top: 1300, display: "flex", justifyContent: "center", gap: 20, opacity: sp(f, fr(tD)) }}>
                  {Array.from({ length: 1 + Math.min(5, Math.floor(dl / 6)) }).map((_, k) => (
                    <div key={k} style={{ fontFamily: MONO, fontWeight: 800, fontSize: 64, color: "#ff4a4a", transform: `scale(${sp(f, fr(tD) + k * 6)})`, textShadow: "0 0 20px #ff4a4a" }}>✕</div>
                  ))}
                </div>
              )}
            </>
          );
        })()}

        {/* 11. 인용 */}
        {scene("quote") && <QuoteCard on={sp(f, at(14))} f={f} />}

        {/* 12. 그래도 적을 찾고 쏘는 법을 배움 */}
        {scene("learn") && (() => {
          const l = local("learn");
          const lockT = wordT(15, "쏘는");
          const aim = ease((t - s(15)) / Math.max(0.3, lockT - s(15)));
          const lf = f - fr(lockT);
          const fire = lf >= 0 && lf % 14 < 4 ? 1 - (lf % 14) / 4 : 0;
          return (
            <>
              <GameCard on={sp(f, at(15))} f={f} mx={0.55 + Math.sin(l / 18) * 0.12} aim={aim} fire={fire} hit={lf >= 0 ? clamp01((lf % 14) / 7) : 0} y={520} badge="LEARNING" />
              <CounterBox x={540} y={1400} text="find → aim → shoot" on={sp(f, at(15) + 10)} size={60} color={MINT} />
            </>
          );
        })()}

        {/* 13. 사람 뇌 20W */}
        {scene("watt") && (() => {
          const l = local("watt");
          const tW = wordT(16, "사람");
          const k = 100 + Math.min(45, l * 0.5);
          return (
            <>
              <Shot id="neurons" shots={P.shots} from={100} to={150} local={k - 100} dur={0} style={{ opacity: 0.55, filter: "saturate(0.8)" }} />
              <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 55%, transparent 20%, rgba(11,14,20,0.85) 75%)" }} />
              {t >= tW - 0.2 && <CounterBox x={540} y={880} text="20 W" icon={<IconBolt s={96} />} on={sp(f, fr(tW))} size={150} color={MINT} />}
              {t >= tW - 0.2 && <div style={{ position: "absolute", left: SAFE, width: W - 2 * SAFE, top: 1130, textAlign: "center", fontFamily: SANS, fontWeight: 700, fontSize: 44, color: "#fff", opacity: sp(f, fr(tW) + 10) }}>사람 뇌 전체가 쓰는 전기</div>}
            </>
          );
        })()}

        {/* 14. 칩으로 하면 최소 백만 배 (추정) */}
        {scene("mega") && (() => {
          const tB = wordT(17, "백만");
          return <PowerBars on={sp(f, at(17))} big={t >= tB - 0.2 ? clamp01((t - tB + 0.2) / 1.2) : 0} />;
        })()}

        {/* 15. 정리: 박자가 맞은 뉴런 */}
        {scene("sum") && (() => {
          const l = local("sum");
          const k = 250 + Math.min(79, l * 0.55);
          const m = pick(anc.neurons?.a_main, k) || [540, 1100];
          return (
            <>
              <Shot id="neurons" shots={P.shots} from={250} to={329} local={k - 250} dur={0} />
              <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(11,14,20,0.82) 0%, transparent 26%, transparent 70%, rgba(11,14,20,0.85) 100%)" }} />
              <MonoTag ax={m[0]} ay={m[1]} x={m[0] - 500} y={m[1] + 260} text="learning = true" sub="전기 신호로 배움" on={sp(f, fr(wordT(18, "배울")) - 4)} />
            </>
          );
        })()}

        {/* 16. 끝: 상자에서 물러나며 질문 */}
        {scene("end") && (() => {
          const l = local("end");
          const k = 150 + Math.min(149, l * (150 / Math.max(1, len("end") - 20)));
          const led = pick(anc.box?.a_led, k) || [700, 900];
          return (
            <>
              <Shot id="box" shots={P.shots} from={150} to={299} local={k - 150} dur={0} style={{ transform: "translateY(60px) scale(1.15)", transformOrigin: "540px 960px" }} />
              <div style={{ position: "absolute", left: 0, right: 0, top: 1420, textAlign: "center", fontFamily: MONO, fontWeight: 800, fontSize: 200, color: MINT,
                opacity: sp(f, at(19) + fr(1.0)) * (0.7 + 0.3 * Math.sin(f / 6)), textShadow: `0 0 50px ${MINT}` }}>?</div>
            </>
          );
        })()}

        {cuts.map((c) => <LightSweep key={c} at={c - 4} dur={12} />)}
        <Captions tm={tm} />
        <Grain o={0.06} />
        {P.audio ? <Audio src={staticFile(P.audio)} /> : null}
      </AbsoluteFill>
    </FilmStyle>
  );
};

// ---------------------------------------------------------------- 썸네일: 뉴런 초접사 + 게임 화면 + 큰 글씨
export const ThumbNeuron: React.FC<FilmProps> = (P) => {
  const en = P.lang === "en";
  const n = P.shots.neurons?.n || 0;
  const k = Math.min(Math.max(0, n - 1), 300);
  const m = pick(P.anchors?.neurons?.a_main, k) || [540, 1100];
  const stroke = (c: string, w: number) => ({ WebkitTextStroke: `${w}px ${c}`, paintOrder: "stroke fill" as any });
  return (
    <AbsoluteFill style={{ background: T.bg, fontFamily: SANS }}>
      <Shot id="neurons" shots={P.shots} from={k} to={k} local={0} dur={0} style={{ transform: "scale(1.15)", transformOrigin: `${m[0]}px ${m[1]}px` }} />
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(11,14,20,0.7) 0%, transparent 35%, transparent 60%, rgba(11,14,20,0.6) 100%)" }} />
      <div style={{ position: "absolute", left: 0, top: 0, width: W, height: H, transform: "translate(170px, 470px) scale(0.5) rotate(4deg)", transformOrigin: "540px 960px" }}>
        <GameCard on={1} f={10} mx={-0.2} fire={0.8} rx={0} ry={0} y={560} badge="LIVE" />
      </div>
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        <circle cx={m[0]} cy={m[1]} r={130} fill="none" stroke="#ff3b3b" strokeWidth={12} style={{ filter: "drop-shadow(0 0 18px #ff3b3b)" }} />
      </svg>
      <div style={{ position: "absolute", left: SAFE - 20, width: W - 2 * SAFE + 40, top: 150, textAlign: "center", lineHeight: 1.08 }}>
        <div style={{ fontSize: en ? 92 : 104, fontWeight: 900, color: "#fff", letterSpacing: en ? -1 : -3, ...stroke("#000", 14), textShadow: "0 10px 30px rgba(0,0,0,0.7)" }}>{en ? "INSIDE THIS COMPUTER:" : "컴퓨터 속에"}</div>
        <div style={{ fontSize: en ? 124 : 140, fontWeight: 900, color: MINT, letterSpacing: en ? -2 : -4, ...stroke("#000", 16), textShadow: "0 10px 30px rgba(0,0,0,0.7)" }}>{en ? "REAL BRAIN CELLS?!" : "진짜 뇌세포?!"}</div>
      </div>
      <div style={{ position: "absolute", left: 0, right: 0, top: 1560, display: "flex", justifyContent: "center" }}>
        <div style={{ padding: "18px 40px", borderRadius: 18, background: "#ff3b3b", fontSize: 58, fontWeight: 900, color: "#fff", transform: "rotate(-2deg)", boxShadow: "0 18px 40px rgba(0,0,0,0.55)" }}>{en ? "...and they play games" : "게임까지 하고 있다"}</div>
      </div>
    </AbsoluteFill>
  );
};
