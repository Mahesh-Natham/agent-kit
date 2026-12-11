# Social media manager: what to reuse, what's missing, what to skip

_Date: 2026-12-11_

## What already exists

| Source | Good for | Use it how |
|---|---|---|
| LinkedIn manager (your skill) | Your personal LinkedIn voice, the public/private rule, "show exact text and get a yes before posting", `[ADD: …]` / `[CHECK: …]` gaps instead of invented facts, learned-preferences list, post tracker, content plan | **Reuse as is.** The new skill calls it for every LinkedIn draft and never rewrites it. |
| Postiz (open source, self-hosted) | Publishing and scheduling to LinkedIn, Instagram, X, Reddit, YouTube and more, from one place, with a public API and a Claude connection | **Publishing engine** (optional, see "Publishing route" below). |
| Social Media Skills pack (106 skills) | Platform know-how: Reddit marketing, YouTube Shorts, X, Instagram, hooks, repurposing, platform specs | **Ideas only.** Not installed; the new skill carries its own short per-platform rules. |
| Marketing pack (Anthropic) | Brand review, campaign plans | **Ideas only.** |
| MoneyPrinterV2 / AI Content Factory | Automated short videos | **Later phase** (video), alongside your video-editing skill. |

## What's missing today (the new skill adds this)

1. **One idea → many platforms.** The LinkedIn manager only writes LinkedIn. Nothing turns one idea into X, Instagram, Reddit and YouTube Shorts versions.
2. **One calendar for all platforms**, kept as a file you can open (CSV + Markdown).
3. **Platform rules in one place:** length limits, hashtags, image/video sizes, Reddit subreddit rules, the YouTube Shorts title and description.
4. **A publish queue with a hard approval gate:** every post shows the final text, platform and time, and nothing goes out without a yes for that single post.
5. **A Silov company voice** next to your personal voice, so company posts read as a finished industrial product.

## What to skip

- Paid or hosted schedulers (Ayrshare, PostSyncer, SocialClaw, Posty): they cost money.
- Copying code from repos: we borrow ideas only, so licences don't bind us.
- Auto-posting, bulk actions, auto-likes or auto-comments: these break platform rules and the approval rule.

## Publishing route: what "free" really costs in setup

Docker is **not installed** on this PC (Node 22 and Python 3.12 are).

| Route | Cost | Setup | Notes |
|---|---|---|---|
| **A. Browser posting** (Claude opens the platform in your browser, fills the post, you approve, it clicks Post) | Free | None | Same way your LinkedIn manager already posts. One post at a time, no scheduling while the PC is off. |
| **B. Postiz on this PC** | Free | Install Docker Desktop, run Postiz, and register a free developer app on each platform (LinkedIn, X, Meta for Instagram, Reddit, Google for YouTube) | Real scheduling. Instagram needs a Business/Creator account linked to a Facebook page; the X free tier allows only a small number of posts per month. |

Suggested: start with **A**, with the skill written so that **B** plugs in later without changing anything else.
