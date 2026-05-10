import React from "react";
import {
  AbsoluteFill,
  interpolate,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { RedditPost } from "../components/RedditPost";
import { CTABanner } from "../components/CTABanner";
import { colors, fonts } from "../theme";
import type { RedditReelProps, RedditPost as RedditPostData } from "../types";

const DEFAULT_POSTS: RedditPostData[] = [
  {
    title:
      "AITA for letting my AI bot bet $500 on the Fed decision? It made $2,100.",
    body: "Found Devexana where you talk to AI and it builds a trading bot for Kalshi. Told it to bet on the Fed holding rates. Woke up to +$2,100. My wife says I'm irresponsible. The bot disagrees.",
    subreddit: "r/wallstreetbets",
    upvotes: 8400,
    username: "devexana_degen",
  },
  {
    title:
      "My coworker asked how I afford my lifestyle. I showed him my Devexana bot.",
    body: "I make $65k/year at my day job. But my AI bot on Devexana has been clearing $3-5k/month on Kalshi. I didn't write a single line of code.",
    subreddit: "r/personalfinance",
    upvotes: 12300,
    username: "kalshi_bot_maxxer",
  },
  {
    title:
      "I built an AI bot in 30 seconds that's outperforming my 4-year finance degree",
    body: "Used Devexana to build a prediction market bot on Kalshi. 87% win rate over 200 trades. I spent $180k on a finance degree to get outperformed by a chatbot.",
    subreddit: "r/wallstreetbets",
    upvotes: 15600,
    username: "prediction_prophet",
  },
];

export const RedditReel: React.FC<RedditReelProps> = ({ data }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  const fadeOut = interpolate(
    frame,
    [durationInFrames - 15, durationInFrames],
    [1, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );

  const posts = data.reddit_posts ?? DEFAULT_POSTS;

  return (
    <AbsoluteFill
      style={{
        background: colors.redditBg,
        fontFamily: fonts.primary,
        opacity: fadeOut,
      }}
    >
      {/* Stacked Reddit posts with staggered fade-ins */}
      <div style={{ paddingTop: 40 }}>
        {posts.map((post, i) => (
          <RedditPost
            key={i}
            post={post}
            enterFrame={i * Math.round(0.8 * fps)}
            fadeDuration={12}
          />
        ))}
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
        <CTABanner fadeInFrame={Math.round(1.5 * fps)} fadeDuration={12} />
      </div>
    </AbsoluteFill>
  );
};
