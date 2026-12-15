// 2026-12-16 사이보그 해파리 편 ("해파리에 심장 박동기를 달았더니"). 자막·라벨 세트 = select (직전 돼지 신장 편은 pop).
// 규칙: 화면 전체 줌 없음, 첫 3초 훅 글씨 + 빠른 컷, 마지막 줄 구독·좋아요·댓글 고정 + 첫 장면으로 루프.
import React from "react";
import { AbsoluteFill, Audio, staticFile, useCurrentFrame } from "remotion";
import {
  Backdrop, Captions, CommentCTA, CounterBox, FilmProps, FilmStyle, FPS, Grain, L, LightSweep, Look, MonoTag,
  SANS, SAFE, Shot, T, W, clamp01, ease, fr, lerp, sp,
} from "./kit";

const GOLD = "#ffc46b";
const RED = "#ff5a5a";
const BLU = "#8fc8ff";
const PINK = "#ff8fb1";
const CYAN = "#6ff0ff";
const pick = (tr: number[][] | undefined, k: number) => (tr && tr.length ? tr[Math.max(0, Math.min(tr.length - 1, Math.round(k)))] : undefined);

export const E20261216jelly: React.FC<FilmProps> = (P) => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const tm = P.timing;
  const n = tm.lines.length;
  const en = P.lang === "en";
  const tx = (ko: string, e: string) => (en ? e : ko);
  const s = (i: number) => L(tm, i).start;
  const at = (i: number) => fr(s(i));
  const anc = P.anchors || {};
  const wordT = (li: number, needle: string) => { const w = L(tm, li).words.find((x) => x.text.includes(needle)); return w ? w.t0 : s(li); };
  const wf = (li: number, needle: string) => fr(wordT(li, needle));
  const lineLen = (i: number) => fr((i + 1 < n ? s(i + 1) : tm.duration) - s(i));
  const lspan = (i: number, a: number, b: number) => a + (b - a) * clamp01((f - at(i)) / Math.max(1, lineLen(i)));
  const cuts = Array.from({ length: n }, (_, i) => at(i)).filter((x) => x > 0);
  const look = (P.style as Look) || "select";
  const shade = <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(4,5,8,0.8) 0%, transparent 25%, transparent 70%, rgba(4,5,8,0.82) 100%)" }} />;
  const OPEN_K = 200;
  const cur = (() => { let i = 0; for (let k = 0; k < n; k++) if (t >= s(k) - 0.05) i = k; return i; })();
  const tag = (shot: string, a: string, k: number, text: string, sub: string, on: number, color = GOLD) => {
    const p = pick(anc[shot]?.[a], k) || [540, 900];
    return <MonoTag ax={p[0]} ay={p[1]} x={SAFE} y={1400} text={text} sub={sub} on={on} color={color} />;
  };
  const box = (text: string, on: number, color = GOLD, size = 72) => <CounterBox x={540} y={1420} text={text} on={on} size={size} color={color} />;
  const S = (id: string, k: number) => <Shot id={id} shots={P.shots} from={0} local={k} dur={0} />;

  let body: React.ReactNode = null;
  const cnt = (li: number, from: number, to: number, needle: string, dur = 24) => Math.round(lerp(from, to, ease(clamp01((f - Math.min(wf(li, needle) - 6, at(li) + 12)) / Math.max(dur, wf(li, needle) - at(li))))));
  if (cur === 0) {
    // 0~0.8초 전기 번쩍이는 해파리 / 0.8~1.6초 해파리 군단 / 이후 다시 주인공 해파리
    const k = f < 24 ? OPEN_K + f : f < 48 ? 150 + (f - 24) : Math.min(300, 224 + (f - 48) * 0.8);
    const id = f >= 24 && f < 48 ? "swarm" : "jelly";
    const hook = 1 - clamp01((t - 2.8) / 0.3);
    body = (
      <>
        {S(id, k)}
        {shade}
        {hook > 0 && (
          <div style={{ position: "absolute", left: SAFE, width: W - 2 * SAFE, top: 640, textAlign: "center", opacity: hook }}>
            <div style={{ fontFamily: SANS, fontWeight: 900, fontSize: en ? 100 : 112, lineHeight: 1.08, color: "#fff", WebkitTextStroke: "12px #000", paintOrder: "stroke fill" as any,
              textShadow: "0 12px 40px rgba(0,0,0,0.8)" }}>{tx("이 해파리,", "THIS JELLYFISH")}<br /><span style={{ color: CYAN }}>{tx("기계가", "IS SWUM BY")}</span><br />{tx("헤엄치게 한다", "A MACHINE")}</div>
          </div>
        )}
      </>
    );
  } else if (cur === 1) {
    const k = lspan(1, 230, 290);
    body = (<>{S("jelly", k)}{shade}{tag("jelly", "a_device", k, tx("전자 박동기", "PACEMAKER"), tx("뇌 없는 해파리에 부착", "on a brainless jellyfish"), sp(f, wf(1, "전자") - 4), CYAN)}</>);
  } else if (cur === 2) {
    body = (<>{S("jelly", lspan(2, 0, 40))}{shade}{box(tx("2020 · 미국 칼텍", "2020 · Caltech"), sp(f, at(2) + 3), BLU, 70)}</>);
  } else if (cur === 3) {
    const k = lspan(3, 40, 95);
    body = (<>{S("jelly", k)}{shade}{tag("jelly", "a_device", k, tx("지름 약 2cm", "~2 cm WIDE"), tx("동전만 한 장치", "coin-sized device"), sp(f, wf(3, "동전") - 4), CYAN)}</>);
  } else if (cur === 4) {
    body = (<>{S("jelly", lspan(4, 135, 200))}{shade}{box(tx("전기 신호 → 수축", "pulse → contract"), sp(f, wf(4, "전기") - 3), CYAN, 72)}</>);
  } else if (cur === 5) {
    body = (<>{S("jelly", lspan(5, 200, 260))}{shade}{box(tx(`속도 ×${cnt(5, 1, 3, "3배", 14)}`, `speed ×${cnt(5, 1, 3, "3배", 14)}`), sp(f, at(5) + 3), CYAN, 110)}</>);
  } else if (cur === 6) {
    body = (<>{S("jelly", lspan(6, 260, 320))}{shade}{box(tx("에너지는 ×2", "energy only ×2"), sp(f, wf(6, "2배") - 3), GOLD, 90)}</>);
  } else if (cur === 7) {
    body = (<>{S("jelly", lspan(7, 300, 359))}{shade}{box(tx(`로봇보다 ${cnt(7, 0, 1000, "천", 20)}배+ 효율`, `${cnt(7, 0, 1000, "천", 20)}× more efficient`), sp(f, at(7) + 3), GOLD, 66)}</>);
  } else if (cur === 8) {
    body = (<>{S("jelly", lspan(8, 60, 135))}{shade}{box(tx("뇌 ✕ · 통증 신경 ✕", "no brain · no pain"), sp(f, wf(8, "뇌도") - 3), PINK, 70)}</>);
  } else if (cur === 9) {
    body = (<>{S("jelly", lspan(9, 95, 135))}{shade}{box(tx("떼면 원래대로", "back to normal"), sp(f, wf(9, "원래") - 3), BLU, 80)}</>);
  } else if (cur === 10) {
    const k = lspan(10, 0, 130);
    body = (<>{S("hat", k)}{shade}{tag("hat", "a_hat", k, tx("3D 프린터 모자", "3D-PRINTED HAT"), tx("2024 · 짐칸 달린 유선형", "2024 · streamlined payload"), sp(f, wf(10, "모자") - 4), GOLD)}</>);
  } else if (cur === 11) {
    body = (<>{S("hat", lspan(11, 130, 220))}{shade}{box(tx("속도 ×4.5", "speed ×4.5"), sp(f, wf(11, "4.5") - 3), CYAN, 110)}</>);
  } else if (cur === 12) {
    body = (<>{S("hat", lspan(12, 220, 299))}{shade}{box(tx("마리당 약 $20", "about $20 each"), sp(f, wf(12, "20") - 3), GOLD, 90)}</>);
  } else if (cur === 13) {
    const k = lspan(13, 0, 150);
    body = (<>{S("swarm", k)}{shade}{tag("swarm", "a_deep", k, tx("심해 탐사", "DEEP-SEA PROBES"), tx("온도·산소 측정", "temperature · oxygen"), sp(f, wf(13, "깊은") - 4), CYAN)}</>);
  } else if (cur === 14) {
    body = (<>{S("swarm", lspan(14, 150, 299))}{shade}{box(tx("해파리 군단", "jellyfish army"), sp(f, wf(14, "군단") - 3), CYAN, 100)}</>);
  } else {
    const l = f - at(15);
    const total = Math.max(1, fr(tm.duration + 1.0) - at(15));
    const k = Math.round(lerp(150, OPEN_K, ease(l / total)));
    const tailOut = 1 - clamp01((t - (L(tm, 15).end + 0.25)) / 0.4);
    body = (<>{S("jelly", k)}{shade}<CommentCTA f={f} at={at(15)} lang={P.lang} out={tailOut} /></>);
  }

  return (
    <FilmStyle look={look}>
      <AbsoluteFill style={{ background: T.bg, fontFamily: SANS }}>
        <Backdrop hue="#0a1420" />
        {body}
        {cuts.map((c) => <LightSweep key={c} at={c - 4} dur={12} />)}
        <Captions tm={tm} />
        <Grain o={0.06} />
        {P.audio ? <Audio src={staticFile(P.audio)} /> : null}
      </AbsoluteFill>
    </FilmStyle>
  );
};

