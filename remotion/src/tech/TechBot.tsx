// 테크 채널 진행자 "테키" (오리지널 캐릭터): 모니터 얼굴 로봇
// pose: point(오른쪽 위 가리키기) / open(두 팔 벌려 설명) / think(턱 괴기) / wow(놀라 두 팔 위로)
import React from "react";
import { Img, staticFile } from "remotion";

export type Pose = "point" | "open" | "think" | "wow";
const USE3D = true;

export const TechBot: React.FC<{ size: number; pose: Pose; mouth: number; frame: number; talking: boolean; react?: number }> =
  ({ size, pose, mouth, frame, talking, react = 1 }) => {
    // 3D 그림(블렌더로 미리 만든 12장)으로 그림: 자세 x 입 모양
    if (USE3D) {
      const k3 = 1 - Math.min(1, Math.max(0, react));
      const mi = !talking || mouth < 0.15 ? 0 : mouth < 0.45 ? 1 : 2;
      const bob3 = Math.sin(frame / 8) * 5 - k3 * 22;
      const tilt = talking ? Math.sin(frame / 7) * 2.5 : Math.sin(frame / 20) * 1.2;
      return (
        <div style={{ width: size, height: size * 1.2, position: "relative" }}>
          <div style={{ position: "absolute", left: size * 0.2, right: size * 0.2, bottom: size * 0.04, height: size * 0.06, borderRadius: "50%",
            background: "rgba(0,0,0,0.55)", filter: "blur(6px)" }} />
          <Img src={staticFile(`bot/${pose}_${mi}.png`)} style={{ width: size, height: size * 1.2, position: "absolute", left: 0, top: 0,
            transform: `translateY(${bob3}px) rotate(${tilt}deg) scale(${1 + k3 * 0.1}, ${1 - k3 * 0.06})`, transformOrigin: "50% 90%" }} />
        </div>
      );
    }
    const INK = "#0b0b0f", BODY = "#e9eaee", SCREEN = "#101826", GLOW = "#5eead4", ACC = "#fb923c";
    const k = 1 - Math.min(1, Math.max(0, react));
    const bob = Math.sin(frame / 8) * 4 - k * 18;
    const blink = frame % 110 > 104 ? 0.15 : 1;
    const eyeH = pose === "wow" ? 30 : 22;
    const open = talking ? 4 + mouth * 22 : 4;
    const sway = Math.sin(frame / 6) * 6;

    // 팔: [어깨x, 어깨y, 팔꿈치, 손]
    const arms: Record<Pose, [string, string]> = {
      point: [`M60 200 Q30 250 40 300`, `M200 200 Q250 ${150 + sway} 280 ${95 + sway}`],
      open: [`M60 200 Q10 ${215 - sway} -10 ${190 - sway}`, `M200 200 Q250 ${215 + sway} 270 ${190 + sway}`],
      think: [`M60 200 Q30 250 40 300`, `M200 200 Q215 245 165 175`],
      wow: [`M60 200 Q20 ${130 - sway} 10 ${80 - sway}`, `M200 200 Q240 ${130 + sway} 250 ${80 + sway}`],
    };
    const hands: Record<Pose, [number, number][]> = {
      point: [[40, 300], [280, 95 + sway]],
      open: [[-10, 190 - sway], [270, 190 + sway]],
      think: [[40, 300], [165, 175]],
      wow: [[10, 80 - sway], [250, 80 + sway]],
    };
    return (
      <svg width={size} height={size * 1.2} viewBox="-40 -10 340 370" style={{ overflow: "visible" }}>
        <ellipse cx="130" cy="352" rx="90" ry="12" fill="rgba(0,0,0,.6)" />
        <g transform={`translate(0 ${bob}) scale(${1 + k * 0.08}) `}>
          {/* 몸 */}
          <rect x="70" y="190" width="120" height="130" rx="40" fill={BODY} stroke={INK} strokeWidth="6" />
          <rect x="105" y="235" width="50" height="34" rx="10" fill={SCREEN} />
          <circle cx="118" cy="252" r="6" fill={ACC} /><circle cx="142" cy="252" r="6" fill={GLOW} />
          {/* 팔 */}
          {arms[pose].map((d, i) => (
            <g key={i}>
              <path d={d} stroke={INK} strokeWidth="26" strokeLinecap="round" fill="none" />
              <path d={d} stroke={BODY} strokeWidth="14" strokeLinecap="round" fill="none" />
            </g>
          ))}
          {hands[pose].map(([x, y], i) => <circle key={i} cx={x} cy={y} r="17" fill={BODY} stroke={INK} strokeWidth="6" />)}
          {pose === "point" && <path d={`M280 ${95 + sway} l18 -22`} stroke={INK} strokeWidth="12" strokeLinecap="round" />}
          {/* 머리: 모니터 */}
          <line x1="130" y1="22" x2="130" y2="-2" stroke={INK} strokeWidth="6" />
          <circle cx="130" cy="-6" r="11" fill={ACC} stroke={INK} strokeWidth="5" />
          <rect x="30" y="20" width="200" height="160" rx="44" fill={BODY} stroke={INK} strokeWidth="6" />
          <rect x="48" y="38" width="164" height="124" rx="30" fill={SCREEN} />
          {/* 얼굴 */}
          {pose === "think"
            ? <g stroke={GLOW} strokeWidth="8" strokeLinecap="round"><path d="M86 92h28" /><path d="M146 88q14 -12 28 0" fill="none" /></g>
            : <g fill={GLOW}>
                <rect x="88" y={96 - (eyeH * blink) / 2} width="22" height={eyeH * blink} rx="11" />
                <rect x="150" y={96 - (eyeH * blink) / 2} width="22" height={eyeH * blink} rx="11" />
              </g>}
          {talking || pose === "wow"
            ? <ellipse cx="130" cy={132} rx="16" ry={Math.max(4, (pose === "wow" && !talking ? 14 : open) / 2)} fill={GLOW} />
            : <path d="M112 128q18 14 36 0" stroke={GLOW} strokeWidth="7" strokeLinecap="round" fill="none" />}
          <circle cx="76" cy="126" r="8" fill={ACC} opacity=".5" /><circle cx="184" cy="126" r="8" fill={ACC} opacity=".5" />
        </g>
      </svg>
    );
  };
