// 2026-12-20 롱폼 "죽음을 되돌리는 기술" (가로 1920x1080, 약 6분). 장면은 줄 구간별 표(SEG)로, 3D 프레임은 앞뒤를 섞어(블렌딩) 부드럽게.
import React from "react";
import { FilmQA } from "./FilmQA";
import { AbsoluteFill, Audio, Img, staticFile, useCurrentFrame } from "remotion";
import { FilmProps, FPS, L, SANS, MONO, clamp01, ease, fr, lerp, sp } from "./kit";

export const LW = 1920, LH = 1080, LSAFE = 90;
const GOLD = "#ffc46b", RED = "#ff5a5a", ICE = "#9fe0ff", GREEN = "#7dffa8";

// [시작 줄, 끝 줄(포함), 장면, 시작 프레임, 끝 프레임]
const SEG: [number, number, string, number, number][] = [
  [0, 0, "pig", 430, 520], [1, 1, "pig", 0, 90], [2, 3, "pig", 440, 580], [4, 4, "flow", 200, 330], [5, 5, "cells", 300, 420],
  [6, 6, "brain", 400, 500], [7, 8, "cryo", 0, 170],
  [9, 9, "brain", 0, 50], [10, 14, "brain", 50, 230], [15, 18, "cells", 0, 240], [19, 22, "brain", 230, 380], [23, 26, "brain", 380, 640],
  [27, 27, "cells", 0, 120], [28, 28, "cells", 300, 470], [29, 31, "cells", 470, 719], [32, 32, "brain", 640, 719],
  [33, 33, "pig", 0, 40], [34, 38, "pig", 40, 150], [39, 40, "pig", 150, 280], [41, 42, "flow", 0, 190], [43, 44, "flow", 190, 420],
  [45, 45, "pig", 290, 400], [46, 47, "flow", 420, 719], [48, 48, "pig", 400, 440], [49, 50, "pig", 440, 540], [51, 52, "pig", 540, 640],
  [53, 54, "flow", 500, 719],
  [55, 59, "cryo", 0, 240], [60, 65, "cryo", 240, 460], [66, 70, "cryo", 460, 600], [71, 75, "cryo", 600, 719],
  [76, 76, "cells", 560, 719], [77, 78, "pig", 0, 120], [79, 79, "pig", 290, 400], [80, 81, "brain", 380, 600], [82, 84, "cells", 300, 600],
  [85, 87, "cryo", 480, 719], [88, 88, "pig", 360, 430],
];
const BOX: Record<number, [string, string]> = {
  5: ["Nature · 2022", ICE], 10: ["예일대 세스탄 연구팀", ICE], 14: ["돼지 머리 약 300개", GOLD], 17: ["4시간 대기", RED], 19: ["뇌 32개 → 브레인엑스", GOLD],
  22: ["인공 헤모글로빈 + 영양분", RED], 26: ["6시간", GREEN], 30: ["의식 뇌파 ✕", RED], 36: ["심장 정지 → 1시간", RED], 39: ["오건엑스(OrganEx)", GOLD],
  41: ["vs 에크모(ECMO)", ICE], 45: ["심장 전기 신호 ✓", GREEN], 49: ["머리·목 움직임", RED], 51: ["의식 활동 ✕", RED],
  58: ["알코어 · 미국 애리조나", ICE], 64: ["영하 196°C", ICE], 66: ["200명+", GOLD], 67: ["머리만 100명+", GOLD], 72: ["되살린 사례 0", RED], 74: ["250년 안에 10%", GOLD], 80: ["뇌사", ICE],
};
const CHAP: Record<number, [string, string]> = { 9: ["1장", "도축장에서 온 뇌"], 33: ["2장", "한 시간 전에 죽은 돼지"], 55: ["3장", "영하 196도의 대기실"], 76: ["4장", "죽음은 언제일까"] };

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

