// 2026-12-12 하드디스크 편 ("먼지 한 톨에 하드디스크가 죽는 이유"). 자막·라벨 세트 = marker (직전 제로클릭 편은 terminal).
// 3D 7장면: drive(뚜껑 열림·전경) dive(헤드까지 파고듦) gap(틈·먼지 충돌) bits(자성 알갱이) plane(여객기 비유) ramac(1956 vs 지금) seal(헬륨 밀봉).
// 특정 회사 로고·제품 모양 없음.
import React from "react";
import { AbsoluteFill, Audio, staticFile, useCurrentFrame } from "remotion";
import {
  Backdrop, Captions, CounterBox, FilmProps, FilmStyle, FPS, Grain, H, L, LightSweep, Look, MONO, MonoTag,
  SANS, SAFE, Shot, T, W, clamp01, ease, fr, lerp, sp,
} from "./kit";

const ORG = "#ffb347";
const CY = "#6fd3ff";
const RED = "#ff4a3d";
const pick = (tr: number[][] | undefined, k: number) => (tr && tr.length ? tr[Math.max(0, Math.min(tr.length - 1, Math.round(k)))] : undefined);

// 머리카락 단면(큰 원) vs 틈(점)
const HairCompare: React.FC<{ on: number; f: number }> = ({ on, f }) => {
  const r = 300 * on;
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: 640, height: 800, opacity: clamp01(on * 2) }}>
      <svg width={W} height={800} style={{ position: "absolute", inset: 0 }}>
        <defs>
          <radialGradient id="hair" cx="40%" cy="35%"><stop offset="0%" stopColor="#6b4a32" /><stop offset="100%" stopColor="#2a1a10" /></radialGradient>
        </defs>
        <circle cx={W / 2} cy={360} r={r} fill="url(#hair)" stroke="#a07a5a" strokeWidth={4} />
        <circle cx={W / 2 + 220} cy={360 + 160} r={3 + Math.sin(f / 4) * 0.5} fill={CY} style={{ filter: `drop-shadow(0 0 10px ${CY})` }} />
        <line x1={W / 2 + 230} y1={360 + 150} x2={W / 2 + 300} y2={360 + 80} stroke={CY} strokeWidth={3} />
      </svg>
      <div style={{ position: "absolute", left: W / 2 + 180, width: W - SAFE - 90 - (W / 2 + 180), top: 360 + 20, fontFamily: SANS, fontWeight: 900, fontSize: 44, color: CY, textAlign: "right" }}>틈</div>
      <div style={{ position: "absolute", left: SAFE, right: SAFE, top: 720, textAlign: "center", fontFamily: SANS, fontWeight: 900, fontSize: 56, color: "#fff" }}>머리카락 굵기</div>
    </div>
  );
};

// 먼지(큰 바위 원) vs 틈 (선)
const DustSize: React.FC<{ on: number }> = ({ on }) => (
  <div style={{ position: "absolute", left: SAFE, width: W - 2 * SAFE, top: 1150, opacity: on, transform: `translateY(${(1 - on) * 30}px)` }}>
    <div style={{ display: "flex", alignItems: "flex-end", justifyContent: "center", gap: 40, padding: "26px 30px", borderRadius: 18, background: "rgba(10,12,16,0.86)", border: "2px solid #ffffff22" }}>
      <div style={{ textAlign: "center" }}>
        <div style={{ width: 4, height: 4, background: CY, margin: "0 auto 16px", boxShadow: `0 0 10px ${CY}` }} />
        <div style={{ fontFamily: SANS, fontWeight: 800, fontSize: 40, color: CY }}>틈</div>
      </div>
      <div style={{ fontFamily: MONO, fontWeight: 800, fontSize: 64, color: "#fff", paddingBottom: 6 }}>×1,000+</div>
      <div style={{ textAlign: "center" }}>
        <div style={{ width: 150, height: 130, borderRadius: "48% 52% 44% 56%", background: "radial-gradient(circle at 35% 30%, #8a7766, #3a3028)", margin: "0 auto 12px" }} />
        <div style={{ fontFamily: SANS, fontWeight: 800, fontSize: 40, color: ORG }}>먼지</div>
      </div>
    </div>
  </div>
);

