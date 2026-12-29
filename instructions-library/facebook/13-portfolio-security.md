---
module: 13-portfolio-security
status: draft (partly tested 12.2026)
time: ~30 min + 2-14 days for Meta's answer
who: portfolio admin with full access
---

# 13. Portfolio security and business verification

## Why
A portfolio without mandatory 2FA and verification is easy to steal by phishing an admin, and Meta restricts it more often. Verification is needed for advanced app permissions (module 21), more system users (module 12) and ad limits.

## Where things are
All sections: `business.facebook.com/latest/settings/<section>?business_id=<ID>`
- `security_center`: 2FA, passkeys, verification, backup admin, Peer Approval, trusted domains.
- `business_info`: legal name, address, phone, website, primary page, verification status.
- `business_users`: People.
- 2FA for your personal account: `accountscenter.facebook.com/password_and_security/two_factor`. If Chrome is currently acting as your page, Facebook first asks you to switch to your personal account. That's safe.

## Steps
1. **Audit.** Open the Security Center and look at the actions it says are required. Write down what's red.
2. **Your own 2FA.** Accounts Center → Password and security → Two-factor authentication. It should be on. An authenticator app is better than SMS. Only the account owner types the codes, never Claude.
3. **2FA for the portfolio.** Security Center → Two-Factor Authentication → "Who's required..." → **Everyone** (at least admins). People without 2FA lose access until they turn it on, so warn them first.
4. **Passkeys.** Meta recommends them, they are optional. Let everyone add one to their account before you require it.
5. **People.** Full access for 2-3 people at most: the owner and a backup admin. Without a backup admin the Security Center shows a risk. People who log in through Instagram count too, and they turn on 2FA in Instagram. Remove inactive or unknown people only after a separate "yes" from the owner.
   **Careful:** a person with an Instagram icon is often the brand's Instagram profile itself. The removal window warns that the Instagram profile will leave the portfolio too. Read it to the end before you click Remove.
6. **Business info.** Legal name, address, phone, website and email **exactly as in your registration document**. Choose the primary page.
   > **ENTER YOUR SITE HERE:** `https://<your-domain>`. It must be your own domain, not facebook.com, instagram.com, linktr.ee or another public service. Without a site you can fill in the rest for now, but verification (step 7) won't pass.
7. **Business verification.** Security Center → Business verification → Start verification (if it says you're eligible). You need your own site first. Meta asks for:
   - a document with the legal name, such as a registration extract
   - a document with the address or phone under the same name, such as a utility bill or a bank statement
   - proof of contact: a code sent to the company's phone or email, or domain verification
   The owner uploads the documents. The answer usually takes from 2 days to 2 weeks.
8. **Also:** trusted domains, and Peer Approval for ads if several people are in the portfolio.

## What Meta shows after you require 2FA (checked 2026-12-07)
Under the list it says that 0 of N people still need to turn on two-factor authentication to get access, with a "Review People's Access" button that leads to People. It's a counter, not an error. An Instagram login turns on 2FA in Instagram itself (Settings → Accounts Center → Password and security → Two-factor authentication). Your own Facebook account with 2FA keeps its access.

## Moving pages and Instagram to another portfolio
1. New portfolio → Accounts → Pages → Add → add an existing Facebook page → paste the page ID.
2. If Instagram is linked to the page, Meta adds it too: accept the terms → claim the page and Instagram → log in to Instagram (the owner does this).
3. If you are a full admin of the page, the request is approved automatically and the page moves to the new portfolio.
4. Under Instagram accounts it may say a login is needed, and on the page's connected assets the link may show as incomplete. Log in to Instagram (Review connection) to fix it. Until then you can't assign people to Instagram.
5. Page tokens and calendar posting keep working after the move, because the token belongs to the user and the page, not to the portfolio. Confirm with the `check` command.
6. Don't delete the "person" with the Instagram icon in the old portfolio. Instagram would leave with it.

## Business verification: what to watch for (sole proprietor in Ukraine as an example)
The wizard's order: country → business type → registered → name → address → phone and site → contact confirmation (a code by phone or email) → documents, if the business isn't found in the registers.
- Enter the registration details in Business info first, the wizard picks them up. For a Ukrainian sole proprietor (FOP), the name is the full name from the registry extract without the word "FOP". The address is the one in the extract.
- The website field is required both when saving the details and in the wizard.
- **Meta doesn't accept a Facebook page, Instagram or another public domain as your site.** You need your own domain, even a simple one-page site. A Facebook page address is enough to save Business info, but not for verification.
- The primary page has to belong to the portfolio you are verifying.
- Verify the portfolio that holds your main assets. A site and an email on the same domain help.

### No site yet
Prepare everything else (2FA for everyone, legal details, primary page). When the site is ready:
1. Enter `https://<YOUR-SITE>` in Business info → Business details → Edit → Website.
2. Security Center → Business verification → Start verification, and use the same address in the site field.
3. The owner gets the confirmation code by phone or email and uploads the documents.
4. The status changes to "In review". The answer comes in 2-14 days.

## Check
- Security Center: 2FA for everyone, a backup admin added, no unknown people with full access.
- Business info: filled in, verification in review or verified.

## Rules for Claude
- Changes a setting only after the owner's clear "yes" to that change.
- Doesn't type passwords or 2FA codes and doesn't upload documents.
- Doesn't remove people without separate confirmation.

## Common errors
| Symptom | Cause | What to do |
|---|---|---|
| Verification rejected | The name or address doesn't match the document | Correct it letter by letter and submit again |
| No "Start verification" button | The portfolio isn't eligible yet (too new, no assets) | Add a page or an ad account and wait |
| Someone lost access after you required 2FA | Their 2FA is off | They turn it on in their account |

## Add to your setup record
2FA level, list of admins, verification status and submission date.
