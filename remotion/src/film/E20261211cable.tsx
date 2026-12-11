// 2026-12-11 해저 케이블 편. 자막·라벨 세트 = marker (직전 뇌세포 편은 terminal).
// 지도는 쓰지 않음 (정확한 해안선 대신 추상 그림). 상어·위성은 오리지널 실루엣.
import React from "react";
import { AbsoluteFill, Audio, staticFile, useCurrentFrame } from "remotion";
import {
  Backdrop, Captions, CounterBox, FilmProps, FilmStyle, FPS, Grain, H, IconTimer, L, LightSweep, Look, MONO, MonoTag,
  SANS, SAFE, Shot, Stopwatch, T, Tilt, W, clamp01, eo, ease, fr, lerp, sp, textW,
} from "./kit";

const SEA = "#2fd3ff";
const GOLD = "#ffd84a";
const pick = (tr: number[][] | undefined, k: number) => (tr && tr.length ? tr[Math.max(0, Math.min(tr.length - 1, Math.round(k)))] : undefined);
const rnd = (k: number) => { const x = Math.sin(k * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

// 물속 빛줄기 (위에서 비스듬히 내려오는 빛 + 위쪽 수면 빛)
const GodRays: React.FC<{ f: number; o?: number }> = ({ f, o = 1 }) => (
  <AbsoluteFill style={{ pointerEvents: "none", opacity: o, mixBlendMode: "screen" }}>
    <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(120,220,255,0.35) 0%, rgba(60,160,210,0.08) 30%, transparent 55%)" }} />
    {Array.from({ length: 9 }).map((_, k) => {
      const x = 80 + k * 120 + Math.sin(f / 70 + k) * 30;
      const w = 50 + rnd(k) * 110;
      const a = 0.12 + 0.1 * Math.sin(f / 40 + k * 1.7);
      return (
        <div key={k} style={{ position: "absolute", left: x, top: -200, width: w, height: 1500, transform: `rotate(${12 + rnd(k + 3) * 6}deg)`, transformOrigin: "50% 0",
          background: `linear-gradient(180deg, rgba(170,235,255,${a}) 0%, rgba(120,210,255,${a * 0.5}) 45%, transparent 100%)`, filter: "blur(14px)" }} />
      );
    })}
  </AbsoluteFill>
);

// 케이블 위를 달리는 빛 알갱이 (가까운 점 → 먼 점, 원근으로 작아짐)
const DataPulses: React.FC<{ a: number[]; b: number[]; c?: number[]; f: number; on: number; n?: number }> = ({ a, b, c, f, on, n = 7 }) => {
  if (on < 0.01) return null;
  const path = (u: number) => {
    if (!c) return [lerp(a[0], b[0], u), lerp(a[1], b[1], u)];
    const p = u < 0.5 ? [lerp(a[0], c[0], u * 2), lerp(a[1], c[1], u * 2)] : [lerp(c[0], b[0], u * 2 - 1), lerp(c[1], b[1], u * 2 - 1)];
    return p;
  };
  return (
    <svg width={W} height={H} style={{ position: "absolute", inset: 0, opacity: on }}>
      {Array.from({ length: n }).map((_, k) => {
        const u = ((f / 40 + k / n) % 1);
        const [x, y] = path(u);
        const s = lerp(1, 0.25, u);
        return <g key={k}><circle cx={x} cy={y} r={26 * s} fill={SEA} opacity={0.25} style={{ filter: "blur(8px)" }} /><circle cx={x} cy={y} r={9 * s} fill="#e8fbff" /></g>;
      })}
    </svg>
  );
};

// 바깥 비율 원 (99%)
const Donut: React.FC<{ p: number; on: number; y?: number }> = ({ p, on, y = 700 }) => {
  const r = 230, c = 2 * Math.PI * r;
  return (
    <Tilt rx={8} ry={-10} on={on}>
      <svg width={W} height={620} style={{ position: "absolute", left: 0, top: y }} viewBox={`0 0 ${W} 620`}>
        <circle cx={540} cy={300} r={r} fill="none" stroke="#ffffff18" strokeWidth={56} />
        <circle cx={540} cy={300} r={r} fill="none" stroke={SEA} strokeWidth={56} strokeDasharray={`${c * p} ${c}`} transform="rotate(-90 540 300)" strokeLinecap="butt"
          style={{ filter: `drop-shadow(0 0 24px ${SEA}88)` }} />
        <text x={540} y={300} textAnchor="middle" fontFamily={SANS} fontWeight={900} fontSize={150} fill="#fff">{Math.round(p * 100)}%</text>
        <text x={540} y={370} textAnchor="middle" fontFamily={SANS} fontWeight={700} fontSize={40} fill={T.dim2}>대륙 간 데이터</text>
      </svg>
    </Tilt>
  );
};

// 바다를 가로지르는 많은 선 (케이블 수 느낌, 지도 아님)
const ManyCables: React.FC<{ f: number; on: number; n: number }> = ({ f, on, n }) => (
  <svg width={W} height={H} style={{ position: "absolute", inset: 0, opacity: on }}>
    <rect x={0} y={560} width={150} height={900} fill="#22303f" /><rect x={W - 150} y={560} width={150} height={900} fill="#22303f" />
    <text x={SAFE + 10} y={540} textAnchor="start" fontFamily={MONO} fontSize={30} fill={T.dim2}>대륙 A</text>
    <text x={W - SAFE - 10} y={540} textAnchor="end" fontFamily={MONO} fontSize={30} fill={T.dim2}>대륙 B</text>
    {Array.from({ length: n }).map((_, k) => {
      const y0 = 600 + rnd(k) * 820, y1 = 600 + rnd(k + 50) * 820, ym = (y0 + y1) / 2 + (rnd(k + 9) - 0.5) * 300;
      const show = clamp01(on * 1.4 - k / n);
      return <path key={k} d={`M150,${y0} Q540,${ym} ${W - 150},${y1}`} fill="none" stroke={k % 7 === 0 ? SEA : "#5fb8d8"} strokeWidth={k % 7 === 0 ? 3 : 1.4}
        opacity={0.25 + 0.5 * show} strokeDasharray={1200} strokeDashoffset={1200 * (1 - show)} />;
    })}
  </svg>
);

// 굵기 비교: 케이블 단면 원 = 호스 원
const HoseCompare: React.FC<{ on: number; f: number }> = ({ on, f }) => (
  <Tilt rx={10} ry={-8} on={on}>
    <div style={{ position: "absolute", left: SAFE, width: W - 2 * SAFE, top: 1180, display: "flex", justifyContent: "space-around", alignItems: "center" }}>
      {[{ t: "해저 케이블", c: "#16181c", ring: SEA }, { t: "정원 호스", c: "#2e9a4a", ring: "#7fe29a" }].map((o, k) => (
        <div key={k} style={{ textAlign: "center", transform: `translateY(${(1 - sp(f, 0 + k * 4)) * 0}px)` }}>
          <div style={{ width: 260, height: 260, borderRadius: 130, background: o.c, border: `8px solid ${o.ring}`, margin: "0 auto", boxShadow: `0 0 40px ${o.ring}55`, position: "relative" }}>
            {k === 0 && <div style={{ position: "absolute", left: 106, top: 106, width: 32, height: 32, borderRadius: 12, background: GOLD }} />}
            {k === 1 && <div style={{ position: "absolute", left: 62, top: 62, width: 120, height: 120, borderRadius: 60, background: "#0b0e14" }} />}
          </div>
          <div style={{ fontFamily: SANS, fontWeight: 800, fontSize: 44, color: "#fff", marginTop: 22 }}>{o.t}</div>
        </div>
      ))}
      <div style={{ position: "absolute", left: "50%", top: 70, transform: "translateX(-50%)", fontFamily: SANS, fontWeight: 900, fontSize: 90, color: GOLD }}>≈</div>
    </div>
  </Tilt>
);

// 태평양 건너기: 두 해안 사이 빛 한 알 + 초시계
const Crossing: React.FC<{ f: number; t0: number; on: number }> = ({ f, t0, on }) => {
  const u = clamp01((f - t0) / 40);
  const x0 = SAFE + 80, x1 = W - SAFE - 80, y = 820;
  return (
    <div style={{ position: "absolute", inset: 0, opacity: on }}>
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        <path d={`M${x0},${y} Q540,${y + 160} ${x1},${y}`} fill="none" stroke="#5fb8d8" strokeWidth={6} opacity={0.6} />
        {[x0, x1].map((x, k) => <rect key={k} x={x - 50} y={y - 120} width={100} height={120} rx={10} fill="#22303f" />)}
        <text x={x0} y={y - 140} textAnchor="middle" fontFamily={SANS} fontWeight={800} fontSize={40} fill="#fff">아시아</text>
        <text x={x1} y={y - 140} textAnchor="middle" fontFamily={SANS} fontWeight={800} fontSize={40} fill="#fff">미국</text>
        <text x={540} y={y + 230} textAnchor="middle" fontFamily={MONO} fontWeight={700} fontSize={40} fill={T.dim2}>약 10,000 km</text>
        {(() => {
          const x = lerp(x0, x1, eo(u)), yy = y + 160 * 2 * eo(u) * (1 - eo(u)) * 1.0;
          return <g><circle cx={x} cy={yy} r={44} fill={SEA} opacity={0.3} style={{ filter: "blur(10px)" }} /><circle cx={x} cy={yy} r={16} fill="#e8fbff" /></g>;
        })()}
      </svg>
      <Stopwatch x={540} y={1240} r={170} p={u} label={`${(0.05 * eo(u)).toFixed(2)}초`} on={on} />
    </div>
  );
};

// 바이럴 영상 카드 (오리지널 상어 실루엣이 줄을 무는 그림)
const SharkCard: React.FC<{ f: number; on: number; zero: number }> = ({ f, on, zero }) => (
  <Tilt rx={6} ry={-10} on={on}>
    <div style={{ position: "absolute", left: SAFE, width: W - 2 * SAFE, top: 560, height: 560, borderRadius: 20, overflow: "hidden", background: "linear-gradient(180deg,#0e4660,#06202e)",
      boxShadow: "0 50px 100px rgba(0,0,0,0.7)", border: "2px solid #ffffff22" }}>
      <svg width={W - 2 * SAFE} height={560} viewBox="0 0 860 560" {...({ "data-qa-skip": "1" } as any)}>
        <path d="M0,430 Q430,400 860,440" stroke="#111" strokeWidth={18} fill="none" />
        <g transform={`translate(${380 + Math.sin(f / 12) * 12},${330 + Math.sin(f / 7) * 6}) rotate(${-8 + Math.sin(f / 9) * 4})`} fill="#5d7684">
          <path d="M-260,0 C-160,-70 40,-80 150,-30 L230,20 C150,40 40,60 -120,40 Z" />
          <path d="M-40,-62 L10,-150 L40,-58 Z" /><path d="M-260,0 L-340,-70 L-320,10 L-350,80 Z" /><path d="M20,30 L60,100 L90,30 Z" />
          <path d="M150,-10 L220,15 L150,35 Z" fill="#2b3a42" /><circle cx={150} cy={-20} r={7} fill="#0b0e14" />
        </g>
        <rect x={20} y={20} width={130} height={46} rx={8} fill="#ff3b3b" /><text x={85} y={53} textAnchor="middle" fontFamily={MONO} fontWeight={800} fontSize={28} fill="#fff">VIRAL</text>
        <text x={840} y={540} textAnchor="end" fontFamily={SANS} fontSize={24} fill="#ffffff88">※ 재현 그림</text>
      </svg>
      {zero > 0.01 && (
        <div style={{ position: "absolute", inset: 0, background: `rgba(6,16,22,${0.72 * zero})`, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center" }}>
          <div style={{ fontFamily: SANS, fontWeight: 900, fontSize: 230, color: GOLD, transform: `scale(${0.6 + 0.4 * zero}) rotate(-4deg)`, textShadow: "0 10px 40px rgba(0,0,0,0.7)", lineHeight: 1 }}>0건</div>
          <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: 38, color: "#fff", marginTop: 16, opacity: zero }}>물고기 때문인 고장 · 2007~2014</div>
        </div>
      )}
    </div>
  </Tilt>
);

// 길이 여러 개: 한 줄이 끊겨도 빛은 다른 줄로
const Reroute: React.FC<{ f: number; on: number; cut: number }> = ({ f, on, cut }) => {
  const ys = [700, 860, 1020, 1180];
  const xa = SAFE + 40, xb = W - SAFE - 40, mid = (xa + xb) / 2, gap = 70;
  return (
    <svg width={W} height={H} style={{ position: "absolute", inset: 0, opacity: on }}>
      <rect x={SAFE - 30} y={620} width={70} height={660} rx={10} fill="#22303f" /><rect x={W - SAFE - 40} y={620} width={70} height={660} rx={10} fill="#22303f" />
      {ys.map((y, k) => {
        const broken = k === 1 && cut > 0.5;
        return (
          <g key={k}>
            {broken ? (
              <>
                {/* 끊긴 줄: 가운데가 벌어지고 양 끝이 살짝 처짐, ✕ 는 정확히 끊긴 자리 */}
                <path d={`M${xa},${y} L${mid - gap / 2},${y + 10}`} stroke="#ff4a4a" strokeWidth={8} strokeLinecap="round" />
                <path d={`M${mid + gap / 2},${y + 10} L${xb},${y}`} stroke="#ff4a4a" strokeWidth={8} strokeLinecap="round" />
                <circle cx={mid} cy={y + 6} r={60} fill="rgba(255,74,74,0.16)" />
              </>
            ) : (
              <line x1={xa} y1={y} x2={xb} y2={y} stroke="#5fb8d8" strokeWidth={8} opacity={0.8} />
            )}
            {!broken && Array.from({ length: 4 }).map((_, j) => {
              const u = ((f / 30 + j / 4 + k * 0.13) % 1);
              return <circle key={j} cx={lerp(xa, xb, u)} cy={y} r={11} fill="#e8fbff" style={{ filter: `drop-shadow(0 0 10px ${SEA})` }} />;
            })}
          </g>
        );
      })}
      {cut > 0.5 && <text x={mid} y={ys[1] + 6} textAnchor="middle" dominantBaseline="central" fontFamily={SANS} fontWeight={900} fontSize={72} fill="#ff4a4a">✕</text>}
    </svg>
  );
};

// 위성 vs 케이블 (끝 질문)
const SatVsCable: React.FC<{ f: number; on: number }> = ({ f, on }) => {
  const u = (f % 300) / 300;
  return (
    <div style={{ position: "absolute", inset: 0, opacity: on }}>
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        <defs><radialGradient id="sv_e" cx="50%" cy="0%" r="80%"><stop offset="0" stopColor="#1d6c95" /><stop offset="1" stopColor="#06141d" /></radialGradient></defs>
        <path d="M-100,820 Q540,260 1180,820" fill="none" stroke="#ffffff30" strokeWidth={3} strokeDasharray="10 14" />
        <g transform={`translate(${lerp(140, 940, u)},${820 - 560 * Math.sin(Math.PI * u) * 0.75}) rotate(${lerp(-25, 25, u)}) scale(1.6)`}>
          <rect x={-34} y={-24} width={68} height={48} rx={8} fill="#d5dde6" /><rect x={-26} y={-16} width={52} height={10} fill="#9aa6b2" />
          <rect x={-128} y={-17} width={84} height={34} fill="#3d7bff" stroke="#9fc0ff" strokeWidth={2} /><rect x={44} y={-17} width={84} height={34} fill="#3d7bff" stroke="#9fc0ff" strokeWidth={2} />
          <line x1={-86} y1={-17} x2={-86} y2={17} stroke="#9fc0ff" strokeWidth={2} /><line x1={86} y1={-17} x2={86} y2={17} stroke="#9fc0ff" strokeWidth={2} />
        </g>
        <rect x={0} y={1180} width={W} height={H - 1180} fill="url(#sv_e)" opacity={0.9} />
        <path d="M-20,1420 Q540,1500 1100,1410" fill="none" stroke="#0a0b0d" strokeWidth={46} />
        <path d="M-20,1420 Q540,1500 1100,1410" fill="none" stroke={SEA} strokeWidth={8} strokeDasharray="26 44" strokeDashoffset={-f * 4} style={{ filter: `drop-shadow(0 0 12px ${SEA})` }} />
        <text x={540} y={1090} textAnchor="middle" fontFamily={SANS} fontWeight={900} fontSize={150} fill="#fff" style={{ filter: "drop-shadow(0 10px 30px rgba(0,0,0,0.6))" }}>VS</text>
        <text x={540} y={925} textAnchor="middle" fontFamily={SANS} fontWeight={800} fontSize={46} fill="#cfe0ff">위성 인터넷</text>
        <text x={540} y={1600} textAnchor="middle" fontFamily={SANS} fontWeight={800} fontSize={46} fill={SEA}>해저 케이블</text>
      </svg>
      <div style={{ position: "absolute", left: 0, right: 0, top: 1600, textAlign: "center", fontFamily: SANS, fontWeight: 900, fontSize: 160, color: GOLD,
        opacity: 0.75 + 0.25 * Math.sin(f / 6), textShadow: "0 0 40px rgba(255,216,74,0.6)" }}>?</div>
    </div>
  );
};

export const E20261211cable: React.FC<FilmProps> = (P) => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const tm = P.timing;
  const n = tm.lines.length;
  const s = (i: number) => L(tm, i).start;
  const at = (i: number) => fr(s(i));
  const inLine = (a: number, b: number) => t >= s(a) - 0.05 && (b + 1 >= n ? true : t < s(b + 1) - 0.05);
  const anc = P.anchors || {};
  const wordT = (li: number, needle: string) => { const w = L(tm, li).words.find((x) => x.text.includes(needle)); return w ? w.t0 : s(li); };
  const SC = {
    open: [0, 1], share: [2, 2], count: [3, 3], thin: [4, 5], section: [6, 8], cross: [9, 9], who: [10, 10], shark: [11, 12],
    anchor: [13, 14], routes: [15, 15], fix: [16, 17], sum: [18, 18], end: [19, 19],
  } as const;
  type K = keyof typeof SC;
  const scene = (k: K) => inLine(SC[k][0], SC[k][1]);
  const local = (k: K) => f - at(SC[k][0]);
  const len = (k: K) => fr((SC[k][1] + 1 < n ? s(SC[k][1] + 1) : tm.duration) - s(SC[k][0]));
  const cuts = (Object.keys(SC) as K[]).map((k) => at(SC[k][0])).filter((x) => x > 0);
  const look = (P.style as Look) || "marker";
  const shade = <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(5,14,20,0.75) 0%, transparent 24%, transparent 72%, rgba(5,14,20,0.8) 100%)" }} />;

  return (
    <FilmStyle look={look}>
      <AbsoluteFill style={{ background: T.bg, fontFamily: SANS }}>
        <Backdrop hue={scene("shark") || scene("anchor") ? "#3a1a14" : "#0e3446"} />

        {/* 1. 바다 밑바닥의 케이블 + 데이터 빛 */}
        {scene("open") && (() => {
          const l = local("open");
          const k = Math.min(189, l);
          const a = pick(anc.seafloor?.a_near, k) || [300, 1500], c = pick(anc.seafloor?.a_cable, k) || [500, 1100], b = pick(anc.seafloor?.a_far, k) || [560, 900];
          const two = t >= s(1) - 0.05;
          return (
            <>
              <Shot id="seafloor" shots={P.shots} from={0} local={k} dur={0} />
              <GodRays f={f} />
              <DataPulses a={a} b={b} c={c} f={f} on={sp(f, at(0) + fr(1.0))} />
              {shade}
              <MonoTag ax={c[0]} ay={c[1]} x={c[0] - 470} y={c[1] - 420} text="내 데이터" sub="바다 밑을 지나는 중" on={two ? 0 : sp(f, fr(wordT(0, "바다")))} />
              {two && (
                <div style={{ position: "absolute", left: 0, right: 0, top: 1460, display: "flex", justifyContent: "center", gap: 30 }}>
                  {[["위성", "✕", "#ff4a4a"], ["해저 케이블", "✓", GOLD]].map(([a_, m, c_], i) => (
                    <div key={i} style={{ padding: "18px 30px", borderRadius: 60, background: i ? "#f6f4ee" : "rgba(12,16,20,0.8)", color: i ? "#0b0e14" : "#ffffffaa",
                      fontFamily: SANS, fontWeight: 900, fontSize: 48, border: `4px solid ${c_}`, transform: `scale(${sp(f, at(1) + i * 8)})`, display: "flex", gap: 14 }}>
                      <span style={{ color: c_ }}>{m}</span>{a_}
                    </div>
                  ))}
                </div>
              )}
            </>
          );
        })()}

        {/* 2. 99% */}
        {scene("share") && <Donut p={0.99 * eo((t - s(2)) / 1.4)} on={sp(f, at(2))} />}

        {/* 3. 약 570개 */}
        {scene("count") && (() => {
          const cnt = Math.round(570 * eo((t - s(3)) / 1.3));
          return (
            <>
              <ManyCables f={f} on={clamp01((t - s(3)) / 1.6)} n={60} />
              <CounterBox x={540} y={1500} text={`≈ ${cnt}개`} on={sp(f, at(3) + 4)} size={110} color={SEA} />
            </>
          );
        })()}

        {/* 4. 생각보다 얇다 → 정원 호스 */}
        {scene("thin") && (() => {
          const l = local("thin");
          const k = Math.min(299, 190 + l * 0.42);
          const c = pick(anc.seafloor?.a_cable, k) || [540, 1300];
          const hose = t >= s(5) - 0.05;
          return (
            <>
              <Shot id="seafloor" shots={P.shots} from={0} local={k} dur={0} style={{ transform: `scale(${1 + 0.15 * ease(l / 120)})`, transformOrigin: `${c[0]}px ${c[1]}px` }} />
              <GodRays f={f} o={0.7} />
              {shade}
              {!hose && <MonoTag ax={c[0]} ay={c[1]} x={c[0] + 80} y={c[1] - 400} text="생각보다 얇음" on={sp(f, fr(wordT(4, "얇")) - 4)} />}
              {hose && <HoseCompare on={sp(f, at(5))} f={f - at(5)} />}
            </>
          );
        })()}

        {/* 5. 단면: 층이 벌어짐 → 유리 섬유 → 레이저 빛 → 초속 20만 km */}
        {scene("section") && (() => {
          const tl = t - s(6), d6 = s(7) - s(6);
          const k = tl < d6 ? 170 * (tl / d6) : Math.min(299, 170 + 129 * ((t - s(7)) / Math.max(0.5, s(9) - s(7))));
          const g = (nm: string) => pick(anc.section?.[nm], k) || [540, 960];
          const labels = k > 120 && t < s(7) - 0.05;
          const fib = g("a_fiber");
          return (
            <>
              <Shot id="section" shots={P.shots} from={0} local={k} dur={0} />
              {shade}
              {labels && (
                <>
                  <MonoTag ax={g("a_steel")[0]} ay={g("a_steel")[1]} x={SAFE} y={1250} text="강철선" sub="바깥 보호" on={sp(f, fr(s(6) + d6 * 0.62))} size={36} />
                  <MonoTag ax={g("a_copper")[0]} ay={g("a_copper")[1]} x={SAFE + 360} y={1420} text="구리 관" sub="전기 공급" on={sp(f, fr(s(6) + d6 * 0.68))} size={36} />
                </>
              )}
              {t >= wordT(6, "유리") - 0.2 && t < s(8) - 0.05 && <MonoTag ax={fib[0]} ay={fib[1]} x={fib[0] - 300} y={fib[1] - 420} text="유리 섬유" sub="머리카락 굵기" on={sp(f, fr(wordT(6, "유리")) - 4)} />}
              {t >= s(8) - 0.05 && <CounterBox x={540} y={1460} text="≈ 200,000 km/s" icon={<IconTimer s={84} />} on={sp(f, at(8) + 4)} size={84} color={SEA} />}
            </>
          );
        })()}

        {/* 6. 태평양 0.05초 */}
        {scene("cross") && <Crossing f={f} t0={fr(wordT(9, "0.05")) - 20} on={sp(f, at(9))} />}

        {/* 7. 누가 끊을까 → 닻이 다가옴 */}
        {scene("who") && (() => {
          const l = local("who");
          return (
            <>
              <Shot id="anchor" shots={P.shots} from={0} local={Math.min(70, l * 0.98)} dur={0} style={{ filter: "brightness(0.85)" }} />
              <GodRays f={f} o={0.5} />
              {shade}
              <div style={{ position: "absolute", left: 0, right: 0, top: 1380, textAlign: "center", fontFamily: SANS, fontWeight: 900, fontSize: 230, color: GOLD,
                opacity: sp(f, at(10) + 10) * (0.75 + 0.25 * Math.sin(f / 5)), textShadow: "0 0 50px rgba(255,216,74,0.6)" }}>?</div>
            </>
          );
        })()}

        {/* 8. 상어 영상 → 0건 */}
        {scene("shark") && (() => {
          const tz = wordT(12, "0건");
          return <SharkCard f={f} on={sp(f, at(11))} zero={t >= tz - 0.3 ? sp(f, fr(tz) - 8) : 0} />;
        })()}

        {/* 9. 진짜 범인: 닻이 케이블을 걸어 끌고 감 → 1년에 150~200번 */}
        {scene("anchor") && (() => {
          const l = local("anchor");
          const k = Math.min(239, 70 + l * (170 / Math.max(1, len("anchor"))));
          const an = pick(anc.anchor?.a_anchor, k) || [600, 900], hk = pick(anc.anchor?.a_hook, k) || [500, 1100];
          const cnt = t >= s(14) - 0.05;
          return (
            <>
              <Shot id="anchor" shots={P.shots} from={0} local={k} dur={0} />
              <GodRays f={f} o={0.5} />
              {shade}
              {!cnt && <MonoTag ax={an[0]} ay={an[1]} x={an[0] - 520} y={an[1] - 430} text="배의 닻" sub="+ 어선 그물" on={sp(f, fr(wordT(13, "닻")) - 6)} />}
              {!cnt && k > 105 && <MonoTag ax={hk[0]} ay={hk[1]} x={hk[0] + 60} y={hk[1] + 260} text="걸림!" on={sp(f, fr(s(13)) + fr((105 - 70) / (170 / Math.max(1, len("anchor")))))} />}
              {cnt && <CounterBox x={540} y={1470} text="150~200번 / 1년" on={sp(f, at(14) + 4)} size={90} color={GOLD} />}
            </>
          );
        })()}

        {/* 10. 길이 여러 개 */}
        {scene("routes") && <Reroute f={f} on={sp(f, at(15))} cut={t > s(15) + 0.8 ? 1 : 0} />}

        {/* 11. 수리선 갈고리로 끌어 올림 */}
        {scene("fix") && (() => {
          const l = local("fix");
          const k = Math.min(239, l * (240 / Math.max(1, len("fix") - 6)));
          const gp = pick(anc.grapnel?.a_grapnel, k) || [540, 1000];
          return (
            <>
              <Shot id="grapnel" shots={P.shots} from={0} local={k} dur={0} />
              <GodRays f={f} o={0.6 + 0.4 * ease((k - 100) / 140)} />
              {shade}
              <MonoTag ax={gp[0]} ay={gp[1]} x={gp[0] + 60} y={gp[1] + 300} text="수리용 갈고리" sub={k > 110 ? "배 위로 끌어 올리는 중" : "바닥을 훑는 중"} on={sp(f, at(16) + 10)} />
            </>
          );
        })()}

        {/* 12. 정리: 바다 밑 빛 */}
        {scene("sum") && (() => {
          const l = local("sum");
          const k = Math.min(299, 230 + l * 0.45);
          return (
            <>
              <Shot id="section" shots={P.shots} from={0} local={k} dur={0} />
              <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 50%, transparent 30%, rgba(5,14,20,0.7) 80%)" }} />
              {shade}
            </>
          );
        })()}

        {/* 13. 끝 질문: 위성 vs 케이블 */}
        {scene("end") && <SatVsCable f={f} on={sp(f, at(19))} />}

        {cuts.map((c) => <LightSweep key={c} at={c - 4} dur={12} />)}
        <Captions tm={tm} />
        <Grain o={0.06} />
        {P.audio ? <Audio src={staticFile(P.audio)} /> : null}
      </AbsoluteFill>
    </FilmStyle>
  );
};

