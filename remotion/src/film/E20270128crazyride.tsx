// 2027-01-28 롱폼 "인간이 만든 가장 미친 탈것 5가지" (가로 1920x1080, Three.js 실사).
// 컷은 film/episodes/2027-01-28_crazyride/cuts.json (film/three/cuts.py 가 만듦) — 그린 장을 1:1 로 재생.
// 전환: 이야기가 바뀔 때 = 빨려 들어가는 줌(zoom), 부딪힘·폭발 = 흰 번쩍임(flash), 몇 군데 = 휙(whip), 나머지는 영화처럼 딱 자름.
import React from "react";
import { FilmQA } from "./FilmQA";
import { AbsoluteFill, Audio, Img, staticFile, useCurrentFrame } from "remotion";
import { FilmProps, FPS, L, SANS, clamp01, fr, sp } from "./kit";
import DATA from "../../../film/episodes/2027-01-28_crazyride/cuts.json";

const LW = 1920, LH = 1080, LSAFE = 90;
const GOLD = "#ffc46b", RED = "#ff5a5a", ICE = "#9fe0ff", GREEN = "#8dffb0";
type Cut = { id: string; f: number; n: number; off: number; line: number };
const CUTS = (DATA as any).cuts as Cut[];
const ZOOM = new Set([6, 24, 40, 60, 81, 104]), FLASH = new Set([5, 50, 56, 99]), WHIP = new Set([1, 2, 3, 15, 41, 54, 73, 98, 110]), DIP = new Set([103, 106, 22, 80]);
const TITLE: Record<number, [string, string]> = { 6: ["5", "프로펠러 기차"], 24: ["4", "로켓을 업은 운반차"], 40: ["3", "소리보다 빠른 자동차"], 60: ["2", "원자로를 실은 비행기"], 81: ["1", "카스피해의 괴물"] };
const BOX: Record<number, [string, string]> = {
  7: ["1931년 · 독일", GOLD], 12: ["비행기 엔진 600마력", ICE], 14: ["철도 위의 비행선", ICE], 15: ["시속 230km", RED], 16: ["257km를 98분", GOLD], 17: ["23년 동안 1위", GOLD], 22: ["1939년", GOLD],
  25: ["시속 1.6km", RED], 28: ["로켓 110m", ICE], 29: ["무게 약 3,000톤", GOLD], 31: ["한 조각 약 1톤", GOLD], 32: ["456개", RED], 33: ["약 7km", ICE], 35: ["10m에 약 4리터", RED], 36: ["발사대 앞 오르막", GOLD], 37: ["상상 장면", GOLD], 39: ["흔들림 30cm 이내", GREEN],
  41: ["1997년 · 네바다", GOLD], 43: ["전투기 엔진 2개", ICE], 44: ["10톤", GOLD], 45: ["1초에 18리터", RED], 48: ["시속 560km", RED], 53: ["1분 지각", RED], 55: ["시속 1,228km", RED], 56: ["1초에 340m", GOLD], 58: ["16km 떨어진 마을", ICE],
  61: ["1955년 · 냉전", GOLD], 67: ["납 조종실 12톤", GOLD], 71: ["상상 장면", GOLD], 73: ["47번 비행", ICE], 74: ["원자로 가동 89시간", RED], 77: ["비행기는 기름으로 날았다", ICE], 79: ["소련의 시험기", GOLD], 80: ["1961년 · 계획 취소", GOLD],
  82: ["재현 그림", GOLD], 84: ["92m", RED], 86: ["엔진 10개", ICE], 90: ["높이 5~10m", ICE], 92: ["공기 방석", ICE], 93: ["544톤", RED], 95: ["뒤쪽 2개만", ICE], 99: ["1980년", RED], 107: ["60년 넘게 현역", GREEN],
};
const Pic: React.FC<{ id: string; i: number; shots: FilmProps["shots"]; style?: React.CSSProperties }> = ({ id, i, shots, style }) => {
  const s = shots[id];
  if (!s || !s.n) return null;
  const k = Math.max(0, Math.min(s.n - 1, i));
  return (<div style={{ position: "absolute", left: 0, top: 0, width: LW, height: LH, overflow: "hidden", ...style }}><Img src={staticFile(`film/3d/${id}/${String(k).padStart(4, "0")}.jpg`)} style={{ position: "absolute", left: 0, top: 0, width: LW, height: LH }} /></div>);
};
const capText = (s: string) => s.split(/(\*[^\s,.?]+)/g);
const stroke = (w: number) => ({ WebkitTextStroke: `${w}px #000`, paintOrder: "stroke fill" as any });

