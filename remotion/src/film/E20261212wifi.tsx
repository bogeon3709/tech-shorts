// 2026-12-12 와이파이 센싱 편 ("카메라를 가려도 소용없다"). 자막·라벨 세트 = select (직전 해저 케이블 편은 marker).
// 사람은 게임 캐릭터 느낌의 3D (가상 인물). 논문 그림·로고는 쓰지 않고 우리 그림으로.
import React from "react";
import { AbsoluteFill, Audio, staticFile, useCurrentFrame } from "remotion";
import {
  Backdrop, Captions, CounterBox, FilmProps, FilmStyle, FPS, Grain, H, L, LightSweep, Look, MONO, MonoTag,
  SANS, SAFE, Shot, T, Tilt, W, clamp01, eo, ease, fr, lerp, sp, textW,
} from "./kit";

const CY = "#4fd8ff";
const pick = (tr: number[][] | undefined, k: number) => (tr && tr.length ? tr[Math.max(0, Math.min(tr.length - 1, Math.round(k)))] : undefined);
const rnd = (k: number) => { const x = Math.sin(k * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

// 공유기에서 퍼지는(out) / 안테나로 모이는(in) 전파 고리
const Ripples: React.FC<{ x: number; y: number; f: number; on: number; dir?: "out" | "in"; max?: number; n?: number; color?: string }> = ({ x, y, f, on, dir = "out", max = 700, n = 4, color = CY }) => (
  <svg width={W} height={H} style={{ position: "absolute", inset: 0, opacity: on, pointerEvents: "none" }}>
    {Array.from({ length: n }).map((_, k) => {
      let u = ((f / 50 + k / n) % 1);
      if (dir === "in") u = 1 - u;
      const r = 20 + u * max;
      const a = dir === "in" ? Math.min(1, (1 - u) * 3) * u : (1 - u);
      return <circle key={k} cx={x} cy={y} r={r} fill="none" stroke={color} strokeWidth={4} opacity={0.75 * a} style={{ filter: `drop-shadow(0 0 8px ${color})` }} />;
    })}
  </svg>
);

// 카메라 없음 딱지
const NoCam: React.FC<{ on: number; y?: number }> = ({ on, y = 1440 }) => (
  <div style={{ position: "absolute", left: 0, right: 0, top: y, display: "flex", justifyContent: "center", opacity: on, transform: `scale(${0.8 + 0.2 * on})` }}>
    <div style={{ display: "flex", alignItems: "center", gap: 22, padding: "18px 34px", borderRadius: 16, background: "rgba(14,10,12,0.86)", border: "4px solid #ff4a4a" }}>
      <svg width={74} height={74} viewBox="0 0 24 24" fill="none" stroke="#ff4a4a" strokeWidth={1.8} strokeLinecap="round">
        <rect x={2.5} y={6.5} width={14} height={11} rx={2} /><path d="M16.5 10l5-3v10l-5-3" /><line x1={2} y1={3} x2={22} y2={21} />
      </svg>
      <div style={{ fontFamily: SANS, fontWeight: 900, fontSize: 58, color: "#fff" }}>카메라 없음</div>
    </div>
  </div>
);

// 논문 카드 (제목·기관·해 — 로고 없음)
const PaperCard: React.FC<{ on: number }> = ({ on }) => (
  <Tilt rx={8} ry={-12} on={on}>
    <div style={{ position: "absolute", left: SAFE, width: W - 2 * SAFE, top: 620, padding: "54px 50px", boxSizing: "border-box", borderRadius: 14, background: "#f4f1ea", boxShadow: "0 50px 100px rgba(0,0,0,0.7)" }}>
      <div style={{ fontFamily: MONO, fontSize: 28, color: "#6b6b6b" }}>arXiv · 2022.12</div>
      <div style={{ fontFamily: "Georgia, serif", fontWeight: 700, fontSize: 76, color: "#16181c", lineHeight: 1.1, marginTop: 18 }}>DensePose<br />From WiFi</div>
      <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: 38, color: "#333", marginTop: 26 }}>카네기멜런대학교 (미국)</div>
      <div style={{ height: 3, background: "#d8d2c4", margin: "28px 0" }} />
      {[0.92, 0.78, 0.86, 0.6].map((w, k) => <div key={k} style={{ height: 14, width: `${w * 100}%`, background: "#d8d2c4", borderRadius: 7, marginBottom: 16 }} />)}
    </div>
  </Tilt>
);

