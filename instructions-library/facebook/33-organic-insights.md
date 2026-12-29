---
module: 33-organic-insights
status: tested 2026-12-04, again 2026-12-09 (Graph API v27.0)
time: ~10 min
who: you, or the manager responsible
---

# 33. Page and Instagram stats

## Why
Claude puts together a regular report on your page and Instagram: reach, views, interactions, best posts.

## Requirements
- Modules 21-23. Permissions: `read_insights`, `pages_read_engagement`, `instagram_manage_insights`.

## Working metrics (tested)
**Page:** `GET <page-id>/insights?metric=...&period=day&date_preset=last_28d`
- `page_media_view`, `page_total_media_view_unique` (instead of the retired `page_impressions*`)
- `page_views_total`, `page_post_engagements`, `page_follows`, `page_daily_follows_unique`

**Facebook post:** `GET <post-id>/insights?metric=post_media_view,post_total_media_view_unique,post_clicks,post_reactions_by_type_total`

**Instagram account:** `GET <ig-user-id>/insights?metric=reach,views,accounts_engaged,total_interactions,profile_links_taps&period=day&metric_type=total_value&since=<unix>&until=<unix>` (up to 30 days per request)
Profile: `GET <ig-user-id>?fields=username,followers_count,media_count`

**Instagram post:** `GET <media-id>/insights?metric=reach,views,likes,comments,saved,shares,total_interactions`

## Steps
1. "Make a 28-day report on the page and Instagram: reach, views, interactions, top 3 posts, comparison with the previous period."
2. Compare one or two numbers with Meta Business Suite → Insights.
3. Make the report regular (module 50).

## Check
Tested 12.2026: reach, views, accounts_engaged and interactions for 28 days come back, and so do metrics for single posts, Reels and pages.
- With `period=days_28` the page returns one value per day, each already a sum for the 28 days ending that day. Use the **last** value in the report, not the sum of the series.
- For Facebook posts `post_impressions*` are retired too. `post_media_view` (views) and `post_total_media_view_unique` (unique viewers) work.

## Common errors
| Symptom | Cause | What to do |
|---|---|---|
| "must be a valid insights metric" | The metric is retired | See the list above, current metrics are in the Graph API docs |
| `follows_and_unfollows` is empty | It needs `breakdown=follow_type` | Add the parameter or skip the metric |
| Zeros for the page | The page is inactive | Check in Business Suite |
