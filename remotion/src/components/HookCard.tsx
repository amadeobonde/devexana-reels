import React from "react";
import { colors, fonts, fontSizes, VIDEO_WIDTH } from "../theme";

interface HookCardProps {
  hookText: string;
  subText?: string | null;
}

export const HookCard: React.FC<HookCardProps> = ({ hookText, subText }) => {
  return (
    <div
      style={{
        width: VIDEO_WIDTH,
        background: colors.whiteCardBg,
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
        padding: "120px 70px 110px",
        fontFamily: fonts.primary,
      }}
    >
      <div
        style={{
          fontSize: fontSizes.hookTitle,
          fontWeight: 700,
          color: colors.hookText,
          textAlign: "center",
          lineHeight: 1.2,
          whiteSpace: "pre-wrap",
        }}
      >
        {hookText}
      </div>
      {subText && (
        <div
          style={{
            fontSize: fontSizes.hookSubtitle,
            color: colors.subtitle,
            textAlign: "center",
            marginTop: 16,
          }}
        >
          {subText}
        </div>
      )}
    </div>
  );
};
