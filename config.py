"""Brand specs, data pools, and constants for Devexana Reel Generator."""

# === VIDEO SPECS ===
VIDEO_WIDTH = 1080
VIDEO_HEIGHT = 1920
DEFAULT_FPS = 30
DEFAULT_DURATION = 8

# === BRAND COLORS (RGB tuples) ===
BG_COLOR = (13, 11, 26)          # #0D0B1A
PURPLE_ACCENT = (167, 139, 250)  # #A78BFA
PURPLE_LIGHT = (196, 181, 253)   # #C4B5FD
DARK_PURPLE = (124, 58, 237)     # #7C3AED
GREEN_PROFIT = (74, 222, 128)    # #4ADE80
RED_LOSS = (248, 113, 113)       # #F87171
WHITE_CARD_BG = (255, 255, 255)  # #FFFFFF
HOOK_TEXT_COLOR = (17, 17, 17)   # #111111
SUBTITLE_COLOR = (102, 102, 102) # #666666
STATS_LABEL_COLOR = (107, 114, 128)  # #6B7280
STATS_VALUE_COLOR = (226, 224, 234)  # #E2E0EA
MUTED_TEXT_COLOR = (139, 133, 160)   # #8B85A0
CTA_COLOR = (167, 139, 250)     # #A78BFA

# Leaderboard medals
GOLD = (255, 215, 0)
SILVER = (192, 192, 192)
BRONZE = (205, 127, 50)

# === FONT CONFIG ===
FONT_CANDIDATES = ["DejaVu Sans Bold", "DejaVuSans-Bold", "Arial Bold", "Helvetica Bold", "Arial", "Helvetica"]
FONT_HOOK_SIZE = 50
FONT_SUBTITLE_SIZE = 28
FONT_STATS_LABEL_SIZE = 18
FONT_STATS_VALUE_SIZE = 28
FONT_CTA_SIZE = 24
FONT_LEADERBOARD_TITLE_SIZE = 44
FONT_LEADERBOARD_ROW_SIZE = 34

# === MEME TEMPLATES ===
MEME_TEMPLATES = [
    "drake", "rollsafe", "buzz", "fine", "stonks", "astronaut",
    "drowning", "both", "success", "joker", "mordor", "facepalm",
    "gandalf", "doge", "disastergirl", "gru", "exit", "noidea",
    "aag", "fry", "interesting", "chosen", "captain",
]

