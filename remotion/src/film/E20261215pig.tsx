// 2026-12-15 돼지 신장 편 ("사람 몸에 돼지 신장을 넣었더니"). 자막·라벨 세트 = pop (직전 목소리 편은 marker).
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
const pick = (tr: number[][] | undefined, k: number) => (tr && tr.length ? tr[Math.max(0, Math.min(tr.length - 1, Math.round(k)))] : undefined);

export const E20261215pig: React.FC<FilmProps> = (P) => {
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
  const look = (P.style as Look) || "pop";
  const shade = <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(4,5,8,0.8) 0%, transparent 25%, transparent 70%, rgba(4,5,8,0.82) 100%)" }} />;
  const OPEN_K = 120;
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
    // 0~0.8초 신장에 피가 돎 / 0.8~1.6초 항체 공격 세포 / 이후 다시 신장 (붉게 살아남)
    const k = f < 24 ? OPEN_K + f : f < 48 ? 120 + (f - 24) : Math.min(230, 144 + (f - 48) * 0.8);
    const id = f >= 24 && f < 48 ? "cell" : "kidney";
    const hook = 1 - clamp01((t - 2.8) / 0.3);
    body = (
      <>
        {S(id, k)}
        {shade}
        {hook > 0 && (
          <div style={{ position: "absolute", left: SAFE, width: W - 2 * SAFE, top: 640, textAlign: "center", opacity: hook }}>
            <div style={{ fontFamily: SANS, fontWeight: 900, fontSize: en ? 100 : 112, lineHeight: 1.08, color: "#fff", WebkitTextStroke: "12px #000", paintOrder: "stroke fill" as any,
              textShadow: "0 12px 40px rgba(0,0,0,0.8)" }}>{tx("돼지 신장이", "A PIG KIDNEY")}<br /><span style={{ color: PINK }}>{tx("사람 몸 안에서", "INSIDE A HUMAN")}</span><br />{tx("일한다", "IS WORKING")}</div>
          </div>
        )}
      </>
    );
  } else if (cur === 1) {
    body = (<>{S("kidney", lspan(1, 230, 280))}{shade}{box(tx("진짜 돼지 장기", "a real pig organ"), sp(f, wf(1, "진짜") - 3), PINK, 80)}</>);
  } else if (cur === 2) {
    body = (<>{S("kidney", lspan(2, 0, 60))}{shade}{box(tx("2024.3 · 미국 보스턴", "Mar 2024 · Boston"), sp(f, at(2) + 3), BLU, 66)}</>);
  } else if (cur === 3) {
    const k = lspan(3, 60, 120);
    body = (<>{S("kidney", k)}{shade}{tag("kidney", "a_kidney", k, tx("유전자 편집 돼지 신장", "GENE-EDITED PIG KIDNEY"), tx("크리스퍼로 고친 돼지에서", "from a CRISPR-edited pig"), sp(f, wf(3, "유전자") - 4), PINK)}</>);
  } else if (cur === 4) {
    body = (<>{S("cell", lspan(4, 0, 130))}{shade}{box(tx("즉시 거부 반응", "instant rejection"), sp(f, wf(4, "공격") - 3), RED, 78)}</>);
  } else if (cur === 5) {
    const k = lspan(5, 130, 168);
    body = (<>{S("cell", k)}{shade}{tag("cell", "a_sugar", k, tx("설탕 사슬", "SUGAR COAT"), tx("면역이 노리는 표적", "what immunity targets"), sp(f, wf(5, "설탕") - 4), PINK)}</>);
  } else if (cur === 6) {
    body = (<>{S("dna", lspan(6, 0, 90))}{shade}{box(tx(`편집 ${cnt(6, 0, 69, "69")}곳`, `${cnt(6, 0, 69, "69")} edits`), sp(f, at(6) + 3), GOLD, 96)}</>);
  } else if (cur === 7) {
    const minus = f >= wf(7, "3") - 3; const plus = f >= wf(7, "7") - 3;
    body = (<>{S("dna", lspan(7, 90, 250))}{shade}{box(`${minus ? tx("돼지 유전자 −3", "pig genes −3") : ""}${plus ? tx("  ·  사람 +7", "  ·  human +7") : ""}`, sp(f, wf(7, "3") - 3), plus ? GOLD : RED, 60)}</>);
  } else if (cur === 8) {
    const k = lspan(8, 250, 359);
    body = (<>{S("dna", k)}{shade}{tag("dna", "a_virus", k, tx("바이러스 59개 OFF", "59 VIRUSES OFF"), tx("돼지 DNA 속 레트로바이러스", "retroviruses in pig DNA"), sp(f, wf(8, "바이러스") - 4), "#7dffa8")}</>);
  } else if (cur === 9) {
    const k = lspan(9, 240, 335);
    body = (<>{S("kidney", k)}{shade}{tag("kidney", "a_ureter", k, tx("소변 생성", "MAKING URINE"), tx("수술 직후부터 작동", "working right after surgery"), sp(f, wf(9, "소변") - 4), GOLD)}</>);
  } else if (cur === 10) {
    body = (<>{S("kidney", lspan(10, 120, 210))}{shade}{box(tx(`${cnt(10, 0, 271, "271", 30)}일`, `${cnt(10, 0, 271, "271", 30)} days`), sp(f, at(10) + 3), PINK, 110)}</>);
  } else if (cur === 11) {
    body = (<>{S("cell", lspan(11, 210, 299))}{shade}{box(tx("투석 없이 9개월", "9 months, no dialysis"), sp(f, wf(11, "투석") - 3), GOLD, 72)}</>);
  } else if (cur === 12) {
    body = (<>{S("queue", lspan(12, 0, 200))}{shade}{box(tx(`대기 ${cnt(12, 0, 100, "10만", 26)},000명+`.replace("대기 0,000", "대기 0"), `${cnt(12, 0, 100, "10만", 26)},000+ waiting`), sp(f, at(12) + 3), BLU, 72)}</>);
  } else if (cur === 13) {
    body = (<>{S("queue", lspan(13, 200, 319))}{shade}{box(tx("기다림 → 키워서", "wait → grow"), sp(f, wf(13, "키워서") - 3), PINK, 84)}</>);
  } else if (cur === 14) {
    body = (<>{S("kidney", lspan(14, 300, 359))}{shade}{box(tx("받으시겠어요?", "would you?"), sp(f, wf(14, "받으시") - 3), PINK, 96)}</>);
  } else {
    const l = f - at(15);
    const total = Math.max(1, fr(tm.duration + 1.0) - at(15));
    const k = Math.round(lerp(60, OPEN_K, ease(l / total)));
    const tailOut = 1 - clamp01((t - (L(tm, 15).end + 0.25)) / 0.4);
    body = (<>{S("kidney", k)}{shade}<CommentCTA f={f} at={at(15)} lang={P.lang} out={tailOut} /></>);
  }

  return (
    <FilmStyle look={look}>
      <AbsoluteFill style={{ background: T.bg, fontFamily: SANS }}>
        <Backdrop hue="#14121a" />
        {body}
        {cuts.map((c) => <LightSweep key={c} at={c - 4} dur={12} />)}
        <Captions tm={tm} />
        <Grain o={0.06} />
        {P.audio ? <Audio src={staticFile(P.audio)} /> : null}
      </AbsoluteFill>
    </FilmStyle>
  );
};

