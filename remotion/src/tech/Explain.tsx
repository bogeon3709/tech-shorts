// 원리 해부용 장면들: 키보드·단면·픽셀·폰 화면·음파·전선 격자·터미널
// 모두 실제 제품·로고가 아닌 일반적인 모양으로 그린다.
import React from "react";
import { interpolate, spring } from "remotion";

const W = 1080;
const SAFE = 110;
const SANS = "'Noto Sans CJK KR', 'Noto Sans KR', 'NanumGothic', sans-serif";
const MONO = "'Noto Sans Mono CJK KR', 'DejaVu Sans Mono', monospace";
export const XC = { white: "#f5f5f7", dim: "#7a7a85", line: "#2a2a31", key: "#2b2b31", keyTop: "#3a3a42", gold: "#f5b83d",
  teal: "#2dd4bf", orange: "#fb923c", blue: "#3b82f6", red: "#ff5a5a", green: "#4ade80", purple: "#c084fc", yellow: "#facc15" };

export type Ctx = { f: number; fps: number; marks: number[] };
const mk = (c: Ctx, i: number) => Math.round((c.marks[Math.min(i, c.marks.length - 1)] ?? 0) * c.fps);
const sp = (c: Ctx, at: number, d = 14, st = 170) => spring({ frame: c.f - at, fps: c.fps, config: { damping: d, stiffness: st } });
const ramp = (c: Ctx, a: number, b: number) => interpolate(c.f, [a, b], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
// 줄 수에 맞춰 i 번째 요소가 나올 때 (줄이 적으면 자동으로 간격을 둠)
const step = (c: Ctx, i: number, n: number) => {
  const L = Math.max(1, c.marks.length - 1);
  return n <= L ? mk(c, i) : mk(c, 0) + Math.round((i * ((c.marks[L] ?? 2) * c.fps * 0.7)) / n);
};

const Tag: React.FC<{ x: number; y: number; text: string; color?: string; align?: "left" | "right"; line?: number }> =
  ({ x, y, text, color = XC.dim, align = "left", line = 0 }) => (
    <div style={{ position: "absolute", top: y, ...(align === "left" ? { left: x } : { right: W - x }), display: "flex", alignItems: "center",
      flexDirection: align === "left" ? "row" : "row-reverse", gap: 10 }}>
      {line > 0 && <div style={{ width: line, height: 2, background: color, opacity: 0.8 }} />}
      <div style={{ fontFamily: MONO, fontSize: 28, letterSpacing: 4, color, whiteSpace: "nowrap" }}>{text}</div>
    </div>
  );

// ---------------- 키보드: 입력창 + 추천어 + 키, 확률(%)·보이지 않는 터치 영역 ----------------
const ROWS: Record<string, string[]> = {
  qwerty: ["qwertyuiop", "asdfghjkl", "zxcvbnm"],
  ko: ["ㅂㅈㄷㄱㅅㅛㅕㅑㅐㅔ", "ㅁㄴㅇㄹㅎㅗㅓㅏㅣ", "ㅋㅌㅊㅍㅠㅜㅡ"],
};
export const Keyboard: React.FC<{ c: Ctx; v: any }> = ({ c, v }) => {
  const rows = ROWS[v.layout === "ko" ? "ko" : "qwerty"];
  const probs: Record<string, number> = v.probs || {};
  const typed = String(v.typed || "");
  const nType = Math.floor(typed.length * ramp(c, mk(c, 0), mk(c, 0) + Math.max(8, typed.length * 4)));
  const showP = sp(c, step(c, 1, 3));
  const showZ = v.zones ? sp(c, step(c, 2, 3)) : 0;
  const kw = 76, kh = 104, gap = 10, top = 820;
  const press = v.press ? String(v.press) : "";
  const pressAt = step(c, v.zones ? 2 : 1, 3) + 10;
  let px = -1, py = -1;
  rows.forEach((r, ri) => { const i = r.indexOf(press); if (i >= 0) { const rw = r.length * (kw + gap) - gap; px = (W - rw) / 2 + i * (kw + gap) + kw / 2; py = top + ri * (kh + 18) + kh / 2; } });
  const fp = press && px > 0 ? sp(c, pressAt, 16, 120) : 0;
  return (
    <>
      {/* 입력창 */}
      <div style={{ position: "absolute", left: SAFE, top: 560, width: W - 2 * SAFE, height: 92, borderRadius: 46, background: "#1c1c22",
        border: "2px solid #33333b", display: "flex", alignItems: "center", padding: "0 34px", fontFamily: SANS, fontSize: 44, color: XC.white }}>
        {typed.slice(0, nType)}<span style={{ width: 4, height: 48, background: XC.blue, marginLeft: 4, opacity: c.f % 30 < 15 ? 1 : 0 }} />
      </div>
      {/* 추천어 */}
      <div style={{ position: "absolute", left: SAFE, top: 680, width: W - 2 * SAFE, display: "flex", justifyContent: "space-between" }}>
        {(v.suggestions || []).slice(0, 3).map((s: string, i: number) => (
          <div key={i} style={{ width: (W - 2 * SAFE - 40) / 3, textAlign: "center", padding: "14px 0", borderRadius: 16, fontFamily: SANS, fontWeight: 700,
            fontSize: 38, color: i === 1 ? XC.white : "#9a9aa6", background: i === 1 ? "#2a2a33" : "transparent", opacity: nType >= typed.length ? 1 : 0.3 }}>{s}</div>
        ))}
      </div>
      {/* 키 */}
      {rows.map((r, ri) => {
        const rw = r.length * (kw + gap) - gap;
        return [...r].map((k, i) => {
          const x = (W - rw) / 2 + i * (kw + gap), y = top + ri * (kh + 18);
          const p = probs[k];
          const big = p !== undefined && p >= 50;
          const grow = big ? showZ * 16 : p !== undefined && p < 5 ? -showZ * 14 : 0;
          return (
            <React.Fragment key={k + ri}>
              {showZ > 0.02 && p !== undefined && <div style={{ position: "absolute", left: x - grow, top: y - grow, width: kw + 2 * grow, height: kh + 2 * grow,
                borderRadius: 14, border: `3px dashed ${big ? XC.gold : "#6b6b75"}`, background: big ? `${XC.gold}22` : "transparent", opacity: showZ }} />}
              <div style={{ position: "absolute", left: x, top: y, width: kw, height: kh, borderRadius: 14, background: press === k && fp > 0.5 ? "#55555f" : XC.key,
                boxShadow: "0 4px 0 #15151a", display: "flex", alignItems: "center", justifyContent: "center", fontFamily: SANS, fontWeight: 500, fontSize: 42, color: XC.white }}>{k}</div>
              {p !== undefined && showP > 0.05 && <div style={{ position: "absolute", left: x - 6, top: y - 34, width: kw + 12, textAlign: "center", fontFamily: MONO,
                fontWeight: 700, fontSize: 26, color: big ? XC.gold : XC.dim, opacity: showP, transform: `scale(${0.6 + 0.4 * showP})` }}>{p}%</div>}
            </React.Fragment>
          );
        });
      })}
      {/* 손가락 끝 (반투명 원) */}
      {fp > 0.02 && <>
        <div style={{ position: "absolute", left: px - 60 + (1 - fp) * 120, top: py - 60 + (1 - fp) * 200, width: 120, height: 120, borderRadius: 60,
          background: "radial-gradient(circle at 40% 35%, #f3c9b5, #c98f7a 70%)", opacity: 0.85 * fp, boxShadow: "0 20px 40px rgba(0,0,0,.5)" }} />
        <div style={{ position: "absolute", left: px - 60 * fp * 1.6, top: py - 60 * fp * 1.6, width: 120 * fp * 1.6, height: 120 * fp * 1.6, borderRadius: "50%",
          border: `3px solid ${XC.gold}`, opacity: Math.max(0, 1 - fp) * 0.9 }} />
      </>}
      {v.zones && showZ > 0.3 && <Tag x={SAFE} y={1240} text="실제로는 안 보이는 터치 영역" color={XC.gold} />}
    </>
  );
};

// ---------------- 단면: 층층이 쌓인 판 (터치스크린·화면·배터리 등), 손가락 전기 ----------------
export const Layers: React.FC<{ c: Ctx; v: any }> = ({ c, v }) => {
  const layers: any[] = (v.layers || []).slice(0, 5);
  const open = sp(c, mk(c, 0) + 4, 18, 80); // 층 사이가 벌어짐
  const touch = v.touch ? sp(c, step(c, 1, 3), 16, 120) : 0;
  const arcs = v.touch ? ramp(c, step(c, 1, 3) + 12, step(c, 1, 3) + 30) : 0;
  const n = layers.length, slabW = 640, slabH = 300, baseY = 1010;
  const colOf = (l: any, i: number) => (XC as any)[l.color] || ["#9fd8e8", XC.gold, "#6b6b75", XC.blue, XC.purple][i];
  return (
    <>
      <div style={{ position: "absolute", left: W / 2 - slabW / 2 - 60, top: baseY - 330, width: slabW, height: slabH, perspective: 1400 }}>
        {layers.map((l, i) => {
          const y = (i - (n - 1) / 2) * (40 + 90 * open);
          const col = colOf(l, i);
          return (
            <div key={i} style={{ position: "absolute", inset: 0, transform: `translateY(${y}px) rotateX(62deg) rotateZ(-32deg)`, transformStyle: "preserve-3d" }}>
              <div style={{ position: "absolute", inset: 0, borderRadius: 18, border: `3px solid ${col}`,
                background: l.kind === "grid" ? `repeating-linear-gradient(0deg, ${col}88 0 3px, transparent 3px 34px), repeating-linear-gradient(90deg, ${col}88 0 3px, transparent 3px 34px), #121216cc`
                  : l.kind === "rgb" ? "repeating-linear-gradient(90deg, #ff4d4d55 0 10px, #4dff8855 10px 20px, #4d7dff55 20px 30px), #0e0e12"
                  : `linear-gradient(135deg, ${col}33, ${col}10)`,
                boxShadow: `0 0 ${30 * (i === 1 ? arcs : 0)}px ${col}` }} />
            </div>
          );
        })}
      </div>
      {/* 이름표 (오른쪽) */}
      {layers.map((l, i) => {
        const y = baseY - 330 + slabH / 2 + (i - (n - 1) / 2) * (40 + 90 * open) - 18;
        return <div key={i} style={{ opacity: open }}><Tag x={W - SAFE} y={y} text={l.label} color={colOf(l, i)} align="right" line={70} /></div>;
      })}
      {/* 손가락 + 전기 곡선 */}
      {touch > 0.02 && (() => {
        const ty = baseY - 330 + slabH / 2 - ((n - 1) / 2) * (40 + 90 * open) - 40;
        return (
          <>
            <div style={{ position: "absolute", left: W / 2 - 150, top: ty - 260 + (1 - touch) * -200, width: 150, height: 260, borderRadius: "75px 75px 60px 60px",
              background: "linear-gradient(180deg, #e9b8a4, #c98f7a)", boxShadow: "0 30px 60px rgba(0,0,0,.6)", opacity: touch }} />
            <svg width={W} height={600} style={{ position: "absolute", left: 0, top: ty - 60, opacity: arcs, overflow: "visible", pointerEvents: "none" }}>
              {Array.from({ length: 7 }).map((_, k) => {
                const x0 = W / 2 - 75, dx = (k - 3) * 46;
                return <path key={k} d={`M ${x0} 30 Q ${x0 + dx * 0.5} ${-60 - Math.abs(dx) * 0.3} ${x0 + dx * 1.6} ${120 + Math.abs(dx) * 0.6}`}
                  stroke={XC.gold} strokeWidth={4} fill="none" strokeDasharray="8 10" strokeDashoffset={-c.f * 3} opacity={0.9} />;
              })}
            </svg>
          </>
        );
      })()}
      {v.touch && arcs > 0.5 && <Tag x={SAFE} y={1240} text={v.touchLabel || "몸의 전기가 닿는 자리"} color={XC.gold} />}
    </>
  );
};

// ---------------- 픽셀 확대: 멀리서 → 가까이, 빨강·초록·파랑 점 ----------------
export const Pixels: React.FC<{ c: Ctx; v: any }> = ({ c, v }) => {
  const z = interpolate(c.f, [mk(c, 0), mk(c, 0) + 50], [0.25, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: (t) => 1 - Math.pow(1 - t, 3) });
  const lit = sp(c, step(c, 1, 2));
  const cols = 9, rows = 7, cw = (W - 2 * SAFE) / cols, top = 500;
  const mode = v.mode || "rgb";
  return (
    <>
      <div style={{ position: "absolute", left: SAFE, top, width: W - 2 * SAFE, height: rows * cw, overflow: "hidden", borderRadius: 24, background: "#050507",
        border: "2px solid #1f1f25" }}>
        <div style={{ position: "absolute", inset: 0, transform: `scale(${z})`, transformOrigin: "50% 50%" }}>
          {Array.from({ length: rows }).map((_, r) => Array.from({ length: cols }).map((__, k) => {
            const center = r === Math.floor(rows / 2) && k === Math.floor(cols / 2);
            const on = center ? lit : 0.15 + 0.1 * Math.sin((c.f + r * 7 + k * 13) / 9);
            if (mode === "led") return (
              <div key={`${r}${k}`} style={{ position: "absolute", left: k * cw + cw * 0.2, top: r * cw + cw * 0.2, width: cw * 0.6, height: cw * 0.6, borderRadius: "50%",
                background: `rgba(255,248,230,${0.25 + 0.75 * on})`, boxShadow: `0 0 ${30 * on}px rgba(255,240,200,${on})` }} />);
            return (
              <div key={`${r}${k}`} style={{ position: "absolute", left: k * cw + 6, top: r * cw + 6, width: cw - 12, height: cw - 12, display: "flex", gap: 5 }}>
                {["255,70,70", "70,255,120", "70,120,255"].map((rgb, j) => (
                  <div key={j} style={{ flex: 1, borderRadius: 6, background: `rgba(${rgb},${center ? (j === (v.litColor ?? 1) ? 0.25 + 0.75 * lit : 0.2) : on})`,
                    boxShadow: center && j === (v.litColor ?? 1) ? `0 0 ${36 * lit}px rgba(${rgb},${lit})` : "none" }} />
                ))}
              </div>
            );
          }))}
        </div>
      </div>
      {v.label && <Tag x={SAFE} y={top + rows * cw + 24} text={v.label} color={XC.white} />}
      <Tag x={W - SAFE} y={top + rows * cw + 24} text={`×${Math.round(40 * z)} 확대`} color={XC.dim} align="right" />
    </>
  );
};

// ---------------- 폰 화면: 잠금화면·대화·결제(근거리 무선)·통화 ----------------
export const PhoneUI: React.FC<{ c: Ctx; v: any }> = ({ c, v }) => {
  const a = sp(c, mk(c, 0));
  const b = sp(c, step(c, 1, 3));
  const pw = 400, ph = 770, x = W / 2 - pw / 2, y = 460;
  const mode = v.mode || "lock";
  return (
    <>
      <div style={{ position: "absolute", left: x, top: y + (1 - a) * 80, width: pw, height: ph, borderRadius: 70, background: "#0a0a0d",
        border: "10px solid #2c2c33", boxShadow: "0 40px 80px rgba(0,0,0,.7)", overflow: "hidden", opacity: a }}>
        <div style={{ position: "absolute", left: pw / 2 - 70, top: 22, width: 140, height: 38, borderRadius: 19, background: "#000" }} />
        {mode === "lock" && <>
          <div style={{ position: "absolute", top: 110, width: "100%", textAlign: "center", fontFamily: SANS, fontSize: 28, color: "#cfcfd6" }}>{v.date || "12월 9일 화요일"}</div>
          <div style={{ position: "absolute", top: 145, width: "100%", textAlign: "center", fontFamily: SANS, fontWeight: 300, fontSize: 120, color: XC.white }}>{v.time || "7:42"}</div>
          {v.title && <div style={{ position: "absolute", left: 26, right: 26, top: 420, padding: "22px 24px", borderRadius: 30, background: "#ffffff18",
            fontFamily: SANS, fontWeight: 700, fontSize: 32, color: XC.white, opacity: b, transform: `translateY(${(1 - b) * 30}px)` }}>{v.title}</div>}
        </>}
        {mode === "chat" && (v.messages || []).slice(0, 5).map((msg: string, i: number) => {
          const me = i % 2 === 1;
          const p = sp(c, mk(c, 0) + 8 + i * 10);
          return <div key={i} style={{ position: "absolute", top: 110 + i * 112, [me ? "right" : "left"]: 24, maxWidth: pw - 110, padding: "16px 22px",
            borderRadius: 30, background: me ? XC.blue : "#2a2a31", fontFamily: SANS, fontSize: 30, color: XC.white, opacity: p,
            transform: `scale(${0.8 + 0.2 * p})` } as any}>{msg}</div>;
        })}
        {mode === "pay" && <>
          <div style={{ position: "absolute", left: 34, right: 34, top: 170, height: 210, borderRadius: 24, background: "linear-gradient(135deg,#2dd4bf,#3b82f6)" }} />
          <div style={{ position: "absolute", top: 430, left: 20, right: 20, textAlign: "center", fontFamily: SANS, fontWeight: 700, fontSize: 32, color: XC.white }}>{v.title || "기기 뒷면을 가까이"}</div>
        </>}
        {mode === "call" && <>
          <div style={{ position: "absolute", top: 150, left: 20, right: 20, textAlign: "center", fontFamily: SANS, fontWeight: 700, fontSize: 44, color: XC.white }}>{v.title || "전화 수신"}</div>
          <div style={{ position: "absolute", left: pw / 2 - 60, bottom: 120, width: 120, height: 120, borderRadius: 60, background: XC.green,
            transform: `scale(${1 + 0.08 * Math.sin(c.f / 5)})` }} />
        </>}
      </div>
      {/* 무선 신호 (결제·근거리) */}
      {v.waves && Array.from({ length: 4 }).map((_, i) => {
        const t = ((c.f + i * 12) % 48) / 48;
        return <div key={i} style={{ position: "absolute", left: W / 2 - 120 - t * 260, top: y + ph / 2 - 120 - t * 260, width: 240 + t * 520, height: 240 + t * 520,
          borderRadius: "50%", border: `4px solid ${XC.teal}`, opacity: (1 - t) * b }} />;
      })}
    </>
  );
};

// ---------------- 음파: 소음 + 반대 파형 = 조용 (노이즈캔슬링), 또는 신호 ----------------
export const Waves: React.FC<{ c: Ctx; v: any }> = ({ c, v }) => {
  const a = sp(c, mk(c, 0)), b = sp(c, step(c, 1, 3)), d = sp(c, step(c, 2, 3));
  const wv = (y: number, amp: number, sign: number, col: string, op: number, label: string) => {
    const pts = Array.from({ length: 120 }).map((_, i) => {
      const x = SAFE + (i / 119) * (W - 2 * SAFE);
      return `${x},${y + sign * amp * Math.sin(i / 6 + c.f / 5) * (0.7 + 0.3 * Math.sin(i / 17))}`;
    }).join(" ");
    return (
      <g opacity={op}>
        <polyline points={pts} fill="none" stroke={col} strokeWidth={6} strokeLinejoin="round" />
        <text x={SAFE} y={y - amp - 24} fill={col} fontFamily={MONO} fontSize={28} letterSpacing={4}>{label}</text>
      </g>
    );
  };
  const labels = v.labels || ["소음", "반대 파형", "합치면"];
  return (
    <svg width={W} height={1920} style={{ position: "absolute", left: 0, top: 0, pointerEvents: "none" }}>
      {wv(640, 70, 1, XC.orange, a, labels[0])}
      {v.mode !== "signal" && wv(880, 70, -1, XC.teal, b, labels[1])}
      {v.mode !== "signal" && (
        <g opacity={d}>
          <line x1={SAFE} y1={1120} x2={W - SAFE} y2={1120} stroke={XC.white} strokeWidth={6} />
          <text x={SAFE} y={1072} fill={XC.white} fontFamily={MONO} fontSize={28} letterSpacing={4}>{labels[2]}</text>
          <text x={W - SAFE} y={1072} textAnchor="end" fill={XC.green} fontFamily={SANS} fontWeight={800} fontSize={34}>{v.result || "조용"}</text>
        </g>
      )}
    </svg>
  );
};

// ---------------- 전선 격자: 가로·세로 줄, 교차점 값 (터치 위치 찾기) ----------------
export const WireGrid: React.FC<{ c: Ctx; v: any }> = ({ c, v }) => {
  const cols = 6, rows = 5, gw = W - 2 * SAFE, cw = gw / cols, ch = 118, top = 540, gh = rows * ch;
  const a = ramp(c, mk(c, 0), mk(c, 0) + 18);
  const t = sp(c, step(c, 1, 3));
  const [tr, tc] = v.touch || [2, 3];
  return (
    <>
      <div style={{ position: "absolute", left: SAFE, top, width: gw, height: gh }}>
        {Array.from({ length: rows + 1 }).map((_, i) => (
          <div key={"r" + i} style={{ position: "absolute", left: 0, top: i * ch - 2, width: `${a * 100}%`, height: 4, background: XC.gold, boxShadow: `0 0 12px ${XC.gold}` }} />
        ))}
        {Array.from({ length: cols + 1 }).map((_, i) => (
          <div key={"c" + i} style={{ position: "absolute", top: 0, left: Math.min(gw - 4, i * cw - 2), height: `${a * 100}%`, width: 4, background: "#9fd8e8", boxShadow: "0 0 12px #9fd8e8" }} />
        ))}
        {Array.from({ length: rows }).map((_, r) => Array.from({ length: cols }).map((__, k) => {
          const dist = Math.hypot(r - tr, k - tc);
          const val = Math.round(100 - t * Math.max(0, 45 - dist * 16));
          const hot = val < 90;
          return <div key={`${r}${k}`} style={{ position: "absolute", left: k * cw + cw / 2 - 40, top: r * ch + ch / 2 - 20, width: 80, textAlign: "center",
            fontFamily: MONO, fontWeight: 700, fontSize: 28, color: hot ? XC.red : "#5a5a66", opacity: a,
            textShadow: hot ? `0 0 14px ${XC.red}` : "none" }}>{val}</div>;
        }))}
      </div>
      <Tag x={SAFE} y={top - 50} text={v.rowLabel || "가로 줄"} color={XC.gold} />
      <Tag x={W - SAFE} y={top - 50} text={v.colLabel || "세로 줄"} color="#9fd8e8" align="right" />
      {t > 0.5 && <Tag x={SAFE} y={top + gh + 24} text={v.label || "값이 떨어진 곳 = 손가락 위치"} color={XC.red} />}
    </>
  );
};

// ---------------- 터미널: 데이터가 한 줄씩 찍힘 ----------------
export const Terminal: React.FC<{ c: Ctx; v: any }> = ({ c, v }) => {
  const rows: string[][] = (v.rows || []).slice(0, 8);
  const a = sp(c, mk(c, 0));
  return (
    <div style={{ position: "absolute", left: SAFE, top: 540, width: W - 2 * SAFE, borderRadius: 22, background: "#0b0b0f", border: "2px solid #2a2a31",
      overflow: "hidden", opacity: a, transform: `translateY(${(1 - a) * 40}px)` }}>
      <div style={{ height: 54, background: "#16161b", display: "flex", alignItems: "center", gap: 12, paddingLeft: 22 }}>
        {[XC.red, XC.yellow, XC.green].map((col) => <div key={col} style={{ width: 16, height: 16, borderRadius: 8, background: col }} />)}
        <div style={{ fontFamily: MONO, fontSize: 24, color: XC.dim, marginLeft: 16 }}>{v.title || "data"}</div>
      </div>
      <div style={{ padding: "22px 30px", fontFamily: MONO, fontSize: 32, lineHeight: 1.7 }}>
        {v.command && <div style={{ color: XC.green }}>$ {String(v.command).slice(0, Math.floor(String(v.command).length * ramp(c, mk(c, 0), mk(c, 0) + 20)))}</div>}
        {rows.map((r, i) => {
          const p = c.f >= mk(c, 0) + 22 + i * 6 ? 1 : 0;
          const hi = v.highlight === i;
          return <div key={i} style={{ display: "flex", justifyContent: "space-between", opacity: p, color: hi ? XC.gold : "#c9c9d1",
            background: hi ? `${XC.gold}18` : "transparent" }}><span>{r[0]}</span><span>{r[1]}</span></div>;
        })}
      </div>
    </div>
  );
};

export const EXPLAIN: Record<string, React.FC<{ c: Ctx; v: any }>> = {
  keyboard: Keyboard, layers: Layers, pixels: Pixels, phone: PhoneUI, waves: Waves, wiregrid: WireGrid, terminal: Terminal,
};
