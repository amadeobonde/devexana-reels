import React from "react";
import {
  AbsoluteFill,
  Audio,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { IMessageBubble } from "../components/IMessageBubble";
import { CTABanner } from "../components/CTABanner";
import { colors, fonts, fontSizes, VIDEO_WIDTH } from "../theme";
import type { IMessageReelProps, IMessageMsg } from "../types";

const DEFAULT_MESSAGES: IMessageMsg[] = [
  { side: "gray", text: "bro stop wasting money on prediction markets" },
  { side: "gray", text: "that's literally gambling" },
  { side: "blue", text: "I let AI handle it" },
  { side: "gray", text: "lmaooo ok" },
  { side: "blue", text: "+$5,000 on \"Fed Rate Decision\"" },
  { side: "gray", text: "wait how" },
  { side: "blue", text: "NightOwl_arb_v4. built in 30 seconds." },
  { side: "gray", text: "send link rn" },
];

// Typing indicator with animated dots
const TypingIndicator: React.FC<{
  enterFrame: number;
  duration: number;
  side: "blue" | "gray";
}> = ({ enterFrame, duration, side }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  if (frame < enterFrame || frame > enterFrame + duration) return null;

  const progress = spring({
    frame: frame - enterFrame,
    fps,
    config: { damping: 14, stiffness: 150, mass: 0.6 },
  });

  const isBlue = side === "blue";
  const dotPhase = ((frame - enterFrame) % 20) / 20;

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
        opacity: progress,
      }}
    >
      <div
        style={{
          padding: "14px 18px",
          borderRadius: 20,
          background: isBlue ? colors.iMessageBlue : colors.iMessageGray,
          borderBottomRightRadius: isBlue ? 6 : 20,
          borderBottomLeftRadius: isBlue ? 20 : 6,
          display: "flex",
          gap: 5,
          alignItems: "center",
        }}
      >
        {[0, 1, 2].map((i) => {
          const dotOpacity = 0.3 + 0.7 * Math.sin((dotPhase + i * 0.33) * Math.PI * 2) ** 2;
          return (
            <div
              key={i}
              style={{
                width: 8,
                height: 8,
                borderRadius: "50%",
                background: `rgba(255, 255, 255, ${dotOpacity})`,
              }}
            />
          );
        })}
      </div>
    </div>
  );
};

export const IMessageReel: React.FC<IMessageReelProps> = ({ data }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  const fadeOut = interpolate(
    frame,
    [durationInFrames - 15, durationInFrames],
    [1, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );

  const messages = data.imessage_messages ?? DEFAULT_MESSAGES;
  const contact = data.imessage_contact ?? "Diddy";

  // Timing: each message gets ~0.9s, typing indicator shows for 0.5s before
  const msgInterval = Math.floor((durationInFrames * 0.75) / messages.length);
  const typingDuration = Math.min(15, Math.floor(msgInterval * 0.5));

  // Header slide in
  const headerProgress = spring({
    frame,
    fps,
    config: { damping: 18, stiffness: 80 },
  });

  return (
    <AbsoluteFill
      style={{
        background: "#000000",
        fontFamily: fonts.primary,
        opacity: fadeOut,
      }}
    >
      {/* iOS status bar */}
      <div
        style={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          padding: "14px 30px 8px",
          color: "#fff",
          fontSize: 17,
          fontWeight: 600,
          opacity: headerProgress,
        }}
      >
        <span style={{ fontSize: 19, fontWeight: 700 }}>9:41</span>
        <span
          style={{ display: "flex", gap: 6, alignItems: "center", fontSize: 16 }}
        >
          <span>5G</span>
          <span>100%</span>
        </span>
      </div>

      {/* Nav bar */}
      <div
        style={{
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          padding: "10px 20px 14px",
          opacity: headerProgress,
          transform: `translateY(${(1 - headerProgress) * 20}px)`,
        }}
      >
        <div
          style={{
            width: 44,
            height: 44,
            borderRadius: "50%",
            background: "linear-gradient(135deg, #5856D6, #AF52DE)",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            color: "#fff",
            fontSize: 20,
            fontWeight: 600,
            marginBottom: 6,
            boxShadow: "0 0 20px rgba(175, 82, 222, 0.3)",
          }}
        >
          {contact[0].toUpperCase()}
        </div>
        <div
          style={{
            color: "#fff",
            fontSize: fontSizes.iMsgContact,
            fontWeight: 600,
          }}
        >
          {contact}
        </div>
        <div style={{ color: "#8E8E93", fontSize: 14, marginTop: 2 }}>
          iMessage
        </div>
      </div>

      {/* Divider */}
      <div style={{ height: 0.5, background: "#38383A", margin: "0 20px" }} />
      <div
        style={{
          textAlign: "center",
          color: "#8E8E93",
          fontSize: 14,
          fontWeight: 500,
          margin: "16px 0 10px",
        }}
      >
        Today 9:38 PM
      </div>

      {/* Messages with typing indicators */}
      <div style={{ padding: "10px 0" }}>
        {messages.map((msg, i) => {
          const msgEnterFrame = 12 + i * msgInterval;
          const typingFrame = msgEnterFrame - typingDuration;

          return (
            <React.Fragment key={i}>
              {/* Typing indicator before each message */}
              {i > 0 && (
                <TypingIndicator
                  enterFrame={typingFrame}
                  duration={typingDuration}
                  side={msg.side}
                />
              )}
              <IMessageBubble
                text={msg.text}
                side={msg.side}
                enterFrame={msgEnterFrame}
              />
            </React.Fragment>
          );
        })}
      </div>

      {/* Audio — staggered bloop sounds per message */}
      {messages.map((msg, i) => {
        const msgEnterFrame = 12 + i * msgInterval;
        const soundFile = msg.side === "blue" ? "bloop.wav" : "receive.wav";
        return (
          <Sequence key={`audio-${i}`} from={msgEnterFrame}>
            <Audio src={staticFile(soundFile)} volume={0.5} />
          </Sequence>
        );
      })}

      {/* Input bar */}
      <div
        style={{
          position: "absolute",
          bottom: 280,
          left: 0,
          right: 0,
          display: "flex",
          alignItems: "center",
          gap: 10,
          padding: "10px 16px 30px",
        }}
      >
        <span style={{ color: "#8E8E93", fontSize: 28 }}>+</span>
        <div
          style={{
            flex: 1,
            background: "#1C1C1E",
            border: "1px solid #38383A",
            borderRadius: 22,
            padding: "10px 18px",
            color: "#8E8E93",
            fontSize: 18,
          }}
        >
          iMessage
        </div>
        <span style={{ color: colors.iMessageBlue, fontSize: 28 }}>⬆</span>
      </div>

      {/* CTA at bottom */}
      <div style={{ position: "absolute", bottom: 20, left: 0, right: 0 }}>
        <CTABanner
          fadeInFrame={Math.round(durationInFrames * 0.65)}
          fadeDuration={15}
        />
      </div>
    </AbsoluteFill>
  );
};
