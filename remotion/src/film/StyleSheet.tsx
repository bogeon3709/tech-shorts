// 자막·라벨 스타일 세트 4종 한눈에 보기 (확인용 정지 화면). npx remotion still src/index.ts FilmStyles out.png
import React from "react";
import { AbsoluteFill } from "remotion";
import { Backdrop, Captions, FilmStyle, Look, LOOKS, MONO, MonoTag, T, Timing, W } from "./kit";

const words = ["칩", "바닥엔", "*전극이", "촘촘히", "깔려", "있습니다."];
const fake: Timing = {
  duration: 3,
  env: [],
  lines: [{ i: 0, start: 0, end: 3, next: 3, tts: "", words: words.map((w, k) => ({ t0: k * 0.18, t1: k === words.length - 1 ? 3 : (k + 1) * 0.18, text: w.replace("*", ""), key: w.startsWith("*") })) }],
};
const NAMES: Record<Look, string> = { select: "select · 선택 상자", marker: "marker · 형광펜", terminal: "terminal · 터미널", pop: "pop · 튀어 오름" };

export const FilmStyles: React.FC = () => (
  <AbsoluteFill style={{ background: T.bg }}>
    {LOOKS.map((lk, k) => (
      <div key={lk} style={{ position: "absolute", left: 0, top: k * 480, width: W, height: 480, overflow: "hidden", borderBottom: "2px solid #ffffff22" }}>
        <div style={{ position: "absolute", inset: 0 }}><Backdrop hue={["#1b2a4a", "#2a2416", "#14283a", "#3a1a2a"][k]} /></div>
        <FilmStyle look={lk}>
          <div style={{ position: "absolute", left: 0, top: -110, width: W, height: 1920 }}>
            <Captions tm={fake} top={150} size={66} />
            <MonoTag ax={330} ay={470} x={520} y={330} text="MEA" sub="전극이 깔린 칩" on={1} />
          </div>
        </FilmStyle>
        <div style={{ position: "absolute", left: 30, top: 410, fontFamily: MONO, fontSize: 30, color: "#ffffffaa" }}>{k + 1}. {NAMES[lk]}</div>
      </div>
    ))}
  </AbsoluteFill>
);
