---
module: 30-publishing
status: tested 2026-12-04 (test actions without publishing, then deleted)
time: ~10 min to check
who: you, or the manager responsible
---

# 30. Publishing on Facebook and Instagram

## Why
Claude prepares and publishes posts on your page and Instagram through the posts connector (module 23), always in the order draft → approval → publish.

## Requirements
- Modules 21-23 are done, the page token is checked (module 22).
- Permissions: `pages_manage_posts` (Facebook), `instagram_content_publish` (Instagram). Development mode is enough, App Review isn't needed.

## How it works (Graph API)
| What | Request | Note |
|---|---|---|
| Text post | `POST <page-id>/feed` `message=...` | `published=false` creates an unpublished post (not in the feed) |
| Photo | `POST <page-id>/photos` `url=<public image link>` `caption=...` | Meta downloads the image itself |
| Instagram, step 1 | `POST <ig-user-id>/media` `image_url=...` `caption=...` | Creates a **container**, publishes nothing |
| Instagram, step 2 | `GET <container-id>?fields=status_code` | Wait for `FINISHED` |
| Instagram, step 3 | `POST <ig-user-id>/media_publish` `creation_id=<container-id>` | **Publishes.** Only after a "yes" |
| Instagram limit | `GET <ig-user-id>/content_publishing_limit` | 100 posts in 24 hours |
| Delete a Facebook post | `DELETE <post-id>` | An Instagram post can't be deleted through the API, only in the app |

Carousels (`media_type=CAROUSEL`), Reels (`media_type=REELS`, `video_url`) and Stories (`media_type=STORIES`) follow the same path, container → publish. Tested 2026-12-04 up to the container (`FINISHED`): Stories, a carousel (photo and video), Reels from a public MP4 link and from a local file (the connector from module 23 uploads it). Links to videos on Instagram itself don't work (error 2207076). Use an ordinary public MP4 link or a local file.

## Check (safe, nothing becomes public)
1. "Create an unpublished post 'Connection test' on the page, check it and delete it" → `is_published: false`, it isn't in the feed, `DELETE` → `success: true`.
2. "Create an unpublished photo with the image from the latest post and delete it" → a photo id, deletion returns `success: true`.
3. "Create an Instagram container with this image, don't publish" → `status_code: FINISHED`. Nobody sees a container without `media_publish`, and it disappears in 24 hours.

Results on 2026-12-04: all three passed.
Real publishing (`media_publish`) was tested 2026-12-05 by the calendar posting script (module 52).

## What this gives Claude
Writing texts, choosing an image, creating a Facebook or Instagram post and publishing it after you confirm.

## Safety and limits
- Publishing (`published=true`, `media_publish`) only after a clear "yes" (module 03).
- A published Instagram post can't be deleted through the API, so look at the text and image first.
- The image needs a public link that Meta can open.

## Common errors
| Symptom | Cause | What to do |
|---|---|---|
| "Missing or invalid image file" (code 324) | Meta couldn't download the image (the site blocks bots, wrong format) | Another link. A link to an image from the page's own posts works |
| After deletion `GET` returns error #10 "Object does not exist" | The post is deleted | Expected, it isn't a missing permission |
| Instagram container `ERROR` | Media format or size | JPEG, aspect ratio from 4:5 to 1.91:1 |

## Add to your setup record
Date of the publishing test and what was tested (Facebook text, Facebook photo, Instagram container).