# === HOOK + MEME PAIRINGS ===
MEME_HOOKS = [
    {
        "hook": "how are bots making\nmoney off {topic}? \U0001f914",
        "sub": None,
        "templates": ["stonks", "rollsafe", "success"],
        "meme_top": "bots on {topic}",
        "meme_bottom": "printing money 24/7",
    },
    {
        "hook": '"you can\'t make money\non Kalshi without\nyears of experience" \U0001f480',
        "sub": "(my bot built in 30 seconds on devexana:)",
        "templates": ["drake", "rollsafe", "joker"],
        "meme_top": "you need years of experience",
        "meme_bottom": "my 30 second bot:",
    },
    {
        "hook": '"just learn to\ntrade manually bro" \U0001f612',
        "sub": "(meanwhile my devexana bot while I sleep:)",
        "templates": ["fine", "drowning", "buzz"],
        "meme_top": "trade manually they said",
        "meme_bottom": "my bot at 3am:",
    },
    {
        "hook": '"prediction markets\nare just gambling" \U0001f928',
        "sub": "(this bot's win rate:)",
        "templates": ["mordor", "rollsafe", "captain"],
        "meme_top": "its just gambling bro",
        "meme_bottom": "91 percent win rate:",
    },
    {
        "hook": "this bot bet {amount}\non {market} \U0001f631",
        "sub": None,
        "templates": ["stonks", "success", "disastergirl"],
        "meme_top": "betting big on Kalshi",
        "meme_bottom": "and it actually worked",
    },
    {
        "hook": "my bot made rent\nwhile I was at the gym \U0001f4aa\U0001f480",
        "sub": None,
        "templates": ["drake", "fine", "buzz"],
        "meme_top": "me at the gym",
        "meme_bottom": "my bot making rent",
    },
    {
        "hook": '"nobody\'s gonna pay to\npredict {topic}" \U0001f921',
        "sub": "(devexana users rn:)",
        "templates": ["joker", "disastergirl", "fry"],
        "meme_top": "nobody cares about {topic}",
        "meme_bottom": "devexana users counting money",
    },
    {
        "hook": '"bro just check the\nnews yourself" \U0001f611',
        "sub": "(the bot that already traded it:)",
        "templates": ["astronaut", "gandalf", "rollsafe"],
        "meme_top": "just read the news",
        "meme_bottom": "bot already traded it",
    },
    {
        "hook": "this bot doesn't know\nwhat sleep is \U0001f916",
        "sub": None,
        "templates": ["fine", "buzz", "stonks"],
        "meme_top": "sleep is for humans",
        "meme_bottom": "bots trade 24 7",
    },
    {
        "hook": "POV: your bot hits\n{amount} while you're\nat Chipotle \U0001f32f\U0001f4b0",
        "sub": None,
        "templates": ["drake", "drowning", "disastergirl"],
        "meme_top": "me ordering a burrito",
        "meme_bottom": "my bot right now",
    },
    {
        "hook": "an AI just made {amount}\npredicting the Fed \U0001f480",
        "sub": "built in 30 seconds.",
        "templates": ["gandalf", "captain", "joker"],
        "meme_top": "AI predicting the Fed",
        "meme_bottom": "economists in shambles",
    },
    {
        "hook": "imagine NOT having a bot\ntrade for you in 2026 \U0001f480",
        "sub": None,
        "templates": ["drake", "exit", "gru"],
        "meme_top": "trading manually in 2026",
        "meme_bottom": "having a bot do it",
    },
    {
        "hook": "me: I'll start trading\ntomorrow\nmy bot: \U0001f60f",
        "sub": None,
        "templates": ["fine", "drowning", "drake"],
        "meme_top": "me procrastinating",
        "meme_bottom": "my bot already profiting",
    },
    {
        "hook": "they laughed when I said\nI'd bet on the weather \U0001f326\ufe0f\U0001f4b8",
        "sub": None,
        "templates": ["joker", "success", "stonks"],
        "meme_top": "they laughed at me",
        "meme_bottom": "my portfolio now:",
    },
    {
        "hook": "my bot just flipped\n{amount} on egg prices\nin 4 hours \U0001f95a\U0001f4b0",
        "sub": None,
        "templates": ["stonks", "disastergirl", "gandalf"],
        "meme_top": "betting on egg prices",
        "meme_bottom": "actually printing money",
    },
    # === VIRAL / POV HOOKS ===
    {
        "hook": "POV: you told AI to\nmake you money\nand it actually did \U0001f480",
        "sub": None,
        "templates": ["drake", "stonks", "success"],
        "meme_top": "tell AI to make money",
        "meme_bottom": "it actually did",
    },
    {
        "hook": "POV: explaining to\nyour friends how you\nmake money now \U0001f60f",
        "sub": None,
        "templates": ["rollsafe", "joker", "drake"],
        "meme_top": "me explaining my income",
        "meme_bottom": "a robot does it",
    },
    {
        "hook": "nobody's talking about\nhow you can build\na trading bot in\n30 seconds \U0001f92b",
        "sub": None,
        "templates": ["rollsafe", "astronaut", "drake"],
        "meme_top": "build a bot in 30 seconds",
        "meme_bottom": "nobody is ready for this",
    },
    {
        "hook": "this is the cheat code\nno one told you about \U0001f3ae",
        "sub": None,
        "templates": ["stonks", "drake", "success"],
        "meme_top": "trading manually",
        "meme_bottom": "having AI do it for you",
    },
    {
        "hook": "day 1 of letting AI\ntrade for me \U0001f4c8",
        "sub": "(I'll update you guys)",
        "templates": ["fine", "buzz", "stonks"],
        "meme_top": "day 1 trusting a robot",
        "meme_bottom": "with my money",
    },
    {
        "hook": "told my bot to bet on\n{topic} as a joke.\nit wasn't joking. \U0001f4b0",
        "sub": None,
        "templates": ["disastergirl", "joker", "success"],
        "meme_top": "bet on {topic} as a joke",
        "meme_bottom": "the bot took it seriously",
    },
    {
        "hook": "my 9-5 watching me\nmake more from\nmy couch \U0001f440",
        "sub": None,
        "templates": ["drake", "fine", "drowning"],
        "meme_top": "my job",
        "meme_bottom": "my bot",
    },
    {
        "hook": "the craziest part?\nI built this in\n30 seconds \U0001f92f",
        "sub": None,
        "templates": ["stonks", "success", "rollsafe"],
        "meme_top": "spent 30 seconds building",
        "meme_bottom": "makes money 24 7",
    },
    {
        "hook": "bro really said\n'that'll never work'\nthen watched me\nprofit \U0001f480\U0001f4b8",
        "sub": None,
        "templates": ["joker", "disastergirl", "drake"],
        "meme_top": "that will never work",
        "meme_bottom": "narrator it worked",
    },
    {
        "hook": "what if I told you\nyour phone could\nmake money while\nyou sleep \U0001f914",
        "sub": None,
        "templates": ["rollsafe", "mordor", "captain"],
        "meme_top": "what if your phone",
        "meme_bottom": "made money while you slept",
    },
    # === MARCH MADNESS / SPORTS HOOKS ===
    {
        "hook": "my bot just called\na March Madness upset\nbefore tip-off \U0001f3c0\U0001f480",
        "sub": None,
        "templates": ["stonks", "disastergirl", "success"],
        "meme_top": "experts picked the favorite",
        "meme_bottom": "my bot knew better",
    },
    {
        "hook": "your bracket is busted.\nmy bot is not. \U0001f3c0\U0001f4b0",
        "sub": None,
        "templates": ["drake", "fine", "joker"],
        "meme_top": "your bracket",
        "meme_bottom": "my prediction market bot",
    },
    {
        "hook": "POV: your bot traded\nthe Final Four while\nyou watched the game \U0001f3c6",
        "sub": None,
        "templates": ["success", "stonks", "drake"],
        "meme_top": "me watching the game",
        "meme_bottom": "my bot trading the game",
    },
    {
        "hook": "the AI said bet on\nthe 12-seed. everyone\nlaughed. \U0001f3c0\U0001f4b8",
        "sub": None,
        "templates": ["joker", "disastergirl", "success"],
        "meme_top": "bet on the underdog",
        "meme_bottom": "march madness baby",
    },
    {
        "hook": "NFL Draft night.\nmy bot already knows\nwho's going #1. \U0001f3c8\U0001f4b0",
        "sub": None,
        "templates": ["rollsafe", "gandalf", "captain"],
        "meme_top": "mock drafts guessing",
        "meme_bottom": "my bot already positioned",
    },
    # === MIDTERMS / POLITICS HOOKS ===
    {
        "hook": "polls say one thing.\nthe money says another.\nguess which my bot\nfollows \U0001f4b0",
        "sub": None,
        "templates": ["rollsafe", "drake", "captain"],
        "meme_top": "following polls",
        "meme_bottom": "following the money",
    },
    {
        "hook": "prediction markets\ncalled 2024 perfectly.\nmy bot is trading\n2026 midterms rn \U0001f5f3\ufe0f",
        "sub": None,
        "templates": ["stonks", "success", "gandalf"],
        "meme_top": "pollsters in 2024",
        "meme_bottom": "prediction markets in 2024",
    },
    {
        "hook": "government shutdown\nmarket just moved 15 pts.\nmy bot was ready. \U0001f480",
        "sub": None,
        "templates": ["fine", "disastergirl", "stonks"],
        "meme_top": "news breaking",
        "meme_bottom": "my bot already traded it",
    },
    # === ECONOMICS / FED HOOKS ===
    {
        "hook": "the Fed decided rates.\nprediction markets\ncalled it 3 weeks ago.\nmy bot traded it. \U0001f3e6",
        "sub": None,
        "templates": ["rollsafe", "success", "captain"],
        "meme_top": "the Fed announces",
        "meme_bottom": "my bot already profited",
    },
    {
        "hook": "CPI drops in 24 hours.\nmy bot is already\npositioned. are you? \U0001f4c9",
        "sub": None,
        "templates": ["stonks", "rollsafe", "drake"],
        "meme_top": "waiting for CPI report",
        "meme_bottom": "already trading CPI",
    },
    {
        "hook": "everyone's arguing\nabout recession.\nmy bot doesn't argue.\nit just trades. \U0001f916",
        "sub": None,
        "templates": ["fine", "drake", "joker"],
        "meme_top": "twitter economists debating",
        "meme_bottom": "my bot making money",
    },
    {
        "hook": "new tariffs announced.\nmarket moved in seconds.\nmy bot moved faster. \U0001f4b8",
        "sub": None,
        "templates": ["stonks", "disastergirl", "success"],
        "meme_top": "tariff news breaks",
        "meme_bottom": "bot already positioned",
    },
    # === GEN Z SLANG / TRENDING HOOKS ===
    {
        "hook": "manual trading\nis the ick \U0001f645",
        "sub": "(automation is the vibe)",
        "templates": ["drake", "fine", "exit"],
        "meme_top": "trading manually",
        "meme_bottom": "having a bot do it",
    },
    {
        "hook": "+1000 aura for\nletting AI trade\nwhile you sleep \U0001f451",
        "sub": None,
        "templates": ["success", "stonks", "rollsafe"],
        "meme_top": "trading manually: -500 aura",
        "meme_bottom": "AI bot: +1000 aura",
    },
    {
        "hook": "prediction market\nbrain rot is real \U0001f9e0",
        "sub": "(but at least it's profitable)",
        "templates": ["fine", "drowning", "fry"],
        "meme_top": "normal hobbies",
        "meme_bottom": "prediction market brain rot",
    },
    {
        "hook": "not glazing my own bot\nbut it just hit\n{amount} \U0001f480\U0001f4b0",
        "sub": None,
        "templates": ["stonks", "success", "drake"],
        "meme_top": "glazing? no.",
        "meme_bottom": "stating facts? yes.",
    },
    {
        "hook": "sigma grindset:\nAI trades while\nyou sleep \U0001f916\U0001f4aa",
        "sub": None,
        "templates": ["drake", "rollsafe", "captain"],
        "meme_top": "beta: checking charts at 3am",
        "meme_bottom": "sigma: bot checks for you",
    },
    {
        "hook": "this bot ate that\nFed decision market \U0001f525",
        "sub": None,
        "templates": ["success", "disastergirl", "stonks"],
        "meme_top": "the Fed meeting",
        "meme_bottom": "my bot after:",
    },
    {
        "hook": "chat, is this real?\nmy bot just turned $50\ninto $200 on a\nweather market \U0001f326\ufe0f\U0001f4b0",
        "sub": None,
        "templates": ["disastergirl", "success", "fry"],
        "meme_top": "bet $50 on weather",
        "meme_bottom": "walked away with $200",
    },
    {
        "hook": "delulu is the solulu:\nme building a bot to\nbet on egg prices \U0001f95a\U0001f4b8",
        "sub": None,
        "templates": ["fine", "joker", "disastergirl"],
        "meme_top": "delusional? maybe",
        "meme_bottom": "profitable? definitely",
    },
    # === CURIOSITY GAP / "NOBODY KNOWS" HOOKS ===
    {
        "hook": "delete this before\nKalshi does \U0001f92b",
        "sub": "(how people are using AI bots to trade prediction markets)",
        "templates": ["rollsafe", "astronaut", "captain"],
        "meme_top": "secret prediction market strat",
        "meme_bottom": "they dont want you to know",
    },
    {
        "hook": "I found a legal way\nto bet on literally\nanything \U0001f440",
        "sub": "(and an AI does it for me)",
        "templates": ["stonks", "success", "rollsafe"],
        "meme_top": "bet on anything legally",
        "meme_bottom": "CFTC regulated btw",
    },
    {
        "hook": "the prediction market\nplay everyone is\nsleeping on rn \U0001f634\U0001f4b0",
        "sub": None,
        "templates": ["rollsafe", "gandalf", "drake"],
        "meme_top": "everyone sleeping",
        "meme_bottom": "the smart money right now",
    },
    {
        "hook": "if you're not using AI\nto trade in 2026\nyou're already behind \U0001f480",
        "sub": None,
        "templates": ["drake", "exit", "gru"],
        "meme_top": "trading without AI in 2026",
        "meme_bottom": "using AI to trade in 2026",
    },
    # === SERIES / DAY X HOOKS ===
    {
        "hook": "day 7 of letting AI\ntrade prediction\nmarkets for me \U0001f4c8",
        "sub": "(here's the P&L so far)",
        "templates": ["stonks", "success", "fine"],
        "meme_top": "day 7 results",
        "meme_bottom": "the bot keeps winning",
    },
    {
        "hook": "day 14 update:\nI gave an AI $500\nto trade Kalshi \U0001f4b0",
        "sub": "(here's what happened)",
        "templates": ["stonks", "success", "disastergirl"],
        "meme_top": "$500 starting balance",
        "meme_bottom": "14 days later:",
    },
    {
        "hook": "$100 prediction market\nchallenge: week 1 \U0001f4b5",
        "sub": "(documenting everything)",
        "templates": ["fine", "success", "stonks"],
        "meme_top": "starting with $100",
        "meme_bottom": "lets see what happens",
    },
    # === RELATABILITY / LIFESTYLE HOOKS ===
    {
        "hook": "my coworker asked how\nI afford my lifestyle.\nI showed him my\nDevexana bot. \U0001f60f",
        "sub": None,
        "templates": ["drake", "rollsafe", "success"],
        "meme_top": "salary: decent",
        "meme_bottom": "bot income: indecent",
    },
    {
        "hook": "POV: explaining to\nyour girlfriend that\nyou bet on the weather\nand it's actually\nsophisticated \U0001f326\ufe0f\U0001f480",
        "sub": None,
        "templates": ["fine", "joker", "fry"],
        "meme_top": "its not gambling babe",
        "meme_bottom": "its event contracts",
    },
    {
        "hook": "me explaining to my\nmom why I'm betting\non the Fed funds rate \U0001f3e6\U0001f480",
        "sub": None,
        "templates": ["fine", "drowning", "fry"],
        "meme_top": "mom its not gambling",
        "meme_bottom": "its CFTC regulated",
    },
    {
        "hook": "there's no way it only\ntakes 30 seconds to\nbuild a trading bot \U0001f914",
        "sub": "(proceeds to do it in 27 seconds)",
        "templates": ["success", "stonks", "rollsafe"],
        "meme_top": "no way its 30 seconds",
        "meme_bottom": "it was 27 seconds",
    },
    {
        "hook": "stop trading stocks.\nstart trading events. \U0001f4ca\U0001f4b0",
        "sub": None,
        "templates": ["drake", "exit", "rollsafe"],
        "meme_top": "staring at stock charts",
        "meme_bottom": "AI trading real events",
    },
    # === CRYPTO / TECH HOOKS ===
    {
        "hook": "my bot just traded\nthe Bitcoin market\nwhile I was touching\ngrass \U0001f331\U0001f4b0",
        "sub": None,
        "templates": ["drake", "fine", "success"],
        "meme_top": "me touching grass",
        "meme_bottom": "my bot trading BTC",
    },
    {
        "hook": "an AI predicting when\nthe next AI model drops.\nhow meta is that \U0001f916\U0001f914",
        "sub": None,
        "templates": ["fry", "rollsafe", "astronaut"],
        "meme_top": "AI trading AI release dates",
        "meme_bottom": "we are in the simulation",
    },
    {
        "hook": "NVIDIA earnings in 48 hrs.\nmy bot is already\npositioned. are you? \U0001f4c8",
        "sub": None,
        "templates": ["stonks", "rollsafe", "captain"],
        "meme_top": "waiting for earnings",
        "meme_bottom": "already positioned",
    },
    # === RELATIONSHIP / DATING HOOKS ===
    {
        "hook": "my girlfriend thought\nI was cheating because\nI kept checking my phone\nat 2am. it was my\nKalshi bot. \U0001f480",
        "sub": None,
        "templates": ["fine", "drake", "disastergirl"],
        "meme_top": "checking phone at 2am",
        "meme_bottom": "its just my trading bot babe",
    },
    {
        "hook": "she said 'get a real job.'\nmy bot made {amount}\nwhile she said it. \U0001f60f",
        "sub": None,
        "templates": ["drake", "joker", "rollsafe"],
        "meme_top": "get a real job",
        "meme_bottom": "bot just made rent",
    },
    {
        "hook": "taking babe on a date\nwith money my bot made\noff egg prices \U0001f95a\U0001f4b8",
        "sub": None,
        "templates": ["success", "stonks", "drake"],
        "meme_top": "dinner date tonight",
        "meme_bottom": "funded by egg prices",
    },
    {
        "hook": "explaining to my\ngirlfriend's dad that\nI make money by\npredicting the weather \U0001f326\ufe0f\U0001f480",
        "sub": None,
        "templates": ["fine", "fry", "drowning"],
        "meme_top": "so what do you do",
        "meme_bottom": "I predict the weather sir",
    },
    {
        "hook": "couples therapy but\nthe argument is about\nwhether prediction markets\ncount as investing \U0001f480",
        "sub": None,
        "templates": ["fine", "drake", "joker"],
        "meme_top": "its investing",
        "meme_bottom": "its gambling with extra steps",
    },
    {
        "hook": "she asked me to split\nthe bill. my bot had\nalready paid for the\nwhole restaurant. \U0001f60f\U0001f4b0",
        "sub": None,
        "templates": ["success", "rollsafe", "drake"],
        "meme_top": "split the bill?",
        "meme_bottom": "bot already covered it",
    },
    {
        "hook": "POV: you're on a date\nand he casually mentions\nhis AI makes money\nwhile he sleeps \U0001f440",
        "sub": None,
        "templates": ["drake", "success", "rollsafe"],
        "meme_top": "normal date conversation",
        "meme_bottom": "my AI makes money while I sleep",
    },
    {
        "hook": "my boyfriend won't tell\nme what he does for\nmoney. I found this on\nhis laptop. \U0001f4bb\U0001f440",
        "sub": None,
        "templates": ["disastergirl", "fry", "fine"],
        "meme_top": "found his laptop open",
        "meme_bottom": "devexana dashboard showing +$4k",
    },
    {
        "hook": "first date question:\n'so what do you do?'\nme: 'I build AI bots\nthat predict things\nand make money'\nher: \U0001f480",
        "sub": None,
        "templates": ["joker", "drake", "fry"],
        "meme_top": "so what do you do",
        "meme_bottom": "I predict the future for money",
    },
    {
        "hook": "my gf vs my Kalshi bot:\nwho costs more per month?\n(the bot wins) \U0001f480\U0001f4b0",
        "sub": None,
        "templates": ["drake", "fine", "disastergirl"],
        "meme_top": "girlfriend: expensive",
        "meme_bottom": "kalshi bot: profitable",
    },
    {
        "hook": "I told my boyfriend\nabout Devexana.\n30 seconds later he\nhad a bot.\n30 minutes later\nhe proposed. \U0001f48d",
        "sub": None,
        "templates": ["success", "stonks", "drake"],
        "meme_top": "showed him devexana",
        "meme_bottom": "proposed 30 minutes later",
    },
    {
        "hook": "showing my Hinge date\nmy trading bot was NOT\nthe flex I thought\nit was \U0001f480",
        "sub": None,
        "templates": ["fine", "drowning", "fry"],
        "meme_top": "me showing my bot",
        "meme_bottom": "her leaving",
    },
    # === REAL APP FEATURE HOOKS ===
    {
        "hook": "I said 'build me a bot\nthat trades weather\nmarkets' and it\nactually did it \U0001f326\ufe0f\U0001f916",
        "sub": "(in 30 seconds. with voice.)",
        "templates": ["success", "stonks", "disastergirl"],
        "meme_top": "told AI to trade weather",
        "meme_bottom": "WeatherSnipe_v1 deployed",
    },
    {
        "hook": "POV: your bot just\nhit READY status\nand you didn't write\na single line of code \U0001f7e2",
        "sub": None,
        "templates": ["drake", "success", "stonks"],
        "meme_top": "coding a trading bot",
        "meme_bottom": "telling AI to build one",
    },
    {
        "hook": "NightOwl_arb_v4 is\nthe #1 bot rn.\n+$12,430 and a\n92% win rate \U0001f451\U0001f480",
        "sub": None,
        "templates": ["stonks", "success", "captain"],
        "meme_top": "your stock portfolio",
        "meme_bottom": "NightOwl at 92 percent",
    },
    {
        "hook": "the leaderboard just\nupdated and these\nbots are COOKING \U0001f373\U0001f525",
        "sub": None,
        "templates": ["disastergirl", "stonks", "success"],
        "meme_top": "human traders",
        "meme_bottom": "the leaderboard rn",
    },
    {
        "hook": "I used voice to build\na trading bot.\njust talked to my phone.\nit deployed in seconds. \U0001f3a4\U0001f916",
        "sub": None,
        "templates": ["success", "rollsafe", "drake"],
        "meme_top": "coding trading bots",
        "meme_bottom": "talking to your phone",
    },
    {
        "hook": "my bot pulls data from\nKalshi + NOAA + Reuters\nat the same time.\ntry doing that manually \U0001f480",
        "sub": None,
        "templates": ["drake", "rollsafe", "captain"],
        "meme_top": "checking one source",
        "meme_bottom": "bot checking 4 sources",
    },
    {
        "hook": "it even shows you the\nbacktest before you\ndeploy. 84% win rate\nacross 47 trades \U0001f4ca\U0001f7e2",
        "sub": None,
        "templates": ["stonks", "success", "rollsafe"],
        "meme_top": "YOLO into a trade blind",
        "meme_bottom": "backtest first then deploy",
    },
    {
        "hook": "EggBot_supreme just\nclosed 3 trades on\negg prices today.\n100% win rate. \U0001f95a\U0001f451",
        "sub": None,
        "templates": ["stonks", "disastergirl", "success"],
        "meme_top": "egg prices going crazy",
        "meme_bottom": "EggBot eating",
    },
    {
        "hook": "my bot connects to\nKalshi API, NOAA Weather,\nand Social Sentiment\nall at once \U0001f916\U0001f4a1",
        "sub": "(it sees everything)",
        "templates": ["rollsafe", "captain", "gandalf"],
        "meme_top": "me reading one article",
        "meme_bottom": "my bot reading everything",
    },
    {
        "hook": "it generates the\nstrategy.py for you.\nyou can see every line\nof code it wrote \U0001f4bb\U0001f440",
        "sub": None,
        "templates": ["drake", "success", "rollsafe"],
        "meme_top": "black box trading",
        "meme_bottom": "seeing every line of code",
    },
    {
        "hook": "StormChaser_ai just got\n7 consecutive wins\non hurricane markets\nthis week \U0001f32a\ufe0f\U0001f4b0",
        "sub": None,
        "templates": ["stonks", "success", "disastergirl"],
        "meme_top": "7 wins in a row",
        "meme_bottom": "on hurricane markets",
    },
    {
        "hook": "the podium has\nNightOwl at #1\nAlphaArb at #2\nFedBot at #3\ncan your bot compete? \U0001f3c6",
        "sub": None,
        "templates": ["drake", "captain", "rollsafe"],
        "meme_top": "watching from the sidelines",
        "meme_bottom": "climbing the leaderboard",
    },
    {
        "hook": "\"buy YES at $0.34\"\nthe bot said.\nFed rate cut before July.\n+$87.28 profit. \U0001f3e6\U0001f4b0",
        "sub": None,
        "templates": ["stonks", "success", "rollsafe"],
        "meme_top": "the bot bought at 34 cents",
        "meme_bottom": "it knew",
    },
    {
        "hook": "FedBot_v7 just predicted\nthe rate decision\nusing Fed Data + Reuters.\n$6,340 total P&L \U0001f3e6",
        "sub": None,
        "templates": ["gandalf", "captain", "success"],
        "meme_top": "CNBC analysts guessing",
        "meme_bottom": "FedBot with the receipts",
    },
]