export const E20270128crazyride: React.FC<FilmProps> = (P) => {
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
  const last = cur === n - 1; const sat = c.id === "ekrano-sat", radar = c.id === "ekrano-hide";
  const sat2 = sat ? { filter: "grayscale(1) brightness(1.9) contrast(1.2)" } : {};
  return (
    <AbsoluteFill style={{ background: "#000", fontFamily: SANS }}>
      {kind === "zoom" || kind === "whip" ? <Pic id={c.id} i={c.off + d} shots={P.shots} style={B} /> : showPrev ? null : <Pic id={c.id} i={c.off + d} shots={P.shots} style={sat2} />}
      {showPrev && pv ? <Pic id={pv.id} i={pv.off + pv.n + d} shots={P.shots} style={A} /> : null}
      {on && kind === "flash" ? <AbsoluteFill style={{ background: "#fff", opacity: 0.75 * Math.pow(1 - u, 1.4) }} /> : null}
      {dark > 0 ? <AbsoluteFill style={{ background: "#000", opacity: clamp01(dark) }} /> : null}
      {sat && (<AbsoluteFill data-qa-skip="1">
        <div style={{ position: "absolute", inset: 0, backgroundImage: "repeating-linear-gradient(0deg, rgba(0,0,0,0.20) 0px, rgba(0,0,0,0.20) 2px, transparent 2px, transparent 6px)" }} />
        <div style={{ position: "absolute", left: 0, right: 0, top: ((d * 14) % (LH + 200)) - 200, height: 200, background: "linear-gradient(180deg, transparent, rgba(255,255,255,0.16))" }} />
        {(() => { const o = clamp01((d - 42) / 14), w = 760 + 700 * (1 - o); return <div style={{ position: "absolute", left: LW / 2 - w / 2, top: LH * 0.53 - w * 0.3, width: w, height: w * 0.6, border: `5px solid ${RED}`, opacity: o, borderRadius: 6 }} />; })()}
      </AbsoluteFill>)}
      {radar && (() => { const o = sp(f, c.f + 8), a = (d * 5) % 360; return (
        <div data-qa-skip="1" style={{ position: "absolute", left: LSAFE, top: 90, width: 380, height: 380, opacity: o, transform: `scale(${0.8 + 0.2 * o})` }}>
          <div style={{ position: "absolute", inset: 0, borderRadius: "50%", background: "radial-gradient(circle, rgba(16,60,34,0.92), rgba(4,20,12,0.94))", border: `4px solid ${GREEN}`, overflow: "hidden" }}>
            <div style={{ position: "absolute", inset: 0, background: `conic-gradient(from ${a}deg, rgba(120,255,170,0) 0deg, rgba(120,255,170,0) 290deg, rgba(120,255,170,0.55) 360deg)` }} />
            {[0.33, 0.66].map((q) => <div key={q} style={{ position: "absolute", left: 186 * (1 - q), top: 186 * (1 - q), width: 372 * q, height: 372 * q, borderRadius: "50%", border: "2px solid rgba(141,255,176,0.45)" }} />)}
            <div style={{ position: "absolute", left: 185, top: 0, width: 2, height: 372, background: "rgba(141,255,176,0.4)" }} /><div style={{ position: "absolute", top: 185, left: 0, height: 2, width: 372, background: "rgba(141,255,176,0.4)" }} />
          </div></div>); })()}
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,0.22) 0%, transparent 16%, transparent 70%, rgba(0,0,0,0.66) 100%)" }} />
      {hook > 0 && (<div style={{ position: "absolute", left: 0, right: 0, top: 560, textAlign: "center", opacity: hook }}>
        <div style={{ fontWeight: 900, fontSize: 132, lineHeight: 1.08, color: "#fff", ...stroke(16), textShadow: "0 14px 50px rgba(0,0,0,0.8)" }}>인간이 만든 <span style={{ color: RED }}>가장 미친 탈것 5</span></div>
      </div>)}
      {title && (() => { const o = sp(f, at(cur) + 8); return (
        <div style={{ position: "absolute", left: LSAFE, top: 90, display: "flex", alignItems: "center", gap: 34, opacity: o, transform: `translateX(${-80 * (1 - o)}px)` }}>
          <div style={{ fontWeight: 900, fontSize: 210, lineHeight: 1, color: RED, ...stroke(16) }}>{title[0]}</div>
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

export const ThumbCrazyride: React.FC<FilmProps> = (P) => {
  const en = P.lang === "en";
  return (
    <AbsoluteFill style={{ background: "#000", fontFamily: SANS }}>
      <Pic id="ekrano-face" i={62} shots={P.shots} style={{ filter: "contrast(1.18) saturate(1.25) brightness(1.08)", transform: "translateX(320px) translateY(50px) scale(1.36)" }} />
      <AbsoluteFill style={{ background: "linear-gradient(90deg, rgba(0,0,0,0.66) 0%, rgba(0,0,0,0.25) 46%, transparent 62%)" }} />
      <div style={{ position: "absolute", left: 80, top: 120, lineHeight: 1.06 }}>
        <div style={{ fontWeight: 900, fontSize: en ? 170 : 200, color: "#fff", ...stroke(18) }}>{en ? "THIS THING" : "이게 진짜"}</div>
        <div style={{ fontWeight: 900, fontSize: en ? 170 : 200, color: RED, ...stroke(18) }}>{en ? "FLEW" : "날았다"}</div>
      </div>
      <div style={{ position: "absolute", left: 90, bottom: 90, padding: "16px 34px", borderRadius: 16, background: GOLD, fontWeight: 900, fontSize: 64, color: "#111", transform: "rotate(-2deg)" }}>{en ? "5 craziest vehicles ever" : "가장 미친 탈것 TOP 5"}</div>
    </AbsoluteFill>
  );
};
