// 블렌더로 미리 그린 3D 장면(이미지 묶음) + 빛 번짐 + 라벨.
// frames 가 없으면(시험·글자 검사 단계) 어두운 바탕만 깐다.
import React from "react";
import { Img, OffthreadVideo, interpolate, spring, staticFile } from "remotion";

const W = 1080;
const SAFE = 110;
const SANS = "'Noto Sans CJK KR', 'Noto Sans KR', 'NanumGothic', sans-serif";
const COLS: Record<string, string> = { teal: "#2dd4bf", orange: "#fb923c", blue: "#60a5fa", red: "#ff5a5a", green: "#4ade80",
  purple: "#c084fc", yellow: "#facc15", gold: "#f5b83d", white: "#f5f5f7", pink: "#f472b6" };
const PALETTE = ["#2dd4bf", "#f5b83d", "#c084fc", "#fb923c", "#60a5fa", "#4ade80"];

const _cv = typeof document !== "undefined" ? document.createElement("canvas").getContext("2d") : null;
const textW = (t: string, px: number, weight = 800) => {
  if (!_cv) return t.length * px;
  _cv.font = `${weight} ${px}px ${SANS}`;
  return _cv.measureText(t).width * 1.12;  // 실제 글꼴이 조금 더 넓게 그려지는 경우 대비
};

type S = { type: string; marks: number[]; v?: any; frames?: string; nframes?: number; anchors?: number[][][] };

const pad = (n: number) => String(n).padStart(4, "0");

// 라벨: 3D 위치(점) → 짧은 선 → 이름표. 이름표는 안전 여백 안으로 밀어 넣는다.
const Label: React.FC<{ ax: number; ay: number; text: string; color: string; on: number; side?: number; big?: boolean }> = ({ ax, ay, text, color, on, side = 1, big }) => {
  if (on <= 0.01) return null;
  const px = big ? 40 : 34;
  const tw = Math.min(textW(text, px) + 44, W - 2 * SAFE);
  const fs = textW(text, px) + 44 > W - 2 * SAFE ? px * (W - 2 * SAFE - 44) / textW(text, px) : px;
  const h = fs * 1.55 + 4;
  let bx = side > 0 ? ax + 70 : ax - 70 - tw;
  bx = Math.max(SAFE, Math.min(W - SAFE - tw, bx));
  const by = Math.max(330, Math.min(1250 - h, ay - h - 40));
  const lx = Math.max(bx + 12, Math.min(bx + tw - 12, ax));
  return (
    <div style={{ position: "absolute", left: 0, top: 0, width: W, height: 1920, opacity: on, pointerEvents: "none" }}>
      <svg width={W} height={1920} style={{ position: "absolute", left: 0, top: 0, pointerEvents: "none" }}>
        <circle cx={ax} cy={ay} r={9 * on} fill={color} />
        <circle cx={ax} cy={ay} r={20 * on} fill="none" stroke={color} strokeWidth={3} opacity={0.6} />
        <line x1={ax} y1={ay} x2={lx} y2={by + h} stroke={color} strokeWidth={3} />
      </svg>
      <div style={{ position: "absolute", left: bx, top: by, width: tw, height: h, borderRadius: h / 2, background: "rgba(8,10,16,0.82)",
        border: `3px solid ${color}`, boxShadow: `0 0 24px ${color}66`, display: "flex", alignItems: "center", justifyContent: "center",
        fontFamily: SANS, fontWeight: 800, fontSize: fs, color: "#fff", whiteSpace: "nowrap", transform: `scale(${0.85 + 0.15 * on})` }}>{text}</div>
    </div>
  );
};

