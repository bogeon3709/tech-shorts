// 2027-01-24 롱폼 "인간이 만든 가장 위험한 물질 5가지" (가로 1920x1080). 틀은 E20270120selftest 과 같음.
// 장면 전환: 이야기가 바뀔 때 = 구멍이 열림(iris), 아래로 내려갈 때 = 떨어짐(drop), 그 밖엔 옆으로 휙(whip)·흰 번쩍임(flash) 을 번갈아.
import React from "react";
import { FilmQA } from "./FilmQA";
import { AbsoluteFill, Audio, Img, staticFile, useCurrentFrame } from "remotion";
import { FilmProps, FPS, L, SANS, clamp01, fr, lerp, sp } from "./kit";

const LW = 1920, LH = 1080, LSAFE = 90, TR = 9;
const GOLD = "#ffc46b", RED = "#ff5a5a", ICE = "#9fe0ff", GREEN = "#7dffa8";
type Cut = [string, number, number];
// 줄마다 보여 줄 장면들 [장면, 시작, 끝] — 프레임은 720 기준, 여러 개면 그 줄을 똑같이 나눔
const SEG: Record<number, Cut[]> = {
  0: [["flee", 60, 300]], 1: [["burn", 60, 320]], 2: [["glove", 90, 330]], 3: [["cart", 300, 640]], 4: [["city", 100, 400]], 5: [["cork", 100, 330], ["lava", 200, 420], ["anni", 60, 300]],
  6: [["flask", 0, 170]], 7: [["town", 0, 170]], 8: [["flask", 170, 560]], 9: [["town", 170, 719]], 10: [["flee", 300, 719]], 11: [["flask", 560, 719], ["cork", 420, 719]], 12: [["cork", 0, 420]], 13: [["hood", 0, 330]],
  14: [["burn", 66, 150]], 15: [["burn", 150, 215]], 16: [["burn", 215, 480]], 17: [["ash", 40, 520]], 18: [["water", 100, 480]], 19: [["spill", 0, 170]], 20: [["spill", 170, 719]], 21: [["burn", 480, 719], ["ash", 520, 719]], 22: [["water", 480, 719]], 23: [["chip", 60, 660]],
  24: [["glove", 0, 100]], 25: [["hood", 330, 560]], 26: [["hood", 560, 719], ["rule", 500, 719]], 27: [["glove", 100, 420]], 28: [["soak", 40, 600]], 29: [["glove", 420, 719]], 30: [["brain", 0, 330]], 31: [["brain", 330, 719]], 32: [["empty", 60, 640]], 33: [["rule", 0, 500]],
  34: [["cool", 0, 160]], 35: [["reactor", 40, 560]], 36: [["lava", 0, 640]], 37: [["cool", 160, 700]], 38: [["cart", 0, 560]], 39: [["stand", 0, 420]], 40: [["stand", 420, 719]], 41: [["shot", 150, 640]], 42: [["cart", 560, 719], ["cool", 600, 719]],
  43: [["trap", 0, 160]], 44: [["anni", 40, 316]], 45: [["anni", 314, 440]], 46: [["city", 110, 430]], 47: [["trap", 160, 719]], 48: [["truck", 0, 400]], 49: [["truck", 400, 719]], 50: [["count", 0, 600]], 51: [["years", 40, 660]],
  52: [["town", 560, 719], ["burn", 330, 440], ["glove", 330, 460], ["count", 600, 719]], 53: [["reactor", 420, 719], ["rule", 100, 400]], 54: [["anni", 60, 260]], 55: [["truck", 150, 560]],
};
const IRIS = new Set([6, 14, 24, 34, 43, 52]);   // 이야기가 바뀌는 줄
const DROP = new Set(["spill", "lava", "soak", "years"]);
const BOX: Record<number, [string, string]> = {
  6: ["5위 · 냄새", GOLD], 7: ["1889년 · 독일", GOLD], 8: ["티오아세톤", GREEN], 10: ["구토 · 기절 · 대피", RED], 12: ["1967년 · 영국", GOLD],
  14: ["4위 · 불", RED], 15: ["삼불화염소", RED], 16: ["유리도 탄다", RED], 18: ["물을 부으면 폭발", RED], 19: ["1톤 유출", GOLD], 20: ["콘크리트 30cm + 자갈 90cm", RED], 23: ["반도체 공장", ICE],
  24: ["3위 · 물방울", ICE], 25: ["1996년 · 미국", GOLD], 27: ["디메틸수은", ICE], 28: ["15초 만에 통과", RED], 30: ["5개월 뒤", RED], 32: ["10개월 뒤", ICE], 33: ["새 안전 규칙", GREEN],
  34: ["2위 · 덩어리", RED], 35: ["1986년 · 체르노빌", GOLD], 37: ["코끼리 발", RED], 39: ["5분이면 치명적", RED], 41: ["철갑탄", GOLD],
  43: ["1위 · 반물질", GOLD], 45: ["무게가 모두 에너지로", GOLD], 46: ["0.5g", RED], 48: ["2026년 3월 24일", GOLD], 50: ["반양성자 92개", GOLD], 51: ["5억 년", RED],
};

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

