// 2026-12-11 노이즈캔슬링 편: 이 편만의 구성.
import React from "react";
import { AbsoluteFill, Audio, Img, Sequence, interpolate, staticFile, useCurrentFrame } from "remotion";
import {
  Backdrop, Captions, CounterBox, EnvBars, FilmProps, FPS, Grain, H, IconAngle, IconSpeaker, IconTimer, L, LightSweep, MONO, MonoTag,
  Progress, SANS, SAFE, Shot, Spark, StepPill, Stopwatch, T, W, clamp01, eo, ease, fr, lerp, sp, textW, wavePath,
} from "./kit";

// 분해도 이미지를 화면 가운데 영역에 맞춰 줄임 (라벨 좌표도 같은 변환)
const EX = { s: 0.84, cx: 540, cy: 960, dy: -10 };
const exXY = (p?: number[]) => (p ? [EX.cx + (p[0] - EX.cx) * EX.s, EX.cy + (p[1] - EX.cy) * EX.s + EX.dy] : [W / 2, H / 2]);

// 금색 소리 줄기: 화면 가장자리 → 이어폰 쪽으로 흐름 (dir=1), 이어폰 → 바깥 (dir=-1)
const SoundLines: React.FC<{ cx: number; cy: number; on: number; color?: string; dir?: number; n?: number; seed?: number }> = ({ cx, cy, on, color = T.gold, dir = 1, n = 14, seed = 1 }) => {
  const f = useCurrentFrame();
  const paths = Array.from({ length: n }).map((_, k) => {
    const a = (k / n) * Math.PI * 2 + seed * 0.37;
    const R = 900, r0 = 150;
    const x1 = cx + Math.cos(a) * R, y1 = cy + Math.sin(a) * R * 1.2;
    const x2 = cx + Math.cos(a) * r0, y2 = cy + Math.sin(a) * r0;
    const bend = 140 * Math.sin(k * 1.7 + seed);
    const mx = (x1 + x2) / 2 + Math.cos(a + Math.PI / 2) * bend, my = (y1 + y2) / 2 + Math.sin(a + Math.PI / 2) * bend;
    const amp = 10 + (k % 3) * 6;
    let d = "";
    for (let i = 0; i <= 60; i++) {
      const u = i / 60;
      const bx = (1 - u) * (1 - u) * x1 + 2 * (1 - u) * u * mx + u * u * x2;
      const by = (1 - u) * (1 - u) * y1 + 2 * (1 - u) * u * my + u * u * y2;
      const w = Math.sin(u * 40 + k) * amp * (1 - u);
      d += (i ? "L" : "M") + (bx + Math.cos(a + Math.PI / 2) * w).toFixed(1) + "," + (by + Math.sin(a + Math.PI / 2) * w).toFixed(1);
    }
    return <path key={k} d={d} fill="none" stroke={color} strokeWidth={2.2} strokeLinecap="round" opacity={0.75}
      strokeDasharray="90 140" strokeDashoffset={dir * -f * 9 + k * 37} />;
  });
  return <svg width={W} height={H} style={{ position: "absolute", inset: 0, opacity: on, filter: `drop-shadow(0 0 8px ${color})` }}>{paths}</svg>;
};