export const ThumbJelly: React.FC<FilmProps> = (P) => {
  const en = P.lang === "en";
  const k = Math.min(Math.max(0, (P.shots.jelly?.n || 1) - 1), 220);
  const stroke = (c: string, w: number) => ({ WebkitTextStroke: `${w}px ${c}`, paintOrder: "stroke fill" as any });
  return (
    <AbsoluteFill style={{ background: T.bg, fontFamily: SANS }}>
      <Shot id="jelly" shots={P.shots} from={0} local={k} dur={0} style={{ transform: "scale(1.15)", transformOrigin: "540px 1000px" }} />
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(2,5,10,0.85) 0%, transparent 36%, transparent 74%, rgba(2,5,10,0.6) 100%)" }} />
      <div style={{ position: "absolute", left: SAFE - 20, width: W - 2 * SAFE + 40, top: 150, textAlign: "center", lineHeight: 1.08 }}>
        <div style={{ fontSize: en ? 104 : 124, fontWeight: 900, color: "#fff", letterSpacing: -2, ...stroke("#000", 14), textShadow: "0 10px 30px rgba(0,0,0,0.7)" }}>{en ? "CYBORG" : "해파리에"}</div>
        <div style={{ fontSize: en ? 104 : 136, fontWeight: 900, color: CYAN, letterSpacing: -3, ...stroke("#000", 16), textShadow: "0 10px 30px rgba(0,0,0,0.7)" }}>{en ? "JELLYFISH" : "기계를 달았다"}</div>
      </div>
      <div style={{ position: "absolute", left: 0, right: 0, top: 1620, display: "flex", justifyContent: "center" }}>
        <div style={{ padding: "18px 40px", borderRadius: 18, background: RED, fontSize: en ? 50 : 56, fontWeight: 900, color: "#fff", transform: "rotate(-2deg)", boxShadow: "0 18px 40px rgba(0,0,0,0.55)" }}>{en ? "3× faster, 2× energy" : "3배 빨라졌다"}</div>
      </div>
    </AbsoluteFill>
  );
};
