import React from "react";
import {
  AbsoluteFill,
  Easing,
  Img,
  interpolate,
  Sequence,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { colors, fonts, VIDEO_WIDTH, VIDEO_HEIGHT } from "../theme";
import type { ReelProps } from "../types";

// ── Shorthand clamp interpolate ──
const ci = (
  frame: number,
  input: [number, number],
  output: [number, number],
  easing?: (t: number) => number
) =>
  interpolate(frame, input, output, {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing,
  });

// ── WORD — punches in with scale + slight Y shift ──
const Word: React.FC<{
  children: React.ReactNode;
  enterAt: number;
  exitAt?: number;
  size?: number;
  color?: string;
  weight?: number;
  y?: number;
}> = ({ children, enterAt, exitAt, size = 96, color = "#FFFFFF", weight = 800, y = 0 }) => {
  const frame = useCurrentFrame();
  if (frame < enterAt) return null;
  if (exitAt !== undefined && frame >= exitAt) return null;
  const age = frame - enterAt;
  const scale = ci(age, [0, 4], [1.15, 1.0], Easing.out(Easing.cubic));
  const opacity = ci(age, [0, 2], [0, 1]);
  const slideY = ci(age, [0, 4], [12, 0], Easing.out(Easing.cubic));

  return (
    <div
      style={{
        position: "absolute",
        left: 0, right: 0,
        top: `calc(50% + ${y}px)`,
        transform: `translateY(calc(-50% + ${slideY}px)) scale(${scale})`,
        fontSize: size, fontWeight: weight, color,
        fontFamily: fonts.primary, textAlign: "center",
        opacity, lineHeight: 1.1, letterSpacing: -2, padding: "0 50px",
      }}
    >
      {children}
    </div>
  );
};

// ── FULL-BLEED SCREENSHOT with continuous slow zoom ──
const FullBleedShot: React.FC<{
  src: string;
  startScale?: number;
  endScale?: number;
}> = ({ src, startScale = 0.88, endScale = 0.96 }) => {
  const frame = useCurrentFrame();
  const { durationInFrames: dur } = useVideoConfig();
  const scale = ci(frame, [0, dur], [startScale, endScale], Easing.out(Easing.quad));
  const fadeIn = ci(frame, [0, 6], [0, 1]);
  const fadeOut = ci(frame, [dur - 6, dur], [1, 0]);

  return (
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", opacity: fadeIn * fadeOut }}>
      <Img
        src={staticFile(src)}
        style={{
          width: VIDEO_WIDTH * scale,
          height: "auto",
          maxHeight: VIDEO_HEIGHT * 1.1,
          objectFit: "contain",
        }}
      />
    </AbsoluteFill>
  );
};

// ── OVERLAY TEXT with dark pill ──
const Overlay: React.FC<{
  text: string;
  subtext?: string;
  position: "top" | "bottom";
  color?: string;
  enterDelay?: number;
}> = ({ text, subtext, position, color = "#FFFFFF", enterDelay = 6 }) => {
  const frame = useCurrentFrame();
  if (frame < enterDelay) return null;
  const age = frame - enterDelay;
  const scale = ci(age, [0, 4], [1.08, 1.0], Easing.out(Easing.cubic));
  const opacity = ci(age, [0, 3], [0, 1]);
  const posStyle = position === "top" ? { top: 60 } : { bottom: 80 };

  return (
    <div style={{ position: "absolute", left: 0, right: 0, ...posStyle, textAlign: "center", transform: `scale(${scale})`, opacity, padding: "0 30px" }}>
      <div style={{ display: "inline-block", background: "rgba(0, 0, 0, 0.65)", borderRadius: 20, padding: "14px 36px", backdropFilter: "blur(20px)" }}>
        <div style={{ fontSize: 56, fontWeight: 800, color, fontFamily: fonts.primary, letterSpacing: -1, lineHeight: 1.1 }}>
          {text}
        </div>
        {subtext && (
          <div style={{ fontSize: 26, fontWeight: 500, color: "rgba(255, 255, 255, 0.6)", marginTop: 6 }}>
            {subtext}
          </div>
        )}
      </div>
    </div>
  );
};

// ═══════════════════════════════════════════
// TRANSITION EFFECTS
// ═══════════════════════════════════════════

// Light flash between scenes — white burst that peaks and fades
const Flash: React.FC<{ at: number; color?: string; intensity?: number }> = ({
  at,
  color = "255, 255, 255",
  intensity = 0.35,
}) => {
  const frame = useCurrentFrame();
  const rampUp = ci(frame, [at - 2, at], [0, intensity]);
  const rampDown = ci(frame, [at, at + 3], [intensity, 0]);
  const glow = frame <= at ? rampUp : rampDown;
  if (glow <= 0) return null;
  return (
    <AbsoluteFill
      style={{
        background: `radial-gradient(circle at 50% 50%, rgba(${color}, ${glow}) 0%, rgba(${color}, ${glow * 0.3}) 50%, transparent 80%)`,
        pointerEvents: "none",
      }}
    />
  );
};

// Zoom-through transition — current scene zooms in fast, next scene zooms out from large
const ZoomOut: React.FC<{ startFrame: number; duration?: number }> = ({
  startFrame,
  duration = 8,
}) => {
  const frame = useCurrentFrame();
  const progress = ci(frame, [startFrame, startFrame + duration], [0, 1], Easing.out(Easing.cubic));
  if (frame < startFrame || frame > startFrame + duration) return null;
  // Dark vignette that pulses during zoom
  return (
    <AbsoluteFill
      style={{
        background: `radial-gradient(circle, transparent 30%, rgba(0,0,0,${0.4 * (1 - progress)}) 100%)`,
        pointerEvents: "none",
      }}
    />
  );
};

// Continuous subtle drift on text scenes — nothing is ever static
const Drift: React.FC<{ children: React.ReactNode; speed?: number; amount?: number }> = ({
  children,
  speed = 0.02,
  amount = 8,
}) => {
  const frame = useCurrentFrame();
  const x = Math.sin(frame * speed) * amount * 0.3;
  const y = Math.cos(frame * speed * 0.7) * amount;
  const scale = 1 + Math.sin(frame * speed * 0.5) * 0.003;

  return (
    <div style={{ transform: `translate(${x}px, ${y}px) scale(${scale})`, width: "100%", height: "100%" }}>
      {children}
    </div>
  );
};

// Gradient wipe — sweeps across screen during transition
const GradientWipe: React.FC<{ at: number; duration?: number; color?: string }> = ({
  at,
  duration = 6,
  color = "rgba(59, 130, 246, 0.2)",
}) => {
  const frame = useCurrentFrame();
  const progress = ci(frame, [at, at + duration], [-100, 200]);
  if (frame < at || frame > at + duration) return null;
  return (
    <AbsoluteFill
      style={{
        background: `linear-gradient(135deg, transparent ${progress - 40}%, ${color} ${progress}%, transparent ${progress + 40}%)`,
        pointerEvents: "none",
      }}
    />
  );
};

// ═══════════════════════════════════════════
// MAIN COMPOSITION — 30s @ 30fps = 900 frames
//
//  0-105   (0-3.5s)      Kinetic text buildup
//  103-122 (3.4-4.1s)    ZOOM TRANSITION → logo
//  120-240 (4-8s)        Feed screenshot
//  238-258 (7.9-8.6s)    ZOOM TRANSITION → leaderboard
//  255-375 (8.5-12.5s)   Leaderboard screenshot
//  373-393 (12.4-13.1s)  ZOOM TRANSITION → builder
//  390-495 (13-16.5s)    Builder screenshot
//  493-500 (16.4-16.7s)  FLASH → rapid text
//  495-555 (16.5-18.5s)  Rapid feature cycle
//  553-558 (18.4-18.6s)  FLASH → stats
//  555-660 (18.5-22s)    Stats slam
//  658-663 (21.9-22.1s)  FLASH → montage
//  660-765 (22-25.5s)    Rapid screenshot montage
//  763-768 (25.4-25.6s)  FLASH → CTA
//  765-900 (25.5-30s)    CTA end card
// ═══════════════════════════════════════════

export const PromoReel: React.FC<ReelProps> = () => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();

  const fadeOut = ci(frame, [durationInFrames - 12, durationInFrames], [1, 0]);

  // BG transitions: charcoal → near-black at logo → stays dark
  const bgL = ci(frame, [103, 108], [0.12, 0.04]);

  // Scene exit zoom: text scene zooms up right before screenshot appears
  const hookExitScale = ci(frame, [100, 108], [1.0, 1.5], Easing.in(Easing.cubic));
  const hookExitOpacity = ci(frame, [100, 106], [1, 0]);

  return (
    <AbsoluteFill
      style={{
        background: `hsl(220, 30%, ${bgL * 100}%)`,
        fontFamily: fonts.primary,
        opacity: fadeOut,
        overflow: "hidden",
      }}
    >

      {/* ═══ 1. KINETIC TEXT (0-3.5s) — with drift + exit zoom ═══ */}
      <Sequence from={0} durationInFrames={108}>
        <Drift speed={0.015} amount={5}>
          <AbsoluteFill
            style={{
              transform: frame > 100 ? `scale(${hookExitScale})` : "scale(1)",
              opacity: frame > 100 ? hookExitOpacity : 1,
            }}
          >
            <Word enterAt={10} size={100} y={-60}>The</Word>
            <Word enterAt={20} size={100} y={40}>AI trading bot</Word>
            <Word enterAt={38} size={100} y={140}>platform.</Word>
          </AbsoluteFill>
        </Drift>
      </Sequence>

      {/* ── TRANSITION: Flash + zoom into logo ── */}
      <Flash at={106} intensity={0.5} />
      <GradientWipe at={104} color="rgba(59, 130, 246, 0.15)" />

      {/* ═══ 2. LOGO PUNCH (3.5-4s) ═══ */}
      <Sequence from={108} durationInFrames={12}>
        <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
          {(() => {
            const f = useCurrentFrame();
            const s = ci(f, [0, 3], [1.5, 1.0], Easing.out(Easing.cubic));
            const o = ci(f, [0, 1], [0, 1]);
            return (
              <Img
                src={staticFile("devlogo.png")}
                style={{
                  width: 160, height: 160, borderRadius: 36,
                  transform: `scale(${s})`, opacity: o,
                  boxShadow: "0 0 120px rgba(59, 130, 246, 0.5)",
                }}
              />
            );
          })()}
        </AbsoluteFill>
      </Sequence>

      {/* ── TRANSITION: Logo zooms into feed screenshot ── */}
      <Flash at={118} intensity={0.3} color="59, 130, 246" />
      <ZoomOut startFrame={116} />

      {/* ═══ 3. FEED (4-8s) ═══ */}
      <Sequence from={120} durationInFrames={120}>
        <Drift speed={0.008} amount={3}>
          <FullBleedShot src="promoimg1.png" startScale={0.88} endScale={0.96} />
        </Drift>
        <Overlay text="Live trading bots." subtext="Real P&L. Real trades. 24/7." position="top" color={colors.greenProfit} />
      </Sequence>

      {/* ── TRANSITION: Feed zooms out, leaderboard zooms in ── */}
      <Flash at={238} intensity={0.25} color="251, 191, 36" />
      <GradientWipe at={236} color="rgba(251, 191, 36, 0.12)" />

      {/* ═══ 4. LEADERBOARD (8-12.5s) ═══ */}
      <Sequence from={240} durationInFrames={135}>
        <Drift speed={0.008} amount={3}>
          <FullBleedShot src="promoimg2.png" startScale={0.88} endScale={0.96} />
        </Drift>
        <Overlay text="Top bots compete." subtext="Copy any bot with one tap." position="top" color={colors.gold} />
      </Sequence>

      {/* ── TRANSITION ── */}
      <Flash at={373} intensity={0.25} color="34, 211, 238" />
      <GradientWipe at={371} color="rgba(34, 211, 238, 0.12)" />

      {/* ═══ 5. BUILDER (12.5-16.5s) ═══ */}
      <Sequence from={375} durationInFrames={120}>
        <Drift speed={0.008} amount={3}>
          <FullBleedShot src="promoimg3.png" startScale={0.82} endScale={0.90} />
        </Drift>
        <Overlay text="Built in 30 seconds." subtext="Just describe what you want." position="top" color="#22D3EE" />
      </Sequence>

      {/* ── TRANSITION: Flash into rapid text ── */}
      <Flash at={493} intensity={0.4} />

      {/* ═══ 6. RAPID TEXT (16.5-18.5s) ═══ */}
      <Sequence from={495} durationInFrames={20}>
        <Drift speed={0.03} amount={4}>
          <AbsoluteFill><Word enterAt={0} size={84}>All your markets.</Word></AbsoluteFill>
        </Drift>
      </Sequence>
      <Flash at={514} intensity={0.15} />
      <Sequence from={515} durationInFrames={20}>
        <Drift speed={0.03} amount={4}>
          <AbsoluteFill><Word enterAt={0} size={84}>All your bots.</Word></AbsoluteFill>
        </Drift>
      </Sequence>
      <Flash at={534} intensity={0.15} />
      <Sequence from={535} durationInFrames={20}>
        <Drift speed={0.03} amount={4}>
          <AbsoluteFill><Word enterAt={0} size={84}>All your data.</Word></AbsoluteFill>
        </Drift>
      </Sequence>

      {/* ── TRANSITION: Flash into stats ── */}
      <Flash at={553} intensity={0.4} color="74, 222, 128" />

      {/* ═══ 7. STATS (18.5-22s) — each one FILLS the screen ═══ */}
      <Sequence from={555} durationInFrames={35}>
        <Drift speed={0.02} amount={5}>
          <AbsoluteFill>
            <Word enterAt={0} size={170} color={colors.greenProfit} y={-30}>92%</Word>
            <Word enterAt={3} size={32} color="rgba(255,255,255,0.4)" weight={500} y={80}>win rate</Word>
          </AbsoluteFill>
        </Drift>
      </Sequence>
      <Flash at={589} intensity={0.2} color="74, 222, 128" />
      <Sequence from={590} durationInFrames={35}>
        <Drift speed={0.02} amount={5}>
          <AbsoluteFill>
            <Word enterAt={0} size={120} color={colors.greenProfit} y={-30}>+$12,430</Word>
            <Word enterAt={3} size={32} color="rgba(255,255,255,0.4)" weight={500} y={70}>top bot P&L</Word>
          </AbsoluteFill>
        </Drift>
      </Sequence>
      <Flash at={624} intensity={0.2} />
      <Sequence from={625} durationInFrames={35}>
        <Drift speed={0.02} amount={5}>
          <AbsoluteFill>
            <Word enterAt={0} size={170} y={-30}>30 sec</Word>
            <Word enterAt={3} size={32} color="rgba(255,255,255,0.4)" weight={500} y={80}>to build a bot</Word>
          </AbsoluteFill>
        </Drift>
      </Sequence>

      {/* ── TRANSITION: Flash into montage ── */}
      <Flash at={658} intensity={0.35} color="59, 130, 246" />
      <GradientWipe at={656} />

      {/* ═══ 8. RAPID MONTAGE (22-25.5s) ═══ */}
      <Sequence from={660} durationInFrames={35}>
        <Drift speed={0.01} amount={3}>
          <FullBleedShot src="promoimg1.png" startScale={0.90} endScale={0.96} />
        </Drift>
      </Sequence>
      <Flash at={694} intensity={0.15} />
      <Sequence from={695} durationInFrames={35}>
        <Drift speed={0.01} amount={3}>
          <FullBleedShot src="promoimg2.png" startScale={0.90} endScale={0.96} />
        </Drift>
      </Sequence>
      <Flash at={729} intensity={0.15} />
      <Sequence from={730} durationInFrames={35}>
        <Drift speed={0.01} amount={3}>
          <FullBleedShot src="promoimg3.png" startScale={0.82} endScale={0.90} />
        </Drift>
      </Sequence>

      {/* ── TRANSITION: Flash into CTA ── */}
      <Flash at={763} intensity={0.5} />

      {/* ═══ 9. CTA (25.5-30s) ═══ */}
      <Sequence from={765} durationInFrames={135}>
        <Drift speed={0.01} amount={4}>
          <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
            {(() => {
              const f = useCurrentFrame();
              const logoS = ci(f, [0, 4], [1.3, 1.0], Easing.out(Easing.cubic));
              const logoO = ci(f, [0, 2], [0, 1]);
              const breathe = 1 + Math.sin(f * 0.1) * 0.015;
              // Subtle glow pulse
              const glowSize = 80 + Math.sin(f * 0.08) * 20;

              return (
                <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 28 }}>
                  <Img
                    src={staticFile("devlogo.png")}
                    style={{
                      width: 140, height: 140, borderRadius: 32,
                      transform: `scale(${logoS * breathe})`, opacity: logoO,
                      boxShadow: `0 0 ${glowSize}px rgba(59, 130, 246, 0.3)`,
                    }}
                  />
                  <Word enterAt={8} size={72} y={110}>Build your bot today.</Word>
                  <Word enterAt={18} size={48} color={colors.purpleAccent} weight={700} y={195}>devexana.com</Word>
                  <Word enterAt={30} size={26} color="rgba(255,255,255,0.3)" weight={400} y={255}>
                    AI prediction market bots · No code · 30 seconds
                  </Word>
                </div>
              );
            })()}
          </AbsoluteFill>
        </Drift>
      </Sequence>

      {/* ═══ AMBIENT: Subtle vignette on all frames ═══ */}
      <AbsoluteFill
        style={{
          background: "radial-gradient(circle at 50% 50%, transparent 50%, rgba(0,0,0,0.3) 100%)",
          pointerEvents: "none",
        }}
      />
    </AbsoluteFill>
  );
};
