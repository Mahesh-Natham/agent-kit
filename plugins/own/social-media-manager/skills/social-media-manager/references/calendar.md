# The calendar (`calendar.csv`)

One row per post, per platform. It's both the plan and the queue.

| Column | Meaning |
|---|---|
| `date` | Planned day, `YYYY-MM-DD` |
| `time` | Planned local time, `HH:MM` (blank = any time that day) |
| `owner` | `silov` or `personal` |
| `platform` | `linkedin`, `x`, `instagram`, `reddit`, `youtube-shorts` |
| `account` | Which account, e.g. `silov-company-page` or `personal` (or a subreddit for Reddit, e.g. `r/PowerElectronics`) |
| `slug` | Folder name under `posts/`, e.g. `2026-12-15_pv-emulator-demo` |
| `pillar` | Content theme (see below) |
| `status` | `idea` → `draft` → `approved` → `posted` (or `dropped`) |
| `approved_on` | Date the user said yes to this exact post |
| `link` | URL after posting |
| `notes` | Anything else, short |

Use `python scripts/queue.py add ...` and `python scripts/queue.py set ...` to change rows, so the file stays valid. Run `python scripts/queue.py --help` for the options.

## Planning a week or month

1. Ask (or read from `ideas.md`) what's actually happening: products, tests, papers, events, videos on hand. Plan around real material; an empty slot is better than a filler post.
2. Balance the content themes (pillars) across the period. Default themes:
   - **Silov:** product in use · how it works (explainer) · behind the build · customer problem solved · company news
   - **Personal:** research made simple · building things · lessons learned · career and community
3. Suggested pace, unless the user says otherwise:
   - LinkedIn 2–3 a week per owner;
   - X 3–5 a week (often cut down from the LinkedIn point);
   - Instagram 1–2 a week (needs media);
   - Reddit only when there's something genuinely useful;
   - Shorts when a clip exists.
4. Show the plan as a compact table (date | owner | platform | idea | pillar), get a yes, then add the rows as `idea`.