export const E20261220death: React.FC<FilmProps> = (P) => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const tm = P.timing; const n = tm.lines.length;
  const s = (i: number) => L(tm, i).start;
  const at = (i: number) => fr(s(i));
  const cur = (() => { let i = 0; for (let k = 0; k < n; k++) if (t >= s(k) - 0.05) i = k; return i; })();
  const endT = (i: number) => (i + 1 < n ? s(i + 1) : tm.duration + 1.0);
  // 장면 고르기
  let id = "pig", k = 0;
  for (const [a, b, sid, f0, f1] of SEG) {
    if (cur >= a && cur <= b) {
      const u = clamp01((t - s(a)) / Math.max(0.1, endT(b) - s(a)));
      id = sid; k = lerp(f0, f1, u);
      break;
    }
  }
  // 훅: 0~0.8초 머리 움찔 / 0.8~1.6초 피가 도는 혈관 / 이후 다시 돼지
  if (cur === 0) {
    if (f >= 24 && f < 48) { id = "flow"; k = 260 + (f - 24) * 1.5; } else { id = "pig"; k = f < 24 ? 445 + f * 1.2 : 474 + (f - 48) * 0.5; }
  }
  const hook = cur === 0 ? 1 - clamp01((t - 3.0) / 0.3) : 0;
  const box = BOX[cur];
  const chap = CHAP[cur];
  const chapOn = chap ? clamp01((t - s(cur)) / 0.35) * (1 - clamp01((t - s(cur) - 2.4) / 0.4)) : 0;
  const chapName = (() => { let c = ""; for (const k2 of Object.keys(CHAP).map(Number)) if (cur >= k2) c = `${CHAP[k2][0]} · ${CHAP[k2][1]}`; return c; })();
  const line = L(tm, cur);
  const cap = (P as any).caps?.[cur] as string | undefined;
  const capIn = clamp01((t - s(cur)) / 0.15);
  const last = cur === n - 1;
  const stroke = (w: number) => ({ WebkitTextStroke: `${w}px #000`, paintOrder: "stroke fill" as any });
  return (
    <AbsoluteFill style={{ background: "#000", fontFamily: SANS }}>
      <Blend id={id} shots={P.shots} k={k} />
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,0.45) 0%, transparent 18%, transparent 68%, rgba(0,0,0,0.75) 100%)" }} />
      {chapName && !chap ? (
        <div style={{ position: "absolute", left: LSAFE, top: 46, fontFamily: MONO, fontSize: 26, color: "rgba(255,255,255,0.8)", letterSpacing: 1 }}>{chapName}</div>
      ) : null}
      {hook > 0 && (
        <div style={{ position: "absolute", left: 0, right: 0, top: 300, textAlign: "center", opacity: hook }}>
          <div style={{ fontWeight: 900, fontSize: 150, lineHeight: 1.05, color: "#fff", ...stroke(14), textShadow: "0 14px 50px rgba(0,0,0,0.8)" }}>죽은 돼지가<br /><span style={{ color: RED }}>움직였다</span></div>
        </div>
      )}
      {chapOn > 0 && (
        <AbsoluteFill style={{ background: `rgba(0,0,0,${0.55 * chapOn})`, justifyContent: "center", alignItems: "center" }}>
          <div style={{ opacity: chapOn, transform: `translateY(${(1 - chapOn) * 30}px)`, textAlign: "center" }}>
            <div style={{ fontFamily: MONO, fontSize: 44, color: GOLD, letterSpacing: 8 }}>{chap![0]}</div>
            <div style={{ fontWeight: 900, fontSize: 112, color: "#fff", ...stroke(10) }}>{chap![1]}</div>
          </div>
        </AbsoluteFill>
      )}
      {box && !chap && (() => {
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

export const ThumbDeath: React.FC<FilmProps> = (P) => {
  const en = P.lang === "en";
  const stroke = (w: number) => ({ WebkitTextStroke: `${w}px #000`, paintOrder: "stroke fill" as any });
  return (
    <AbsoluteFill style={{ background: "#000", fontFamily: SANS }}>
      <Blend id="pig" shots={P.shots} k={Math.min(Math.max(0, (P.shots.pig?.n || 1) - 1), 470)} />
      <AbsoluteFill style={{ background: "linear-gradient(90deg, rgba(0,0,0,0.85) 0%, rgba(0,0,0,0.55) 45%, transparent 75%)" }} />
      <div style={{ position: "absolute", left: 90, top: 200, lineHeight: 1.05 }}>
        <div style={{ fontWeight: 900, fontSize: en ? 140 : 160, color: "#fff", ...stroke(14) }}>{en ? "UNDOING" : "죽음을"}</div>
        <div style={{ fontWeight: 900, fontSize: en ? 140 : 160, color: RED, ...stroke(14) }}>{en ? "DEATH" : "되돌리는 기술"}</div>
        <div style={{ marginTop: 40, display: "inline-block", padding: "16px 34px", borderRadius: 16, background: RED, fontWeight: 900, fontSize: 64, color: "#fff", transform: "rotate(-2deg)" }}>{en ? "a dead pig moved" : "죽은 돼지가 움직였다"}</div>
      </div>
    </AbsoluteFill>
  );
};
