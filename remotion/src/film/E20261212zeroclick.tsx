// 2026-12-12 제로클릭 스파이웨어 편 ("문자 한 통에 폰이 털렸다"). 자막·라벨 세트 = terminal (직전 와이파이 편은 select).
// 폰은 특정 제품이 아닌 일반 폰. 회사·기관 이름은 글씨로만, 로고 없음. 해킹 방법(기술 세부)은 다루지 않음.
import React from "react";
import { AbsoluteFill, Audio, staticFile, useCurrentFrame } from "remotion";
import {
  Backdrop, Captions, CounterBox, FilmProps, FilmStyle, FPS, Grain, H, L, LightSweep, Look, MONO, MonoTag,
  SANS, SAFE, Shot, T, Tilt, W, clamp01, ease, fr, lerp, sp,
} from "./kit";

const RED = "#ff4a3d";
const GRN = "#7dffa8";
const pick = (tr: number[][] | undefined, k: number) => (tr && tr.length ? tr[Math.max(0, Math.min(tr.length - 1, Math.round(k)))] : undefined);

// 클릭 0번 카운터 (터미널 느낌)
const ClickZero: React.FC<{ on: number; y?: number }> = ({ on, y = 1300 }) => (
  <div style={{ position: "absolute", left: 0, right: 0, top: y, display: "flex", justifyContent: "center", opacity: on, transform: `scale(${0.85 + 0.15 * on})` }}>
    <div style={{ display: "flex", alignItems: "center", gap: 26, padding: "18px 36px", borderRadius: 14, background: "rgba(8,10,12,0.88)", border: `3px solid ${RED}` }}>
      <svg width={70} height={70} viewBox="0 0 24 24" fill="none" stroke={RED} strokeWidth={1.8} strokeLinecap="round" strokeLinejoin="round">
        <path d="M9 11V5.5a1.5 1.5 0 0 1 3 0V11m0-1.5a1.5 1.5 0 0 1 3 0V11m0-.5a1.5 1.5 0 0 1 3 0v4.5a6 6 0 0 1-6 6h-1a6 6 0 0 1-5-2.7L4 15.5a1.5 1.5 0 0 1 2.4-1.8L9 16" />
      </svg>
      <div style={{ fontFamily: MONO, fontWeight: 800, fontSize: 62, color: "#fff" }}>클릭 <span style={{ color: RED }}>0</span>번</div>
    </div>
  </div>
);

// 체크 목록: 링크 ✗ / 앱 설치 ✗ / 문자 1통 ✓
const Checks: React.FC<{ f: number; ts: number[] }> = ({ f, ts }) => (
  <div style={{ position: "absolute", left: SAFE + 40, width: W - 2 * SAFE - 80, top: 1180, display: "flex", flexDirection: "column", gap: 18 }}>
    {[["링크", false], ["앱 설치", false], ["문자 1통", true]].map(([t, ok], k) => (
      <div key={k} style={{ display: "flex", justifyContent: "space-between", alignItems: "center", padding: "12px 30px", borderRadius: 12, background: "rgba(8,10,12,0.86)",
        border: `2px solid ${(ok ? GRN : RED)}88`, opacity: clamp01((f - ts[k]) / 5), transform: `translateX(${(1 - sp(f, ts[k])) * -40}px)` }}>
        <div style={{ fontFamily: SANS, fontWeight: 800, fontSize: 52, color: "#fff" }}>{t as string}</div>
        <div style={{ fontFamily: SANS, fontWeight: 900, fontSize: 64, color: ok ? GRN : RED }}>{ok ? "✓" : "✗"}</div>
      </div>
    ))}
  </div>
);

