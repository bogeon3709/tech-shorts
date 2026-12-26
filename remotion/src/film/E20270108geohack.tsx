// 2027-01-08 롱폼 "지구를 뜯어고치려던 미친 계획들" (가로 1920x1080, 약 5분 25초). 장 안내 없음. 한 줄 안에서도 장면을 둘로 나눠 빠르게 바꾸고, 장면이 바뀔 때 짧은 흰 번쩍임.
import React from "react";
import { FilmQA } from "./FilmQA";
import { AbsoluteFill, Audio, Img, staticFile, useCurrentFrame } from "remotion";
import { FilmProps, FPS, L, SANS, MONO, clamp01, ease, fr, lerp, sp } from "./kit";

const LW = 1920, LH = 1080, LSAFE = 90;
const GOLD = "#ffc46b", RED = "#ff5a5a", ICE = "#9fe0ff", GREEN = "#7dffa8";

// [줄, 장면, 시작, 끝, (둘째 장면, 시작, 끝)] — 프레임은 720 기준. 둘째 장면이 있으면 그 줄의 절반에서 바꿈
type Seg = [number, string, number, number, string?, number?, number?];
const SEG: Seg[] = [
  [0, "carrier", 0, 110, "bullet", 600, 690], [1, "carrier", 150, 330], [2, "drain", 300, 719], [3, "jungle", 300, 600], [4, "hurricane", 0, 300], [5, "earth", 0, 250],
  [6, "uboat", 0, 180], [7, "uboat", 180, 420, "uboat", 520, 640], [8, "seeding", 0, 160], [9, "bullet", 0, 60], [10, "carrier", 0, 200], [11, "carrier", 200, 400],
  [12, "bullet", 60, 200], [13, "lake", 0, 120], [14, "bullet", 330, 420], [15, "carrier", 330, 470], [16, "lake", 120, 260], [17, "bullet", 90, 160, "bullet", 160, 300],
  [18, "bullet", 440, 560], [19, "bullet", 560, 719], [20, "carrier", 420, 719], [21, "uboat", 0, 120, "carrier", 0, 120], [22, "lake", 0, 200], [23, "lake", 150, 350],
  [24, "carrier", 300, 450], [25, "carrier", 450, 600], [26, "uboat", 60, 200], [27, "carrier", 560, 719], [28, "seeding", 0, 250], [29, "carrier", 600, 719],
  [30, "lake", 300, 600], [31, "lake", 580, 719],
  [32, "drain", 0, 200], [33, "gibraltar", 0, 200], [34, "gibraltar", 200, 450], [35, "earth", 0, 120, "gibraltar", 450, 600], [36, "drain", 150, 300, "drain", 300, 450],
  [37, "drain", 450, 719], [38, "gibraltar", 520, 719], [39, "earth", 0, 200], [40, "earth", 200, 420], [41, "drain", 0, 150], [42, "drain", 500, 719],
  [43, "gibraltar", 0, 250], [44, "drain", 600, 719], [45, "earth", 0, 150],
  [46, "seeding", 0, 150], [47, "jungle", 0, 150], [48, "jungle", 150, 280], [49, "seeding", 150, 330], [50, "seeding", 330, 500], [51, "seeding", 500, 650],
  [52, "jungle", 300, 420, "jungle", 420, 520], [53, "jungle", 500, 719], [54, "seeding", 0, 200], [55, "jungle", 400, 600], [56, "seeding", 420, 719], [57, "jungle", 600, 719],
  [58, "seeding", 550, 719], [59, "earth", 150, 350],
  [60, "hurricane", 0, 200], [61, "hurricane", 150, 350], [62, "seeding", 200, 400], [63, "hurricane", 350, 450, "hurricane", 450, 560], [64, "hurricane", 450, 650],
  [65, "seeding", 300, 480], [66, "hurricane", 200, 400], [67, "hurricane", 550, 719], [68, "seeding", 500, 719], [69, "hurricane", 0, 250], [70, "earth", 200, 400],
  [71, "carrier", 0, 150, "drain", 450, 719], [72, "earth", 0, 300], [73, "earth", 300, 719], [74, "carrier", 300, 450, "gibraltar", 450, 650], [75, "earth", 400, 719],
];
const BOX: Record<number, [string, string]> = {
  0: ["길이 600m", ICE], 7: ["독일 잠수함", RED], 9: ["제프리 파이크", GOLD], 14: ["펄프 14% · 물 86%", ICE], 15: ["파이크리트", GOLD], 19: ["미 해군 제독", RED],
  20: ["선체 두께 12m", ICE], 21: ["220만 톤", ICE], 23: ["18m · 약 1,000톤", ICE], 25: ["영하 16도", ICE], 27: ["비용 3배+", RED], 29: ["1943년 12월 취소", RED],
  30: ["여름 세 번", GOLD], 33: ["헤르만 쇠르겔 · 1928", GOLD], 34: ["지브롤터 댐", GOLD], 36: ["최대 −200m", ICE], 37: ["한반도 2배+ 새 땅", GREEN], 40: ["아틀란트로파", GOLD],
  43: ["24년", GOLD], 44: ["1952 사망", RED], 45: ["1960 연구소 폐쇄", RED],
  47: ["호찌민 루트", GOLD], 49: ["요오드화은", ICE], 51: ["장마 +30~45일", ICE], 54: ["1967~1972", GOLD], 55: ["\"전쟁 말고 진흙을\"", GREEN], 56: ["뽀빠이 작전", GOLD],
  57: ["1971 보도 · 1972 폭로", RED], 59: ["1977 날씨 무기 금지 조약", GREEN],
  61: ["1962~", GOLD], 62: ["스톰퓨리", GOLD], 65: ["1969 허리케인 데비", RED], 66: ["바람 −31% · −18%", ICE], 68: ["얼릴 물방울 거의 없음", RED], 70: ["1983 종료", RED],
};

