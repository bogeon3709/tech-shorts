// 2026-12-11 손떨림 방지(OIS) 편: 이 편만의 구성.
import React from "react";
import { AbsoluteFill, Audio, staticFile, useCurrentFrame } from "remotion";
import {
  Backdrop, Captions, CounterBox, FilmProps, FlowLines, FPS, Grain, H, IconAngle, IconTimer, L, LightSweep, MONO, MonoTag,
  Progress, SANS, SAFE, Shot, StepPill, Stopwatch, T, Tilt, TimelineRig, W, clamp01, eo, ease, fr, lerp, sp, textW,
} from "./kit";

// ---------------------------------------------------------------- 공용: 3D 표시 점 → 화면 좌표 (분해도는 화면에 맞춰 줄임)
const EX = { s: 0.86, cx: 540, cy: 960, dy: 150 };
const exXY = (p?: number[]) => (p ? [EX.cx + (p[0] - EX.cx) * EX.s, EX.cy + (p[1] - EX.cy) * EX.s + EX.dy] : [W / 2, H / 2]);
const pick = (tr: number[][] | undefined, k: number) => (tr && tr.length ? tr[Math.max(0, Math.min(tr.length - 1, Math.round(k)))] : undefined);

// 3D 장면과 같은 손떨림 곡선 (shot_shift.py 의 shake 와 같음)
const shake = (f: number) => {
  if (f < 30) return 0;
  const u = (f - 30) / 30, env = Math.min(1, (f - 30) / 20);
  return 1.3 * env * (0.75 * Math.sin(u * 2.4) + 0.25 * Math.sin(u * 5.3 + 0.7));
};
const tremor = (u: number) => 0.55 * Math.sin(u * 2 * Math.PI * 9) + 0.3 * Math.sin(u * 2 * Math.PI * 14.5 + 1.1) + 0.15 * Math.sin(u * 2 * Math.PI * 4.2 + 2.3);
const tremor2 = (u: number) => 0.5 * Math.sin(u * 2 * Math.PI * 11 + 0.6) + 0.3 * Math.sin(u * 2 * Math.PI * 6.3 + 2) + 0.2 * Math.sin(u * 2 * Math.PI * 17 + 0.2);

