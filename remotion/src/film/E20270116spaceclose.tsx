// 2027-01-16 롱폼 "우주에서 죽을 뻔한 사람들" (가로 1920x1080). 틀은 E20270112deephole 과 같음.
// 장면 전환: 이야기가 바뀔 때 = 구멍이 열림(iris), 아래로 내려갈 때 = 떨어짐(drop), 그 밖엔 옆으로 휙(whip)·흰 번쩍임(flash) 을 번갈아.
import React from "react";
import { FilmQA } from "./FilmQA";
import { AbsoluteFill, Audio, Img, staticFile, useCurrentFrame } from "remotion";
import { FilmProps, FPS, L, SANS, MONO, clamp01, fr, lerp, sp } from "./kit";

const LW = 1920, LH = 1080, LSAFE = 90, TR = 9;
const GOLD = "#ffc46b", RED = "#ff5a5a", ICE = "#9fe0ff", GREEN = "#7dffa8";
type Cut = [string, number, number];
// 줄마다 보여 줄 장면들 [장면, 시작, 끝] — 프레임은 720 기준, 여러 개면 그 줄을 똑같이 나눔
const SEG: Record<number, Cut[]> = {
  0: [["drown", 220, 420], ["pov", 300, 560]], 1: [["puff", 150, 300], ["stuck", 100, 300]], 2: [["spin", 0, 210]], 3: [["mir", 340, 520]], 4: [["night", 260, 380], ["taiga", 500, 620], ["splash", 380, 520]],
  5: [["eva65", 0, 210]], 6: [["eva65", 210, 360]], 7: [["eva65", 360, 500]], 8: [["eva65", 500, 690]], 9: [["puff", 0, 220]], 10: [["puff", 220, 330]], 11: [["stuck", 0, 330]], 12: [["stuck", 330, 640]], 13: [["puff", 330, 520]], 14: [["puff", 520, 690]],
  15: [["lock", 60, 480]], 16: [["lock", 480, 690], ["reentry", 0, 180]], 17: [["reentry", 180, 640]], 18: [["taiga", 0, 330]], 19: [["taiga", 420, 719]],
  20: [["dock", 20, 120]], 21: [["dock", 120, 260]], 22: [["dock", 260, 460]], 23: [["pair", 0, 260]], 24: [["pair", 260, 520]], 25: [["spin", 120, 250]], 26: [["cockpit", 0, 110]], 27: [["spin", 280, 470]], 28: [["cockpit", 150, 330]], 29: [["cockpit", 330, 560]], 30: [["slow", 60, 660]], 31: [["splash", 230, 640]], 32: [["moon", 0, 560]],
  33: [["mir", 60, 150]], 34: [["mir", 150, 250]], 35: [["mir", 260, 340]], 36: [["mir", 348, 385]], 37: [["mir", 385, 480]], 38: [["mir", 480, 680]], 39: [["hatch", 0, 110]], 40: [["hatch", 110, 290]], 41: [["hatch", 290, 480]], 42: [["hatch", 520, 690]], 43: [["dark", 0, 250]], 44: [["thumb", 0, 330]], 45: [["thumb", 330, 719]], 46: [["dark", 400, 700]],
  47: [["iss", 0, 200]], 48: [["iss", 200, 470]], 49: [["iss", 470, 719]], 50: [["pov", 60, 330]], 51: [["pov", 330, 640]], 52: [["drown", 0, 260]], 53: [["drown", 260, 480]], 54: [["night", 0, 240]], 55: [["night", 240, 600]], 56: [["drown", 480, 719]], 57: [["pump", 0, 400]], 58: [["pump", 400, 700]],
  59: [["puff", 240, 330], ["spin", 480, 600], ["mir", 400, 470], ["drown", 520, 640]], 60: [["night", 540, 710]], 61: [["eva65", 120, 220], ["cockpit", 560, 660], ["hatch", 80, 170]], 62: [["iss", 40, 230]],
};
const IRIS = new Set([5, 20, 33, 47, 59]);   // 이야기가 바뀌는 줄
const DROP = new Set(["reentry", "splash", "hatch"]);
const BOX: Record<number, [string, string]> = {
  5: ["1965년 3월", GOLD], 7: ["12분", ICE], 9: ["우주복이 부풀다", RED], 17: ["386km 벗어남", RED], 18: ["이틀 밤", GOLD], 20: ["1966년", GOLD], 21: ["제미니 8호", GOLD], 22: ["세계 첫 도킹", GREEN], 27: ["꺼지지 않는 분사기", RED], 28: ["1초에 약 0.8바퀴", RED],
  30: ["돌아갈 연료 75% 사용", RED], 32: ["3년 뒤 · 1969년", GOLD], 34: ["미르 · 1997년 6월", GOLD], 35: ["화물선 7톤", GOLD], 39: ["남은 공기 20여 분", RED], 43: ["정전", RED], 44: ["엄지로 잰 회전", GREEN], 45: ["6분에 한 바퀴", ICE],
  48: ["2013.7.16", GOLD], 49: ["44분째", GOLD], 56: ["물 약 1.5리터", ICE], 58: ["일주일 전에도 샜다", RED],
};
const DEPTH: Record<number, [number, number]> = {};

