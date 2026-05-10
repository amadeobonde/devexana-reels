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
import { HookCard } from "../components/HookCard";
import { CTABanner } from "../components/CTABanner";
import { ProfitTicker } from "../components/ProfitTicker";
import { GlowBackground } from "../components/GlowBackground";
import { colors, fonts, VIDEO_HEIGHT, VIDEO_WIDTH } from "../theme";
import type { MemeReelProps } from "../types";

export const MemeReel: React.FC<MemeReelProps> = ({ data }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  // Hook card slides down from top
  const hookSlide = spring({
    frame,
    fps,
    config: { damping: 18, stiffness: 80, mass: 0.6 },
  });
  const hookY = interpolate(hookSlide, [0, 1], [-400, 0]);

  // Meme image — spring scale + fade
  const memeProgress = spring({
    frame: frame - 24,
    fps,
    config: { damping: 12, stiffness: 100, mass: 0.8 },
  });
  const memeScale = interpolate(memeProgress, [0, 1], [0.85, 1]);

  // Ken Burns slow zoom on meme
  const kenBurns = interpolate(frame, [24, durationInFrames], [1.0, 1.04], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  // Fade out at end
  const fadeOut = interpolate(
    frame,
    [durationInFrames - 15, durationInFrames],
    [1, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );

  const memeImagePath = data.meme_image_path
    ? staticFile(data.meme_image_path)
    : null;

  return (
    <AbsoluteFill style={{ fontFamily: fonts.primary, opacity: fadeOut }}>
      <GlowBackground
        color1="rgba(167, 139, 250, 0.12)"
        color2="rgba(59, 130, 246, 0.1)"
      />

      {/* Hook card — slides from top */}
      <div
        style={{
          position: "absolute",
          top: 0,
          left: 0,
          transform: `translateY(${hookY}px)`,
        }}
      >
        <HookCard hookText={data.hook_text} subText={data.sub_text} />
      </div>

      {/* Meme image — springs in with Ken Burns zoom */}
      <Sequence from={18}>
        <div
          style={{
            position: "absolute",
            top: 380,
            left: 0,
            right: 0,
            bottom: 420,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            overflow: "hidden",
          }}
        >
          {memeImagePath ? (
            <Img
              src={memeImagePath}
              style={{
                maxWidth: VIDEO_WIDTH - 40,
                maxHeight: VIDEO_HEIGHT - 820,
                objectFit: "contain",
                opacity: memeProgress,
                transform: `scale(${memeScale * kenBurns})`,
                borderRadius: 16,
              }}
            />
          ) : (
            <div
              style={{
                width: VIDEO_WIDTH - 120,
                opacity: memeProgress,
                transform: `scale(${memeScale})`,
                background: "linear-gradient(135deg, rgba(40, 35, 60, 1), rgba(55, 45, 80, 1))",
                borderRadius: 24,
                border: `2px solid ${colors.purpleAccent}`,
                padding: "60px 40px",
                display: "flex",
                flexDirection: "column",
                justifyContent: "space-between",
                minHeight: 450,
                boxShadow: `0 0 60px rgba(167, 139, 250, 0.15)`,
              }}
            >
              <div
                style={{ fontSize: 42, fontWeight: 700, color: "#FFFFFF", textAlign: "center" }}
              >
                {data.meme_top}
              </div>
              <div
                style={{ fontSize: 42, fontWeight: 700, color: colors.greenProfit, textAlign: "center" }}
              >
                {data.meme_bottom}
              </div>
            </div>
          )}
        </div>
      </Sequence>

      {/* Stats ticker — slides up from bottom */}
      <Sequence from={Math.round(fps * 1.5)}>
        <div
          style={{
            position: "absolute",
            bottom: 320,
            left: 40,
            right: 40,
          }}
        >
          <ProfitTicker
            botName={data.bot_name}
            pnl={data.total_pnl}
            winRate={data.win_rate}
            trades={data.trades}
            strategy={data.strategy}
            enterFrame={0}
          />
        </div>
      </Sequence>

      {/* CTA at bottom */}
      <div style={{ position: "absolute", bottom: 20, left: 0, right: 0 }}>
        <CTABanner fadeInFrame={Math.round(fps * 3)} fadeDuration={15} />
      </div>
    </AbsoluteFill>
  );
};
