import React from "react";
import {
  AbsoluteFill,
  interpolate,
  OffthreadVideo,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { HookCard } from "../components/HookCard";
import { CTABanner } from "../components/CTABanner";
import { colors, fonts, VIDEO_HEIGHT, VIDEO_WIDTH } from "../theme";
import type { VideoReelProps } from "../types";

export const VideoReel: React.FC<VideoReelProps> = ({ data }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();

  const fadeOut = interpolate(
    frame,
    [durationInFrames - 15, durationInFrames],
    [1, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );

  const clipPath = data.clip_path ? staticFile(data.clip_path) : null;

  return (
    <AbsoluteFill
      style={{
        background: colors.bg,
        fontFamily: fonts.primary,
        opacity: fadeOut,
      }}
    >
      {/* Video clip background */}
      {clipPath && (
        <AbsoluteFill>
          <OffthreadVideo
            src={clipPath}
            style={{
              width: VIDEO_WIDTH,
              height: VIDEO_HEIGHT,
              objectFit: "cover",
            }}
          />
        </AbsoluteFill>
      )}

      {/* Dark overlay for text readability */}
      <AbsoluteFill
        style={{
          background: "rgba(0, 0, 0, 0.4)",
        }}
      />

      {/* Hook card at top */}
      <div style={{ position: "absolute", top: 0, left: 0 }}>
        <HookCard hookText={data.hook_text} subText={data.sub_text} />
      </div>

      {/* CTA at bottom */}
      <div
        style={{
          position: "absolute",
          bottom: 20,
          left: 0,
          right: 0,
        }}
      >
        <CTABanner fadeInFrame={54} fadeDuration={12} />
      </div>
    </AbsoluteFill>
  );
};