type Part = { t0: number; t1: number; id: string; a: number; b: number; line: number };
const Pic: React.FC<{ id: string; shots: FilmProps["shots"]; k720: number; style?: React.CSSProperties }> = ({ id, shots, k720, style }) => {
  const s = shots[id];
  if (!s || !s.n) return null;
  const k = (Math.max(0, Math.min(719, k720)) * (s.n - 1)) / 719;
  const a = Math.max(0, Math.min(s.n - 1, Math.floor(k))), b = Math.min(s.n - 1, a + 1), w = clamp01(k - a);
  const src = (i: number) => staticFile(`film/3d/${id}/${String(i).padStart(4, "0")}.${s.png ? "png" : "jpg"}`);
  const st: React.CSSProperties = { position: "absolute", left: 0, top: 0, width: LW, height: LH };
  return (<div style={{ position: "absolute", left: 0, top: 0, width: LW, height: LH, overflow: "hidden", ...style }}>
    <Img src={src(a)} style={st} />
    {w > 0.02 && b !== a ? <Img src={src(b)} style={{ ...st, opacity: w }} /> : null}
  </div>);
};
const capText = (s: string) => s.split(/(\*[^\s,.?]+)/g);
const stroke = (w: number) => ({ WebkitTextStroke: `${w}px #000`, paintOrder: "stroke fill" as any });