export const X3D: React.FC<{ s: S; f: number; fps: number }> = ({ s, f, fps }) => {
  const v = s.v || {};
  const mk = (i: number) => Math.round((s.marks[Math.min(i, s.marks.length - 1)] ?? 0) * fps);
  const sp = (at: number) => spring({ frame: f - at, fps, config: { damping: 16, stiffness: 150 } });
  const n = s.nframes || 1;
  const fr = Math.max(0, Math.min(n - 1, f));
  const src = s.frames ? staticFile(`${s.frames}/${pad(fr)}.jpg`) : null;
  const fadeIn = interpolate(f, [0, 6], [0, 1], { extrapolateRight: "clamp" });
  const A = (i: number): [number, number, number] => {
    const tr = s.anchors?.[i];
    if (!tr || !tr.length) return [W / 2, 800, 1];
    const p = tr[Math.max(0, Math.min(tr.length - 1, Math.floor(fr / 2)))];
    return [p[0], p[1], p[2]];
  };
  const col = (c: string | undefined, i: number) => (c && COLS[c]) || PALETTE[i % PALETTE.length];

  const labels: React.ReactNode[] = [];
  if (s.type === "x_explode") {
    const layers: any[] = (v.layers || []).slice(0, 6);
    const open = mk(Math.min(1, s.marks.length - 2));
    layers.forEach((L, i) => {
      const [ax, ay] = A(i);
      labels.push(<Label key={i} ax={ax} ay={ay} text={L.label} color={col(L.color, i)} on={sp(open + 12 + i * 7)} side={1} />);
    });
  } else if (s.type === "x_board") {
    const ls: string[] = (v.labels || []).slice(0, 3);
    const L = Math.max(1, s.marks.length - 1);
    ls.forEach((t, i) => {
      const [ax, ay] = A(i);
      labels.push(<Label key={i} ax={ax} ay={ay} text={t} color={PALETTE[i]} on={sp(mk(Math.min(L - 1, i)) + 10)} side={i === 0 ? -1 : 1} />);
    });
  } else if (s.type === "x_signal") {
    const [ax, ay] = A(0), [bx, by] = A(1);
    if (v.fromLabel) labels.push(<Label key="a" ax={ax} ay={ay} text={v.fromLabel} color={col(v.color, 0)} on={sp(8)} side={1} />);
    if (v.toLabel) labels.push(<Label key="b" ax={bx} ay={by} text={v.toLabel} color={col(v.color, 1)} on={sp(20)} side={-1} />);
  } else if ((s.type === "x_route" || s.type === "x_globe") && v.from && v.to) {
    const [ax, ay] = A(0), [bx, by] = A(1);
    labels.push(<Label key="a" ax={ax} ay={ay} text={v.from} color="#f5f5f7" on={sp(6)} side={ax > W / 2 ? -1 : 1} />);
    labels.push(<Label key="b" ax={bx} ay={by} text={v.to} color="#fb923c" on={sp(Math.round(n * 0.7))} side={bx > W / 2 ? -1 : 1} />);
  } else if (v.label) {
    const [ax, ay] = A(0);
    labels.push(<Label key="l" ax={ax} ay={ay} text={v.label} color={col(v.color, 0)} on={sp(mk(Math.min(1, s.marks.length - 2)) + 6)} big />);
  }

  // 거리 숫자: 선이 그려지는 동안 올라감
  let dist: React.ReactNode = null;
  if (v.distance && (s.type === "x_route" || s.type === "x_globe")) {
    const txt = String(v.distance);
    const m = txt.match(/[\d,.]+/);
    const target = m ? parseFloat(m[0].replace(/,/g, "")) : 0;
    const prog = interpolate(f, [8, Math.max(20, n * (s.type === "x_route" ? 0.8 : 0.75))], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    const e = 1 - Math.pow(1 - prog, 2);
    const dec = m && m[0].includes(".") ? (m[0].split(".")[1] || "").length : 0;
    const cur = m ? txt.replace(m[0], (target * e).toLocaleString("ko-KR", { minimumFractionDigits: dec, maximumFractionDigits: dec })) : txt;
    const fs = Math.min(110, ((W - 2 * SAFE) / Math.max(1, textW(txt, 110, 900))) * 110);
    dist = (
      <div style={{ position: "absolute", left: SAFE, width: W - 2 * SAFE, top: 1080, textAlign: "center", pointerEvents: "none", opacity: sp(4) }}>
        <div style={{ fontFamily: SANS, fontWeight: 900, fontSize: fs, color: "#fff", whiteSpace: "nowrap",
          textShadow: "0 0 30px #fb923ccc, 0 4px 12px #000" }}>{cur}</div>
      </div>
    );
  }

  // 조립 단계 장면: 단계 번호 배지 (블렌더와 같은 기준으로 단계를 나눔)
  let step: React.ReactNode = null;
  if (s.type === "x_build") {
    const steps: string[] = (v.steps || ["뼈대", "모형", "색", "완성"]).slice(0, 5);
    const nn = s.nframes || Math.max(2, Math.round((((s as any).end ?? 0) - ((s as any).start ?? 0)) * fps) + 2);
    const k = Math.min(steps.length - 1, Math.floor((fr / Math.max(1, nn - 1)) * steps.length));
    const at = Math.round((k / steps.length) * (nn - 1));
    const p = sp(at + 2);
    const accent = col(v.color, 3);
    const txt = steps[k] || "";
    const fs = Math.min(64, ((W - 2 * SAFE - 150) / Math.max(1, textW(txt, 64, 900))) * 64);
    step = (
      <div style={{ position: "absolute", left: SAFE, top: 1060, width: W - 2 * SAFE, pointerEvents: "none" }}>
        <div style={{ display: "flex", gap: 8, marginBottom: 18 }}>
          {steps.map((_, i) => (
            <div key={i} style={{ flex: 1, height: 6, borderRadius: 3, background: i < k ? "#ffffffcc" : i === k ? accent : "#ffffff30" }} />
          ))}
        </div>
        <div style={{ display: "inline-flex", alignItems: "center", gap: 20, padding: "12px 34px 12px 12px", borderRadius: 60,
          background: "rgba(20,20,24,0.78)", border: "2px solid #ffffff22", transform: `translateY(${(1 - p) * 30}px) scale(${0.9 + 0.1 * p})`,
          transformOrigin: "0 50%", opacity: Math.min(1, p * 1.4) }}>
          <div style={{ width: 76, height: 76, borderRadius: 38, background: accent, color: "#111", display: "flex", alignItems: "center",
            justifyContent: "center", fontFamily: SANS, fontWeight: 900, fontSize: 44 }}>{k + 1}</div>
          <div style={{ fontFamily: SANS, fontWeight: 900, fontSize: fs, color: "#fff", whiteSpace: "nowrap" }}>{txt}</div>
        </div>
        <div style={{ marginTop: 14, fontFamily: "'DejaVu Sans Mono', monospace", fontSize: 26, color: "#ffffff99", letterSpacing: 2 }}>
          {String(k + 1).padStart(2, "0")} / {String(steps.length).padStart(2, "0")}
        </div>
      </div>
    );
  }

  // 주인공 장면: 큰 제목
  let hero: React.ReactNode = null;
  if (s.type === "x_hero" && (v.title || v.big)) {
    const a = sp(6), b = sp(18);
    const t = String(v.title || "");
    const fs = Math.min(96, ((W - 2 * SAFE) / Math.max(1, textW(t, 100, 900))) * 100);
    hero = (
      <div style={{ position: "absolute", left: SAFE, width: W - 2 * SAFE, top: 1060, textAlign: "center", pointerEvents: "none" }}>
        {v.kicker && <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: 34, letterSpacing: 4, color: col(v.color, 0), opacity: a,
          transform: `translateY(${(1 - a) * 20}px)` }}>{v.kicker}</div>}
        {t && <div style={{ fontFamily: SANS, fontWeight: 900, fontSize: fs, color: "#fff", opacity: b, whiteSpace: "nowrap",
          transform: `scale(${0.9 + 0.1 * b})`, textShadow: `0 0 40px ${col(v.color, 0)}aa` }}>{t}</div>}
        {v.big && <div style={{ fontFamily: SANS, fontWeight: 900, fontSize: 64, color: col(v.color, 0), opacity: sp(30) }}>{v.big}</div>}
      </div>
    );
  }

  return (
    <>
      <div style={{ position: "absolute", left: 0, top: 0, width: W, height: 1920, opacity: fadeIn, pointerEvents: "none" }}>
        {src ? (
          <>
            <Img src={src} style={{ position: "absolute", left: 0, top: 0, width: W, height: 1920 }} />
            {/* 빛 번짐 */}
            <Img src={src} style={{ position: "absolute", left: 0, top: 0, width: W, height: 1920, filter: "blur(22px) brightness(1.5) saturate(1.4)",
              mixBlendMode: "screen", opacity: 0.55 }} />
          </>
        ) : (
          <div style={{ position: "absolute", inset: 0, background: "radial-gradient(circle at 50% 42%, #12233a 0%, #05070c 60%)" }} />
        )}
        {/* 가장자리 어둡게 */}
        <div style={{ position: "absolute", inset: 0, background: "radial-gradient(ellipse at 50% 45%, transparent 55%, rgba(0,0,0,0.65) 100%)" }} />
        <div style={{ position: "absolute", left: 0, right: 0, top: 0, height: 360, background: "linear-gradient(#000000cc, transparent)" }} />
      </div>
      {labels}
      {dist}
      {hero}
      {step}
    </>
  );
};