// 연구 보고서 카드 (로고 없음)
const Report: React.FC<{ on: number }> = ({ on }) => (
  <Tilt rx={8} ry={-12} on={on}>
    <div style={{ position: "absolute", left: SAFE, width: W - 2 * SAFE, top: 620, padding: "50px 50px", boxSizing: "border-box", borderRadius: 14, background: "#f4f1ea", boxShadow: "0 50px 100px rgba(0,0,0,0.7)" }}>
      <div style={{ fontFamily: MONO, fontSize: 30, color: "#6b6b6b" }}>연구 보고서 · 2021.09</div>
      <div style={{ fontFamily: SANS, fontWeight: 900, fontSize: 66, color: "#16181c", lineHeight: 1.15, marginTop: 18 }}>문자로 들어온<br />해킹을 잡았다</div>
      <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: 38, color: "#333", marginTop: 24 }}>토론토대학교 연구소 (캐나다)</div>
      <div style={{ height: 3, background: "#d8d2c4", margin: "26px 0" }} />
      {[0.9, 0.75, 0.84, 0.55].map((w, k) => <div key={k} style={{ height: 14, width: `${w * 100}%`, background: "#d8d2c4", borderRadius: 7, marginBottom: 16 }} />)}
    </div>
  </Tilt>
);

// 이름 카드: 한 글자씩 찍히는 터미널 글씨
const TypeName: React.FC<{ f: number; text: string; sub: string; on: number; subOn: number; color?: string; top?: number; size?: number }> = ({ f, text, sub, on, subOn, color = RED, top = 760, size = 104 }) => {
  const n = Math.min(text.length, Math.max(0, Math.floor(f / 2)));
  return (
    <div style={{ position: "absolute", left: SAFE, width: W - 2 * SAFE, top, opacity: on, textAlign: "center" }}>
      <div style={{ display: "inline-block", padding: "34px 40px", borderRadius: 16, background: "rgba(6,8,10,0.92)", border: `2px solid ${color}66`, boxShadow: `0 0 60px ${color}33` }}>
        <div style={{ fontFamily: MONO, fontSize: 30, color: T.dim2, textAlign: "left" }}>$ name</div>
        <div style={{ fontFamily: MONO, fontWeight: 800, fontSize: size, color, letterSpacing: 2, minHeight: size * 1.2, textShadow: `0 0 24px ${color}88` }}>{text.slice(0, n)}</div>
        <div style={{ fontFamily: SANS, fontWeight: 800, fontSize: 52, color: "#fff", marginTop: 10, opacity: subOn, transform: `translateY(${(1 - subOn) * 20}px)` }}>{sub}</div>
      </div>
    </div>
  );
};

// 만든 곳 → 이름 (회사 → 스파이웨어)
const Maker: React.FC<{ f: number; on: number; b: number }> = ({ on, b }) => (
  <div style={{ position: "absolute", left: SAFE, width: W - 2 * SAFE, top: 700, display: "flex", flexDirection: "column", alignItems: "center", gap: 30, opacity: on }}>
    <div style={{ padding: "22px 40px", borderRadius: 14, background: "rgba(10,12,16,0.9)", border: "2px solid #ffffff33", textAlign: "center" }}>
      <div style={{ fontFamily: MONO, fontSize: 30, color: T.dim2 }}>이스라엘 회사</div>
      <div style={{ fontFamily: SANS, fontWeight: 900, fontSize: 76, color: "#fff" }}>NSO그룹</div>
    </div>
    <div style={{ fontFamily: SANS, fontWeight: 900, fontSize: 70, color: RED, transform: `translateY(${(1 - b) * -20}px)`, opacity: b }}>↓</div>
    <div style={{ padding: "26px 54px", borderRadius: 16, background: RED, transform: `scale(${b}) rotate(-2deg)`, boxShadow: "0 30px 70px rgba(0,0,0,0.6)", textAlign: "center" }}>
      <div style={{ fontFamily: MONO, fontSize: 30, color: "#2a0705" }}>스파이웨어</div>
      <div style={{ fontFamily: SANS, fontWeight: 900, fontSize: 100, color: "#fff" }}>페가수스</div>
    </div>
  </div>
);

