---
module: 22-tokens
status: option B tested 2026-12-04, option A tested 2026-12-07/09 (test app and system user)
time: ~15 min
who: portfolio admin
---

# 22. Tokens for posts and comments

## Why
The posts connector (module 23) acts as your page using a token. Which token you choose decides how often you have to reconnect everything.

## Options
| Option | Lifetime | When to use it |
|---|---|---|
| **A. System user token** | no expiry (Never) | the main option |
| B. Page token from a long-lived user token | the token doesn't expire, but **data access** has to be renewed about every 90 days; breaks if the person loses access or changes the password | to start with, until you have a system user |
| C. Short token from the Graph API Explorer | ~1 hour | one-off checks only |

## Steps: option A (recommended, tested)
1. Module 12 is done: the system user exists and has the page, Instagram and the app from module 21.
2. You generate the token in module 12, step 7 (app → **Never** → the same permissions → Generate token → **Copy**).
3. Save it right away ("Storage" below, the Mac command). Meta won't show it again. If you didn't make it, generate a new one.
4. What we learned about this token:
   - It's a **user** token (the system user's), not a page token. `GET me` returns the system user's name.
   - **Instagram** works with it directly: `<ig-user-id>/media`, `<ig-user-id>/insights`.
   - The **page** (posts, stats, publishing) needs a page token. `GET me/accounts?fields=id,name,access_token,instagram_business_account{id,username}` with the system token returns an `access_token` for each assigned page. Page requests made directly with the system token fail with error 190 / subcode 2069032, saying a page access token is required (New Pages Experience).
   - `me/accounts` shows **only pages assigned to the system user**. Option B shows all the person's pages.
   - `debug_token` doesn't work with the system token itself (#100 "You must provide an app access token..."). Look at the permissions with `GET me/permissions`.

## Steps: option B (tested)
1. https://developers.facebook.com/tools/explorer → **Meta App** on the right: the app from module 21 (or open `.../tools/explorer/?app_id=<App ID>`).
2. **User or Page** stays on "Get Token". Under **Permissions**, click "Add a Permission". The list has exactly your app's permissions. Tick all of them (11 in our test), the field then says "11 options selected". No need to type names.
3. **Generate Access Token** (if the first click only closed the list, click again). A **separate Facebook window** opens, and the person goes through it:
   - continue as <name>
   - choose pages (only the ones you need)
   - choose Instagram accounts
   - leave the permissions on → Save
   Claude can't see this window in the browser, so it waits for you here.
4. The short token appears in the Access Token field. Open https://developers.facebook.com/tools/debug/accesstoken → paste it → **Debug**. You should see App: your app, Type: User, Scopes: all the permissions.
   Careful: after Debug, Meta puts the token in the address bar (`?access_token=...`), so it lands in your browser history. When you're done, close the tab and clear the history for that page.
5. **Extend Access Token** at the bottom → you get a long-lived token (~60 days, the date is shown).
6. Page tokens: `GET me/accounts?fields=id,name,access_token,instagram_business_account{id,username}` with the long-lived token. Each page has its own `access_token` (Type: Page, Expires: Never) and the ID of its linked Instagram.
   The list may include pages outside your portfolio (every page where the person is an admin). Take only the ones you need.

## Storage
- A file on the computer of the person who connects Claude, `~/.config/<company>/meta-tokens.env`, readable only by them:
  ```
  mkdir -p ~/.config/<company> && chmod 700 ~/.config/<company>
  # put the file there (by hand or from Downloads), then:
  chmod 600 ~/.config/<company>/meta-tokens.env
  ```
  Variables: `META_APP_ID`, `META_GRAPH_VERSION`, `META_USER_TOKEN`, `META_SYSTEM_TOKEN_<PORTFOLIO>`, `META_PAGE_ID_<PAGE>`, `META_PAGE_TOKEN_<PAGE>`, `META_IG_USER_ID_<ACCOUNT>`.