// 신호 파형 (세기·위상): 사람이 움직이면 흔들림이 커짐
const SignalPanel: React.FC<{ f: number; on: number; move: number; y?: number; two?: boolean }> = ({ f, on, move, y = 1180, two = true }) => {
  const w = W - 2 * SAFE, h = 150;
  const path = (fn: (x: number) => number) => {
    let d = "";
    for (let i = 0; i <= 120; i++) { const x = (i / 120) * w; d += (i ? "L" : "M") + x.toFixed(1) + "," + (h / 2 - fn(i / 120) * h * 0.42).toFixed(1); }
    return d;
  };
  const amp = (u: number) => 0.35 * Math.sin(u * 18 + f / 6) + move * 0.55 * Math.sin(u * 47 + f / 3) * Math.sin(u * 7 + f / 11);
  const ph = (u: number) => (((u * 6 + f / 25 + move * 0.4 * Math.sin(u * 30 + f / 4)) % 1) * 2 - 1) * 0.8;
  const rows = two ? [["세기", amp, CY], ["위상", ph, "#ffd84a"]] as const : [["신호", amp, CY]] as const;
  return (
    <div style={{ position: "absolute", left: SAFE, width: w, top: y, opacity: on, transform: `translateY(${(1 - on) * 30}px)` }}>
      {rows.map(([name, fn, c], k) => (
        <div key={k} style={{ position: "relative", height: h + 50, marginBottom: 16, borderRadius: 14, background: "rgba(10,14,20,0.82)", border: "1.5px solid #ffffff18" }}>
          <div style={{ position: "absolute", left: 22, top: 12, fontFamily: SANS, fontWeight: 800, fontSize: 34, color: c as string }}>{name as string}</div>
          <svg width={w} height={h} style={{ position: "absolute", left: 0, top: 46 }}>
            <path d={path(fn as (x: number) => number)} fill="none" stroke={c as string} strokeWidth={4} style={{ filter: `drop-shadow(0 0 6px ${c})` }} />
          </svg>
        </div>
      ))}
    </div>
  );
};

// 신호 + 영상 → AI → 자세
const AiTrain: React.FC<{ f: number; on: number; noCam: number }> = ({ f, on, noCam }) => {
  const nodes: React.ReactNode[] = [];
  const cols = [4, 6, 6, 4], x0 = 330, dx = 140;
  cols.forEach((n, c) => {
    for (let i = 0; i < n; i++) {
      const x = x0 + c * dx, y = 1000 + (i - (n - 1) / 2) * 62;
      if (c < cols.length - 1) {
        const m = cols[c + 1];
        for (let j = 0; j < m; j++) {
          const y2 = 1000 + (j - (m - 1) / 2) * 62;
          const pulse = 0.25 + 0.75 * Math.max(0, Math.sin(f / 5 - c * 1.2 - i * 0.7 - j * 0.3));
          nodes.push(<line key={`l${c}${i}${j}`} x1={x} y1={y} x2={x + dx} y2={y2} stroke={CY} strokeWidth={1.6} opacity={0.15 + 0.35 * pulse} />);
        }
      }
      nodes.push(<circle key={`n${c}${i}`} cx={x} cy={y} r={14} fill="#0b1018" stroke={CY} strokeWidth={3} />);
    }
  });
  return (
    <div style={{ position: "absolute", inset: 0, opacity: on }}>
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        {nodes}
        <text x={x0 + 1.5 * dx} y={1270} textAnchor="middle" fontFamily={SANS} fontWeight={900} fontSize={54} fill="#fff">인공지능</text>
      </svg>
      {/* 입력: 와이파이 신호 (위), 같은 순간 영상 (아래 — 학습 때만) */}
      <div style={{ position: "absolute", left: SAFE, top: 640, width: 300, padding: "14px 18px", boxSizing: "border-box", borderRadius: 12, background: "rgba(10,14,20,0.86)", border: `2px solid ${CY}` }}>
        <div style={{ fontFamily: SANS, fontWeight: 800, fontSize: 34, color: CY }}>와이파이 신호</div>
      </div>
      <div style={{ position: "absolute", left: SAFE, top: 1340, width: 300, padding: "14px 18px", boxSizing: "border-box", borderRadius: 12, background: "rgba(10,14,20,0.86)",
        border: `2px solid ${noCam > 0.5 ? "#ff4a4a" : "#ffd84a"}`, opacity: 1 - 0.45 * noCam }}>
        <div style={{ fontFamily: SANS, fontWeight: 800, fontSize: 34, color: noCam > 0.5 ? "#ff4a4a" : "#ffd84a", textDecoration: noCam > 0.5 ? "line-through" : "none" }}>같은 순간 영상</div>
      </div>
      <div style={{ position: "absolute", right: SAFE, top: 960, padding: "14px 22px", borderRadius: 12, background: "rgba(10,14,20,0.86)", border: "2px solid #7dffa8" }}>
        <div style={{ fontFamily: SANS, fontWeight: 800, fontSize: 34, color: "#7dffa8" }}>자세</div>
      </div>
    </div>
  );
};

