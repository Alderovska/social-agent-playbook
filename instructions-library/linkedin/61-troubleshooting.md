---
module: 61-troubleshooting
status: draft
time: as needed
who: profile owner / agent
---

# 61. LinkedIn troubleshooting

| Symptom | Likely cause | What to do |
|---|---|---|
| `linkedin_whoami` → 401 | The token expired, is wrong, or comes from another file | Module 11 (new token), check `LINKEDIN_TOKENS_FILE` |
| `linkedin_whoami` → 403 | The app lacks "Sign In with LinkedIn using OpenID Connect" | Module 10, Products tab |
| `linkedin_create_post` → 403 | "Share on LinkedIn" is missing, or the token has no `w_member_social` scope | Module 10, then module 11 again |
| `linkedin_get_post` → 403 `partnerApiPostsExternal` | LinkedIn doesn't let self-serve apps read posts | Nothing is broken. Look at the post on your profile (module 62) |
| `linkedin_create_post` → 422 | The request doesn't match the current Posts API | Show the exact error and check `LINKEDIN_API_VERSION` in the token file (module 62) |
| `linkedin_check_connection` → "client_id/client_secret required" | `LINKEDIN_CLIENT_ID_*` or `LINKEDIN_CLIENT_SECRET_*` is missing from the token file | Run `get_token.py` again (module 11), it writes both |
| `get_token.py` ends with "No response from LinkedIn" | The redirect URI doesn't match, or the browser never came back | Compare with module 10, try another `--redirect-uri` port |
| selftest can't reach `api.linkedin.com` | A firewall or VPN blocks it | Check that `https://api.linkedin.com` and `https://www.linkedin.com` open on your computer |
| The post went out without its image or link | `image` or `article_url` wasn't passed, or `linkedin_upload_image` wasn't called first | Module 20, the two-step image process |
| `linkedin_create_post` → HTTP 426 "Requested version ... is not active" | LinkedIn retired the version in `LINKEDIN_API_VERSION` (**happened 2026-12-29** with the old default `202411`) | 1) Set a current `LINKEDIN_API_VERSION` in the token file (module 62, format `YYYYMM`). 2) **Quit the Claude app completely and reopen it.** The connector reads its settings once at startup, so editing the file alone changes nothing |

If you can't find the cause, tell the person the exact error (without the token) and what you were doing. LinkedIn Developer support is reachable through developers.linkedin.com. We haven't checked the address of an API status page, so don't guess it.
