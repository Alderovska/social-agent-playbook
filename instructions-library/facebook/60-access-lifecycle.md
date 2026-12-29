---
module: 60-access-lifecycle
status: draft
time: ~15 min per person
who: portfolio admin
---

# 60. Granting and revoking access

## Why
People come and go, agencies change. This module says what to give a new person and what to take away, so that no forgotten access is left in Claude or Meta.

## Principle
- Everyone has **their own** Facebook profile with 2FA and the minimum permissions for their work.
- Automation (the posts connector, calendar posting, scheduled tasks) runs as a **system user** (module 12, module 22 option A), not as a personal profile. Then nothing breaks when someone leaves.
- The owner's personal profile only manages the portfolio. No tokens, connectors or daily work on it.
- If the posts connector and calendar posting still use page tokens from a personal profile (module 22, option B), they will break when that profile loses access. Move them to a system user beforehand.

If you work alone, you mostly need the section on disconnecting Claude.

## Who gets what
| Role | Portfolio (People) | Assets | Claude |
|---|---|---|---|
| Owner | Full control (admin) | All | Optional |
| Backup admin | Full control | All | No |
| Ads manager | Employee (Basic) | Ad account: Manage campaigns; page: content and ads; Instagram: content | Meta Ads MCP under their own profile |
| Content manager | Employee | Page and Instagram: content, messages, insights | Posts connector (system user token) |
| Agency | Not a person but a **partner** (Partners) | The same assets through the agency's portfolio | Under their own people's profiles |
| Automation | System user `claude-<company>` | Only the assets it needs | Token in a file and a password manager |

## Steps: a new person
1. They turn on 2FA in their Facebook profile.
2. Business Settings → Users → **People** → Add → email → role Employee → assets and permissions from the table.
3. They accept the invitation from the email.
4. They connect the Meta Ads MCP in **their own** Claude (module 20) and go through module 25 (rows R1-R4, O1-O5).
5. Give them the shared skills (module 51) and the setup record (no tokens).
6. Write down who, when and which permissions.

## Steps: someone leaves
On the day they leave, in this order:
1. Business Settings → Users → **People** → the person → **Remove** (takes away all portfolio assets).
2. Check the page and Instagram separately: page → Settings → **Page access** (access outside the portfolio), Instagram → Settings → **Access** (if they had direct access).
3. Ad account: Ad account settings → **Ad account roles**. Remove them if they are listed directly.
4. Meta app (module 21): developers.facebook.com → the app → **App roles** → remove them.
5. If **this person** generated the tokens (module 22, option B), the tokens will stop working. Generate new ones as a system user or another admin, replace them in the token file and run the check from module 22.
6. Scheduled tasks and skills they created in their own Claude account go with them. Move the ones you need beforehand.
7. On Team/Enterprise, remove them from the Claude organization.

## Steps: changing or leaving an agency
1. Business Settings → Users → **Partners** → the agency → **Remove** (or remove separate assets).
2. If the agency had a system user or tokens in your portfolio: System users → the agency's user → **Revoke tokens**, then delete the user.
3. Look at **Settings → "MCP server for ads"** and **Apps** and remove agency apps you don't need.
4. The new agency gets access through Partners (module 12, steps 9-10).

## Steps: disconnect Claude from Meta completely
1. Claude → Customize → Connectors → Meta Ads → **Disconnect** (each person).
2. Each person's Facebook → Settings & privacy → Settings → **Business integrations** → remove the Meta Ads MCP integration and apps you no longer need.
3. Business Settings → Settings → **"MCP server for ads"** → switch off actions for your accounts.
4. Tokens: System users → **Revoke tokens**. Delete the token file from computers and the entry from the password manager.
5. Turn off calendar posting (`bash uninstall.sh`, module 52) and scheduled tasks (module 50).

## Check
- After removing a person: their profile can't see the portfolio, and `meta_check_connection` (module 23) with the automation tokens still returns OK.
- After disconnecting Claude: "show my ad accounts" returns an access error.

## Safety and limits
- Always keep at least two portfolio admins with 2FA (module 13). Don't remove the last one.
- Removing a person doesn't revoke system user tokens. Revoke them separately.
- Deleting a page, an ad account or a portfolio can't be undone and isn't part of this module. Only by a separate decision of the owner.

## Common errors
| Symptom | Cause | What to do |
|---|---|---|
| Calendar posting broke after someone left | The tokens came from their personal profile | Switch to a system user token (22, option A) |
| A removed person still sees the page | Direct Page access outside the portfolio | Step 2 of "someone leaves" |
| An admin can't be removed | They are the last one with Full control | Add another admin first |
| A new person doesn't see the ad account in Claude | No permissions on it, or the portfolio wasn't chosen when connecting | Permissions in People, then reconnect (module 20, step 4) |

## Add to your setup record
An access log: person, role, permissions, date granted, date revoked, and who is responsible for the tokens.