// 학습한 방 ✓ / 처음 보는 방 ✗
const Rooms: React.FC<{ on: number; second: number }> = ({ on, second }) => (
  <div style={{ position: "absolute", left: SAFE, width: W - 2 * SAFE, top: 640, display: "flex", flexDirection: "column", gap: 40, opacity: on }}>
    {[{ t: "학습한 방", ok: true, o: 1 }, { t: "처음 보는 방", ok: false, o: second }].map((r, k) => (
      <div key={k} style={{ height: 300, borderRadius: 18, background: "rgba(12,16,22,0.88)", border: `3px solid ${r.ok ? "#7dffa8" : "#ff4a4a"}`, position: "relative", opacity: r.o,
        transform: `translateY(${(1 - r.o) * 40}px)` }}>
        <svg width={W - 2 * SAFE} height={300} style={{ position: "absolute", inset: 0 }}>
          {/* 방 평면도: 가구 배치 */}
          {(r.ok ? [[60, 60, 200, 80], [420, 170, 160, 70], [300, 40, 60, 60]] : [[480, 60, 120, 140], [70, 190, 260, 60], [200, 70, 90, 60]]).map(([x, y, w, h], i) => (
            <rect key={i} x={x} y={y} width={w} height={h} rx={10} fill="#2a3442" />
          ))}
        </svg>
        <div style={{ position: "absolute", left: 30, bottom: 24, fontFamily: SANS, fontWeight: 900, fontSize: 52, color: "#fff" }}>{r.t}</div>
        <div style={{ position: "absolute", right: 34, bottom: 10, fontFamily: SANS, fontWeight: 900, fontSize: 110, color: r.ok ? "#7dffa8" : "#ff4a4a", lineHeight: 1 }}>{r.ok ? "✓" : "✗"}</div>
      </div>
    ))}
  </div>
);

// 표준 규격 카드 + 쓰임새
const Standard: React.FC<{ on: number; uses: number }> = ({ on, uses }) => (
  <>
    <Tilt rx={8} ry={10} on={on}>
      <div style={{ position: "absolute", left: SAFE, width: W - 2 * SAFE, top: 600, padding: "44px 46px", boxSizing: "border-box", borderRadius: 16, background: "rgba(12,18,28,0.92)",
        border: `2px solid ${CY}66`, boxShadow: "0 50px 100px rgba(0,0,0,0.6)" }}>
        <div style={{ fontFamily: MONO, fontSize: 30, color: T.dim2 }}>무선랜 표준 · 작업 중</div>
        <div style={{ fontFamily: MONO, fontWeight: 800, fontSize: 92, color: CY, marginTop: 12 }}>802.11bf</div>
        <div style={{ fontFamily: SANS, fontWeight: 800, fontSize: 46, color: "#fff", marginTop: 12 }}>와이파이로 '감지'하기</div>
      </div>
    </Tilt>
    <div style={{ position: "absolute", left: SAFE, width: W - 2 * SAFE, top: 1120, display: "flex", justifyContent: "center", gap: 26 }}>
      {["어르신 돌봄", "집 보안"].map((u, k) => (
        <div key={k} style={{ padding: "20px 34px", borderRadius: 60, background: "#f4f1ea", fontFamily: SANS, fontWeight: 900, fontSize: 48, color: "#16181c",
          transform: `scale(${sp(uses, k * 6)})`, opacity: clamp01(uses / 6) }}>{u}</div>
      ))}
    </div>
  </>
);

