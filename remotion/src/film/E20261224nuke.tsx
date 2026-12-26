// 2026-12-24 롱폼 "인류가 진짜 하려던 미친 핵 계획들" (가로 1920x1080, 약 6분). 장 안내(카드·글자) 없음 — 사용자 요청.
import React from "react";
import { FilmQA } from "./FilmQA";
import { AbsoluteFill, Audio, Img, staticFile, useCurrentFrame } from "remotion";
import { FilmProps, FPS, L, SANS, MONO, clamp01, ease, fr, lerp, sp } from "./kit";

const LW = 1920, LH = 1080, LSAFE = 90;
const GOLD = "#ffc46b", RED = "#ff5a5a", ICE = "#9fe0ff", GREEN = "#7dffa8";

// [시작 줄, 끝 줄(포함), 장면, 시작 프레임, 끝 프레임]
const SEG: [number, number, string, number, number][] = [
  [0, 0, "hawaii", 150, 230], [1, 1, "hawaii", 92, 116], [2, 2, "hawaii", 116, 160], [3, 3, "hawaii", 160, 235], [4, 4, "orbit", 0, 110],
  [5, 5, "orbit", 110, 260], [6, 6, "moon", 190, 330], [7, 7, "sedan", 170, 330], [8, 8, "canal", 110, 330],
  [9, 10, "launch", 40, 330], [11, 11, "moon", 0, 80], [12, 12, "moon", 80, 150], [13, 13, "moon", 150, 222], [14, 16, "moon", 222, 420],
  [17, 18, "launch", 300, 560], [19, 21, "lunar", 0, 190], [22, 24, "lunar", 190, 520], [25, 26, "lunar", 520, 719], [27, 30, "moon", 420, 719],
  [31, 31, "launch", 0, 100], [32, 33, "launch", 100, 420], [34, 35, "orbit", 0, 58], [36, 36, "orbit", 58, 130], [37, 38, "hawaii", 0, 95],
  [39, 40, "hawaii", 95, 150], [41, 41, "orbit", 130, 330], [42, 42, "hawaii", 300, 520], [43, 43, "orbit", 330, 520], [44, 46, "hawaii", 150, 300],
  [47, 51, "sats", 0, 719], [52, 53, "orbit", 520, 719],
  [54, 57, "sedan", 0, 110], [58, 59, "sedan", 110, 182], [60, 61, "sedan", 182, 330], [62, 65, "sedan", 330, 719], [66, 67, "canal", 0, 115],
  [68, 70, "canal", 115, 719], [71, 71, "lake", 0, 110], [72, 76, "lake", 110, 719],
  [77, 77, "moon", 560, 719], [78, 78, "orbit", 600, 719], [79, 79, "canal", 600, 719], [80, 80, "sedan", 600, 719], [81, 81, "lake", 560, 719],
  [82, 82, "hawaii", 450, 719], [83, 83, "sats", 400, 719], [84, 84, "orbit", 180, 330], [85, 85, "moon", 250, 520],
];
const BOX: Record<number, [string, string]> = {
  4: ["1,400km", RED], 12: ["A119 · 1958", GOLD], 21: ["칼 세이건 · 24세", ICE], 30: ["소련 E-4", RED], 34: ["스타피시 프라임", GOLD], 35: ["고도 400km", ICE],
  36: ["1.4메가톤", RED], 39: ["밤 11시", GOLD], 45: ["가로등 약 300개 ✕", RED], 50: ["위성 6개+ 고장", RED], 52: ["1963 부분 핵실험 금지 조약", GREEN],
  55: ["플라우셰어", GOLD], 59: ["104킬로톤", RED], 62: ["지름 390m · 깊이 약 100m", GOLD], 67: ["채리엇 · 알래스카", ICE], 68: ["제2 파나마 운하", GOLD],
  72: ["1965 · 카자흐스탄", ICE], 75: ["원자 호수", RED],
};

const Blend: React.FC<{ id: string; shots: FilmProps["shots"]; k: number }> = ({ id, shots, k }) => {
  const s = shots[id];
  if (!s || !s.n) return null;
  const a = Math.max(0, Math.min(s.n - 1, Math.floor(k))), b = Math.min(s.n - 1, a + 1), w = clamp01(k - a);
  const src = (i: number) => staticFile(`film/3d/${id}/${String(i).padStart(4, "0")}.${s.png ? "png" : "jpg"}`);
  const st: React.CSSProperties = { position: "absolute", left: 0, top: 0, width: LW, height: LH };
  return (<>
    <Img src={src(a)} style={st} />
    {w > 0.02 && b !== a ? <Img src={src(b)} style={{ ...st, opacity: w }} /> : null}
  </>);
};

const capText = (s: string) => s.split(/(\*[^\s,.?]+)/g);

