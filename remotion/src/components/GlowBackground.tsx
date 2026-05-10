import React from "react";
import { interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { VIDEO_WIDTH, VIDEO_HEIGHT } from "../theme";

interface GlowBackgroundProps {
  color1?: string;
  color2?: string;
  color3?: string;
}

export const GlowBackground: React.FC<GlowBackgroundProps> = ({
  color1 = "rgba(59, 130, 246, 0.15)",
  color2 = "rgba(167, 139, 250, 0.12)",
  color3 = "rgba(34, 211, 238, 0.08)",
}) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();

  // Slow-moving glow orbs
  const orbit1 = interpolate(frame, [0, durationInFrames], [0, 360], {
    extrapolateRight: "clamp",
  });
  const orbit2 = interpolate(frame, [0, durationInFrames], [120, 480], {
    extrapolateRight: "clamp",
  });

  const x1 = VIDEO_WIDTH / 2 + Math.cos((orbit1 * Math.PI) / 180) * 300;
  const y1 = VIDEO_HEIGHT * 0.3 + Math.sin((orbit1 * Math.PI) / 180) * 200;
  const x2 = VIDEO_WIDTH / 2 + Math.cos((orbit2 * Math.PI) / 180) * 250;
  const y2 = VIDEO_HEIGHT * 0.6 + Math.sin((orbit2 * Math.PI) / 180) * 150;

  return (
    <div
      style={{
        position: "absolute",
        inset: 0,
        overflow: "hidden",
        background: "#050A14",
      }}
    >
      {/* Glow orb 1 */}
      <div
        style={{
          position: "absolute",
          left: x1 - 250,
          top: y1 - 250,
          width: 500,
          height: 500,
          borderRadius: "50%",
          background: `radial-gradient(circle, ${color1} 0%, transparent 70%)`,
          filter: "blur(60px)",
        }}
      />
      {/* Glow orb 2 */}
      <div
        style={{
          position: "absolute",
          left: x2 - 300,
          top: y2 - 300,
          width: 600,
          height: 600,
          borderRadius: "50%",
          background: `radial-gradient(circle, ${color2} 0%, transparent 70%)`,
          filter: "blur(80px)",
        }}
      />
      {/* Subtle top glow */}
      <div
        style={{
          position: "absolute",
          top: -100,
          left: VIDEO_WIDTH / 2 - 400,
          width: 800,
          height: 400,
          borderRadius: "50%",
          background: `radial-gradient(circle, ${color3} 0%, transparent 70%)`,
          filter: "blur(40px)",
        }}
      />
    </div>
  );
};
