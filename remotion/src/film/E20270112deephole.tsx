// 2027-01-12 롱폼 "땅을 잘못 팠더니 벌어진 일" (가로 1920x1080, 약 5분 39초).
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
  0: [["vortex", 20, 120], ["section", 190, 330]], 1: [["vortex", 330, 520]], 2: [["vortex", 170, 300]], 3: [["crater", 330, 540]], 4: [["shaft", 330, 700]], 5: [["collapse", 110, 210], ["core", 300, 460]],
  6: [["rig", 0, 110]], 7: [["rig", 110, 190]], 8: [["section", 0, 130]], 9: [["section", 130, 290]], 10: [["rig", 190, 330]], 11: [["rig", 330, 400]], 12: [["rig", 400, 580]], 13: [["vortex", 0, 80]],
  14: [["section", 340, 500]], 15: [["mine", 0, 180]], 16: [["section", 290, 380]], 17: [["mine", 180, 340], ["section", 420, 560]], 18: [["mine", 340, 460]], 19: [["mine", 460, 640]], 20: [["lift", 0, 360]], 21: [["lift", 360, 600]],
  22: [["geyser", 0, 85]], 23: [["vortex", 230, 460]], 24: [["vortex", 40, 220]], 25: [["vortex", 440, 640]], 26: [["geyser", 70, 480]], 27: [["falls", 0, 110]], 28: [["falls", 110, 270]], 29: [["falls", 270, 400], ["falls", 470, 690]],
  30: [["popup", 40, 340]], 31: [["popup", 340, 690]], 32: [["section", 560, 719], ["mine", 600, 719]], 33: [["lift", 560, 719]],
  34: [["crater", 560, 660]], 35: [["crater", 0, 130]], 36: [["crater", 130, 260]], 37: [["crater", 260, 380], ["crater", 480, 620]], 38: [["collapse", 0, 70]], 39: [["collapse", 30, 122]], 40: [["collapse", 122, 330]], 41: [["collapse", 490, 610]],
  42: [["collapse", 610, 690]], 43: [["crater", 340, 520]], 44: [["crater", 190, 300]], 45: [["collapse", 330, 450], ["collapse", 540, 660]], 46: [["descent", 0, 220]], 47: [["descent", 220, 400]], 48: [["descent", 420, 690]],
  49: [["dying", 0, 220]], 50: [["dying", 220, 500]], 51: [["dying", 500, 690]],
  52: [["shaft", 0, 130]], 53: [["tower", 0, 240]], 54: [["tower", 240, 480]], 55: [["shaft", 100, 250]], 56: [["tower", 480, 640], ["depth", 0, 220]], 57: [["depth", 260, 690]], 58: [["fossil", 0, 480]], 59: [["shaft", 240, 370]],
  60: [["mud", 0, 520]], 61: [["snap", 40, 245]], 62: [["snap", 228, 420]], 63: [["shaft", 370, 480]], 64: [["shaft", 470, 690]], 65: [["plastic", 0, 70]], 66: [["core", 180, 400]], 67: [["plastic", 40, 220]], 68: [["plastic", 180, 560]],
  69: [["tower", 560, 710]], 70: [["cap", 60, 650]], 71: [["shaft", 300, 420], ["cap", 0, 90]], 72: [["core", 0, 340]],
  73: [["vortex", 300, 400], ["crater", 400, 480], ["shaft", 540, 640]], 74: [["core", 340, 600]], 75: [["vortex", 500, 580], ["descent", 60, 120], ["tower", 340, 430]], 76: [["core", 480, 719]],
};
const IRIS = new Set([6, 34, 52, 73]);   // 이야기가 바뀌는 줄
const DROP = new Set(["shaft", "section", "depth", "plastic", "mine", "snap"]);
const BOX: Record<number, [string, string]> = {
  6: ["1980.11.20 루이지애나", GOLD], 7: ["깊이 약 3m", ICE], 9: ["−370m", RED], 12: ["시추탑 45m", GOLD], 15: ["높이 24m = 아파트 8층", GOLD], 18: ["광부 50여 명", GOLD], 21: ["전원 탈출", GREEN], 23: ["지름 400m", RED],
  24: ["바지선 11척 + 예인선", RED], 25: ["축구장 30개+", RED], 26: ["물기둥 120m", ICE], 28: ["운하가 거꾸로", ICE], 29: ["폭포 50m", ICE], 30: ["9척이 다시 떠오름", GREEN], 31: ["3m → 60m", ICE], 33: ["사망자 0명", GREEN],
  35: ["투르크메니스탄", GOLD], 37: ["지름 70m · 깊이 30m", RED], 39: ["1971년?", GOLD], 43: ["50년 넘게", RED], 44: ["공식 기록 없음", GOLD], 46: ["2013년", GOLD], 48: ["살아 있는 세균", GREEN], 50: ["불길 1/3로", ICE],
  53: ["1970년 · 콜라반도", GOLD], 55: ["지름 23cm", ICE], 57: ["에베레스트 8,849m", ICE], 58: ["−6,000m 플랑크톤 화석", GREEN], 60: ["수소 가스", GOLD], 61: ["1984년", RED], 62: ["파이프 5km 끊어짐", RED], 66: ["예상 100도 → 180도", RED],
  71: ["지옥의 비명? 지어낸 말", GOLD], 72: ["지구 중심까지 6,371km", ICE],
};
// 내려가는 깊이 숫자 (줄: 시작 m → 끝 m)
const DEPTH: Record<number, [number, number]> = { 4: [9000, 12000], 52: [0, 1200], 56: [7000, 9583], 59: [4200, 5600], 63: [7000, 7900], 64: [8000, 12262] };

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

