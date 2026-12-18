// 2026-12-25~27 롱폼 "미친 핵 계획들"에서 뽑은 쇼츠 3편 (같은 3D 장면을 세로로 다시 렌더). 줄마다 [장면, 시작, 끝(720프레임 기준), 상자 글씨, 색].
// 끝에서 두 번째 줄 = 롱폼으로 보내는 카드, 마지막 줄 = 구독 CTA.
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

type Row = [string, number, number, string?, string?];
type Cfg = { hook: [string, string, string]; cut: [string, number]; rows: Row[]; look: string; open: [string, number] };
const make = (C: Cfg): React.FC<FilmProps> => (P) => {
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
  const isLink = cur === n - 2, isCta = cur === n - 1;
  if (isCta) {
    const l = f - at(cur); const total = Math.max(1, fr(tm.duration + 1.0) - at(cur));
    id = C.open[0]; k = (lerp(C.open[1] - 40, C.open[1], ease(l / total)) * ((P.shots[id]?.n || 720) - 1)) / 719;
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
              <div style={{ fontFamily: SANS, fontWeight: 900, fontSize: 58, color: "#111", lineHeight: 1.2 }}>전체 이야기 6분</div>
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
        <Captions tm={tm} />
        <Grain o={0.06} />
        {P.audio ? <Audio src={staticFile(P.audio)} /> : null}
      </AbsoluteFill>
    </FilmStyle>
  );
};

const ICE = "#9fe0ff", GREEN = "#7dffa8";
export const E20261225moonnuke = make({
  look: "select", hook: ["달에", "핵폭탄을", "쏘려 했다"], cut: ["lunar", 205], open: ["moon", 480],
  rows: [["moon", 226, 330], ["lunar", 0, 110, "A119 · 1958", GOLD], ["moon", 100, 225, "맨눈으로 보이게", ICE], ["launch", 60, 250, "소련 스푸트니크", RED], ["launch", 250, 520, "미사일로 달까지", GOLD],
    ["moon", 180, 226], ["moon", 226, 380, "지구에서 보이는 섬광", RED], ["lunar", 110, 196, "칼 세이건 · 24세", ICE], ["lunar", 196, 330, "먼지구름 계산", GOLD],
    ["lunar", 330, 560, "공기 없음 → 버섯구름 ✕", ICE], ["lunar", 560, 719, "1959 취소", RED], ["moon", 400, 560, "40년 비밀", GOLD], ["launch", 520, 719, "소련 E-4", RED], ["moon", 560, 719], ["moon", 0, 60]],
});
export const E20261226starfish = make({
  look: "terminal", hook: ["우주에서", "수소폭탄을", "터뜨렸다"], cut: ["hawaii", 100], open: ["orbit", 200],
  rows: [["orbit", 58, 140], ["launch", 100, 330, "스타피시 프라임", GOLD], ["orbit", 0, 60, "고도 400km", ICE], ["orbit", 60, 200, "1.4메가톤", RED], ["hawaii", 0, 95, "하와이 · 1,400km", ICE],
    ["hawaii", 95, 130, "밤 11시", GOLD], ["hawaii", 130, 200], ["hawaii", 150, 260, "가로등 약 300개 ✕", RED], ["hawaii", 260, 420, "전자기 펄스", RED],
    ["sats", 0, 180], ["sats", 180, 400, "인공 방사선 띠", PINK], ["sats", 400, 719, "위성 6개+ 고장", RED], ["orbit", 500, 719, "1963 조약", GREEN], ["hawaii", 420, 719], ["orbit", 0, 60]],
});
export const E20261227nukedig = make({
  look: "marker", hook: ["핵폭탄으로", "땅을", "팠다"], cut: ["canal", 130], open: ["sedan", 270],
  rows: [["sedan", 190, 280], ["canal", 130, 330, "플라우셰어", GOLD], ["sedan", 40, 110, "104킬로톤", RED], ["sedan", 110, 195], ["sedan", 195, 330, "흙 1,200만 톤", GOLD],
    ["sedan", 520, 719, "지름 390m", GOLD], ["canal", 0, 115, "제2 파나마 운하", ICE], ["canal", 115, 330], ["canal", 400, 719, "무산", RED],
    ["lake", 0, 120], ["lake", 300, 460, "1965 · 카자흐스탄", ICE], ["lake", 460, 600, "원자 호수", RED], ["lake", 600, 719, "지금도 방사능", RED], ["sedan", 230, 400], ["sedan", 0, 60]],
});

const thumb = (shot: string, k: number, ko: [string, string, string], enT: [string, string, string]): React.FC<FilmProps> => (P) => {
  const [a, b, band] = P.lang === "en" ? enT : ko;
  const stroke = (c: string, w: number) => ({ WebkitTextStroke: `${w}px ${c}`, paintOrder: "stroke fill" as any });
  return (
    <AbsoluteFill style={{ background: T.bg, fontFamily: SANS }}>
      <Shot id={shot} shots={P.shots} from={0} local={(k * ((P.shots[shot]?.n || 720) - 1)) / 719} dur={0} />
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(4,5,8,0.85) 0%, transparent 36%, transparent 72%, rgba(4,5,8,0.7) 100%)" }} />
      <div style={{ position: "absolute", left: SAFE - 20, width: W - 2 * SAFE + 40, top: 150, textAlign: "center", lineHeight: 1.08 }}>
        <div style={{ fontSize: 124, fontWeight: 900, color: "#fff", letterSpacing: -2, ...stroke("#000", 14) }}>{a}</div>
        <div style={{ fontSize: 136, fontWeight: 900, color: RED, letterSpacing: -3, ...stroke("#000", 16) }}>{b}</div>
      </div>
      <div style={{ position: "absolute", left: 0, right: 0, top: 1620, display: "flex", justifyContent: "center" }}>
        <div style={{ padding: "18px 40px", borderRadius: 18, background: RED, fontSize: 56, fontWeight: 900, color: "#fff", transform: "rotate(-2deg)" }}>{band}</div>
      </div>
    </AbsoluteFill>
  );
};
export const ThumbMoonnuke = thumb("moon", 330, ["달에", "핵폭탄을 쏘려 했다", "1958 미 공군 극비 계획"], ["THEY PLANNED", "TO NUKE THE MOON", "1958 secret USAF plan"]);
export const ThumbStarfish = thumb("orbit", 120, ["우주에서", "수소폭탄을", "하와이 하늘이 대낮처럼"], ["AN H-BOMB", "IN SPACE", "Hawaii's sky turned to day"]);
export const ThumbNukedig = thumb("sedan", 260, ["핵폭탄으로", "땅을 팠다", "흙 1,200만 톤"], ["THEY DUG", "WITH NUKES", "12 million tons of earth"]);
