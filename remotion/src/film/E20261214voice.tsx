// 2026-12-14 죽은 사람 목소리 편 ("죽은 사람 목소리, 3초면 돌아온다"). 자막·라벨 세트 = marker (직전 바퀴벌레 편은 terminal).
// 규칙: 화면 전체 줌 없음, 첫 3초 훅 글씨 + 빠른 컷, 마지막 줄 구독·좋아요·댓글 고정 + 첫 장면으로 루프.
import React from "react";
import { AbsoluteFill, Audio, staticFile, useCurrentFrame } from "remotion";
import {
  Backdrop, Captions, CommentCTA, CounterBox, FilmProps, FilmStyle, FPS, Grain, L, LightSweep, Look, MonoTag,
  SANS, SAFE, Shot, T, W, clamp01, ease, fr, lerp, sp,
} from "./kit";

const GOLD = "#ffc46b";
const RED = "#ff4d4d";
const BLU = "#8fc8ff";
const pick = (tr: number[][] | undefined, k: number) => (tr && tr.length ? tr[Math.max(0, Math.min(tr.length - 1, Math.round(k)))] : undefined);

export const E20261214voice: React.FC<FilmProps> = (P) => {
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
  const look = (P.style as Look) || "marker";
  const shade = <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(4,5,8,0.8) 0%, transparent 25%, transparent 70%, rgba(4,5,8,0.82) 100%)" }} />;
  const OPEN_K = 180;
  const cur = (() => { let i = 0; for (let k = 0; k < n; k++) if (t >= s(k) - 0.05) i = k; return i; })();
  const tag = (shot: string, a: string, k: number, text: string, sub: string, on: number, color = GOLD) => {
    const p = pick(anc[shot]?.[a], k) || [540, 900];
    return <MonoTag ax={p[0]} ay={p[1]} x={SAFE} y={1400} text={text} sub={sub} on={on} color={color} />;
  };
  const box = (text: string, on: number, color = GOLD, size = 72) => <CounterBox x={540} y={1420} text={text} on={on} size={size} color={color} />;
  const S = (id: string, k: number) => <Shot id={id} shots={P.shots} from={0} local={k} dur={0} />;

  let body: React.ReactNode = null;
  if (cur === 0) {
    // 0~0.8초 빛 입자 할머니 / 0.8~1.6초 스피커 빛 고리 / 이후 다시 할머니 (반짝이다 흩어지기 직전)
    const k = f < 24 ? OPEN_K + f * 0.5 : f < 48 ? 200 + (f - 24) * 1.0 : Math.min(229, 192 + (f - 48) * 0.6);
    const id = f >= 24 && f < 48 ? "room" : "ghost";
    const hook = 1 - clamp01((t - 2.8) / 0.3);
    body = (
      <>
        {S(id, k)}
        {shade}
        {hook > 0 && (
          <div style={{ position: "absolute", left: SAFE, width: W - 2 * SAFE, top: 640, textAlign: "center", opacity: hook }}>
            <div style={{ fontFamily: SANS, fontWeight: 900, fontSize: en ? 110 : 124, lineHeight: 1.05, color: "#fff", WebkitTextStroke: "12px #000", paintOrder: "stroke fill" as any,
              textShadow: "0 12px 40px rgba(0,0,0,0.8)" }}>{tx("이 목소리,", "THIS VOICE'S")}<br /><span style={{ color: GOLD }}>{tx("주인이 없다", "OWNER IS GONE")}</span></div>
          </div>
        )}
      </>
    );
  } else if (cur === 1) {
    body = (<>{S("ghost", lspan(1, 229, 299))}{shade}{box(tx("AI가 되살린 목소리", "A voice rebuilt by AI"), sp(f, wf(1, "되살린") - 3), GOLD, 66)}</>);
  } else if (cur === 2) {
    body = (<>{S("room", lspan(2, 0, 100))}{shade}{box(tx("2022 · 아마존 AI 스피커", "2022 · Amazon smart speaker"), sp(f, at(2) + 3), BLU, 60)}</>);
  } else if (cur === 3) {
    const k = lspan(3, 100, 180);
    body = (<>{S("room", k)}{shade}{tag("room", "a_book", k, tx("오즈의 마법사", "THE WIZARD OF OZ"), tx("\"할머니, 마저 읽어 줘\"", "\"Grandma, keep reading\""), sp(f, wf(3, "오즈") - 4))}</>);
  } else if (cur === 4) {
    const k = lspan(4, 180, 299);
    body = (<>{S("room", k)}{shade}{tag("room", "a_speaker", k, tx("할머니 목소리", "GRANDMA'S VOICE"), tx("고인의 목소리로 낭독", "read in her late voice"), sp(f, wf(4, "할머니") - 4))}</>);
  } else if (cur === 5) {
    body = (<>{S("wave", lspan(5, 35, 85))}{shade}{box(tx("녹음 1분 미만", "< 1 min of audio"), sp(f, wf(5, "1분") - 3), BLU, 84)}</>);
  } else if (cur === 6) {
    const sec = Math.round(lerp(60, 3, ease(clamp01((f - wf(6, "3초")) / 20))));
    body = (<>{S("wave", lspan(6, 85, 120))}{shade}{box(tx(`${sec}초`, `${sec} sec`), sp(f, at(6) + 3), sec <= 3 ? RED : BLU, 110)}</>);
  } else if (cur === 7) {
    body = (<>{S("wave", lspan(7, 120, 190))}{shade}{box(tx("말투 + 감정까지", "tone + emotion"), sp(f, wf(7, "감정") - 3), GOLD, 72)}</>);
  } else if (cur === 8) {
    const k = lspan(8, 190, 250);
    body = (<>{S("wave", k)}{shade}{tag("wave", "a_cloud", k, tx("소리 조각", "SOUND TOKENS"), tx("목소리를 잘게 쪼갠 단위", "voice cut into tiny units"), sp(f, wf(8, "조각") - 4), BLU)}</>);
  } else if (cur === 9) {
    body = (<>{S("wave", lspan(9, 250, 419))}{shade}{box(tx("한 번도 안 한 말", "words never spoken"), sp(f, wf(9, "한") - 3), GOLD, 72)}</>);
  } else if (cur === 10) {
    body = (<>{S("ghost", lspan(10, 0, 120))}{shade}{box(tx("사진 1장 + 목소리 10초", "1 photo + 10 sec voice"), sp(f, wf(10, "사진") - 3), GOLD, 62)}</>);
  } else if (cur === 11) {
    body = (<>{S("ghost", lspan(11, 120, 229))}{shade}{box(tx("결혼식 축하 인사", "a wedding message"), sp(f, wf(11, "결혼식") - 3), GOLD, 72)}</>);
  } else if (cur === 12) {
    const k = lspan(12, 0, 140);
    body = (<>{S("phone", k)}{shade}{tag("phone", "a_wave", k, tx("가짜 목소리", "FAKE VOICE"), tx("가족 목소리 사기", "family-voice scam"), sp(f, wf(12, "가짜") - 4), RED)}</>);
  } else if (cur === 13) {
    body = (<>{S("phone", lspan(13, 140, 239))}{shade}{box(tx("진짜? 가짜?", "real? or fake?"), sp(f, wf(13, "진짜") - 3), RED, 96)}</>);
  } else if (cur === 14) {
    body = (<>{S("room", lspan(14, 200, 299))}{shade}{box(tx("다시 듣고 싶나요?", "would you listen?"), sp(f, wf(14, "떠난") - 3), GOLD, 70)}</>);
  } else {
    const l = f - at(15);
    const total = Math.max(1, fr(tm.duration + 1.0) - at(15));
    const k = Math.round(lerp(110, OPEN_K, ease(l / total)));
    const tailOut = 1 - clamp01((t - (L(tm, 15).end + 0.25)) / 0.4);
    body = (<>{S("ghost", k)}{shade}<CommentCTA f={f} at={at(15)} lang={P.lang} out={tailOut} /></>);
  }

  return (
    <FilmStyle look={look}>
      <AbsoluteFill style={{ background: T.bg, fontFamily: SANS }}>
        <Backdrop hue="#12141c" />
        {body}
        {cuts.map((c) => <LightSweep key={c} at={c - 4} dur={12} />)}
        <Captions tm={tm} />
        <Grain o={0.06} />
        {P.audio ? <Audio src={staticFile(P.audio)} /> : null}
      </AbsoluteFill>
    </FilmStyle>
  );
};

