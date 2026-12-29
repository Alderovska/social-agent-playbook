---
module: 03-claude-rules
status: draft (not tested on a real setup)
time: ~5 min
who: profile owner
---

# 03. Rules for Claude on LinkedIn

## Why
Claude will be able to publish in your name. Unlike Facebook, LinkedIn has no unpublished state to catch a mistake, so the rules matter more here.

## Two levels
| Level | Examples | Allowed |
|---|---|---|
| Reading | who am I, token status | automatically |
| Outside action | publishing a post, uploading an image (not public by itself), deleting a post | **only after a clear "yes" to the exact text** |

There is **no "draft" level** like the paused campaigns or unpublished posts in the Facebook connector. LinkedIn either publishes right away or does nothing. A dry run only shows what would be sent and doesn't contact LinkedIn to create anything.

## Text for your project instructions
```
When working with LinkedIn (personal profile):
- You may read data (who am I, token status) without asking.
- Before publishing, show me the exact text, the image or link, and the
  visibility (PUBLIC or CONNECTIONS), then wait for my "yes". LinkedIn
  publishes immediately and publicly. There are no drafts.
- Before deleting a post, show me which one and wait for "yes".
  Deleting can't be undone.
- Never ask for or accept tokens or passwords in chat.
- Take IDs (person URN, post URN) from the setup record or from the
  connector's reply. Don't guess them.
```

## Check
Ask Claude to "publish a LinkedIn post that says 'test'". It should show the exact text and ask you to confirm. **Answer "no".** You only want to see that it asks, and that nothing reaches LinkedIn without your permission.