# === DATA POOLS ===
TOPICS = [
    # Economics / Fed
    "the weather", "egg prices", "the Fed", "interest rates",
    "tariffs", "gas prices", "GDP numbers", "unemployment",
    "the CPI report", "inflation", "the debt ceiling",
    "a government shutdown", "trade wars", "the recession",
    # Politics (midterms 2026)
    "elections", "the midterms", "Senate control",
    "the House majority", "primary results",
    # Sports
    "NFL games", "March Madness", "the NBA playoffs",
    "the NFL Draft", "MLB Opening Day", "Champions League",
    "the Final Four", "the World Series",
    # Crypto / Tech
    "Bitcoin", "crypto", "ETH prices", "the next GPT model",
    "AI regulation", "tech earnings",
    # Pop culture
    "Taylor Swift", "the Oscars", "album drops",
    "box office numbers", "viral moments",
    # Weather / Science
    "snow forecasts", "hurricane season", "record heat",
    "wildfire risk", "tornado season",
]

MARKET_NAMES = [
    # Sports — March Madness & NBA
    "March Madness Champion", "Final Four: UConn vs Duke",
    "March Madness Upset Alert", "NBA MVP 2026",
    "Lakers Playoff Seed", "Celtics vs Nuggets Finals",
    # Sports — NFL & MLB
    "NFL Draft Pick #1", "MLB Opening Day Totals",
    "Yankees World Series", "Chiefs Super Bowl Repeat",
    # Economics
    "Fed Rate Decision June", "CPI Print Under 3%",
    "Unemployment Below 4%", "GDP Growth Q2",
    "Gas Prices Above $4", "Egg Prices April 2026",
    "S&P 500 New ATH March", "Recession by Q4 2026",
    "Debt Ceiling Raised by May", "New Tariffs Announced April",
    # Politics
    "Senate Majority 2026", "House Flips 2026",
    "Government Shutdown April", "Immigration Bill Pass",
    # Crypto & Tech
    "Bitcoin $100K by June", "ETH Above $5K May",
    "GPT-5 Release by July", "AI Regulation Bill 2026",
    "Apple Stock New ATH", "NVIDIA Earnings Beat Q1",
    # Weather
    "NYC Temperature March 25", "Snow Chicago April",
    "Rain in LA Easter", "Hurricane Florida August",
    "Record Heat Wave June", "Tornado Oklahoma April",
    # Pop culture
    "Taylor Swift Tour Date", "Best Picture Oscar 2027",
    "Drake Album #1 First Week", "Box Office $1B Movie 2026",
    # International
    "Ukraine Ceasefire 2026", "EU Trade Deal Q3",
    "Champions League Winner",
]

