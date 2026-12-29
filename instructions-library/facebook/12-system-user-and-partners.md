---
module: 12-system-user-and-partners
status: system user tested 12.2026 (Admin and Employee roles); partner access not tested
time: ~20 min
who: portfolio admin
---

# 12. System user and partner access

## Why
- A **system user** gives you a token that isn't tied to a personal profile, so it survives when someone leaves or changes a password. The posts connector (module 23) and scheduled jobs use it.
- **Partner access** lets an agency work with your assets from its own portfolio without becoming a person in yours.

## Requirements
- Modules 10-11 are done.
- The token needs a Meta app (module 21). You can create the user now and the token (step 7) after module 21.

## Steps: add the app to the portfolio
1. Settings → Accounts → **Apps**. If the app from module 21 isn't there:
   - an app without a portfolio: **Add → Connect an app ID**
   - an app that belongs to **another** portfolio: **Add → Request access to an app ID** → App ID. If the person sending the request is an admin of the app, it's approved at once (tested). Otherwise the app's owner approves it in their portfolio.

## Steps: system user
2. Settings → Users → **System users** → **Add**.
3. The first time, Meta shows its **non-discrimination policy** for ads, accepted on behalf of your system users → **I accept**. This is accepting terms, so do it only with the portfolio owner's consent.
4. Name (for example `claude-<company>`) and role:
   - **Employee** (the default) is enough for content, stats and ads. Recommended and tested: an Employee token reads the page, Instagram and stats.
   - **Admin** can also manage access for the whole portfolio. Choose it only if Claude really has to hand out access.
   → **Create system user**.
5. Open the user → **Assign assets**. Asset type on the left, the asset in the middle, permissions on the right:
   - **Facebook pages** → your page → Content, Community activity, Messages and calls, Insights (Ads only if you will run ads). Full control isn't needed.
   - **Instagram accounts** → your account → Content, Messages, Community activity, Insights.
   - **Apps** → the app from module 21 → **Test app**. Enough for an app in Development mode (tested).
   → **Assign assets** → Done.
6. Check: the user's card says they have access to 3 business assets (page, app, Instagram).

## Steps: token
7. On the user's card → **Generate token**:
   - **App**: the one from module 21 → Next
   - **Expiration**: the default is "60 days (recommended)". Switch to **Never** → Next
   - **Permissions**: the list has only those your app has. Tick the same ones as in module 21 (11 in our test: business_management, instagram_basic, instagram_content_publish, instagram_manage_comments, instagram_manage_insights, pages_manage_engagement, pages_manage_posts, pages_read_engagement, pages_read_user_content, pages_show_list, read_insights). The field shows how many are selected. Next time they are already ticked.
   - **Generate token** → the "Token created" window → **Copy**. If the permission list is still open, the first click only closes it. Click again.
8. **Don't close the window** until the token is saved (module 22, "Storage", the Mac command). Meta shows it once. If the window closes, generate a new one (step 7, tested). The old token stays valid. If a copy might be lying around somewhere, click **Revoke tokens** and generate again.

## Steps: agency as a partner (not tested)
9. Settings → Users → **Partners** → Add → "Give a partner access to your assets" → the agency's Business ID.
10. Choose the assets and permissions. The agency assigns its own people.

## Check
- System users shows the user with 3 assigned assets.
- The token works: module 22, the check for option A.

## Safety
- A system user's token is a key to all its assigned assets. Keep it only in the token file or a password manager, never in a chat, an email or a document.
- The number of system users is limited, and lower without business verification.

## Common errors
| Symptom | Cause | What to do |
|---|---|---|
| No "System users" tab | You aren't an admin | Log in as a portfolio admin |
| The app isn't in the list when generating | It isn't in the portfolio or isn't assigned to the user | Step 1, then step 5 (Apps) |
| A permission is missing from the list | The app doesn't have it | Module 21: add the use case or permission |
| The token is "gone" | The window was closed too early | Generate a new one, revoke the old one (Revoke tokens) |

## Add to your setup record
System user's name and ID, role, assigned assets and permissions, token date, where it's stored (not the token), the partner agency if any.
