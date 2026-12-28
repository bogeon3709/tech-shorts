// 2027-02-14 롱폼 "밤마다 파랗게 빛나는 가루를, 집에 가져갔더니" (가로 1920x1080, Three.js 실사).
// 컷은 film/episodes/2027-02-14_blueglow/cuts.json (film/three/cuts.py 가 만듦) — 그린 장을 1:1 로 재생.
// 전환: 이야기가 바뀔 때 = 빨려 들어가는 줌(zoom), 부딪힘·폭발 = 흰 번쩍임(flash), 몇 군데 = 휙(whip), 나머지는 영화처럼 딱 자름.
import React from "react";
import { FilmQA } from "./FilmQA";
import { AbsoluteFill, Audio, Img, staticFile, useCurrentFrame } from "remotion";
import { FilmProps, FPS, L, SANS, clamp01, fr, sp } from "./kit";
import DATA from "../../../film/episodes/2027-02-14_blueglow/cuts.json";

const LW = 1920, LH = 1080, LSAFE = 90;
const GOLD = "#ffc46b", RED = "#ff5a5a", ICE = "#9fe0ff", GREEN = "#8dffb0";
type Cut = { id: string; f: number; n: number; off: number; line: number };
const CUTS = (DATA as any).cuts as Cut[];
const ZOOM = new Set([6, 26, 36, 41, 58, 68, 103]), FLASH = new Set([5, 69, 73]), WHIP = new Set([11, 24, 39, 48, 51, 59, 82, 92, 94]), DIP = new Set([3, 25, 67, 79, 91, 99, 108, 114]);
const TITLE: Record<number, [string, string]> = { 25: ["그날 밤", "파란 빛"], 58: ["9월 28일", "버스에 탄 가방"], 67: ["9월 29일", "고장 난 측정기"], 79: ["그날 밤", "비상사태"] };
const BOX: Record<number, [string, string]> = {
  6: ["브라질 고이아니아 · 1987년 9월", GOLD], 11: ["암 치료 장치", ICE], 12: ["약 2년 방치", RED], 15: ["재현 그림", GOLD], 19: ["음식 알레르기?", GOLD], 21: ["9월 18일", GOLD], 31: ["사흘 동안 구경", ICE], 32: ["쌀알만 한 조각", ICE], 37: ["세슘-137", RED], 38: ["93g", ICE], 39: ["93g < 달걀 2개", ICE], 40: ["설명용 단면", GOLD], 41: ["설명용 단면", GOLD], 45: ["설명용 그림", GOLD], 46: ["원인은 지금도 추정뿐", GOLD], 50: ["설명용 그림", GOLD], 54: ["또 음식 알레르기", RED], 61: ["버스에서도 검출", RED], 68: ["방사선 측정기", ICE], 69: ["최대치 초과", RED], 73: ["새것도 최대치 초과", RED], 76: ["강에 던질 계획", RED], 81: ["22명 격리", RED], 83: ["112,000명", ICE], 84: ["249명 오염", RED], 85: ["129명은 몸속까지", RED], 87: ["프러시안 블루", ICE], 89: ["높이 2m 담장 너머로", GOLD], 93: ["약 2,000km", ICE], 94: ["집 7채 철거", RED], 98: ["트럭 275대 이상", RED], 99: ["4명", GOLD], 103: ["컨벤션 센터", ICE], 105: ["설명용 단면", GOLD], 106: ["30년마다 절반", ICE], 107: ["약 300년", GOLD], 110: ["2007년 새 경고 표시", RED],
};
const Pic: React.FC<{ id: string; i: number; shots: FilmProps["shots"]; style?: React.CSSProperties }> = ({ id, i, shots, style }) => {
  const s = shots[id];
  if (!s || !s.n) return null;
  const k = Math.max(0, Math.min(s.n - 1, i));
  return (<div style={{ position: "absolute", left: 0, top: 0, width: LW, height: LH, overflow: "hidden", ...style }}><Img src={staticFile(`film/3d/${id}/${String(k).padStart(4, "0")}.jpg`)} style={{ position: "absolute", left: 0, top: 0, width: LW, height: LH }} /></div>);
};
const capText = (s: string) => s.split(/(\*[^\s,.?]+)/g);
const stroke = (w: number) => ({ WebkitTextStroke: `${w}px #000`, paintOrder: "stroke fill" as any });

