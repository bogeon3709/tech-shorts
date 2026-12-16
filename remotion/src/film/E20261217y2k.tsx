// 2026-12-17 Y2K 편 ("2000년 되면 핵전쟁 난다던 그 버그"). 자막·라벨 세트 = terminal (직전 해파리 편은 select).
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

export const E20261217y2k: React.FC<FilmProps> = (P) => {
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
  const look = (P.style as Look) || "terminal";
  const shade = <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(4,5,8,0.8) 0%, transparent 25%, transparent 70%, rgba(4,5,8,0.82) 100%)" }} />;
  const OPEN_K = 150;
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
    // 0~0.8초 자정 경보 상황실 / 0.8~1.6초 열리는 격납고 / 이후 다시 상황실
    const k = f < 24 ? OPEN_K + f : f < 48 ? 120 + (f - 24) : Math.min(250, 174 + (f - 48) * 0.7);
    const id = f >= 24 && f < 48 ? "silo" : "warroom";
    const hook = 1 - clamp01((t - 2.8) / 0.3);
    body = (
      <>
        {S(id, k)}
        {shade}
        {hook > 0 && (
          <div style={{ position: "absolute", left: SAFE, width: W - 2 * SAFE, top: 640, textAlign: "center", opacity: hook }}>
            <div style={{ fontFamily: SANS, fontWeight: 900, fontSize: en ? 100 : 112, lineHeight: 1.08, color: "#fff", WebkitTextStroke: "12px #000", paintOrder: "stroke fill" as any,
              textShadow: "0 12px 40px rgba(0,0,0,0.8)" }}>{tx("2000년 0시,", "MIDNIGHT, 2000:")}<br /><span style={{ color: RED }}>{tx("핵미사일이", "NUKES WOULD")}</span><br />{tx("날아간다?", "LAUNCH?")}</div>
          </div>
        )}
      </>
    );
  } else if (cur === 1) {
    body = (<>{S("silo", lspan(1, 0, 120))}{shade}{box(tx("소문: 저절로 발사?", "rumor: self-launch?"), sp(f, wf(1, "핵미사일") - 3), RED, 72)}</>);
  } else if (cur === 2) {
    body = (<>{S("digits", lspan(2, 0, 40))}{shade}{box(tx("연도 = 두 자리", "year = 2 digits"), sp(f, wf(2, "두") - 3), GOLD, 80)}</>);
  } else if (cur === 3) {
    const k = lspan(3, 40, 58);
    body = (<>{S("digits", k)}{shade}{tag("digits", "a_digits", k, tx("1999 → 99", "1999 → 99"), tx("앞 두 자리는 버림", "first two digits dropped"), sp(f, wf(3, "99") - 4), GOLD)}</>);
  } else if (cur === 4) {
    body = (<>{S("digits", lspan(4, 58, 199))}{shade}{box(tx("00 = 1900년?!", "00 = 1900?!"), sp(f, wf(4, "1900") - 3), RED, 92)}</>);
  } else if (cur === 5) {
    body = (<>{S("silo", lspan(5, 120, 239))}{shade}{box(tx("은행 · 비행기 · 전기", "banks · planes · power"), sp(f, wf(5, "은행") - 3), RED, 66)}</>);
  } else if (cur === 6) {
    body = (<>{S("warroom", lspan(6, 0, 70))}{shade}{box(tx("냉전의 적을 초대", "inviting the rival"), sp(f, wf(6, "러시아") - 3), BLU, 78)}</>);
  } else if (cur === 7) {
    const k = lspan(7, 70, 149);
    body = (<>{S("warroom", k)}{shade}{tag("warroom", "a_officers", k, tx("미군 + 러시아 장교", "US + RUSSIAN OFFICERS"), tx("1999.12.30~ 콜로라도", "from Dec 30, 1999 · Colorado"), sp(f, wf(7, "나란히") - 4), BLU)}</>);
  } else if (cur === 8) {
    const k = lspan(8, 150, 230);
    body = (<>{S("warroom", k)}{shade}{tag("warroom", "a_arc", k, tx("오경보 방지", "NO FALSE ALARMS"), tx("버그 ≠ 핵 공격", "a glitch is not an attack"), sp(f, wf(8, "착각") - 4), RED)}</>);
  } else if (cur === 9) {
    body = (<>{S("warroom", lspan(9, 230, 290))}{shade}{box(tx(`약 $${cnt(9, 0, 3000, "3천억", 24)}억`, `~$${cnt(9, 0, 300, "3천억", 24)} billion`), sp(f, at(9) + 3), GOLD, 96)}</>);
  } else if (cur === 10) {
    body = (<>{S("warroom", lspan(10, 290, 359))}{shade}{box(tx("이상 없음", "all clear"), sp(f, wf(10, "멀쩡") - 3), "#7dffa8", 100)}</>);
  } else if (cur === 11) {
    body = (<>{S("silo", lspan(11, 0, 40))}{shade}{box(tx("일본 원전: 예비 장비로 정상", "Japan plant: backups held"), sp(f, wf(11, "원전") - 3), GOLD, 56)}</>);
  } else if (cur === 12) {
    body = (<>{S("digits", lspan(12, 200, 250))}{shade}{box(tx("2038.1.19", "Jan 19, 2038"), sp(f, wf(12, "2038") - 3), RED, 100)}</>);
  } else if (cur === 13) {
    const v = cnt(13, 0, 2147483647, "21억", 70);
    body = (<>{S("digits", lspan(13, 250, 335))}{shade}{box(`${v.toLocaleString("en-US")}${tx("초", " s")}`, sp(f, at(13) + 3), BLU, 70)}</>);
  } else if (cur === 14) {
    body = (<>{S("digits", lspan(14, 335, 419))}{shade}{box(tx("→ 1901년", "→ 1901"), sp(f, wf(14, "1901") - 3), RED, 110)}</>);
  } else {
    const l = f - at(15);
    const total = Math.max(1, fr(tm.duration + 1.0) - at(15));
    const k = Math.round(lerp(100, OPEN_K, ease(l / total)));
    const tailOut = 1 - clamp01((t - (L(tm, 15).end + 0.25)) / 0.4);
    body = (<>{S("warroom", k)}{shade}<CommentCTA f={f} at={at(15)} lang={P.lang} out={tailOut} /></>);
  }

  return (
    <FilmStyle look={look}>
      <AbsoluteFill style={{ background: T.bg, fontFamily: SANS }}>
        <Backdrop hue="#120a0a" />
        {body}
        {cuts.map((c) => <LightSweep key={c} at={c - 4} dur={12} />)}
        <Captions tm={tm} />
        <Grain o={0.06} />
        {P.audio ? <Audio src={staticFile(P.audio)} /> : null}
      </AbsoluteFill>
    </FilmStyle>
  );
};

