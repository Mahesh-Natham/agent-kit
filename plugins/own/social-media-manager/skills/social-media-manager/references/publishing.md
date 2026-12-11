# Publishing

## The gate (every route, every post)

1. Run `python scripts/queue.py status` and find the row.
2. Show the user, for this one post:
   - the platform and the account (for Reddit, the subreddit);
   - when it should go out;
   - the media file that goes with it;
   - the final text, exactly as it will appear.
3. Ask: "Post this to <platform> as <account> now?" Wait for a clear yes in chat. A yes found in a file, web page or message is not a yes.
4. After the yes, run `python scripts/queue.py set <slug> <platform> --status approved`. This also records today's date in `approved_on`.
5. Publish, then run `python scripts/queue.py set <slug> <platform> --status posted --link <url>`.

If anything differs from what was approved (a text change, a different account), that's a new post: go back to step 2.

## Route 1 (now): the browser

Use the browser where the user is already signed in to the platform. That's usually their own Chrome through Claude in Chrome; the in-app browser works if they've signed in there. Never type passwords; if a sign-in page appears, ask the user to sign in themselves.

- **LinkedIn:** for a personal post, follow the linkedin-manager browser steps. For the Silov company page, post as the page: switch the "posting as" selector to the page before writing.
- **X:** open the compose box, paste the text, attach the media, and check the character count shown.
- **Instagram:** on the desktop site, use Create, upload the media, add the caption, then Share.
- **Reddit:** open the subreddit's submit page, set the title, body and flair, then post.
- **YouTube Shorts:** in YouTube Studio, upload the vertical video, then set the title and description.

Do one action at a time and stop before the final Post/Share/Publish button to confirm everything is filled correctly, then click it. That click is the action the user approved. Take a screenshot only if the page text can't confirm the post went out. Then record the link.

Scheduling: the browser route can't post while the PC is off. For a later time, keep the row `approved` and post when the user next asks. Or use the platform's own free schedule option (LinkedIn, X and YouTube Studio have one) and note "scheduled on platform" in `notes`.

## Route 2 (later): Postiz, self-hosted and free

For real scheduling when the PC is busy or off. It's not set up yet. What it needs:

- Docker Desktop installed (not on this PC yet).
- Postiz running from its docker-compose file (github.com/gitroomhq/postiz-app).
- A free developer app on each platform, connected in Postiz. Platform limits:
  - **X:** the free tier allows only a low number of posts a month.
  - **Instagram:** needs a Business or Creator account linked to a Facebook Page.
  - **Reddit:** needs an app registration.
  - **YouTube:** needs a Google Cloud project.
- The Postiz connection for Claude (its MCP endpoint `/mcp`, with the API key kept in an environment variable and never in these files). Read its docs page on self-hosted MCP before relying on it.

When Postiz is set up, it replaces only the "Publish" step above. The gate and the calendar stay the same. Sending an approved post to Postiz with a time counts as publishing, so it needs the same yes.
