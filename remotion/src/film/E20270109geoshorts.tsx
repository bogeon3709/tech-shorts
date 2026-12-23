// 2027-01-09~11 '지구 개조' 쇼츠 3편 (30~40초, 밝은 첫 화면, 끝 장면이 첫 장면으로 이어짐). 장면은 롱폼 3D 를 세로로 다시 렌더.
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

type Row = [string, number, number, string?, string?];
type Cfg = { hook: [string, string, string]; cut: [string, number]; rows: Row[]; look: string; open: [string, number]; link?: boolean; full?: string; span?: number };
export const make = (C: Cfg): React.FC<FilmProps> => (P) => {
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
  // 빛 지나가는 효과는 '장면이 실제로 바뀔 때만' (같은 장면에서 문장만 바뀔 땐 없음)
  const rowShot = (i: number) => (i === n - 1 ? C.open[0] : C.rows[Math.min(i, C.rows.length - 1)][0]);
  const cuts = [24, 48, ...Array.from({ length: n }, (_, i) => i).filter((i) => i > 0 && rowShot(i) !== rowShot(i - 1)).map(at)];
  const look = (P.style as Look) || (C.look as Look);
  const shade = <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(4,5,8,0.8) 0%, transparent 25%, transparent 70%, rgba(4,5,8,0.82) 100%)" }} />;
    const cur = (() => { let i = 0; for (let k = 0; k < n; k++) if (t >= s(k) - 0.05) i = k; return i; })();
  const tag = (shot: string, a: string, k: number, text: string, sub: string, on: number, color = GOLD) => {
    const p = pick(anc[shot]?.[a], k) || [540, 900];
    return <MonoTag ax={p[0]} ay={p[1]} x={SAFE} y={1400} text={text} sub={sub} on={on} color={color} />;
  };
  const box = (text: string, on: number, color = GOLD, size = 72) => <CounterBox x={540} y={1420} text={text} on={on} size={size} color={color} />;
  const S = (id: string, k: number) => <Shot id={id} shots={P.shots} from={0} local={k} dur={0} />;

  const cnt = (li: number, from: number, to: number, needle: string, dur = 24) => Math.round(lerp(from, to, ease(clamp01((f - Math.min(wf(li, needle) - 6, at(li) + 12)) / Math.max(dur, wf(li, needle) - at(li))))));
  const row = C.rows[Math.min(cur, C.rows.length - 1)];
  let id = row[0];
  let k = lspan(cur, row[1], row[2]);
  if (cur === 0) {
    if (f >= 24 && f < 48) { id = C.cut[0]; k = C.cut[1] + (f - 24); }
  }
  k = (k * ((P.shots[id]?.n || 720) - 1)) / 719;   // 표는 720프레임 기준
  const hook = cur === 0 ? 1 - clamp01((t - 2.8) / 0.3) : 0;
  const isLink = C.link !== false && cur === n - 2, isCta = cur === n - 1;
  if (isCta) {
    const l = f - at(cur); const total = Math.max(1, fr(tm.duration + 1.0) - at(cur));
    id = C.open[0]; k = (lerp(C.open[1] - (C.span || 40), C.open[1], ease(l / total)) * ((P.shots[id]?.n || 720) - 1)) / 719;
  }
  const tailOut = 1 - clamp01((t - (L(tm, n - 1).end + 0.25)) / 0.4);
  const body = (
    <>
      {S(id, k)}
      {shade}
      {hook > 0 && (
        <div style={{ position: "absolute", left: SAFE, width: W - 2 * SAFE, top: 640, textAlign: "center", opacity: hook }}>
          <div style={{ fontFamily: SANS, fontWeight: 900, fontSize: 112, lineHeight: 1.08, color: "#fff", WebkitTextStroke: "12px #000", paintOrder: "stroke fill" as any,
            textShadow: "0 12px 40px rgba(0,0,0,0.8)" }}>{C.hook[0]}<br /><span style={{ color: RED }}>{C.hook[1]}</span>{C.hook[2] ? <><br />{C.hook[2]}</> : null}</div>
        </div>
      )}
      {!hook && !isLink && !isCta && row[3] ? box(tx(row[3], row[3]), sp(f, at(cur) + 4), row[4] || GOLD, row[3].length > 9 ? 62 : 80) : null}
      {isLink && (() => {
        const on = sp(f, at(cur) + 3);
        return (
          <div style={{ position: "absolute", left: SAFE, width: W - 2 * SAFE, top: 1250, display: "flex", justifyContent: "center", opacity: on, transform: `translateY(${(1 - on) * 40}px)` }}>
            <div style={{ background: "#fff", borderRadius: 26, padding: "26px 40px", textAlign: "center", boxShadow: "0 24px 60px rgba(0,0,0,0.6)" }}>
              <div style={{ fontFamily: SANS, fontWeight: 900, fontSize: 58, color: "#111", lineHeight: 1.2 }}>전체 이야기 {C.full || "6분"}</div>
              <div style={{ fontFamily: SANS, fontWeight: 900, fontSize: 52, color: "#e02424", lineHeight: 1.2 }}>▼ 아래 관련 영상</div>
            </div>
          </div>
        );
      })()}
      {isCta ? <CommentCTA f={f} at={at(cur)} lang={P.lang} out={tailOut} /> : null}
    </>
  );

  return (
    <FilmStyle look={look}>
      <AbsoluteFill style={{ background: T.bg, fontFamily: SANS }}>
        <Backdrop hue="#0e1014" />
        {body}
        {cuts.map((c) => <LightSweep key={c} at={c - 4} dur={12} />)}
        {cuts.map((c) => (f >= c - 1 && f < c + 7 ? <AbsoluteFill key={"fl" + c} style={{ background: "#fff", opacity: 0.5 * (1 - (f - c + 1) / 8) }} /> : null))}
        <Captions tm={tm} />
        <Grain o={0.06} />
        {P.audio ? <Audio src={staticFile(P.audio)} /> : null}
      </AbsoluteFill>
    </FilmStyle>
  );
};