// 끝 질문: 지킴이 vs 엿보기
const Guard: React.FC<{ f: number; on: number; b: number }> = ({ f, on, b }) => (
  <div style={{ position: "absolute", left: SAFE, width: W - 2 * SAFE, top: 1180, display: "flex", justifyContent: "space-between", alignItems: "center", opacity: on }}>
    {[{ t: "지켜 준다", c: "#7dffa8", d: "M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z" }, { t: "엿본다", c: "#ff4a4a", d: "M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12z M12 9a3 3 0 1 0 0 6 3 3 0 0 0 0-6z" }].map((o, k) => (
      <div key={k} style={{ width: 340, textAlign: "center", transform: `scale(${k === 0 ? sp(f, 0) : b})` }}>
        <svg width={150} height={150} viewBox="0 0 24 24" fill="none" stroke={o.c} strokeWidth={1.6} strokeLinejoin="round"><path d={o.d} /></svg>
        <div style={{ fontFamily: SANS, fontWeight: 900, fontSize: 58, color: o.c, marginTop: 10 }}>{o.t}</div>
      </div>
    ))}
    <div style={{ position: "absolute", left: "50%", top: 40, transform: "translateX(-50%)", fontFamily: SANS, fontWeight: 900, fontSize: 120, color: "#fff", opacity: 0.85 }}>?</div>
  </div>
);

