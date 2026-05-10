import React from "react";
import {
  AbsoluteFill,
  Easing,
  Img,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { CTABanner } from "../components/CTABanner";
import { NotificationCard } from "../components/NotificationCard";
import { colors, fonts, VIDEO_WIDTH, VIDEO_HEIGHT } from "../theme";
import type { NotificationReelProps } from "../types";

// iOS lock screen wallpaper — vivid gradient with organic color blobs
const LockScreenWallpaper: React.FC = () => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();

  const drift = interpolate(frame, [0, durationInFrames], [0, 50], {
    extrapolateRight: "clamp",
  });

  return (
    <AbsoluteFill>
      {/* Rich base gradient — deep indigo to midnight */}
      <div
        style={{
          position: "absolute",
          inset: 0,
          background: "linear-gradient(160deg, #1a0533 0%, #0c1445 35%, #061230 55%, #150a30 80%, #0a0520 100%)",
        }}
      />
      {/* Large vivid purple blob — top left */}
      <div
        style={{
          position: "absolute",
          left: -50 + drift * 0.6,
          top: 150 - drift * 0.3,
          width: 700,
          height: 700,
          borderRadius: "50%",
          background: "radial-gradient(circle, rgba(140, 50, 220, 0.35) 0%, rgba(80, 30, 160, 0.15) 40%, transparent 65%)",
          filter: "blur(70px)",
        }}
      />
      {/* Deep blue blob — center right */}
      <div
        style={{
          position: "absolute",
          right: -100 - drift * 0.4,
          top: 600 + drift * 0.3,
          width: 650,
          height: 650,
          borderRadius: "50%",
          background: "radial-gradient(circle, rgba(30, 80, 200, 0.3) 0%, rgba(20, 50, 150, 0.12) 45%, transparent 65%)",
          filter: "blur(65px)",
        }}
      />
      {/* Warm accent blob — bottom */}
      <div
        style={{
          position: "absolute",
          left: 150,
          top: 1200 - drift * 0.5,
          width: 800,
          height: 500,
          borderRadius: "50%",
          background: "radial-gradient(circle, rgba(180, 60, 120, 0.2) 0%, rgba(100, 30, 80, 0.08) 50%, transparent 65%)",
          filter: "blur(80px)",
        }}
      />
      {/* Subtle teal highlight — mid */}
      <div
        style={{
          position: "absolute",
          left: 400 + drift * 0.3,
          top: 900,
          width: 400,
          height: 400,
          borderRadius: "50%",
          background: "radial-gradient(circle, rgba(30, 180, 200, 0.12) 0%, transparent 60%)",
          filter: "blur(60px)",
        }}
      />
    </AbsoluteFill>
  );
};

