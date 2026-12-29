---
module: 10-developer-app
status: tested on a real account (2026-12-28)
time: ~15 min
who: profile owner
---

# 10. LinkedIn Developer app

## Why
The app gives you a `client_id` and `client_secret`. Without them you can't log in through OAuth or get a token. The app belongs to you, not to your employer.

## Requirements
A regular LinkedIn account, the one you will post from. LinkedIn also makes you link the app to a company page, **even if you will only post on your personal profile**. Without a page the form won't save ("Please input a valid LinkedIn Page URL or type to search by company name."). Any page works, including one you create now with a neutral name. It's a form requirement and doesn't mean your posts will come from that company.

## Steps

### 10.1. Create a company page if you don't have one
1. At the "LinkedIn Page" field of the app form (below), click **"Create a new LinkedIn Page"**. A new tab opens at `linkedin.com/company/setup/new`.
2. Choose **Company** (not Showcase page or Educational institution).
3. Fill in **Name** (the `linkedin.com/company/...` address is filled in for you), **Industry*** (type a few letters and **pick from the list**, free text isn't accepted), **Organization size*** and **Organization type*** (the smallest values are fine: "0-1 employees", "Self-employed"). **Website**, **Logo** and **Tagline** are optional.
4. Tick "I verify that I am an authorized representative..." and click **Create page**.
5. The page appears immediately, along with a pop-up offering a free Premium trial for it ("Redeem 1 month for ..."). **Close it (X) and don't activate anything.** It's a separate paid subscription that the connector doesn't need.
6. Go back to the app form. Your new page can be found by name within a few seconds, no reload needed.

### 10.2. Create the app
1. Open developer.linkedin.com → **Create app**. Ignore the **"Develop with MCP"** button on the home page. It opens LinkedIn's API docs for coding assistants and has nothing to do with `linkedin-organic`.
2. **App name**: anything you like.
3. **LinkedIn Page**: start typing the page name and pick it from the list.
4. **Privacy policy URL**: optional.
5. **App logo***: required, a square JPG or PNG.
6. Accept the API Terms of Use and click **Create app**.
7. The **Products** tab opens, with the Client ID, the creation date and the type "Standalone app" at the top.

### 10.3. Products
On the **Products** tab, add both:
- **"Share on LinkedIn"**
- **"Sign In with LinkedIn using OpenID Connect"**

Click **Request access** for each. A window opens with a link to the API Terms of Use and **its own** checkbox, "I have read and agree to these terms". Tick it and click **Request access** there.

**Both products were added instantly in our test** ("Success. This product has been provisioned to your application"). Most other products on the list, such as Advertising API, need a separate application.

### 10.4. Auth tab
1. **Client ID** and **Primary Client Secret**: write the Client ID in your setup record (module 01). Save the secret in your password manager. The script asks for it in module 11.
2. **Token time to live duration**: we saw **2 months (5184000 seconds)**, which matches the "~60 days" in modules 11 and 62.
3. **Authorized redirect URLs for your app** → "Add redirect URL" → enter `http://localhost:8765/callback` → **Update**. This is the default in `get_token.py`. If you use another port or path, enter the same value you pass to `--redirect-uri`.
4. **OAuth 2.0 scopes**: after adding the products you should see `openid`, `profile`, `w_member_social` and also `email`, which LinkedIn adds together with OpenID Connect. If you see "No permissions added", reload the page.

## Check
Both products are under "Added products" on the Products tab. The Auth tab has a redirect URL and a list of OAuth 2.0 scopes.

## What this gives Claude
Nothing yet. It prepares module 11.

## Safety and limits
The `Client Secret` is your app's password. Don't paste it into a chat with Claude. Type it only when `get_token.py` asks, in a terminal you opened yourself. Close any Premium or subscription pop-ups without activating them.

## Common errors
| Error | Cause | What to do |
|---|---|---|
| "Please input a valid LinkedIn Page URL or type to search by company name." | No company with that name | Create a page (10.1) or enter the exact name or URL of an existing one |
| Industry isn't accepted | You have to pick a value from the list | Type a few letters, wait, choose from the list |
| OAuth 2.0 scopes are empty after adding products | The page hasn't refreshed | Reload the Auth tab |
| A Premium offer pops up | LinkedIn marketing | Close it (X), don't click "Redeem" |

## Add to your setup record
App name, Client ID, the linked page's name and URL, products added, redirect URL, date checked.
