import React from "react";
import { Img, staticFile } from "remotion";
import { spring, useCurrentFrame, useVideoConfig } from "remotion";
import { colors, fonts, VIDEO_WIDTH } from "../theme";

interface NotificationCardProps {
  botName: string;
  market: string;
  pnl: number;
  winRate: number;
  enterFrame: number;
}

export const NotificationCard: React.FC<NotificationCardProps> = ({
  botName,
  market,
  pnl,
  winRate,
  enterFrame,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const slideProgress = spring({
    frame: frame - enterFrame,
    fps,
    config: { damping: 16, stiffness: 180, mass: 0.6 },
  });

  if (frame < enterFrame) return null;

  const translateY = (1 - slideProgress) * -100;

  return (
    <div
      style={{
        width: VIDEO_WIDTH - 56,
        marginLeft: 28,
        marginRight: 28,
        marginBottom: 12,
        background: "rgba(85, 80, 105, 0.75)",
        backdropFilter: "blur(40px)",
        WebkitBackdropFilter: "blur(40px)",
        borderRadius: 28,
        padding: "18px 22px 20px",
        fontFamily: "-apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Helvetica Neue', sans-serif",
        transform: `translateY(${translateY}px)`,
        opacity: slideProgress,
        boxShadow: "0 4px 30px rgba(0, 0, 0, 0.4), inset 0 1px 0 rgba(255, 255, 255, 0.12)",
        border: "1px solid rgba(255, 255, 255, 0.12)",
      }}
    >
      {/* Top row: app icon + name + time — iOS standard layout */}
      <div
        style={{
          display: "flex",
          alignItems: "center",
          marginBottom: 8,
        }}
      >
        <Img
          src={staticFile("devlogo.png")}
          style={{
            width: 24,
            height: 24,
            borderRadius: 6,
            marginRight: 8,
          }}
        />
        <span
          style={{
            fontSize: 17,
            fontWeight: 500,
            color: "rgba(255, 255, 255, 0.6)",
            flex: 1,
          }}
        >
          Devexana
        </span>
        <span
          style={{
            fontSize: 16,
            color: "rgba(255, 255, 255, 0.35)",
          }}
        >
          now
        </span>
      </div>

      {/* Title — bold, large, white */}
      <div
        style={{
          fontSize: 26,
          fontWeight: 700,
          color: "#FFFFFF",
          lineHeight: 1.2,
          marginBottom: 5,
        }}
      >
        💰 {botName} closed a trade
      </div>

      {/* Body — profit in green, market name */}
      <div
        style={{
          fontSize: 22,
          fontWeight: 600,
          color: colors.greenProfit,
          marginBottom: 4,
          lineHeight: 1.3,
        }}
      >
        +${pnl.toLocaleString()} on "{market}"
      </div>

      {/* Subtitle */}
      <div
        style={{
          fontSize: 18,
          color: "rgba(255, 255, 255, 0.45)",
          lineHeight: 1.3,
        }}
      >
        {winRate}% win rate · Tap to view ›
      </div>
    </div>
  );
};