// AI 사진 장면: 흐린 같은 사진을 바탕에 깔고, 가운데 큰 사진 카드가 천천히 확대·이동 (켄 번스)
export const PhotoScene: React.FC<{ s: S & { photo?: string }; f: number; fps: number }> = ({ s, f, fps }) => {
  const v = s.v || {};
  const n = Math.max(1, Math.round(((s as any).end - (s as any).start) * fps) || 60);
  const t = Math.min(1, f / n);
  const inP = spring({ frame: f, fps, config: { damping: 18, stiffness: 140 } });
  const dir = (v.pan ?? (s.photo ? s.photo.length % 4 : 0)) as number;
  const z = 1.08 + 0.14 * t;
  const px = [[-30, 0], [30, 0], [0, -30], [0, 30]][dir % 4];
  const src = s.photo ? staticFile(s.photo) : null;
  const card = W - 2 * SAFE + 80, top = 380;
  const lab = sp2(f, 14, fps);
  return (
    <>
      <div style={{ position: "absolute", inset: 0, pointerEvents: "none", overflow: "hidden" }}>
        {src ? <Img src={src} style={{ position: "absolute", left: -200, top: -100, width: W + 400, height: 2120, objectFit: "cover",
          filter: "blur(40px) brightness(0.45) saturate(1.3)" }} />
          : <div style={{ position: "absolute", inset: 0, background: "radial-gradient(circle at 50% 42%, #1c2a44 0%, #05070c 65%)" }} />}
        <div style={{ position: "absolute", left: 0, right: 0, top: 0, height: 360, background: "linear-gradient(#000000cc, transparent)" }} />
      </div>
      <div style={{ position: "absolute", left: (W - card) / 2, top, width: card, height: card, borderRadius: 36, overflow: "hidden",
        transform: `scale(${0.86 + 0.14 * inP}) translateY(${(1 - inP) * 60}px)`, opacity: inP, pointerEvents: "none",
        boxShadow: "0 30px 90px rgba(0,0,0,0.7), 0 0 0 2px rgba(255,255,255,0.08)" }}>
        {src && <Img src={src} style={{ width: card, height: card, objectFit: "cover",
          transform: `scale(${z}) translate(${px[0] * t}px, ${px[1] * t}px)` }} />}
        <div style={{ position: "absolute", inset: 0, background: "linear-gradient(transparent 70%, rgba(0,0,0,0.55))" }} />
      </div>
      {v.label && (
        <div style={{ position: "absolute", left: SAFE, width: W - 2 * SAFE, top: top + card - 110, display: "flex", justifyContent: "center",
          opacity: lab, transform: `translateY(${(1 - lab) * 20}px)`, pointerEvents: "none" }}>
          <div style={{ padding: "12px 30px", borderRadius: 40, background: "rgba(8,10,16,0.85)", border: "3px solid #2dd4bf",
            fontFamily: SANS, fontWeight: 800, fontSize: Math.min(40, ((W - 2 * SAFE - 80) / Math.max(1, textW(String(v.label), 40))) * 40),
            color: "#fff", whiteSpace: "nowrap" }}>{v.label}</div>
        </div>
      )}
    </>
  );
};
const sp2 = (f: number, at: number, fps: number) => spring({ frame: f - at, fps, config: { damping: 16, stiffness: 150 } });