// 남의 명령 (터미널 줄이 흘러감) — 실제 명령이 아닌 그림용 낱말
const Commands: React.FC<{ f: number; on: number }> = ({ f, on }) => {
  const lines = ["> 연결됨", "> 메시지 읽기", "> 사진 복사", "> 위치 보내기", "> 마이크 켜기"];
  const n = Math.min(lines.length, Math.floor(f / 9) + 1);
  return (
    <div style={{ position: "absolute", left: SAFE + 30, width: W - 2 * SAFE - 60, top: 1150, padding: "24px 30px", boxSizing: "border-box", borderRadius: 14,
      background: "rgba(6,8,10,0.9)", border: `2px solid ${RED}88`, opacity: on }}>
      {lines.slice(0, n).map((l, k) => (
        <div key={k} style={{ fontFamily: MONO, fontWeight: 700, fontSize: 44, color: k === n - 1 ? RED : "#e8e8e8", lineHeight: 1.35 }}>{l}</div>
      ))}
    </div>
  );
};

// 털리는 것들
const Loot: React.FC<{ f: number; ts: number[] }> = ({ f, ts }) => {
  const items = ["메시지", "사진", "위치", "마이크", "카메라"];
  return (
    <div style={{ position: "absolute", left: SAFE, width: W - 2 * SAFE, top: 1240, display: "flex", flexWrap: "wrap", justifyContent: "center", gap: 20 }}>
      {items.map((t, k) => (
        <div key={k} style={{ padding: "16px 30px", borderRadius: 50, background: k >= 3 ? RED : "rgba(10,12,16,0.9)", border: `2px solid ${k >= 3 ? RED : "#ffffff44"}`,
          fontFamily: SANS, fontWeight: 900, fontSize: 50, color: "#fff", transform: `scale(${sp(f, ts[k])})`, opacity: clamp01((f - ts[k]) / 4) }}>{t}</div>
      ))}
    </div>
  );
};

// 부재중 전화 카드 + 1,400명
const Missed: React.FC<{ f: number; on: number; count: number; noAnswer: number }> = ({ f, on, count, noAnswer }) => {
  const shake = on > 0.9 && noAnswer < 0.5 ? Math.sin(f * 1.6) * 4 * (Math.floor(f / 20) % 2) : 0;
  return (
    <>
      <div style={{ position: "absolute", left: SAFE + 60, width: W - 2 * SAFE - 120, top: 640, opacity: on, transform: `translateX(${shake}px) scale(${0.9 + 0.1 * on})` }}>
        <div style={{ borderRadius: 30, background: "rgba(16,18,22,0.95)", border: "2px solid #ffffff22", padding: "40px 40px", textAlign: "center", boxShadow: "0 40px 90px rgba(0,0,0,0.6)" }}>
          <svg width={120} height={120} viewBox="0 0 24 24" fill="none" stroke={RED} strokeWidth={1.7} strokeLinecap="round" strokeLinejoin="round">
            <path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 1.9.7 2.8a2 2 0 0 1-.5 2.1L8 9.9a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.8.7a2 2 0 0 1 1.7 2z" />
            <line x1={16} y1={2} x2={22} y2={8} /><line x1={22} y1={2} x2={16} y2={8} />
          </svg>
          <div style={{ fontFamily: SANS, fontWeight: 900, fontSize: 70, color: "#fff", marginTop: 14 }}>부재중 전화</div>
          <div style={{ fontFamily: MONO, fontSize: 34, color: T.dim2, marginTop: 8 }}>메신저 앱 · 2019</div>
          {noAnswer > 0 && (
            <div style={{ marginTop: 26, display: "inline-block", padding: "12px 30px", borderRadius: 12, background: RED, fontFamily: SANS, fontWeight: 900, fontSize: 52, color: "#fff",
              transform: `scale(${noAnswer}) rotate(-2deg)` }}>안 받아도 감염</div>
          )}
        </div>
      </div>
      {noAnswer <= 0 && <CounterBox x={540} y={1260} text={`약 ${Math.round(1400 * ease(count)).toLocaleString()}명`} on={clamp01(count * 4)} size={84} color={RED} />}
    </>
  );
};