export const E20270214blueglow: React.FC<FilmProps> = (P) => {
  const f = useCurrentFrame(); const t = f / FPS;
  const tm = P.timing; const n = tm.lines.length;
  const s = (i: number) => L(tm, i).start; const at = (i: number) => fr(s(i));
  let cur = 0; for (let k = 0; k < n; k++) if (t >= s(k) - 0.05) cur = k;
  let ci = 0; CUTS.forEach((c, i) => { if (f >= c.f) ci = i; });
  const c = CUTS[ci], pv = ci > 0 ? CUTS[ci - 1] : null, d = f - c.f;
  const firstOfLine = !pv || pv.line !== c.line;
  const kind = !pv ? "none" : firstOfLine && ZOOM.has(c.line) ? "zoom" : firstOfLine && FLASH.has(c.line) ? "flash" : firstOfLine && WHIP.has(c.line) ? "whip" : firstOfLine && DIP.has(c.line) ? "dip" : "none";
  const len = kind === "zoom" ? 12 : kind === "dip" ? 14 : kind === "flash" ? 9 : kind === "whip" ? 8 : 0;
  const on = d < len; const u = on ? (d + 1) / (len + 1) : 1; const e = 1 - Math.pow(1 - u, 3);
  let A: React.CSSProperties = {}, B: React.CSSProperties = {};
  if (on && kind === "zoom") { A = { transform: `scale(${1 + 1.9 * u * u})`, filter: `blur(${22 * u}px)`, opacity: 1 - clamp01((u - 0.35) / 0.45) }; B = { transform: `scale(${1.32 - 0.32 * e})`, filter: `blur(${14 * (1 - e)}px)` }; }
  const dir = ci % 2 ? 1 : -1;
  if (on && kind === "whip") { A = { transform: `translateX(${-dir * e * LW}px)`, filter: `blur(${(1 - e) * 24 + 4}px)` }; B = { transform: `translateX(${dir * (1 - e) * LW}px)`, filter: `blur(${(1 - e) * 24}px)` }; }
  const showPrev = on && pv && (kind === "zoom" || kind === "whip" || (kind === "dip" && u < 0.45));
  const dark = on && kind === "dip" ? 1 - Math.abs(u - 0.45) / 0.55 : 0;
  const hook = cur === 0 ? 1 - clamp01((t - 3.35) / 0.25) : 0;
  const box = BOX[cur], title = TITLE[cur];
  const cap = (P as any).caps?.[cur] as string | undefined; const capIn = clamp01((t - s(cur)) / 0.15);
  const last = cur === n - 1; 
  return (
    <AbsoluteFill style={{ background: "#000", fontFamily: SANS }}>
      {kind === "zoom" || kind === "whip" ? <Pic id={c.id} i={c.off + d} shots={P.shots} style={B} /> : showPrev ? null : <Pic id={c.id} i={c.off + d} shots={P.shots} />}
      {showPrev && pv ? <Pic id={pv.id} i={pv.off + pv.n + d} shots={P.shots} style={A} /> : null}
      {on && kind === "flash" ? <AbsoluteFill style={{ background: "#fff", opacity: 0.75 * Math.pow(1 - u, 1.4) }} /> : null}
      {dark > 0 ? <AbsoluteFill style={{ background: "#000", opacity: clamp01(dark) }} /> : null}
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,0.22) 0%, transparent 16%, transparent 70%, rgba(0,0,0,0.66) 100%)" }} />
      {hook > 0 && (<div style={{ position: "absolute", left: 0, right: 0, top: 560, textAlign: "center", opacity: hook }}>
        <div style={{ fontWeight: 900, fontSize: 132, lineHeight: 1.08, color: "#fff", ...stroke(16), textShadow: "0 14px 50px rgba(0,0,0,0.8)" }}><span style={{ color: RED }}>집에 가져간 파란 가루</span></div>
      </div>)}
      {title && (() => { const o = sp(f, at(cur) + 8); return (
        <div style={{ position: "absolute", left: LSAFE, top: 90, display: "flex", alignItems: "center", gap: 34, opacity: o, transform: `translateX(${-80 * (1 - o)}px)` }}>
          <div style={{ fontWeight: 900, fontSize: 92, lineHeight: 1.15, color: "#fff", background: RED, borderRadius: 20, padding: "10px 34px" }}>{title[0]}</div>
          <div style={{ fontWeight: 900, fontSize: 92, lineHeight: 1.1, color: "#fff", ...stroke(14) }}>{title[1]}</div>
        </div>); })()}
      {box && !title && (() => { const o = sp(f, at(cur) + 6); return (
        <div style={{ position: "absolute", right: LSAFE, top: 90, transform: `scale(${0.85 + 0.15 * o})`, transformOrigin: "right top", opacity: o }}>
          <div style={{ padding: "16px 32px", borderRadius: 14, background: "rgba(8,10,14,0.72)", borderLeft: `10px solid ${box[1]}`, fontWeight: 900, fontSize: 60, color: "#fff" }}>{box[0]}</div>
        </div>); })()}
      {!last && cap ? (<div style={{ position: "absolute", left: LSAFE + 80, right: LSAFE + 80, bottom: 66, textAlign: "center", wordBreak: "keep-all", textWrap: "balance" as any, opacity: capIn }}>
        <span style={{ fontWeight: 800, fontSize: 54, lineHeight: 1.25, color: "#fff", ...stroke(9) }}>{capText(cap).map((q, i) => q.startsWith("*") ? <span key={i} style={{ color: GOLD }}>{q.slice(1)}</span> : <span key={i}>{q}</span>)}</span>
      </div>) : null}
      {last && (() => { const o = sp(f, at(cur) + 4); return (
        <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
          <div style={{ transform: `scale(${0.85 + 0.15 * o})`, opacity: o, background: "#fff", borderRadius: 28, padding: "34px 60px", display: "flex", alignItems: "center", gap: 30, boxShadow: "0 30px 80px rgba(0,0,0,0.6)" }}>
            <svg width="96" height="96" viewBox="0 0 24 24"><path fill="#ff3b3b" d="M2 21h4V9H2v12zm20-11c0-1.1-.9-2-2-2h-6.3l1-4.6v-.3c0-.4-.2-.8-.4-1.1L13.2 1 6.6 7.6C6.2 8 6 8.5 6 9v10c0 1.1.9 2 2 2h9c.8 0 1.5-.5 1.8-1.2l3-7.1c.1-.2.2-.5.2-.7v-2z" /></svg>
            <div style={{ fontWeight: 900, fontSize: 64, color: "#111", lineHeight: 1.15 }}>구독·좋아요 누르고<br /><span style={{ color: "#e02424" }}>다음 주제는 댓글로</span></div>
          </div>
        </AbsoluteFill>); })()}
      <FilmQA starts={P.timing.lines.map((l) => l.start)} end={P.timing.duration} />
      {P.audio ? <Audio src={staticFile(P.audio)} /> : null}
    </AbsoluteFill>
  );
};