// 사진 두 장 위아래 비교 (글자 박스 없이 이미지로)
export const Photo2Scene: React.FC<{ s: S & { photos?: string[] }; f: number; fps: number }> = ({ s, f, fps }) => {
  const v = s.v || {};
  const n = Math.max(1, Math.round(((s as any).end - (s as any).start) * fps) || 60);
  const t = Math.min(1, f / n);
  const cw = W - 2 * SAFE + 100, ch = 450, x0 = (W - cw) / 2;
  const items = [v.top || {}, v.bottom || {}];
  const tops = [350, 350 + ch + 30];
  return (
    <>
      {items.map((it: any, k: number) => {
        const p = sp2(f, k * 8, fps);
        const src = s.photos?.[k] ? staticFile(s.photos[k]) : null;
        const c = k ? "#fb923c" : "#2dd4bf";
        return (
          <div key={k} style={{ position: "absolute", left: x0, top: tops[k], width: cw, height: ch, borderRadius: 30, overflow: "hidden", pointerEvents: "none",
            opacity: p, transform: `translateX(${(1 - p) * (k ? 120 : -120)}px)`, boxShadow: `0 20px 60px rgba(0,0,0,0.6), 0 0 0 3px ${c}88` }}>
            {src ? <Img src={src} style={{ width: cw, height: ch, objectFit: "cover", transform: `scale(${1.06 + 0.1 * t})` }} />
              : <div style={{ width: cw, height: ch, background: "#141a26" }} />}
            {it.label && (
              <div style={{ position: "absolute", left: SAFE - x0 + 10, top: 20, padding: "8px 22px", borderRadius: 30, background: "rgba(8,10,16,0.8)",
                border: `3px solid ${c}`, fontFamily: SANS, fontWeight: 800, fontSize: Math.min(36, ((W - 2 * SAFE - 120) / Math.max(1, textW(String(it.label), 36))) * 36),
                color: "#fff", whiteSpace: "nowrap" }}>{it.label}</div>
            )}
          </div>
        );
      })}
      <div style={{ position: "absolute", left: W / 2 - 46, top: tops[1] - 61, width: 92, height: 92, borderRadius: 46, background: "#0b0d14",
        border: "4px solid #fff", display: "flex", alignItems: "center", justifyContent: "center", fontFamily: SANS, fontWeight: 900, fontSize: 34,
        color: "#fff", opacity: sp2(f, 14, fps), pointerEvents: "none" }}>VS</div>
    </>
  );
};

