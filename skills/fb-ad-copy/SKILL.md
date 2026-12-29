---
name: fb-ad-copy
description: Meta (Facebook, Instagram) ad copy in the brand's voice - primary text, headline, description, button, several variants to test, checked against Meta's rules. Use when asked for "ad copy", "write text for an ad", "ad variants", "copy for Facebook ads".
---

# Meta ad copy

## Input
- A brief (`fb-creative-brief`), or at least: product, audience, angle, goal, link.
- Brand voice: 2-3 posts or texts the brand considers its own. If the posts connector is available, take the page's last 5 posts (module 30) as a sample. If you have no access to the page, the brand's own ads in the Ad Library can serve as a sample (how to read them: `fb-creative-brief`, step 4).
- Language: as in the setup record. If it isn't stated, the language of the request.

## What to write for each angle
| Field | Limit before it's cut | Rule |
|---|---|---|
| Primary text | the first 125 characters show before "more" | Hook in the first sentence, then benefit, proof, call to action |
| Headline | up to 40 characters | Concrete: what the person gets |
| Description | up to 30 characters | Optional, often not shown |
| Button | from Meta's list | Matches the action: "Learn more", "Shop now", "Send message" |

Give 3 primary texts of different length: short (1-2 sentences), medium (3-5), long (a list of benefits or a story). Write a story only from a real review or case the person gave you. Don't invent patients, buyers or their words in the first person. Also give 3 headlines.

## Style
- Write as one person to another. No officialese, no "unique", "innovative", "the best".
- Concrete numbers and product details instead of general words. Only numbers the person gave you.
- At most 1-2 emoji per text, no CAPITAL LETTERS, no long dashes.
- Speak to one person, not to "all of you".

## Check before you answer (mandatory)
1. No references to personal attributes ("Are you overweight?", "In debt?"). Meta rejects such ads.
2. No promises of guaranteed results, no before/after for health and weight loss, no financial guarantees.
3. No engagement bait or clickbait (monetization checklist, module 52).
4. The text matches the landing page: what the ad promises must be on the page.
5. The limits are met. Count each variant with code (`len()`), not by eye, and state the length.
6. No facts the person didn't give: length of a procedure, years in business, "best in the city" and so on.

## Result
A table: angle → 3 texts → 3 headlines → button → lengths. Below it: which variant to run first and why. Don't upload anything to the account within this skill, that's what `fb-campaign-draft` is for.