const Chips: React.FC<{ f: number; ts: number[]; items: string[]; top?: number; color?: string }> = ({ f, ts, items, top = 1220, color = ORG }) => (
  <div style={{ position: "absolute", left: SAFE, width: W - 2 * SAFE, top, display: "flex", justifyContent: "center", gap: 22, flexWrap: "wrap" }}>
    {items.map((t, k) => (
      <div key={k} style={{ padding: "18px 34px", borderRadius: 50, background: "rgba(10,12,16,0.9)", border: `3px solid ${color}`, fontFamily: SANS, fontWeight: 900, fontSize: 52, color: "#fff",
        transform: `scale(${sp(f, ts[k])})`, opacity: clamp01((f - ts[k]) / 4) }}>{t}</div>
    ))}
  </div>
);

// 낙하 감지 카드
const FallCard: React.FC<{ f: number; on: number }> = ({ f, on }) => {
  const drop = (f % 50) / 50;
  return (
    <div style={{ position: "absolute", left: SAFE + 40, width: W - 2 * SAFE - 80, top: 700, opacity: on, transform: `scale(${0.9 + 0.1 * on})` }}>
      <div style={{ borderRadius: 22, background: "rgba(10,12,16,0.92)", border: `3px solid ${ORG}`, padding: "36px 40px", textAlign: "center" }}>
        <svg width={360} height={300} viewBox="0 0 360 300">
          <g transform={`translate(0 ${drop * 120}) rotate(${drop * 12} 180 80)`} opacity={1 - drop * 0.6}>
            <rect x={90} y={40} width={180} height={110} rx={10} fill="#1d222b" stroke="#cfd6e0" strokeWidth={5} />
            <rect x={70} y={150} width={220} height={16} rx={6} fill="#cfd6e0" />
          </g>
          <path d="M180 10 v20 M160 20 l20 15 20-15" stroke={ORG} strokeWidth={6} fill="none" strokeLinecap="round" />
          <line x1={40} y1={290} x2={320} y2={290} stroke="#ffffff55" strokeWidth={4} />
        </svg>
        <div style={{ fontFamily: SANS, fontWeight: 900, fontSize: 60, color: "#fff", marginTop: 10 }}>낙하 감지</div>
        <div style={{ fontFamily: SANS, fontWeight: 800, fontSize: 46, color: ORG, marginTop: 8 }}>→ 바늘 대피</div>
      </div>
    </div>
  );
};

