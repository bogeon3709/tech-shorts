// 2026-12-21~23 롱폼 "죽음을 되돌리는 기술"에서 뽑은 쇼츠 3편 (같은 3D 장면을 세로로 다시 렌더). 줄마다 [장면, 시작, 끝, 상자 글씨, 색].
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
  const hook = cur === 0 ? 1 - clamp01((t - 2.8) / 0.3) : 0;
  const isLink = cur === n - 2, isCta = cur === n - 1;
  if (isCta) {
    const l = f - at(cur); const total = Math.max(1, fr(tm.duration + 1.0) - at(cur));
    id = C.open[0]; k = Math.round(lerp(C.open[1] - 40, C.open[1], ease(l / total)));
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
export const E20261221deadpig = make({
  look: "pop", hook: ["죽은 돼지가", "움직였다", ""], cut: ["flow", 150], open: ["pig", 215],
  rows: [["pig", 215, 260], ["pig", 0, 60, "심장 정지", RED], ["pig", 60, 90, "2022 · 예일대", BLU], ["pig", 90, 120, "1시간 대기", RED], ["pig", 120, 160, "오건엑스(OrganEx)", GOLD],
    ["flow", 0, 110], ["flow", 120, 220, "피가 다시 돈다", RED], ["pig", 150, 205, "심장 전기 신호 ✓", GREEN], ["flow", 220, 299, "간·신장 세포 작동", GOLD],
    ["pig", 212, 262, "머리·목 움직임", RED], ["pig", 262, 300], ["pig", 300, 330, "의식 활동 ✕", RED], ["pig", 330, 359], ["pig", 0, 60], ["pig", 175, 215]],
});
export const E20261222brainex = make({
  look: "marker", hook: ["죽은 뇌가", "다시 산소를", "먹었다"], cut: ["cells", 230], open: ["brain", 250],
  rows: [["brain", 250, 300], ["brain", 0, 40, "도축장 돼지 뇌", ICE], ["brain", 40, 70, "2019 · 예일대", BLU], ["cells", 0, 60, "몇 분이면 망가짐", RED], ["cells", 60, 100, "4시간 대기", RED],
    ["brain", 60, 110, "뇌 32개 → 브레인엑스", GOLD], ["brain", 110, 170, "산소 나르는 액체", RED], ["brain", 170, 260, "산소 + 포도당", GREEN], ["brain", 260, 320, "6시간", GREEN],
    ["cells", 110, 240, "세포 모양 멀쩡", GREEN], ["cells", 240, 299], ["brain", 320, 359, "의식 뇌파 ✕", RED], ["cells", 200, 299, "삶과 죽음 사이", GOLD], ["brain", 0, 60], ["brain", 210, 250]],
});
export const E20261223cryo = make({
  look: "select", hook: ["이 탱크 안에", "사람이", "들어 있다"], cut: ["cryo", 60], open: ["cryo", 300],
  rows: [["cryo", 300, 360], ["cryo", 0, 50, "알코어 · 애리조나", ICE], ["cryo", 50, 90, "사망 즉시 출동", RED], ["cryo", 90, 130, "일주일 냉각", ICE], ["cryo", 130, 180, "영하 196°C", ICE],
    ["cryo", 180, 220, "유리처럼 굳힘", ICE], ["cryo", 220, 260, "200명+", GOLD], ["cryo", 260, 300, "머리만 100명+", GOLD], ["cryo", 300, 340, "할 피니", GOLD],
    ["cryo", 340, 380], ["cryo", 380, 419, "되살린 사례 0", RED], ["cryo", 150, 200], ["cryo", 360, 419, "냉동인간 되시겠어요?", ICE], ["cryo", 0, 60], ["cryo", 260, 300]],
});

const thumb = (shot: string, k: number, ko: [string, string, string], enT: [string, string, string]): React.FC<FilmProps> => (P) => {
  const [a, b, band] = P.lang === "en" ? enT : ko;
  const stroke = (c: string, w: number) => ({ WebkitTextStroke: `${w}px ${c}`, paintOrder: "stroke fill" as any });
  return (
    <AbsoluteFill style={{ background: T.bg, fontFamily: SANS }}>
      <Shot id={shot} shots={P.shots} from={0} local={Math.min(Math.max(0, (P.shots[shot]?.n || 1) - 1), k)} dur={0} />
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
export const ThumbDeadpig = thumb("pig", 240, ["죽은 돼지가", "움직였다", "죽은 지 1시간 뒤"], ["A DEAD PIG", "MOVED", "1 hour after death"]);
export const ThumbBrainex = thumb("brain", 300, ["죽은 뇌가", "다시 숨쉬었다", "도축장 돼지 뇌 · 4시간 뒤"], ["DEAD BRAINS", "REVIVED", "4 hours after death"]);
export const ThumbCryo = thumb("cryo", 330, ["이 탱크 안에", "사람이 있다", "영하 196°C"], ["PEOPLE INSIDE", "THESE TANKS", "-196°C"]);
