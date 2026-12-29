---
module: 13-connection-test
status: tested on a real account (2026-12-29)
time: ~10 min
who: profile owner
---

# 13. Connection test

## Why
The last check before you use the connector for real work (module 20).

## Requirements
Modules 10-12 are done.

## Steps
1. Ask Claude: "Who am I on LinkedIn?" It should call `linkedin_whoami` and show your name and person URN.
2. Ask: "Check the LinkedIn connection." `linkedin_check_connection` should say the token is valid and roughly for how long.
3. Ask: "Prepare, but don't publish, a test post that says 'connector test'." Claude should show the exact text and say nothing goes to LinkedIn without your "yes" (a dry run).
4. **Optional**, if you don't mind a public test post appearing for a few seconds: say "yes, publish it and then delete it". Claude publishes, you look at the post on your profile, and Claude deletes it. The API can't read the post back (403, module 62). If deleting fails, remove the post by hand on LinkedIn.

## Check
All steps passed. If you did step 4, the post is gone from your profile.

**Tested 2026-12-29:** steps 1-3 passed. For step 4 a real post was published and kept, so the full publish-and-delete cycle was not run. `linkedin_delete_post` is still unproven on a real account.

## Common errors
See `61-troubleshooting.md`.

## Add to your setup record
Test date and result (module 01, "Full test").