export const E20270116spaceclose: React.FC<FilmProps> = (P) => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const tm = P.timing; const n = tm.lines.length;
  const s = (i: number) => L(tm, i).start;
  const at = (i: number) => fr(s(i));
  const cur = (() => { let i = 0; for (let k = 0; k < n; k++) if (t >= s(k) - 0.05) i = k; return i; })();
  const parts: Part[] = [];
  for (let i = 0; i < n; i++) {
    const a = i === 0 ? 0 : s(i) - 0.05, b = i + 1 < n ? s(i + 1) - 0.05 : tm.duration + 1.3, c = SEG[i];
    c.forEach((x, j) => parts.push({ t0: a + ((b - a) * j) / c.length, t1: a + ((b - a) * (j + 1)) / c.length, id: x[0], a: x[1], b: x[2], line: i }));
  }
  let pi = 0; parts.forEach((p, i) => { if (t >= p.t0) pi = i; });
  const p = parts[pi], prev = pi > 0 ? parts[pi - 1] : null;
  const pos = (q: Part, tt: number) => lerp(q.a, q.b, (tt - q.t0) / Math.max(0.1, q.t1 - q.t0));
  const k = Math.min(p.b, pos(p, t));
  const joined = !!prev && prev.id === p.id && Math.abs(prev.b - p.a) <= 22;   // 같은 장면이 이어지면 전환 없음
  const d = f - Math.ceil(p.t0 * FPS);
  const first = prev && prev.line !== p.line;
  const kind = !prev || joined ? "none" : first && IRIS.has(p.line) ? "iris" : DROP.has(p.id) && prev.id !== p.id ? "drop" : pi % 3 === 0 ? "flash" : "whip";
  const len = kind === "iris" ? 20 : TR;
  const on = kind !== "none" && d >= 0 && d < len;
  const u = on ? (d + 1) / (len + 1) : 1; const e = 1 - Math.pow(1 - u, 3);
  const pk = prev ? Math.min(719, prev.b + ((prev.b - prev.a) / Math.max(1, (prev.t1 - prev.t0) * FPS)) * d) : 0;
  const dir = pi % 2 ? 1 : -1; const blur = (1 - e) * 26;
  let A: React.CSSProperties = {}, B: React.CSSProperties = {};
  if (on && kind === "whip") { A = { transform: `translateX(${-dir * e * LW}px)`, filter: `blur(${blur}px)` }; B = { transform: `translateX(${dir * (1 - e) * LW}px)`, filter: `blur(${blur}px)` }; }
  if (on && kind === "drop") { A = { transform: `translateY(${-e * LH}px)`, filter: `blur(${blur}px)` }; B = { transform: `translateY(${(1 - e) * LH}px)`, filter: `blur(${blur}px)` }; }
  if (on && kind === "iris") { B = { clipPath: `circle(${Math.pow(u, 1.9) * 1150}px at 50% 50%)` }; }
  const flash = on && kind === "flash" ? 0.6 * (1 - u) : 0;
  const hook = cur === 0 ? 1 - clamp01((t - 3.3) / 0.25) : 0;
  const box = BOX[cur], dep = DEPTH[cur];
  const cap = (P as any).caps?.[cur] as string | undefined;
  const capIn = clamp01((t - s(cur)) / 0.15);
  const last = cur === n - 1;
  const lu = clamp01((t - s(cur)) / Math.max(0.5, L(tm, cur).end - s(cur) - 0.2));
  const depthShown = dep;
  return (
    <AbsoluteFill style={{ background: "#000", fontFamily: SANS }}>
      {on && kind !== "flash" && prev ? <Pic id={prev.id} shots={P.shots} k720={pk} style={A} /> : null}
      <Pic id={p.id} shots={P.shots} k720={k} style={B} />
      {on && kind === "iris" ? <div data-qa-skip="1" style={{ position: "absolute", left: LW / 2, top: LH / 2, width: 0, height: 0 }}><div style={{ position: "absolute", left: -Math.pow(u, 1.9) * 1150 - 14, top: -Math.pow(u, 1.9) * 1150 - 14, width: Math.pow(u, 1.9) * 2300, height: Math.pow(u, 1.9) * 2300, borderRadius: "50%", border: "14px solid #0b0704", boxShadow: "0 0 70px 24px rgba(0,0,0,0.75)" }} /></div> : null}
      {flash > 0 ? <AbsoluteFill style={{ background: "#fff", opacity: flash }} /> : null}
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,0.35) 0%, transparent 18%, transparent 68%, rgba(0,0,0,0.75) 100%)" }} />
      {hook > 0 && (
        <div style={{ position: "absolute", left: 0, right: 0, top: 290, textAlign: "center", opacity: hook }}>
          <div style={{ fontWeight: 900, fontSize: 160, lineHeight: 1.05, color: "#fff", ...stroke(16), textShadow: "0 14px 50px rgba(0,0,0,0.8)" }}>우주에서<br /><span style={{ color: RED }}>익사할 뻔했다</span></div>
        </div>
      )}
      {depthShown && dep ? (
        <div style={{ position: "absolute", left: LSAFE, top: 120, fontFamily: MONO, fontWeight: 900, fontSize: 104, color: "#fff", ...stroke(12) }}>−{Math.round(lerp(dep[0], dep[1], 1 - Math.pow(1 - lu, 2))).toLocaleString("en-US")}m</div>
      ) : null}
      {box && (() => {
        const o = sp(f, at(cur) + 6);
        return (
          <div style={{ position: "absolute", right: LSAFE, top: 120, transform: `scale(${0.8 + 0.2 * o})`, transformOrigin: "right top", opacity: o }}>
            <div style={{ padding: "18px 34px", borderRadius: 18, background: "rgba(8,10,14,0.78)", border: `3px solid ${box[1]}`, fontWeight: 900, fontSize: 64, color: box[1], boxShadow: "0 18px 40px rgba(0,0,0,0.5)" }}>{box[0]}</div>
          </div>
        );
      })()}
      {!last && cap ? (
        <div style={{ position: "absolute", left: LSAFE + 80, right: LSAFE + 80, bottom: 70, textAlign: "center", wordBreak: "keep-all", textWrap: "balance" as any, opacity: capIn }}>
          <span style={{ fontWeight: 800, fontSize: 54, lineHeight: 1.25, color: "#fff", ...stroke(9) }}>
            {capText(cap).map((q, i) => q.startsWith("*") ? <span key={i} style={{ color: GOLD }}>{q.slice(1)}</span> : <span key={i}>{q}</span>)}
          </span>
        </div>
      ) : null}
      {last && (() => {
        const o = sp(f, at(cur) + 4);
        return (
          <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
            <div style={{ transform: `scale(${0.85 + 0.15 * o})`, opacity: o, background: "#fff", borderRadius: 28, padding: "34px 60px", display: "flex", alignItems: "center", gap: 30, boxShadow: "0 30px 80px rgba(0,0,0,0.6)" }}>
              <svg width="96" height="96" viewBox="0 0 24 24"><path fill="#ff3b3b" d="M2 21h4V9H2v12zm20-11c0-1.1-.9-2-2-2h-6.3l1-4.6v-.3c0-.4-.2-.8-.4-1.1L13.2 1 6.6 7.6C6.2 8 6 8.5 6 9v10c0 1.1.9 2 2 2h9c.8 0 1.5-.5 1.8-1.2l3-7.1c.1-.2.2-.5.2-.7v-2z" /></svg>
              <div style={{ fontWeight: 900, fontSize: 64, color: "#111", lineHeight: 1.15 }}>구독·좋아요 누르고<br /><span style={{ color: "#e02424" }}>다음 주제는 댓글로</span></div>
            </div>
          </AbsoluteFill>
        );
      })()}
      <FilmQA starts={P.timing.lines.map((l) => l.start)} end={P.timing.duration} />
      {P.audio ? <Audio src={staticFile(P.audio)} /> : null}
    </AbsoluteFill>
  );
};

export const ThumbSpaceclose: React.FC<FilmProps> = (P) => {
  const en = P.lang === "en";
  return (
    <AbsoluteFill style={{ background: "#000", fontFamily: SANS }}>
      <Pic id="drown" shots={P.shots} k720={90} style={{ filter: "contrast(1.18) saturate(1.3)" }} />
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,0.55) 0%, transparent 40%, transparent 72%, rgba(0,0,0,0.5) 100%)" }} />
      <div style={{ position: "absolute", left: 80, top: 60, lineHeight: 1.04 }}>
        <div style={{ fontWeight: 900, fontSize: en ? 150 : 180, color: "#fff", ...stroke(18) }}>{en ? "DROWNING" : "우주에서"}</div>
        <div style={{ fontWeight: 900, fontSize: en ? 150 : 180, color: RED, ...stroke(18) }}>{en ? "IN SPACE" : "익사할 뻔했다"}</div>
      </div>
      <div style={{ position: "absolute", left: 90, bottom: 70, padding: "16px 34px", borderRadius: 16, background: GOLD, fontWeight: 900, fontSize: 64, color: "#111", transform: "rotate(-2deg)" }}>{en ? "real accident, 2013" : "2013년 실제 사고"}</div>
    </AbsoluteFill>
  );
};