export const E20270124deadliest: React.FC<FilmProps> = (P) => {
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
  const box = BOX[cur];
  const cap = (P as any).caps?.[cur] as string | undefined;
  const capIn = clamp01((t - s(cur)) / 0.15);
  const last = cur === n - 1;
  return (
    <AbsoluteFill style={{ background: "#000", fontFamily: SANS }}>
      {on && kind !== "flash" && prev ? <Pic id={prev.id} shots={P.shots} k720={pk} style={A} /> : null}
      <Pic id={p.id} shots={P.shots} k720={k} style={B} />
      {on && kind === "iris" ? <div data-qa-skip="1" style={{ position: "absolute", left: LW / 2, top: LH / 2, width: 0, height: 0 }}><div style={{ position: "absolute", left: -Math.pow(u, 1.9) * 1150 - 14, top: -Math.pow(u, 1.9) * 1150 - 14, width: Math.pow(u, 1.9) * 2300, height: Math.pow(u, 1.9) * 2300, borderRadius: "50%", border: "14px solid #0b0704", boxShadow: "0 0 70px 24px rgba(0,0,0,0.75)" }} /></div> : null}
      {flash > 0 ? <AbsoluteFill style={{ background: "#fff", opacity: flash }} /> : null}
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,0.35) 0%, transparent 18%, transparent 68%, rgba(0,0,0,0.75) 100%)" }} />
      {hook > 0 && (
        <div style={{ position: "absolute", left: 0, right: 0, top: 290, textAlign: "center", opacity: hook }}>
          <div style={{ fontWeight: 900, fontSize: 160, lineHeight: 1.05, color: "#fff", ...stroke(16), textShadow: "0 14px 50px rgba(0,0,0,0.8)" }}>인간이 만든<br /><span style={{ color: RED }}>가장 위험한 물질 5</span></div>
        </div>
      )}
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

export const ThumbDeadliest: React.FC<FilmProps> = (P) => {
  const en = P.lang === "en";
  return (
    <AbsoluteFill style={{ background: "#000", fontFamily: SANS }}>
      <Pic id="glove" shots={P.shots} k720={430} style={{ filter: "contrast(1.12) saturate(1.2)", transform: "translateX(270px) translateY(40px) scale(1.3)" }} />
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,0.55) 0%, transparent 40%, transparent 72%, rgba(0,0,0,0.5) 100%)" }} />
      <div style={{ position: "absolute", left: 80, top: 60, lineHeight: 1.04 }}>
        <div style={{ fontWeight: 900, fontSize: en ? 150 : 180, color: "#fff", ...stroke(18) }}>{en ? "TWO DROPS" : "두 방울에"}</div>
        <div style={{ fontWeight: 900, fontSize: en ? 150 : 180, color: RED, ...stroke(18) }}>{en ? "WERE FATAL" : "목숨을 잃었다"}</div>
      </div>
      <div style={{ position: "absolute", left: 90, bottom: 70, padding: "16px 34px", borderRadius: 16, background: GOLD, fontWeight: 900, fontSize: 64, color: "#111", transform: "rotate(-2deg)" }}>{en ? "top 5 deadliest substances" : "가장 위험한 물질 TOP 5"}</div>
    </AbsoluteFill>
  );
};
