// 2026-12-13 EUV 노광장비 편 ("1초에 5만 번 터뜨려 칩을 만든다"). 자막·라벨 세트 = pop (직전 하드디스크 편은 marker).
// 3D: blast(주석 방울 폭발, 300~599 슬로모션) machine(클린룸 장비) mirrors(거울 빛길→마스크→웨이퍼) fins(칩 속 트랜지스터).
// 회사 이름은 글씨로만, 로고·실제 장비 모양 없음.
import React from "react";
import { AbsoluteFill, Audio, staticFile, useCurrentFrame } from "remotion";
import {
  Backdrop, Captions, CommentCTA, CounterBox, FilmProps, FilmStyle, FPS, Grain, L, LightSweep, Look, MONO, MonoTag,
  SANS, SAFE, Shot, T, W, clamp01, ease, fr, lerp, sp,
} from "./kit";

const PUR = "#b98cff";
const ORG = "#ffb347";
const CY = "#6fd3ff";
const pick = (tr: number[][] | undefined, k: number) => (tr && tr.length ? tr[Math.max(0, Math.min(tr.length - 1, Math.round(k)))] : undefined);

const Card: React.FC<{ on: number; top?: number; children: React.ReactNode; border?: string }> = ({ on, top = 1150, children, border = PUR }) => (
  <div style={{ position: "absolute", left: SAFE + 20, width: W - 2 * SAFE - 40, top, opacity: on, transform: `translateY(${(1 - on) * 30}px) scale(${0.94 + 0.06 * on})` }}>
    <div style={{ borderRadius: 22, background: "rgba(10,8,18,0.9)", border: `3px solid ${border}`, padding: "30px 36px", textAlign: "center", boxShadow: "0 30px 70px rgba(0,0,0,0.55)" }}>{children}</div>
  </div>
);

// 온도 비교 막대: 태양 표면 vs 플라스마
const TempBars: React.FC<{ on: number }> = ({ on }) => {
  const g = ease(on);
  return (
    <Card on={on} top={1080}>
      {[["태양 표면", "약 5,500도", 0.08, ORG], ["주석 플라스마", "약 50만 도", 1, PUR]].map(([n, v, w, c], k) => (
        <div key={k} style={{ marginTop: k ? 26 : 0, textAlign: "left" }}>
          <div style={{ display: "flex", justifyContent: "space-between", fontFamily: SANS, fontWeight: 900, fontSize: 44, color: "#fff" }}>
            <span>{n as string}</span><span style={{ color: c as string }}>{v as string}</span>
          </div>
          <div style={{ height: 26, borderRadius: 13, background: "#ffffff14", marginTop: 10, overflow: "hidden" }}>
            <div style={{ width: `${Math.max(3, (w as number) * 100 * g)}%`, height: "100%", background: c as string, boxShadow: `0 0 20px ${c}` }} />
          </div>
        </div>
      ))}
    </Card>
  );
};

const Chips: React.FC<{ f: number; ts: number[]; items: string[]; top?: number; color?: string }> = ({ f, ts, items, top = 1240, color = PUR }) => (
  <div style={{ position: "absolute", left: SAFE, width: W - 2 * SAFE, top, display: "flex", justifyContent: "center", gap: 22, flexWrap: "wrap" }}>
    {items.map((t, k) => (
      <div key={k} style={{ padding: "18px 34px", borderRadius: 50, background: "rgba(10,8,18,0.9)", border: `3px solid ${color}`, fontFamily: SANS, fontWeight: 900, fontSize: 52, color: "#fff",
        transform: `scale(${sp(f, ts[k])})`, opacity: clamp01((f - ts[k]) / 4) }}>{t}</div>
    ))}
  </div>
);

