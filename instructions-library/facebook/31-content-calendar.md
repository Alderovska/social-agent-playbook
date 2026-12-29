---
module: 31-content-calendar
status: tested 2026-12-04 (scheduling a Facebook post, then deleting it)
time: ~15 min to set up
who: you, or the manager responsible
---

# 31. Content calendar with Claude

## Why
Claude plans posts ahead: writes the texts, schedules them on Facebook and shows what is already planned.

## Requirements
- Module 30 is done.

## Steps
1. Give Claude a topic, a tone and a frequency ("3 posts a week, Tuesday / Thursday / Saturday, 10:00 Kyiv time").
2. Claude prepares a table: date, time, platform, text, image. You edit and approve it.
3. Facebook: Claude schedules each post:
   `POST <page-id>/feed` with `message`, `published=false`, `scheduled_publish_time=<unix time>` (10 minutes to 30 days ahead).
4. See the schedule: `GET <page-id>/scheduled_posts`. The same list is in Meta Business Suite → Planner.
5. Remove from the schedule: `DELETE <post-id>`.

## Instagram
The Graph API can't schedule Instagram posts. Your options:
- schedule them by hand in Meta Business Suite with Claude's texts
- a scheduled task in Claude (module 50) that prepares the post at the right time and asks for your "yes"
- the calendar script from module 52, which publishes rows you approved

## Check
"Schedule a test post for tomorrow, show the list of scheduled posts and delete it" → the post is in `scheduled_posts` with `is_published: false`, and after deletion the list is empty.
Test on 2026-12-04: passed.

## Safety
A scheduled post goes out by itself. Schedule only approved texts. Approval means your "yes" to the whole table or to each post.

## Common errors
| Symptom | Cause | What to do |
|---|---|---|
| "scheduled publish time is invalid" | Less than 10 minutes or more than 30 days ahead | Change the time |
| The time is off by a few hours | The time zone wasn't converted | Claude has to convert your local time to unix time |

## Add to your setup record
Where the calendar lives (sheet, document), who approves it.