// 법원 판결 카드
const Court: React.FC<{ on: number; b: number }> = ({ on, b }) => (
  <Tilt rx={6} ry={10} on={on}>
    <div style={{ position: "absolute", left: SAFE, width: W - 2 * SAFE, top: 660, padding: "46px 48px", boxSizing: "border-box", borderRadius: 16, background: "#f4f1ea", boxShadow: "0 50px 100px rgba(0,0,0,0.6)", textAlign: "center" }}>
      <svg width={130} height={130} viewBox="0 0 24 24" fill="none" stroke="#16181c" strokeWidth={1.5} strokeLinecap="round" strokeLinejoin="round">
        <path d="M12 3v18M5 21h14M4 7h16M7 7l-3 7a3 3 0 0 0 6 0zM17 7l-3 7a3 3 0 0 0 6 0z" />
      </svg>
      <div style={{ fontFamily: MONO, fontSize: 30, color: "#6b6b6b", marginTop: 6 }}>미국 연방 법원 · 2024.12</div>
      <div style={{ fontFamily: SANS, fontWeight: 900, fontSize: 64, color: "#16181c", marginTop: 14 }}>메신저 앱 vs NSO</div>
      <div style={{ marginTop: 26, display: "inline-block", padding: "14px 34px", borderRadius: 12, border: `5px solid ${RED}`, fontFamily: SANS, fontWeight: 900, fontSize: 60, color: RED,
        transform: `scale(${b}) rotate(-3deg)`, opacity: clamp01(b * 2) }}>NSO 책임 인정</div>
    </div>
  </Tilt>
);

// 대부분은 NO + 노리는 사람
const Risk: React.FC<{ f: number; on: number; who: number }> = ({ f, on, who }) => (
  <>
    <div style={{ position: "absolute", left: 0, right: 0, top: 700, display: "flex", justifyContent: "center", opacity: on }}>
      <div style={{ padding: "26px 54px", borderRadius: 18, background: GRN, fontFamily: SANS, fontWeight: 900, fontSize: 104, color: "#0b0e14",
        transform: `rotate(-3deg) scale(${on})`, boxShadow: "0 30px 70px rgba(0,0,0,0.6)" }}>대부분은 NO</div>
    </div>
    {who > -50 && (
      <div style={{ position: "absolute", left: SAFE, width: W - 2 * SAFE, top: 1040, display: "flex", flexDirection: "column", alignItems: "center", gap: 22 }}>
        <div style={{ fontFamily: MONO, fontSize: 40, color: T.dim2, opacity: clamp01(who / 5) }}>표적</div>
        <div style={{ display: "flex", gap: 24 }}>
          {["기자", "인권운동가"].map((u, k) => (
            <div key={k} style={{ display: "flex", alignItems: "center", gap: 14, padding: "18px 30px", borderRadius: 14, background: "rgba(10,12,16,0.9)", border: `3px solid ${RED}`,
              transform: `scale(${sp(who, k * 6)})`, opacity: clamp01((who - k * 6) / 5) }}>
              <svg width={52} height={52} viewBox="0 0 24 24" fill="none" stroke={RED} strokeWidth={2}><circle cx={12} cy={12} r={9} /><circle cx={12} cy={12} r={4} /><circle cx={12} cy={12} r={0.8} fill={RED} /></svg>
              <div style={{ fontFamily: SANS, fontWeight: 900, fontSize: 52, color: "#fff" }}>{u}</div>
            </div>
          ))}
        </div>
      </div>
    )}
  </>
);