// 썸네일: 바다 밑 케이블 + 큰 글씨
export const ThumbCable: React.FC<FilmProps> = (P) => {
  const en = P.lang === "en";
  const k = Math.min(Math.max(0, (P.shots.section?.n || 1) - 1), 280);
  const stroke = (c: string, w: number) => ({ WebkitTextStroke: `${w}px ${c}`, paintOrder: "stroke fill" as any });
  return (
    <AbsoluteFill style={{ background: T.bg, fontFamily: SANS }}>
      <Shot id="seafloor" shots={P.shots} from={0} local={Math.min(299, Math.max(0, (P.shots.seafloor?.n || 1) - 1))} dur={0} />
      <GodRays f={20} />
      <div style={{ position: "absolute", left: 0, top: 0, width: W, height: H, transform: "translate(0px, 250px) scale(0.72)", transformOrigin: "540px 960px", borderRadius: 30, overflow: "hidden" }}>
        <Shot id="section" shots={P.shots} from={0} local={k} dur={0} />
      </div>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(5,14,20,0.6) 0%, transparent 35%)" }} />
      <div style={{ position: "absolute", left: SAFE - 20, width: W - 2 * SAFE + 40, top: 150, textAlign: "center", lineHeight: 1.08 }}>
        <div style={{ fontSize: en ? 96 : 110, fontWeight: 900, color: "#fff", letterSpacing: -2, ...stroke("#000", 14), textShadow: "0 10px 30px rgba(0,0,0,0.7)" }}>{en ? "THE INTERNET" : "인터넷은 사실"}</div>
        <div style={{ fontSize: en ? 118 : 140, fontWeight: 900, color: GOLD, letterSpacing: -3, ...stroke("#000", 16), textShadow: "0 10px 30px rgba(0,0,0,0.7)" }}>{en ? "IS UNDER THE SEA" : "바다 밑에 있다"}</div>
      </div>
      <div style={{ position: "absolute", left: 0, right: 0, top: 1600, display: "flex", justifyContent: "center" }}>
        <div style={{ padding: "18px 40px", borderRadius: 18, background: "#ff3b3b", fontSize: 58, fontWeight: 900, color: "#fff", transform: "rotate(-2deg)", boxShadow: "0 18px 40px rgba(0,0,0,0.55)" }}>{en ? "99% of global data" : "대륙 간 데이터 99%"}</div>
      </div>
    </AbsoluteFill>
  );
};
