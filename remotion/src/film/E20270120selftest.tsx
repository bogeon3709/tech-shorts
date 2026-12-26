// 2027-01-20 롱폼 "자기 몸으로 실험한 미친 사람들" (가로 1920x1080). 틀은 E20270116spaceclose 과 같음.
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
  0: [["run", 60, 330], ["wind", 100, 420]], 1: [["brake", 40, 300]], 2: [["tube", 150, 480]], 3: [["bugs", 60, 250], ["drink", 480, 690]], 4: [["jump", 170, 480]], 5: [["spin", 60, 160], ["heart", 100, 260], ["sore", 200, 380]],
  6: [["launch", 0, 150]], 7: [["jet", 0, 220]], 8: [["strap", 0, 330]], 9: [["strap", 330, 719]], 10: [["launch", 150, 330], ["run", 0, 200]], 11: [["run", 330, 719]], 12: [["brake", 0, 330]], 13: [["brake", 330, 620]], 14: [["wall", 70, 560]], 15: [["eye", 60, 719]], 16: [["wind", 420, 719]], 17: [["belt", 40, 620]],
  18: [["ward", 0, 170]], 19: [["body", 0, 180]], 20: [["stop", 40, 660]], 21: [["ward", 170, 400]], 22: [["ward", 400, 719]], 23: [["body", 180, 520], ["vein", 100, 440]], 24: [["tear", 40, 719]], 25: [["hall", 120, 719]], 26: [["xray", 60, 660]], 27: [["stop", 300, 560], ["hall", 0, 160]], 28: [["medal", 0, 600]], 29: [["heart", 0, 560]],
  30: [["dish", 0, 330]], 31: [["acid", 0, 360]], 32: [["bugs", 250, 600]], 33: [["acid", 360, 719]], 34: [["pig", 60, 660]], 35: [["drink", 60, 660]], 36: [["dish", 330, 719]], 37: [["churn", 0, 260]], 38: [["churn", 260, 719]], 39: [["sore", 0, 640]], 40: [["drill", 60, 700]], 41: [["die", 60, 460], ["medal", 300, 600]],
  42: [["ledge", 0, 170]], 43: [["balloon", 0, 420]], 44: [["spin", 0, 420]], 45: [["spin", 420, 719]], 46: [["limp", 0, 660]], 47: [["balloon", 420, 719]], 48: [["glove", 0, 200]], 49: [["glove", 200, 660]], 50: [["ledge", 180, 719]], 51: [["jump", 80, 420]], 52: [["jump", 420, 600], ["fall", 0, 260]], 53: [["fall", 260, 580]], 54: [["chute", 0, 460]], 55: [["chute", 460, 719]], 56: [["jet", 220, 719]],
  57: [["run", 400, 480], ["heart", 560, 660], ["bugs", 300, 380], ["fall", 580, 680]], 58: [["belt", 620, 719], ["tube", 480, 700]], 59: [["brake", 60, 220]], 60: [["wind", 40, 100], ["ward", 420, 500], ["drink", 560, 690], ["ledge", 420, 520]], 61: [["chute", 200, 460]],
};
const IRIS = new Set([6, 18, 30, 42, 57]);   // 이야기가 바뀌는 줄
const DROP = new Set(["jump", "fall", "acid", "drill"]);
const BOX: Record<number, [string, string]> = {
  6: ["1954년 · 미국", GOLD], 8: ["로켓 9개", RED], 10: ["시속 1,017km", RED], 12: ["1.4초 만에 정지", ICE], 13: ["몸무게의 46배", RED], 14: ["시속 80km 충돌과 같음", GOLD], 15: ["한동안 실명", RED], 17: ["안전벨트", GREEN],
  18: ["1929년 · 독일", GOLD], 20: ["상사의 반대", RED], 23: ["팔 → 심장 65cm", GOLD], 26: ["엑스레이 사진", ICE], 28: ["27년 뒤 · 노벨상", GOLD],
  30: ["1984년 · 호주", GOLD], 31: ["위산", GOLD], 34: ["실패", RED], 35: ["세균 배양액", GREEN], 37: ["며칠 뒤", RED], 39: ["심한 위염", RED], 41: ["2005년 · 노벨상", GOLD],
  43: ["1959년 · 23km", GOLD], 44: ["1분에 120바퀴", RED], 47: ["1960년 · 31km", GOLD], 49: ["손이 2배로", RED], 52: ["4분 36초 낙하", ICE], 53: ["시속 988km", RED], 55: ["52년 동안 1위", GOLD], 59: ["절대 따라 하지 마세요", RED],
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

export const E20270120selftest: React.FC<FilmProps> = (P) => {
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
          <div style={{ fontWeight: 900, fontSize: 160, lineHeight: 1.05, color: "#fff", ...stroke(16), textShadow: "0 14px 50px rgba(0,0,0,0.8)" }}>자기 몸으로<br /><span style={{ color: RED }}>실험한 사람들</span></div>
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

export const ThumbSelftest: React.FC<FilmProps> = (P) => {
  const en = P.lang === "en";
  return (
    <AbsoluteFill style={{ background: "#000", fontFamily: SANS }}>
      <Pic id="tube" shots={P.shots} k720={640} style={{ filter: "contrast(1.1) saturate(1.25)", transform: "translateX(330px) scale(1.12)" }} />
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,0.55) 0%, transparent 40%, transparent 72%, rgba(0,0,0,0.5) 100%)" }} />
      <div style={{ position: "absolute", left: 80, top: 60, lineHeight: 1.04 }}>
        <div style={{ fontWeight: 900, fontSize: en ? 150 : 180, color: "#fff", ...stroke(18) }}>{en ? "HE PUT A TUBE" : "자기 심장에"}</div>
        <div style={{ fontWeight: 900, fontSize: en ? 150 : 180, color: RED, ...stroke(18) }}>{en ? "IN HIS HEART" : "관을 넣었다"}</div>
      </div>
      <div style={{ position: "absolute", left: 90, bottom: 70, padding: "16px 34px", borderRadius: 16, background: GOLD, fontWeight: 900, fontSize: 64, color: "#111", transform: "rotate(-2deg)" }}>{en ? "real experiment, 1929" : "1929년 실제 실험"}</div>
    </AbsoluteFill>
  );
};