// 지키는 법: 업데이트 → 잠금 모드
const Protect: React.FC<{ f: number; on: number; lock: number }> = ({ f, on, lock }) => {
  const prog = clamp01(f / 70);
  return (
    <div style={{ position: "absolute", left: SAFE + 30, width: W - 2 * SAFE - 60, top: 640, display: "flex", flexDirection: "column", gap: 34, opacity: on }}>
      <div style={{ borderRadius: 20, background: "rgba(12,16,20,0.92)", border: `3px solid ${GRN}`, padding: "34px 40px" }}>
        <div style={{ display: "flex", alignItems: "center", gap: 24 }}>
          <svg width={86} height={86} viewBox="0 0 24 24" fill="none" stroke={GRN} strokeWidth={2} strokeLinecap="round" strokeLinejoin="round">
            <path d="M21 12a9 9 0 1 1-3-6.7L21 8" /><path d="M21 3v5h-5" />
          </svg>
          <div style={{ fontFamily: SANS, fontWeight: 900, fontSize: 66, color: "#fff" }}>업데이트</div>
        </div>
        <div style={{ height: 22, borderRadius: 11, background: "#ffffff1a", marginTop: 26, overflow: "hidden" }}>
          <div style={{ width: `${prog * 100}%`, height: "100%", background: GRN }} />
        </div>
        <div style={{ fontFamily: MONO, fontSize: 36, color: prog >= 1 ? GRN : T.dim2, marginTop: 14 }}>{prog >= 1 ? "빈틈 막힘 ✓" : `설치 중 ${Math.round(prog * 100)}%`}</div>
      </div>
      {lock > 0 && (
        <div style={{ borderRadius: 20, background: "rgba(12,16,20,0.92)", border: "3px solid #ffd84a", padding: "30px 40px", display: "flex", alignItems: "center", gap: 24,
          transform: `scale(${lock})`, opacity: clamp01(lock * 2) }}>
          <svg width={86} height={86} viewBox="0 0 24 24" fill="none" stroke="#ffd84a" strokeWidth={2} strokeLinecap="round"><rect x={4} y={11} width={16} height={10} rx={2} /><path d="M8 11V7a4 4 0 0 1 8 0v4" /></svg>
          <div>
            <div style={{ fontFamily: SANS, fontWeight: 900, fontSize: 62, color: "#fff" }}>잠금 모드</div>
            <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: 38, color: T.dim2 }}>아이폰 · 비상용 보호</div>
          </div>
        </div>
      )}
    </div>
  );
};