export const E20261224nuke: React.FC<FilmProps> = (P) => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const tm = P.timing; const n = tm.lines.length;
  const s = (i: number) => L(tm, i).start;
  const at = (i: number) => fr(s(i));
  const cur = (() => { let i = 0; for (let k = 0; k < n; k++) if (t >= s(k) - 0.05) i = k; return i; })();
  const endT = (i: number) => (i + 1 < n ? s(i + 1) : tm.duration + 1.0);
  // 장면 고르기
  let id = "hawaii", k = 0;
  for (const [a, b, sid, f0, f1] of SEG) {
    if (cur >= a && cur <= b) {
      const u = clamp01((t - s(a)) / Math.max(0.1, endT(b) - s(a)));
      id = sid; k = lerp(f0, f1, u);
      break;
    }
  }
  // 훅: 0~0.8초 하늘이 하얗게 / 0.8~1.6초 우주에서 본 섬광 / 1.6~3초 핏빛 하늘·오로라
  if (cur === 0 && f < 96) {
    if (f < 24) { id = "hawaii"; k = 100 + f * 0.8; } else if (f < 48) { id = "orbit"; k = 64 + (f - 24) * 2.0; } else { id = "hawaii"; k = 330 + (f - 48) * 2.5; }
  }
  // 표의 프레임 번호는 720프레임 기준 → 실제 렌더한 장 수로 맞춤
  k = (k * ((P.shots[id]?.n || 720) - 1)) / 719;
  const hook = cur === 0 ? 1 - clamp01((t - 3.0) / 0.3) : 0;
  const box = BOX[cur];
  const line = L(tm, cur);
  const cap = (P as any).caps?.[cur] as string | undefined;
  const capIn = clamp01((t - s(cur)) / 0.15);
  const last = cur === n - 1;
  const stroke = (w: number) => ({ WebkitTextStroke: `${w}px #000`, paintOrder: "stroke fill" as any });
  return (
    <AbsoluteFill style={{ background: "#000", fontFamily: SANS }}>
      <Blend id={id} shots={P.shots} k={k} />
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,0.45) 0%, transparent 18%, transparent 68%, rgba(0,0,0,0.75) 100%)" }} />
      {hook > 0 && (
        <div style={{ position: "absolute", left: 0, right: 0, top: 300, textAlign: "center", opacity: hook }}>
          <div style={{ fontWeight: 900, fontSize: 150, lineHeight: 1.05, color: "#fff", ...stroke(14), textShadow: "0 14px 50px rgba(0,0,0,0.8)" }}>우주에서<br /><span style={{ color: RED }}>수소폭탄을 터뜨렸다</span></div>
        </div>
      )}
      {box && (() => {
        const on = sp(f, at(cur) + 6);
        return (
          <div style={{ position: "absolute", right: LSAFE, top: 120, transform: `scale(${0.8 + 0.2 * on})`, transformOrigin: "right top", opacity: on }}>
            <div style={{ padding: "18px 34px", borderRadius: 18, background: "rgba(8,10,14,0.78)", border: `3px solid ${box[1]}`, fontWeight: 900, fontSize: 64, color: box[1], boxShadow: "0 18px 40px rgba(0,0,0,0.5)" }}>{box[0]}</div>
          </div>
        );
      })()}
      {!last && cap ? (
        <div style={{ position: "absolute", left: LSAFE + 80, right: LSAFE + 80, bottom: 70, textAlign: "center", opacity: capIn }}>
          <span style={{ fontWeight: 800, fontSize: 54, lineHeight: 1.25, color: "#fff", ...stroke(9) }}>
            {capText(cap).map((p, i) => p.startsWith("*") ? <span key={i} style={{ color: GOLD }}>{p.slice(1)}</span> : <span key={i}>{p}</span>)}
          </span>
        </div>
      ) : null}
      {last && (() => {
        const on = sp(f, at(cur) + 4);
        return (
          <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
            <div style={{ transform: `scale(${0.85 + 0.15 * on})`, opacity: on, background: "#fff", borderRadius: 28, padding: "34px 60px", display: "flex", alignItems: "center", gap: 30, boxShadow: "0 30px 80px rgba(0,0,0,0.6)" }}>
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

export const ThumbNuke: React.FC<FilmProps> = (P) => {
  const en = P.lang === "en";
  const stroke = (w: number) => ({ WebkitTextStroke: `${w}px #000`, paintOrder: "stroke fill" as any });
  return (
    <AbsoluteFill style={{ background: "#000", fontFamily: SANS }}>
      <Blend id="lunar" shots={P.shots} k={(330 * ((P.shots.lunar?.n || 720) - 1)) / 719} />
      <AbsoluteFill style={{ background: "linear-gradient(90deg, rgba(0,0,0,0.85) 0%, rgba(0,0,0,0.5) 45%, transparent 75%)" }} />
      <div style={{ position: "absolute", left: 90, top: 190, lineHeight: 1.05 }}>
        <div style={{ fontWeight: 900, fontSize: en ? 150 : 170, color: "#fff", ...stroke(14) }}>{en ? "THEY TRIED" : "달에"}</div>
        <div style={{ fontWeight: 900, fontSize: en ? 150 : 170, color: RED, ...stroke(14) }}>{en ? "TO NUKE THE MOON" : "핵폭탄을 쏘려 했다"}</div>
        <div style={{ marginTop: 40, display: "inline-block", padding: "16px 34px", borderRadius: 16, background: GOLD, fontWeight: 900, fontSize: 64, color: "#111", transform: "rotate(-2deg)" }}>{en ? "real Cold War plans" : "진짜 있었던 핵 계획들"}</div>
      </div>
    </AbsoluteFill>
  );
};
