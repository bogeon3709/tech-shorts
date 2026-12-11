// FilmQA 자체 시험용 (일부러 잘못 만든 화면: 그림이 글자를 반쯤 덮음, 글자가 여백 밖, 글자 위 그림)
import React from "react";
import { AbsoluteFill } from "remotion";
import { Captions, FilmStyle, Timing } from "./kit";
const tm: Timing = { duration: 2, env: [], lines: [{ i: 0, start: 0, end: 2, next: 2, tts: "", words: [{ t0: 0, t1: 2, text: "시험", key: false }] }] };
export const QATest: React.FC = () => (
  <FilmStyle look="marker">
    <AbsoluteFill style={{ background: "#111" }}>
      <svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
        <rect x={500} y={560} width={300} height={80} fill="#3d7bff" />
        <text x={540} y={620} textAnchor="middle" fontSize={60} fill="#fff">겹친글자</text>
        <text x={40} y={900} fontSize={50} fill="#fff">잘린글자</text>
        <text x={540} y={1200} textAnchor="middle" fontSize={60} fill="#fff">덮인글자</text>
        <circle cx={540} cy={1180} r={60} fill="#f00" />
        <rect x={300} y={1400} width={480} height={120} fill="#333" />
        <text x={540} y={1480} textAnchor="middle" fontSize={50} fill="#fff">정상라벨</text>
      </svg>
      <Captions tm={tm} />
    </AbsoluteFill>
  </FilmStyle>
);