const ICE = "#9fe0ff", GREEN = "#7dffa8";
export const E20270109icecarrier = make({
  look: "select", hook: ["얼음으로", "항공모함을", "만들려 했다"], cut: ["bullet", 470], open: ["carrier", 110],
  rows: [["carrier", 110, 260], ["uboat", 180, 480, "2차 대전 · 영국", GOLD], ["bullet", 330, 430, "파이크리트", GOLD], ["bullet", 90, 300, "그냥 얼음: 산산조각", RED],
    ["bullet", 440, 640, "파이크리트: 튕김", ICE], ["carrier", 300, 719, "600m · 220만 톤", ICE], ["lake", 0, 300, "캐나다 시험선", GOLD], ["carrier", 420, 620, "냉동 비용 폭증", RED],
    ["lake", 300, 719, "여름 세 번", GOLD], ["carrier", 0, 110], ["carrier", 70, 110]],
});
export const E20270110drainsea = make({
  look: "select", hook: ["지중해를", "말려 버리려", "했다"], cut: ["gibraltar", 560], open: ["drain", 560],
  rows: [["drain", 560, 719], ["gibraltar", 0, 200, "1928 · 독일 건축가", GOLD], ["gibraltar", 200, 450, "지브롤터 댐", GOLD], ["drain", 0, 350, "수면 −200m", ICE],
    ["drain", 350, 600, "한반도 2배+ 새 땅", GREEN], ["earth", 0, 250, "유럽 + 아프리카", GOLD], ["earth", 250, 450, "아틀란트로파", GOLD], ["gibraltar", 450, 719, "24년", GOLD],
    ["drain", 420, 560], ["drain", 520, 560]],
});
export const E20270111mudwar = make({
  look: "select", hook: ["미군이", "비를 무기로", "썼다"], cut: ["seeding", 470], open: ["jungle", 335],
  rows: [["jungle", 335, 480], ["seeding", 100, 350, "구름에 요오드화은", ICE], ["seeding", 350, 600, "장마 +1달", ICE], ["jungle", 150, 330, "보급로 → 진흙탕", RED],
    ["seeding", 0, 200, "5년 · 하루 2번", GOLD], ["jungle", 420, 650, "\"전쟁 말고 진흙을\"", GREEN], ["jungle", 600, 719, "기자들의 폭로", RED], ["earth", 150, 400, "1977 날씨 무기 금지", GREEN],
    ["seeding", 500, 719], ["jungle", 295, 335]],
});

export const thumb = (shot: string, k: number, ko: [string, string, string], enT: [string, string, string]): React.FC<FilmProps> => (P) => {
  const [a, b, band] = P.lang === "en" ? enT : ko;
  const stroke = (c: string, w: number) => ({ WebkitTextStroke: `${w}px ${c}`, paintOrder: "stroke fill" as any });
  return (
    <AbsoluteFill style={{ background: T.bg, fontFamily: SANS }}>
      <Shot id={shot} shots={P.shots} from={0} local={(k * ((P.shots[shot]?.n || 720) - 1)) / 719} dur={0} />
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(4,5,8,0.85) 0%, transparent 36%, transparent 72%, rgba(4,5,8,0.7) 100%)" }} />
      <div style={{ position: "absolute", left: SAFE - 20, width: W - 2 * SAFE + 40, top: 150, textAlign: "center", lineHeight: 1.08 }}>
        <div style={{ fontSize: 124, fontWeight: 900, color: "#fff", letterSpacing: -2, ...stroke("#000", 14) }}>{a}</div>
        <div style={{ fontSize: b.length > 7 ? 112 : 136, fontWeight: 900, color: RED, letterSpacing: -3, ...stroke("#000", 16) }}>{b}</div>
      </div>
      <div style={{ position: "absolute", left: 0, right: 0, top: 1620, display: "flex", justifyContent: "center" }}>
        <div style={{ padding: "18px 40px", borderRadius: 18, background: RED, fontSize: 56, fontWeight: 900, color: "#fff", transform: "rotate(-2deg)" }}>{band}</div>
      </div>
    </AbsoluteFill>
  );
};
export const ThumbIcecarrier = thumb("carrier", 150, ["얼음으로", "항공모함을 만들려 했다", "실제 2차대전 계획"], ["AN AIRCRAFT", "CARRIER OF ICE", "a real WW2 plan"]);
export const ThumbDrainsea = thumb("drain", 600, ["지중해를", "말려 버리려 했다", "1928년 실제 계획"], ["THE PLAN TO", "DRAIN A SEA", "a real 1928 plan"]);
export const ThumbMudwar = thumb("jungle", 470, ["미군이", "비를 무기로 썼다", "베트남전 실제 작전"], ["THE US USED", "RAIN AS A WEAPON", "a real Vietnam War op"]);