export const E20270112deephole: React.FC<FilmProps> = (P) => {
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
  const depthShown = dep && (cur !== 56 || p.id === "depth");
  return (
    <AbsoluteFill style={{ background: "#000", fontFamily: SANS }}>
      {on && kind !== "flash" && prev ? <Pic id={prev.id} shots={P.shots} k720={pk} style={A} /> : null}
      <Pic id={p.id} shots={P.shots} k720={k} style={B} />
      {on && kind === "iris" ? <div data-qa-skip="1" style={{ position: "absolute", left: LW / 2, top: LH / 2, width: 0, height: 0 }}><div style={{ position: "absolute", left: -Math.pow(u, 1.9) * 1150 - 14, top: -Math.pow(u, 1.9) * 1150 - 14, width: Math.pow(u, 1.9) * 2300, height: Math.pow(u, 1.9) * 2300, borderRadius: "50%", border: "14px solid #0b0704", boxShadow: "0 0 70px 24px rgba(0,0,0,0.75)" }} /></div> : null}
      {flash > 0 ? <AbsoluteFill style={{ background: "#fff", opacity: flash }} /> : null}
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,0.35) 0%, transparent 18%, transparent 68%, rgba(0,0,0,0.75) 100%)" }} />
      {hook > 0 && (
        <div style={{ position: "absolute", left: 0, right: 0, top: 290, textAlign: "center", opacity: hook }}>
          <div style={{ fontWeight: 900, fontSize: 160, lineHeight: 1.05, color: "#fff", ...stroke(16), textShadow: "0 14px 50px rgba(0,0,0,0.8)" }}>36cm 구멍에<br /><span style={{ color: RED }}>호수가 사라졌다</span></div>
        </div>
      )}
      {depthShown && dep ? (
        <div style={{ position: "absolute", left: LSAFE, top: 120, fontFamily: MONO, fontWeight: 900, fontSize: 104, color: cur === 64 || cur === 4 ? "#ff9a5a" : "#fff", ...stroke(12) }}>−{Math.round(lerp(dep[0], dep[1], 1 - Math.pow(1 - lu, 2))).toLocaleString("en-US")}m</div>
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

export const ThumbDeephole: React.FC<FilmProps> = (P) => {
  const en = P.lang === "en";
  return (
    <AbsoluteFill style={{ background: "#000", fontFamily: SANS }}>
      <Pic id="vortex" shots={P.shots} k720={250} style={{ filter: "contrast(1.18) saturate(1.3)" }} />
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,0.55) 0%, transparent 40%, transparent 72%, rgba(0,0,0,0.5) 100%)" }} />
      <div style={{ position: "absolute", left: 80, top: 60, lineHeight: 1.04 }}>
        <div style={{ fontWeight: 900, fontSize: en ? 150 : 180, color: "#fff", ...stroke(18) }}>{en ? "ONE SMALL HOLE" : "구멍 하나에"}</div>
        <div style={{ fontWeight: 900, fontSize: en ? 150 : 180, color: RED, ...stroke(18) }}>{en ? "ATE A LAKE" : "호수가 사라졌다"}</div>
      </div>
      <div style={{ position: "absolute", left: 90, bottom: 70, padding: "16px 34px", borderRadius: 16, background: GOLD, fontWeight: 900, fontSize: 64, color: "#111", transform: "rotate(-2deg)" }}>{en ? "real accident, 1980" : "1980년 실제 사고"}</div>
    </AbsoluteFill>
  );
};