export const ThumbPig: React.FC<FilmProps> = (P) => {
  const en = P.lang === "en";
  const k = Math.min(Math.max(0, (P.shots.kidney?.n || 1) - 1), 230);
  const stroke = (c: string, w: number) => ({ WebkitTextStroke: `${w}px ${c}`, paintOrder: "stroke fill" as any });
  return (
    <AbsoluteFill style={{ background: T.bg, fontFamily: SANS }}>
      <Shot id="kidney" shots={P.shots} from={0} local={k} dur={0} style={{ transform: "scale(1.15)", transformOrigin: "540px 1100px" }} />
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(4,5,8,0.85) 0%, transparent 36%, transparent 74%, rgba(4,5,8,0.6) 100%)" }} />
      <div style={{ position: "absolute", left: SAFE - 20, width: W - 2 * SAFE + 40, top: 150, textAlign: "center", lineHeight: 1.08 }}>
        <div style={{ fontSize: en ? 104 : 124, fontWeight: 900, color: "#fff", letterSpacing: -2, ...stroke("#000", 14), textShadow: "0 10px 30px rgba(0,0,0,0.7)" }}>{en ? "PIG KIDNEY" : "사람 몸에"}</div>
        <div style={{ fontSize: en ? 104 : 140, fontWeight: 900, color: PINK, letterSpacing: -3, ...stroke("#000", 16), textShadow: "0 10px 30px rgba(0,0,0,0.7)" }}>{en ? "IN A HUMAN" : "돼지 신장"}</div>
      </div>
      <div style={{ position: "absolute", left: 0, right: 0, top: 1620, display: "flex", justifyContent: "center" }}>
        <div style={{ padding: "18px 40px", borderRadius: 18, background: RED, fontSize: en ? 50 : 56, fontWeight: 900, color: "#fff", transform: "rotate(-2deg)", boxShadow: "0 18px 40px rgba(0,0,0,0.55)" }}>{en ? "69 gene edits · 271 days" : "유전자 69곳 고쳤다"}</div>
      </div>
    </AbsoluteFill>
  );
};
