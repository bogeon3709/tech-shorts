// 채널 꾸미기 이미지: 프로필(800x800), 배너(2560x1440, 가운데 1235x338 이 모든 기기에서 보이는 영역)
import React from "react";
import { AbsoluteFill } from "remotion";
import { TechBot } from "./TechBot";

const SANS = "'Noto Sans CJK KR', 'Noto Sans KR', sans-serif";
const MONO = "'Noto Sans Mono CJK KR', 'DejaVu Sans Mono', monospace";
const BG = "#07090d", GLOW = "#5eead4", ACC = "#fb923c";

const Grid: React.FC<{ step: number }> = ({ step }) => (
  <AbsoluteFill style={{ backgroundImage: `linear-gradient(#1c222b 1px, transparent 1px), linear-gradient(90deg, #1c222b 1px, transparent 1px)`,
    backgroundSize: `${step}px ${step}px`, opacity: 0.55 }} />
);

export const TekiProfile: React.FC = () => (
  <AbsoluteFill style={{ background: `radial-gradient(circle at 50% 45%, #10302c 0%, ${BG} 62%)` }}>
    <Grid step={80} />
    {/* 원형으로 잘려도 얼굴·안테나가 모두 원 안에 들어오게 (머리 폭 520px, 가운데) */}
    <div style={{ position: "absolute", left: 400 - 260 - 182, top: 122 }}>
      <TechBot size={884} pose="think" mouth={0} frame={20} talking={false} />
    </div>
  </AbsoluteFill>
);

export const TekiBanner: React.FC = () => (
  <AbsoluteFill style={{ background: `radial-gradient(ellipse at 50% 50%, #0f2a27 0%, ${BG} 60%)` }}>
    <Grid step={96} />
    <div style={{ position: "absolute", left: 1280 - 617, top: 720 - 169, width: 1235, height: 338, display: "flex", alignItems: "center", gap: 46 }}>
      <div style={{ width: 300, height: 338, position: "relative", overflow: "visible" }}>
        <div style={{ position: "absolute", left: -40, top: -26 }}>
          <TechBot size={330} pose="point" mouth={0} frame={20} talking={false} />
        </div>
      </div>
      <div>
        <div style={{ fontFamily: MONO, fontSize: 34, letterSpacing: 8, color: GLOW }}>TECH TEARDOWN · 40s</div>
        <div style={{ fontFamily: SANS, fontWeight: 900, fontSize: 118, color: "#f5f5f7", letterSpacing: -3, lineHeight: 1.1 }}>
          테키의 <span style={{ color: ACC }}>테크해부</span>
        </div>
        <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: 40, color: "#9a9aa6", marginTop: 10 }}>최신 기기·AI, 40초 만에 속까지 뜯어보기</div>
      </div>
    </div>
  </AbsoluteFill>
);