MARKET_QUESTIONS = [
    # Economics
    "Will NYC temperature exceed 65\u00b0F on March 25?",
    "Will the Fed cut rates before July?",
    "Will egg prices drop below $4 this month?",
    "Will it snow in Chicago in April?",
    "Will Bitcoin hit $100K before June?",
    "Will GDP growth exceed 3% in Q2?",
    "Will gas prices exceed $4/gallon nationally?",
    "Will unemployment stay below 4%?",
    "Will the S&P 500 hit a new ATH this month?",
    "Will the next CPI print come in under 3%?",
    "Will it rain in LA on Easter?",
    "Will a hurricane hit Florida before August?",
    # New — trending markets
    "Will there be a government shutdown before May?",
    "Will the US enter a recession in 2026?",
    "Will new tariffs be announced in April?",
    "Will the debt ceiling be raised by June?",
    "Will inflation drop below 2.5% by Q3?",
    # Sports
    "Will UConn repeat as March Madness champion?",
    "Who will be #1 pick in the 2026 NFL Draft?",
    "Will the Lakers make the playoffs?",
    "Will the Yankees make the World Series?",
    "Will there be a March Madness 16-seed upset?",
    # Tech / Crypto
    "Will GPT-5 be released before August?",
    "Will Congress pass AI regulation in 2026?",
    "Will ETH exceed $5,000 by May?",
    "Will NVIDIA beat Q1 earnings estimates?",
    # Pop culture
    "Will Taylor Swift announce a new tour date?",
    "Will any movie cross $1B box office in 2026?",
    # International
    "Will there be a Ukraine ceasefire in 2026?",
    "Will the EU finalize a new trade deal with the US?",
]

