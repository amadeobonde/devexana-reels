import React from "react";
import { Img, staticFile } from "remotion";
import { interpolate, useCurrentFrame } from "remotion";
import { colors, fonts, fontSizes, VIDEO_WIDTH } from "../theme";

interface CTABannerProps {
  /** Frame at which the CTA starts fading in */
  fadeInFrame?: number;
  /** Duration of fade in frames */
  fadeDuration?: number;
}

export const CTABanner: React.FC<CTABannerProps> = ({
  fadeInFrame = 54,
  fadeDuration = 12,
}) => {
  const frame = useCurrentFrame();
  const opacity = interpolate(frame, [fadeInFrame, fadeInFrame + fadeDuration], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <div
      style={{
        width: VIDEO_WIDTH,
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        opacity,
        fontFamily: fonts.primary,
      }}
    >
      <Img
        src={staticFile("devlogo.png")}
        style={{
          width: 100,
          height: 100,
          borderRadius: 20,
        }}
      />
      <div
        style={{
          fontSize: fontSizes.ctaMain,
          fontWeight: 700,
          color: "#FFFFFF",
          marginTop: 15,
        }}
      >
        Build bots today
      </div>
      <div
        style={{
          fontSize: fontSizes.ctaUrl,
          fontWeight: 700,
          color: colors.cta,
          marginTop: 10,
        }}
      >
        devexana.com
      </div>
    </div>
  );
};
