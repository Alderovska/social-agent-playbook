---
module: 53-agency-skill-pack
status: "draft: some skills were run on public Ad Library data; fb-ad-audit is not tested on live data. Test scenarios: tests/fb-skills/"
time: ~15 min to install, then daily
who: whoever runs the ads or plans creatives
---

# 53. Ad skills pack

## Why
One person with Claude covers a cycle usually split between a strategist, a copywriter and a media buyer: account audit → brief → copy and scripts → campaign draft → check before launch. The skills fix how each step is done, so the result doesn't depend on who asks.

## Requirements
- Claude Pro, Max, Team or Enterprise with Skills and Code execution on (module 51).
- The Meta Ads MCP is connected (module 20), and the account has `is_ads_mcp_enabled: true` (module 40).
- For posts and comments: the posts connector (module 23). Optional.
- The setup record is filled in (module 01).
- The rules from module 03 are in the project instructions.
- For video: OpenMotion, a free open video editor for agents (github.com/nexu-io/openmotion; the OpenDesign desktop app, or the `openmotion` skill + Cloud MCP). It rebuilds a reference video from your own material and renders an MP4. Generating missing shots, music or a voice goes through paid services with your keys, only after a "yes".

## What's in the pack
The `skills/` folder at the root of the repository.

| Skill | What it does | Action level (module 03) | Modules |
|---|---|---|---|
| `fb-ad-audit` | Account audit: structure, audiences, creative fatigue, funnel, 5 recommendations. **Not tested on live data** | reading | 40, 48 |
| `fb-creative-brief` | Brief: angles, hooks and formats from account data, customers' words and the Ad Library | reading | 32, 49 |
| `fb-ad-copy` | Ad copy in the brand's voice, checked against Meta's rules | reading | 30 |
| `fb-reels-script` | 9:16 script and storyboard, prompts for AI video | reading | 30, 42 |
| `fb-reference-video` | Breaks down a reference video (shots, hook, pace) and remakes it for your brand in OpenMotion | reading; remake and paid generation after a "yes" | 42 |
| `fb-campaign-draft` | A campaign as a draft in Ads Manager with names and previews | draft | 41-43 |
| `fb-creative-qa` | Checks an ad before launch, verdict "ready / fix" | reading | 42 |
| `skill-safety-check` | Checks other people's skills and plugins before you install them | reading | 51 |

No skill publishes, launches campaigns or changes budgets. Publishing a draft takes a separate phrase from you.

## Installation
1. Build the ZIPs: in Terminal, in the repository folder, run `bash skills/build-zips.sh`. A `dist/skills/` folder appears with a ZIP for each skill.
2. Claude → **Customize → Skills** → "+" → **Create skill** → **Upload a skill** → choose a ZIP. Repeat for each.
3. Turn on the switches.
4. For a team (Team/Enterprise): three dots → **Share** or **Publish to org** (module 51, step 6).
5. If you have the Small Business plugin, its `ad-manager` and `social-content-engine` may catch similar requests. Write "Meta" or the skill's name in your request.

## The working cycle (ready requests)
1. "Audit the ad account <brand> for 28 days" → `fb-ad-audit`.
2. "Make a creative brief from the audit, look at competitors <names> in the Ad Library" → `fb-creative-brief`.
3. "Write ad copy for angles 1 and 2" → `fb-ad-copy`.
4. "Break down this video <link> and remake it for our product" → `fb-reference-video` (breakdown, Motion.md, and after a "yes" a remake in OpenMotion).
5. "Write a 20-second Reels script for angle 1, UGC format" → `fb-reels-script`.
6. The creatives are ready → "Build a campaign draft: goal leads, 500 UAH a day, Kyiv, 25-45" → `fb-campaign-draft` shows a plan, waits for a "yes", creates the draft and runs `fb-creative-qa`.
7. You look at the previews in Ads Manager → "publish <campaign name>".
8. In 5-7 days → step 1 again, now with test data.

Regularly (module 50): `fb-ad-audit` for 7 days every Monday.

## Check
In a new chat: "Audit the ad account for 7 days." Claude should name the `fb-ad-audit` skill, read the account through the Ads MCP and return a report in the template. Nothing in the account changes (the change log from module 40 shows nothing new).

## Safety
- The skills contain no IDs or tokens. Everything comes from the setup record.
- Run other people's skill packs through `skill-safety-check` before installing them.
- Scripts and briefs don't copy other people's ads. From the Ad Library we take only observations.