// ---------------------------------------------------------------- 밤 거리 사진 (카메라 화면 속): blur = 흔들린 정도, bright = 노출
const rnd = (k: number) => { const x = Math.sin(k * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const Buildings: React.FC<{ w: number; base: number; n: number; seed: number; hMin: number; hMax: number; col: string; win: number; dim: number }> =
  ({ w, base, n, seed, hMin, hMax, col, win, dim }) => {
    const out: React.ReactNode[] = [];
    let x = -30;
    for (let k = 0; k < n && x < w + 40; k++) {
      const bw = 90 + rnd(seed + k) * 110, bh = hMin + rnd(seed + k + 50) * (hMax - hMin);
      const top = base - bh;
      out.push(<rect key={"b" + k} x={x} y={top} width={bw} height={bh} fill={col} />);
      if (rnd(seed + k + 7) > 0.5) out.push(<rect key={"r" + k} x={x + bw * 0.35} y={top - 26} width={bw * 0.3} height={26} fill={col} />);
      const cols = Math.floor((bw - 16) / 24), rows = Math.floor((bh - 30) / 34);
      for (let r = 0; r < rows; r++)
        for (let c = 0; c < cols; c++) {
          const q = rnd(seed * 31 + k * 977 + r * 13 + c);
          if (q > win) continue;
          const warm = rnd(seed + k * 3 + r * 5 + c * 7) > 0.25;
          out.push(<rect key={`w${k}-${r}-${c}`} x={x + 10 + c * 24} y={top + 18 + r * 34} width={13} height={19} rx={1.5}
            fill={warm ? "#ffcf7a" : "#bfe0ff"} opacity={dim * (0.55 + 0.45 * rnd(q * 999))} />);
        }
      x += bw + 6 + rnd(seed + k + 99) * 20;
    }
    return <>{out}</>;
  };
const NightScene: React.FC<{ w: number; h: number; blur: number; bright: number; f: number }> = ({ w, h, blur, bright, f }) => {
  const road = h - 190;
  const lamps = [0.1, 0.42, 0.74].map((q, k) => (
    <g key={k}>
      <rect x={q * w - 4} y={road - 250} width={8} height={250} fill="#1c212c" />
      <rect x={q * w - 4} y={road - 256} width={40} height={7} rx={3} fill="#1c212c" />
      <circle cx={q * w + 32} cy={road - 244} r={70} fill="url(#lampg)" />
      <ellipse cx={q * w + 32} cy={road + 70} rx={60} ry={16} fill="url(#lampg)" opacity={0.5} />
      <circle cx={q * w + 32} cy={road - 246} r={9} fill="#fff6df" />
    </g>
  ));
  const cars = [0, 1].map((k) => {
    const x = ((f * (3 + k * 2) + k * 260) % (w + 260)) - 130;
    const y = road + 70 + k * 40;
    return (
      <g key={k}>
        <ellipse cx={x + 20} cy={y + 30} rx={70} ry={8} fill="#ff4a3a" opacity={0.25} />
        <circle cx={x} cy={y} r={7} fill="#ff4a3a" /><circle cx={x + 40} cy={y} r={7} fill="#ff4a3a" />
      </g>
    );
  });
  const N = blur > 0.02 ? 7 : 1;
  const copies = Array.from({ length: N }).map((_, k) => {
    const q = N === 1 ? 0 : k / (N - 1) - 0.5;
    return <use key={k} href="#nsc" x={blur * 46 * q + blur * 10 * Math.sin(q * 9)} y={blur * 30 * q * q * 2 - blur * 8} opacity={N === 1 ? 1 : 0.32} />;
  });
  return (
    <svg width={w} height={h} style={{ display: "block", filter: `brightness(${0.5 + 0.8 * bright}) saturate(${0.9 + 0.3 * bright})` }}>
      <defs>
        <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#04060f" /><stop offset="0.6" stopColor="#141d3a" /><stop offset="1" stopColor="#2d2440" /></linearGradient>
        <radialGradient id="lampg"><stop offset="0" stopColor="#ffe2a0" stopOpacity={0.85} /><stop offset="0.4" stopColor="#ffcf7a" stopOpacity={0.25} /><stop offset="1" stopColor="#ffcf7a" stopOpacity={0} /></radialGradient>
        <radialGradient id="moon"><stop offset="0" stopColor="#fffbe8" /><stop offset="0.25" stopColor="#fffbe8" stopOpacity={0.9} /><stop offset="0.3" stopColor="#fffbe8" stopOpacity={0.25} /><stop offset="1" stopColor="#fffbe8" stopOpacity={0} /></radialGradient>
        <filter id="mb"><feGaussianBlur stdDeviation={`${blur * 7} ${blur * 3}`} /></filter>
        <filter id="glow"><feGaussianBlur stdDeviation="3" result="b" /><feMerge><feMergeNode in="b" /><feMergeNode in="SourceGraphic" /></feMerge></filter>
        <linearGradient id="roadg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#10131c" /><stop offset="1" stopColor="#05060a" /></linearGradient>
        <g id="nsc">
          <circle cx={w * 0.8} cy={h * 0.13} r={70} fill="url(#moon)" />
          {Array.from({ length: 30 }).map((_, k) => <circle key={k} cx={rnd(k) * w} cy={rnd(k + 40) * h * 0.3} r={1.2 + rnd(k + 80)} fill="#fff" opacity={0.5} />)}
          <Buildings w={w} base={road} n={9} seed={3} hMin={260} hMax={420} col="#111a33" win={0.16} dim={0.45} />
          <g filter="url(#glow)"><Buildings w={w} base={road} n={7} seed={8} hMin={140} hMax={330} col="#090d19" win={0.4} dim={1} /></g>
          <rect x={0} y={road} width={w} height={h - road} fill="url(#roadg)" />
          <rect x={0} y={road + 54} width={w} height={2} fill="#ffffff18" />
          {lamps}
          {cars}
        </g>
      </defs>
      <rect width={w} height={h} fill="url(#sky)" />
      <g filter={blur > 0.02 ? "url(#mb)" : undefined}>{copies}</g>
    </svg>
  );
};

// 폰 카메라 화면 카드 (일반적인 카메라 앱 모양, 특정 제품 아님)
const CameraCard: React.FC<{ blur: number; bright: number; on: number; f: number; tag?: string; tagColor?: string; shutter?: string; y?: number }> =
  ({ blur, bright, on, f, tag, tagColor = T.spark, shutter, y = 440 }) => {
    const w = 760, h = 1200, vw = 720, vh = 940;
    return (
      <Tilt rx={8} ry={-14} on={on}>
        <div style={{ position: "absolute", left: (W - w) / 2, top: y, width: w, height: h, borderRadius: 64, background: "linear-gradient(160deg, #3a3f4a, #15171d 40%, #0b0c10)",
          boxShadow: "0 60px 120px rgba(0,0,0,0.7), inset 0 0 0 2px #ffffff22" }}>
          <div style={{ position: "absolute", left: 20, top: 20, right: 20, bottom: 20, borderRadius: 48, background: "#000", overflow: "hidden" }}>
            <div style={{ position: "absolute", left: 0, top: 80, width: vw, height: vh, overflow: "hidden" }}>
              <NightScene w={vw} h={vh} blur={blur} bright={bright} f={f} />
              {/* 초점 네모 */}
              {[[0, 0], [1, 0], [0, 1], [1, 1]].map(([i, j], k) => (
                <div key={k} style={{ position: "absolute", left: vw / 2 - 80 + i * 136, top: vh / 2 - 80 + j * 136, width: 24, height: 24,
                  borderLeft: i ? "none" : "4px solid #ffd54a", borderRight: i ? "4px solid #ffd54a" : "none", borderTop: j ? "none" : "4px solid #ffd54a", borderBottom: j ? "4px solid #ffd54a" : "none" }} />
              ))}
            </div>
            <div style={{ position: "absolute", left: 0, right: 0, top: 22, textAlign: "center", fontFamily: MONO, fontSize: 26, color: "#fff" }}>{shutter || ""}</div>
            <div style={{ position: "absolute", left: 0, right: 0, bottom: 34, display: "flex", justifyContent: "center", alignItems: "center", gap: 70 }}>
              <div style={{ width: 66, height: 66, borderRadius: 14, background: "#2a2d35" }} />
              <div style={{ width: 104, height: 104, borderRadius: 52, border: "6px solid #fff", display: "flex", alignItems: "center", justifyContent: "center" }}>
                <div style={{ width: 82, height: 82, borderRadius: 41, background: "#fff" }} />
              </div>
              <div style={{ width: 66, height: 66, borderRadius: 33, background: "#2a2d35" }} />
            </div>
          </div>
          {tag && (
            <div style={{ position: "absolute", right: -26, top: 140, padding: "10px 24px", borderRadius: 14, background: tagColor, fontFamily: MONO, fontWeight: 700, fontSize: 40, color: "#fff",
              transform: `rotate(6deg) scale(${0.8 + 0.2 * on})`, boxShadow: "0 14px 30px rgba(0,0,0,0.5)" }}>{tag}</div>
          )}
          {/* 유리 반사 */}
          <div style={{ position: "absolute", inset: 0, borderRadius: 64, background: "linear-gradient(115deg, rgba(255,255,255,0.10) 0%, transparent 32%, transparent 70%, rgba(255,255,255,0.05) 100%)", pointerEvents: "none" }} />
        </div>
      </Tilt>
    );
  };

// 화살표 칩 (손 ← / 렌즈 →)
const ArrowChip: React.FC<{ x: number; y: number; dir: number; text: string; color: string; on: number }> = ({ x, y, dir, text, color, on }) => {
  if (on < 0.01) return null;
  const tw = textW(text, 40, 800) + 130;
  const left = Math.max(SAFE, Math.min(W - SAFE - tw, x - tw / 2));
  return (
    <div style={{ position: "absolute", left, top: y, width: tw, height: 84, borderRadius: 42, background: "rgba(14,16,22,0.86)", border: `2.5px solid ${color}`,
      display: "flex", alignItems: "center", justifyContent: "center", gap: 14, opacity: on, transform: `scale(${0.85 + 0.15 * on})`, boxShadow: `0 0 30px ${color}55` }}>
      <svg width={70} height={40} viewBox="0 0 70 40" style={{ transform: `scaleX(${dir})` }}>
        <path d="M6 20 H60 M44 6 L62 20 L44 34" fill="none" stroke={color} strokeWidth={6} strokeLinecap="round" strokeLinejoin="round" />
      </svg>
      <span style={{ fontFamily: SANS, fontWeight: 800, fontSize: 40, color: "#fff" }}>{text}</span>
    </div>
  );
};

// 전류 ↔ 이동 막대 (VCM: 전류만큼 움직임)
const CurrentMeter: React.FC<{ v: number; on: number; y: number }> = ({ v, on, y }) => {
  const w = W - 2 * SAFE, cx = w / 2;
  const bar = (label: string, val: number, color: string, k: number) => (
    <div key={label} style={{ position: "absolute", left: 0, top: k * 110, width: w, height: 90 }}>
      <div style={{ position: "absolute", left: 0, top: 22, fontFamily: MONO, fontSize: 32, fontWeight: 700, color }}>{label}</div>
      <div style={{ position: "absolute", left: 230, right: 0, top: 30, height: 30, borderRadius: 15, background: "#ffffff14", boxShadow: "inset 0 2px 6px rgba(0,0,0,0.6)" }}>
        <div style={{ position: "absolute", left: (w - 230) / 2 - 1, top: -8, width: 2, height: 46, background: "#ffffff55" }} />
        <div style={{ position: "absolute", top: 4, height: 22, borderRadius: 11, background: `linear-gradient(180deg, ${color}, ${color}99)`, boxShadow: `0 0 16px ${color}`,
          left: val >= 0 ? (w - 230) / 2 : (w - 230) / 2 + val * (w - 230) / 2, width: Math.abs(val) * (w - 230) / 2 }} />
      </div>
    </div>
  );
  return (
    <div style={{ position: "absolute", left: SAFE, top: y, width: w, height: 220, opacity: on, transform: `perspective(1400px) rotateX(18deg) translateY(${(1 - on) * 30}px)` }}>
      <div style={{ position: "absolute", inset: "-26px -30px", borderRadius: 24, background: "rgba(14,16,22,0.82)", border: "1.5px solid #ffffff1a", boxShadow: "0 30px 70px rgba(0,0,0,0.6)" }} />
      {bar("CURRENT", v, T.cool, 0)}
      {bar("LENS", v, T.gold2, 1)}
    </div>
  );
};

// 자 (mm 눈금): zoom 0 = 0~10mm 전체, 1 = 5mm 근처 1mm 를 크게 (0.1mm 눈금)
const Ruler: React.FC<{ zoom: number; on: number; hair: number; f: number; mark: number }> = ({ zoom, on, hair, f, mark }) => {
  const w = 1300, h = 520;
  const ppm = lerp(118, 1500, zoom); // 1mm 당 px
  const c = lerp(5.0, 5.05, zoom);
  const X = (mm: number) => w / 2 + (mm - c) * ppm;
  const ticks: React.ReactNode[] = [];
  for (let k = 0; k <= 100; k++) {
    const mm = k / 10, x = X(mm);
    if (x < -10 || x > w + 10) continue;
    const major = k % 10 === 0, half = k % 5 === 0;
    const len = major ? 150 : half ? 100 : 62;
    const op = major ? 1 : clamp01(zoom * 2.2 + (half ? 0.4 : 0));
    ticks.push(<line key={k} x1={x} y1={70} x2={x} y2={70 + len} stroke="#1a1d24" strokeWidth={major ? 6 : 3.5} opacity={op} />);
    if (major) ticks.push(<text key={"t" + k} x={x} y={290} textAnchor="middle" fontFamily={MONO} fontWeight={700} fontSize={56} fill="#1a1d24">{mm.toFixed(0)}</text>);
  }
  const a = X(5.0), b = X(5.1);
  return (
    <Tilt rx={34} ry={-6} rz={-3} on={on}>
      <div style={{ position: "absolute", left: (W - w) / 2, top: 760, width: w, height: h }}>
        <div style={{ position: "absolute", inset: 0, borderRadius: 18, background: "linear-gradient(180deg, #f1f2f5 0%, #c9ccd3 48%, #e9ebef 52%, #a9adb6 100%)",
          boxShadow: "0 70px 90px rgba(0,0,0,0.65), inset 0 2px 0 #fff, inset 0 -6px 0 #8a8e97", overflow: "hidden" }}>
          <svg width={w} height={h}>{ticks}
            <text x={40} y={h - 40} fontFamily={MONO} fontSize={34} fill="#555b66">mm</text>
          </svg>
          <div style={{ position: "absolute", inset: 0, background: `linear-gradient(100deg, transparent ${20 + (f % 200) / 2}%, rgba(255,255,255,0.45) ${26 + (f % 200) / 2}%, transparent ${32 + (f % 200) / 2}%)` }} />
        </div>
        {/* 0.1mm 구간 표시 */}
        {mark > 0.01 && (
          <div style={{ position: "absolute", left: a, width: b - a, top: -40, height: h + 80, border: `4px solid ${T.spark}`, borderRadius: 10, background: "rgba(255,107,74,0.14)", opacity: mark }} />
        )}
        {/* 머리카락: 살짝 휜 원통 (가운데 빛줄) */}
        {hair > 0.01 && (() => {
          const hw = b - a, x0 = a + hw / 2;
          const d = `M${x0 - 40},${-260} C${x0 + 30},${h * 0.2} ${x0 - 30},${h * 0.8} ${x0 + 50},${h + 260}`;
          return (
            <svg width={w} height={h + 600} style={{ position: "absolute", left: 0, top: -300, overflow: "visible", opacity: hair, transform: `translateY(${(1 - hair) * -160}px)` }}>
              <g transform="translate(0,300)">
                <path d={d} fill="none" stroke="rgba(0,0,0,0.45)" strokeWidth={hw} strokeLinecap="round" transform="translate(22,34)" style={{ filter: "blur(8px)" }} />
                <path d={d} fill="none" stroke="#1a110b" strokeWidth={hw} strokeLinecap="round" />
                <path d={d} fill="none" stroke="#4a3424" strokeWidth={hw * 0.62} strokeLinecap="round" />
                <path d={d} fill="none" stroke="#a5825f" strokeWidth={hw * 0.16} strokeLinecap="round" transform={`translate(${-hw * 0.12},0)`} opacity={0.85} />
              </g>
            </svg>
          );
        })()}
      </div>
    </Tilt>
  );
};

// 3축 회전 표시 (자이로가 재는 것)
const Axes3: React.FC<{ x: number; y: number; on: number; f: number }> = ({ x, y, on, f }) => {
  if (on < 0.01) return null;
  const rings = [
    { rx: 300, ry: 90, rot: 0, c: T.gold2, l: "ROLL" },
    { rx: 300, ry: 90, rot: 62, c: T.cool, l: "PITCH" },
    { rx: 300, ry: 90, rot: -62, c: T.spark, l: "YAW" },
  ];
  return (
    <svg width={W} height={H} style={{ position: "absolute", inset: 0, opacity: on }}>
      <defs><marker id="axh" markerWidth="12" markerHeight="12" refX="6" refY="6" orient="auto"><path d="M0,0 L12,6 L0,12 z" fill="#fff" /></marker></defs>
      {rings.map((r, k) => {
        const off = (f * 6 + k * 120) % 360;
        const len = 2 * Math.PI * Math.sqrt((r.rx * r.rx + r.ry * r.ry) / 2);
        return (
          <g key={k} transform={`translate(${x},${y}) rotate(${r.rot})`} style={{ filter: `drop-shadow(0 0 8px ${r.c})` }}>
            <ellipse rx={r.rx * (0.8 + 0.2 * on)} ry={r.ry} fill="none" stroke={r.c} strokeWidth={3} opacity={0.35} />
            <ellipse rx={r.rx * (0.8 + 0.2 * on)} ry={r.ry} fill="none" stroke={r.c} strokeWidth={5} strokeDasharray={`${len * 0.22} ${len}`} strokeDashoffset={-off / 360 * len} strokeLinecap="round" />
          </g>
        );
      })}
    </svg>
  );
};

export const E20261211ois: React.FC<FilmProps> = (P) => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const tm = P.timing;
  const n = tm.lines.length;
  const s = (i: number) => L(tm, i).start;
  const at = (i: number) => fr(s(i));
  const inLine = (a: number, b: number) => t >= s(a) - 0.05 && (b + 1 >= n ? true : t < s(b + 1) - 0.05);
  const words = tm.lines.flatMap((l) => l.words.map((w) => ({ t: w.t0, text: w.text })));
  const anc = P.anchors || {};
  const shotN = (id: string) => P.shots[id]?.n || 0;
  const thumbs = shotN("phone") ? [0, 40, 80, 120, 160, 200, 240, 280, 320].map((k) => staticFile(`film/3d/phone/${String(Math.min(shotN("phone") - 1, k)).padStart(4, "0")}.png`)) : [];

  const SC = {
    hero: [0, 1], tremor: [2, 3], blur: [4, 4], ois: [5, 6], gyro: [7, 7], hall: [8, 8], coil: [9, 9], shift: [10, 12],
    dist: [13, 15], rate: [16, 16], shutter: [17, 18], sensor: [19, 19], end: [20, 20],
  } as const;
  type K = keyof typeof SC;
  const scene = (k: K) => inLine(SC[k][0], SC[k][1]);
  const local = (k: K) => f - at(SC[k][0]);
  const cuts = (Object.keys(SC) as K[]).map((k) => at(SC[k][0])).filter((x) => x > 0);

  // 분해도 프레임: 5~6줄 → 0부터, 8~9줄 → 이어서, 19줄 → 끝부분
  const exA = fr(s(7) - s(5)); // 5~6줄 길이
  const exFrame = scene("ois") ? local("ois") : scene("hall") || scene("coil") ? exA + (f - at(8)) : scene("sensor") ? Math.min(exA + fr(s(10) - s(8)), 340) + (f - at(19)) : 0;
  const EA = (nm: string) => exXY(pick(anc.explode?.["a_" + nm], exFrame));
  const exStyle = { transform: `translateY(${EX.dy}px) scale(${EX.s})`, transformOrigin: `${EX.cx}px ${EX.cy}px` };
  const step = scene("gyro") ? 0 : scene("hall") ? 1 : scene("coil") ? 2 : -1;
  const stepFill = step >= 0 ? clamp01((t - s(7 + step)) / Math.max(0.5, s(8 + step) - s(7 + step))) : 0;

  return (
    <AbsoluteFill style={{ background: T.bg, fontFamily: SANS }}>
      <Backdrop hue={scene("shutter") || scene("blur") ? "#1e2448" : scene("dist") ? "#2a2416" : "#1b2a4a"} />

      {/* 1. 폰 뒷면 → 카메라로 다가감, 빛이 렌즈로 모임 */}
      {scene("hero") && (() => {
        const l = local("hero");
        const cam = pick(anc.phone?.a_cam, l) || [540, 900];
        return (
          <>
            <Shot id="phone" shots={P.shots} from={0} to={179} local={l} dur={0} />
            <FlowLines to={cam} on={clamp01((t - s(1)) / 0.5) * 0.9} n={8} spread={460} />
            {t >= s(1) && <MonoTag ax={cam[0]} ay={cam[1]} x={cam[0] + 120} y={cam[1] + 220} text="lens.shift" sub="찍는 순간에도 움직임" on={sp(f, at(1) + 10)} />}
          </>
        );
      })()}

      {/* 2. 손 떨림 신호 (타임라인) */}
      {scene("tremor") && (() => {
        const l = local("tremor");
        const k3 = t >= s(3) - 0.05;
        const tracks = [
          { name: "GYRO X\n좌우 떨림", fn: (u: number) => tremor(u) * 0.9, color: T.gold, h: 240 },
          { name: "GYRO Y\n위아래", fn: (u: number) => tremor2(u) * 0.8, color: T.cool, h: 210, on: clamp01(l / 20) },
        ];
        return (
          <>
            <TimelineRig t={t} f={f} tracks={tracks} words={words} thumbs={thumbs} on={sp(f, at(2))} top={500} label="HAND.TREMOR · 0~20Hz"
              region={{ a: t - 0.5, b: t + 0.5, text: "1 s", on: k3 ? sp(f, at(3)) : 0 }} />
            {k3 && <CounterBox x={300} y={1560} text="20Hz" icon={<IconTimer s={70} />} on={sp(f, at(3) + 4)} size={80} />}
            {k3 && <CounterBox x={780} y={1560} text="0.5°" icon={<IconAngle s={70} />} on={sp(f, at(3) + fr(1.6))} size={80} />}
          </>
        );
      })()}

      {/* 3. 흔들린 사진 */}
      {scene("blur") && (() => {
        const l = local("blur");
        return (
          <>
            <CameraCard blur={ease(l / 18)} bright={0.45} on={sp(f, at(4))} f={f} tag="BLUR" shutter="● 야간" />
          </>
        );
      })()}

      {/* 4. OIS: 모듈 조립 → 분해 */}
      {scene("ois") && (() => {
        const l = local("ois");
        return (
          <>
            <Shot id="explode" shots={P.shots} from={0} local={exFrame} dur={0} style={exStyle} />
            <div style={{ position: "absolute", left: SAFE, width: W - 2 * SAFE, top: 1520, textAlign: "center", opacity: sp(f, at(5) + 6), transform: `translateY(${(1 - sp(f, at(5) + 6)) * 30}px)` }}>
              <div style={{ fontFamily: MONO, fontWeight: 700, fontSize: 120, color: "#fff", letterSpacing: 8, textShadow: "0 10px 40px rgba(0,0,0,0.7)" }}>OIS</div>
              <div style={{ fontFamily: MONO, fontSize: 32, color: T.gold2, marginTop: 4 }}>Optical Image Stabilization</div>
            </div>
            {t >= s(6) - 0.05 && <Progress k={0} n={3} fill={0} on={sp(f, at(6))} />}
            {l < 4 && <LightSweep at={at(5)} dur={20} />}
          </>
        );
      })()}

      {/* 5. ① 자이로 센서 (칩 초접사) */}
      {scene("gyro") && (() => {
        const l = local("gyro");
        const g = pick(anc.gyro?.a_gyro, l * 1.2) || [540, 960];
        return (
          <>
            <Shot id="gyro" shots={P.shots} from={0} to={149} local={l * 1.2} dur={0} />
            <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(11,14,20,0.8) 0%, transparent 25%, transparent 66%, rgba(11,14,20,0.85) 100%)" }} />
            <Axes3 x={g[0]} y={g[1]} on={sp(f, at(7) + 12)} f={f} />
            <MonoTag ax={g[0]} ay={g[1]} x={g[0] - 330} y={g[1] - 330} text="gyro.sensor" sub="회전 속도를 잼" on={sp(f, at(7) + 20)} />
          </>
        );
      })()}

      {/* 6. ② 홀 센서 · ③ 코일과 자석 (분해도) */}
      {(scene("hall") || scene("coil")) && (() => {
        const isCoil = scene("coil");
        const [hx, hy] = EA("hall");
        const [cx, cy] = EA("coil");
        const [mx, my] = EA("magnet");
        const fx = isCoil ? (cx + mx) / 2 : hx, fy = isCoil ? (cy + my) / 2 : hy;
        const dim = sp(f, (isCoil ? at(9) : at(8)) - 2);
        return (
          <>
            <Shot id="explode" shots={P.shots} from={0} local={exFrame} dur={0} style={exStyle} />
            <AbsoluteFill style={{ background: `radial-gradient(circle at ${fx}px ${fy}px, transparent 150px, rgba(11,14,20,${0.66 * dim}) 330px)` }} />
            {!isCoil && <MonoTag ax={hx} ay={hy} x={hx - 520} y={hy + 120} text="hall.sensor" sub="자석 위치 = 렌즈 위치" on={sp(f, at(8) + 8)} />}
            {isCoil && <MonoTag ax={cx} ay={cy} x={cx - 520} y={cy + 150} text="coil" sub="전류가 흐르는 구리선" on={sp(f, at(9) + 6)} color={"#ffb48a"} />}
            {isCoil && <MonoTag ax={mx} ay={my} x={mx + 40} y={my - 190} text="magnet" sub="렌즈 받침에 붙은 자석" on={sp(f, at(9) + 18)} color={T.cool} />}
          </>
        );
      })()}
      {step >= 0 && (
        <>
          <StepPill n={step + 1} title={["자이로 센서", "홀 센서", "코일 + 자석"][step]} sub={["gyro · 흔들림 측정", "hall · 렌즈 위치 측정", "VCM · 렌즈를 반대로"][step]} on={sp(f, at(7 + step))} y={1560} />
          <Progress k={step} n={3} fill={stepFill} on={1} />
          <LightSweep at={at(7 + step) - 6} />
        </>
      )}

      {/* 7. 렌즈 이동: 손 ← / 렌즈 → , VCM, 전류만큼 */}
      {scene("shift") && (() => {
        const l = local("shift");
        const lens = pick(anc.shift?.a_lens, l) || [540, 800];
        const spot = pick(anc.shift?.a_spot, l) || [540, 1100];
        const mod = pick(anc.shift?.a_module, l) || [700, 1150];
        const coil = pick(anc.shift?.a_coil, l) || [700, 1000];
        const v = shake(l + 1) - shake(l - 1);
        const handDir = v < -0.002 ? -1 : v > 0.002 ? 1 : 0;
        const arrowsOn = clamp01((l - 34) / 10) * (t < s(11) ? 1 : 0.0);
        const x = shake(l) / 1.3;
        return (
          <>
            <FlowLines to={lens} on={sp(f, at(10))} n={7} spread={300} />
            <svg width={W} height={H} style={{ position: "absolute", inset: 0, opacity: sp(f, at(10)) }}>
              <line x1={lens[0]} y1={lens[1]} x2={spot[0]} y2={spot[1]} stroke={T.gold2} strokeWidth={5} strokeLinecap="round" style={{ filter: `drop-shadow(0 0 10px ${T.gold2})` }} />
            </svg>
            <Shot id="shift" shots={P.shots} from={0} to={269} local={l} dur={0} />
            <svg width={W} height={H} style={{ position: "absolute", inset: 0, opacity: sp(f, at(10)) * 0.9 }}>
              <circle cx={spot[0]} cy={spot[1]} r={16} fill="#ffe7b0" style={{ filter: `drop-shadow(0 0 18px ${T.gold2})` }} />
            </svg>
            {handDir !== 0 && <ArrowChip x={mod[0]} y={1520} dir={handDir} text="손" color={T.spark} on={arrowsOn} />}
            {handDir !== 0 && <ArrowChip x={lens[0]} y={470} dir={-handDir} text="렌즈" color={T.gold2} on={arrowsOn} />}
            {t >= s(11) - 0.05 && t < s(12) - 0.05 && <MonoTag ax={coil[0]} ay={coil[1]} x={coil[0] - 560} y={coil[1] + 200} text="VCM" sub="보이스 코일 모터 · 코일 + 자석" on={sp(f, at(11) + 6)} size={48} />}
            {t >= s(12) - 0.05 && <CurrentMeter v={x} on={sp(f, at(12))} y={1500} />}
            <div style={{ position: "absolute", right: SAFE, top: 1830, fontFamily: MONO, fontSize: 24, color: T.dim2, opacity: sp(f, at(10) + 20) }}>움직임 10배 과장</div>
          </>
        );
      })()}

      {/* 8. 거리: 자 → 0.1mm → 머리카락 */}
      {scene("dist") && (() => {
        const z = ease((t - s(14) + 0.2) / 1.2);
        const hair = sp(f, at(15) + 4);
        return (
          <>
            <Ruler zoom={z} on={sp(f, at(13))} hair={hair} f={f} mark={t >= s(14) ? sp(f, at(14) + 18) : 0} />
            {t >= s(14) - 0.05 && <CounterBox x={540} y={1480} text="≈ 0.1mm" on={sp(f, at(14) + 10)} size={96} color={T.text} />}
            {t >= s(14) - 0.05 && <div style={{ position: "absolute", left: SAFE, width: W - 2 * SAFE, top: 1660, textAlign: "center", fontFamily: MONO, fontSize: 32, color: T.gold2, opacity: sp(f, at(14) + 20) }}>1° 보정 = 렌즈 약 0.1 mm 이동</div>}
            {t >= s(15) - 0.05 && <div style={{ position: "absolute", left: SAFE, width: W - 2 * SAFE, top: 520, textAlign: "center", fontFamily: SANS, fontWeight: 700, fontSize: 46, color: "#fff", opacity: hair }}>머리카락 한 가닥 ≈ 0.1 mm</div>}
          </>
        );
      })()}

      {/* 9. 1초에 최대 5,000번 */}
      {scene("rate") && (() => {
        const l = local("rate");
        const cnt = Math.round(5000 * eo(l / 40));
        return (
          <>
            <Stopwatch x={540} y={900} r={250} p={(f * 0.11) % 1} unit="1 s" on={sp(f, at(16))} />
            <CounterBox x={540} y={1340} text={`${cnt.toLocaleString("en-US")} /s`} icon={<IconTimer s={84} />} on={sp(f, at(16) + 6)} />
            <Tilt rx={40} ry={0} on={sp(f, at(16) + 14)}>
              <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
                {Array.from({ length: 60 }).map((_, k) => {
                  const x = SAFE + ((k * 16 - f * 9) % (W - 2 * SAFE) + (W - 2 * SAFE)) % (W - 2 * SAFE);
                  return <rect key={k} x={x} y={1640} width={5} height={70 + 30 * Math.sin(k)} rx={2} fill={k % 5 ? "#ffffff55" : T.spark} />;
                })}
              </svg>
            </Tilt>
            <div style={{ position: "absolute", left: SAFE, width: W - 2 * SAFE, top: 1560, textAlign: "center", fontFamily: MONO, fontSize: 32, color: T.dim2, opacity: sp(f, at(16) + 24) }}>1번 = 0.2 ms</div>
          </>
        );
      })()}

      {/* 10. 셔터를 오래 열어도 선명 → 밤에 빛을 더 모음 */}
      {scene("shutter") && (() => {
        const night = t >= s(18) - 0.05;
        const b = night ? lerp(0.5, 1.0, ease((t - s(18)) / 1.4)) : 0.5;
        return (
          <>
            <CameraCard blur={0} bright={b} on={sp(f, at(17))} f={f} tag={night ? "SHARP" : "OIS ON"} tagColor={night ? "#2fae6b" : T.blue} shutter={night ? "● 야간 · 빛 더 모음" : "● 셔터 ×3~5"} y={430} />
            {!night && <CounterBox x={540} y={1560} text="셔터 ×3~5" icon={<IconTimer s={76} />} on={sp(f, at(17) + 12)} size={84} />}
          </>
        );
      })()}

      {/* 11. 센서 시프트 (분해도의 센서) */}
      {scene("sensor") && (() => {
        const [sx, sy] = EA("sensor");
        const wig = Math.sin(f / 5) * 22;
        return (
          <>
            <Shot id="explode" shots={P.shots} from={0} local={exFrame} dur={0} style={exStyle} />
            <AbsoluteFill style={{ background: `radial-gradient(circle at ${sx}px ${sy}px, transparent 170px, rgba(11,14,20,${0.66 * sp(f, at(19))}) 360px)` }} />
            <MonoTag ax={sx} ay={sy} x={sx - 560} y={sy + 170} text="sensor.shift" sub="렌즈 대신 센서가 움직임" on={sp(f, at(19) + 8)} />
            <svg width={W} height={H} style={{ position: "absolute", inset: 0, opacity: sp(f, at(19) + 14) }}>
              {[-1, 1].map((d) => <path key={d} d={`M${sx + d * 230 + wig},${sy} l${d * 70},0 m${-d * 26},-24 l${d * 26},24 l${-d * 26},24`} fill="none" stroke={T.gold2} strokeWidth={6} strokeLinecap="round" />)}
            </svg>
          </>
        );
      })()}

      {/* 12. 끝: 폰 + 흔들림 ↔ 반대로 */}
      {scene("end") && (() => {
        const l = local("end");
        return (
          <>
            <Shot id="phone" shots={P.shots} from={180} to={359} local={l} dur={0} style={{ transform: `scale(${1.0 + 0.04 * clamp01(l / 150)})` }} />
            <CounterBox x={540} y={1500} text="흔들림 ↔ 반대로" on={sp(f, at(20) + 30)} size={64} />
          </>
        );
      })()}

      {cuts.map((c) => <LightSweep key={c} at={c - 4} dur={12} />)}
      <Captions tm={tm} />
      <Grain o={0.06} />
      {P.audio ? <Audio src={staticFile(P.audio)} /> : null}
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- 썸네일 (클릭 유도): 폰 카메라 초근접 + 큰 글씨 + 렌즈를 가리키는 화살표
export const ThumbOis: React.FC<FilmProps> = (P) => {
  const n = P.shots.phone?.n || 0;
  const k = Math.min(Math.max(0, n - 1), 165);
  const cam = pick(P.anchors?.phone?.a_cam, k) || [600, 900];
  const stroke = (c: string, w: number) => ({ WebkitTextStroke: `${w}px ${c}`, paintOrder: "stroke fill" as any });
  return (
    <AbsoluteFill style={{ background: T.bg, fontFamily: SANS }}>
      <Backdrop hue="#24366a" />
      {/* 렌즈 뒤 강한 빛 */}
      <AbsoluteFill style={{ background: `radial-gradient(circle at ${cam[0]}px ${cam[1]}px, rgba(255,210,120,0.55) 0px, rgba(255,170,80,0.18) 260px, transparent 560px)` }} />
      <Shot id="phone" shots={P.shots} from={k} to={k} local={0} dur={0} style={{ transform: "scale(1.12)", transformOrigin: `${cam[0]}px ${cam[1]}px` }} />
      {/* 렌즈 둘레 표시 + 움직임 화살표 */}
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        <circle cx={cam[0]} cy={cam[1]} r={150} fill="none" stroke="#ff3b3b" strokeWidth={12} style={{ filter: "drop-shadow(0 0 18px #ff3b3b)" }} />
        {[-1, 1].map((d) => (
          <path key={d} d={`M${cam[0] + d * 190},${cam[1]} l${d * 110},0 m${-d * 40},-38 l${d * 40},38 l${-d * 40},38`} fill="none" stroke="#ffe14a" strokeWidth={16}
            strokeLinecap="round" strokeLinejoin="round" style={{ filter: "drop-shadow(0 4px 10px rgba(0,0,0,0.6))" }} />
        ))}
      </svg>
      {/* 위: 큰 글씨 */}
      <div style={{ position: "absolute", left: SAFE - 20, width: W - 2 * SAFE + 40, top: 150, textAlign: "center", lineHeight: 1.08 }}>
        <div style={{ fontSize: 112, fontWeight: 900, color: "#fff", letterSpacing: -3, ...stroke("#000", 14), textShadow: "0 10px 30px rgba(0,0,0,0.7)" }}>폰 카메라 렌즈가</div>
        <div style={{ fontSize: 150, fontWeight: 900, color: "#ffe14a", letterSpacing: -4, ...stroke("#000", 16), textShadow: "0 10px 30px rgba(0,0,0,0.7)" }}>움직인다?!</div>
      </div>
      {/* 아래: 작은 띠 */}
      <div style={{ position: "absolute", left: 0, right: 0, top: 1500, display: "flex", justifyContent: "center" }}>
        <div style={{ padding: "18px 40px", borderRadius: 18, background: "#ff3b3b", fontSize: 58, fontWeight: 900, color: "#fff", transform: "rotate(-2deg)",
          boxShadow: "0 18px 40px rgba(0,0,0,0.55)" }}>찍는 순간 몰래 벌어지는 일</div>
      </div>
    </AbsoluteFill>
  );
};
