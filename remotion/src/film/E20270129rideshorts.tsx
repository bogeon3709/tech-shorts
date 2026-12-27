// 2027-01-29~31 '인간이 만든 가장 미친 탈것 5가지' 쇼츠 3편 (세로, Three.js 실사). 컷은 각 편의 cuts.json, 1:1 재생.
import React from "react";
import { AbsoluteFill, Audio, Img, staticFile, useCurrentFrame } from "remotion";
import { Captions, CommentCTA, CounterBox, FilmProps, FPS, L, SAFE, SANS, W, clamp01, fr, sp } from "./kit";
import { thumb } from "./E20270109geoshorts";
import A from "../../../film/episodes/2027-01-29_seamonster/cuts.json";
import B from "../../../film/episodes/2027-01-30_reactorplane/cuts.json";
import C from "../../../film/episodes/2027-01-31_mach1car/cuts.json";
const GOLD = "#ffc46b", RED = "#ff5a5a", ICE = "#9fe0ff";
type Cut = { id: string; f: number; n: number; off: number };
export const mk = (D: any, hook: [string, string, string], rows: Record<number, [string, string]>, flash: number[] = [], sat = "", solo = false): React.FC<FilmProps> => (P) => {
  const f = useCurrentFrame(), t = f / FPS, tm = P.timing, n = tm.lines.length, cuts = D.cuts as Cut[];
  const s = (i: number) => L(tm, i).start, at = (i: number) => fr(s(i));
  let cur = 0; for (let k = 0; k < n; k++) if (t >= s(k) - 0.05) cur = k;
  let ci = 0; cuts.forEach((c, i) => { if (f >= c.f) ci = i; });
  const c = cuts[ci], pv = cuts[ci - 1], d = f - c.f;
  const pic = (x: Cut, i: number, st: React.CSSProperties = {}) => {
    const m = P.shots[x.id]?.n || 0; if (!m) return null;
    return <Img src={staticFile(`film/3d/${x.id}/${String(Math.max(0, Math.min(m - 1, i))).padStart(4, "0")}.jpg`)} style={{ position: "absolute", left: 0, top: 0, width: 1080, height: 1920, ...st }} />;
  };
  const zoom = pv && ci % 3 === 1 && !flash.includes(ci), u = (d + 1) / 10, on = zoom && d < 9, e = 1 - Math.pow(1 - clamp01(u), 3);
  const h = cur === 0 ? 1 - clamp01((t - 2.6) / 0.3) : 0, link = cur === n - 2, cta = cur === n - 1, row = rows[cur];
  const out = 1 - clamp01((t - (L(tm, n - 1).end + 0.25)) / 0.4);
  return (
    <AbsoluteFill style={{ background: "#000", fontFamily: SANS, overflow: "hidden" }}>
      {pic(c, c.off + d, on ? { transform: `scale(${1.3 - 0.3 * e})`, filter: `blur(${12 * (1 - e)}px)` } : c.id === sat ? { filter: "grayscale(1) brightness(1.9) contrast(1.2)" } : {})}
      {on && pv ? pic(pv, pv.off + pv.n + d, { transform: `scale(${1 + 1.6 * u * u})`, filter: `blur(${18 * u}px)`, opacity: 1 - clamp01((u - 0.3) / 0.5) }) : null}
      {flash.includes(ci) && d < 9 ? <AbsoluteFill style={{ background: "#fff", opacity: 0.75 * (1 - d / 9) }} /> : null}
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(4,5,8,0.55) 0%, transparent 22%, transparent 66%, rgba(4,5,8,0.78) 100%)" }} />
      {h > 0 && (<div style={{ position: "absolute", left: SAFE, width: W - 2 * SAFE, top: 400, textAlign: "center", opacity: h }}>
        <div style={{ fontWeight: 900, fontSize: 116, lineHeight: 1.08, color: "#fff", WebkitTextStroke: "13px #000", paintOrder: "stroke fill" as any, textShadow: "0 12px 40px rgba(0,0,0,0.8)" }}>{hook[0]}<br /><span style={{ color: RED }}>{hook[1]}</span><br />{hook[2]}</div>
      </div>)}
      {!h && (!link || solo) && !cta && row ? <CounterBox x={540} y={1420} text={row[0]} on={sp(f, at(cur) + 4)} size={row[0].length > 9 ? 62 : 80} color={row[1]} /> : null}
      {link && !solo && (() => { const o = sp(f, at(cur) + 3); return (
        <div style={{ position: "absolute", left: SAFE, width: W - 2 * SAFE, top: 1250, display: "flex", justifyContent: "center", opacity: o, transform: `translateY(${(1 - o) * 40}px)` }}>
          <div style={{ background: "#fff", borderRadius: 26, padding: "26px 40px", textAlign: "center", boxShadow: "0 24px 60px rgba(0,0,0,0.6)" }}>
            <div style={{ fontWeight: 900, fontSize: 58, color: "#111", lineHeight: 1.2 }}>전체 이야기 6분</div>
            <div style={{ fontWeight: 900, fontSize: 52, color: "#e02424", lineHeight: 1.2 }}>▼ 아래 관련 영상</div>
          </div></div>); })()}
      {cta ? <CommentCTA f={f} at={at(cur)} lang={P.lang} out={out} /> : null}
      <Captions tm={tm} />
      {P.audio ? <Audio src={staticFile(P.audio)} /> : null}
    </AbsoluteFill>
  );
};
export const E20270129seamonster = mk(A, ["배도 아니고", "비행기도", "아니다"], { 1: ["재현 그림", GOLD], 2: ["92m · 엔진 10개", RED], 3: ["카스피해의 괴물", RED], 4: ["물 위 5~10m", ICE], 5: ["공기 방석", ICE], 6: ["544톤", RED], 7: ["1980년", RED], 8: ["인양 실패", GOLD] }, [7], "ekrano-sat");
export const E20270130reactorplane = mk(B, ["비행기 안에", "켜진 원자로가", "있다"], { 1: ["1955년 · 미국", GOLD], 2: ["착륙 없는 폭격기", ICE], 3: ["방사선", RED], 4: ["납 조종실 12톤", GOLD], 5: ["늘 따라붙는 호위기", ICE], 6: ["상상 장면", GOLD], 7: ["47번 비행", RED], 8: ["기름으로 날았다", ICE], 9: ["1961년 · 취소", GOLD] });
export const E20270131mach1car = mk(C, ["소리보다", "빨랐는데", "기록은 무효?"], { 1: ["전투기 엔진 2개", ICE], 2: ["1초에 18리터", RED], 3: ["1997년 · 네바다", GOLD], 4: ["기록 무효", RED], 5: ["1시간 안에 왕복", ICE], 6: ["1분 지각", RED], 7: ["시속 1,228km", RED], 8: ["16km 밖 마을", GOLD] }, [7]);
export const ThumbSeamonster = thumb("ekrano-face", 420, ["배도 비행기도", "아니다", "바다 위 100미터 괴물"], ["NOT A SHIP", "NOT A PLANE", "the Caspian Sea Monster"]);
export const ThumbReactorplane = thumb("nuke-tail", 640, ["원자로를 싣고", "날았다", "1955년 실제 비행"], ["IT FLEW WITH", "A REACTOR", "real flights, 1955"]);
export const ThumbMach1car = thumb("car-boom", 300, ["소리보다", "빠른 자동차", "그런데 기록은 무효?"], ["FASTER", "THAN SOUND", "but it didn't count?"]);