// iOS lock screen clock — large, bold, real iOS 18 style
const LockScreenClock: React.FC<{ enterFrame?: number }> = ({ enterFrame = 0 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const progress = spring({
    frame: frame - enterFrame,
    fps,
    config: { damping: 20, stiffness: 60, mass: 0.8 },
  });

  return (
    <div
      style={{
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        opacity: progress,
        transform: `scale(${0.92 + progress * 0.08})`,
      }}
    >
      <div
        style={{
          fontSize: 150,
          fontWeight: 700,
          color: "#FFFFFF",
          letterSpacing: 2,
          fontFamily: "-apple-system, 'SF Pro Display', 'Helvetica Neue', sans-serif",
          lineHeight: 1,
          textShadow: "0 0 40px rgba(255, 255, 255, 0.08)",
        }}
      >
        9:41
      </div>
      <div
        style={{
          fontSize: 28,
          fontWeight: 500,
          color: "rgba(255, 255, 255, 0.75)",
          marginTop: 10,
          letterSpacing: 1,
        }}
      >
        Thursday, March 20
      </div>
    </div>
  );
};

// iOS status bar
const StatusBar: React.FC = () => (
  <div
    style={{
      position: "absolute",
      top: 0,
      left: 0,
      right: 0,
      display: "flex",
      justifyContent: "space-between",
      alignItems: "center",
      padding: "16px 32px 0",
      fontFamily: "-apple-system, 'SF Pro Display', sans-serif",
    }}
  >
    {/* Dynamic Island */}
    <div style={{ width: 120 }} />
    <div
      style={{
        width: 160,
        height: 38,
        borderRadius: 20,
        background: "#000000",
        margin: "0 auto",
      }}
    />
    <div
      style={{
        display: "flex",
        gap: 6,
        alignItems: "center",
        fontSize: 16,
        fontWeight: 600,
        color: "#FFFFFF",
      }}
    >
      <span style={{ fontSize: 14 }}>5G</span>
      {/* Battery icon */}
      <div
        style={{
          width: 28,
          height: 13,
          borderRadius: 4,
          border: "1.5px solid rgba(255,255,255,0.5)",
          position: "relative",
          display: "flex",
          alignItems: "center",
          padding: 1.5,
        }}
      >
        <div
          style={{
            width: "80%",
            height: "100%",
            borderRadius: 2,
            background: colors.greenProfit,
          }}
        />
      </div>
    </div>
  </div>
);

// iOS home indicator bar
const HomeIndicator: React.FC = () => (
  <div
    style={{
      position: "absolute",
      bottom: 12,
      left: 0,
      right: 0,
      display: "flex",
      justifyContent: "center",
    }}
  >
    <div
      style={{
        width: 160,
        height: 5,
        borderRadius: 3,
        background: "rgba(255, 255, 255, 0.25)",
      }}
    />
  </div>
);

// Flashlight and camera buttons at bottom of lock screen
const LockScreenButtons: React.FC<{ opacity: number }> = ({ opacity }) => (
  <div
    style={{
      position: "absolute",
      bottom: 40,
      left: 0,
      right: 0,
      display: "flex",
      justifyContent: "space-between",
      padding: "0 60px",
      opacity,
    }}
  >
    {["🔦", "📷"].map((icon) => (
      <div
        key={icon}
        style={{
          width: 56,
          height: 56,
          borderRadius: "50%",
          background: "rgba(255, 255, 255, 0.08)",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          fontSize: 24,
          border: "1px solid rgba(255, 255, 255, 0.06)",
        }}
      >
        {icon}
      </div>
    ))}
  </div>
);

export const NotificationReel: React.FC<NotificationReelProps> = ({ data }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  const fadeOut = interpolate(
    frame,
    [durationInFrames - 15, durationInFrames],
    [1, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );

  // Clock pushes up as notifications stack
  const notif1Frame = Math.round(1.2 * fps);
  const notif2Frame = Math.round(2.8 * fps);
  const notif3Frame = Math.round(4.2 * fps);
  const notif4Frame = Math.round(5.5 * fps);

  const clockPushUp = interpolate(
    frame,
    [notif1Frame, notif1Frame + 15, notif3Frame, notif3Frame + 15],
    [0, -30, -30, -80],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );

  // Second/third/fourth notification markets
  const markets2 = [
    "Bitcoin $100K", "March Madness Champion", "Egg Prices April",
    "CPI Print Under 3%", "Lakers Playoff Seed",
  ];
  const markets3 = [
    "Fed Rate Cut", "NBA MVP 2026", "Government Shutdown",
    "S&P 500 ATH", "NFL Draft Pick #1",
  ];
  const markets4 = [
    "Recession by Q4 2026", "NVIDIA Earnings Beat", "Hurricane Florida",
    "Snow Chicago April", "Champions League Winner",
  ];

  const market2 = markets2[data.total_pnl % markets2.length];
  const market3 = markets3[data.trades % markets3.length];
  const market4 = markets4[(data.total_pnl + data.trades) % markets4.length];

  const pnl2 = 300 + (data.total_pnl % 2500);
  const pnl3 = 150 + (data.trades % 1800);
  const pnl4 = 80 + (data.total_pnl % 900);

  // Bottom buttons fade out as CTA fades in
  const buttonsOpacity = interpolate(
    frame,
    [durationInFrames * 0.6, durationInFrames * 0.7],
    [0.6, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );

  return (
    <AbsoluteFill style={{ fontFamily: fonts.primary, opacity: fadeOut }}>
      {/* iOS wallpaper background */}
      <LockScreenWallpaper />

      {/* Status bar */}
      <StatusBar />

      {/* Clock — centered, pushes up as notifications arrive */}
      <div
        style={{
          position: "absolute",
          top: 120 + clockPushUp,
          left: 0,
          right: 0,
          display: "flex",
          justifyContent: "center",
        }}
      >
        <LockScreenClock enterFrame={3} />
      </div>

      {/* Hook text below clock */}
      <Sequence from={8}>
        {(() => {
          const hookP = spring({
            frame: frame - 8,
            fps,
            config: { damping: 18, stiffness: 80 },
          });
          return (
            <div
              style={{
                position: "absolute",
                top: 330 + clockPushUp,
                left: 40,
                right: 40,
                textAlign: "center",
                opacity: hookP,
                transform: `translateY(${(1 - hookP) * 20}px)`,
              }}
            >
              <div
                style={{
                  fontSize: 40,
                  fontWeight: 700,
                  color: "#FFFFFF",
                  lineHeight: 1.25,
                  whiteSpace: "pre-wrap",
                  textShadow: "0 2px 20px rgba(0,0,0,0.5)",
                }}
              >
                {data.hook_text}
              </div>
              {data.sub_text && (
                <div
                  style={{
                    fontSize: 24,
                    color: "rgba(255, 255, 255, 0.6)",
                    marginTop: 8,
                  }}
                >
                  {data.sub_text}
                </div>
              )}
            </div>
          );
        })()}
      </Sequence>

      {/* Notification stack — slides in from top, fills the screen */}
      <div
        style={{
          position: "absolute",
          top: 580,
          left: 0,
          right: 0,
        }}
      >
        <NotificationCard
          botName={data.bot_name}
          market={data.market}
          pnl={data.total_pnl}
          winRate={data.win_rate}
          enterFrame={notif1Frame}
        />
        <NotificationCard
          botName={data.bot_name}
          market={market2}
          pnl={pnl2}
          winRate={data.win_rate}
          enterFrame={notif2Frame}
        />
        <NotificationCard
          botName={data.bot_name}
          market={market3}
          pnl={pnl3}
          winRate={data.win_rate}
          enterFrame={notif3Frame}
        />
        <NotificationCard
          botName={data.bot_name}
          market={market4}
          pnl={pnl4}
          winRate={data.win_rate}
          enterFrame={notif4Frame}
        />
      </div>

      {/* Lock screen bottom buttons */}
      <LockScreenButtons opacity={buttonsOpacity} />

      {/* Home indicator */}
      <HomeIndicator />

      {/* CTA overlay */}
      <div style={{ position: "absolute", bottom: 40, left: 0, right: 0 }}>
        <CTABanner
          fadeInFrame={Math.round(durationInFrames * 0.72)}
          fadeDuration={18}
        />
      </div>
    </AbsoluteFill>
  );
};
