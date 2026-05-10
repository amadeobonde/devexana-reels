import React from "react";
import { Composition } from "remotion";
import { MemeReel } from "./compositions/MemeReel";
import { VideoReel } from "./compositions/VideoReel";
import { NotificationReel } from "./compositions/NotificationReel";
import { RedditReel } from "./compositions/RedditReel";
import { LeaderboardReel } from "./compositions/LeaderboardReel";
import { IMessageReel } from "./compositions/IMessageReel";
import { AppDemoReel } from "./compositions/AppDemoReel";
import { PromoReel } from "./compositions/PromoReel";
import { MoodyMontageReel, type MoodyMontageProps } from "./compositions/MoodyMontageReel";
import { VIDEO_WIDTH, VIDEO_HEIGHT, DEFAULT_FPS } from "./theme";
import type { ReelData } from "./types";

const DEFAULT_PROPS: { data: ReelData } = {
  data: {
    format: "meme",
    hook_text: "this bot doesn't know\nwhat sleep is 🤖",
    sub_text: null,
    meme_template: "stonks",
    meme_top: "sleep is for humans",
    meme_bottom: "bots trade 24 7",
    market: "Fed Rate Decision June",
    bot_name: "NightOwl_arb_v4",
    strategy: "Arbitrage",
    win_rate: 92.1,
    total_pnl: 12430,
    trades: 847,
    cost: 2500,
    payout: 5800,
    pick: "Yes",
    date: "Mar 15, 2026 3:42 PM",
  },
};

const DEFAULT_LEADERBOARD_PROPS: { data: ReelData } = {
  data: {
    ...DEFAULT_PROPS.data,
    format: "leaderboard",
    hook_text: "this week's top bots\nare built different 💪",
    entries: [
      { rank: 1, bot_name: "NightOwl_arb_v4", pnl: 12430, win_rate: 92.1 },
      { rank: 2, bot_name: "AlphaArb_v7", pnl: 8140, win_rate: 88.4 },
      { rank: 3, bot_name: "FedBot_v7", pnl: 6340, win_rate: 85.7 },
      { rank: 4, bot_name: "EggBot_supreme", pnl: 4920, win_rate: 91.2 },
      { rank: 5, bot_name: "StormChaser_ai", pnl: 3280, win_rate: 84.7 },
    ],
  },
};

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="MemeReel"
        component={MemeReel}
        durationInFrames={8 * DEFAULT_FPS}
        fps={DEFAULT_FPS}
        width={VIDEO_WIDTH}
        height={VIDEO_HEIGHT}
        defaultProps={DEFAULT_PROPS}
      />
      <Composition
        id="VideoReel"
        component={VideoReel}
        durationInFrames={8 * DEFAULT_FPS}
        fps={DEFAULT_FPS}
        width={VIDEO_WIDTH}
        height={VIDEO_HEIGHT}
        defaultProps={DEFAULT_PROPS}
      />
      <Composition
        id="NotificationReel"
        component={NotificationReel}
        durationInFrames={10 * DEFAULT_FPS}
        fps={DEFAULT_FPS}
        width={VIDEO_WIDTH}
        height={VIDEO_HEIGHT}
        defaultProps={DEFAULT_PROPS}
      />
      <Composition
        id="RedditReel"
        component={RedditReel}
        durationInFrames={10 * DEFAULT_FPS}
        fps={DEFAULT_FPS}
        width={VIDEO_WIDTH}
        height={VIDEO_HEIGHT}
        defaultProps={DEFAULT_PROPS}
      />
      <Composition
        id="LeaderboardReel"
        component={LeaderboardReel}
        durationInFrames={10 * DEFAULT_FPS}
        fps={DEFAULT_FPS}
        width={VIDEO_WIDTH}
        height={VIDEO_HEIGHT}
        defaultProps={DEFAULT_LEADERBOARD_PROPS}
      />
      <Composition
        id="IMessageReel"
        component={IMessageReel}
        durationInFrames={10 * DEFAULT_FPS}
        fps={DEFAULT_FPS}
        width={VIDEO_WIDTH}
        height={VIDEO_HEIGHT}
        defaultProps={DEFAULT_PROPS}
      />
      <Composition
        id="AppDemoReel"
        component={AppDemoReel}
        durationInFrames={10 * DEFAULT_FPS}
        fps={DEFAULT_FPS}
        width={VIDEO_WIDTH}
        height={VIDEO_HEIGHT}
        defaultProps={DEFAULT_PROPS}
      />
      <Composition
        id="PromoReel"
        component={PromoReel}
        durationInFrames={30 * DEFAULT_FPS}
        fps={DEFAULT_FPS}
        width={VIDEO_WIDTH}
        height={VIDEO_HEIGHT}
        defaultProps={DEFAULT_PROPS}
      />
      <Composition
        id="MoodyMontageReel"
        component={MoodyMontageReel}
        durationInFrames={25 * DEFAULT_FPS}
        fps={DEFAULT_FPS}
        width={VIDEO_WIDTH}
        height={1350}
        defaultProps={{
          data: {
            quote_text: "The market doesn't care about your feelings.",
            pnl_amount: 2847.50,
            clip_paths: ["tmp/clip_0.mp4"],
            beat_cut_frames: [],
          },
        } as MoodyMontageProps}
      />
    </>
  );
};
