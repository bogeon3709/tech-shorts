// 2027-02-01 롱폼 "공룡이 멸종한 그날, 24시간" (가로 1920x1080, Three.js 실사).
// 컷은 film/episodes/2027-02-01_lastday/cuts.json (film/three/cuts.py 가 만듦) — 그린 장을 1:1 로 재생.
// 전환: 이야기가 바뀔 때 = 빨려 들어가는 줌(zoom), 부딪힘·폭발 = 흰 번쩍임(flash), 몇 군데 = 휙(whip), 나머지는 영화처럼 딱 자름.
import React from "react";
import { FilmQA } from "./FilmQA";
import { AbsoluteFill, Audio, Img, staticFile, useCurrentFrame } from "remotion";
import { FilmProps, FPS, L, SANS, clamp01, fr, sp } from "./kit";
import DATA from "../../../film/episodes/2027-02-01_lastday/cuts.json";

const LW = 1920, LH = 1080, LSAFE = 90;
const GOLD = "#ffc46b", RED = "#ff5a5a", ICE = "#9fe0ff", GREEN = "#8dffb0";
type Cut = { id: string; f: number; n: number; off: number; line: number };
const CUTS = (DATA as any).cuts as Cut[];
const ZOOM = new Set([6, 17, 34, 48, 70, 88, 95, 105]), FLASH = new Set([5, 23, 24, 32, 57]), WHIP = new Set([1, 2, 3, 4, 19, 39, 53, 89, 113]), DIP = new Set([39, 65, 79, 84, 85, 101, 115]);
const TITLE: Record<number, [string, string]> = { 34: ["10분 뒤", "바다가 일어서다"], 48: ["15분 뒤", "유리 비"], 57: ["1시간 동안", "오븐이 된 하늘"], 70: ["몇 시간 뒤", "사라지는 해"], 23: ["0초", "충돌"] };
const BOX: Record<number, [string, string]> = {
  6: ["6,600만 년 전", GOLD], 7: ["계절 · 봄", GREEN], 9: ["그날 죽은 물고기 화석", GOLD], 10: ["트리케라톱스", ICE], 11: ["케찰코아틀루스", ICE], 12: ["티라노사우루스", RED], 13: ["몸길이 12m · 8톤", RED], 14: ["낮에 보이는 별", GOLD],
  17: ["지름 10km 이상", RED], 18: ["비행기 높이 약 10km", ICE], 19: ["초속 20km", RED], 20: ["서울–부산 17초", GOLD], 22: ["지금의 멕시코 앞바다", ICE], 24: ["원자폭탄 100억 개", RED], 26: ["깊이 30km", RED], 27: ["에베레스트 × 3", ICE], 31: ["단 몇 분", GOLD], 32: ["1,000km 안", RED], 33: ["시속 960km", RED],
  36: ["높이 1.5km", RED], 37: ["555m 탑과 비교", ICE], 38: ["관측된 해일의 3만 배", RED], 39: ["3,000km 떨어진 숲", GOLD], 44: ["규모 10 이상", RED], 47: ["물벽 10m 이상", RED], 53: ["미국 노스다코타", GOLD], 54: ["아가미 속 유리구슬", ICE],
  61: ["약 1시간", RED], 67: ["흙 10cm", GREEN], 74: ["황이 가득한 바위", GOLD], 75: ["황 3,000억 톤 이상", RED], 79: ["약 2년", RED], 80: ["기온 최대 15도 하락", ICE], 84: ["생물 종 약 75% 멸종", RED], 85: ["1억 6천만 년", GOLD], 86: ["약 30만 년", ICE],
  89: ["2016년 · 멕시코 앞바다", GOLD], 92: ["하루에 130m", RED], 93: ["숯", GOLD], 97: ["약 60도", RED], 99: ["30초", RED], 100: ["설명용 그림", GOLD], 102: ["상상 장면", GOLD], 111: ["새 = 살아남은 공룡", GREEN],
};
const Pic: React.FC<{ id: string; i: number; shots: FilmProps["shots"]; style?: React.CSSProperties }> = ({ id, i, shots, style }) => {
  const s = shots[id];
  if (!s || !s.n) return null;
  const k = Math.max(0, Math.min(s.n - 1, i));
  return (<div style={{ position: "absolute", left: 0, top: 0, width: LW, height: LH, overflow: "hidden", ...style }}><Img src={staticFile(`film/3d/${id}/${String(k).padStart(4, "0")}.jpg`)} style={{ position: "absolute", left: 0, top: 0, width: LW, height: LH }} /></div>);
};
const capText = (s: string) => s.split(/(\*[^\s,.?]+)/g);
const stroke = (w: number) => ({ WebkitTextStroke: `${w}px #000`, paintOrder: "stroke fill" as any });

export const E20270201lastday: React.FC<FilmProps> = (P) => {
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
        <div style={{ fontWeight: 900, fontSize: 132, lineHeight: 1.08, color: "#fff", ...stroke(16), textShadow: "0 14px 50px rgba(0,0,0,0.8)" }}><span style={{ color: RED }}>공룡이 멸종한 날</span></div>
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

export const ThumbLastday: React.FC<FilmProps> = (P) => {
  const en = P.lang === "en";
  return (
    <AbsoluteFill style={{ background: "#000", fontFamily: SANS }}>
      <Pic id="creek-red1" i={70} shots={P.shots} style={{ filter: "contrast(1.22) saturate(1.2) brightness(1.12)", transform: "translateX(330px) translateY(130px) scale(1.5)" }} />
      <AbsoluteFill style={{ background: "linear-gradient(90deg, rgba(0,0,0,0.62) 0%, rgba(0,0,0,0.22) 44%, transparent 60%)" }} />
      <div style={{ position: "absolute", left: 80, top: 130, lineHeight: 1.06 }}>
        <div style={{ fontWeight: 900, fontSize: en ? 180 : 210, color: "#fff", ...stroke(18) }}>{en ? "THE LAST" : "공룡의"}</div>
        <div style={{ fontWeight: 900, fontSize: en ? 180 : 210, color: "#ffe14d", ...stroke(18) }}>{en ? "24 HOURS" : "마지막 하루"}</div>
      </div>
      <div style={{ position: "absolute", left: 90, bottom: 90, padding: "16px 34px", borderRadius: 16, background: RED, fontWeight: 900, fontSize: 64, color: "#fff", transform: "rotate(-2deg)" }}>{en ? "the day the sky burned" : "하늘이 오븐이 된 날"}</div>
    </AbsoluteFill>
  );
};
