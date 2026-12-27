// 2027-02-10 롱폼 "하룻밤에 1,700명이 숨진 마을, 범인은 호수였다" (가로 1920x1080, Three.js 실사).
// 컷은 film/episodes/2027-02-10_lakenyos/cuts.json (film/three/cuts.py 가 만듦) — 그린 장을 1:1 로 재생.
// 전환: 이야기가 바뀔 때 = 빨려 들어가는 줌(zoom), 부딪힘·폭발 = 흰 번쩍임(flash), 몇 군데 = 휙(whip), 나머지는 영화처럼 딱 자름.
import React from "react";
import { FilmQA } from "./FilmQA";
import { AbsoluteFill, Audio, Img, staticFile, useCurrentFrame } from "remotion";
import { FilmProps, FPS, L, SANS, clamp01, fr, sp } from "./kit";
import DATA from "../../../film/episodes/2027-02-10_lakenyos/cuts.json";

const LW = 1920, LH = 1080, LSAFE = 90;
const GOLD = "#ffc46b", RED = "#ff5a5a", ICE = "#9fe0ff", GREEN = "#8dffb0";
type Cut = { id: string; f: number; n: number; off: number; line: number };
const CUTS = (DATA as any).cuts as Cut[];
const ZOOM = new Set([6, 25, 64, 72, 81, 88, 101]), FLASH = new Set([4, 21, 77, 78]), WHIP = new Set([1, 3, 11, 30, 51, 56, 90, 94, 96, 104]), DIP = new Set([5, 16, 29, 37, 40, 55, 86, 99, 109, 111]);
const TITLE: Record<number, [string, string]> = { 16: ["밤 9시 30분", "호수가 울리다"], 23: ["밤", "구름이 넘치다"], 40: ["다음 날 아침", "너무 조용했다"], 92: ["2001년", "호수가 솟구치다"] };
const BOX: Record<number, [string, string]> = {
  6: ["카메룬 · 1986년 8월 21일", GOLD], 8: ["니오스 호수", ICE], 9: ["깊이 208m", ICE], 10: ["50층 높이", GOLD], 11: ["화구호", GOLD], 13: ["장날", GOLD], 15: ["전기가 없던 마을", ICE], 19: ["목격자", GOLD], 21: ["높이 약 100m", RED], 22: ["물결 25m", RED], 24: ["이산화탄소", RED], 25: ["CO₂", ICE], 27: ["공기의 1.5배 무게", RED], 28: ["설명용 그림", GOLD], 29: ["두께 약 50m", RED], 30: ["시속 20~50km", RED], 36: ["설명용 그림", GOLD], 37: ["생존자들의 기억", GOLD], 42: ["최대 36시간", GOLD], 44: ["재현 그림", GOLD], 46: ["낮은 곳일수록 위험", RED], 47: ["25km", RED], 48: ["1,746명", RED], 49: ["가축 3,000마리 이상", RED], 53: ["붉게 변한 호수", RED], 55: ["조사 시작", ICE], 56: ["용의자 ① 화산", RED], 57: ["물이 뜨겁지 않다", ICE], 58: ["황이 거의 없다", ICE], 59: ["바닥이 그대로다", ICE], 60: ["화산 아님", GREEN], 63: ["거대한 탄산수", RED], 64: ["약 80km 아래", RED], 67: ["보통 호수", ICE], 68: ["니오스 호수", RED], 69: ["위 따뜻함 · 아래 차가움", ICE], 70: ["200m 물의 무게", RED], 73: ["원인은 아직 모른다", GOLD], 74: ["거품의 시작", ICE], 78: ["10만 톤 이상", RED], 79: ["수위 -1m", RED], 80: ["바닥에서 온 철분", RED], 82: ["1984년 · 모노운 호수", GOLD], 83: ["37명", RED], 89: ["길이 200m 이상", ICE], 91: ["펌프 없이 저절로", GREEN], 93: ["약 50m", ICE], 96: ["2011년 · 관 3개", ICE], 97: ["2019년", GREEN], 100: ["약한 자연 둑", RED], 102: ["세계에 단 3곳", GOLD], 103: ["약 1,000배", RED], 104: ["약 200만 명", RED], 105: ["가스로 만드는 전기", GREEN], 107: ["오늘의 니오스", ICE],
};
const Pic: React.FC<{ id: string; i: number; shots: FilmProps["shots"]; style?: React.CSSProperties }> = ({ id, i, shots, style }) => {
  const s = shots[id];
  if (!s || !s.n) return null;
  const k = Math.max(0, Math.min(s.n - 1, i));
  return (<div style={{ position: "absolute", left: 0, top: 0, width: LW, height: LH, overflow: "hidden", ...style }}><Img src={staticFile(`film/3d/${id}/${String(k).padStart(4, "0")}.jpg`)} style={{ position: "absolute", left: 0, top: 0, width: LW, height: LH }} /></div>);
};
const capText = (s: string) => s.split(/(\*[^\s,.?]+)/g);
const stroke = (w: number) => ({ WebkitTextStroke: `${w}px #000`, paintOrder: "stroke fill" as any });

export const E20270210lakenyos: React.FC<FilmProps> = (P) => {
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
        <div style={{ fontWeight: 900, fontSize: 132, lineHeight: 1.08, color: "#fff", ...stroke(16), textShadow: "0 14px 50px rgba(0,0,0,0.8)" }}><span style={{ color: RED }}>범인은 호수였다</span></div>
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

export const ThumbLakenyos: React.FC<FilmProps> = (P) => {
  const en = P.lang === "en";
  return (
    <AbsoluteFill style={{ background: "#000", fontFamily: SANS }}>
      <Pic id="nyos-hookgas" i={96} shots={P.shots} style={{ filter: "contrast(1.25) saturate(1.3) brightness(1.55)", transform: "translateX(120px) translateY(-40px) scale(1.42)" }} />
      <AbsoluteFill style={{ background: "linear-gradient(90deg, rgba(0,0,0,0.66) 0%, rgba(0,0,0,0.25) 42%, transparent 60%)" }} />
      <div style={{ position: "absolute", left: 80, top: 130, lineHeight: 1.06 }}>
        <div style={{ fontWeight: 900, fontSize: en ? 190 : 200, color: "#fff", ...stroke(18) }}>{en ? "1,700 DEAD" : "하룻밤에"}</div>
        <div style={{ fontWeight: 900, fontSize: en ? 190 : 200, color: "#ffe14d", ...stroke(18) }}>{en ? "IN ONE NIGHT" : "1,700명이"}</div>
      </div>
      <div style={{ position: "absolute", left: 90, bottom: 90, padding: "16px 34px", borderRadius: 16, background: RED, fontWeight: 900, fontSize: 64, color: "#fff", transform: "rotate(-2deg)" }}>{en ? "The killer was a lake" : "범인은 호수였다"}</div>
    </AbsoluteFill>
  );
};