export const ThumbVoice: React.FC<FilmProps> = (P) => {
  const en = P.lang === "en";
  const k = Math.min(Math.max(0, (P.shots.ghost?.n || 1) - 1), 190);
  const stroke = (c: string, w: number) => ({ WebkitTextStroke: `${w}px ${c}`, paintOrder: "stroke fill" as any });
  return (
    <AbsoluteFill style={{ background: T.bg, fontFamily: SANS }}>
      <Shot id="ghost" shots={P.shots} from={0} local={k} dur={0} style={{ transform: "scale(1.15)", transformOrigin: "540px 1100px" }} />
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(4,5,8,0.85) 0%, transparent 36%, transparent 74%, rgba(4,5,8,0.6) 100%)" }} />
      <div style={{ position: "absolute", left: SAFE - 20, width: W - 2 * SAFE + 40, top: 150, textAlign: "center", lineHeight: 1.08 }}>
        <div style={{ fontSize: en ? 104 : 124, fontWeight: 900, color: "#fff", letterSpacing: -2, ...stroke("#000", 14), textShadow: "0 10px 30px rgba(0,0,0,0.7)" }}>{en ? "A DEAD VOICE" : "죽은 사람 목소리"}</div>
        <div style={{ fontSize: en ? 110 : 140, fontWeight: 900, color: GOLD, letterSpacing: -3, ...stroke("#000", 16), textShadow: "0 10px 30px rgba(0,0,0,0.7)" }}>{en ? "BACK IN 3 SEC" : "3초면 부활"}</div>
      </div>
      <div style={{ position: "absolute", left: 0, right: 0, top: 1620, display: "flex", justifyContent: "center" }}>
        <div style={{ padding: "18px 40px", borderRadius: 18, background: RED, fontSize: en ? 50 : 56, fontWeight: 900, color: "#fff", transform: "rotate(-2deg)", boxShadow: "0 18px 40px rgba(0,0,0,0.55)" }}>{en ? "AI read grandma's book" : "AI가 할머니 목소리로"}</div>
      </div>
    </AbsoluteFill>
  );
};