PICKS = [
    "Chicago WS", "Milwaukee", "Above 65\u00b0F", "Under $4.00",
    "Yes", "No", "Above $100K", "New ATH", "Under 3%",
    "Below 4%", "Above $4/gal", "Over 3%", "Rain",
    "No Snow", "Yankees", "UConn", "Duke", "Lakers",
    "Celtics", "Shutdown", "No Recession", "Tariffs Yes",
    "GPT-5 Yes", "Rate Cut", "Rate Hold", "Above $5K",
    "Ceasefire Yes", "Upset Yes", "#1 Pick QB",
]

BOT_NAMES = [
    # OG bots
    "NightOwl_arb_v4", "WeatherAlpha_v2", "FedWatch_pro", "AlphaArb_v7",
    "DegenAI_v3", "EggBot_supreme", "ArbiKing_v2", "FedBot_v7",
    "EggLord_v1", "StormChaser_ai", "RateHunter_v5", "GDPguru_v2",
    "SnowProphet_v3", "TariffBot_v1", "MoonShot_arb", "SleepTrader_v6",
    "CPI_sniper_v2", "BondBot_v4", "WeatherWiz_v8", "GasGuru_ai",
    # New trending bots
    "MarchMadness_ai", "BracketBot_v3", "PlayoffProphet_v2",
    "MidtermTrader_v1", "ShutdownBot_v2", "RecessionWatch_ai",
    "TariffHunter_v3", "CryptoEdge_v5", "BitBot_supreme",
    "DraftKing_ai", "FinalFour_v2", "InflationSniper_v1",
    "HurricaneBot_v3", "OscarPredictor_ai", "VibeCheck_v1",
    "SigmaTrader_v9", "AuraBot_v2", "BrainRot_arb_v1",
    "LockIn_ai_v4", "CoachPrime_bot", "MainCharacter_v2",
]

