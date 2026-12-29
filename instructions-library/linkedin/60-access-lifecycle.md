---
module: 60-access-lifecycle
status: draft
time: as needed
who: profile owner
---

# 60. Granting and revoking access

## Why
A LinkedIn token lasts about 60 days and doesn't renew itself. This module covers renewing it and removing access altogether.

## Renew the token (about every 60 days)
Repeat module 11 (`get_token.py`) with the same `--key`. The new token replaces the old one in the same file. You don't need to reinstall the connector, but **quit Claude completely and reopen it**: the file is read only at startup.

`linkedin_check_connection` shows how many days are left. Check it every week or two.

## Revoke access now
1. Open the app at developers.linkedin.com/apps. Delete the whole app, which cancels all its tokens, or just remove the "Share on LinkedIn" and "Sign In with LinkedIn" products.
2. Remove the connector from Claude: run `bash uninstall.sh` in `automations/linkedin-organic-mcp/`.
3. Delete the token file: `rm ~/.config/linkedin/linkedin-tokens.env`. If you want to reuse the Client ID and secret later, keep the file. After step 1 the token in it no longer works.

## Check
After step 1, any `linkedin_whoami` call returns an authorization error (401 or 403).

## Add to your setup record
The date you renewed or revoked access (module 01).
