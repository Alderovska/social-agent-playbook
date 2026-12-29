---
module: 52-autoposting
status: "tested 12.2026 on a Mac: a test without publishing, the timer, the first real post"
time: ~20 min to install
who: you (Claude can do the installation)
---

# 52. Calendar posting (Facebook + Instagram)

## Why
Posts from your content calendar go out by themselves at the right time on your Facebook page and Instagram. You only approve rows in the calendar.

## First: is Meta Business Suite enough?
Business Suite (Planner → Create post) can already publish one post to Facebook and Instagram and schedule it about 29-30 days ahead. You need neither a Meta app nor a script for that.

| Situation | What to use |
|---|---|
| You write a post and schedule it yourself | **Business Suite** |
| A few posts a week, written by a person | **Business Suite** |
| Claude writes posts in batches, the calendar is a file or a sheet | **Calendar posting (this module)** |
| You need approval in a table, a log, one scheme for several brands | **Calendar posting** |
| Scheduled Instagram posts without Business Suite | **Calendar posting** (the Graph API can't schedule Instagram, so the script publishes at the right minute) |

## Requirements
- Modules 21-22 (Meta app, page tokens in `~/.config/<company>/meta-tokens.env`) and 30 (publishing tested).
- A Mac with Python 3.9+ (`/usr/bin/python3`; if it's missing, `xcode-select --install`).

## Where to run it
| Option | Pros | Cons | When |
|---|---|---|---|
| **Mac + launchd** (the macOS timer) | Free, tokens stay on your computer | No posts while the Mac is off or asleep | **To start with, one brand** |
| A cheap server (VPS, ~4-6 €/month) | Always on | Setup, tokens on the server | Many posts or several brands |
| A Claude scheduled task (module 50) | Claude can write texts and ask for your "yes" | The cloud network may not reach Meta, you'd have to give it tokens, each run uses your limits | Preparing content, not publishing |

Start with a Mac and move the same script to a server later if you need to.

## How it works
The `autopost/` folder (in this repository: `automations/autopost/`):
- `calendar.csv`: the content calendar
- `settings.env`: mode (`dry-run` or `live`), time zone, path to the tokens
- `autopost.py`: the script. `install.sh` / `uninstall.sh` turn the timer on and off (every 5 minutes)
- `logs/autopost.log`: the log

### Calendar (`calendar.csv`)
| Column | What to write |
|---|---|
| `id` | Row number (anything unique) |
| `publish_at` | Time in the time zone from `settings.env`: `2026-12-10 10:00` |
| `platforms` | Separated by `;`: `fb_brand`, `ig_brand` (@example_brand), `fb_blog`, `ig_blog` (@example_blog) |
| `text` | Post text (can have several lines) |
| `image_url` | Name of a JPEG file in `images/` or a public `https://` link. Required for Instagram |
| `image_ig` | Optional: a separate image for Instagram (for example cropped to 4:5, because the Instagram feed doesn't accept vertical 9:16) |
| `status` | `draft` → you set `approved` → the script sets `published` / `error` / `missed` |
| `result`, `published_at`, `note` | Filled in by the script (post ids, time, error) |

**Only** `approved` rows are published. Without your approval a row won't go out, even in `live` mode.

## Steps
1. Copy the folder to your Mac (for example `~/Claude/Projects/autopost`). Copy `settings.env.example` to `settings.env` and `calendar.example.csv` to `calendar.csv`.
2. Check: `python3 autopost.py check` → the calendar is OK, every platform says `OK`.
3. Safe test of one row: `python3 autopost.py test <id>` → on Facebook it creates an **unpublished** post and deletes it at once, on Instagram it creates a container **without publishing**. The calendar doesn't change.
4. Timer: `bash install.sh` → in `dry-run` mode the log shows what *would* be published.
5. First real post: an approved test row → set `MODE=live` in `settings.env`.

## Check
- `python3 autopost.py run --dry-run --now "2026-12-10 10:05"` shows the rows that would go out at that time.
- `launchctl list | grep autopost` shows the job.
- In `live` mode `logs/autopost.log` is **silent** when there's nothing to publish. Silence doesn't mean the timer is broken. The sign that it works: the modification time of `logs/.lock` changes every 5 minutes (`ls -la logs/.lock`).

## What this gives Claude
Claude writes posts in batches straight into `calendar.csv` with the status `draft`. You review them and set `approved` (or tell Claude "I approve rows 3-7"), and the rest happens by itself.

## Advice before publishing (Meta's monetization rules)
Before you set a row to `approved`, run `python3 autopost.py review` (all drafts) or `review <id>`. The script warns about things that reduce reach or threaten monetization: engagement bait ("smash like", "tag a friend", "comment yes"), clickbait, too many hashtags, long text with hashtags, links on Instagram, CAPITAL LETTERS, repeated text, wrong proportions or low photo quality. At the end it shows a checklist for your own eyes: watermarks, originality, someone else's music, "Paid partnership".
- Warnings **don't block** publishing. They are also written to the log.
- The rules are in `rules/content-rules.json` (phrases in English and Ukrainian, limits, checklist), with explanations and sources in `rules/monetization-checklist.md`. To add phrases in your language or change a limit, edit the JSON.
- When Claude prepares calendar rows, it runs `review` itself and shows the warnings with the draft.

## Safety and limits
- Tokens are read from the file and don't get into the log or the calendar.
- A missed post (the Mac slept longer than `MAX_LATE_MINUTES`, 3 hours by default) is **not** published late. It gets the status `missed` and waits for new approval.
- The script saves the result after each platform, so running it again doesn't create a duplicate. To retry after an error, set the row to `approved` again. Platforms already published are skipped.
- An Instagram post can't be deleted through the API. Check the text and image before you approve.
- If the calendar is open in Excel, don't save it at the minute of publishing, because the script may overwrite the file.
- A local image for Instagram is uploaded for a moment to the linked Facebook page as an unpublished photo, so that Instagram can fetch it, and is then deleted.
- Not supported yet: carousels, Reels, Stories.

## Common errors
| Symptom | Cause | What to do |
|---|---|---|
| `error`: `ig_... needs image_url` | Instagram without an image | Add an image |
| `error`: code 324 / 9004 | Meta couldn't download the image | Another link (JPEG, public) |
| `missed` | The Mac was off or asleep | A new time + `approved` |
| `error`: code 190 | The token is invalid or revoked | Module 22, renew the token |
| Nothing in the log | The timer isn't installed | `bash install.sh` |

## Add to your setup record
Where the folder is, which computer or server runs it, the mode (`dry-run`/`live`), who approves rows.
