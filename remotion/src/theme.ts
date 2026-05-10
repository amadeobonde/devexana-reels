/**
 * Brand theme ported from config.py.
 */

export const VIDEO_WIDTH = 1080;
export const VIDEO_HEIGHT = 1920;
export const DEFAULT_FPS = 30;
export const DEFAULT_DURATION = 8;

// Brand colors (hex)
export const colors = {
  bg: "#0D0B1A",
  purpleAccent: "#A78BFA",
  purpleLight: "#C4B5FD",
  darkPurple: "#7C3AED",
  greenProfit: "#4ADE80",
  redLoss: "#F87171",
  whiteCardBg: "#FFFFFF",
  hookText: "#111111",
  subtitle: "#666666",
  statsLabel: "#6B7280",
  statsValue: "#E2E0EA",
  mutedText: "#8B85A0",
  cta: "#A78BFA",
  // Leaderboard medals
  gold: "#FFD700",
  silver: "#C0C0C0",
  bronze: "#CD7F32",
  // Reddit dark mode
  redditBg: "#030303",
  redditCard: "#1A1A1B",
  redditBorder: "#343536",
  redditUpvote: "#FF4500",
  redditMeta: "#818384",
  redditText: "#D7DADC",
  // iMessage
  iMessageBlue: "#007AFF",
  iMessageGray: "#3A3A3C",
  iMessageGreen: "#30D158",
} as const;

// Font stack
export const fonts = {
  primary:
    "-apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI', Roboto, Helvetica, Arial, sans-serif",
  mono: "'SF Mono', 'Fira Code', 'Cascadia Code', monospace",
} as const;

// Font sizes (px)
export const fontSizes = {
  hookTitle: 64,
  hookSubtitle: 32,
  statsLabel: 18,
  statsValue: 28,
  cta: 24,
  ctaMain: 48,
  ctaUrl: 36,
  leaderboardTitle: 44,
  leaderboardRow: 34,
  notifApp: 18,
  notifTitle: 24,
  notifBody: 21,
  redditSub: 22,
  redditTitle: 26,
  redditBody: 19,
  redditMeta: 14,
  iMsgBubble: 21,
  iMsgContact: 20,
} as const;
