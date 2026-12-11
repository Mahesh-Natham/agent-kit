# Platform rules

Limits change; if a platform refuses a post, trust the platform and update this file.

## LinkedIn
- Up to 3,000 characters. Only about the first 200 show before "see more", so the hook must stand on its own there.
- Plain text with real line breaks; markdown shows up literally.
- 0–3 hashtags at the end. Links in the post body can reduce reach; putting the link in the first comment is common.
- Best for: results, lessons learned, product applications, hiring, papers.

## X (Twitter)
- 280 characters per post on a standard account. For more, write a thread: number the posts (1/5), and make post 1 work alone.
- 0–2 hashtags; never stack them.
- Lead with the result or the surprising number. Cut every word that isn't doing work.
- Images: 16:9 or 1:1.

## Instagram
- A post needs an image, a carousel (up to 10 slides; 1080×1350, 4:5, fits the feed best) or a Reel (1080×1920, 9:16).
- Caption up to 2,200 characters; only the first line or two show, so lead with the hook.
- Links in captions are not clickable: say "link in bio" if needed.
- 3–5 specific hashtags at the end beat 30 generic ones.
- Best for: hardware photos, lab and build process, short demo clips, carousel explainers (one idea per slide).

## Reddit
- **Subreddit rules come first.** Read the target subreddit's rules and recent top posts before drafting; many ban self-promotion or require a flair. Note the subreddit and its key rules in `brief.md`, and remind the user to check them before posting.
- Title up to 300 characters: plain and informative, no clickbait. The body supports markdown.
- Write as a person sharing something useful or asking a real question, not as an ad. Disclose the connection to Silov when posting about Silov work. Promotion that doesn't add value gets removed and can get the account banned.
- No hashtags. Be ready to reply to comments.
- Likely fits: r/PowerElectronics, r/ECE, r/electricvehicles, r/hydrogen, r/AskEngineers (questions only). Check each one's rules.

## YouTube Shorts
- Vertical 9:16 video, up to 3 minutes (shorter usually performs better). The first second must show the thing itself.
- Title up to 100 characters: what it is plus the hook. The description can be longer; put links and context there.
- `#Shorts` in the title or description is optional.
- The video comes from the user (or `vidsmith-frame`); this skill writes the title, description, hook line and an on-screen text plan.

## Optional later
- Facebook, Threads, Bluesky or Mastodon can be added the same way: add a section here and a column value in `calendar.csv`.