// 3D 로 기울어진 편집 타임라인 (소음·반대 소리·합친 소리 줄)
type Track = { name: string; fn: (x: number) => number; color: string; on?: number };
const TimelinePanel: React.FC<{ f: number; tracks: Track[]; tilt?: number; words?: { t: number; text: string }[]; t: number; label?: string; footer?: string;
  region?: { a: number; b: number; text: string; on: number }; on: number }> = ({ f, tracks, tilt = 1, words = [], t, label, footer, region, on }) => {
  const w = 1240, rowH = 170, x0 = (W - w) / 2;
  const rx = lerp(0, 24, tilt), rz = lerp(0, -5, tilt);
  const pxs = 260; // 1초 = 260px
  return (
    <div style={{ position: "absolute", left: x0, top: 560, width: w, height: 900, perspective: 1600, opacity: on }}>
      <div style={{ position: "absolute", inset: 0, transform: `rotateX(${rx}deg) rotateZ(${rz}deg) translateY(${(1 - on) * 60}px)`, transformStyle: "preserve-3d" }}>
        {label && <div style={{ position: "absolute", left: 150, top: -70, fontFamily: MONO, fontSize: 24, color: T.dim2, letterSpacing: 3 }}>{label}</div>}
        {tracks.map((tr, k) => (
          <div key={k} style={{ position: "absolute", left: 0, top: k * rowH, width: w, height: rowH - 18, opacity: tr.on ?? 1 }}>
            <div style={{ position: "absolute", left: 150, top: 8, fontFamily: MONO, fontSize: 24, color: tr.color, letterSpacing: 3 }}>{tr.name}</div>
            <div style={{ position: "absolute", left: 140, right: 0, top: 0, bottom: 0, borderTop: `1px solid ${T.line}` }} />
            <svg width={w} height={rowH} style={{ position: "absolute", left: 0, top: 6 }}>
              <path d={wavePath(w, rowH - 30, (u) => tr.fn(u + t * 0.35))} fill="none" stroke={tr.color} strokeWidth={4} strokeLinejoin="round"
                style={{ filter: `drop-shadow(0 0 6px ${tr.color}aa)` }} transform="translate(0,12)" />
            </svg>
          </div>
        ))}
        {region && region.on > 0.01 && (
          <div style={{ position: "absolute", left: w / 2 + region.a * pxs, width: (region.b - region.a) * pxs, top: -30, height: tracks.length * rowH + 20,
            border: `2.5px solid ${T.gold2}`, background: "rgba(242,210,122,0.10)", borderRadius: 10, opacity: region.on }}>
            <div style={{ position: "absolute", left: 10, top: -42, fontFamily: MONO, fontSize: 24, color: T.gold2, whiteSpace: "nowrap", letterSpacing: 2 }}>{region.text}</div>
          </div>
        )}
        {/* 단어 줄 */}
        <div style={{ position: "absolute", left: 0, top: tracks.length * rowH + 10, width: w, height: 90 }}>
          <div style={{ position: "absolute", left: 150, top: 0, fontFamily: MONO, fontSize: 22, color: T.dim, letterSpacing: 3 }}>WORDS</div>
          <svg width={w} height={90} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
            {words.map((wd, i) => {
              const x = w / 2 + (wd.t - t) * pxs;
              if (x < 150 || x > w - 40) return null;
              const now = Math.abs(wd.t - t) < 0.18;
              return <text key={i} x={x} y={58} fontFamily={SANS} fontSize={now ? 34 : 26} fontWeight={now ? 800 : 500} fill={now ? "#fff" : "#ffffff66"}>{wd.text}</text>;
            })}
          </svg>
        </div>
        {footer && <div style={{ position: "absolute", left: 150, top: tracks.length * rowH + 100, fontFamily: MONO, fontSize: 22, color: T.dim2, letterSpacing: 3 }}>{footer}</div>}
        {/* 재생선 + 불꽃 */}
        <div style={{ position: "absolute", left: w / 2 - 1, top: -40, width: 2, height: tracks.length * rowH + 110, background: "#ffffffd0" }} />
        <Spark x={w / 2} y={-52} f={f} s={0.9} />
        <div style={{ position: "absolute", left: w / 2 + 12, top: tracks.length * rowH - 12, fontFamily: MONO, fontSize: 20, color: T.dim2 }}>{t.toFixed(2)} s</div>
      </div>
    </div>
  );
};

const noise = (u: number) => 0.55 * Math.sin(u * 22) + 0.25 * Math.sin(u * 53 + 1) + 0.12 * Math.sin(u * 131 + 2);

