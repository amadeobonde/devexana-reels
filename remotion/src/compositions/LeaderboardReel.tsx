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
import { colors, fonts, VIDEO_WIDTH } from "../theme";
import type { LeaderboardReelProps, LeaderboardEntry } from "../types";

const MEDAL_COLORS: Record<number, string> = {
  1: colors.gold,
  2: colors.silver,
  3: colors.bronze,
};

const GRADIENTS: Record<number, string> = {
  1: "linear-gradient(135deg, #FBBF24, #F59E0B)",
  2: "linear-gradient(135deg, #CBD5E1, #94A3B8)",
  3: "linear-gradient(135deg, #D97706, #B45309)",
};

// Podium view — Olympic-style like the real app
const PodiumView: React.FC<{ entries: LeaderboardEntry[] }> = ({ entries }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const [first, second, third] = [entries[0], entries[1], entries[2]];
  if (!first || !second || !third) return null;

  const crownProgress = spring({
    frame: frame - Math.round(0.8 * fps),
    fps,
    config: { damping: 10, stiffness: 120, mass: 0.5 },
  });

  const renderPodiumBot = (
    entry: LeaderboardEntry,
    size: number,
    delay: number,
    y: number
  ) => {
    const p = spring({
      frame: frame - Math.round(delay * fps),
      fps,
      config: { damping: 14, stiffness: 100, mass: 0.7 },
    });
    const translateY = (1 - p) * 60;
    const gradient = GRADIENTS[entry.rank] ?? "linear-gradient(135deg, #3B82F6, #60A5FA)";
    const medalColor = MEDAL_COLORS[entry.rank] ?? colors.mutedText;

    return (
      <div
        style={{
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          opacity: p,
          transform: `translateY(${translateY + y}px)`,
        }}
      >
        {/* Crown for #1 */}
        {entry.rank === 1 && (
          <div
            style={{
              fontSize: 40,
              opacity: crownProgress,
              transform: `scale(${crownProgress})`,
              marginBottom: 4,
            }}
          >
            👑
          </div>
        )}
        {/* Avatar ring */}
        <div
          style={{
            width: size + 8,
            height: size + 8,
            borderRadius: "50%",
            background: gradient,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            boxShadow: `0 0 20px ${medalColor}40`,
          }}
        >
          <div
            style={{
              width: size,
              height: size,
              borderRadius: "50%",
              background: "linear-gradient(135deg, #1E293B, #334155)",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              fontSize: size * 0.4,
              fontWeight: 700,
              color: "#F1F5F9",
            }}
          >
            {entry.bot_name[0]}
          </div>
        </div>
        <div
          style={{
            fontSize: 16,
            fontWeight: 600,
            color: "#F1F5F9",
            marginTop: 8,
          }}
        >
          {entry.bot_name.length > 12
            ? entry.bot_name.slice(0, 12)
            : entry.bot_name}
        </div>
        <div
          style={{
            fontSize: 22,
            fontWeight: 800,
            color: colors.greenProfit,
            marginTop: 2,
          }}
        >
          +${entry.pnl.toLocaleString()}
        </div>
      </div>
    );
  };

  return (
    <div
      style={{
        display: "flex",
        justifyContent: "center",
        alignItems: "flex-end",
        gap: 30,
        height: 250,
      }}
    >
      {/* #2 — left, shorter */}
      {renderPodiumBot(second, 60, 0.6, 30)}
      {/* #1 — center, tallest */}
      {renderPodiumBot(first, 80, 0.4, 0)}
      {/* #3 — right, shortest */}
      {renderPodiumBot(third, 60, 0.8, 40)}
    </div>
  );
};

