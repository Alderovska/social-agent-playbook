---
module: 33-analytics-import
status: export and import into Notion done once by hand (2026-12-29, a 7-day period); the 365-day range and the monthly run are not tested
time: ~15 min the first time
who: profile owner + agent
---

# 33. Analytics: from LinkedIn's export to Notion

## Why
The API doesn't return analytics for personal profiles (module 62), but LinkedIn lets you download them as a file. The agent reads the file and fills in the board, so you don't type any numbers.

## Requirements
- The board from module 22.
- For the manual route, nothing else.
- For the automatic route: Claude in Chrome, a LinkedIn login in that Chrome, the Claude app on your computer and access to the Downloads folder. The computer has to be on when the task runs.

## Steps
1. Open `https://www.linkedin.com/analytics/creator/content/`.
2. Choose a period and **apply it**. Make sure the button shows the new period and not "7 days".
3. **Export** → **Confirm**. You get `AggregateAnalytics_<name>_<start>_<end>.xlsx`.
4. Check the dates in the file name.
5. Drop the file into the chat: "Update the board using module linkedin/33."

## How the agent reads the file
| Sheet | Contents |
|---|---|
| DISCOVERY | Period, impressions, members reached |
| ENGAGEMENT | Impressions and engagements by day |
| TOP POSTS | Two **independent** tables side by side: engagements on the left, impressions on the right. The rows don't match, join them by Post URL |
| FOLLOWERS | New followers |
| DEMOGRAPHICS | Job titles, industries, cities, companies |

- Dates are month/day/year, and numbers are stored as text.
- Find the card by its "Post link". If it exists, update "Views", "Engagements" and "Stats period". If not, create it.
- If a post is missing from the engagement table, leave the field empty. Don't write zero.
- The numbers cover **only the file's period**. In a weekly export an old post may show 1-3 views, and that's not its lifetime total. Compare only rows with the same "Stats period".

## Monthly run
The agent can create a scheduled task that does steps 1-5 in your Chrome. The task text must tell it to check the period before Export, compare the dates in the file, write nothing if they don't match, never type a password, and stop and tell you if LinkedIn has logged you out. Allow the Downloads folder on the task's page in the Claude app.

## What to do with the numbers
Once a month, look at which posts did best and what they share, whether your content mix matches the plan, and whether the demographics match your audiences. Then change the priorities of your topics (module 22). With only a few posts, don't draw conclusions yet.

## Check
Pick three cards. Their numbers match the file, and "Stats period" matches the dates in the file name.

## Common errors
| Error | Cause | What to do |
|---|---|---|
| The file covers 7 days although you chose 365 (**happened 2026-12-29**) | The period wasn't applied | Repeat step 2 and check the button before Export |
| The agent can't see the file | No access to Downloads | Allow it in the app on your computer, or drop the file into the chat |

## Add to your setup record
Date of the last export, its period, the task's name.
