---
module: 50-scheduled-tasks
status: draft (settings checked against Claude's help pages 12.2026, not tested on a real account)
time: ~15 min per task
who: you, or the manager responsible
---

# 50. Scheduled tasks in Claude

## Why
Claude does the routine by itself every day or week: a report on ads and posts, spend checks, account errors, a look at new comments. You only read the result and approve actions.

## Requirements
- A paid Claude plan (Pro, Max, Team, Enterprise). On Team and Enterprise an admin has to allow scheduled tasks.
- Module 20 (ads) and/or 23 (posts) is done, and the rows you need in module 25 are ✓.
- Module 03: the rules are in your project instructions.

## Where a task runs
| Option | Where | What it sees | When to use it |
|---|---|---|---|
| **Claude scheduled task** | In Claude's cloud, your computer can be off | Connectors added in Claude: Meta Ads MCP, Gmail, Drive and so on | Reports, ad checks, reviews |
| The same with **"Require this computer"** | On your computer, only while it's on and the Claude app is open | Also local folders and the local posts connector (module 23) | Reports on posts through the local connector |
| A timed script (module 52) | On a Mac or a server | Only the Graph API | Publishing at an exact time |

Important: the posts connector from module 23 runs on your computer. A cloud task can't see it, so for posts turn on "Require this computer" or take the report from Meta Business Suite.

## Steps
1. First do the task **by hand in an ordinary chat** until the result looks right. Schedule only what already works.
2. Create the task in one of these ways:
   - in any chat, describe the task and how often ("every Monday at 9:00 make a report...") → answer Claude's questions → **Schedule**
   - or in Claude → **Scheduled tasks** → **Create with Claude** or **Set up manually**
3. Frequency: hourly, daily, weekdays, weekly or manual. Daily is enough for ads, weekly for reports.
4. In the task text say:
   - which ad accounts, pages and Instagram accounts (names from the setup record)
   - the period and metrics
   - the format (a table, 5 points, "only if there's a problem")
   - what's forbidden: "Don't change, publish, launch or stop anything. Only read and suggest."
5. Check the task's connectors. Tools that change data must stay on **Needs approval** (module 03). The task then stops and waits for you instead of acting.
6. Run it once by hand (**Run now**) and check the result.

## Ready-made tasks (copy and fill in the names)
| Task | Frequency | Text for Claude |
|---|---|---|
| Morning ad check | weekdays, 9:00 | "Check account <name>: yesterday's spend against the 7-day average, campaigns with errors or rejected ads, ads with no impressions, anomalies. If all is well, one line. Don't change anything." |
| Budget check | daily, 18:00 | "Compare this month's spend in account <name> with the plan of <amount>. If the month-end forecast is more than 10% over, tell me which campaigns cause it and suggest changes. Don't change anything." |
| Weekly report | Monday, 9:00 | "Report for last week: ads (spend, results, cost per result, best 3 and worst 3 ads) and page and Instagram stats (module 33). Compare with the week before. Give 3 recommendations." |
| Comment review | daily | "Show new comments from the last 24 hours, mark customer questions and negative ones, draft replies. Don't reply yourself." (needs "Require this computer", module 32) |
| Connection check | monthly | "Check that the Meta connectors work: ad accounts are visible, `is_ads_mcp_enabled: true`, tokens are valid, data access lasts at least 14 more days." |

## Which tasks already exist
- Ask Claude "show my scheduled tasks". It sees the account's **cloud** tasks (name, schedule, on or off, last run).
- Tasks with "Require this computer" may be stored in the app on that computer, where Claude can't list them. Look in Claude → Scheduled tasks.
- Claude can't see or change connector permissions (Always allow / Needs approval). Check them yourself in Customize → Connectors.

## Check
After the first scheduled run, the list shows it as completed, and at least one number matches Ads Manager or Business Suite.

## What this gives Claude
Claude looks at your ads and content every day, and you get a conclusion and decisions to approve.

## Safety and limits
- Each run uses your Claude plan's limits. Don't schedule hourly tasks without a reason.
- A scheduled task **doesn't** approve actions. Publishing and changes to budgets or statuses need a person's "yes" (module 03).
- A task sees everything the connector can access. Limit ad accounts on Meta's side (module 20, step 7).
- For publishing at an exact time use module 52, not a scheduled task.

## Common errors
| Symptom | Cause | What to do |
|---|---|---|
| The task finished without Meta data | The connector asks every time, or your organization has to approve it | Reading tools → "Always allow", tools that change things stay on "Needs approval" |
| The report on posts is empty | A cloud task can't see the local connector | Turn on "Require this computer" and keep the Mac on |
| The task didn't start | The computer was asleep (only with "Require this computer") | Change energy settings or use a cloud task |
| The numbers don't match Ads Manager | Another time zone or attribution window | State the account's time zone and attribution in the task |
| No access to the ad account | The account is off for the Ads MCP, or the token expired | Module 61 |

## Add to your setup record
Scheduled tasks: name, frequency, who reads the result, whether it needs "Require this computer".
