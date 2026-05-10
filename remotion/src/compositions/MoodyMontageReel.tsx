import React from "react";
import {
  AbsoluteFill,
  OffthreadVideo,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { fonts } from "../theme";

// Middle section only — no hook card, no CTA.
// Rendered at 1080 x MIDDLE_HEIGHT, then Python stacks PIL top/bottom around it.
const MIDDLE_WIDTH = 1080;

export interface MoodyMontageProps extends Record<string, unknown> {
  data: {
    quote_text: string;
    pnl_amount: number;
    clip_paths: string[];
    beat_cut_frames: number[];
  };
}

export const MoodyMontageReel: React.FC<MoodyMontageProps> = ({ data }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames, height } = useVideoConfig();

  const { quote_text, pnl_amount, clip_paths, beat_cut_frames } = data;

  // Cut points from beats
  const cuts =
    beat_cut_frames && beat_cut_frames.length > 1
      ? beat_cut_frames
      : Array.from(
          { length: Math.ceil(durationInFrames / (fps * 1.5)) + 1 },
          (_, i) => Math.round(i * fps * 1.5)
        );

  // Quote: 40%, 2.5s
  const quoteStart = Math.round(durationInFrames * 0.4);
  const quoteEnd = quoteStart + Math.round(fps * 2.5);
  const quoteOpacity = interpolate(
    frame,
    [quoteStart - 4, quoteStart, quoteEnd - 4, quoteEnd],
    [0, 1, 1, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );

  // P&L: 78%, 1.5s
  const pnlStart = Math.round(durationInFrames * 0.78);
  const pnlEnd = pnlStart + Math.round(fps * 1.5);
  const pnlOpacity = interpolate(
    frame,
    [pnlStart - 3, pnlStart, pnlEnd - 4, pnlEnd],
    [0, 1, 1, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );

  const pnlText =
    pnl_amount >= 0
      ? `+$${pnl_amount.toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`
      : `-$${Math.abs(pnl_amount).toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
  const pnlColor = pnl_amount >= 0 ? "#00FF00" : "#FF3B30";

  const pnlScale =
    frame >= pnlStart
      ? spring({
          frame: frame - pnlStart,
          fps,
          config: { damping: 14, stiffness: 120, mass: 0.5 },
        })
      : 0;

  return (
    <AbsoluteFill
      style={{
        fontFamily: fonts.primary,
        backgroundColor: "#000",
        overflow: "hidden",
      }}
    >
      {/* Beat-synced clips fill the entire frame */}
      {cuts.map((startFrame, idx) => {
        const nextFrame =
          idx + 1 < cuts.length ? cuts[idx + 1] : durationInFrames;
        const segDuration = nextFrame - startFrame;
        if (segDuration <= 0) return null;
        const clipPath = clip_paths[idx % clip_paths.length];
        // Keep offset small — clips are only 3-4s, large offsets cause freezing
        const clipOffset = (idx * 3 + 2) % 10;

        return (
          <Sequence
            key={idx}
            from={startFrame}
            durationInFrames={segDuration}
          >
            <OffthreadVideo
              src={staticFile(clipPath)}
              style={{
                width: MIDDLE_WIDTH,
                height,
                objectFit: "cover",
                filter: "grayscale(100%) contrast(1.1)",
              }}
              volume={0}
              startFrom={clipOffset}
            />
          </Sequence>
        );
      })}

      {/* Quote overlay */}
      {quoteOpacity > 0 && (
        <div
          style={{
            position: "absolute",
            top: 0,
            left: 0,
            width: "100%",
            height: "100%",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            opacity: quoteOpacity,
            padding: "0 50px",
            zIndex: 5,
          }}
        >
          <div
            style={{
              fontSize: 42,
              fontWeight: 600,
              color: "#FFFFFF",
              textAlign: "center",
              textShadow:
                "0 0 25px rgba(0,0,0,0.95), 0 2px 10px rgba(0,0,0,0.9), 0 0 50px rgba(0,0,0,0.7)",
              lineHeight: 1.35,
            }}
          >
            {quote_text}
          </div>
        </div>
      )}

      {/* P&L flash */}
      {pnlOpacity > 0 && (
        <div
          style={{
            position: "absolute",
            top: 0,
            left: 0,
            width: "100%",
            height: "100%",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            opacity: pnlOpacity,
            zIndex: 5,
          }}
        >
          <div
            style={{
              fontSize: 72,
              fontWeight: 800,
              color: pnlColor,
              fontFamily: fonts.mono,
              textShadow: `0 0 35px ${pnlColor}90, 0 0 70px ${pnlColor}50, 0 4px 14px rgba(0,0,0,0.95)`,
              transform: `scale(${interpolate(pnlScale, [0, 1], [0.4, 1])})`,
              letterSpacing: "2px",
            }}
          >
            {pnlText}
          </div>
        </div>
      )}
    </AbsoluteFill>
  );
};