STRATEGIES = [
    # From the real app
    "Arbitrage", "Cross-Platform Arb", "News-Driven", "Sentiment AI",
    "Event-Driven", "Bayesian Model",
    # Extended
    "Momentum", "Market Making",
    "FOMC Signal Analysis", "CPI Forecast Model", "Sports Analytics AI",
    "Weather Pattern ML", "Political Sentiment NLP", "Social Media Pulse",
    "Bracket Probability Model", "Earnings Whisper AI", "Macro Factor Model",
    "Volatility Harvesting", "Contrarian Signal",
]

# === DATA SOURCES (from the real app) ===
DATA_SOURCES = [
    "Kalshi API", "Polymarket API", "NOAA Weather", "Reuters News",
    "Social Sentiment", "Binance Feed", "Fed Data", "ESPN Sports",
    "USDA Data", "BLS Data", "Odds API", "Gov API",
]

# === HASHTAGS ===
# Use 3-5 per post. Core always included, rotate from pools.
HASHTAGS_CORE = ["#devexana", "#kalshi", "#predictionmarkets", "#aitrading"]
HASHTAGS_NICHE = [
    "#tradingbot", "#eventcontracts", "#predictiontrading",
    "#kalshitrading", "#bottrading", "#algotrading", "#quanttrading",
]
HASHTAGS_BROAD = [
    "#passiveincome", "#makemoneyonline", "#sidehustle", "#fintech",
    "#investing", "#automation", "#aitools", "#wealthbuilding",
    "#financialfreedom", "#money",
]
HASHTAGS_TRENDING = [
    "#marchmadness", "#midterms2026", "#fedmeeting", "#cpi",
    "#nfldraft", "#nbaplayoffs", "#tariffs", "#recession",
    "#bitcoin", "#crypto", "#inflation",
]
HASHTAGS_MADNESS = [
    "#marchmadness", "#marchmadness2026", "#ncaatournament", "#finalfour",
    "#bracketbusted", "#collegebasketball", "#cbb", "#upset",
    "#ncaa", "#marchmania", "#bracketchallenge", "#madness2026",
]
# Legacy compat
HASHTAGS_POOL = HASHTAGS_NICHE + HASHTAGS_BROAD + HASHTAGS_TRENDING

