---
module: 62-limits-and-api-changes
status: draft
time: ~5 min read
who: everyone
---

# 62. LinkedIn API limits and changes

## Why
What the connector can't do and why, so nobody waits for it or takes it for a bug.

## Missing on purpose (self-serve access limits)
| Missing | Why |
|---|---|
| A list of your posts for a period | Needs the Community Management API: partner access, approved by LinkedIn by hand |
| Post analytics (views, likes, comments, shares) | Same. Workaround without the API: the Export file, module 33 |
| Reading or answering comments | Same |
| Company pages | Different permissions (`w_organization_social`, page admin roles). Not in this version |
| Scheduling a post | The Posts API has no such state. It publishes now or not at all |
| Drafts, unpublished posts | Same |
| Automatic token renewal | Self-serve tokens can't be refreshed without the "Programmatic Refresh Tokens" partner status |

**`linkedin_get_post` doesn't work either** on a self-serve app. On 2026-12-29 a real request returned 403 `partnerApiPostsExternal.GET`. Check published posts with your own eyes on your profile.

If you ever need analytics or post lists through the API itself, you have to apply to LinkedIn for partner access (Community Management API). It's a separate, longer process, not a code change.

## API version
The connector sends the header `LinkedIn-Version: <LINKEDIN_API_VERSION>` (format `YYYYMM`). LinkedIn releases a version every month and supports each for about a year. If every request starts failing with a version error (HTTP 426, "Requested version ... is not active"), set a newer `LINKEDIN_API_VERSION` in the token file. Current versions: https://learn.microsoft.com/linkedin/marketing/versioning

**This happened on 2026-12-29, during the first real post.** The connector's default, `202411`, had already been retired. It is now `202611` (active on that date) both in the code (`DEFAULT_VERSION` in `linkedin_graph.py`) and in `linkedin-tokens.env.example`.

**One more trap:** editing `LINKEDIN_API_VERSION` isn't enough. `server.py` loads its settings once at startup. **Quit the Claude app completely and reopen it**, or you will keep getting error 426 even with the right value in the file.

## Token lifetime
2 months (5184000 seconds) from the day it was issued, no automatic renewal. Confirmed on the Auth tab of a real app (2026-12-28). Module 60 shows how to renew.

## If something on this list becomes available
Test it on a real account, update the table and the module's status ("tested on a real account, date"), and only then tell people it works.
