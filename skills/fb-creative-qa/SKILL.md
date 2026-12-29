---
name: fb-creative-qa
description: Checks a Meta ad and its creative before launch - technical requirements, Meta's ad rules, text, links and UTM, match with the brief. Returns "ready / fix". Use when asked to "check this creative", "will Meta approve this", "QA before launch", "check this ad".
---

# Creative QA before launch

Check each ad separately. Result: a table of points with the status ✅ / ⚠️ / ❌ / ➖ (not checked) and an overall verdict.

If you got only text without an image or video, check sections 2-5 and mark section 1 ➖ "not checked: no file". The verdict is then "Ready (text)", not "Ready". Don't change anything yourself, only say what to fix.

## 1. Technical
- Proportions for the placements: 1:1 or 4:5 for the feed, 9:16 for Reels and Stories. If there's only one size, say where it will be cropped.
- 9:16 safe zone: no important text or logo in the top ~14% and bottom ~35% of the frame (the interface is there).
- Video: a hook in the first 3 seconds, subtitles or on-screen text (many people watch without sound), length suits the placement.
- Quality: not blurry, no watermarks from other platforms, no borders.

## 2. Text
- Limits: first 125 characters of the primary text, headline up to 40.
- No spelling mistakes, unintended mixing of languages, CAPITAL LETTERS or long dashes.
- The button matches the action on the page.

## 3. Meta's ad rules
- No references to personal attributes (health, weight, finances, religion, orientation) in the form "you...".
- No guaranteed results, no before/after in sensitive niches, no false discounts or deadlines.
- No fake interface elements (a "Play" button that doesn't work, fake notifications).
- Special categories (credit, employment, housing, social and political issues) are declared in the campaign.
- A collaboration with a blogger is marked "Paid partnership".

## 4. Links
- The link opens without errors, the mobile version works.
- What the ad promises is on the page (price, discount, product).
- UTM is present and correct. The dataset (pixel) is on the page if the goal is conversions.

## 5. Match with the brief
- The angle and hook are the ones in the brief. The logo or brand is visible. Nothing the brief forbids.

## Verdict
- **Ready**: no ❌ and no ➖.
- **Ready (text)**: no ❌, but the technical section wasn't checked.
- **Fix**: a list of ❌ and ⚠️ in order of importance, with a concrete fix for each.
Check links only by reading the page. Don't submit any forms.