export const E20261212hdd: React.FC<FilmProps> = (P) => {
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
  const SC = {
    open: [0, 0], reveal: [1, 1], dive: [2, 3], plane: [4, 4], spin: [5, 6], air: [7, 8], dust: [9, 11], crash: [12, 13], seal: [14, 14], fall: [15, 15], ramac: [16, 17], sum: [18, 18], end: [19, 19],
  } as const;
  type K = keyof typeof SC;
  const scene = (k: K) => inLine(SC[k][0], SC[k][1]);
  const local = (k: K) => f - at(SC[k][0]);
  const len = (k: K) => fr((SC[k][1] + 1 < n ? s(SC[k][1] + 1) : tm.duration) - s(SC[k][0]));
  const span = (k: K, a: number, b: number) => a + (b - a) * clamp01(local(k) / Math.max(1, len(k)));
  const cuts = (Object.keys(SC) as K[]).map((k) => at(SC[k][0])).filter((x) => x > 0);
  const look = (P.style as Look) || "marker";
  const keyTs = React.useMemo(() => tm.lines.flatMap((l) => l.words.filter((w) => w.key).map((w) => w.t0)), [tm]);
  const punch = 1 + keyTs.reduce((acc, k0) => (t >= k0 && t < k0 + 0.6 ? Math.max(acc, 0.035 * Math.exp(-(t - k0) / 0.16)) : acc), 0);
  const sceneStart = [...cuts, 0].filter((c) => c <= f).reduce((a, b) => Math.max(a, b), 0);
  const drift = 1 + 0.045 * ease((f - sceneStart) / 150);
  const shade = <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(4,5,8,0.8) 0%, transparent 25%, transparent 70%, rgba(4,5,8,0.82) 100%)" }} />;
  const OPEN_K = 158; // 첫 화면 = 먼지가 헤드에 닿기 직전 (끝에서 이 장면으로 돌아옴)

  return (
    <FilmStyle look={look}>
      <AbsoluteFill style={{ background: T.bg, fontFamily: SANS }}>
        <Backdrop hue="#1a1c22" />
        <div style={{ position: "absolute", inset: 0, transform: `scale(${(punch * drift).toFixed(4)})`, transformOrigin: "50% 48%" }}>

        {/* 1. 0초: 먼지가 헤드를 들이받는 순간 (결과 먼저) */}
        {scene("open") && (() => {
          const k = span("open", OPEN_K, 215);
          const d = pick(anc.gap?.a_slider, k) || [500, 900];
          return (
            <>
              <Shot id="gap" shots={P.shots} from={0} local={k} dur={0} />
              {shade}
              <MonoTag ax={d[0]} ay={d[1]} x={SAFE} y={1340} text="HEAD CRASH" sub="바늘 + 먼지 = 사고" on={f < 2 ? 1 : sp(f, 0)} color={RED} />
            </>
          );
        })()}

        {/* 2. 뚜껑이 열리며 원판과 바늘이 드러남 */}
        {scene("reveal") && (() => {
          const k = span("reveal", 0, 100);
          const h = pick(anc.drive?.a_head, k) || [500, 1000];
          return (
            <>
              <Shot id="drive" shots={P.shots} from={0} local={k} dur={0} />
              {shade}
              {k > 60 && <MonoTag ax={h[0]} ay={h[1]} x={SAFE} y={1380} text="HEAD" sub="읽고 쓰는 바늘" on={sp(f, wf(1, "바늘") + 10)} />}
            </>
          );
        })()}

        {/* 3. 헤드까지 파고드는 다이브 → 10nm → 머리카락과 비교 */}
        {scene("dive") && (() => {
          const k = span("dive", 0, 179);
          const hair = t >= s(3) - 0.05;
          return (
            <>
              <Shot id="dive" shots={P.shots} from={0} local={k} dur={0} style={{ filter: hair ? "brightness(0.45)" : "none" }} />
              {shade}
              {!hair && <CounterBox x={540} y={1380} text="< 10 nm" on={sp(f, wf(2, "10") - 3)} size={96} color={CY} />}
              {hair && <HairCompare on={ease(clamp01((f - at(3)) / 20))} f={f} />}
            </>
          );
        })()}

        {/* 4. 여객기 비유: 땅에서 0.5mm */}
        {scene("plane") && (() => {
          const k = span("plane", 0, 239);
          const b = pick(anc.plane?.a_belly, k) || [540, 1000];
          return (
            <>
              <Shot id="plane" shots={P.shots} from={0} local={k} dur={0} />
              {shade}
              <MonoTag ax={b[0]} ay={b[1]} x={SAFE} y={1400} text="0.5 MM" sub="땅과 비행기 사이" on={sp(f, wf(4, "0.5") - 4)} color={ORG} />
            </>
          );
        })()}

        {/* 5. 7,200번 회전 · 시속 120km */}
        {scene("spin") && (() => {
          const k = span("spin", 100, 299);
          const two = t >= s(6) - 0.05;
          const rpm = Math.round(7200 * ease(clamp01((f - wf(5, "7,200") + 6) / 24)));
          return (
            <>
              <Shot id="drive" shots={P.shots} from={0} local={k} dur={0} />
              {shade}
              {!two && <CounterBox x={540} y={1380} text={`${rpm.toLocaleString()} RPM`} on={sp(f, at(5) + 4)} size={92} color={CY} />}
              {two && <CounterBox x={540} y={1380} text="시속 120km+" on={sp(f, at(6))} size={92} color={ORG} />}
            </>
          );
        })()}

        {/* 6. 공기 방석: 틈 아래로 빨려 드는 공기 */}
        {scene("air") && (() => {
          const k = span("air", 0, 100);
          const g = pick(anc.gap?.a_gap, k) || [500, 950];
          const cushion = t >= s(8) - 0.05;
          return (
            <>
              <Shot id="gap" shots={P.shots} from={0} local={k} dur={0} />
              {shade}
              {!cushion && <MonoTag ax={g[0]} ay={g[1]} x={SAFE} y={1360} text="AIR FLOW" sub="공기가 밑으로" on={sp(f, wf(7, "공기") - 3)} color={CY} />}
              {cushion && <MonoTag ax={g[0]} ay={g[1]} x={SAFE} y={1360} text="AIR BEARING" sub="공기 방석" on={sp(f, wf(8, "방석") - 4)} color={CY} />}
            </>
          );
        })()}

        {/* 7. 먼지가 다가옴 (슬로모션) → 크기 비교 → 연기·지문 */}
        {scene("dust") && (() => {
          const k = span("dust", 100, 166);
          const d = pick(anc.gap?.a_dust, k) || [800, 900];
          const size = t >= s(10) - 0.05 && t < s(11) - 0.05;
          const chips = t >= s(11) - 0.05;
          return (
            <>
              <Shot id="gap" shots={P.shots} from={0} local={k} dur={0} style={{ transform: `scale(${lerp(1.0, 1.3, ease(clamp01(local("dust") / Math.max(1, len("dust")))))})`, transformOrigin: "75% 45%" }} />
              {shade}
              {!size && !chips && k > 150 && <MonoTag ax={d[0]} ay={d[1]} x={SAFE} y={1380} text="DUST" sub="먼지 한 톨" on={sp(f, wf(9, "먼지") - 3)} color={ORG} />}
              {size && <DustSize on={sp(f, at(10))} />}
              {chips && <Chips f={f} ts={[wf(11, "연기"), wf(11, "지문")]} items={["연기 알갱이", "지문 자국"]} />}
            </>
          );
        })()}

        {/* 8. 충돌 (슬로모션) → 긁힘 → 복구 어려움 */}
        {scene("crash") && (() => {
          const d12 = Math.max(1, at(13) - at(12));
          const l = local("crash");
          const k = l < d12 ? 166 + 60 * (l / d12) : Math.min(299, 226 + 73 * ((l - d12) / Math.max(1, len("crash") - d12)));
          const sc = pick(anc.gap?.a_scratch, k) || [400, 1000];
          const late = t >= s(13) - 0.05;
          return (
            <>
              <Shot id="gap" shots={P.shots} from={0} local={k} dur={0} />
              {shade}
              {!late && t >= wordT(12, "헤드") - 0.1 && <CounterBox x={540} y={1380} text="HEAD CRASH" on={sp(f, wf(12, "헤드") - 3)} size={90} color={RED} />}
              {late && <MonoTag ax={sc[0]} ay={sc[1]} x={SAFE} y={1380} text="SCRATCH" sub="데이터 복구 어려움" on={sp(f, at(13) + 2)} color={RED} />}
            </>
          );
        })()}

        {/* 9. 헬륨 채우고 밀봉 */}
        {scene("seal") && (() => {
          const k = span("seal", 0, 179);
          const lid = pick(anc.seal?.a_lid, k) || [540, 900];
          return (
            <>
              <Shot id="seal" shots={P.shots} from={0} local={k} dur={0} />
              {shade}
              <MonoTag ax={lid[0]} ay={lid[1]} x={SAFE} y={1380} text="HELIUM · SEALED" sub="헬륨 채우고 꽉 막음" on={sp(f, wf(14, "헬륨") - 3)} color={CY} />
            </>
          );
        })()}

        {/* 10. 노트북 하드: 낙하 감지 → 바늘 대피 */}
        {scene("fall") && (
          <>
            <Shot id="drive" shots={P.shots} from={0} local={Math.min(299, 240 + local("fall") * 0.4)} dur={0} style={{ filter: "brightness(0.4) blur(2px)" }} />
            {shade}
            <FallCard f={f - at(15)} on={sp(f, at(15))} />
          </>
        )}

        {/* 11. 1956 거대한 장치 → 지금의 작은 하드 */}
        {scene("ramac") && (() => {
          const k = span("ramac", 0, 239);
          const big = pick(anc.ramac?.a_big, k) || [400, 800], small = pick(anc.ramac?.a_small, k) || [700, 1100];
          const now = t >= s(17) - 0.05;
          return (
            <>
              <Shot id="ramac" shots={P.shots} from={0} local={k} dur={0} />
              {shade}
              {!now && <MonoTag ax={big[0]} ay={big[1]} x={SAFE} y={1400} text="1956 · 51 µm" sub="첫 하드디스크의 틈" on={sp(f, wf(16, "51") - 4)} color={ORG} />}
              {now && <MonoTag ax={small[0]} ay={small[1]} x={SAFE} y={1400} text="NOW · ≈ 1/10,000" sub="약 만 배 좁아짐" on={sp(f, wf(17, "만") - 4)} color={CY} />}
            </>
          );
        })()}

        {/* 12. 정리: 당신 사진 = 알갱이 위를 나는 바늘 */}
        {scene("sum") && (() => {
          const k = span("sum", 0, 179);
          return (
            <>
              <Shot id="bits" shots={P.shots} from={0} local={k} dur={0} />
              {shade}
              <CounterBox x={540} y={1420} text="당신의 사진 = 이 알갱이들" on={sp(f, wf(18, "사진") - 3)} size={58} color={ORG} />
            </>
          );
        })()}

        {/* 13. 끝 질문 → 첫 장면(충돌 직전)으로 되돌아감 */}
        {scene("end") && (() => {
          const l = local("end");
          const total = Math.max(1, fr(tm.duration + 1.2) - at(19));
          const k = Math.round(lerp(110, OPEN_K, ease(l / total)));
          const tailOut = 1 - clamp01((t - (L(tm, 19).end + 0.25)) / 0.4);
          return (
            <>
              <Shot id="gap" shots={P.shots} from={0} local={k} dur={0} />
              {shade}
              <div style={{ position: "absolute", left: 0, right: 0, top: 1360, display: "flex", justifyContent: "center", opacity: sp(f, at(19)) * tailOut }}>
                <div style={{ padding: "20px 40px", borderRadius: 16, background: ORG, fontFamily: SANS, fontWeight: 900, fontSize: 64, color: "#16120c",
                  transform: `rotate(-2deg) scale(${sp(f, wf(19, "백업") - 4)})`, boxShadow: "0 24px 60px rgba(0,0,0,0.6)" }}>백업 했나요?</div>
              </div>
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

// 썸네일: 충돌 불꽃 + 큰 글씨
export const ThumbHdd: React.FC<FilmProps> = (P) => {
  const en = P.lang === "en";
  const k = Math.min(Math.max(0, (P.shots.gap?.n || 1) - 1), 174);
  const stroke = (c: string, w: number) => ({ WebkitTextStroke: `${w}px ${c}`, paintOrder: "stroke fill" as any });
  return (
    <AbsoluteFill style={{ background: T.bg, fontFamily: SANS }}>
      <Shot id="gap" shots={P.shots} from={0} local={k} dur={0} style={{ transform: "scale(1.25)", transformOrigin: "640px 1000px" }} />
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(4,5,8,0.82) 0%, transparent 38%, transparent 72%, rgba(4,5,8,0.6) 100%)" }} />
      <div style={{ position: "absolute", left: SAFE - 20, width: W - 2 * SAFE + 40, top: 150, textAlign: "center", lineHeight: 1.08 }}>
        <div style={{ fontSize: en ? 100 : 120, fontWeight: 900, color: "#fff", letterSpacing: -2, ...stroke("#000", 14), textShadow: "0 10px 30px rgba(0,0,0,0.7)" }}>{en ? "ONE SPECK OF DUST" : "먼지 한 톨이면"}</div>
        <div style={{ fontSize: en ? 104 : 136, fontWeight: 900, color: ORG, letterSpacing: -3, ...stroke("#000", 16), textShadow: "0 10px 30px rgba(0,0,0,0.7)" }}>{en ? "= DRIVE DEAD" : "하드가 죽는다"}</div>
      </div>
      <div style={{ position: "absolute", left: 0, right: 0, top: 1600, display: "flex", justifyContent: "center" }}>
        <div style={{ padding: "18px 40px", borderRadius: 18, background: RED, fontSize: en ? 50 : 56, fontWeight: 900, color: "#fff", transform: "rotate(-2deg)", boxShadow: "0 18px 40px rgba(0,0,0,0.55)" }}>{en ? "a jet flying 0.5 mm high" : "여객기가 땅 위 0.5mm로 나는 셈"}</div>
      </div>
    </AbsoluteFill>
  );
};
