---
module: 32-comments-and-messages
status: reading and replying on Instagram tested (2026-12-04, again 2026-12-09); hiding and messages not tested
time: ~10 min
who: you, or the manager responsible
---

# 32. Comments and messages

## Why
Claude reads comments under your Facebook and Instagram posts, drafts replies and, after your "yes", replies or hides spam.

## Requirements
- Modules 21-23. Permissions: `pages_read_user_content`, `pages_manage_engagement` (Facebook), `instagram_manage_comments` (Instagram).

## Requests
| What | Request |
|---|---|
| Comments on Facebook posts | `GET <page-id>/posts?fields=comments.summary(true){id,from,message,created_time}` |
| Reply on Facebook | `POST <comment-id>/comments` `message=...` |
| Hide on Facebook | `POST <comment-id>` `is_hidden=true` |
| Instagram comments | `GET <ig-user-id>/media?fields=comments{id,username,text,timestamp}` |
| Reply on Instagram | `POST <comment-id>/replies` `message=...` |
| Hide on Instagram | `POST <comment-id>` `hide=true` |

## Check
"Show comments on the last 5 posts on Facebook and Instagram" → the number and text of comments.
Tested 12.2026: Instagram comments come with the username, and a reply is published and appears in the list under `replies`. The Facebook request works, but we haven't read real comments there yet. The connector from module 23 shows comments together with replies, so Claude sees what has been answered.

## Limits
- According to Meta's docs, in Development mode the author of a Facebook comment (`from`) may be missing for people outside the app. Our test page had no Facebook comments, so this isn't confirmed. If the author is missing, you need the Business Asset User Profile Access feature (and App Review).
- This app can't read **messages (Messenger, Direct)**. They need the `pages_messaging` permission, which the page use case doesn't have (tested: error #200). Messages require a separate Messenger use case, `instagram_manage_messages` and App Review.

## Safety
- Every reply or hidden comment needs a "yes". We don't set up auto-replies without a person.
- Complaints and legal questions go to a person first.

## Add to your setup record
Who approves replies, whether messages are connected.