// Rank row for bots 4-5
const RankRow: React.FC<{ entry: LeaderboardEntry; enterFrame: number }> = ({
  entry,
  enterFrame,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const p = spring({
    frame: frame - enterFrame,
    fps,
    config: { damping: 14, stiffness: 100, mass: 0.7 },
  });

  if (frame < enterFrame) return null;

  const translateX = (1 - p) * -200;
  const rankLabels: Record<number, string> = {
    4: "#4",
    5: "#5",
  };

  return (
    <div
      style={{
        display: "flex",
        alignItems: "center",
        width: VIDEO_WIDTH - 80,
        height: 80,
        background: "rgba(12, 20, 37, 0.85)",
        border: "1px solid rgba(59, 130, 246, 0.12)",
        borderRadius: 16,
        padding: "0 24px",
        marginBottom: 10,
        transform: `translateX(${translateX}px)`,
        opacity: p,
        fontFamily: fonts.mono,
      }}
    >
      <span
        style={{
          fontSize: 24,
          fontWeight: 700,
          color: colors.mutedText,
          minWidth: 50,
        }}
      >
        {rankLabels[entry.rank] ?? `#${entry.rank}`}
      </span>
      {/* Mini avatar */}
      <div
        style={{
          width: 40,
          height: 40,
          borderRadius: "50%",
          background: "linear-gradient(135deg, #3B82F6, #60A5FA)",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          fontSize: 16,
          fontWeight: 700,
          color: "#fff",
          marginRight: 14,
        }}
      >
        {entry.bot_name[0]}
      </div>
      <div style={{ flex: 1 }}>
        <div style={{ fontSize: 20, fontWeight: 700, color: "#F1F5F9" }}>
          {entry.bot_name}
        </div>
      </div>
      <div style={{ textAlign: "right" }}>
        <div style={{ fontSize: 22, fontWeight: 800, color: colors.greenProfit }}>
          +${entry.pnl.toLocaleString()}
        </div>
        <div style={{ fontSize: 14, color: "#94A3B8" }}>{entry.win_rate}%</div>
      </div>
    </div>
  );
};

export const LeaderboardReel: React.FC<LeaderboardReelProps> = ({ data }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  const fadeOut = interpolate(
    frame,
    [durationInFrames - 15, durationInFrames],
    [1, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );

  const entries = data.entries ?? [];
  const titleProgress = spring({
    frame: frame - 5,
    fps,
    config: { damping: 18, stiffness: 80 },
  });

  return (
    <AbsoluteFill style={{ fontFamily: fonts.primary, opacity: fadeOut }}>
      <GlowBackground
        color1="rgba(251, 191, 36, 0.1)"
        color2="rgba(167, 139, 250, 0.08)"
      />

      {/* Title section */}
      <div
        style={{
          position: "absolute",
          top: 80,
          left: 0,
          right: 0,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          opacity: titleProgress,
          transform: `translateY(${(1 - titleProgress) * 30}px)`,
        }}
      >
        <Img
          src={staticFile("devlogo.png")}
          style={{ width: 72, height: 72, borderRadius: 16 }}
        />
        <div
          style={{
            fontSize: 42,
            fontWeight: 800,
            color: "#F1F5F9",
            marginTop: 16,
            letterSpacing: 2,
          }}
        >
          LEADERBOARD
        </div>
        <div style={{ fontSize: 20, color: "#94A3B8", marginTop: 6 }}>
          March 2026 · ranked by P&L
        </div>
        {/* Filter tabs */}
        <div style={{ display: "flex", gap: 8, marginTop: 16 }}>
          {["Weekly", "Monthly", "All Time"].map((tab, i) => (
            <div
              key={tab}
              style={{
                padding: "8px 20px",
                borderRadius: 20,
                fontSize: 15,
                fontWeight: 600,
                background: i === 0 ? "#3B82F6" : "rgba(255,255,255,0.06)",
                color: i === 0 ? "#fff" : "#94A3B8",
              }}
            >
              {tab}
            </div>
          ))}
        </div>
      </div>

      {/* Podium */}
      <div style={{ position: "absolute", top: 380, left: 0, right: 0 }}>
        {entries.length >= 3 && <PodiumView entries={entries} />}
      </div>

      {/* Rank rows for #4 and #5 */}
      <div
        style={{
          position: "absolute",
          top: 700,
          left: 40,
          right: 40,
        }}
      >
        {entries.slice(3).map((entry, i) => (
          <RankRow
            key={entry.rank}
            entry={entry}
            enterFrame={Math.round((2.0 + i * 0.4) * fps)}
          />
        ))}
      </div>

      {/* Hook text */}
      <Sequence from={Math.round(3.5 * fps)}>
        <div
          style={{
            position: "absolute",
            bottom: 340,
            left: 0,
            right: 0,
            textAlign: "center",
          }}
        >
          <div
            style={{
              fontSize: 30,
              fontWeight: 700,
              color: "#F1F5F9",
              whiteSpace: "pre-wrap",
              lineHeight: 1.3,
            }}
          >
            {data.hook_text}
          </div>
        </div>
      </Sequence>

      {/* CTA */}
      <div style={{ position: "absolute", bottom: 30, left: 0, right: 0 }}>
        <CTABanner
          fadeInFrame={Math.round(4.0 * fps)}
          fadeDuration={15}
        />
      </div>
    </AbsoluteFill>
  );
};