export const E20261212wifi: React.FC<FilmProps> = (P) => {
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
    open: [0, 1], paper: [2, 2], wave: [3, 5], ant: [6, 7], ai: [8, 9], pose: [10, 12], q: [13, 14], limit: [15, 16], std: [17, 18], sum: [19, 19], end: [20, 20],
  } as const;
  type K = keyof typeof SC;
  const scene = (k: K) => inLine(SC[k][0], SC[k][1]);
  const local = (k: K) => f - at(SC[k][0]);
  const len = (k: K) => fr((SC[k][1] + 1 < n ? s(SC[k][1] + 1) : tm.duration) - s(SC[k][0]));
  const cuts = [...(Object.keys(SC) as K[]).map((k) => at(SC[k][0])), at(1)].filter((x) => x > 0);
  const look = (P.style as Look) || "select";
  // 핵심 단어(자막의 *) 마다 화면이 살짝 툭 다가옴 → 2~3초마다 변화
  const keyTs = React.useMemo(() => tm.lines.flatMap((l) => l.words.filter((w) => w.key).map((w) => w.t0)), [tm]);
  const punch = 1 + keyTs.reduce((acc, k0) => (t >= k0 && t < k0 + 0.6 ? Math.max(acc, 0.035 * Math.exp(-(t - k0) / 0.16)) : acc), 0);
  // 장면 안에서 천천히 다가감 (정지 화면 느낌 없애기)
  const sceneStart = [...cuts, 0].filter((c) => c <= f).reduce((a, b) => Math.max(a, b), 0);
  const drift = 1 + 0.045 * ease((f - sceneStart) / 150);
  const shade = <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(6,9,14,0.78) 0%, transparent 25%, transparent 70%, rgba(6,9,14,0.82) 100%)" }} />;

  return (
    <FilmStyle look={look}>
      <AbsoluteFill style={{ background: T.bg, fontFamily: SANS }}>
        <Backdrop hue="#142a44" />
        <div style={{ position: "absolute", inset: 0, transform: `scale(${(punch * drift).toFixed(4)})`, transformOrigin: "50% 48%" }}>

        {/* 1. 카메라 없는 방 (0초부터) → 둘째 줄: 결과(와이파이가 본 색칠된 몸)를 먼저 보여 줌 */}
        {t < s(2) - 0.05 && (() => {
          const two = t >= s(1) - 0.05;
          if (!two) {
            const k = Math.min(150, f);
            const r = pick(anc.room?.a_router, k) || [200, 900];
            return (
              <>
                <Shot id="room" shots={P.shots} from={0} local={k} dur={0} />
                <Ripples x={r[0]} y={r[1]} f={f} on={0.5} max={900} />
                {shade}
                <NoCam on={sp(f, 4)} />
              </>
            );
          }
          const l1 = f - at(1);
          const k = Math.min(299, 200 + l1);
          const p1 = pick(anc.pose?.a_p1, k) || [540, 1000];
          return (
            <>
              <Shot id="pose" shots={P.shots} from={0} local={k} dur={0} />
              {shade}
              <MonoTag ax={p1[0]} ay={p1[1]} x={SAFE} y={1380} text="WIFI VIEW" sub="와이파이가 본 사람" on={sp(f, fr(wordT(1, "자세")) - 4)} />
            </>
          );
        })()}

        {/* 2. 카네기멜런대 논문 */}
        {scene("paper") && <PaperCard on={sp(f, at(2))} />}

        {/* 3. 전파가 튕김 → 몸이 움직이면 신호가 바뀜 */}
        {scene("wave") && (() => {
          const l = local("wave");
          const k = Math.min(299, 150 + l * (150 / Math.max(1, len("wave"))));
          const r = pick(anc.room?.a_router, k) || [200, 900], wl = pick(anc.room?.a_wall, k) || [800, 700], pr = pick(anc.room?.a_person, k) || [600, 1000];
          const bounce = t >= s(4) - 0.05;
          const moveOn = t >= s(5) - 0.05;
          const u = ((f % 60) / 60);
          return (
            <>
              <Shot id="room" shots={P.shots} from={0} local={k} dur={0} />
              <Ripples x={r[0]} y={r[1]} f={f} on={0.8} max={1100} />
              {shade}
              {bounce && (
                <svg width={W} height={H} style={{ position: "absolute", inset: 0, opacity: sp(f, at(4)) }}>
                  <path d={`M${r[0]},${r[1]} L${wl[0]},${wl[1]} L${pr[0]},${pr[1] - 120}`} fill="none" stroke={CY} strokeWidth={5} strokeDasharray="18 14" strokeDashoffset={-f * 3} style={{ filter: `drop-shadow(0 0 8px ${CY})` }} />
                  <circle cx={lerp(r[0], wl[0], Math.min(1, u * 2))} cy={lerp(r[1], wl[1], Math.min(1, u * 2))} r={u < 0.5 ? 12 : 0} fill="#fff" />
                  <circle cx={lerp(wl[0], pr[0], Math.max(0, u * 2 - 1))} cy={lerp(wl[1], pr[1] - 120, Math.max(0, u * 2 - 1))} r={u >= 0.5 ? 12 : 0} fill="#fff" />
                </svg>
              )}
              {moveOn && <SignalPanel f={f} on={sp(f, at(5))} move={0.3 + 0.7 * (0.5 + 0.5 * Math.sin(f / 8))} y={1260} two={false} />}
            </>
          );
        })()}

        {/* 4. 수신 안테나 3개 → 세기·위상 */}
        {scene("ant") && (() => {
          const l = local("ant");
          const k = Math.min(239, l * (240 / Math.max(1, len("ant"))));
          const tips = [0, 1, 2].map((i) => pick(anc.antenna?.[`a_tip${i}`], k) || [300 + i * 240, 700]);
          const two = t >= s(7) - 0.05;
          return (
            <>
              <Shot id="antenna" shots={P.shots} from={0} local={k} dur={0} />
              {tips.map((p, i) => <Ripples key={i} x={p[0]} y={p[1]} f={f + i * 16} on={0.85} dir="in" max={260} n={3} />)}
              {shade}
              {!two && <MonoTag ax={tips[1][0]} ay={tips[1][1]} x={SAFE} y={1360} text="RX × 3" sub="수신 안테나 세 개" on={sp(f, fr(wordT(6, "안테나")) - 4)} />}
              {two && <SignalPanel f={f} on={sp(f, at(7))} move={0.8} y={1150} />}
            </>
          );
        })()}

        {/* 5. 신호 + 같은 순간 영상 → 인공지능 → 자세 (배운 뒤엔 영상 없이) */}
        {scene("ai") && <AiTrain f={f} on={sp(f, at(8))} noCam={t >= wordT(9, "카메라") - 0.2 ? 1 : 0} />}

        {/* 6. 24개 부위로 그린 몸 → 여러 사람 → 성능 */}
        {scene("pose") && (() => {
          const l = local("pose");
          // 10줄(24개 부위): 점이 모여 몸이 됨 60→185 / 11줄부터(여러 사람): 두 사람이 더 나타나는 185→299
          const d10 = Math.max(1, at(11) - at(10)), rest = Math.max(1, len("pose") - d10);
          const k = l < d10 ? 60 + 125 * (l / d10) : Math.min(299, 185 + 114 * ((l - d10) / rest));
          const p1 = pick(anc.pose?.a_p1, k) || [540, 1000];
          const multi = t >= s(11) - 0.05, perf = t >= s(12) - 0.05;
          return (
            <>
              <Shot id="pose" shots={P.shots} from={0} local={k} dur={0} />
              {shade}
              {!multi && <MonoTag ax={p1[0]} ay={p1[1]} x={SAFE} y={1380} text="24 PARTS" sub="몸을 24개 부위로" on={sp(f, fr(wordT(10, "24")) - 4)} />}
              {multi && !perf && <CounterBox x={540} y={1460} text="여러 사람 · 각자 자세" on={sp(f, at(11) + 4)} size={64} color={CY} />}
              {perf && <CounterBox x={540} y={1460} text="≈ 카메라 방식 수준" on={sp(f, at(12) + 4)} size={70} color="#ffd84a" />}
            </>
          );
        })()}

        {/* 7. 우리 집 공유기도? → 아직은 아님 */}
        {scene("q") && (() => {
          const l = local("q");
          const k = Math.min(299, 200 + l * 0.6);
          const r = pick(anc.room?.a_router, k) || [200, 900];
          const no = t >= s(14) - 0.05;
          return (
            <>
              <Shot id="room" shots={P.shots} from={0} local={k} dur={0} style={{ filter: no ? "brightness(0.55)" : "none" }} />
              <Ripples x={r[0]} y={r[1]} f={f} on={no ? 0.3 : 0.9} max={900} color={no ? "#8899aa" : CY} />
              {shade}
              {!no && <MonoTag ax={r[0]} ay={r[1]} x={r[0] + 60} y={r[1] + 330} text="우리 집 공유기" sub="지금 나를 보고 있나?" on={sp(f, at(13) + 6)} />}
              {no && (
                <div style={{ position: "absolute", left: 0, right: 0, top: 860, display: "flex", justifyContent: "center" }}>
                  <div style={{ padding: "26px 54px", borderRadius: 18, background: "#7dffa8", fontFamily: SANS, fontWeight: 900, fontSize: 110, color: "#0b0e14",
                    transform: `rotate(-3deg) scale(${sp(f, at(14))})`, boxShadow: "0 30px 70px rgba(0,0,0,0.6)" }}>아직은 NO</div>
                </div>
              )}
            </>
          );
        })()}

        {/* 8. 같은 방에서만 */}
        {scene("limit") && <Rooms on={sp(f, at(15))} second={t >= s(16) - 0.05 ? sp(f, at(16)) : 0} />}

        {/* 9. 표준 규격 + 쓰임새 */}
        {scene("std") && <Standard on={sp(f, at(17))} uses={t >= s(18) - 0.05 ? f - at(18) : -100} />}

        {/* 10. 정리: 연결 → 감지 */}
        {scene("sum") && (() => {
          const l = local("sum");
          const k = Math.min(299, 230 + l * 0.5);
          return (
            <>
              <Shot id="pose" shots={P.shots} from={0} local={k} dur={0} />
              {shade}
              <div style={{ position: "absolute", left: SAFE, width: W - 2 * SAFE, top: 1420, display: "flex", justifyContent: "center", alignItems: "center", gap: 24 }}>
                <div style={{ padding: "16px 30px", borderRadius: 14, background: "rgba(10,14,20,0.86)", border: "2px solid #ffffff44", fontFamily: SANS, fontWeight: 800, fontSize: 50, color: T.dim2 }}>연결</div>
                <div style={{ fontFamily: SANS, fontWeight: 900, fontSize: 60, color: CY }}>→</div>
                <div style={{ padding: "16px 30px", borderRadius: 14, background: CY, fontFamily: SANS, fontWeight: 900, fontSize: 50, color: "#0b0e14",
                  transform: `scale(${sp(f, fr(wordT(19, "감지")) - 4)})` }}>감지</div>
              </div>
            </>
          );
        })()}

        {/* 11. 끝 질문 → 첫 화면으로 되돌아감 (쇼츠 반복 재생이 자연스럽게 이어지도록) */}
        {scene("end") && (() => {
          const l = local("end");
          const total = Math.max(1, fr(tm.duration + 1.2) - at(20));
          const k = Math.max(0, Math.round(150 * (1 - ease(l / total))));
          const tailOut = 1 - clamp01((t - (L(tm, 20).end + 0.25)) / 0.4);
          return (
            <>
              <Shot id="room" shots={P.shots} from={0} local={k} dur={0} style={{ filter: `brightness(${lerp(1, 0.6, tailOut)})` }} />
              {shade}
              <Guard f={f - at(20)} on={sp(f, at(20)) * tailOut} b={sp(f, fr(wordT(20, "엿보")) - 4)} />
            </>
          );
        })()}

        </div>
        {cuts.map((c) => <LightSweep key={c} at={c - 4} dur={12} />)}
        <Captions tm={tm} />
        <Grain o={0.06} />
        {P.audio ? <Audio src={staticFile(P.audio)} /> : null}
      </AbsoluteFill>
    </FilmStyle>
  );
};

