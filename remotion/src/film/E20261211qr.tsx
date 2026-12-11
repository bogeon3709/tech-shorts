// 2026-12-11 QR코드 편: 이 편만의 구성. 자막·라벨 세트 = pop (직전 뇌세포 편은 terminal).
// 회사 로고·실제 제품 모양 없음. 공장·바코드·특허 문서는 오리지널 그림.
import React from "react";
import { AbsoluteFill, Audio, staticFile, useCurrentFrame } from "remotion";
import {
  Backdrop, Captions, CounterBox, FilmProps, FilmStyle, FPS, Grain, H, L, LightSweep, Look, MONO, MonoTag,
  SANS, SAFE, Shot, T, Tilt, W, clamp01, eo, ease, fr, lerp, sp, textW,
} from "./kit";

const MINT = "#5cf2c2";
const ORG = "#ff6b4a";
const GOLD = "#ffd35a";
const pick = (tr: number[][] | undefined, k: number) => (tr && tr.length ? tr[Math.max(0, Math.min(tr.length - 1, Math.round(k)))] : undefined);
const rnd = (k: number) => { const x = Math.sin(k * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

// 3D 와 같은 실제 QR 무늬 (25x25, 오류 정정 H)
const QR = ["1111111010010111001111111", "1000001001101000101000001", "1011101000111011001011101", "1011101010010011101011101", "1011101001010000101011101", "1000001001000000101000001", "1111111010101010101111111", "0000000001100010000000000", "0010111011011011110001001", "0110110100100000010011100", "1101101000110101111011011", "0110000010101001111001110", "0001001011110001001100111", "0101100011000011010110001", "1001111001100110001001011", "0110110100101001010101111", "1010001011101010111110001", "0000000010110111100010000", "1111111001010100101011111", "1000001011111100100010010", "1011101010101101111110000", "1011101000100111110100110", "1011101011111111001000001", "1000001001000101010110011", "1111111000110010101101101"];

const QrIcon: React.FC<{ s: number; color?: string; bg?: string; reveal?: number }> = ({ s, color = "#0b0e14", bg = "#fff", reveal = 1 }) => {
  const n = 25, q = 2, u = s / (n + 2 * q);
  const cells: React.ReactNode[] = [];
  QR.forEach((row, r) => row.split("").forEach((v, c) => {
    if (v !== "1" || (r + c) / 48 > reveal) return;
    cells.push(<rect key={`${r}-${c}`} x={(c + q) * u} y={(r + q) * u} width={u + 0.3} height={u + 0.3} fill={color} />);
  }));
  return <svg width={s} height={s} style={{ display: "block" }}><rect width={s} height={s} rx={s * 0.04} fill={bg} />{cells}</svg>;
};

// ---------------------------------------------------------------- 자동차 부품 공장: 컨베이어 위 부품 상자(QR 딱지)가 지나가며 스캐너가 읽음
const Factory: React.FC<{ on: number; f: number; y?: number }> = ({ on, f, y = 620 }) => {
  const w = W - 2 * SAFE + 80, h = 640, x0 = (W - w) / 2;
  const speed = 3.2;
  const boxes = Array.from({ length: 5 }).map((_, k) => {
    const x = ((k * 260 + f * speed) % 1300) - 260;
    return { k, x };
  });
  const scanX = w / 2;
  return (
    <Tilt rx={8} ry={-12} on={on}>
      <div style={{ position: "absolute", left: x0, top: y, width: w, height: h, borderRadius: 26, overflow: "hidden",
        background: "linear-gradient(180deg, #23303f 0%, #17202b 60%, #10161d 100%)", boxShadow: "0 50px 100px rgba(0,0,0,0.6), inset 0 0 0 2px #ffffff14" }}>
        {/* 천장 조명 */}
        {[0.2, 0.5, 0.8].map((u, k) => <div key={k} style={{ position: "absolute", left: w * u - 70, top: 26, width: 140, height: 12, borderRadius: 6, background: "#e8f2ff", boxShadow: "0 0 50px 16px #bcd6ff55" }} />)}
        {/* 뒤 선반 */}
        {[150, 250].map((yy, k) => <div key={k} style={{ position: "absolute", left: 0, right: 0, top: yy, height: 8, background: "#3a4a5c" }} />)}
        {Array.from({ length: 9 }).map((_, k) => <div key={k} style={{ position: "absolute", left: 30 + k * 105, top: 182 + (k % 2) * 100, width: 70, height: 60, borderRadius: 6, background: "#4b5c70", opacity: 0.7 }} />)}
        {/* 컨베이어 */}
        <div style={{ position: "absolute", left: 0, right: 0, top: 470, height: 46, background: "#2b2f36", borderTop: "4px solid #5a616c" }}>
          {Array.from({ length: 22 }).map((_, k) => <div key={k} style={{ position: "absolute", left: ((k * 48 + f * speed) % 1056) - 48, top: 10, width: 24, height: 24, borderRadius: 12, background: "#14171c", border: "3px solid #6a717c" }} />)}
        </div>
        {/* 부품 상자 + QR 딱지 */}
        {boxes.map(({ k, x }) => {
          const near = Math.abs(x + 100 - scanX) < 70;
          return (
            <div key={k} style={{ position: "absolute", left: x, top: 300, width: 200, height: 170, borderRadius: 10, background: "linear-gradient(160deg, #c9955a, #9a6c3a)", boxShadow: "0 10px 20px rgba(0,0,0,0.4)" }}>
              <div style={{ position: "absolute", left: 18, top: 16, width: 164, height: 10, background: "#00000022" }} />
              {/* 부품 그림: 톱니 */}
              <svg width={60} height={60} viewBox="0 0 24 24" style={{ position: "absolute", right: 16, top: 50 }}>
                <path d="M12 8a4 4 0 1 0 0 8 4 4 0 0 0 0-8zm8 4 2-1-1-3-2 .5-1.5-1.5.5-2-3-1-1 2h-2l-1-2-3 1 .5 2L6 7.5 4 7l-1 3 2 1v2l-2 1 1 3 2-.5 1.5 1.5-.5 2 3 1 1-2h2l1 2 3-1-.5-2 1.5-1.5 2 .5 1-3-2-1z" fill="#5b3c1c" opacity={0.6} />
              </svg>
              <div style={{ position: "absolute", left: 16, top: 44, padding: 6, background: "#fff", borderRadius: 6, boxShadow: near ? `0 0 0 5px ${MINT}, 0 0 30px ${MINT}` : "none" }}>
                <QrIcon s={92} />
              </div>
            </div>
          );
        })}
        {/* 스캐너 + 빛 */}
        <div style={{ position: "absolute", left: scanX - 60, top: 70, width: 120, height: 70, borderRadius: 12, background: "#39424e", border: "2px solid #6c7888" }} />
        <div style={{ position: "absolute", left: scanX - 4, top: 140, width: 8, height: 190, background: `linear-gradient(180deg, ${ORG}, transparent)`, opacity: 0.8 }} />
        <div style={{ position: "absolute", left: scanX - 90, top: 318, width: 180, height: 6, borderRadius: 3, background: ORG, boxShadow: `0 0 20px ${ORG}`, opacity: 0.6 + 0.4 * Math.sin(f / 3) }} />
      </div>
    </Tilt>
  );
};

// ---------------------------------------------------------------- 바코드 vs QR 용량 비교
const Capacity: React.FC<{ on: number; qrOn: number; f: number; t: number; tQ: number }> = ({ on, qrOn, f, t, tQ }) => {
  const bars: React.ReactNode[] = [];
  let x = 0;
  for (let k = 0; k < 60; k++) {
    const w = 2 + Math.floor(rnd(k * 3.1) * 4) * 2.2;
    if (k % 2 === 0) bars.push(<rect key={k} x={x} y={0} width={w} height={200} fill="#0b0e14" />);
    x += w + 1;
  }
  const digits = "8801234567893";
  const n = Math.round(7089 * eo((t - tQ) / 1.3));
  return (
    <div style={{ position: "absolute", inset: 0 }}>
      <Tilt rx={6} ry={10} on={on}>
        <div style={{ position: "absolute", left: SAFE + 10, top: 560, width: 520, padding: "34px 30px 24px", boxSizing: "border-box", borderRadius: 22, background: "#f6f4ee", boxShadow: "0 40px 80px rgba(0,0,0,0.55)",
          transform: `scale(${1 - 0.2 * qrOn}) translate(${-40 * qrOn}px, ${-30 * qrOn}px)`, transformOrigin: "0 0", opacity: 1 - 0.35 * qrOn }}>
          <svg width={460} height={200} viewBox={`0 0 ${x} 200`} preserveAspectRatio="none">{bars}</svg>
          <div style={{ fontFamily: MONO, fontWeight: 700, fontSize: 42, color: "#0b0e14", letterSpacing: 6, textAlign: "center", marginTop: 6 }}>{digits}</div>
          <div style={{ position: "absolute", right: -26, top: -30, padding: "10px 22px", borderRadius: 14, background: ORG, border: "3px solid #fff", fontFamily: SANS, fontWeight: 900, fontSize: 46, color: "#fff", transform: "rotate(4deg)" }}>숫자 13개</div>
        </div>
      </Tilt>
      {qrOn > 0.01 && (
        <Tilt rx={6} ry={-12} on={qrOn}>
          <div style={{ position: "absolute", left: W - SAFE - 520, top: 820, width: 520, padding: 26, boxSizing: "border-box", borderRadius: 26, background: "#fff", boxShadow: `0 50px 100px rgba(0,0,0,0.6), 0 0 80px ${MINT}33` }}>
            <QrIcon s={468} reveal={clamp01((t - tQ + 0.4) / 0.9)} />
          </div>
        </Tilt>
      )}
      {qrOn > 0.01 && t >= tQ - 0.2 && (
        <div style={{ position: "absolute", inset: 0 }}>
          <CounterBox x={540} y={1440} text={`${n.toLocaleString("en-US")}`} on={sp(f, fr(tQ) - 6)} size={120} color={MINT} />
          <div style={{ position: "absolute", left: SAFE, width: W - 2 * SAFE, top: 1630, textAlign: "center", fontFamily: SANS, fontWeight: 700, fontSize: 40, color: T.dim2, opacity: sp(f, fr(tQ) + 30) }}>
            숫자만 넣으면 최대 7,089개
          </div>
        </div>
      )}
    </div>
  );
};

// ---------------------------------------------------------------- 1:1:3:1:1 비율 자 (가운데 줄 위)
const RatioRuler: React.FC<{ pts: number[][]; on: number[]; y: number }> = ({ pts, on, y }) => {
  const nums = ["1", "1", "3", "1", "1"];
  return (
    <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
      {pts.map((p, k) => {
        const o = on[k];
        if (o < 0.01) return null;
        const black = k % 2 === 0;
        return (
          <g key={k} opacity={Math.min(1, o * 1.4)} transform={`translate(${p[0]},${y - (1 - o) * 30})`}>
            <line x1={0} y1={46} x2={0} y2={p[1] - y - 10} stroke={black ? ORG : "#fff"} strokeWidth={4} strokeDasharray="8 8" />
            <circle cx={0} cy={0} r={46 * (0.7 + 0.3 * o)} fill={black ? ORG : "#fff"} stroke="#fff" strokeWidth={4} />
            <text x={0} y={18} textAnchor="middle" fontFamily={SANS} fontWeight={900} fontSize={54} fill={black ? "#fff" : "#0b0e14"}>{nums[k]}</text>
          </g>
        );
      })}
    </svg>
  );
};

// 신문·잡지 더미 + 돋보기 (인쇄물 조사)
const PrintSurvey: React.FC<{ on: number; f: number; y?: number }> = ({ on, f, y = 1300 }) => {
  if (on < 0.01) return null;
  const mx = 300 + Math.sin(f / 14) * 160;
  return (
    <div style={{ position: "absolute", left: 0, top: y, width: W, height: 420, opacity: Math.min(1, on * 1.3), transform: `translateY(${(1 - on) * 40}px)` }}>
      {[0, 1, 2].map((k) => (
        <div key={k} style={{ position: "absolute", left: SAFE + 40 + k * 230, top: 40 + (k % 2) * 30, width: 300, height: 330, borderRadius: 8, background: "#efe9dc",
          transform: `rotate(${[-7, 3, -2][k]}deg)`, boxShadow: "0 20px 40px rgba(0,0,0,0.5)", padding: 22, boxSizing: "border-box" }}>
          <div style={{ height: 26, width: "70%", background: "#2a2a2a", marginBottom: 16 }} />
          {Array.from({ length: 9 }).map((_, j) => <div key={j} style={{ height: 9, width: `${60 + rnd(k * 9 + j) * 40}%`, background: "#00000044", marginBottom: 12 }} />)}
          <div style={{ position: "absolute", right: 22, bottom: 26, width: 90, height: 70, background: "#00000033" }} />
        </div>
      ))}
      <svg width={220} height={220} viewBox="0 0 24 24" style={{ position: "absolute", left: SAFE + mx, top: 60, filter: "drop-shadow(0 14px 20px rgba(0,0,0,0.6))" }}>
        <circle cx={10} cy={10} r={6.5} fill="#ffffff22" stroke="#fff" strokeWidth={1.8} />
        <line x1={15} y1={15} x2={21} y2={21} stroke={ORG} strokeWidth={3} strokeLinecap="round" />
      </svg>
    </div>
  );
};

// ---------------------------------------------------------------- 칸 나눔: 이 코드(버전 2·H) 44칸 = 내용 16 + 복구용 28
const Codewords: React.FC<{ on: number; f: number; split: number }> = ({ on, f, split }) => {
  const cols = 11, size = 70, gap = 10;
  const items = Array.from({ length: 44 });
  const gx = (W - (cols * size + (cols - 1) * gap)) / 2;
  return (
    <div style={{ position: "absolute", inset: 0, opacity: Math.min(1, on * 1.4) }}>
      <div style={{ position: "absolute", left: SAFE, width: W - 2 * SAFE, top: 720, textAlign: "center", fontFamily: SANS, fontWeight: 800, fontSize: 44, color: "#fff" }}>이 QR코드의 정보 칸 44개</div>
      {items.map((_, k) => {
        const r = Math.floor(k / cols), c = k % cols;
        const isData = k < 16;
        const a = sp(f, k * 1.2 + 4 + (1 - on) * 99);
        const col = split > 0.01 ? (isData ? "#f6f4ee" : MINT) : "#8a93a3";
        return (
          <div key={k} style={{ position: "absolute", left: gx + c * (size + gap), top: 830 + r * (size + gap), width: size, height: size, borderRadius: 12,
            background: col, transform: `scale(${a * (isData || split < 0.01 ? 1 : 1 + 0.08 * Math.sin(f / 5 + k))})`,
            boxShadow: !isData && split > 0.01 ? `0 0 ${20 * split}px ${MINT}aa` : "0 8px 16px rgba(0,0,0,0.4)" }} />
        );
      })}
      {split > 0.01 && (
        <div style={{ position: "absolute", left: SAFE, width: W - 2 * SAFE, top: 1200, display: "flex", justifyContent: "space-between", opacity: split, transform: `translateY(${(1 - split) * 20}px)` }}>
          {[["내용", "16", "#f6f4ee"], ["복구용", "28", MINT]].map(([a, b, c], k) => (
            <div key={k} style={{ display: "flex", alignItems: "center", gap: 18, padding: "16px 28px", borderRadius: 16, background: "rgba(14,16,22,0.9)", border: `3px solid ${c}` }}>
              <div style={{ width: 36, height: 36, borderRadius: 8, background: c }} />
              <div style={{ fontFamily: SANS, fontWeight: 800, fontSize: 52, color: "#fff", whiteSpace: "nowrap" }}>{a} <span style={{ color: c, fontFamily: MONO }}>{b}</span></div>
            </div>
          ))}
        </div>
      )}
      {split > 0.01 && <div style={{ position: "absolute", left: SAFE, width: W - 2 * SAFE, top: 1330, textAlign: "center", fontFamily: SANS, fontWeight: 600, fontSize: 34, color: T.dim2, opacity: split }}>※ 25×25 칸, 가장 튼튼한 단계(H) 기준</div>}
    </div>
  );
};

// ---------------------------------------------------------------- 튼튼함 4단계 (L·M·Q·H)
const Levels: React.FC<{ on: number; f: number; t: number; t0: number }> = ({ on, f, t, t0 }) => {
  const lv = [["L", 7], ["M", 15], ["Q", 25], ["H", 30]] as const;
  const maxH = 520, bw = 150, gap = 46;
  const x0 = (W - (4 * bw + 3 * gap)) / 2;
  return (
    <div style={{ position: "absolute", inset: 0, opacity: Math.min(1, on * 1.4) }}>
      <div style={{ position: "absolute", left: SAFE, width: W - 2 * SAFE, top: 560, textAlign: "center", fontFamily: SANS, fontWeight: 800, fontSize: 46, color: "#fff" }}>되살릴 수 있는 손상 (최대)</div>
      {lv.map(([nm, p], k) => {
        const g = eo((t - t0 - k * 0.25) / 0.7);
        const h = (maxH * p / 30) * g;
        const top = k === 3;
        return (
          <div key={k}>
            <div style={{ position: "absolute", left: x0 + k * (bw + gap), top: 1250 - h, width: bw, height: h, borderRadius: "14px 14px 4px 4px",
              background: top ? `linear-gradient(180deg, ${MINT}, #1fae86)` : "linear-gradient(180deg, #8a93a3, #4a5262)", boxShadow: top ? `0 0 40px ${MINT}88` : "none" }} />
            <div style={{ position: "absolute", left: x0 + k * (bw + gap), width: bw, top: 1250 - h - 80, textAlign: "center", fontFamily: MONO, fontWeight: 800, fontSize: 52, color: top ? MINT : "#fff", opacity: g }}>~{p}%</div>
            <div style={{ position: "absolute", left: x0 + k * (bw + gap), width: bw, top: 1272, textAlign: "center", fontFamily: SANS, fontWeight: 900, fontSize: 60, color: top ? MINT : "#c9cfda" }}>{nm}</div>
          </div>
        );
      })}
      <div style={{ position: "absolute", left: SAFE, width: W - 2 * SAFE, top: 1390, textAlign: "center", fontFamily: SANS, fontWeight: 600, fontSize: 34, color: T.dim2, opacity: sp(f, fr(t0) + 30) }}>손상 모양·위치에 따라 못 읽을 수도 있음</div>
    </div>
  );
};

// ---------------------------------------------------------------- 특허 문서 + 'FREE' 도장
const Patent: React.FC<{ on: number; stamp: number; f: number }> = ({ on, stamp, f }) => (
  <Tilt rx={8} ry={12} on={on}>
    <div style={{ position: "absolute", left: SAFE + 40, top: 560, width: W - 2 * SAFE - 80, height: 760, borderRadius: 10, background: "#f4efe3", boxShadow: "0 50px 100px rgba(0,0,0,0.6)", padding: 54, boxSizing: "border-box" }}>
      <div style={{ fontFamily: "serif", fontWeight: 700, fontSize: 64, color: "#1d1d1d", textAlign: "center", letterSpacing: 8 }}>PATENT</div>
      <div style={{ height: 4, background: "#1d1d1d", margin: "18px 0 30px" }} />
      <div style={{ display: "flex", gap: 30 }}>
        <div style={{ flex: 1 }}>
          {Array.from({ length: 12 }).map((_, j) => <div key={j} style={{ height: 11, width: `${70 + rnd(j + 3) * 30}%`, background: "#00000038", marginBottom: 18 }} />)}
        </div>
        <div style={{ padding: 10, border: "3px solid #1d1d1d" }}><QrIcon s={220} bg="#f4efe3" color="#1d1d1d" /></div>
      </div>
      {stamp > 0.01 && (
        <div style={{ position: "absolute", left: "50%", top: 470, transform: `translate(-50%, -50%) rotate(-12deg) scale(${lerp(2.2, 1, eo(stamp))})`, opacity: Math.min(1, stamp * 2),
          padding: "20px 46px", border: `10px solid ${ORG}`, borderRadius: 20, fontFamily: SANS, fontWeight: 900, fontSize: 96, color: ORG, background: "#f4efe3cc", whiteSpace: "nowrap" }}>
          누구나 무료
        </div>
      )}
    </div>
  </Tilt>
);

// 어디서나: 화면 가득 작은 QR 들이 톡톡 나타남 (메뉴판·택배·표·포스터 느낌의 둥근 카드)
const Everywhere: React.FC<{ on: number; f: number; t0: number }> = ({ on, f, t0 }) => {
  const items = Array.from({ length: 22 }).map((_, k) => ({ x: SAFE - 20 + rnd(k * 2.3) * (W - 2 * SAFE - 120), y: 560 + rnd(k * 5.7 + 1) * 1000, s: 90 + rnd(k * 1.9) * 70, d: k * 2.2, r: (rnd(k) - 0.5) * 24 }));
  const labels = ["메뉴판", "택배", "입장권", "포스터", "결제"];
  return (
    <div style={{ position: "absolute", inset: 0, opacity: on }}>
      {items.map((it, k) => {
        const a = sp(f, fr(t0) + it.d);
        if (a < 0.01) return null;
        return (
          <div key={k} style={{ position: "absolute", left: it.x, top: it.y, transform: `rotate(${it.r}deg) scale(${a})`, padding: 8, borderRadius: 12, background: "#fff", boxShadow: "0 16px 30px rgba(0,0,0,0.5)" }}>
            <QrIcon s={it.s} />
            {k < labels.length && <div style={{ fontFamily: SANS, fontWeight: 800, fontSize: 28, color: "#0b0e14", textAlign: "center", marginTop: 4 }}>{labels[k]}</div>}
          </div>
        );
      })}
    </div>
  );
};

export const E20261211qr: React.FC<FilmProps> = (P) => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const tm = P.timing;
  const n = tm.lines.length;
  const s = (i: number) => L(tm, i).start;
  const at = (i: number) => fr(s(i));
  const inLine = (a: number, b: number) => t >= s(a) - 0.05 && (b + 1 >= n ? true : t < s(b + 1) - 0.05);
  const anc = P.anchors || {};
  const wordT = (li: number, needle: string) => { const w = L(tm, li).words.find((x) => x.text.includes(needle)); return w ? w.t0 : s(li); };

  const SC = {
    hook: [0, 1], factory: [2, 3], cap: [4, 5], go: [6, 7], fq: [8, 8], fpos: [9, 9], ratio: [10, 11], split: [12, 12],
    repair: [13, 14], lv: [15, 15], logo: [16, 16], patent: [17, 17], world: [18, 18], end: [19, 19],
  } as const;
  type K = keyof typeof SC;
  const scene = (k: K) => inLine(SC[k][0], SC[k][1]);
  const local = (k: K) => f - at(SC[k][0]);
  const len = (k: K) => fr((SC[k][1] + 1 < n ? s(SC[k][1] + 1) : tm.duration) - s(SC[k][0]));
  const cuts = (Object.keys(SC) as K[]).map((k) => at(SC[k][0])).filter((x) => x > 0);
  const look = (P.style as Look) || "pop";
  const shade = <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(11,14,20,0.85) 0%, transparent 24%, transparent 74%, rgba(11,14,20,0.8) 100%)" }} />;

  return (
    <FilmStyle look={look}>
      <AbsoluteFill style={{ background: T.bg, fontFamily: SANS }}>
        <Backdrop hue={scene("go") ? "#3a2a18" : scene("split") || scene("lv") ? "#14302a" : scene("patent") ? "#3a2218" : "#14283a"} />

        {/* 1. 찢기는 QR → 판독 빛줄 */}
        {scene("hook") && (() => {
          const l = local("hook");
          const k = Math.min(215, l * 1.25);
          const tear = pick(anc.tear?.a_tear, k) || [700, 1100];
          const code = pick(anc.tear?.a_code, k) || [450, 900];
          const ok = k >= 200 - 8;
          return (
            <>
              <Shot id="tear" shots={P.shots} from={0} to={299} local={k} dur={0} style={{ transform: "translateY(40px) scale(1.12)", transformOrigin: "540px 960px" }} />
              {shade}
              {k >= 55 && k < 125 && <MonoTag ax={540 + (tear[0] - 540) * 1.12} ay={1000 + (tear[1] - 960) * 1.12} x={560} y={1500} text="찢겨 나간 부분" on={sp(f, at(0) + fr(55 / 1.25))} />}
              {t >= s(1) - 0.05 && <MonoTag ax={540 + (code[0] - 540) * 1.12} ay={1000 + (code[1] - 960) * 1.12} x={SAFE} y={1480} text="예비 칸" sub="일부러 넣어 둔 여분" on={sp(f, at(1) + 6)} />}
              {ok && <CounterBox x={540} y={1660} text="SCAN ✓" on={sp(f, at(0) + 154)} size={64} color={MINT} />}
            </>
          );
        })()}

        {/* 2. 자동차 공장 + 1994 */}
        {scene("factory") && (() => {
          const three = t >= s(3) - 0.05;
          return (
            <>
              <Factory on={sp(f, at(2))} f={f} y={three ? 560 : 640} />
              {three && <CounterBox x={540} y={1330} text="1994" on={sp(f, at(3) + 4)} size={120} color={GOLD} />}
              {three && <div style={{ position: "absolute", left: SAFE, width: W - 2 * SAFE, top: 1530, textAlign: "center", fontFamily: SANS, fontWeight: 800, fontSize: 50, color: "#fff", opacity: sp(f, fr(wordT(3, "덴소")) - 4) }}>덴소웨이브 · 부품 관리용</div>}
            </>
          );
        })()}

        {/* 3. 바코드 13 vs QR 7,000+ */}
        {scene("cap") && <Capacity on={sp(f, at(4))} qrOn={t >= s(5) - 0.1 ? sp(f, at(5) - 2) : 0} f={f} t={t} tQ={wordT(5, "7천")} />}

        {/* 4. 바둑판 */}
        {scene("go") && (() => {
          const l = local("go");
          const k = Math.min(239, l * (240 / Math.max(1, len("go"))) * 1.08);
          const st = pick(anc.go?.a_stone, k) || [400, 800];
          const seven = t >= s(7) - 0.05;
          return (
            <>
              <Shot id="go" shots={P.shots} from={0} to={239} local={k} dur={0} style={{ transform: "translateY(60px)" }} />
              {shade}
              {!seven && <MonoTag ax={st[0]} ay={st[1] + 60} x={SAFE} y={1500} text="바둑판" sub="개발자가 밝힌 아이디어" on={sp(f, at(6) + fr(1.2))} />}
              {seven && (
                <div style={{ position: "absolute", left: 0, right: 0, top: 1520, display: "flex", justifyContent: "center", gap: 30 }}>
                  {[["●", "검은 칸", "#0b0e14", "#fff"], ["●", "흰 칸", "#f6f4ee", "#0b0e14"]].map(([d, a, bg, fg], j) => (
                    <div key={j} style={{ display: "flex", alignItems: "center", gap: 14, padding: "14px 30px", borderRadius: 50, background: bg, border: `4px solid ${ORG}`, transform: `scale(${sp(f, fr(wordT(7, j ? "흰" : "검은")) - 2)})`,
                      fontFamily: SANS, fontWeight: 900, fontSize: 50, color: fg, whiteSpace: "nowrap" }}>{a}</div>
                  ))}
                </div>
              )}
            </>
          );
        })()}

        {/* 5. 모서리 네모 세 개는? (접사, 선이 내려옴) */}
        {scene("fq") && (() => {
          const l = local("fq");
          const k = Math.min(100, l * 1.0);
          return (
            <>
              <Shot id="finder" shots={P.shots} from={0} to={110} local={k} dur={0} />
              {shade}
              <div style={{ position: "absolute", left: 0, right: 0, top: 1450, textAlign: "center", fontFamily: SANS, fontWeight: 900, fontSize: 220, color: ORG,
                opacity: sp(f, at(8) + fr(0.8)), transform: `rotate(${Math.sin(f / 8) * 6}deg)`, textShadow: "0 0 40px rgba(255,107,74,0.6)" }}>?</div>
            </>
          );
        })()}

        {/* 6. 위치 표시: 비스듬히 봐도 세 네모 */}
        {scene("fpos") && (() => {
          const l = local("fpos");
          const k = 165 + Math.min(74, l * (75 / Math.max(1, len("fpos") - 10)));
          const fs = ["a_f1", "a_f2", "a_f3"].map((nm) => pick(anc.finder?.[nm], k) || [540, 960]);
          const tagOn = sp(f, at(9) + fr(0.4));
          return (
            <>
              <Shot id="finder" shots={P.shots} from={165} to={239} local={k - 165} dur={0} />
              {shade}
              <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
                {fs.map((p, j) => <circle key={j} cx={p[0]} cy={p[1]} r={95 * sp(f, fr(wordT(9, "위치")) + j * 4)} fill="none" stroke={ORG} strokeWidth={8} style={{ filter: `drop-shadow(0 0 12px ${ORG})` }} />)}
              </svg>
              <MonoTag ax={fs[0][0]} ay={fs[0][1]} x={SAFE} y={1440} text="위치 표시 ×3" sub="방향·기울기를 알아냄" on={tagOn} />
            </>
          );
        })()}

        {/* 7. 1:1:3:1:1 비율 + 인쇄물 조사 */}
        {scene("ratio") && (() => {
          const l = local("ratio");
          const k = 110 + Math.min(50, l * 0.2);
          const zoom = 1.0 + 0.04 * ease(l / Math.max(1, len("ratio")));
          const pts = ["a_s0", "a_s1", "a_s2", "a_s3", "a_s4"].map((nm) => {
            const p = pick(anc.finder?.[nm], k) || [540, 900];
            return [540 + (p[0] - 540) * zoom, 960 + (p[1] - 960) * zoom];
          });
          const tR = wordT(10, "1:1");
          const eleven = t >= s(11) - 0.05;
          const ons = pts.map((_, j) => (t >= tR - 0.2 + j * 0.28 ? sp(f, fr(tR - 0.2 + j * 0.28)) : 0));
          return (
            <>
              <Shot id="finder" shots={P.shots} from={100} to={164} local={k - 100} dur={0} style={{ transform: `scale(${zoom})`, transformOrigin: "540px 960px", opacity: eleven ? 0.55 : 1 }} />
              {shade}
              {!eleven && <RatioRuler pts={pts} on={ons} y={Math.min(...pts.map((p) => p[1])) - 230} />}
              {eleven && <CounterBox x={540} y={760} text="1 : 1 : 3 : 1 : 1" on={sp(f, at(11))} size={90} color={ORG} />}
              {eleven && <PrintSurvey on={sp(f, at(11) + 6)} f={f} y={1080} />}
              {eleven && <div style={{ position: "absolute", left: SAFE, width: W - 2 * SAFE, top: 1560, textAlign: "center", fontFamily: SANS, fontWeight: 800, fontSize: 52, color: "#fff", opacity: sp(f, fr(wordT(11, "드문")) - 4) }}>인쇄물에 가장 드문 비율</div>}
            </>
          );
        })()}

        {/* 8. 반전: 44칸 중 28칸이 복구용 */}
        {scene("split") && <Codewords on={sp(f, at(12))} f={f - at(12)} split={t >= wordT(12, "복구용") - 0.15 ? sp(f, fr(wordT(12, "복구용")) - 4) : 0} />}

        {/* 9. 칸이 날아가고 → 계산으로 되살아남 */}
        {scene("repair") && (() => {
          const l = local("repair");
          const k = Math.min(189, l * (190 / Math.max(1, len("repair"))));
          const h = pick(anc.repair?.a_hole, k) || [640, 900];
          const back = t >= s(14) - 0.05;
          return (
            <>
              <Shot id="repair" shots={P.shots} from={0} to={269} local={k} dur={0} style={{ transform: "translateY(40px)" }} />
              {shade}
              {!back && k > 50 && <MonoTag ax={h[0]} ay={h[1] + 40} x={SAFE} y={1450} text="손상" sub="찢김·얼룩" on={sp(f, at(13) + fr(1.0))} />}
              {back && <MonoTag ax={h[0]} ay={h[1] + 40} x={SAFE} y={1450} text="계산으로 복원" sub="남은 칸 → 사라진 칸" on={sp(f, at(14) + 8)} />}
            </>
          );
        })()}

        {/* 10. 단계별 최대 복원 */}
        {scene("lv") && <Levels on={sp(f, at(15))} f={f} t={t} t0={s(15) + 0.2} />}

        {/* 11. 가운데 그림을 얹어도 */}
        {scene("logo") && (() => {
          const l = local("logo");
          const k = 190 + Math.min(79, l * (80 / Math.max(1, len("logo") - 6)));
          const lg = pick(anc.repair?.a_logo, k) || [540, 900];
          return (
            <>
              <Shot id="repair" shots={P.shots} from={185} to={269} local={k - 185} dur={0} style={{ transform: "translateY(40px)" }} />
              {shade}
              <MonoTag ax={lg[0]} ay={lg[1] + 40} x={560} y={1480} text="그림이 가려도 OK" sub="복구용 칸이 메움" on={sp(f, fr(wordT(16, "그림")) + 14)} />
            </>
          );
        })()}

        {/* 12. 특허 → 누구나 무료 */}
        {scene("patent") && <Patent on={sp(f, at(17))} stamp={t >= wordT(17, "누구나") - 0.1 ? clamp01((t - wordT(17, "누구나") + 0.1) / 0.35) : 0} f={f} />}

        {/* 13. 전 세계 어디서나 */}
        {scene("world") && <Everywhere on={1} f={f} t0={s(18)} />}

        {/* 14. 끝: 질문 */}
        {scene("end") && (() => {
          const l = local("end");
          const k = 200 + Math.min(99, l * (100 / Math.max(1, len("end") - 15)));
          return (
            <>
              <Shot id="tear" shots={P.shots} from={200} to={299} local={k - 200} dur={0} style={{ transform: "translateY(40px) scale(1.12)", transformOrigin: "540px 960px" }} />
              {shade}
              <div style={{ position: "absolute", left: 0, right: 0, top: 1420, textAlign: "center", fontFamily: SANS, fontWeight: 900, fontSize: 230, color: ORG,
                opacity: sp(f, at(19) + fr(1.0)) * (0.75 + 0.25 * Math.sin(f / 6)), textShadow: "0 0 50px rgba(255,107,74,0.6)" }}>?</div>
            </>
          );
        })()}

        {cuts.map((c) => <LightSweep key={c} at={c - 4} dur={12} />)}
        <Captions tm={tm} />
        <Grain o={0.05} />
        {P.audio ? <Audio src={staticFile(P.audio)} /> : null}
      </AbsoluteFill>
    </FilmStyle>
  );
};