// 운송 카드: 컨테이너 40개 + 화물기
const ShipCard: React.FC<{ f: number; on: number }> = ({ f, on }) => {
  const n = Math.min(40, Math.floor(clamp01(f / 50) * 40));
  return (
    <Card on={on} top={700} border={ORG}>
      <div style={{ display: "grid", gridTemplateColumns: "repeat(8, 1fr)", gap: 10, padding: "0 10px" }}>
        {Array.from({ length: 40 }).map((_, k) => (
          <div key={k} style={{ height: 34, borderRadius: 4, background: k < n ? (k % 3 ? "#d9822b" : "#3a7bd5") : "#ffffff12", border: "2px solid #00000055" }} />
        ))}
      </div>
      <div style={{ fontFamily: MONO, fontWeight: 800, fontSize: 64, color: "#fff", marginTop: 22 }}>× {n}</div>
      <svg width={420} height={120} viewBox="0 0 420 120" style={{ marginTop: 10, transform: `translateX(${(clamp01((f - 50) / 60) - 0.5) * 120}px)` }}>
        <path d="M20 70 L300 60 Q360 58 395 66 Q405 70 395 74 Q360 82 300 80 L20 76 Z" fill="#e8ecf2" />
        <path d="M170 64 L230 10 L262 10 L222 64 Z M170 76 L232 116 L262 116 L222 76 Z M30 68 L18 34 L44 34 L66 66 Z" fill="#c7cfda" />
      </svg>
      <div style={{ fontFamily: SANS, fontWeight: 900, fontSize: 48, color: ORG }}>화물기로 운송</div>
    </Card>
  );
};