export const E20261212zeroclick: React.FC<FilmProps> = (P) => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const tm = P.timing;
  const n = tm.lines.length;
  const s = (i: number) => L(tm, i).start;
  const at = (i: number) => fr(s(i));
  const inLine = (a: number, b: number) => t >= s(a) - 0.05 && (b + 1 >= n ? true : t < s(b + 1) - 0.05);
  const anc = P.anchors || {};
  const wordT = (li: number, needle: string) => { const w = L(tm, li).words.find((x) => x.text.includes(needle)); return w ? w.t0 : s(li); };
  const wf = (li: number, needle: string) => fr(wordT(li, needle));
  const SC = {
    open: [0, 1], lab: [2, 2], name: [3, 3], maker: [4, 4], file: [5, 7], owner: [8, 9], spy: [10, 11], call: [12, 13], court: [14, 14], risk: [15, 16], protect: [17, 18], sum: [19, 19], end: [20, 20],
  } as const;
  type K = keyof typeof SC;
  const scene = (k: K) => inLine(SC[k][0], SC[k][1]);
  const local = (k: K) => f - at(SC[k][0]);
  const len = (k: K) => fr((SC[k][1] + 1 < n ? s(SC[k][1] + 1) : tm.duration) - s(SC[k][0]));
  const cuts = [...(Object.keys(SC) as K[]).map((k) => at(SC[k][0])), at(1)].filter((x) => x > 0);
  const look = (P.style as Look) || "terminal";
  const keyTs = React.useMemo(() => tm.lines.flatMap((l) => l.words.filter((w) => w.key).map((w) => w.t0)), [tm]);
  const punch = 1 + keyTs.reduce((acc, k0) => (t >= k0 && t < k0 + 0.6 ? Math.max(acc, 0.035 * Math.exp(-(t - k0) / 0.16)) : acc), 0);
  const sceneStart = [...cuts, 0].filter((c) => c <= f).reduce((a, b) => Math.max(a, b), 0);
  const drift = 1 + 0.045 * ease((f - sceneStart) / 150);
  const shade = <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(5,6,8,0.8) 0%, transparent 25%, transparent 68%, rgba(5,6,8,0.85) 100%)" }} />;
  const dim = <AbsoluteFill style={{ background: "rgba(5,6,8,0.55)" }} />;
  const OPEN_K = 200; // 첫 화면 = 감염된 폰 (끝에서 다시 이 장면으로 돌아옴)

  return (
    <FilmStyle look={look}>
      <AbsoluteFill style={{ background: T.bg, fontFamily: SANS }}>
        <Backdrop hue="#2a1214" />
        <div style={{ position: "absolute", inset: 0, transform: `scale(${(punch * drift).toFixed(4)})`, transformOrigin: "50% 48%" }}>

        {/* 1. 0초: 이미 감염된 폰(결과 먼저) → 둘째 줄: 문자 한 통이 도착하는 순간으로 되감기 */}
        {scene("open") && (() => {
          const two = t >= s(1) - 0.05;
          if (!two) {
            const k = Math.min(250, OPEN_K + f * 0.4);
            return (
              <>
                <Shot id="phone" shots={P.shots} from={0} local={k} dur={0} />
                {shade}
                <ClickZero on={f < 2 ? 1 : sp(f, 0)} />
              </>
            );
          }
          const l1 = f - at(1);
          const k = Math.min(118, 28 + l1 * (90 / Math.max(1, at(2) - at(1))));
          const b = pick(anc.phone?.a_bubble, k) || [600, 900];
          return (
            <>
              <Shot id="phone" shots={P.shots} from={0} local={k} dur={0} />
              {shade}
              {k > 44 && <MonoTag ax={b[0]} ay={b[1]} x={SAFE} y={700} text="NEW MESSAGE" sub="문자 1통" on={sp(f, at(1) + 14)} />}
              <Checks f={f} ts={[wf(1, "링크"), wf(1, "앱"), wf(1, "문자")]} />
            </>
          );
        })()}

        {/* 2. 토론토대 연구소 보고서 */}
        {scene("lab") && <Report on={sp(f, at(2))} />}

        {/* 3. 이름: FORCEDENTRY = 강제 침입 */}
        {scene("name") && <TypeName f={local("name")} text="FORCEDENTRY" sub="= 강제 침입" on={sp(f, at(3))} subOn={sp(f, wf(3, "강제") - 3)} size={96} />}

        {/* 4. NSO그룹 → 페가수스 */}
        {scene("maker") && <Maker f={local("maker")} on={sp(f, at(4))} b={sp(f, wf(4, "페가") - 4)} />}

        {/* 5. 가짜 그림 파일 → 자동으로 열림 → 빈틈이 터짐 */}
        {scene("file") && (() => {
          const l = local("file");
          const d5 = Math.max(1, at(6) - at(5)), d6 = Math.max(1, at(7) - at(6)), d7 = Math.max(1, len("file") - d5 - d6);
          const k = l < d5 ? 10 + 50 * (l / d5) : l < d5 + d6 ? 60 + 70 * ((l - d5) / d6) : Math.min(239, 130 + 109 * ((l - d5 - d6) / d7));
          const c = pick(anc.file?.a_card, k) || [540, 600], core = pick(anc.file?.a_core, k) || [540, 960];
          const st = t < s(6) - 0.05 ? 0 : t < s(7) - 0.05 ? 1 : 2;
          return (
            <>
              <Shot id="file" shots={P.shots} from={0} local={k} dur={0} />
              {shade}
              {st === 0 && <MonoTag ax={c[0]} ay={c[1]} x={SAFE} y={1330} text="IMAGE.GIF" sub="그림인 척하는 파일" on={sp(f, wf(5, "가짜") - 4)} />}
              {st === 1 && <MonoTag ax={c[0]} ay={c[1]} x={SAFE} y={1330} text="AUTO OPEN" sub="폰이 알아서 열어 봄" on={sp(f, wf(6, "알아서") - 4)} />}
              {st === 2 && <MonoTag ax={core[0]} ay={core[1]} x={SAFE} y={1330} text="BUG" sub="그림 읽는 프로그램의 빈틈" on={sp(f, wf(7, "빈틈") - 4)} color={RED} />}
            </>
          );
        })()}

        {/* 6. 주인은 화면도 안 봤는데 → 폰은 남의 명령을 따름 */}
        {scene("owner") && (() => {
          const l = local("owner");
          const k = Math.min(299, 100 + l * (199 / Math.max(1, len("owner"))));
          const cmd = t >= s(9) - 0.05;
          return (
            <>
              <Shot id="phone" shots={P.shots} from={0} local={k} dur={0} />
              {shade}
              {!cmd && <CounterBox x={540} y={1300} text="화면 안 봄" on={sp(f, wf(8, "화면") - 3)} size={70} color="#ffffff" />}
              {cmd && <Commands f={f - at(9)} on={sp(f, at(9))} />}
            </>
          );
        })()}

        {/* 7. 뭘 볼 수 있었나: 몰래 켜진 카메라 불빛 + 빠져나가는 데이터 */}
        {scene("spy") && (() => {
          const l = local("spy");
          const k = Math.min(239, 30 + l * (209 / Math.max(1, len("spy"))));
          const list = t >= s(11) - 0.05;
          return (
            <>
              <Shot id="spy" shots={P.shots} from={0} local={k} dur={0} />
              {shade}
              {!list && <div style={{ position: "absolute", left: 0, right: 0, top: 1320, textAlign: "center", fontFamily: SANS, fontWeight: 900, fontSize: 130, color: RED, opacity: sp(f, at(10) + 6) }}>?</div>}
              {list && <Loot f={f} ts={[wf(11, "메시지"), wf(11, "사진"), wf(11, "위치"), wf(11, "마이크"), wf(11, "카메라")]} />}
            </>
          );
        })()}

        {/* 8. 2019 메신저 부재중 전화 → 약 1,400명 → 안 받아도 */}
        {scene("call") && (() => {
          const l = local("call");
          const no = t >= s(13) - 0.05;
          return (
            <>
              <Shot id="phone" shots={P.shots} from={0} local={Math.min(299, 150 + l * 0.4)} dur={0} />
              {dim}
              <Missed f={f} on={sp(f, at(12))} count={clamp01((f - wf(12, "1,400")) / 30)} noAnswer={no ? sp(f, wf(13, "받지") - 2) : 0} />
            </>
          );
        })()}

        {/* 9. 소송 → 법원이 NSO 책임 인정 */}
        {scene("court") && <Court on={sp(f, at(14))} b={sp(f, wf(14, "NSO") - 3)} />}

        {/* 10. 나도 위험? → 대부분은 아님, 표적은 기자·인권운동가 */}
        {scene("risk") && <Risk f={f} on={t >= wordT(15, "아닙") - 0.15 ? sp(f, wf(15, "아닙") - 4) : 0} who={t >= s(16) - 0.05 ? f - wf(16, "기자") + 4 : -100} />}
        {scene("risk") && t < wordT(15, "아닙") - 0.15 && (
          <div style={{ position: "absolute", left: 0, right: 0, top: 820, textAlign: "center", fontFamily: SANS, fontWeight: 900, fontSize: 92, color: "#fff", opacity: sp(f, at(15)) }}>나도 위험?</div>
        )}

        {/* 11. 지키는 법: 업데이트 → 잠금 모드 */}
        {scene("protect") && <Protect f={f - wf(17, "업데이트")} on={sp(f, at(17))} lock={t >= s(18) - 0.05 ? sp(f, wf(18, "잠금") - 4) : 0} />}

        {/* 12. 정리: 클릭 0번 → 해킹 시작 */}
        {scene("sum") && (() => {
          const l = local("sum");
          return (
            <>
              <Shot id="file" shots={P.shots} from={0} local={Math.min(239, 180 + l * 0.5)} dur={0} />
              {shade}
              <div style={{ position: "absolute", left: SAFE, width: W - 2 * SAFE, top: 1340, display: "flex", justifyContent: "center", alignItems: "center", gap: 24 }}>
                <div style={{ padding: "16px 30px", borderRadius: 14, background: "rgba(8,10,12,0.88)", border: "2px solid #ffffff44", fontFamily: MONO, fontWeight: 800, fontSize: 50, color: "#fff" }}>클릭 0번</div>
                <div style={{ fontFamily: SANS, fontWeight: 900, fontSize: 60, color: RED }}>→</div>
                <div style={{ padding: "16px 30px", borderRadius: 14, background: RED, fontFamily: SANS, fontWeight: 900, fontSize: 50, color: "#fff",
                  transform: `scale(${sp(f, wf(19, "시작") - 4)})` }}>해킹 시작</div>
              </div>
            </>
          );
        })()}

        {/* 13. 끝 질문 → 첫 화면(감염된 폰)으로 되돌아감 */}
        {scene("end") && (() => {
          const l = local("end");
          const total = Math.max(1, fr(tm.duration + 1.2) - at(20));
          const k = Math.round(lerp(290, OPEN_K, ease(l / total)));
          const tailOut = 1 - clamp01((t - (L(tm, 20).end + 0.25)) / 0.4);
          return (
            <>
              <Shot id="phone" shots={P.shots} from={0} local={k} dur={0} />
              {shade}
              <div style={{ position: "absolute", left: 0, right: 0, top: 1240, display: "flex", justifyContent: "center", opacity: sp(f, at(20)) * tailOut }}>
                <div style={{ padding: "20px 38px", borderRadius: 14, background: "rgba(8,10,12,0.9)", border: `3px solid ${GRN}`, fontFamily: MONO, fontWeight: 800, fontSize: 54, color: GRN,
                  transform: `scale(${sp(f, wf(20, "업데이트") - 4)})` }}>마지막 업데이트 = ?</div>
              </div>
            </>
          );
        })()}

        </div>
        {cuts.map((c) => <LightSweep key={c} at={c - 4} dur={12} />)}
        <Captions tm={tm} />
        <Grain o={0.06} />
        {P.audio ? <Audio src={staticFile(P.audio)} /> : null}
      </AbsoluteFill>
    </FilmStyle>
  );
};

