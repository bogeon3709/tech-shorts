// 2026-12-13 로봇 피부 편 ("로봇에게 진짜 사람 피부를 입혔다"). 자막·라벨 세트 = select (직전 EUV 편은 pop).
// 새 규칙: 화면 전체 줌(punch·drift) 없음, 첫 3초 훅 글씨 + 빠른 컷, 마지막 줄 좋아요·댓글 고정 + 첫 장면으로 루프.
import React from "react";
import { AbsoluteFill, Audio, staticFile, useCurrentFrame } from "remotion";
import {
  Backdrop, Captions, CommentCTA, CounterBox, FilmProps, FilmStyle, FPS, Grain, L, LightSweep, Look, MonoTag,
  SANS, SAFE, Shot, T, W, clamp01, ease, fr, lerp, sp,
} from "./kit";

const PINK = "#ff8fa3";
const CY = "#7fe3ff";
const RED = "#ff4a3d";
const pick = (tr: number[][] | undefined, k: number) => (tr && tr.length ? tr[Math.max(0, Math.min(tr.length - 1, Math.round(k)))] : undefined);

const Chips: React.FC<{ f: number; ts: number[]; items: string[]; top?: number; color?: string }> = ({ f, ts, items, top = 1260, color = PINK }) => (
  <div style={{ position: "absolute", left: SAFE, width: W - 2 * SAFE, top, display: "flex", justifyContent: "center", gap: 20, flexWrap: "wrap" }}>
    {items.map((t, k) => (
      <div key={k} style={{ padding: "16px 32px", borderRadius: 50, background: "rgba(12,8,10,0.9)", border: `3px solid ${color}`, fontFamily: SANS, fontWeight: 900, fontSize: 52, color: "#fff",
        transform: `scale(${sp(f, ts[k])})`, opacity: clamp01((f - ts[k]) / 4) }}>{t}</div>
    ))}
  </div>
);

