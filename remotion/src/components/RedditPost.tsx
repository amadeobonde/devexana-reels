import React from "react";
import { interpolate, useCurrentFrame } from "remotion";
import { colors, fonts } from "../theme";
import type { RedditPost as RedditPostData } from "../types";

interface RedditPostProps {
  post: RedditPostData;
  /** Frame at which this post fades in */
  enterFrame: number;
  fadeDuration?: number;
}

export const RedditPost: React.FC<RedditPostProps> = ({
  post,
  enterFrame,
  fadeDuration = 10,
}) => {
  const frame = useCurrentFrame();
  const opacity = interpolate(
    frame,
    [enterFrame, enterFrame + fadeDuration],
    [0, 1],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );
  const translateY = interpolate(
    frame,
    [enterFrame, enterFrame + fadeDuration],
    [30, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );

  const upvoteDisplay =
    post.upvotes >= 1000
      ? `${(post.upvotes / 1000).toFixed(1)}k`
      : String(post.upvotes);

  return (
    <div
      style={{
        background: colors.redditCard,
        border: `1px solid ${colors.redditBorder}`,
        borderRadius: 4,
        margin: "16px 20px",
        display: "flex",
        fontFamily: fonts.primary,
        opacity,
        transform: `translateY(${translateY}px)`,
      }}
    >
      {/* Vote bar */}
      <div
        style={{
          width: 50,
          padding: "12px 0",
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          gap: 4,
          background: "#161617",
          borderRadius: "4px 0 0 4px",
        }}
      >
        <span style={{ color: colors.redditUpvote, fontSize: 24 }}>▲</span>
        <span
          style={{
            color: colors.redditUpvote,
            fontSize: 15,
            fontWeight: 700,
          }}
        >
          {upvoteDisplay}
        </span>
        <span style={{ color: colors.redditMeta, fontSize: 24 }}>▼</span>
      </div>

      {/* Post content */}
      <div style={{ flex: 1, padding: "14px 18px" }}>
        {/* Meta */}
        <div
          style={{
            fontSize: 15,
            color: colors.redditMeta,
            marginBottom: 8,
          }}
        >
          <span style={{ color: colors.redditText, fontWeight: 700 }}>
            {post.subreddit}
          </span>
          {" · u/"}{post.username}{" · 2h"}
        </div>

        {/* Awards */}
        <div
          style={{
            display: "flex",
            gap: 4,
            alignItems: "center",
            marginBottom: 8,
          }}
        >
          <span>🥇</span>
          <span>🚀</span>
          <span>💠</span>
          <span style={{ color: colors.redditMeta, fontSize: 13 }}>
            42 awards
          </span>
        </div>

        {/* Title */}
        <div
          style={{
            fontSize: 24,
            fontWeight: 600,
            color: colors.redditText,
            lineHeight: 1.3,
            marginBottom: 12,
          }}
        >
          {post.title}
        </div>

        {/* Body */}
        <div
          style={{
            fontSize: 18,
            lineHeight: 1.55,
            color: colors.redditText,
            marginBottom: 14,
          }}
        >
          {post.body}
        </div>

        {/* Actions */}
        <div
          style={{
            display: "flex",
            gap: 16,
            paddingTop: 8,
            borderTop: `1px solid ${colors.redditBorder}`,
            marginTop: 8,
          }}
        >
          <span style={{ color: colors.redditMeta, fontSize: 14, fontWeight: 700 }}>
            💬 847 Comments
          </span>
          <span style={{ color: colors.redditMeta, fontSize: 14, fontWeight: 700 }}>
            ↻ Share
          </span>
          <span style={{ color: colors.redditMeta, fontSize: 14, fontWeight: 700 }}>
            ⭐ Save
          </span>
        </div>
      </div>
    </div>
  );
};