const pick = (P: FilmProps, t: number, s: (i: number) => number, endT: (i: number) => number, n: number): [string, number] => {
  let cur = 0; for (let q = 0; q < n; q++) if (t >= s(q) - 0.05) cur = q;
  const g = SEG.find((x) => x[0] === cur) || SEG[SEG.length - 1];
  const a = s(cur), b = endT(cur);
  let u = clamp01((t - a) / Math.max(0.1, b - a));
  if (g[4]) {
    if (u < 0.5) return [g[1], lerp(g[2], g[3], u / 0.5)];
    return [g[4], lerp(g[5] as number, g[6] as number, (u - 0.5) / 0.5)];
  }
  return [g[1], lerp(g[2], g[3], u)];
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

export const E20270108geohack: React.FC<FilmProps> = (P) => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const tm = P.timing; const n = tm.lines.length;
  const s = (i: number) => L(tm, i).start;
  const at = (i: number) => fr(s(i));
  const cur = (() => { let i = 0; for (let k = 0; k < n; k++) if (t >= s(k) - 0.05) i = k; return i; })();
  const endT = (i: number) => (i + 1 < n ? s(i + 1) : tm.duration + 1.0);
  let [id, k] = pick(P, t, s, endT, n);
  // 훅: 0~0.8초 얼음 항공모함 뱃머리 / 0.8~1.6초 총알이 튕기는 순간 / 1.6~3초 다시 항공모함
  if (cur === 0 && f < 96) {
    if (f < 24) { id = "carrier"; k = 60 + f * 2; } else if (f < 48) { id = "bullet"; k = 470 + (f - 24) * 1.5; } else { id = "carrier"; k = 110 + (f - 48) * 1.5; }
  }
  let flash = 0;
  for (let d = 1; d <= 7; d++) {
    const [pid] = (cur === 0 && f - d < 96) ? [f - d < 24 ? "carrier" : f - d < 48 ? "bullet" : "carrier"] : pick(P, (f - d) / FPS, s, endT, n);
    if (f - d >= 0 && pid !== id) { flash = 0.55 * (1 - (d - 1) / 7); break; }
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
      {flash > 0 ? <AbsoluteFill style={{ background: "#fff", opacity: flash }} /> : null}
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,0.45) 0%, transparent 18%, transparent 68%, rgba(0,0,0,0.75) 100%)" }} />
      {hook > 0 && (
        <div style={{ position: "absolute", left: 0, right: 0, top: 300, textAlign: "center", opacity: hook }}>
          <div style={{ fontWeight: 900, fontSize: 150, lineHeight: 1.05, color: "#fff", ...stroke(14), textShadow: "0 14px 50px rgba(0,0,0,0.8)" }}>얼음으로<br /><span style={{ color: RED }}>항공모함을 만들려 했다</span></div>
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

export const ThumbGeohack: React.FC<FilmProps> = (P) => {
  const en = P.lang === "en";
  const stroke = (w: number) => ({ WebkitTextStroke: `${w}px #000`, paintOrder: "stroke fill" as any });
  return (
    <AbsoluteFill style={{ background: "#000", fontFamily: SANS }}>
      <Blend id="carrier" shots={P.shots} k={(150 * ((P.shots.carrier?.n || 720) - 1)) / 719} />
      <AbsoluteFill style={{ background: "linear-gradient(90deg, rgba(0,0,0,0.85) 0%, rgba(0,0,0,0.45) 45%, transparent 75%)" }} />
      <div style={{ position: "absolute", left: 90, top: 190, lineHeight: 1.05 }}>
        <div style={{ fontWeight: 900, fontSize: en ? 150 : 170, color: "#fff", ...stroke(14) }}>{en ? "AN AIRCRAFT CARRIER" : "얼음으로"}</div>
        <div style={{ fontWeight: 900, fontSize: en ? 150 : 170, color: RED, ...stroke(14) }}>{en ? "MADE OF ICE" : "항공모함을 만들려 했다"}</div>
        <div style={{ marginTop: 40, display: "inline-block", padding: "16px 34px", borderRadius: 16, background: GOLD, fontWeight: 900, fontSize: 64, color: "#111", transform: "rotate(-2deg)" }}>{en ? "real plans to remake the Earth" : "실제 지구 개조 계획"}</div>
      </div>
    </AbsoluteFill>
  );
};