export const E20261211anc: React.FC<FilmProps> = (P) => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const tm = P.timing;
  const s = (i: number) => L(tm, i).start;
  const e = (i: number) => Math.min(L(tm, i).end, L(tm, Math.min(i + 1, tm.lines.length - 1)).start + 0.2);
  const at = (i: number) => fr(s(i));
  const inLine = (a: number, b: number) => t >= s(a) - 0.05 && (b + 1 >= tm.lines.length ? true : t < s(b + 1) - 0.05);
  const words = tm.lines.flatMap((l) => l.words.map((w) => ({ t: w.t0, text: w.text })));
  const anc = P.anchors.explode || {};
  const A = (nm: string, k: number) => exXY(anc["a_" + nm]?.[Math.max(0, Math.min((anc["a_" + nm]?.length || 1) - 1, k))]);

  // 장면 경계 (줄 번호)
  const SC = {
    hero: [0, 1], subway: [2, 2], explode: [3, 6], cancel: [7, 9], speed: [10, 12], chip: [13, 13], late: [14, 14],
    phase: [15, 15], imic: [16, 16], freq: [17, 18], tip: [19, 19], end: [20, 20],
  } as const;
  const scene = (k: keyof typeof SC) => inLine(SC[k][0], SC[k][1]);
  const local = (k: keyof typeof SC) => f - at(SC[k][0]);
  const cuts = Object.values(SC).map(([a]) => at(a)).filter((x) => x > 0);

  return (
    <AbsoluteFill style={{ background: T.bg, fontFamily: SANS }}>
      <Backdrop hue={scene("chip") ? "#2a2214" : "#1b2a4a"} />

      {/* 1. 주인공 이어폰 + 소리 줄기 */}
      {scene("hero") && (
        <>
          <SoundLines cx={540} cy={930} on={clamp01(local("hero") / 20)} />
          <SoundLines cx={540} cy={930} on={clamp01((f - at(1)) / 12)} color={T.cool} dir={-1} n={10} seed={4} />
          <Shot id="hero" shots={P.shots} from={0} to={180} local={local("hero")} dur={0} style={{ transform: `scale(${1.08 - 0.04 * clamp01(local("hero") / 160)})` }} />
          {t >= s(1) - 0.05 && <CounterBox x={540} y={1430} text="+1 소리" icon={<IconSpeaker s={76} />} on={sp(f, at(1) + 4)} size={80} />}
        </>
      )}

      {/* 2. 지하철 107dB */}
      {scene("subway") && (() => {
        const l = local("subway");
        const v = 40 + 67 * eo(l / 60);
        return (
          <>
            <div style={{ position: "absolute", left: 0, top: 700, width: W, height: 420, opacity: clamp01(l / 10) }}>
              <EnvBars env={Array.from({ length: 4000 }).map((_, k) => 0.35 + 0.55 * Math.abs(Math.sin(k * 0.9) * Math.cos(k * 0.31)))} f={f} w={W} h={420} pxPerFrame={7} gain={1.1} />
            </div>
            <Stopwatch x={540} y={1330} r={150} p={(v - 40) / 80} unit="dB" on={sp(f, at(2) + 8)} />
            <CounterBox x={540} y={420} text={`${v.toFixed(0)}dB`} icon={<IconSpeaker s={84} />} on={sp(f, at(2))} />
            <div style={{ position: "absolute", left: SAFE, width: W - 2 * SAFE, top: 1600, textAlign: "center", fontFamily: MONO, fontSize: 25, color: T.dim2, opacity: sp(f, at(2) + 20) }}>
              subway.line5 · 주행 중 실측 (언론 측정)
            </div>
          </>
        );
      })()}

      {/* 3. 분해도 + ①②③ 단계 */}
      {scene("explode") && (() => {
        const l = local("explode");
        const k = t < s(4) ? -1 : t < s(5) ? 0 : t < s(6) ? 1 : 2;
        const parts = [["omic", "mic.outer", "바깥 마이크 · 소음을 먼저 듣기"], ["dsp", "dsp.chip", "소음 처리 칩 · 파형 뒤집기"], ["driver", "driver", "스피커 · 반대 소리 재생"]];
        const [ax, ay] = k >= 0 ? A(parts[k][0], l) : [540, 960];
        const segStart = k >= 0 ? s(4 + k) : s(3);
        const segEnd = k >= 0 ? s(5 + k) : s(4);
        const fill = clamp01((t - segStart) / (segEnd - segStart));
        const dim = k >= 0 ? sp(f, at(4 + k) - 4) : 0;
        return (
          <>
            <Shot id="explode" shots={P.shots} from={0} to={404} local={l} dur={0} style={{ transform: `translateY(${EX.dy}px) scale(${EX.s})`, transformOrigin: `${EX.cx}px ${EX.cy}px` }} />
            {k >= 0 && <AbsoluteFill style={{ background: `radial-gradient(circle at ${ax - 60}px ${ay}px, transparent 120px, rgba(11,14,20,${0.62 * dim}) 260px)` }} />}
            {k >= 0 && <MonoTag ax={ax - 70} ay={ay} x={ax + 40 > 700 ? 700 : ax + 40} y={ay - 90} text={parts[k][1]} sub={parts[k][2].split(" · ")[1]} on={sp(f, at(4 + k) + 6)} />}
            {k >= 0 && <StepPill n={k + 1} title={parts[k][2].split(" · ")[0]} sub={`${parts[k][1]} · ${parts[k][2].split(" · ")[1]}`} on={sp(f, at(4 + k))} y={1470} />}
            <Progress k={Math.max(0, k)} n={3} fill={k < 0 ? 0 : fill} on={clamp01((t - s(3)) / 0.4)} />
            {[4, 5, 6].map((i) => <LightSweep key={i} at={at(i) - 6} />)}
          </>
        );
      })()}

      {/* 4. 상쇄 간섭: 소음 / 반대 / 합 */}
      {(scene("cancel") || scene("late")) && (() => {
        const late = scene("late");
        const l = late ? local("late") : local("cancel");
        const anti = late ? 1 : clamp01((t - s(7)) / 0.6);
        const sumK = late ? 1 : clamp01((t - s(8)) / 0.8);
        const shift = late ? 0.9 * eo((t - s(14)) / 1.5) : 0;
        const tracks: Track[] = [
          { name: "NOISE · 바깥 소음", fn: (u) => noise(u), color: T.gold },
          { name: "ANTI · 뒤집은 소리", fn: (u) => -noise(u + shift * 0.05), color: T.cool, on: anti },
          { name: "SUM · 귀에 들리는 소리", fn: (u) => (noise(u) - noise(u + shift * 0.05) * sumK + noise(u) * (1 - sumK)) * (late ? 1.6 : 1), color: "#ffffff", on: clamp01(sumK * 2) },
        ];
        return (
          <>
            <TimelinePanel f={f} t={t} tracks={tracks} words={words} on={sp(f, late ? at(14) : at(7))} tilt={late ? 0.6 : 1}
              label={late ? "PHASE SHIFT · 늦으면 어긋남" : "DESTRUCTIVE INTERFERENCE"} footer="48,000 SAMPLES PER SECOND" />
            {!late && <CounterBox x={540} y={1500} text="≈ 0" on={sp(f, at(8) + 10)} size={96} />}
            {!late && t >= s(9) && <div style={{ position: "absolute", left: SAFE, width: W - 2 * SAFE, top: 1680, textAlign: "center", fontFamily: MONO, fontSize: 26, color: T.gold2, opacity: sp(f, at(9)) }}>상쇄 간섭 · destructive interference</div>}
            {late && <CounterBox x={540} y={1500} text="SUM ↑" on={sp(f, at(14) + 30)} size={86} color="#ffb199" />}
          </>
        );
      })()}

      {/* 5. 속도: 스톱워치 · 마이크→고막 거리 · 수십 µs */}
      {scene("speed") && (() => {
        const l = local("speed");
        const fast = (f * 0.37) % 1;
        const showDist = t >= s(11) - 0.05;
        const u = clamp01((t - s(11)) / 2.2);
        return (
          <>
            <Stopwatch x={540} y={showDist ? 1260 : 900} r={showDist ? 170 : 260} p={fast} unit="µs" on={sp(f, at(10))} label={t >= s(12) ? "1 µs = 0.000001 s" : undefined} />
            {showDist && (
              <div style={{ position: "absolute", left: SAFE, top: 520, width: W - 2 * SAFE, height: 300, opacity: sp(f, at(11)) }}>
                <svg width={W - 2 * SAFE} height={300}>
                  <line x1={60} y1={150} x2={W - 2 * SAFE - 60} y2={150} stroke="#ffffff33" strokeWidth={3} strokeDasharray="10 10" />
                  <circle cx={60} cy={150} r={22} fill={T.gold} />
                  <circle cx={W - 2 * SAFE - 60} cy={150} r={22} fill="none" stroke="#fff" strokeWidth={4} />
                  <circle cx={lerp(60, W - 2 * SAFE - 60, u)} cy={150} r={14} fill={T.spark} style={{ filter: `drop-shadow(0 0 12px ${T.spark})` }} />
                  {[0.33, 0.66].map((q) => <circle key={q} cx={lerp(60, W - 2 * SAFE - 60, u)} cy={150} r={14 + 40 * ((f / 12 + q) % 1)} fill="none" stroke={T.spark} strokeWidth={2} opacity={1 - ((f / 12 + q) % 1)} />)}
                </svg>
                <div style={{ position: "absolute", left: 0, top: 200, fontFamily: MONO, fontSize: 28, color: T.gold2 }}>mic.outer</div>
                <div style={{ position: "absolute", right: 0, top: 200, fontFamily: MONO, fontSize: 28, color: "#fff" }}>eardrum</div>
                <div style={{ position: "absolute", left: 0, width: W - 2 * SAFE, top: 40, textAlign: "center", fontFamily: MONO, fontSize: 30, color: T.dim2 }}>≈ 3 cm ÷ 343 m/s</div>
              </div>
            )}
            {t >= s(12) - 0.05 && <CounterBox x={540} y={880} text="≈ 90µs" icon={<IconTimer s={78} />} on={sp(f, at(12))} size={100} />}
          </>
        );
      })()}

      {/* 6. 칩 초접사 + 50µs */}
      {scene("chip") && (() => {
        const l = local("chip");
        return (
          <>
            <Shot id="chip" shots={P.shots} from={0} to={119} local={l * (119 / Math.max(1, fr(s(14) - s(13))))} dur={0} />
            <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(11,14,20,0.75) 0%, transparent 28%, transparent 70%, rgba(11,14,20,0.8) 100%)" }} />
            <CounterBox x={540} y={1420} text="< 50µs" icon={<IconTimer s={84} />} on={sp(f, at(13) + 8)} />
            <MonoTag ax={470} ay={930} x={620} y={760} text="dsp.chip" sub="소음 처리 전용 회로" on={sp(f, at(13) + 20)} />
            <LightSweep at={at(13)} dur={20} />
          </>
        );
      })()}

      {/* 7. 위상 6° */}
      {scene("phase") && (() => {
        const l = local("phase");
        const r = 300, cx = 540, cy = 980;
        const wedge = 6 * eo(l / 30);
        const ticks = Array.from({ length: 72 }).map((_, k) => {
          const a = (k / 72) * Math.PI * 2 - Math.PI / 2, long = k % 6 === 0;
          return <line key={k} x1={cx + Math.cos(a) * r} y1={cy + Math.sin(a) * r} x2={cx + Math.cos(a) * (r - (long ? 36 : 18))} y2={cy + Math.sin(a) * (r - (long ? 36 : 18))} stroke={long ? "#fff" : "#ffffff55"} strokeWidth={long ? 3 : 1.5} />;
        });
        const a0 = -Math.PI / 2 - (wedge * Math.PI) / 180, a1 = -Math.PI / 2 + (wedge * Math.PI) / 180; // 실제 각도 그대로 (±6°)
        const arc = `M${cx},${cy} L${cx + Math.cos(a0) * (r - 40)},${cy + Math.sin(a0) * (r - 40)} A${r - 40},${r - 40} 0 0 1 ${cx + Math.cos(a1) * (r - 40)},${cy + Math.sin(a1) * (r - 40)} Z`;
        return (
          <>
            <svg width={W} height={H} style={{ position: "absolute", inset: 0, opacity: sp(f, at(15)) }}>
              <circle cx={cx} cy={cy} r={r + 20} fill="#ffffff06" stroke="#ffffff22" strokeWidth={2} />
              {ticks}
              <path d={arc} fill="rgba(242,210,122,0.25)" stroke={T.gold2} strokeWidth={3} />
              <line x1={cx} y1={cy} x2={cx + Math.cos(a1) * (r - 10)} y2={cy + Math.sin(a1) * (r - 10)} stroke={T.spark} strokeWidth={5} strokeLinecap="round" />
              <circle cx={cx} cy={cy} r={10} fill={T.spark} />
            </svg>
            <CounterBox x={540} y={1390} text="± 6°" icon={<IconAngle s={80} />} on={sp(f, at(15) + 10)} />
            <div style={{ position: "absolute", left: SAFE, width: W - 2 * SAFE, top: 1600, textAlign: "center", fontFamily: MONO, fontSize: 26, color: T.dim2, opacity: sp(f, at(15) + 24) }}>
              phase.error &lt; 6° → −20 dB
            </div>
          </>
        );
      })()}

      {/* 8·11. 분해도 다시: 안쪽 마이크 / 이어팁 */}
      {(scene("imic") || scene("tip")) && (() => {
        const isTip = scene("tip");
        const l = isTip ? local("tip") : local("imic");
        const from = isTip ? 300 : 250;
        const k = from + l;
        const nm = isTip ? "tip" : "imic";
        const [ax, ay] = A(nm, k);
        const on = sp(f, isTip ? at(19) : at(16));
        return (
          <>
            <Shot id="explode" shots={P.shots} from={from} to={404} local={l} dur={0} style={{ transform: `translateY(${EX.dy}px) scale(${EX.s})`, transformOrigin: `${EX.cx}px ${EX.cy}px` }} />
            <AbsoluteFill style={{ background: `radial-gradient(circle at ${ax - 60}px ${ay}px, transparent 130px, rgba(11,14,20,${0.62 * on}) 280px)` }} />
            <MonoTag ax={ax - 70} ay={ay} x={Math.min(700, ax + 40)} y={ay - 90} text={isTip ? "ear.tip" : "mic.inner"} sub={isTip ? "귀를 막아 높은 소리 차단" : "남은 소리를 다시 듣기"} on={sp(f, (isTip ? at(19) : at(16)) + 8)} />
            {!isTip && (
              <svg width={W} height={H} style={{ position: "absolute", inset: 0, opacity: on }}>
                <path d={`M${ax - 70 + 60},${ay + 30} C ${ax + 120},${ay + 160} ${ax - 260},${ay + 230} ${ax - 130},${ay + 40}`} fill="none" stroke={T.cool} strokeWidth={3}
                  strokeDasharray="12 10" strokeDashoffset={-f * 2} markerEnd="url(#ar)" />
                <defs><marker id="ar" markerWidth="10" markerHeight="10" refX="5" refY="5" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill={T.cool} /></marker></defs>
              </svg>
            )}
            <LightSweep at={isTip ? at(19) : at(16)} dur={18} />
          </>
        );
      })()}

      {/* 9. 낮은 소리 vs 높은 소리 */}
      {scene("freq") && (() => {
        const hi = t >= s(18) - 0.05;
        const lowF = (u: number) => Math.sin(u * 9);
        const highF = (u: number) => Math.sin(u * 70);
        const k1 = clamp01((t - s(17) - 0.6) / 1.0);
        const k2 = clamp01((t - s(18) - 0.6) / 1.0);
        const tracks: Track[] = [
          { name: "LOW · 웅웅 (100 Hz)", fn: (u) => lowF(u + t * 0.2) * (1 - 0.94 * k1), color: T.gold },
          { name: "HIGH · 목소리 (3 kHz)", fn: (u) => highF(u + t * 0.2) * (1 - 0.3 * k2), color: T.cool, on: hi ? 1 : 0.25 },
        ];
        return (
          <>
            <TimelinePanel f={f} t={t} tracks={tracks} words={words} on={sp(f, at(17))} tilt={0.8} label="ANC · 주파수별 효과" footer="~1 kHz 아래: 잘 지움 · 위: 어려움" />
            <CounterBox x={540} y={1500} text={hi ? "HIGH ✕" : "LOW ✓"} on={sp(f, hi ? at(18) + 12 : at(17) + 12)} size={86} color={hi ? "#ffb199" : "#b9f5c8"} />
          </>
        );
      })()}

      {/* 12. 끝: 주인공 이어폰, 소리 줄기가 조용해짐 */}
      {scene("end") && (() => {
        const l = local("end");
        return (
          <>
            <SoundLines cx={540} cy={930} on={1 - clamp01(l / 50)} />
            <Shot id="hero" shots={P.shots} from={185} to={359} local={l} dur={0} style={{ transform: `scale(${1.02 + 0.05 * clamp01(l / 150)})` }} />
            <CounterBox x={540} y={1430} text="소리 − 소리 = 0" on={sp(f, at(20) + 30)} size={66} />
          </>
        );
      })()}

      {/* 장면이 바뀔 때 짧은 빛 */}
      {cuts.map((c) => <LightSweep key={c} at={c - 4} dur={12} />)}
      <Captions tm={tm} />
      <Grain o={0.06} />
      {P.audio ? <Audio src={staticFile(P.audio)} /> : null}
    </AbsoluteFill>
  );
};
