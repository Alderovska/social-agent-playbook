---
module: 51-skills
status: draft (steps checked against Claude's help pages 12.2026)
time: ~30 min for the first skill
who: you, or the manager responsible
---

# 51. Turning instructions into Claude skills

## Why
A skill stores a ready scenario: steps, rules, a report template. You write one phrase ("make the weekly ad report") and Claude does it the same way every time, without a long explanation in each chat.

## Requirements
- The scenario already works by hand (modules 30-49) and you've checked it at least twice.
- **Code execution and file creation** is on in Claude (Settings → Capabilities; on Team and Enterprise the owner turns it on in Organization settings → Plugins & skills → Policy together with **Skills**).

## What to make a skill
| Skill | Not a skill |
|---|---|
| A weekly report with a fixed template | A one-off question |
| Creating a campaign with your naming scheme (all drafts) | Tokens, passwords, IDs (IDs are in the setup record) |
| Preparing a post by brand rules and the monetization checklist | What a scheduled task (module 50) already does |
| Reviewing comments with reply templates | |

## What a skill looks like
A folder with the skill's name and a required `SKILL.md` file:
```
fb-weekly-report/
  SKILL.md            # description and steps
  report-template.md  # (optional) template, examples, checklist
```
How `SKILL.md` begins:
```
---
name: fb-weekly-report
description: Weekly report on Meta ads and posts. Use when asked for a weekly report, last week's results or a Facebook/Instagram summary.
---
1. Take the names of the ad account, page and Instagram from the setup record (project file).
2. Ads: spend, results, cost per result for 7 days against the previous 7 (Meta Ads MCP).
3. Posts: metrics from module 33.
4. Fill in report-template.md.
5. Don't change anything in the account and don't publish.
```
The `description` decides when Claude picks the skill, so use the phrases people really say, in the language they use.

## Steps
1. The easiest way: ask Claude to "make a skill from this chat" or "create a skill for the weekly report" (the built-in skill-creator), then check the text. Or write `SKILL.md` from the sample above.
2. In every skill that changes something, add the rule from module 03: "show what you will do and wait for my yes".
3. Zip the folder (the folder itself, not its contents separately).
4. Claude → **Customize → Skills** → "+" → **Create skill** → **Upload a skill** → ZIP.
5. Turn on the switch next to the skill.
6. For a team (Team/Enterprise): three dots next to the skill → **Share** (specific people, view only) or **Publish to org** (everyone). The owner first allows sharing in Plugins & skills → Policy.
7. Claude Code picks these skills up by itself if you log in with the same account (in `/skills` they are under "claude.ai sync").

## Skills worth making
| Skill | Based on modules |
|---|---|
| `fb-weekly-report` | 33, 48 |
| `fb-account-check` | 40 |
| `fb-campaign-draft` (drafts only, naming scheme) | 41-43 |
| `fb-post-prep` (text + monetization checklist, no publishing) | 30, 52 |
| `fb-comments-review` (reply drafts) | 32 |

The skill text is the same for every brand. Claude takes names, IDs and budgets from the setup record.

## Which skills you already have
Ask Claude "show my skills" (or "which skills do I have for Facebook"). It sees all enabled skills, your own and from plugins.
- The names from this repository start with `fb-`.
- Look for plugin skills that catch the same requests. For example, the Small Business plugin has `ad-manager` ("are my ads working") and `social-content-engine` ("what should we post"). If Claude picks the wrong one, add your exact phrases and the words "Meta/Facebook" to your skill's `description`.

## Check
In a new chat, write a phrase from the `description` with no explanation ("make the weekly report"). Claude should show that it's using the skill and return the result in the template's format.

## What this gives Claude
The same quality every time, whoever asks. A new teammate gets working scenarios on the first day.

## Safety and limits
- Never put tokens, passwords, IDs or personal data in a skill.
- Check skills from other people before uploading them. They can contain instructions and scripts.
- A shared skill is view-only for colleagues. The author makes changes and uploads it again.

## Common errors
| Symptom | Cause | What to do |
|---|---|---|
| No Skills section | Code execution or Skills is off | Settings → Capabilities, or ask the organization owner |
| The ZIP is rejected | No folder with `SKILL.md` at the top of the archive, or a wrong header | Check `name` and `description` between the `---` lines |
| Claude doesn't use the skill | The `description` doesn't resemble the request | Add the phrases people really use |
| The skill acts without asking | It lacks the rules from module 03 | Add a "wait for my yes" step, set Meta tools to "Needs approval" |

## Add to your setup record
Which skills are on and who wrote them (for updates).

## Ready-made skills
Eight skills for the whole ad cycle (audit, brief, copy, scripts, reference videos, campaign draft, QA, checking other people's skills) are in `skills/` and described in module 53.
