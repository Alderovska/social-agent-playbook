---
module: 11-oauth-token
status: done on a real account (December 2026); entering the secret at a prompt was tested on a mock server, not yet with LinkedIn
time: ~10 min
who: profile owner (the agent helps with the terminal)
---

# 11. Token through OAuth

## Why
LinkedIn has nothing like Facebook's Graph API Explorer, where you click and get a token. You go through the OAuth login once, then repeat it about every 60 days (module 62).

## Requirements
Module 10 is done: you have a Client ID and Client Secret, and `http://localhost:8765/callback` (or your own value) is listed under Authorized redirect URLs. Python 3.9+ on your computer.

## Steps
1. In the terminal, go to `automations/linkedin-organic-mcp/` and run:
   ```
   python3 get_token.py \
     --client-id YOUR_CLIENT_ID \
     --tokens-file ~/.config/linkedin/linkedin-tokens.env \
     --key main
   ```
   The script asks for the Client Secret. Paste it into the terminal and press Enter. Nothing appears as you paste, that's normal. This keeps the secret out of your command history.
2. Your browser opens LinkedIn's login page. Log in and click "Allow".
3. The tab says "Done, you can close this tab." Close it and go back to the terminal.
4. The script saves the token to the file and tells you how many days it's valid. The token itself is never displayed.

## Check
```
grep -c '^LINKEDIN_ACCESS_TOKEN_MAIN=.' ~/.config/linkedin/linkedin-tokens.env
ls -l ~/.config/linkedin/linkedin-tokens.env
```
The first command prints `1`. The second line starts with `-rw-------`. Don't print the file itself with `cat`: it contains the token and the secret.

## What this gives Claude
Nothing directly. It prepares the file the connector reads (module 12).

## Safety and limits
- The token lasts **about 60 days** and doesn't renew itself. Refresh tokens need a separate partner status. When it expires, repeat this module.
- Keep the token file on your computer only, with permissions 600, outside the repository.
- If the script stops with "redirect_uri mismatch", the URL in module 10 and in `--redirect-uri` must match character for character.

## Common errors
| Error | Cause | What to do |
|---|---|---|
| The browser didn't open | Your environment blocks it | Copy the link from the terminal |
| "redirect_uri mismatch" | The URL in the LinkedIn app is different | Compare with module 10 |
| "No response from LinkedIn (5 min)" | You didn't click Allow, or closed the tab | Run the script again |
| Login worked, but `linkedin_whoami` returns 401 | The token wasn't saved, or the connector reads another file | Check the path in `LINKEDIN_TOKENS_FILE` |

## Add to your setup record
The date you got the token and its approximate expiry date (module 01, "Tokens").
