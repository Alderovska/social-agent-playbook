---
name: fb-campaign-draft
description: Builds a Meta ad campaign as a draft in Ads Manager through the Ads MCP from a brief and a naming scheme - campaign, ad sets, ads, no launch. Use when asked to "build a campaign", "create an ad", "set up the ads in the account", "campaign draft".
---

# Meta campaign draft

Everything is created only as a draft. Publishing a draft starts delivery and spending at once, so a person does it, or Claude after a clear "yes" (modules 03, 41).

## 0. May you create anything
If the setup record has no ad account ID or page ID, or you have no agreed access to the account, only write the plan from step 1 as a document. Don't call `ads_create_*`.

## 1. Plan before creating
Collect this and show it to the person in one block, before any `ads_create_*` call:
- Ad account (name and ID from the setup record), page and Instagram (IDs from the setup record).
- Campaign goal and optimization event. A dataset (pixel) if the goal is conversions.
- Budget: daily or lifetime, at campaign level (Advantage) or ad set level. Check the account minimum (`min_daily_budget` from `ads_get_ad_accounts`).
- Start and end dates.
- Ad sets: location, age, gender, audiences (custom, lookalike, broad), placements (Advantage+ by default).
- Ads: creative (file or link), copy from `fb-ad-copy`, button, link with UTM.
- Names: `<Brand>_<Goal>_<Location>_<DDMMYY>`, ad set `..._<Audience>`, ad `..._<Creative>`.

Default UTM: `utm_source=meta&utm_medium=paid&utm_campaign={{campaign.name}}&utm_content={{ad.name}}`.

Wait for the plan to be confirmed ("yes, create the draft"). This isn't permission to publish.

## 2. Creating
1. Creatives: `ads_creative_upload_media` (from a link) or `ads_create_upload_url` → `ads_finalize_upload` (a file). For video wait for the status ready.
2. `ads_create_campaign` → `ads_create_ad_set` → `ads_create_creative` → `ads_create_ad`.
3. Fix an error and retry once. If it fails again, stop and show the person the error text.

## 3. Checking
- `ads_get_ad_entities` with `object_state=draft`: everything is there, `active_errors` is empty.
- `ads_get_ad_preview` or `ads_get_ad_preview_screenshot` for each ad: show it to the person.
- Run `fb-creative-qa` on each ad.

## 4. Summary for the person
A table: what was created (name, level, status DRAFT), budget, dates, preview, QA result. The last line: "To launch, write 'publish <name>'. Once published, the campaign starts spending its budget at once."

## Forbidden
- `ads_activate_entity` without a separate "yes" to publishing, with the campaign name.
- Changing or deleting existing campaigns.
- Guessing page, account or dataset IDs.
