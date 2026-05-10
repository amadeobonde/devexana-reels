import React from "react";
import { interpolate, useCurrentFrame } from "remotion";

interface AnimatedNumberProps {
  value: number;
  startFrame: number;
  duration?: number;
  prefix?: string;
  suffix?: string;
  style?: React.CSSProperties;
  decimals?: number;
}

export const AnimatedNumber: React.FC<AnimatedNumberProps> = ({
  value,
  startFrame,
  duration = 20,
  prefix = "",
  suffix = "",
  style = {},
  decimals = 0,
}) => {
  const frame = useCurrentFrame();

  const progress = interpolate(
    frame,
    [startFrame, startFrame + duration],
    [0, 1],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );

  // Ease out cubic
  const eased = 1 - Math.pow(1 - progress, 3);
  const current = value * eased;
  const display = decimals > 0
    ? current.toFixed(decimals)
    : Math.round(current).toLocaleString();

  return <span style={style}>{prefix}{display}{suffix}</span>;
};
