import React from "react";
import { spring, useCurrentFrame, useVideoConfig, interpolate } from "remotion";
import { colors, fonts } from "../theme";
import { AnimatedNumber } from "./AnimatedNumber";

interface ProfitTickerProps {
  botName: string;
  pnl: number;
  winRate: number;
  trades: number;
  strategy: string;
  enterFrame: number;
  connections?: string[];
}

const CONNECTION_COLORS: Record<string, string> = {
  "Kalshi API": "#4ADE80",
  "NOAA Weather": "#3B82F6",
  "Reuters News": "#FBBF24",
  "Social Sentiment": "#A78BFA",
  "Binance Feed": "#F97316",
  "Fed Data": "#22D3EE",
  "ESPN Sports": "#EF4444",
  "Polymarket API": "#60A5FA",
  "USDA Data": "#4ADE80",
  "BLS Data": "#22D3EE",
};

export const ProfitTicker: React.FC<ProfitTickerProps> = ({
  botName,
  pnl,
  winRate,
  trades,
  strategy,
  enterFrame,
  connections = ["Kalshi API", "Fed Data", "Reuters News"],
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const progress = spring({
    frame: frame - enterFrame,
    fps,
    config: { damping: 15, stiffness: 80, mass: 0.8 },
  });

  if (frame < enterFrame) return null;

  const translateY = (1 - progress) * 80;

  return (
    <div
      style={{
        width: 1000,
        background: "linear-gradient(135deg, rgba(12, 20, 37, 0.95), rgba(20, 30, 55, 0.95))",
        border: "1px solid rgba(59, 130, 246, 0.2)",
        borderRadius: 24,
        padding: "24px 30px",
        fontFamily: fonts.primary,
        opacity: progress,
        transform: `translateY(${translateY}px)`,
        boxShadow: "0 0 40px rgba(59, 130, 246, 0.1)",
      }}
    >
      {/* Header */}
      <div style={{ display: "flex", alignItems: "center", marginBottom: 16 }}>
        {/* Bot avatar */}
        <div
          style={{
            width: 48,
            height: 48,
            borderRadius: 14,
            background: "linear-gradient(135deg, #3B82F6, #22D3EE)",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            fontSize: 20,
            fontWeight: 700,
            color: "#fff",
            marginRight: 14,
          }}
        >
          {botName[0]}
        </div>
        <div>
          <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
            <span style={{ fontSize: 22, fontWeight: 700, color: "#F1F5F9" }}>
              {botName}
            </span>
            {/* Live dot */}
            <div
              style={{
                width: 8,
                height: 8,
                borderRadius: "50%",
                background: colors.greenProfit,
                boxShadow: `0 0 8px ${colors.greenProfit}`,
              }}
            />
            <span style={{ fontSize: 13, color: colors.greenProfit, fontWeight: 600 }}>
              LIVE
            </span>
          </div>
          <span style={{ fontSize: 15, color: "#94A3B8" }}>{strategy}</span>
        </div>
      </div>

      {/* Stats row */}
      <div style={{ display: "flex", gap: 40, marginBottom: 16 }}>
        <div>
          <div style={{ fontSize: 13, color: "#94A3B8", marginBottom: 4, letterSpacing: 1 }}>
            TOTAL P&L
          </div>
          <AnimatedNumber
            value={pnl}
            startFrame={enterFrame + 8}
            prefix="+$"
            style={{ fontSize: 36, fontWeight: 800, color: colors.greenProfit }}
          />
        </div>
        <div>
          <div style={{ fontSize: 13, color: "#94A3B8", marginBottom: 4, letterSpacing: 1 }}>
            WIN RATE
          </div>
          <AnimatedNumber
            value={winRate}
            startFrame={enterFrame + 12}
            suffix="%"
            decimals={1}
            style={{ fontSize: 36, fontWeight: 800, color: colors.greenProfit }}
          />
        </div>
        <div>
          <div style={{ fontSize: 13, color: "#94A3B8", marginBottom: 4, letterSpacing: 1 }}>
            TRADES
          </div>
          <AnimatedNumber
            value={trades}
            startFrame={enterFrame + 16}
            style={{ fontSize: 36, fontWeight: 800, color: "#F1F5F9" }}
          />
        </div>
      </div>

      {/* Connection badges */}
      <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
        {connections.map((conn) => (
          <div
            key={conn}
            style={{
              display: "flex",
              alignItems: "center",
              gap: 6,
              background: "rgba(255,255,255,0.06)",
              borderRadius: 8,
              padding: "5px 10px",
              fontSize: 13,
              color: "#94A3B8",
            }}
          >
            <div
              style={{
                width: 6,
                height: 6,
                borderRadius: "50%",
                background: CONNECTION_COLORS[conn] ?? "#60A5FA",
              }}
            />
            {conn}
          </div>
        ))}
      </div>
    </div>
  );
};
