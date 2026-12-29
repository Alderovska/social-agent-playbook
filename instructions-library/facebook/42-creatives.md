---
module: 42-creatives
status: uploading an image from a link tested 12.2026
who: whoever runs the ads
---

# 42. Creatives

## Why
Uploading images and video, making variants, previewing ads.

## Requirements
- Module 20: the Meta Ads MCP is connected in Claude, and your account has `is_ads_mcp_enabled: true` (ask "Show my ad accounts").
- The rules from module 03: everything new is created as a draft in Ads Manager. Publishing (it starts delivery at once), budgets and deleting need your "yes".

## Tools
`ads_create_upload_url` / `ads_creative_upload_media` → `ads_finalize_upload` (uploading), `ads_get_ad_images`, `ads_get_ad_videos`, `ads_create_creative`, `ads_creative_create_image_variations`, `ads_get_ad_preview`.

## Check
"Upload this image to the account as TEST-Claude-<date>" → `ads_creative_upload_media` with `upload_source=URL`, `media_type=IMAGE` → returns a `hash`, dimensions and the status ACTIVE. Then "Show the images in the account" (`ads_get_ad_images`).
An image from a link uploads in seconds. Nobody sees it in the library until an ad uses it, and it costs nothing.

## Deleting
"Delete the image TEST-Claude-<date> from the library" → `ads_delete_local_ad_image` with `image_hash` → `success: true`. `ads_get_ad_images` no longer finds it by name. Tested 2026-12-05.

## Details
- The link has to return the file itself. Google Drive, Dropbox or Canva links that need a login don't work.
- A file from your computer: `ads_create_upload_url` → upload → `ads_finalize_upload` (or `LOCAL_FILE`, if your Claude client supports a file picker).
- Video is processed after uploading. Use it only when the status is `ready`.