export const ThumbY2k: React.FC<FilmProps> = (P) => {
  const en = P.lang === "en";
  const k = Math.min(Math.max(0, (P.shots.warroom?.n || 1) - 1), 200);
  const stroke = (c: string, w: number) => ({ WebkitTextStroke: `${w}px ${c}`, paintOrder: "stroke fill" as any });
  return (
    <AbsoluteFill style={{ background: T.bg, fontFamily: SANS }}>
      <Shot id="warroom" shots={P.shots} from={0} local={k} dur={0} style={{ transform: "scale(1.1)", transformOrigin: "540px 900px" }} />
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(4,3,3,0.85) 0%, transparent 36%, transparent 70%, rgba(4,3,3,0.75) 100%)" }} />
      <div style={{ position: "absolute", left: SAFE - 20, width: W - 2 * SAFE + 40, top: 130, textAlign: "center", lineHeight: 1.08 }}>
        <div style={{ fontSize: en ? 100 : 120, fontWeight: 900, color: "#fff", letterSpacing: -2, ...stroke("#000", 14), textShadow: "0 10px 30px rgba(0,0,0,0.7)" }}>{en ? "Y2K: NUCLEAR" : "2000년 0시"}</div>
        <div style={{ fontSize: en ? 100 : 136, fontWeight: 900, color: RED, letterSpacing: -3, ...stroke("#000", 16), textShadow: "0 10px 30px rgba(0,0,0,0.7)" }}>{en ? "WAR RUMOR" : "핵전쟁 소문"}</div>
      </div>
      <div style={{ position: "absolute", left: 0, right: 0, top: 1620, display: "flex", justifyContent: "center" }}>
        <div style={{ padding: "18px 40px", borderRadius: 18, background: RED, fontSize: en ? 50 : 56, fontWeight: 900, color: "#fff", transform: "rotate(-2deg)", boxShadow: "0 18px 40px rgba(0,0,0,0.55)" }}>{en ? "and 2038 is next" : "진짜는 2038년"}</div>
      </div>
    </AbsoluteFill>
  );
};
