// 2027-02-18 롱폼 "시신을 건지러 갔는데, 손이 나를 꽉 잡았다" (가로 1920x1080, Three.js 실사).
// 컷은 film/episodes/2027-02-18_thehand/cuts.json (film/three/cuts.py 가 만듦) — 그린 장을 1:1 로 재생.
// 전환: 이야기가 바뀔 때 = 빨려 들어가는 줌(zoom), 부딪힘·폭발 = 흰 번쩍임(flash), 몇 군데 = 휙(whip), 나머지는 영화처럼 딱 자름.
import React from "react";
import { FilmQA } from "./FilmQA";
import { AbsoluteFill, Audio, Img, staticFile, useCurrentFrame } from "remotion";
import { FilmProps, FPS, L, SANS, clamp01, fr, sp } from "./kit";
import DATA from "../../../film/episodes/2027-02-18_thehand/cuts.json";

const LW = 1920, LH = 1080, LSAFE = 90;
const GOLD = "#ffc46b", RED = "#ff5a5a", ICE = "#9fe0ff", GREEN = "#8dffb0";
type Cut = { id: string; f: number; n: number; off: number; line: number };
const CUTS = (DATA as any).cuts as Cut[];
const ZOOM = new Set([6, 16, 26, 52, 63, 74, 90, 108]), FLASH = new Set([3, 17, 75, 84]), WHIP = new Set([12, 14, 28, 55, 59, 65, 86, 92, 94, 101, 110]), DIP = new Set([4, 25, 34, 38, 48, 62, 78, 103, 112, 117]);
const TITLE: Record<number, [string, string]> = { 11: ["새벽 4시 50분", "마지막으로 불 켜진 배"], 38: ["하루 뒤", "바다 밑 30m"], 74: ["5월 28일 오후", "들려온 소리"] };
const BOX: Record<number, [string, string]> = {
  1: ["재현 그림", ICE], 6: ["나이지리아 앞바다 · 2013년 5월", GOLD], 9: ["탑승 12명", GOLD], 10: ["요리사 · 29살", ICE], 14: ["해적 때문에 잠근 문", RED], 24: ["수심 30m", ICE], 28: ["뒤집은 컵", ICE], 31: ["설명용 그림", GOLD], 32: ["공기층 1m 남짓", GOLD], 47: ["콜라 몇 병", GOLD], 52: ["파랑 = 산소", ICE], 54: ["주황 = 이산화탄소", RED], 55: ["5% · 이상 증상", GOLD], 56: ["7% · 의식 잃음", RED], 59: ["56시간", GOLD], 60: ["79시간", RED], 65: ["17시간 거리", GOLD], 66: ["수심 70m", ICE], 73: ["수습 4명", GOLD], 81: ["재현 그림", ICE], 82: ["헬멧 카메라 · 재현", ICE], 88: ["약 60시간 만", GREEN], 92: ["30m 아래 = 압력 4배", ICE], 93: ["녹아든 질소", GOLD], 95: ["설명용 그림", GOLD], 99: ["잠수종", ICE], 100: ["저녁 7시 32분", GOLD], 102: ["감압 약 60시간", GOLD], 104: ["사망 10명 · 실종 1명", GOLD], 106: ["12명 중 1명 생존", GOLD], 113: ["2015년", GOLD], 114: ["직업 잠수부", GREEN], 116: ["재현 그림", ICE],
};
const Pic: React.FC<{ id: string; i: number; shots: FilmProps["shots"]; style?: React.CSSProperties }> = ({ id, i, shots, style }) => {
  const s = shots[id];
  if (!s || !s.n) return null;
  const k = Math.max(0, Math.min(s.n - 1, i));
  return (<div style={{ position: "absolute", left: 0, top: 0, width: LW, height: LH, overflow: "hidden", ...style }}><Img src={staticFile(`film/3d/${id}/${String(k).padStart(4, "0")}.jpg`)} style={{ position: "absolute", left: 0, top: 0, width: LW, height: LH }} /></div>);
};
const capText = (s: string) => s.split(/(\*[^\s,.?]+)/g);
const stroke = (w: number) => ({ WebkitTextStroke: `${w}px #000`, paintOrder: "stroke fill" as any });

export const E20270218thehand: React.FC<FilmProps> = (P) => {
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
        <div style={{ fontWeight: 900, fontSize: 132, lineHeight: 1.08, color: "#fff", ...stroke(16), textShadow: "0 14px 50px rgba(0,0,0,0.8)" }}><span style={{ color: RED }}>손이 나를 꽉 잡았다</span></div>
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

export const ThumbThehand: React.FC<FilmProps> = (P) => {
  const en = P.lang === "en";
  return (
    <AbsoluteFill style={{ background: "#000", fontFamily: SANS }}>
      <Pic id="hmac-grab" i={70} shots={P.shots} style={{ filter: "contrast(1.2) saturate(1.15) brightness(1.25)", transform: "translateY(170px) scale(1.22)" }} />
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,0.72) 0%, rgba(0,0,0,0.25) 42%, transparent 60%)" }} />
      <div style={{ position: "absolute", left: 0, right: 0, top: 70, lineHeight: 1.05, textAlign: "center" }}>
        <div style={{ fontWeight: 900, fontSize: en ? 128 : 190, color: "#fff", ...stroke(18) }}>{en ? "HE THOUGHT IT WAS A BODY" : "시신인 줄 알았는데"}</div>
        <div style={{ fontWeight: 900, fontSize: en ? 200 : 220, color: "#ffe14d", ...stroke(20) }}>{en ? "IT GRABBED BACK" : "꽉 잡았다"}</div>
      </div>
      <div style={{ position: "absolute", right: 90, bottom: 80, padding: "16px 34px", borderRadius: 16, background: RED, fontWeight: 900, fontSize: 64, color: "#fff", transform: "rotate(-2deg)" }}>{en ? "a true story, 2013" : "바다 밑 60시간 실화"}</div>
    </AbsoluteFill>
  );
};