// 썸네일: 감염된 폰 + 큰 글씨
export const ThumbZeroclick: React.FC<FilmProps> = (P) => {
  const en = P.lang === "en";
  const k = Math.min(Math.max(0, (P.shots.phone?.n || 1) - 1), 240);
  const stroke = (c: string, w: number) => ({ WebkitTextStroke: `${w}px ${c}`, paintOrder: "stroke fill" as any });
  return (
    <AbsoluteFill style={{ background: T.bg, fontFamily: SANS }}>
      <Shot id="phone" shots={P.shots} from={0} local={k} dur={0} style={{ transform: "scale(1.2)", transformOrigin: "540px 1100px" }} />
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(5,6,8,0.8) 0%, transparent 40%, transparent 72%, rgba(5,6,8,0.6) 100%)" }} />
      <div style={{ position: "absolute", left: SAFE - 20, width: W - 2 * SAFE + 40, top: 150, textAlign: "center", lineHeight: 1.08 }}>
        <div style={{ fontSize: en ? 104 : 124, fontWeight: 900, color: "#fff", letterSpacing: -2, ...stroke("#000", 14), textShadow: "0 10px 30px rgba(0,0,0,0.7)" }}>{en ? "ZERO CLICKS" : "클릭 0번"}</div>
        <div style={{ fontSize: en ? 104 : 136, fontWeight: 900, color: RED, letterSpacing: -3, ...stroke("#000", 16), textShadow: "0 10px 30px rgba(0,0,0,0.7)" }}>{en ? "PHONE HACKED" : "폰이 털렸다"}</div>
      </div>
      <div style={{ position: "absolute", left: 0, right: 0, top: 1600, display: "flex", justifyContent: "center" }}>
        <div style={{ padding: "18px 40px", borderRadius: 18, background: RED, fontSize: en ? 52 : 58, fontWeight: 900, color: "#fff", transform: "rotate(-2deg)", boxShadow: "0 18px 40px rgba(0,0,0,0.55)" }}>{en ? "just one message" : "문자 한 통이면 끝"}</div>
      </div>
    </AbsoluteFill>
  );
};
