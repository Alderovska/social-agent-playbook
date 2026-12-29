---
module: 10-portfolio-and-roles
status: tested on a real setup 2026-12-09
time: ~20 min
who: portfolio owner or admin
---

# 10. Business portfolio, roles and 2FA

## Why
All of Claude's connections see your assets through a business portfolio. If a page or an ad account sits on a personal profile or in someone else's portfolio, Claude won't see it, or will see it with the wrong permissions.

## Requirements
- The personal Facebook profile of the person who will be the admin.
- Admin access to the page, Instagram and the ad account.

## Steps
Direct address of any section: `business.facebook.com/latest/settings/<section>?business_id=<ID>`. Sections: `business_users`, `security_center`, `pages`, `ad_accounts`, `instagram_account`, `system_users`.

1. Open https://business.facebook.com/settings. If you have no portfolio, choose "Create a business portfolio" and enter the legal name and a work email.
2. **Business info:** check the name, address and website. Copy the Business ID to your setup record. For the website, **enter your own site**, `https://<your-domain>`. Business verification requires your own domain. A Facebook page address won't do (module 13).
3. **Users → People:** at least **two admins** with full access, a main one and a backup. Everyone else gets only the permissions they need on specific assets.
   - If you work alone, Meta also counts your own Instagram login as a backup admin (it appears in the list with an Instagram icon). That helps if your Facebook profile is hacked, but another trusted person is better.
4. **Security Center:** require two-factor authentication for everyone ("Required for everyone"). Under the switch it should say that 0 of N people still need to turn it on.
5. **Business verification (Security Center → Start verification):** recommended. Some app permissions, advanced access and more system users depend on it. It takes a few days or more.

## Check
- People lists at least two admins with 2FA on.
- The Business ID is in your setup record.

## Safety and limits
- Don't add an agency or contractors under People if you can give them partner access (module 12).
- The person who connects Claude (module 20) must see all the needed assets in the portfolio. The connector gets the same permissions they have.

## Common errors
| Symptom | Cause | What to do |
|---|---|---|
| You can't add a person | They don't have 2FA | They turn it on in their own profile |
| You removed an "Instagram login" person, and the Instagram account left the portfolio | That "user" holds the access to its Instagram asset | Don't remove it. Rename it instead (Meta requires a first and last name) |
| The portfolio is restricted | A policy violation or unverified details | Security Center → requirements, module 61 |

## Add to your setup record
Business ID, admins, verification status.
