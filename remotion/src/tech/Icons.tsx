// 움직이는 강조 아이콘 (직접 그린 SVG, 선이 그려지며 등장): 장면의 "icon" 값으로 사용
import React from "react";
import { interpolate, spring } from "remotion";

const PATHS: Record<string, string[]> = {
  check: ["M30 62 L52 84 L92 38"],
  wifi: ["M20 50 Q60 15 100 50", "M34 64 Q60 40 86 64", "M48 78 Q60 68 72 78", "M60 92 L60 92.1"],
  lock: ["M36 56 L84 56 L84 98 L36 98 Z", "M44 56 L44 42 Q60 20 76 42 L76 56"],
  bolt: ["M66 18 L36 64 L58 64 L50 102 L84 52 L62 52 Z"],
  heart: ["M60 98 L24 62 Q10 40 32 28 Q50 20 60 40 Q70 20 88 28 Q110 40 96 62 Z"],
  signal: ["M30 96 L30 80", "M50 96 L50 64", "M70 96 L70 46", "M90 96 L90 28"],
  thermo: ["M52 24 L52 72 Q40 80 46 94 Q60 108 74 94 Q80 80 68 72 L68 24 Q60 14 52 24 Z"],
  clock: ["M60 20 A40 40 0 1 1 59.9 20", "M60 36 L60 60 L78 72"],
  x: ["M36 36 L84 84", "M84 36 L36 84"],
  arrow: ["M24 60 L92 60", "M70 38 L92 60 L70 82"],
};
const COL: Record<string, string> = { check: "#4ade80", x: "#ff5a5a", bolt: "#facc15", heart: "#f472b6", thermo: "#fb923c" };

export const AnimIcon: React.FC<{ name: string; f: number; fps: number; at?: number; x?: number; y?: number; size?: number }> =
  ({ name, f, fps, at = 6, x = 790, y = 360, size = 170 }) => {
    const paths = PATHS[name];
    if (!paths) return null;
    const c = COL[name] || "#5eead4";
    const pop = spring({ frame: f - at, fps, config: { damping: 11, stiffness: 160 } });
    const draw = interpolate(f, [at + 2, at + 18], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    const bob = Math.sin((f - at) / 9) * 6;
    return (
      <div style={{ position: "absolute", left: x, top: y + bob, width: size, height: size, transform: `scale(${pop})`, pointerEvents: "none",
        borderRadius: size / 2, background: "rgba(8,10,16,0.75)", boxShadow: `0 0 40px ${c}88, inset 0 0 0 4px ${c}` }}>
        <svg viewBox="0 0 120 120" width={size} height={size} style={{ pointerEvents: "none" }}>
          {paths.map((d, i) => (
            <path key={i} d={d} fill="none" stroke={c} strokeWidth={9} strokeLinecap="round" strokeLinejoin="round"
              pathLength={1} strokeDasharray={1} strokeDashoffset={1 - Math.min(1, Math.max(0, draw * paths.length - i * 0.6))} />
          ))}
        </svg>
      </div>
    );
  };
export const ICONS = Object.keys(PATHS);
