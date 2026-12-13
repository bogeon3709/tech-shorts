// 2026-12-13 사이보그 바퀴벌레 편 ("사람이 조종하는 바퀴벌레"). 자막·라벨 세트 = terminal (직전 로봇 피부 편은 select).
// 규칙: 화면 전체 줌 없음, 첫 3초 훅 글씨 + 빠른 컷, 마지막 줄 구독·좋아요·댓글 고정 + 첫 장면으로 루프.
import React from "react";
import { AbsoluteFill, Audio, staticFile, useCurrentFrame } from "remotion";
import {
  Backdrop, Captions, CommentCTA, CounterBox, FilmProps, FilmStyle, FPS, Grain, L, LightSweep, Look, MonoTag,
  SANS, SAFE, Shot, T, W, clamp01, ease, fr, lerp, sp,
} from "./kit";

const GRN = "#6dff9e";
const CY = "#7fe3ff";
const ORG = "#ffb347";
const pick = (tr: number[][] | undefined, k: number) => (tr && tr.length ? tr[Math.max(0, Math.min(tr.length - 1, Math.round(k)))] : undefined);

export const E20261213roach: React.FC<FilmProps> = (P) => {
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
  const lspan = (i: number, a: number, b: number) => a + (b - a) * clamp01((f - at(i)) / Math.max(1, lineLen(i)));
  const cuts = Array.from({ length: n }, (_, i) => at(i)).filter((x) => x > 0);
  const look = (P.style as Look) || "terminal";
  const shade = <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(4,5,6,0.8) 0%, transparent 25%, transparent 70%, rgba(4,5,6,0.82) 100%)" }} />;
  const OPEN_K = 200;
  const cur = (() => { let i = 0; for (let k = 0; k < n; k++) if (t >= s(k) - 0.05) i = k; return i; })();
  const tag = (shot: string, a: string, k: number, text: string, sub: string, on: number, color = GRN) => {
    const p = pick(anc[shot]?.[a], k) || [540, 900];
    return <MonoTag ax={p[0]} ay={p[1]} x={SAFE} y={1400} text={text} sub={sub} on={on} color={color} />;
  };
  const box = (text: string, on: number, color = GRN, size = 72) => <CounterBox x={540} y={1420} text={text} on={on} size={size} color={color} />;

  let body: React.ReactNode = null;
  if (cur <= 1) {
    // 0~0.8초 잔해 속 바퀴벌레 / 0.8~1.6초 배낭 초근접(신호 번쩍) / 이후 다시 잔해
    const k = f < 24 ? OPEN_K + f * 0.6 : f < 48 ? 40 + (f - 24) * 1.0 : Math.min(299, 214 + (f - 48) * 0.6);
    const id = f >= 24 && f < 48 ? "pack" : "rubble";
    const hook = 1 - clamp01((t - 2.8) / 0.3);
    body = (
      <>
        <Shot id={id} shots={P.shots} from={0} local={k} dur={0} />
        {shade}
        {hook > 0 && (
          <div style={{ position: "absolute", left: SAFE, width: W - 2 * SAFE, top: 640, textAlign: "center", opacity: hook }}>
            <div style={{ fontFamily: SANS, fontWeight: 900, fontSize: 124, lineHeight: 1.05, color: "#fff", WebkitTextStroke: "12px #000", paintOrder: "stroke fill" as any,
              textShadow: "0 12px 40px rgba(0,0,0,0.8)" }}>지금<br /><span style={{ color: GRN }}>조종당하는 중</span></div>
          </div>
        )}
        {cur === 1 && box("지진 현장 투입", sp(f, wf(1, "지진") - 3), ORG)}
      </>
    );
  } else if (cur === 2) {
    body = (<><Shot id="rubble" shots={P.shots} from={0} local={lspan(2, 0, 60)} dur={0} />{shade}{box("2025.3 미얀마 · 규모 7.7", sp(f, at(2) + 3), ORG, 64)}</>);
  } else if (cur === 3) {
    body = (<><Shot id="swarm" shots={P.shots} from={0} local={lspan(3, 0, 100)} dur={0} />{shade}{box("사이보그 바퀴벌레 10마리", sp(f, wf(3, "10") - 3), GRN, 64)}</>);
  } else if (cur === 4) {
    const k = lspan(4, 60, 150);
    body = (<><Shot id="rubble" shots={P.shots} from={0} local={k} dur={0} />{shade}{tag("rubble", "a_crack", k, "COLLAPSED GAP", "사람·로봇 못 들어가는 틈", sp(f, wf(4, "무너진") - 4), ORG)}</>);
  } else if (cur === 5) {
    const k = lspan(5, 0, 30);
    body = (<><Shot id="pack" shots={P.shots} from={0} local={k} dur={0} />{shade}{box("약 6cm", sp(f, wf(5, "6") - 3), GRN, 90)}</>);
  } else if (cur === 6) {
    const k = lspan(6, 28, 64);
    body = (<><Shot id="pack" shots={P.shots} from={0} local={k} dur={0} />{shade}{tag("pack", "a_cerci", k, "SIGNAL →", "꽁무니 감각 기관으로 전기 신호", sp(f, wf(6, "전기") - 4), CY)}</>);
  } else if (cur === 7) {
    const k = lspan(7, 60, 135);
    body = (<><Shot id="pack" shots={P.shots} from={0} local={k} dur={0} />{shade}{box("← 방향 전환 →", sp(f, wf(7, "방향") - 3), CY, 80)}</>);
  } else if (cur === 8) {
    const k = lspan(8, 150, 235);
    body = (<><Shot id="rubble" shots={P.shots} from={0} local={k} dur={0} />{shade}{box("걷는 힘 = 자기 다리", sp(f, wf(8, "다리") - 3), GRN, 68)}</>);
  } else if (cur === 9) {
    const k = lspan(9, 135, 239);
    body = (<><Shot id="pack" shots={P.shots} from={0} local={k} dur={0} />{shade}{tag("pack", "a_solar", k, "SOLAR FILM", "머리카락 1/25 두께 태양전지", sp(f, wf(9, "태양") - 4), CY)}</>);
  } else if (cur === 10) {
    const k = lspan(10, 0, 239);
    const sec = Math.min(68, Math.round(68 * ease(clamp01((f - at(10)) / Math.max(1, lineLen(10) - 10)))));
    body = (<><Shot id="factory" shots={P.shots} from={0} local={k} dur={0} />{shade}{box(`${Math.floor(sec / 60)}분 ${String(sec % 60).padStart(2, "0")}초`, sp(f, at(10) + 3), GRN, 92)}</>);
  } else if (cur === 11) {
    const k = lspan(11, 100, 239);
    const pct = Math.round(80 * ease(clamp01((f - at(11)) / Math.max(1, lineLen(11) - 15))));
    body = (<><Shot id="swarm" shots={P.shots} from={0} local={k} dur={0} />{shade}{box(`4마리 · ${pct}%+ · 10.5분`, sp(f, at(11) + 3), CY, 66)}</>);
  } else if (cur === 12) {
    const k = lspan(12, 0, 179);
    body = (<><Shot id="dive" shots={P.shots} from={0} local={k} dur={0} />{shade}{tag("dive", "a_suit", k, "DIVING SUIT", "물속 최대 3시간", sp(f, wf(12, "잠수복") - 4), CY)}</>);
  } else if (cur === 13) {
    body = (<><Shot id="rubble" shots={P.shots} from={0} local={lspan(13, 235, 299)} dur={0} />{shade}{box("당신을 찾는 건 바퀴벌레?", sp(f, wf(13, "바퀴") - 3), ORG, 62)}</>);
  } else {
    const l = f - at(14);
    const total = Math.max(1, fr(tm.duration + 1.0) - at(14));
    const k = Math.round(lerp(150, OPEN_K, ease(l / total)));
    const tailOut = 1 - clamp01((t - (L(tm, 14).end + 0.25)) / 0.4);
    body = (<><Shot id="rubble" shots={P.shots} from={0} local={k} dur={0} />{shade}<CommentCTA f={f} at={at(14)} lang={P.lang} out={tailOut} /></>);
  }

  return (
    <FilmStyle look={look}>
      <AbsoluteFill style={{ background: T.bg, fontFamily: SANS }}>
        <Backdrop hue="#14181a" />
        {body}
        {cuts.map((c) => <LightSweep key={c} at={c - 4} dur={12} />)}
        <Captions tm={tm} />
        <Grain o={0.06} />
        {P.audio ? <Audio src={staticFile(P.audio)} /> : null}
      </AbsoluteFill>
    </FilmStyle>
  );
};

