---
name: fb-ad-audit
description: Audit of a Meta (Facebook, Instagram) ad account using Ads MCP data - what works, what burns budget, creative fatigue, what to change. Use when asked to "audit my Meta ads", "audit the ad account", "review my Facebook ads", "why are leads so expensive", "what's wrong with my ads".
---

# Meta ad account audit

Reading only. Don't change anything in the account within this skill. Reply in the person's language.

## Before you start
1. Take the account name and ID from the setup record (module 01). If there is none, call `ads_get_ad_accounts` and ask which account to use. Don't guess IDs.
2. Default period: the last 28 days against the previous 28. If the person named another, use it.
3. Ask one thing if you don't know it: the main action for the business (lead, purchase, message, traffic) and the target cost. Without an answer, use the campaigns' optimization event and say so in the report.

## Collecting data
1. `ads_get_ad_accounts`: status, payment method, currency, `is_ads_mcp_enabled`.
2. `ads_get_errors`: what blocks delivery.
3. `ads_get_ad_entities` for campaigns, ad sets and ads with metrics: spend, impressions, reach, frequency, CTR (link), CPC, results, cost per result, ROAS if there are purchases. Do the mandatory `next_actions` the tool returns.
4. `ads_insights_performance_trend` and `ads_insights_anomaly_signal`: trends and anomalies.
5. `ads_insights_performance_vs_peers` or `ads_insights_industry_benchmark`: comparison with the market, if available.
6. `ads_get_opportunity_score`: Meta's recommendations (input only, not a conclusion).

## If there was no spend in the period
Don't invent an analysis. Show all-time data (`date_preset=maximum`) and the state of the account (payment, errors, MCP), and suggest a next step: a brief and a test campaign draft, or a review of ordinary posts.

## Analysis
Go layer by layer and give a fact with a number for each:
- **Structure:** how many active campaigns and ad sets, whether the budget is split too thin (an ad set with fewer than ~50 target events a week learns poorly), duplicate audiences.
- **Audiences:** broad or narrow, overlaps. Frequency above 3 in 7 days on a cold audience is a sign of burnout.
- **Creatives:** best 3 and worst 3 ads by cost per result. Fatigue: CTR falls by more than 20% in 2 weeks while frequency grows. How many formats (static, video, carousel, Reels) are really running.
- **Funnel:** click → result. High CTR with poor conversion points to the landing page or the promise in the ad, not to targeting.
- **Tracking:** is there a dataset (pixel), and do its events match the campaign goal.

## Report format
Use `report-template.md` from this folder. Rules:
- Start with a 3-sentence conclusion: what's good, what's bad, what to do first.
- Each recommendation: what to change, why (a number), expected effect, risk. At most 5, the most expensive problem first.
- A separate block, "Creative hypotheses": 3-5 ideas for `fb-creative-brief` to check.
- Don't promise results in numbers. Write "I expect a lower cost", not "it will drop by 30%".

## After the report
Suggest the next step in one sentence: a brief for new creatives (`fb-creative-brief`) or a draft of the changes. Change budgets, statuses or settings only after the person's clear "yes" (module 03).
