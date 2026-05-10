/**
 * TypeScript interfaces matching the Python reel_data dict.
 */

export interface LeaderboardEntry {
  rank: number;
  bot_name: string;
  pnl: number;
  win_rate: number;
}

export interface ReelData {
  format: string;
  hook_text: string;
  sub_text: string | null;
  meme_template: string;
  meme_top: string;
  meme_bottom: string;
  market: string;
  bot_name: string;
  strategy: string;
  win_rate: number;
  total_pnl: number;
  trades: number;
  cost?: number;
  payout?: number;
  pick?: string;
  date?: string;
  // Leaderboard
  entries?: LeaderboardEntry[];
  // Video
  clip_title?: string;
  // Reddit
  reddit_posts?: RedditPost[];
  // iMessage
  imessage_contact?: string;
  imessage_messages?: IMessageMsg[];
  // Asset paths (relative to public/)
  meme_image_path?: string;
  clip_path?: string;
}

export interface RedditPost {
  title: string;
  body: string;
  subreddit: string;
  upvotes: number;
  username: string;
}

export interface IMessageMsg {
  side: "blue" | "gray";
  text: string;
}

export interface ReelProps extends Record<string, unknown> {
  data: ReelData;
}

export type MemeReelProps = ReelProps;
export type VideoReelProps = ReelProps;
export type NotificationReelProps = ReelProps;
export type RedditReelProps = ReelProps;
export type LeaderboardReelProps = ReelProps;
export type IMessageReelProps = ReelProps;