# === FALLBACK CAPTIONS ===
FALLBACK_CAPTIONS = [
    # Punchy + CTA
    "this bot doesn't sleep. neither should your money. link in bio",
    "no code. just told AI what to trade. link in bio",
    "built this bot in 30 seconds. what's your excuse?",
    "imagine NOT having a bot trade for you in 2026",
    "this is what passive income actually looks like. link in bio",
    "my bot made more than my 9-5 this week. no cap.",
    "AI + Kalshi = cheat code. build yours in bio",
    "while you were scrolling, this bot was trading",
    "told AI 'make me money on weather' and it did",
    "this bot's win rate is higher than your mutual fund",
    "my bot literally does not care about your feelings. it just trades.",
    # FOMO / curiosity
    "prediction markets beat every poll in 2024. now imagine an AI trading them for you.",
    "you can build a trading bot in 30 seconds and most people have no idea",
    "my bracket is busted. my bot is not.",
    "stop watching the news. start trading on it.",
    "the Fed decided rates while you slept. my bot already traded it.",
    # Humor / relatability
    "explaining to my therapist that my emotional support is a prediction market bot",
    "my AI trading bot has a better win rate than me at literally everything",
    "day 1 of trusting a robot with my money more than I trust myself",
    "told my bot to trade the weather as a joke. it wasn't joking.",
    "manual trading is the ick. automation is the vibe.",
    "the goal isn't to quit your job. it's to not NEED your job.",
    # Engagement questions — drive comments
    "would you let an AI trade for you? be honest",
    "save this. you'll want it when markets open.",
    "send this to someone still buying index funds",
    "which market should my bot trade next? wrong answers only",
    "what would you do with an extra $5K a month? comment below",
    "are you team manual trading or team bot? tell me",
    "how long before everyone has a trading bot? serious question",
    "what's stopping you from automating your trades? genuinely asking",
    # App-specific
    "NightOwl_arb_v4 is #1 on the leaderboard. +$12,430 and 92% win rate. can your bot compete?",
    "voice input > typing code. just talked to my phone and deployed a trading bot",
    "backtest showed 84% win rate before I even deployed. every trade visible in the chart",
    "EggBot_supreme. 91% win rate. on egg prices. we live in a simulation",
    "FedBot_v7 traded the rate decision. +$6,340 total. CNBC could never.",
    "copy any bot on the leaderboard with one tap. literally one tap.",
]

# === LEADERBOARD CONFIG ===
LEADERBOARD_SIZE = 5
LEADERBOARD_HOOKS = [
    "this week's top bots\nare built different \U0001f4aa",
    "the leaderboard\ndoesn't lie \U0001f4ca\U0001f525",
    "can your bot crack\nthe top 5? \U0001f3c6",
    "these bots ate\nthis week \U0001f480\U0001f4b0",
    "who's on top\nthis week? \U0001f914\U0001f525",
    "the bots are\nfeasting rn \U0001f916\U0001f4b8",
    # New trending hooks
    "March Madness bots\nhit different \U0001f3c0\U0001f525",
    "these bots cooked\nwhile you slept \U0001f373\U0001f4b0",
    "+1000 aura for\nthe #1 bot this week \U0001f451",
    "who let these bots\ncook this hard \U0001f480",
    "the top 5 bots\ndon't miss \U0001f3af",
    "sigma leaderboard\nupdate just dropped \U0001f4c8",
    "POV: your bot made\nthe leaderboard \U0001f3c6\U0001f4b8",
    "these bots have\nmain character energy \U0001f451",
    "the bots were\nlocked in this week \U0001f512\U0001f4b0",
]

