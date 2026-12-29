---
module: 21-meta-app-organic
status: tested 2026-12-04 (test app)
time: ~15 min
who: portfolio admin with full access to the page and Instagram
---

# 21. Meta app for posts and comments

## Why
There is no official MCP for posts and comments. For Claude to publish, work with comments and read stats for your page and Instagram, you need your own Meta app with Graph API access.

## Requirements
- Modules 10-11 are done, Instagram is linked to the page.
- A developer account at https://developers.facebook.com.
- Your Facebook password at hand. Meta asks for it again when you create the app.

## Steps
1. https://developers.facebook.com/apps → the green **Create App** button (top right).
2. You may see "There's a new way to create apps with Meta" → **Create app**.
3. **App details:** name it `<Company> Organic Tools` (up to 30 characters). The email is filled in, check that it works → **Next**.
4. **Use cases:** the ones you need are **not** under Featured. Choose the **Content management** filter on the left and tick:
   - **Manage messaging & content on Instagram**
   - **Manage everything on your Page**
   At the bottom it should say "2 use cases added". Skip Threads, Ads and WhatsApp → **Next**.
5. **Business:** choose your portfolio (don't mix it up with others in the list) → **Next**. An unverified portfolio is fine.
6. **Requirements:** it should say "No requirements identified" → **Next**.
7. **Overview:** check everything → **Create app**. By clicking you accept the Meta Platform Terms.
8. "Please re-enter your password" → the person types **their own** password (Claude doesn't type passwords).
9. The app's Dashboard opens. Close the welcome window. The app stays in Development mode (Publish: Unpublished).
10. **Use cases** on the left → **Manage everything on your Page → Customize**. Close the "Learn how to customize" tip (**Done**). Click **Add** next to:
    - `pages_manage_posts`, `pages_manage_engagement`, `pages_read_engagement`, `pages_read_user_content`, `read_insights`
    `pages_show_list`, `business_management` and `public_profile` are already there.
    For `pages_read_engagement` a window says it "will affect other use cases" → **Add**.
    If you get "Something went wrong" → OK and click Add again (it worked on the second try for us).
11. **Use cases → Manage messaging & content on Instagram → Customize → Permissions and features** (on the left). Click **Add** next to:
    - `instagram_basic`, `instagram_content_publish`, `instagram_manage_comments`, `instagram_manage_insights`
    - optional: `instagram_manage_messages`
    **Don't** take permissions named `instagram_business_*`. They are for logging in through Instagram, and we use the Facebook login (one token for the page and Instagram).
    You don't need the "API setup with Facebook login" tab. The permissions you added are enough for a token from the Graph API Explorer. (Meta says Instagram login isn't available for new apps and offers "Unified login" instead. That's fine.)
12. Roles: whoever creates the app becomes its Administrator. For others: **App roles → Roles → Add People**.
13. Portfolio: if you chose it in step 5, the app appears in Business Settings → Accounts → **Apps** by itself.

## Do you need App Review?
- For **your own** page and Instagram, when the token comes from a person with a role in the app: **no**. Development mode is enough (tested: reading posts, stats and Instagram works).
- Yes, if the app has to work with assets you don't own, or with webhooks (they require Live mode).
- The "Become a Tech Provider" block on the Dashboard is only for agencies serving other people's portfolios. Skip it for your own assets (checked 2026-12-09: the app is Unpublished, 0 required actions, everything works).
- This use case has no `pages_messaging` permission. Page messages need a separate Messenger use case. Add it only if you really need it.

## Check
- Use cases shows both.
- In each, the permissions from steps 10-11 say **Ready for testing**, and the Add button has changed to **Actions**.
- The App ID is in your setup record.

## Common errors
| Symptom | Cause | What to do |
|---|---|---|
| The use case isn't in the list | The Featured filter is on | Use the **Content management** or **All** filter |
| "Something went wrong" on Add | A glitch in Meta's interface | OK → Add again, or reload the page |
| A permission can't be added | It needs business verification | Module 10, step 5 |
| The app isn't in the portfolio | No portfolio was chosen in step 5 | Business Settings → Apps → Add |
| A spinner instead of Create app | It's waiting for the password | Type it in the "re-enter your password" window |

## Add to your setup record
App ID, name, portfolio, mode (Development), list of permissions, date.
