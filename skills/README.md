# Claude skills for Meta ads

Eight skills that together cover the cycle: audit → brief → copy and scripts → campaign draft → check before launch. The full guide with ready requests is in [module 53](../instructions-library/facebook/53-agency-skill-pack.md).

| Folder | When it's used |
|---|---|
| `fb-ad-audit` | "audit my ad account", "why are leads so expensive" (not tested on live data) |
| `fb-creative-brief` | "creative brief", "what should we test" |
| `fb-ad-copy` | "write ad copy", "ad variants" |
| `fb-reels-script` | "Reels script", "storyboard" |
| `fb-reference-video` | "break down this video", "remake this clip", "OpenMotion" |
| `fb-campaign-draft` | "build a campaign", "set up the ads in the account" |
| `fb-creative-qa` | "check this creative", "QA before launch" |
| `skill-safety-check` | "check this skill", "is it safe to install" |

Build the ZIPs: `bash skills/build-zips.sh` → `dist/skills/<name>.zip`.

The skills reply in the language you write in. If Claude doesn't pick a skill when you ask in another language, add your own phrases to its `description`.

Rules for all of them: no IDs or tokens inside (they come from the setup record, module 01), and nothing goes public without a person's "yes" (module 03).