export const ThumbBlueglow: React.FC<FilmProps> = (P) => {
  const en = P.lang === "en";
  return (
    <AbsoluteFill style={{ background: "#000", fontFamily: SANS }}>
      <Pic id="glo-palm" i={60} shots={P.shots} style={{ filter: "contrast(1.18) saturate(1.25) brightness(1.35)", transform: "translateX(430px) translateY(235px) scale(1.5)" }} />
      <AbsoluteFill style={{ background: "linear-gradient(90deg, rgba(0,0,0,0.66) 0%, rgba(0,0,0,0.25) 42%, transparent 60%)" }} />
      <div style={{ position: "absolute", left: 80, top: 130, lineHeight: 1.06 }}>
        <div style={{ fontWeight: 900, fontSize: en ? 190 : 200, color: "#fff", ...stroke(18) }}>{en ? "IT GLOWED" : "밤마다 빛나서"}</div>
        <div style={{ fontWeight: 900, fontSize: en ? 190 : 200, color: "#ffe14d", ...stroke(18) }}>{en ? "SO THEY KEPT IT" : "집에 가져갔다"}</div>
      </div>
      <div style={{ position: "absolute", left: 90, bottom: 90, padding: "16px 34px", borderRadius: 16, background: RED, fontWeight: 900, fontSize: 64, color: "#fff", transform: "rotate(-2deg)" }}>{en ? "a true story, 1987" : "16일 뒤, 도시가 뒤집혔다"}</div>
    </AbsoluteFill>
  );
};