export const E20261213euv: React.FC<FilmProps> = (P) => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const tm = P.timing;
  const n = tm.lines.length;
  const s = (i: number) => L(tm, i).start;
  const at = (i: number) => fr(s(i));
  const inLine = (a: number, b: number) => t >= s(a) - 0.05 && (b + 1 >= n ? true : t < s(b + 1) - 0.05);
  const anc = P.anchors || {};
  const wordT = (li: number, needle: string) => { const w = L(tm, li).words.find((x) => x.text.includes(needle)); return w ? w.t0 : s(li); };
  const wf = (li: number, needle: string) => fr(wordT(li, needle));
  const lineLen = (i: number) => fr((i + 1 < n ? s(i + 1) : tm.duration) - s(i));
  const SC = {
    open: [0, 0], chip: [1, 1], machine: [2, 3], asml: [4, 4], small: [5, 6], drops: [7, 7], slow: [8, 10], rep: [11, 11], mirrors: [12, 15], wafer: [16, 16], ship: [17, 17], sum: [18, 18], end: [19, 20],
  } as const;
  type K = keyof typeof SC;
  const scene = (k: K) => inLine(SC[k][0], SC[k][1]);
  const local = (k: K) => f - at(SC[k][0]);
  const len = (k: K) => fr((SC[k][1] + 1 < n ? s(SC[k][1] + 1) : tm.duration) - s(SC[k][0]));
  const span = (k: K, a: number, b: number) => a + (b - a) * clamp01(local(k) / Math.max(1, len(k)));
  const lspan = (i: number, a: number, b: number) => a + (b - a) * clamp01((f - at(i)) / Math.max(1, lineLen(i)));
  const cuts = (Object.keys(SC) as K[]).map((k) => at(SC[k][0])).filter((x) => x > 0);
  const look = (P.style as Look) || "pop";
  const keyTs = React.useMemo(() => tm.lines.flatMap((l) => l.words.filter((w) => w.key).map((w) => w.t0)), [tm]);
  const punch = 1; // 화면 전체 줌 금지 (울렁거림)
  void keyTs;
  const sceneStart = [...cuts, 0].filter((c) => c <= f).reduce((a, b) => Math.max(a, b), 0);
  const drift = 1; // 3D 카메라가 움직이므로 drift 끔
  void sceneStart;
  const shade = <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(5,4,10,0.8) 0%, transparent 25%, transparent 70%, rgba(5,4,10,0.82) 100%)" }} />;
  const dim = <AbsoluteFill style={{ background: "rgba(5,4,10,0.55)" }} />;
  const OPEN_K = 40; // 첫 화면 = 방울이 초점에 닿기 직전 (끝에서 여기로 돌아옴)
  const tin = (k: number) => pick(anc.blast?.a_focus, k) || [540, 960];

  return (
    <FilmStyle look={look}>
      <AbsoluteFill style={{ background: T.bg, fontFamily: SANS }}>
        <Backdrop hue="#1a1428" />
        <div style={{ position: "absolute", inset: 0, transform: `scale(${(punch * drift).toFixed(4)})`, transformOrigin: "50% 48%" }}>

        {/* 1. 0초: 방울이 터짐 (결과 먼저) */}
        {scene("open") && (() => {
          // 0~0.9초: 방울이 납작해지고 번쩍 / 0.9~2초: 초근접 슬로모션 폭발 / 그다음: 연속 폭발
          const k = f < 27 ? OPEN_K + f : f < 60 ? 400 + (f - 27) * 2.1 : Math.min(299, 100 + (f - 60) * 1.4);
          const hook = 1 - clamp01((t - 2.8) / 0.3);
          return (
            <>
              <Shot id="blast" shots={P.shots} from={0} local={k} dur={0} />
              {shade}
              {hook > 0 && (
                <div style={{ position: "absolute", left: SAFE, width: W - 2 * SAFE, top: 760, textAlign: "center", opacity: hook,
                  transform: `scale(${f < 3 ? 1 : 0.92 + 0.08 * sp(f, 0)})` }}>
                  <div style={{ fontFamily: SANS, fontWeight: 900, fontSize: 132, lineHeight: 1.05, color: "#fff", WebkitTextStroke: "12px #000", paintOrder: "stroke fill" as any,
                    textShadow: "0 12px 40px rgba(0,0,0,0.8)" }}>태양보다<br /><span style={{ color: PUR }}>뜨겁다</span></div>
                </div>
              )}
              <CounterBox x={540} y={1400} text="1초에 50,000번" on={f < 2 ? 1 : sp(f, 0)} size={88} color={PUR} />
            </>
          );
        })()}

        {/* 2. 당신 폰의 칩 */}
        {scene("chip") && (() => {
          const k = span("chip", 0, 100);
          const a = pick(anc.fins?.a_wire, k) || [600, 900];
          return (
            <>
              <Shot id="fins" shots={P.shots} from={0} local={k} dur={0} />
              {shade}
              <MonoTag ax={a[0]} ay={a[1]} x={SAFE} y={1400} text="CHIP" sub="당신 폰의 칩 속" on={sp(f, wf(1, "칩") - 4)} color={PUR} />
            </>
          );
        })()}

        {/* 3. 버스 크기·150톤 → 3천억 원 */}
        {scene("machine") && (() => {
          const k = span("machine", 0, 239);
          const price = t >= s(3) - 0.05;
          return (
            <>
              <Shot id="machine" shots={P.shots} from={0} local={k} dur={0} />
              {shade}
              {!price && <CounterBox x={540} y={1420} text="버스 크기 · 150톤" on={sp(f, wf(2, "버스") - 3)} size={80} color={ORG} />}
              {price && <CounterBox x={540} y={1420} text="약 3천억 원+" on={sp(f, wf(3, "3천억") - 3)} size={92} color={ORG} />}
            </>
          );
        })()}

        {/* 4. 만드는 곳은 세계에 딱 하나 */}
        {scene("asml") && (
          <>
            <Shot id="machine" shots={P.shots} from={0} local={span("asml", 239, 170)} dur={0} />
            {dim}
            <Card on={sp(f, at(4) + 4)} top={760}>
              <div style={{ fontFamily: MONO, fontSize: 34, color: T.dim2 }}>이 장비를 만드는 회사</div>
              <div style={{ fontFamily: SANS, fontWeight: 900, fontSize: 120, color: "#fff", margin: "10px 0" }}>딱 1곳</div>
              <div style={{ display: "inline-block", padding: "10px 30px", borderRadius: 12, background: PUR, fontFamily: SANS, fontWeight: 900, fontSize: 60, color: "#14101f",
                transform: `scale(${sp(f, wf(4, "ASML") - 4)})` }}>네덜란드 · ASML</div>
            </Card>
          </>
        )}

        {/* 5. 아주 작은 회로 → 13.5nm 극자외선 */}
        {scene("small") && (() => {
          const k = span("small", 100, 239);
          const g = pick(anc.fins?.a_gate, k) || [500, 1000];
          const nm = t >= s(6) - 0.05;
          return (
            <>
              <Shot id="fins" shots={P.shots} from={0} local={k} dur={0} />
              {shade}
              {!nm && <MonoTag ax={g[0]} ay={g[1]} x={SAFE} y={1400} text="TRANSISTOR" sub="나노미터 크기 회로" on={sp(f, at(5) + 6)} color={CY} />}
              {nm && <CounterBox x={540} y={1400} text="13.5 nm · 극자외선" on={sp(f, wf(6, "13.5") - 3)} size={80} color={PUR} />}
            </>
          );
        })()}

        {/* 6. 주석 방울 초속 70m */}
        {scene("drops") && (() => {
          const k = span("drops", 0, 40);
          const nz = pick(anc.blast?.a_nozzle, k) || [540, 400];
          return (
            <>
              <Shot id="blast" shots={P.shots} from={0} local={k} dur={0} />
              {shade}
              <MonoTag ax={nz[0]} ay={nz[1] + 120} x={SAFE} y={1400} text="TIN · 70 m/s" sub="녹인 주석 방울" on={sp(f, wf(7, "주석") - 4)} color={ORG} />
            </>
          );
        })()}

        {/* 7. 슬로모션: 팬케이크 → 센 레이저 → 50만 도 → 태양과 비교 */}
        {scene("slow") && (() => {
          const k = f < at(9) ? lspan(8, 300, 396) : f < at(10) ? lspan(9, 396, 516) : lspan(10, 516, 599);
          const c = tin(k);
          const st = t < s(9) - 0.05 ? 0 : t < s(10) - 0.05 ? 1 : 2;
          return (
            <>
              <Shot id="blast" shots={P.shots} from={0} local={k} dur={0} />
              {shade}
              {st === 0 && <MonoTag ax={c[0]} ay={c[1]} x={SAFE} y={1400} text="PRE-PULSE" sub="약한 레이저 → 납작하게" on={sp(f, wf(8, "팬케이크") - 4)} color={ORG} />}
              {st === 1 && <CounterBox x={540} y={1420} text="약 500,000 °C" on={sp(f, wf(9, "50만") - 3)} size={96} color={PUR} />}
              {st === 2 && <TempBars on={sp(f, at(10) + 2)} />}
            </>
          );
        })()}

        {/* 8. 1초에 5만 번 반복 */}
        {scene("rep") && (() => {
          const k = span("rep", 100, 299);
          const cnt = Math.round(50000 * ease(clamp01((f - wf(11, "5만") + 4) / 26)));
          return (
            <>
              <Shot id="blast" shots={P.shots} from={0} local={k} dur={0} />
              {shade}
              <CounterBox x={540} y={1420} text={`${cnt.toLocaleString()} / 초`} on={sp(f, at(11) + 4)} size={96} color={PUR} />
            </>
          );
        })()}

        {/* 9. 공기·유리에 먹힘 → 진공·거울 → 독일 0.1mm → 달 탁구공 */}
        {scene("mirrors") && (() => {
          const k = span("mirrors", 0, 330);
          const m = pick(anc.mirrors?.a_head, k) || [540, 900];
          const st = t < s(13) - 0.05 ? 0 : t < s(14) - 0.05 ? 1 : t < s(15) - 0.05 ? 2 : 3;
          return (
            <>
              <Shot id="mirrors" shots={P.shots} from={0} local={k} dur={0} />
              {shade}
              {st === 0 && <Chips f={f} ts={[wf(12, "공기"), wf(12, "유리")]} items={["공기 ✗", "유리 ✗"]} />}
              {st === 1 && <Chips f={f} ts={[wf(13, "진공"), wf(13, "거울")]} items={["진공", "거울"]} color={CY} />}
              {st === 2 && (
                <Card on={sp(f, at(14) + 3)} top={1080} border={CY}>
                  <div style={{ fontFamily: SANS, fontWeight: 800, fontSize: 44, color: T.dim2 }}>거울을 독일 땅 크기로 키우면</div>
                  <div style={{ fontFamily: SANS, fontWeight: 900, fontSize: 52, color: "#fff", marginTop: 12 }}>가장 높은 굴곡</div>
                  <div style={{ fontFamily: MONO, fontWeight: 800, fontSize: 100, color: CY, transform: `scale(${sp(f, wf(14, "0.1") - 4)})` }}>0.1 mm</div>
                </Card>
              )}
              {st === 3 && (
                <Card on={sp(f, at(15) + 3)} top={1080} border={CY}>
                  <svg width={320} height={200} viewBox="0 0 320 200">
                    <circle cx={230} cy={90} r={70} fill="#d8d8de" /><circle cx={205} cy={70} r={12} fill="#bdbdc6" /><circle cx={250} cy={110} r={9} fill="#bdbdc6" />
                    <circle cx={262} cy={62} r={6} fill={ORG} style={{ filter: `drop-shadow(0 0 6px ${ORG})` }} />
                    <line x1={20} y1={180} x2={258} y2={64} stroke={PUR} strokeWidth={4} strokeDasharray="10 8" />
                  </svg>
                  <div style={{ fontFamily: SANS, fontWeight: 900, fontSize: 52, color: "#fff" }}>달 위 탁구공도 맞힘</div>
                </Card>
              )}
            </>
          );
        })()}

        {/* 10. 웨이퍼에 회로를 새김 */}
        {scene("wafer") && (() => {
          const k = span("wafer", 330, 419);
          const w = pick(anc.mirrors?.a_wafer, k) || [540, 1300];
          return (
            <>
              <Shot id="mirrors" shots={P.shots} from={0} local={k} dur={0} />
              {shade}
              <MonoTag ax={w[0]} ay={w[1]} x={SAFE} y={1420} text="WAFER" sub="실리콘 판에 회로 새김" on={sp(f, wf(16, "실리콘") - 4)} color={PUR} />
            </>
          );
        })()}

        {/* 11. 컨테이너 40개·화물기 */}
        {scene("ship") && (
          <>
            <Shot id="machine" shots={P.shots} from={0} local={span("ship", 60, 160)} dur={0} style={{ filter: "brightness(0.45) blur(2px)" }} />
            {shade}
            <ShipCard f={f - wf(17, "40") + 6} on={sp(f, at(17) + 2)} />
          </>
        )}

        {/* 12. 정리: 태양보다 뜨거운 빛으로 찍힌 칩 */}
        {scene("sum") && (
          <>
            <Shot id="fins" shots={P.shots} from={0} local={span("sum", 120, 239)} dur={0} />
            {shade}
            <CounterBox x={540} y={1420} text="태양보다 뜨거운 빛으로 찍힘" on={sp(f, wf(18, "태양") - 3)} size={58} color={ORG} />
          </>
        )}

        {/* 13. 끝(마지막 두 줄: 5만 번의 폭발 → 좋아요·댓글) → 첫 장면으로 되돌아감 */}
        {scene("end") && (() => {
          const l = local("end");
          const total = Math.max(1, fr(tm.duration + 1.2) - at(19));
          const k = Math.round(lerp(4, OPEN_K, ease(l / total)));
          const tailOut = 1 - clamp01((t - (L(tm, 20).end + 0.25)) / 0.4);
          return (
            <>
              <Shot id="blast" shots={P.shots} from={0} local={k} dur={0} />
              {shade}
              {t < s(20) - 0.05 && <CounterBox x={540} y={1400} text="1초에 50,000번" on={sp(f, wf(19, "5만") - 3)} size={88} color={PUR} />}
              {t >= s(20) - 0.05 && <CommentCTA f={f} at={at(20)} lang={P.lang} out={tailOut} />}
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

// 썸네일: 슬로모션 폭발 + 큰 글씨
export const ThumbEuv: React.FC<FilmProps> = (P) => {
  const en = P.lang === "en";
  const nmax = Math.max(0, (P.shots.blast?.n || 1) - 1);
  const k = Math.min(nmax, 430);
  const stroke = (c: string, w: number) => ({ WebkitTextStroke: `${w}px ${c}`, paintOrder: "stroke fill" as any });
  return (
    <AbsoluteFill style={{ background: T.bg, fontFamily: SANS }}>
      <Shot id="blast" shots={P.shots} from={0} local={k} dur={0} style={{ transform: "scale(1.15)", transformOrigin: "540px 1000px" }} />
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(5,4,10,0.85) 0%, transparent 38%, transparent 72%, rgba(5,4,10,0.6) 100%)" }} />
      <div style={{ position: "absolute", left: SAFE - 20, width: W - 2 * SAFE + 40, top: 150, textAlign: "center", lineHeight: 1.08 }}>
        <div style={{ fontSize: en ? 120 : 140, fontWeight: 900, color: "#fff", letterSpacing: -2, ...stroke("#000", 14), textShadow: "0 10px 30px rgba(0,0,0,0.7)" }}>{en ? "HOTTER" : "태양보다"}</div>
        <div style={{ fontSize: en ? 104 : 150, fontWeight: 900, color: PUR, letterSpacing: -3, ...stroke("#000", 16), textShadow: "0 10px 30px rgba(0,0,0,0.7)" }}>{en ? "THAN THE SUN" : "뜨거운 빛"}</div>
      </div>
      <div style={{ position: "absolute", left: 0, right: 0, top: 1600, display: "flex", justifyContent: "center" }}>
        <div style={{ padding: "18px 40px", borderRadius: 18, background: ORG, fontSize: en ? 52 : 58, fontWeight: 900, color: "#1a1206", transform: "rotate(-2deg)", boxShadow: "0 18px 40px rgba(0,0,0,0.55)" }}>{en ? "50,000 blasts a second" : "1초에 5만 번 폭발"}</div>
      </div>
    </AbsoluteFill>
  );
};
