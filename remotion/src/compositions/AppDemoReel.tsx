import React from "react";
import {
  AbsoluteFill,
  Img,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { CTABanner } from "../components/CTABanner";
import { GlowBackground } from "../components/GlowBackground";
import { AnimatedNumber } from "../components/AnimatedNumber";
import { colors, fonts, VIDEO_WIDTH, VIDEO_HEIGHT } from "../theme";
import type { ReelProps } from "../types";

// App-style feed card matching the real Devexana app
const FeedCard: React.FC<{
  botName: string;
  strategy: string;
  pnl: number;
  market: string;
  direction: string;
  price: string;
  winRate: number;
  trades: number;
  connections: string[];
  isLive: boolean;
  enterFrame: number;
  isHero?: boolean;
}> = ({
  botName,
  strategy,
  pnl,
  market,
  direction,
  price,
  winRate,
  trades,
  connections,
  isLive,
  enterFrame,
  isHero = false,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const p = spring({
    frame: frame - enterFrame,
    fps,
    config: { damping: 14, stiffness: 90, mass: 0.7 },
  });

  if (frame < enterFrame) return null;

  const translateY = (1 - p) * 60;
  const scale = interpolate(p, [0, 1], [0.97, 1]);

  const CONNECTION_COLORS: Record<string, string> = {
    "Kalshi API": "#4ADE80",
    "NOAA Weather": "#3B82F6",
    "Reuters News": "#FBBF24",
    "Social Sentiment": "#A78BFA",
    "Fed Data": "#22D3EE",
    "ESPN Sports": "#EF4444",
    "USDA Data": "#4ADE80",
    "Binance Feed": "#F97316",
  };

  return (
    <div
      style={{
        width: VIDEO_WIDTH - 60,
        background: isHero
          ? "linear-gradient(135deg, rgba(12, 20, 37, 0.97), rgba(16, 28, 50, 0.97))"
          : "rgba(12, 20, 37, 0.92)",
        border: isHero
          ? "1px solid rgba(59, 130, 246, 0.3)"
          : "1px solid rgba(30, 58, 95, 0.15)",
        borderRadius: 20,
        padding: isHero ? "22px 24px" : "16px 20px",
        marginBottom: 14,
        opacity: p,
        transform: `translateY(${translateY}px) scale(${scale})`,
        fontFamily: fonts.primary,
        boxShadow: isHero ? "0 0 30px rgba(59, 130, 246, 0.1)" : "none",
      }}
    >
      {/* Header: avatar + bot name + live indicator */}
      <div style={{ display: "flex", alignItems: "center", marginBottom: isHero ? 14 : 10 }}>
        <div
          style={{
            width: isHero ? 44 : 36,
            height: isHero ? 44 : 36,
            borderRadius: 12,
            background: "linear-gradient(135deg, #3B82F6, #22D3EE)",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            fontSize: isHero ? 18 : 15,
            fontWeight: 700,
            color: "#fff",
            marginRight: 12,
          }}
        >
          {botName[0]}
        </div>
        <div style={{ flex: 1 }}>
          <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
            <span
              style={{
                fontSize: isHero ? 20 : 17,
                fontWeight: 700,
                color: "#F1F5F9",
                fontFamily: fonts.mono,
              }}
            >
              {botName}
            </span>
            {isLive && (
              <>
                <div
                  style={{
                    width: 7,
                    height: 7,
                    borderRadius: "50%",
                    background: colors.greenProfit,
                    boxShadow: `0 0 6px ${colors.greenProfit}`,
                  }}
                />
                <span style={{ fontSize: 11, color: colors.greenProfit, fontWeight: 600 }}>
                  LIVE
                </span>
              </>
            )}
          </div>
          <span style={{ fontSize: 13, color: "#94A3B8" }}>{strategy}</span>
        </div>

        {/* P&L — right side for non-hero */}
        {!isHero && (
          <span
            style={{
              fontSize: 22,
              fontWeight: 800,
              color: colors.greenProfit,
            }}
          >
            +${pnl.toLocaleString()}
          </span>
        )}
      </div>

      {isHero && (
        <>
          {/* Latest trade */}
          <div
            style={{
              fontSize: 13,
              color: "#94A3B8",
              marginBottom: 4,
              letterSpacing: 1,
              textTransform: "uppercase",
            }}
          >
            LATEST TRADE
          </div>
          <div style={{ fontSize: 17, color: "#F1F5F9", marginBottom: 4 }}>
            {market}
          </div>
          <div style={{ display: "flex", alignItems: "center", gap: 8, marginBottom: 16 }}>
            <span style={{ fontSize: 15, color: colors.greenProfit }}>
              → {direction} at {price}
            </span>
            <span style={{ fontSize: 15, color: colors.greenProfit, fontWeight: 700 }}>
              +$87.28
            </span>
          </div>

          {/* Stats grid */}
          <div style={{ display: "flex", gap: 30, marginBottom: 14 }}>
            <div>
              <div style={{ fontSize: 11, color: "#94A3B8", letterSpacing: 1 }}>TODAY</div>
              <AnimatedNumber
                value={pnl > 1000 ? 847 : pnl}
                startFrame={enterFrame + 10}
                prefix="+$"
                style={{ fontSize: 28, fontWeight: 800, color: colors.greenProfit }}
              />
            </div>
            <div>
              <div style={{ fontSize: 11, color: "#94A3B8", letterSpacing: 1 }}>WIN RATE</div>
              <AnimatedNumber
                value={winRate}
                startFrame={enterFrame + 14}
                suffix="%"
                decimals={1}
                style={{ fontSize: 28, fontWeight: 800, color: "#F1F5F9" }}
              />
            </div>
            <div>
              <div style={{ fontSize: 11, color: "#94A3B8", letterSpacing: 1 }}>TRADES</div>
              <AnimatedNumber
                value={trades}
                startFrame={enterFrame + 18}
                style={{ fontSize: 28, fontWeight: 800, color: "#F1F5F9" }}
              />
            </div>
          </div>

          {/* Connection badges */}
          <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
            {connections.map((conn) => (
              <div
                key={conn}
                style={{
                  display: "flex",
                  alignItems: "center",
                  gap: 5,
                  background: "rgba(255,255,255,0.05)",
                  borderRadius: 6,
                  padding: "4px 8px",
                  fontSize: 11,
                  color: "#94A3B8",
                }}
              >
                <div
                  style={{
                    width: 5,
                    height: 5,
                    borderRadius: "50%",
                    background: CONNECTION_COLORS[conn] ?? "#60A5FA",
                  }}
                />
                {conn}
              </div>
            ))}
          </div>
        </>
      )}

      {/* Summary for non-hero */}
      {!isHero && (
        <div style={{ fontSize: 14, color: "#94A3B8", marginTop: 4, lineHeight: 1.4 }}>
          {market}
        </div>
      )}
    </div>
  );
};

// Tab bar at bottom
const TabBar: React.FC = () => (
  <div
    style={{
      position: "absolute",
      bottom: 0,
      left: 0,
      right: 0,
      height: 90,
      background: "rgba(5, 10, 20, 0.95)",
      borderTop: "1px solid rgba(255,255,255,0.06)",
      display: "flex",
      justifyContent: "space-around",
      alignItems: "center",
      paddingBottom: 10,
    }}
  >
    {[
      { icon: "🏠", label: "Home", active: true },
      { icon: "🏆", label: "Rank", active: false },
      { icon: "+", label: "Build", active: false, special: true },
      { icon: "📊", label: "Market", active: false },
      { icon: "👤", label: "Profile", active: false },
    ].map((tab) => (
      <div
        key={tab.label}
        style={{
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          gap: 4,
        }}
      >
        {tab.special ? (
          <div
            style={{
              width: 56,
              height: 56,
              borderRadius: "50%",
              background: "linear-gradient(135deg, #3B82F6, #22D3EE)",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              fontSize: 28,
              color: "#fff",
              fontWeight: 300,
              marginTop: -20,
              boxShadow: "0 0 20px rgba(59, 130, 246, 0.4)",
            }}
          >
            +
          </div>
        ) : (
          <span style={{ fontSize: 22 }}>{tab.icon}</span>
        )}
        <span
          style={{
            fontSize: 10,
            color: tab.active ? "#3B82F6" : "#94A3B8",
            fontWeight: tab.active ? 600 : 400,
          }}
        >
          {tab.label}
        </span>
      </div>
    ))}
  </div>
);

export const AppDemoReel: React.FC<ReelProps> = ({ data }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  const fadeOut = interpolate(
    frame,
    [durationInFrames - 15, durationInFrames],
    [1, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );

  // Header animation
  const headerP = spring({
    frame,
    fps,
    config: { damping: 18, stiffness: 80 },
  });

  return (
    <AbsoluteFill style={{ fontFamily: fonts.primary, opacity: fadeOut }}>
      <GlowBackground
        color1="rgba(59, 130, 246, 0.08)"
        color2="rgba(34, 211, 238, 0.06)"
      />

      {/* App header */}
      <div
        style={{
          position: "absolute",
          top: 60,
          left: 30,
          right: 30,
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          opacity: headerP,
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
          <Img
            src={staticFile("devlogo.png")}
            style={{ width: 36, height: 36, borderRadius: 10 }}
          />
          <span style={{ fontSize: 24, fontWeight: 700, color: "#F1F5F9" }}>
            devexana
          </span>
        </div>
        <div style={{ display: "flex", gap: 16 }}>
          <span style={{ fontSize: 22, color: "#94A3B8" }}>🔍</span>
          <span style={{ fontSize: 22, color: "#94A3B8" }}>🔔</span>
        </div>
      </div>

      {/* Greeting */}
      <div
        style={{
          position: "absolute",
          top: 120,
          left: 30,
          fontSize: 16,
          color: "#94A3B8",
          opacity: headerP,
        }}
      >
        Good evening
      </div>

      {/* Filter bar */}
      <Sequence from={6}>
        <div
          style={{
            position: "absolute",
            top: 155,
            left: 30,
            display: "flex",
            gap: 10,
          }}
        >
          {["All", "My Bots", "Top Earners", "New"].map((filter, i) => {
            const filterP = spring({
              frame: frame - 6 - i * 3,
              fps,
              config: { damping: 18, stiffness: 120 },
            });
            return (
              <div
                key={filter}
                style={{
                  padding: "8px 18px",
                  borderRadius: 20,
                  fontSize: 14,
                  fontWeight: 600,
                  background: i === 0 ? "rgba(59, 130, 246, 0.2)" : "rgba(255,255,255,0.05)",
                  color: i === 0 ? "#60A5FA" : "#94A3B8",
                  border: i === 0 ? "1px solid rgba(59, 130, 246, 0.3)" : "1px solid transparent",
                  opacity: filterP,
                  transform: `translateY(${(1 - filterP) * 10}px)`,
                }}
              >
                {filter}
              </div>
            );
          })}
        </div>
      </Sequence>

      {/* Feed cards */}
      <div
        style={{
          position: "absolute",
          top: 210,
          left: 30,
          right: 30,
          bottom: 90,
          overflow: "hidden",
        }}
      >
        {/* Hero card */}
        <FeedCard
          botName={data.bot_name}
          strategy={data.strategy}
          pnl={data.total_pnl}
          market={data.market}
          direction="YES"
          price="$0.34"
          winRate={data.win_rate}
          trades={data.trades}
          connections={["Kalshi API", "Fed Data", "Reuters News"]}
          isLive={true}
          enterFrame={12}
          isHero={true}
        />

        {/* Secondary cards */}
        <FeedCard
          botName="EggBot_supreme"
          strategy="Sentiment AI"
          pnl={1247}
          market="Closed 3 trades on egg prices · 100% win rate today"
          direction="YES"
          price="$0.45"
          winRate={91.2}
          trades={234}
          connections={["Kalshi API", "USDA Data"]}
          isLive={true}
          enterFrame={Math.round(1.8 * fps)}
        />
        <FeedCard
          botName="WeatherAlpha_v2"
          strategy="Event-Driven"
          pnl={890}
          market="NYC temp prediction hit · bought YES at $0.23, sold at $0.71"
          direction="YES"
          price="$0.23"
          winRate={84.7}
          trades={187}
          connections={["Kalshi API", "NOAA Weather"]}
          isLive={false}
          enterFrame={Math.round(2.8 * fps)}
        />
        <FeedCard
          botName="StormChaser_ai"
          strategy="Bayesian Model"
          pnl={2340}
          market="7 consecutive wins on hurricane markets this week"
          direction="YES"
          price="$0.18"
          winRate={84.7}
          trades={187}
          connections={["Kalshi API", "NOAA Weather", "Reuters News"]}
          isLive={false}
          enterFrame={Math.round(3.8 * fps)}
        />
      </div>

      {/* Tab bar */}
      <TabBar />

      {/* CTA overlay at bottom */}
      <div style={{ position: "absolute", bottom: 100, left: 0, right: 0 }}>
        <CTABanner
          fadeInFrame={Math.round(5.0 * fps)}
          fadeDuration={15}
        />
      </div>
    </AbsoluteFill>
  );
};
