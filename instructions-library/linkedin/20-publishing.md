---
module: 20-publishing
status: a text post was published on a real account (2026-12-29); image, link and deleting not tested
time: as needed
who: profile owner
---

# 20. Publishing posts

## Why
Day-to-day work: Claude prepares the text, image or link and publishes it on your profile.

## Requirements
Module 13 is done.

## How it works
LinkedIn has no unpublished state, so the order is always the same:
1. Claude shows the exact text, the image or link if there is one, and the visibility (`PUBLIC` for everyone, `CONNECTIONS` for your connections).
2. You say "yes" to that specific post.
3. Only then does Claude call `linkedin_create_post` with `confirm=true`, and the post is public at once.

Without your "yes" Claude calls the tool without `confirm`. That's a dry run: nothing is published, you only see what would be sent.

## Post types
- **Text.** Just `commentary`, the post text.
- **Image.** First `linkedin_upload_image` (a file or a public URL), then `linkedin_create_post` with the `image` URN it returned.
- **Link card.** `linkedin_create_post` with `article_url`, plus your own card title and description if you like.

## Deleting
`linkedin_delete_post` also goes dry run → "yes" → `confirm=true`. It can't be undone. The post may stay visible in the feed for a while because LinkedIn caches it.

## Style and content rules
If you filled in module 21, Claude checks each draft against it before showing it to you: content mix, green and red zones, tags, hashtags, language, NDA. If module 21 is empty, there is no such check.

## Check
One real post is on your profile, and its text matches exactly what Claude showed before your "yes".

## Safety and limits
- LinkedIn's API has no scheduling and no drafts. For a "later" post, prepare the text in advance and tell Claude to publish it when the time comes.
- The connector can't list your posts (module 62), so Claude can't look up what you've already published. The board can (modules 22 and 33).

## Common errors
| Error | Cause | What to do |
|---|---|---|
| 422 when creating a post | The text or a field doesn't match the Posts API | Show Claude the exact error. The API version (`LINKEDIN_API_VERSION`) may be out of date, see module 62 |
| The image is missing | `linkedin_upload_image` wasn't called first, or the URN wasn't passed on | Repeat both steps |
| The post is still in the feed after deleting | LinkedIn's cache | Wait, the connector is fine |
