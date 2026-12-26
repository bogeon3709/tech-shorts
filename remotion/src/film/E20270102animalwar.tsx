// 2027-01-02 롱폼 "동물을 무기로 만든 미친 계획들" (가로 1920x1080, 약 5분 40초). 장 안내(카드·글자) 없음.
import React from "react";
import { FilmQA } from "./FilmQA";
import { AbsoluteFill, Audio, Img, staticFile, useCurrentFrame } from "remotion";
import { FilmProps, FPS, L, SANS, MONO, clamp01, ease, fr, lerp, sp } from "./kit";

const LW = 1920, LH = 1080, LSAFE = 90;
const GOLD = "#ffc46b", RED = "#ff5a5a", ICE = "#9fe0ff", GREEN = "#7dffa8";

// [시작 줄, 끝 줄(포함), 장면, 시작 프레임, 끝 프레임] — 프레임은 720 기준
const SEG: [number, number, string, number, number][] = [
  [0, 0, "park", 0, 90], [1, 1, "park", 90, 250], [2, 2, "xray", 100, 260], [3, 3, "xray", 300, 420], [4, 4, "park", 480, 700],
  [5, 5, "cockpit", 300, 450], [6, 6, "dolphin", 250, 450], [7, 7, "batbomb", 250, 500],
  [8, 8, "glide", 0, 90], [9, 9, "glide", 90, 200], [10, 10, "cockpit", 0, 40], [11, 11, "cockpit", 40, 80], [12, 12, "cockpit", 80, 140],
  [13, 13, "cockpit", 140, 190], [14, 14, "cockpit", 190, 300], [15, 15, "cockpit", 20, 70], [16, 16, "cockpit", 70, 130], [17, 17, "glide", 200, 300],
  [18, 18, "glide", 300, 420], [19, 19, "cockpit", 300, 450], [20, 20, "cockpit", 450, 600], [21, 21, "cockpit", 600, 719], [22, 22, "glide", 420, 560],
  [23, 23, "glide", 560, 650], [24, 24, "glide", 650, 719], [25, 25, "cockpit", 500, 719],
  [26, 26, "batcave", 0, 60], [27, 27, "batcave", 60, 160], [28, 28, "batcave", 160, 230], [29, 29, "batcave", 230, 400], [30, 30, "batcave", 400, 520],
  [31, 31, "batbomb", 160, 200], [32, 32, "batcave", 520, 620], [33, 33, "batbomb", 0, 80], [34, 34, "batbomb", 260, 400], [35, 35, "batcave", 620, 719],
  [36, 36, "batbomb", 80, 118], [37, 37, "batbomb", 118, 150], [38, 38, "batbomb", 110, 170], [39, 39, "batbomb", 170, 260], [40, 40, "batcave", 300, 400],
  [41, 41, "batcave", 400, 480], [42, 42, "batbomb", 200, 300], [43, 43, "batbomb", 300, 420], [44, 44, "batbomb", 420, 560], [45, 45, "batbomb", 560, 640],
  [46, 46, "batbomb", 640, 700], [47, 47, "batbomb", 680, 719],
  [48, 48, "park", 0, 60], [49, 49, "park", 60, 140], [50, 50, "park", 140, 220], [51, 51, "xray", 0, 100], [52, 52, "xray", 100, 180], [53, 53, "xray", 180, 280],
  [54, 54, "xray", 280, 380], [55, 55, "park", 220, 300], [56, 56, "park", 300, 380], [57, 57, "xray", 380, 520], [58, 58, "xray", 520, 719], [59, 59, "park", 380, 480],
  [60, 60, "park", 480, 560], [61, 61, "park", 560, 680], [62, 62, "park", 600, 719], [63, 63, "xray", 600, 719], [64, 64, "xray", 0, 120],
  [65, 65, "harbor", 0, 140], [66, 66, "harbor", 140, 300], [67, 67, "dolphin", 0, 150], [68, 68, "dolphin", 150, 300], [69, 69, "dolphin", 300, 600],
  [70, 70, "harbor", 300, 450], [71, 71, "harbor", 450, 600], [72, 72, "dolphin", 380, 540], [73, 73, "harbor", 600, 719],
  [74, 74, "cockpit", 600, 719], [75, 75, "batbomb", 500, 719], [76, 76, "park", 560, 719], [77, 77, "dolphin", 400, 600], [78, 78, "harbor", 300, 500],
  [79, 79, "xray", 400, 719], [80, 80, "harbor", 0, 300],
];
const BOX: Record<number, [string, string]> = {
  4: ["CIA 실제 작전", RED], 11: ["B. F. 스키너", GOLD], 13: ["제너럴 밀스", GOLD], 19: ["비둘기 3마리", ICE], 23: ["1948 해군 재도전", GOLD], 24: ["1953 취소", RED],
  28: ["라이틀 애덤스 · 치과의사", GOLD], 29: ["박쥐 수백만 마리", ICE], 36: ["손가락 마디 크기", GOLD], 37: ["네이팜", RED], 38: ["박쥐 약 1,000마리", ICE],
  40: ["1943년 5월", GOLD], 43: ["미군 기지 화재", RED], 45: ["불 10배 이상", RED], 46: ["1944 취소", RED],
  51: ["어쿠스틱 키티", GOLD], 52: ["귓속 마이크", ICE], 53: ["송신기", ICE], 54: ["꼬리 안테나", ICE], 58: ["약 2천만 달러", RED],
  61: ["택시에 치였다?", RED], 62: ["반박: 살아남았다", GREEN], 63: ["1967 실패", RED], 64: ["2001 문서 공개", GOLD],
  66: ["미 해군 · 1959~", ICE], 68: ["기뢰 탐지", GOLD], 71: ["2003 이라크전", GOLD], 73: ["의회: 은퇴 금지", GREEN],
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

export const E20270102animalwar: React.FC<FilmProps> = (P) => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const tm = P.timing; const n = tm.lines.length;
  const s = (i: number) => L(tm, i).start;
  const at = (i: number) => fr(s(i));
  const cur = (() => { let i = 0; for (let k = 0; k < n; k++) if (t >= s(k) - 0.05) i = k; return i; })();
  const endT = (i: number) => (i + 1 < n ? s(i + 1) : tm.duration + 1.0);
  // 장면 고르기
  let id = "park", k = 0;
  for (const [a, b, sid, f0, f1] of SEG) {
    if (cur >= a && cur <= b) {
      const u = clamp01((t - s(a)) / Math.max(0.1, endT(b) - s(a)));
      id = sid; k = lerp(f0, f1, u);
      break;
    }
  }
  // 훅: 0~0.8초 몸속 장치가 빛나는 고양이 / 0.8~1.6초 불타는 마을 / 1.6~3초 밤 공원의 고양이
  if (cur === 0 && f < 96) {
    if (f < 24) { id = "xray"; k = 340 + f * 2; } else if (f < 48) { id = "batbomb"; k = 600 + (f - 24) * 2; } else { id = "park"; k = (f - 48) * 1.5; }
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
          <div style={{ fontWeight: 900, fontSize: 150, lineHeight: 1.05, color: "#fff", ...stroke(14), textShadow: "0 14px 50px rgba(0,0,0,0.8)" }}>고양이에게<br /><span style={{ color: RED }}>도청기를 심었다</span></div>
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

export const ThumbAnimalwar: React.FC<FilmProps> = (P) => {
  const en = P.lang === "en";
  const stroke = (w: number) => ({ WebkitTextStroke: `${w}px #000`, paintOrder: "stroke fill" as any });
  return (
    <AbsoluteFill style={{ background: "#000", fontFamily: SANS }}>
      <Blend id="xray" shots={P.shots} k={(560 * ((P.shots.xray?.n || 720) - 1)) / 719} />
      <AbsoluteFill style={{ background: "linear-gradient(90deg, rgba(0,0,0,0.85) 0%, rgba(0,0,0,0.45) 45%, transparent 75%)" }} />
      <div style={{ position: "absolute", left: 90, top: 190, lineHeight: 1.05 }}>
        <div style={{ fontWeight: 900, fontSize: en ? 150 : 170, color: "#fff", ...stroke(14) }}>{en ? "THE CIA BUGGED" : "고양이에게"}</div>
        <div style={{ fontWeight: 900, fontSize: en ? 150 : 170, color: RED, ...stroke(14) }}>{en ? "A REAL CAT" : "도청기를 심었다"}</div>
        <div style={{ marginTop: 40, display: "inline-block", padding: "16px 34px", borderRadius: 16, background: GOLD, fontWeight: 900, fontSize: 64, color: "#111", transform: "rotate(-2deg)" }}>{en ? "real animal weapon plans" : "CIA 실제 작전"}</div>
      </div>
    </AbsoluteFill>
  );
};