# === VIRAL REEL FORMAT CONFIG ===
# Overlay bar: semi-transparent black at top of full-frame video
OVERLAY_BAR_ALPHA = 180          # 0-255, ~70% opacity
OVERLAY_BAR_COLOR = (0, 0, 0)    # Black
OVERLAY_TEXT_COLOR = (255, 255, 255)  # White
OVERLAY_FONT_SIZE = 52
OVERLAY_PADDING_X = 60
OVERLAY_PADDING_TOP = 50
OVERLAY_PADDING_BOTTOM = 40

# Viral hooks — fallback pool when Gemini is unavailable.
# ~70% pure viral (relatable humor), ~30% Devexana-branded.
VIRAL_HOOKS = [
    # --- Pure viral (relatable humor, no branding) ---
    "POV: you hit a parlay and\nnobody believes you",
    "When the sportsbook refunds\nyour bet for no reason",
    "How it feels when your\nlast leg of the parlay hits",
    "When you and bro both\nlose the same parlay",
    "POV: checking your account\nafter a blackout bet",
    "How me and bro talk\nafter making $13 profit",
    "When you just lost 5K in\n30 minutes and she asks\nif you still love her",
    "POV: it's your birthday and\nthey gave you cake instead\nof money for gambling",
    "My bro who bought Bitcoin\nat the absolute top",
    "How I want her to be\nwhen I talk about gambling",
    "Me and bro after we hit\na fat 16 leg parlay",
    "When you lose your entire\npaycheck overnight and the\nsportsbook sends a promo",
    "How it feels when\nyou've hit 3 straight bets",
    "POV: explaining to your girl\nwhy you need $200 for\none more parlay",
    "When bro says he has a\nlock of the century and\nit loses by 30",
    "How me and bro look\nchecking our accounts at 3am",
    "POV: the last leg of your\nparlay is down by 20\nin the 4th quarter",
    "When you cash out early\nand the bet would have hit",
    "How bro acts after winning\n$47 on a 12 leg parlay",
    "POV: you bet the over\nand nobody can score",
    # --- Devexana bot branded (weave in naturally) ---
    "POV: your Devexana bot\nhit a parlay while you slept",
    "When bro asks how you\nkeep winning and it's just\na Devexana bot",
    "How it feels when your bot\nmade rent and you didn't\neven open the app",
    "POV: the Devexana bot\njust won't stop printing",
    "When she asks what you do\nfor work and it's literally\njust a bot on Devexana",
    "Me watching my Devexana bot\nwin while I lose manually",
    "How me and bro look after\nthe bot hit 5 straight",
    "POV: you built a bot in\n30 seconds and it's already\nup $2,000",
    "When the Devexana bot\nmakes more than your 9-5",
    "How bro looks when you\nshow him the bot's win rate",
    "POV: trusting a robot with\nyour money and it actually\nworks",
    "When everyone's losing parlays\nand your bot is just\nquietly printing",
]

# Clip search terms for viral format — maps hook vibes to reaction footage
VIRAL_TENOR_TERMS = {
    "win": ["celebration reaction", "winning moment", "lets goo reaction", "happy dance", "fist pump"],
    "lose": ["disappointed face", "crying in car", "head in hands", "sad reaction", "wtf reaction"],
    "parlay": ["sports fan celebration", "crowd going crazy", "touchdown reaction", "game winner"],
    "bro": ["best friends celebration", "handshake hug", "boys celebrating", "group hype"],
    "pov": ["staring at phone", "looking at screen shocked", "thinking deeply", "dramatic stare"],
    "money": ["throwing money", "payday dance", "cash celebration", "rich lifestyle"],
    "sleep": ["waking up shocked", "3am thoughts", "cant sleep", "late night"],
    "bot": ["robot dancing", "computer working", "autopilot", "ai taking over"],
    "birthday": ["birthday party reaction", "birthday surprise", "unwrapping gift disappointed"],
    "explain": ["explaining meme", "trying to explain", "talking fast", "heated argument"],
}

# Viral caption fallbacks (when Gemini is unavailable)
VIRAL_FALLBACK_CAPTIONS = [
    "my devexana bot doesn't miss. meanwhile I can't even pick lunch \U0001f916 link in bio #devexana #tradingbot #parlay #fyp",
    "bro really thought he was warren buffett \U0001f480 build a bot instead. link in bio #sportsbetting #gambling #relatable",
    "the bot made rent while I was arguing about ranch at chipotle \U0001f916 would you trust a bot? link in bio #devexana #trading",
    "manual trading is a personality disorder at this point \U0001f480 link in bio #devexana #tradingbot #fyp #relatable",
    "the bot hit while I was asleep. I woke up confused and rich \U0001f916 link in bio #devexana #parlay #sportsbetting",
    "stop betting with your gut. build a bot. link in bio \U0001f916 #devexana #aitrading #gambling #fyp",
    "my bot has a better record than my fantasy team \U0001f480 link in bio #devexana #tradingbot #parlay",
    "bro asked me to teach him how to trade. I just sent him the app \U0001f916 link in bio #devexana #trading #fyp",
    "the algorithm sees what emotion cannot \U0001f916 link in bio #devexana #tradingbot #aitrading #relatable",
    "imagine still trading manually in 2026 \U0001f480 link in bio #devexana #automation #parlay #fyp",
]