export const ThumbRoach: React.FC<FilmProps> = (P) => {
  const en = P.lang === "en";
  const k = Math.min(Math.max(0, (P.shots.rubble?.n || 1) - 1), 260);
  const stroke = (c: string, w: number) => ({ WebkitTextStroke: `${w}px ${c}`, paintOrder: "stroke fill" as any });
  return (
    <AbsoluteFill style={{ background: T.bg, fontFamily: SANS }}>
      <Shot id="rubble" shots={P.shots} from={0} local={k} dur={0} style={{ transform: "scale(1.2)", transformOrigin: "540px 1150px" }} />
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(4,5,6,0.85) 0%, transparent 36%, transparent 74%, rgba(4,5,6,0.6) 100%)" }} />
      <div style={{ position: "absolute", left: SAFE - 20, width: W - 2 * SAFE + 40, top: 150, textAlign: "center", lineHeight: 1.08 }}>
        <div style={{ fontSize: en ? 104 : 124, fontWeight: 900, color: "#fff", letterSpacing: -2, ...stroke("#000", 14), textShadow: "0 10px 30px rgba(0,0,0,0.7)" }}>{en ? "HUMANS STEER" : "사람이 조종하는"}</div>
        <div style={{ fontSize: en ? 104 : 140, fontWeight: 900, color: GRN, letterSpacing: -3, ...stroke("#000", 16), textShadow: "0 10px 30px rgba(0,0,0,0.7)" }}>{en ? "THIS ROACH" : "바퀴벌레"}</div>
      </div>
      <div style={{ position: "absolute", left: 0, right: 0, top: 1620, display: "flex", justifyContent: "center" }}>
        <div style={{ padding: "18px 40px", borderRadius: 18, background: ORG, fontSize: en ? 50 : 56, fontWeight: 900, color: "#1a1206", transform: "rotate(-2deg)", boxShadow: "0 18px 40px rgba(0,0,0,0.55)" }}>{en ? "sent into a real quake" : "실제 지진 현장 투입"}</div>
      </div>
    </AbsoluteFill>
  );
};
