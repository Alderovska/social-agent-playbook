# Pre-publish checklist: Meta's monetization and reach rules

Checked 2026-12-04. The automatic checks and phrase lists are in `content-rules.json`, and you can add to them. `python3 autopost.py review [id]` prints warnings. They **don't block** publishing.

## What Meta requires for monetization (Facebook)
- Follow the Community Standards, Partner Monetization Policies and Content Monetization Policies.
- **Original content.** You filmed or made it yourself. Reposts, duplicates and small edits of other people's posts (a frame, a caption, a speed change) count as unoriginal. They get less reach, and an account that posts mostly such content can lose recommendations and monetization.
- **No spam.** Long text with lots of hashtags, captions unrelated to the photo, fake activity, networks of identical accounts.
- **No engagement bait.** Don't ask for likes, comments, shares, tags or reaction votes just for reach. An honest question to your readers is fine.
- **No clickbait or sensationalism** ("you won't believe", "shocking", "what happened next").
- No promises of quick money, MLM, referral schemes or ads for regulated goods.
- Mark brand collaborations with the "Paid partnership" tool.

## What Instagram requires for recommendations (reach beyond followers)
- A public account (Creator or Business).
- Original content, no watermarks from other platforms, no blurry or low-quality media, no borders.
- No explicit, shocking or violent content, no ads for tobacco, vapes and the like.
- Repeated violations make the **whole account** ineligible for recommendations for a while.
- Feed specs: aspect ratio from 4:5 to 1.91:1, up to 2200 characters, up to 30 hashtags (3-5 recommended). Links in captions aren't clickable.

## What the script checks
Engagement bait phrases (comments, reactions, shares, tags), clickbait, "like + share" giveaways, "easy money", number of hashtags, long text with hashtags, links on Instagram, the 2200-character limit, ALL CAPS, too many emoji, text repeated from another row, and photo proportions, width and size.

## What a person checks (the script can't see it)
The list is in `content-rules.json` → `manual_checklist`. The `review` command prints it at the end.

## Sources
- Meta, "Rewarding Original Creators on Facebook" (March 2026): https://about.fb.com/news/2026/03/rewarding-original-creators/
- Instagram, "What Creators Need To Know About Instagram Recommendations": https://creators.instagram.com/blog/instagram-recommendations-eligibility-tips-creators
- Instagram, Original Content Guidelines: https://creators.instagram.com/original-content-guidelines/
- TechCrunch, "Facebook cracks down on spammy content" (April 2025): https://techcrunch.com/2025/04/24/facebook-cracks-down-on-spammy-content-by-cutting-reach-and-monetization
- Instagram limits the reach of aggregators (April 2026): https://techcrunch.com/2026/04/30/instagram-restricts-reach-of-content-aggregators-in-new-crackdown/
