import React from "react";
import { spring, useCurrentFrame, useVideoConfig } from "remotion";
import { colors, fonts, fontSizes } from "../theme";

interface IMessageBubbleProps {
  text: string;
  side: "blue" | "gray";
  /** Frame at which this bubble appears */
  enterFrame: number;
}

export const IMessageBubble: React.FC<IMessageBubbleProps> = ({
  text,
  side,
  enterFrame,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const progress = spring({
    frame: frame - enterFrame,
    fps,
    config: { damping: 14, stiffness: 150, mass: 0.6 },
  });

  if (frame < enterFrame) return null;

  const isBlue = side === "blue";
  const scale = progress;
  const opacity = progress;

  return (
    <div
      style={{
        display: "flex",
        justifyContent: isBlue ? "flex-end" : "flex-start",
        marginBottom: 6,
        paddingLeft: isBlue ? 0 : 16,
        paddingRight: isBlue ? 16 : 0,
        maxWidth: "78%",
        marginLeft: isBlue ? "auto" : 0,
        marginRight: isBlue ? 0 : "auto",
        opacity,
        transform: `scale(${scale})`,
        transformOrigin: isBlue ? "bottom right" : "bottom left",
      }}
    >
      <div
        style={{
          padding: "11px 16px",
          borderRadius: 20,
          fontSize: fontSizes.iMsgBubble,
          lineHeight: 1.35,
          fontFamily: fonts.primary,
          background: isBlue ? colors.iMessageBlue : colors.iMessageGray,
          color: "#FFFFFF",
          borderBottomRightRadius: isBlue ? 6 : 20,
          borderBottomLeftRadius: isBlue ? 20 : 6,
          wordWrap: "break-word",
          maxWidth: "100%",
        }}
      >
        {text}
      </div>
    </div>
  );
};