// 실사 영상 장면 (Pixabay): 화면 꽉 채움 + 천천히 확대
export const VideoScene: React.FC<{ s: S & { video?: string }; f: number; fps: number }> = ({ s, f, fps }) => {
  const v = s.v || {};
  const n = Math.max(1, Math.round(((s as any).end - (s as any).start) * fps) || 60);
  const t = Math.min(1, f / n);
  const lab = sp2(f, 12, fps);
  return (
    <>
      <div style={{ position: "absolute", inset: 0, overflow: "hidden", pointerEvents: "none" }}>
        {s.video ? <OffthreadVideo src={staticFile(s.video)} muted style={{ width: W, height: 1920, objectFit: "cover", transform: `scale(${1.04 + 0.08 * t})` }} />
          : <div style={{ position: "absolute", inset: 0, background: "radial-gradient(circle at 50% 42%, #1c2a44 0%, #05070c 65%)" }} />}
        <div style={{ position: "absolute", left: 0, right: 0, top: 0, height: 420, background: "linear-gradient(rgba(0,0,0,0.75), transparent)" }} />
        <div style={{ position: "absolute", left: 0, right: 0, bottom: 0, height: 600, background: "linear-gradient(transparent, rgba(0,0,0,0.55))" }} />
      </div>
      {v.label && (
        <div style={{ position: "absolute", left: SAFE, width: W - 2 * SAFE, top: 1180, display: "flex", justifyContent: "center", opacity: lab, pointerEvents: "none" }}>
          <div style={{ padding: "12px 30px", borderRadius: 40, background: "rgba(8,10,16,0.8)", border: "3px solid #2dd4bf", fontFamily: SANS, fontWeight: 800,
            fontSize: Math.min(40, ((W - 2 * SAFE - 80) / Math.max(1, textW(String(v.label), 40))) * 40), color: "#fff", whiteSpace: "nowrap" }}>{v.label}</div>
        </div>
      )}
    </>
  );
};

// manim 원리 애니메이션 (투명 영상)을 가운데에
export const ManimScene: React.FC<{ s: S & { clip?: string }; f: number; fps: number }> = ({ s, f, fps }) => {
  const p = sp2(f, 0, fps);
  return (
    <div style={{ position: "absolute", left: 0, top: 360, width: W, height: W, opacity: p, transform: `scale(${0.94 + 0.06 * p})`, pointerEvents: "none" }}>
      {s.clip ? <OffthreadVideo src={staticFile(s.clip)} transparent muted style={{ width: W, height: W }} /> : null}
    </div>
  );
};
