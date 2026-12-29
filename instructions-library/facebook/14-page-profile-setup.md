---
module: 14-page-profile-setup
status: tested on a real page (2026-12-04, new page format)
time: ~20 min
who: page admin (Claude in your browser, a person for the password)
---

# 14. Setting up a Facebook page from an Instagram profile

## Why
An empty Facebook page gets the same look as your Instagram: photo, cover, description, categories, links, a button and a short address.

## Requirements
- The page and Instagram are in one portfolio (module 11).
- Claude can use your browser, where you are logged in to Facebook and Instagram.
- You approved the list of changes "now / after" (module 03: nothing changes without a "yes").

## Steps
1. Collect from Instagram: name, bio, links, contacts (public ones only), highlights, avatar, 2-3 photos for the cover.
2. Collect what the page has now (About → Category / Basic info / Contact info).
3. Show the owner the "now → after" list and wait for "yes".
4. Switch to the page: the Switch button on the page. The first time a welcome window appears → "Use Page".
5. Profile photo: click the avatar → choose profile picture → upload → Save.
6. Cover: Add cover photo → upload → adjust the frame → Save changes. On a computer the visible frame is about 2.7:1, the top and bottom are cropped.
7. Edit → About tab:
   - Bio (the limit is 255 characters in the new page format, not 101).
   - Category → up to 3, the first one appears under the name.
   - Contact info → Social links → Instagram + username.
8. Button: the page health block → Add action button → Send message → Save.
9. Short address: Settings → Page settings → Name → Username. Only letters, numbers and periods. Facebook asks for the owner's password, so a person finishes this step.

## Check
Open the page as a visitor (switch back to your personal profile). You see the photo, cover, bio, category, message button and Instagram link, and facebook.com/<username> opens.

## What this gives Claude
Claude can collect the details from Instagram, prepare the text and images, and make the changes in the browser after you approve them.

## Safety and limits
- Changing the profile photo or cover automatically creates a post on the page. Tell the owner beforehand. Such a post has no Delete option, only "Hide from Page" (three dots). The cover stays, and hiding can be undone. Do it only after separate approval.
- Renaming the page needs separate approval. Facebook reviews it and limits how often you can do it.
- Only a person types the password and 2FA codes.
- We didn't test the Graph API for these fields. The browser is the reliable way.

## Technical notes for Claude
- A new-format page opens as profile.php?id=<profile id>. That ID is different from the Page ID in the Graph API.
- To move an image from Instagram to a Facebook form without downloading a file: draw it full screen in the Instagram tab (a canvas from the fetched image), take a screenshot and upload that to Facebook's file input. window.name isn't passed between sites.
- Username field: Chrome's autofill inserts unrelated values. Check the field before saving.

## Moving from an old page to a new one
- First look at the old page as an admin (Switch → Edit → About). Often there's almost nothing there, and Instagram is a better source.
- Retired categories (such as "Health/Beauty") can't be chosen on a new page. The closest current one is "Beauty, cosmetic & personal care".
- The first category appears under the name. To change the order, remove the old one, add the new one, then add the old one back.
- Website or Telegram link: About → Links (description + URL). Instagram: Contact info → Social links.
- Reviews: About → Ratings and reviews → allow reviews.
- After you save a link, Facebook offers to publish a post about it. Don't click.
- Typing "/" outside a text field opens a window about keyboard shortcuts. Choose not to turn them on.

## Common errors
| Symptom | Cause | What to do |
|---|---|---|
| The username is already taken | Often by your own personal profile | Suggest a version with a period or another order |
| "Confirm your password" after saving the username | Facebook's protection | The person types the password |
| The button isn't visible in the admin view | Admins see "Edit" instead | Check from a personal profile |

## Add to your setup record
Page username, profile ID of the new-format page, date.