// 썸네일: 색칠된 몸(와이파이가 본 사람) + 큰 글씨
export const ThumbWifi: React.FC<FilmProps> = (P) => {
  const en = P.lang === "en";
  const k = Math.min(Math.max(0, (P.shots.pose?.n || 1) - 1), 170);
  const stroke = (c: string, w: number) => ({ WebkitTextStroke: `${w}px ${c}`, paintOrder: "stroke fill" as any });
  return (
    <AbsoluteFill style={{ background: T.bg, fontFamily: SANS }}>
      <Shot id="pose" shots={P.shots} from={0} local={k} dur={0} style={{ transform: "scale(1.25)", transformOrigin: "540px 1150px" }} />
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(6,9,14,0.75) 0%, transparent 38%, transparent 72%, rgba(6,9,14,0.6) 100%)" }} />
      <Ripples x={540} y={1050} f={20} on={0.8} max={700} />
      <div style={{ position: "absolute", left: SAFE - 20, width: W - 2 * SAFE + 40, top: 150, textAlign: "center", lineHeight: 1.08 }}>
        <div style={{ fontSize: en ? 100 : 118, fontWeight: 900, color: "#fff", letterSpacing: -2, ...stroke("#000", 14), textShadow: "0 10px 30px rgba(0,0,0,0.7)" }}>{en ? "THE ROUTER" : "공유기가"}</div>
        <div style={{ fontSize: en ? 104 : 138, fontWeight: 900, color: CY, letterSpacing: -3, ...stroke("#000", 16), textShadow: "0 10px 30px rgba(0,0,0,0.7)" }}>{en ? "BECAME A CAMERA" : "카메라가 됐다"}</div>
      </div>
      <div style={{ position: "absolute", left: 0, right: 0, top: 1600, display: "flex", justifyContent: "center" }}>
        <div style={{ padding: "18px 40px", borderRadius: 18, background: "#ff3b3b", fontSize: en ? 52 : 58, fontWeight: 900, color: "#fff", transform: "rotate(-2deg)", boxShadow: "0 18px 40px rgba(0,0,0,0.55)" }}>{en ? "no camera needed" : "카메라 없이 자세 인식"}</div>
      </div>
    </AbsoluteFill>
  );
};