export const E20261213skin: React.FC<FilmProps> = (P) => {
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
    open: [0, 1], tokyo: [2, 2], finger: [3, 6], tear: [7, 7], lig: [8, 8], holes: [9, 9], tie: [10, 10], smile: [11, 11], blob: [12, 12], layers: [13, 13], future: [14, 14], cta: [15, 15],
  } as const;
  type K = keyof typeof SC;
  const scene = (k: K) => inLine(SC[k][0], SC[k][1]);
  const local = (k: K) => f - at(SC[k][0]);
  const len = (k: K) => fr((SC[k][1] + 1 < n ? s(SC[k][1] + 1) : tm.duration) - s(SC[k][0]));
  const span = (k: K, a: number, b: number) => a + (b - a) * clamp01(local(k) / Math.max(1, len(k)));
  const cuts = (Object.keys(SC) as K[]).map((k) => at(SC[k][0])).filter((x) => x > 0);
  const look = (P.style as Look) || "select";
  const shade = <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(8,4,6,0.8) 0%, transparent 25%, transparent 70%, rgba(8,4,6,0.82) 100%)" }} />;
  const OPEN_K = 25; // 첫 화면 = 웃기 시작하는 얼굴 (끝에서 여기로 돌아옴)
  const mouth = (k: number) => pick(anc.face?.a_mouth, k) || [540, 1100];

  return (
    <FilmStyle look={look}>
      <AbsoluteFill style={{ background: T.bg, fontFamily: SANS }}>
        <Backdrop hue="#2a1418" />

        {/* 1. 0초: 살아 있는 피부 얼굴이 웃기 시작 → 0.8초 입가 초근접 컷 → 다시 전체 */}
        {scene("open") && (() => {
          const close = f >= 24 && f < 52;
          const k = f < 24 ? OPEN_K + f * 1.2 : f < 52 ? 54 + (f - 24) * 0.8 : Math.min(149, 76 + (f - 52) * 0.6);
          const m = mouth(k);
          const hook = 1 - clamp01((t - 2.8) / 0.3);
          return (
            <>
              <Shot id="face" shots={P.shots} from={0} local={k} dur={0} style={close ? { transform: "scale(2.3)", transformOrigin: `${m[0]}px ${m[1]}px` } : undefined} />
              {shade}
              {hook > 0 && (
                <div style={{ position: "absolute", left: SAFE, width: W - 2 * SAFE, top: 640, textAlign: "center", opacity: hook }}>
                  <div style={{ fontFamily: SANS, fontWeight: 900, fontSize: 128, lineHeight: 1.05, color: "#fff", WebkitTextStroke: "12px #000", paintOrder: "stroke fill" as any,
                    textShadow: "0 12px 40px rgba(0,0,0,0.8)" }}>이 피부,<br /><span style={{ color: PINK }}>살아 있다</span></div>
                </div>
              )}
              {t >= s(1) - 0.05 && <CounterBox x={540} y={1420} text="사람 세포로 키운 피부" on={sp(f, at(1) + 3)} size={66} color={PINK} />}
            </>
          );
        })()}

        {/* 2. 도쿄대 연구팀 */}
        {scene("tokyo") && (
          <>
            <Shot id="face" shots={P.shots} from={0} local={span("tokyo", 150, 200)} dur={0} />
            {shade}
            <CounterBox x={540} y={1420} text="일본 도쿄대 · 실제 연구" on={sp(f, at(2) + 3)} size={66} color={CY} />
          </>
        )}

        {/* 3. 2022 로봇 손가락: 담그기 → 달라붙음 → 상처 → 아묾 */}
        {scene("finger") && (() => {
          const st = t < s(4) - 0.05 ? 0 : t < s(5) - 0.05 ? 1 : t < s(6) - 0.05 ? 2 : 3;
          const ranges = [[0, 40], [40, 140], [140, 299], [300, 389]];
          const i0 = 3 + st;
          const lenL = fr((i0 + 1 < n ? s(i0 + 1) : tm.duration) - s(i0));
          const k = ranges[st][0] + (ranges[st][1] - ranges[st][0]) * clamp01((f - at(i0)) / Math.max(1, lenL));
          const tip = pick(anc.finger?.a_tip, k) || [540, 700];
          const w = pick(anc.finger?.a_wound, k) || [540, 900];
          return (
            <>
              <Shot id="finger" shots={P.shots} from={0} local={k} dur={0} />
              {shade}
              {st === 0 && <CounterBox x={540} y={1420} text="2022 · 로봇 손가락" on={sp(f, at(3) + 3)} size={70} color={CY} />}
              {st === 1 && <MonoTag ax={tip[0]} ay={tip[1]} x={SAFE} y={1400} text="CELLS + COLLAGEN" sub="피부 세포 + 콜라겐 물" on={sp(f, wf(4, "콜라겐") - 4)} color={PINK} />}
              {st === 2 && <CounterBox x={540} y={1420} text="딱 달라붙음" on={sp(f, wf(5, "달라") - 3)} size={76} color={PINK} />}
              {st === 3 && <MonoTag ax={w[0]} ay={w[1]} x={SAFE} y={1420} text="HEALED" sub="상처가 아묾" on={sp(f, wf(6, "아물") - 4)} color={PINK} />}
            </>
          );
        })()}

        {/* 4. 얼굴은 어렵다 — 웃으면 찢어짐 (앵커 없는 쪽이 떨어짐) */}
        {scene("tear") && (() => {
          const k = span("tear", 150, 239);
          const pe = pick(anc.anchor?.a_peel, k) || [400, 900];
          return (
            <>
              <Shot id="anchor" shots={P.shots} from={0} local={k} dur={0} />
              {shade}
              <MonoTag ax={pe[0]} ay={pe[1]} x={SAFE} y={1420} text="TEAR" sub="그냥 붙이면 떨어짐" on={sp(f, wf(7, "찢어") - 4)} color={RED} />
            </>
          );
        })()}

        {/* 5. 해답: 피부 인대 → V자 구멍 → 젤로 묶음 */}
        {scene("lig") && (
          <>
            <Shot id="anchor" shots={P.shots} from={0} local={span("lig", 0, 20)} dur={0} />
            {shade}
            <CounterBox x={540} y={1420} text="힌트 = 피부 인대" on={sp(f, wf(8, "인대") - 3)} size={76} color={CY} />
          </>
        )}
        {scene("holes") && (() => {
          const k = span("holes", 20, 60);
          const h = pick(anc.anchor?.a_hole, k) || [600, 1000];
          return (
            <>
              <Shot id="anchor" shots={P.shots} from={0} local={k} dur={0} />
              {shade}
              <MonoTag ax={h[0]} ay={h[1]} x={SAFE} y={1420} text="V-HOLES" sub="V자 구멍" on={sp(f, wf(9, "V") - 4)} color={CY} />
            </>
          );
        })()}
        {scene("tie") && (() => {
          const k = span("tie", 60, 149);
          const g = pick(anc.anchor?.a_gel, k) || [600, 1000];
          return (
            <>
              <Shot id="anchor" shots={P.shots} from={0} local={k} dur={0} />
              {shade}
              <MonoTag ax={g[0]} ay={g[1]} x={SAFE} y={1420} text="GEL ANCHOR" sub="젤이 피부를 꽉 묶음" on={sp(f, wf(10, "젤") - 4)} color={CY} />
            </>
          );
        })()}

        {/* 6. 당기자 웃었다 */}
        {scene("smile") && (
          <>
            <Shot id="face" shots={P.shots} from={0} local={span("smile", 215, 275)} dur={0} />
            {shade}
            <CounterBox x={540} y={1420} text="안 찢어지고 웃음" on={sp(f, wf(11, "웃었") - 3)} size={76} color={PINK} />
          </>
        )}

        {/* 7. 아직은 분홍색 덩어리 */}
        {scene("blob") && (
          <>
            <Shot id="face" shots={P.shots} from={0} local={span("blob", 160, 210)} dur={0} />
            {shade}
            <CounterBox x={540} y={1420} text="아직은 분홍 덩어리" on={sp(f, wf(12, "분홍") - 3)} size={72} color={PINK} />
          </>
        )}

        {/* 8. 다음 과제: 땀샘·혈관·신경 */}
        {scene("layers") && (
          <>
            <Shot id="layers" shots={P.shots} from={0} local={span("layers", 0, 149)} dur={0} />
            {shade}
            <Chips f={f} ts={[wf(13, "땀샘"), wf(13, "혈관"), wf(13, "신경")]} items={["땀샘", "혈관", "신경"]} />
          </>
        )}

        {/* 9. 언젠가 당신과 똑같은 피부로 */}
        {scene("future") && (
          <>
            <Shot id="face" shots={P.shots} from={0} local={span("future", 225, 299)} dur={0} />
            {shade}
            <CounterBox x={540} y={1420} text="당신과 똑같은 피부?" on={sp(f, wf(14, "똑같") - 3)} size={72} color={PINK} />
          </>
        )}

        {/* 10. 좋아요·댓글 → 첫 장면(웃기 시작)으로 되돌아감 */}
        {scene("cta") && (() => {
          const l = local("cta");
          const total = Math.max(1, fr(tm.duration + 1.0) - at(15));
          const k = Math.round(lerp(0, OPEN_K, ease(l / total)));
          const tailOut = 1 - clamp01((t - (L(tm, 15).end + 0.25)) / 0.4);
          return (
            <>
              <Shot id="face" shots={P.shots} from={0} local={k} dur={0} />
              {shade}
              <CommentCTA f={f} at={at(15)} lang={P.lang} out={tailOut} />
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

// 썸네일: 웃는 피부 얼굴 + 큰 글씨
export const ThumbSkin: React.FC<FilmProps> = (P) => {
  const en = P.lang === "en";
  const k = Math.min(Math.max(0, (P.shots.face?.n || 1) - 1), 270);
  const stroke = (c: string, w: number) => ({ WebkitTextStroke: `${w}px ${c}`, paintOrder: "stroke fill" as any });
  return (
    <AbsoluteFill style={{ background: T.bg, fontFamily: SANS }}>
      <Shot id="face" shots={P.shots} from={0} local={k} dur={0} style={{ transform: "scale(1.15)", transformOrigin: "540px 1150px" }} />
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(8,4,6,0.85) 0%, transparent 36%, transparent 74%, rgba(8,4,6,0.6) 100%)" }} />
      <div style={{ position: "absolute", left: SAFE - 20, width: W - 2 * SAFE + 40, top: 150, textAlign: "center", lineHeight: 1.08 }}>
        <div style={{ fontSize: en ? 110 : 128, fontWeight: 900, color: "#fff", letterSpacing: -2, ...stroke("#000", 14), textShadow: "0 10px 30px rgba(0,0,0,0.7)" }}>{en ? "LIVING SKIN" : "살아 있는 피부"}</div>
        <div style={{ fontSize: en ? 104 : 136, fontWeight: 900, color: PINK, letterSpacing: -3, ...stroke("#000", 16), textShadow: "0 10px 30px rgba(0,0,0,0.7)" }}>{en ? "ROBOT SMILES" : "로봇이 웃는다"}</div>
      </div>
      <div style={{ position: "absolute", left: 0, right: 0, top: 1620, display: "flex", justifyContent: "center" }}>
        <div style={{ padding: "18px 40px", borderRadius: 18, background: CY, fontSize: en ? 52 : 58, fontWeight: 900, color: "#06141a", transform: "rotate(-2deg)", boxShadow: "0 18px 40px rgba(0,0,0,0.55)" }}>{en ? "real research" : "실제 연구"}</div>
      </div>
    </AbsoluteFill>
  );
};
