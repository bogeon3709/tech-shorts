// 자막·라벨 스타일 세트 (12/11 합의): 편마다 직전 편과 다른 세트를 골라 씀. 색·글꼴 큰 틀(남색 바탕, SANS/MONO, T 색)은 공통.
//   select   — 파란 선택 상자 + 금색 고정폭 라벨 (노이즈캔슬링·OIS 편)
//   marker   — 형광펜 칠 + 흰 알약 라벨
//   terminal — 프롬프트(›) + 민트 괄호 + 깜빡이는 커서 / 코드 주석 라벨
//   pop      — 단어가 튀어 오름 + 굵은 색 밑줄 / 기울어진 색 딱지 라벨
// 쓰는 법: 편 화면 맨 바깥을 <FilmStyle look="terminal"> 로 감싸면 그 안의 Captions·MonoTag 가 그 세트로 그려짐.
// 고르는 법: script.json 의 "style". film.final 이 props.style 로 넘김. 직전 편과 같으면 안 됨 (history/film_styles.md).
import React from "react";
import { useCurrentFrame } from "remotion";

export type Look = "select" | "marker" | "terminal" | "pop";
export const LOOKS: Look[] = ["select", "marker", "terminal", "pop"];
export const LookCtx = React.createContext<Look>("select");
export const FilmStyle: React.FC<{ look?: Look; children: React.ReactNode }> = ({ look = "select", children }) => (
  <LookCtx.Provider value={LOOKS.includes(look) ? look : "select"}>
    <div data-qa-root="1" style={{ position: "absolute", inset: 0 }}>{children}</div>
  </LookCtx.Provider>
);
export const useLook = () => React.useContext(LookCtx);

// 세트별 색 (T 의 큰 틀 안에서 강조색만 다름)
export const ACC: Record<Look, { key: string; tag: string; tagSub: string }> = {
  select: { key: "#3d7bff", tag: "#f2d27a", tagSub: "#e6e8ec" },
  marker: { key: "#ffd84a", tag: "#0b0e14", tagSub: "#4a505c" },
  terminal: { key: "#5cf2c2", tag: "#5cf2c2", tagSub: "#e6e8ec" },
  pop: { key: "#ff6b4a", tag: "#ffffff", tagSub: "#ffe3da" },
};

export const useBlink = (period = 16) => {
  const f = useCurrentFrame();
  return f % period < period * 0.55;
};
