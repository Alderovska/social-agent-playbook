---
name: fb-creative-brief
description: Brief for Facebook and Instagram ad creatives - angles, promises, hooks, formats, based on account data, customer reviews and competitors' ads in the Meta Ad Library. Use when asked for a "creative brief", "ad ideas", "what should we test", "new creatives".
---

# Creative brief for Meta

Goal: give a designer, a video editor or an AI generator a clear task where every idea rests on data, not on taste.

## Input (ask for what's missing in one question)
1. Product and offer: what we sell, price, main benefit, how we differ.
2. Audience: who buys, their fears and objections. Sources in order: reviews, comments under posts (posts connector, module 32), direct messages if the person provided them.
3. Account data: if there was a recent `fb-ad-audit`, take its conclusions. If not, briefly read the best and worst ads with `ads_get_ad_entities`.
4. Competitors: `ads_library_search` by niche keywords and the names of 3-5 competitors, country from the setup record, `ad_active_status=ACTIVE`. Keyword search is fuzzy: check `page_name`, then search by `page_ids`.
   - The tool returns only the page, link title, dates (Unix seconds, convert them) and `ad_snapshot_url`. No text, format or images. To see them, open `https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country=<COUNTRY>&view_all_page_id=<page_id>` in a browser and read the page as text. Without a browser, give the person this link and work with what you have.
   - Look for ads running longer than 30 days (from `ad_delivery_start_time` to today): a sign they pay off. Results go from new to old, so if `estimated_total_count` is larger than `limit`, the oldest may be missing.
   - If there are no long-running ads (common in sale season), say so and take angles from repeated themes in recent ads, without concluding that they pay off.
5. Brand: tone, forbidden words, niche restrictions (Meta has strict rules for medicine, finance and weight loss).

## How to build the brief
1. **Angles:** 3-5 different reasons to buy. One angle = one thought, for example "saves time", "fear of choosing wrong", "status". For each, name its source (a review quote, a number from the account, a competitor's ad).
2. **2-3 hooks per angle:** the first 1-3 seconds of video or the first line of text. The hook must work without sound.
3. **Format:** static 1:1 or 4:5, carousel, 9:16 video for Reels and Stories, UGC (a person on camera), product demo, before/after (only where Meta's rules for the niche allow it).
4. **Priority:** first the angles the account doesn't have yet but long-running competitor ads or customers' words do.
5. **Test:** how many variants in the first wave (3 angles × 2 hooks recommended), what counts as a win (metric and threshold), how many days to wait.

## Don't
- Don't copy competitors' texts, visuals or scripts. From the Ad Library take only observations: angle, format, how long it has run.
- Don't invent reviews, numbers or customer results.
- Don't promise medical, financial or "guaranteed" results.

## Result
Fill in `brief-template.md` from this folder. At the end offer copy (`fb-ad-copy`), Reels scripts (`fb-reels-script`) or a campaign draft (`fb-campaign-draft`).