// ---------------------------------------------------------------- 썸네일: 찢긴 QR + 큰 글씨
export const ThumbQr: React.FC<FilmProps> = (P) => {
  const n = P.shots.tear?.n || 0;
  const k = Math.min(Math.max(0, n - 1), 95);
  const tear = pick(P.anchors?.tear?.a_tear, k) || [760, 1150];
  const stroke = (c: string, w: number) => ({ WebkitTextStroke: `${w}px ${c}`, paintOrder: "stroke fill" as any });
  const tx = 540 + (tear[0] - 540) * 1.12, ty = 1000 + (tear[1] - 960) * 1.12;
  return (
    <AbsoluteFill style={{ background: T.bg, fontFamily: SANS }}>
      <Shot id="tear" shots={P.shots} from={k} to={k} local={0} dur={0} style={{ transform: "translateY(40px) scale(1.12)", transformOrigin: "540px 960px" }} />
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(11,14,20,0.75) 0%, transparent 35%, transparent 70%, rgba(11,14,20,0.6) 100%)" }} />
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        <circle cx={tx} cy={ty} r={170} fill="none" stroke="#ff3b3b" strokeWidth={12} style={{ filter: "drop-shadow(0 0 18px #ff3b3b)" }} />
      </svg>
      <div style={{ position: "absolute", left: SAFE - 20, width: W - 2 * SAFE + 40, top: 150, textAlign: "center", lineHeight: 1.08 }}>
        <div style={{ fontSize: 110, fontWeight: 900, color: "#fff", letterSpacing: -3, ...stroke("#000", 14), textShadow: "0 10px 30px rgba(0,0,0,0.7)" }}>찢어져도</div>
        <div style={{ fontSize: 150, fontWeight: 900, color: MINT, letterSpacing: -4, ...stroke("#000", 16), textShadow: "0 10px 30px rgba(0,0,0,0.7)" }}>읽힌다고?!</div>
      </div>
      <div style={{ position: "absolute", left: 0, right: 0, top: 1580, display: "flex", justifyContent: "center" }}>
        <div style={{ padding: "18px 40px", borderRadius: 18, background: "#ff3b3b", fontSize: 58, fontWeight: 900, color: "#fff", transform: "rotate(-2deg)", boxShadow: "0 18px 40px rgba(0,0,0,0.55)" }}>QR코드에 숨은 칸</div>
      </div>
    </AbsoluteFill>
  );
};