- A file downloaded in the browser goes to Chrome's download folder, which isn't always `~/Downloads`. To find it: `find ~ -maxdepth 3 -name "meta-tokens*" 2>/dev/null`. Move it to `~/.config/<company>/` and make sure no copy is left behind.
- Saving a system token on a Mac without displaying it (tested 2026-12-09). The order matters: **first** run the command, **then** click Copy in the "Token created" window. The other way round, copying the command itself replaces the token in the clipboard, and nothing gets saved.
  ```
  echo "Waiting for the token..."; for i in $(seq 120); do t=$(pbpaste); case "$t" in EAA*) sed -i '' '/^META_SYSTEM_TOKEN_<PORTFOLIO>=/d' ~/.config/<company>/meta-tokens.env; printf 'META_SYSTEM_TOKEN_<PORTFOLIO>=%s\n' "$t" >> ~/.config/<company>/meta-tokens.env; pbcopy </dev/null; echo OK; break;; esac; sleep 2; done
  ```
  It waits up to 4 minutes for a token to appear in the clipboard, replaces the old line, adds the new one and clears the clipboard. The token doesn't reach the chat or the browser history.
  Checking without showing the token (you should get `1` and JSON with your page):
  ```
  grep -c '^META_SYSTEM_TOKEN_<PORTFOLIO>=EAA' ~/.config/<company>/meta-tokens.env; t=$(grep '^META_SYSTEM_TOKEN_<PORTFOLIO>=' ~/.config/<company>/meta-tokens.env | cut -d= -f2-); curl -s -H "Authorization: Bearer $t" "https://graph.facebook.com/v23.0/me/accounts?fields=name"; echo
  ```
- A second copy: your password manager (1Password, Bitwarden or similar), entry "Meta token - <company> - <type>".
- **Never:** a chat with Claude, email, messengers, the setup record, Google Docs, a git repository, project files.

## Check
Requests with the page token (in the header `Authorization: Bearer <token>`, not in the address):
- `GET debug_token?input_token=<token>` → type PAGE, expires_at 0 (Never), data_access_expires_at in about 90 days
- `GET <page-id>/posts?fields=id,created_time,message&limit=3` → posts (may be empty if the page hasn't published anything)
- `GET <page-id>/insights?metric=page_views_total,page_post_engagements,page_follows,page_media_view&period=day&date_preset=last_28d` → numbers
- `GET <ig-user-id>/media?fields=id,timestamp,media_type,like_count&limit=3` → Instagram posts
- `GET <ig-user-id>/insights?metric=reach,accounts_engaged&period=day&metric_type=total_value&since=...&until=...` → reach

For option A (system token, tested 2026-12-07):
- `GET me/permissions` → all permissions `granted`
- `GET me/accounts?fields=id,name,instagram_business_account{id,username}` → only the assigned pages with their Instagram
- then page requests with the page token from `me/accounts` (as above). Instagram requests work directly with the system token.

A publishing test nobody can see (tested 2026-12-04 on an empty page, with the same permissions, in Development mode):
- `POST <page-id>/feed` with `message=Connection test&published=false` → returns the post `id`
- `GET <post-id>?fields=id,message,is_published` → `is_published: false`, and it isn't in `<page-id>/posts`
- `DELETE <post-id>` → `success: true`
- another `GET <post-id>` returns error #10 "Object does not exist...". The message mentions `pages_read_engagement`, but it means the post is gone, not that a permission is missing.

Meta turned off `page_impressions` and `page_impressions_unique` ("must be a valid insights metric"). Use `page_media_view` and `page_total_media_view_unique`.

## Common errors
| Symptom | Cause | What to do |
|---|---|---|
| The token lacks a permission | It wasn't ticked when generating | Generate again |
| `me/accounts` is empty | No pages were chosen in the Facebook window, or no permissions | Module 11, step 10, then generate again |
| The Facebook window didn't open | A pop-up blocker | Allow pop-ups for developers.facebook.com |
| "must be a valid insights metric" | A retired metric | See the metrics above |
| 190 / subcode 2069032, page access token required | A page request with the system token | Take the page token from `me/accounts` |
| #100 "You must provide an app access token" on debug_token | A system token can't debug itself | `GET me/permissions` |
| The token stopped working | A password change, lost access, or 90 days of data access are over | Generate a new one, replace it in the file, write down the date |

## Add to your setup record
Token type, permissions, creation date, lifetime, data access renewal date, where it's stored (not the token).
