# Run LinkedIn, Facebook and Instagram with an AI agent

English | [Українська](README.uk.md)

A free template for people who are building a personal brand, blogging or looking for a job. Your AI assistant (the **agent**) collects post ideas, drafts posts, publishes them and brings the numbers back. Anything other people can see, or that costs money, waits for your "yes".

> Everything here is in English. The full Ukrainian version, modules included, is in the [`uk` branch](https://github.com/Alderovska/social-agent-playbook/tree/uk). Part of the Meta setup was tested in a Ukrainian interface, so a few button names may differ from what you see.

## Start here

1. Click **Use this template → Create a new repository** and choose **Private**. Your copy will fill up with personal notes. No GitHub account? Use **Code → Download ZIP**.
2. Give the folder to your agent and write: **"Read AGENTS.md and guide me step by step."** It can do that in your language.
3. Pick a route:

| You want | Go to | Time |
|---|---|---|
| Your personal LinkedIn profile | [LinkedIn](#linkedin-personal-profile) | 1-2 h |
| Facebook and Instagram | [Facebook and Instagram](#facebook-and-instagram) | 3-5 h |
| Only a board for ideas and drafts | Module [linkedin/22](instructions-library/linkedin/22-content-board.md), no connector needed | 30 min |

I have tested this only with Claude and on a handful of accounts. The `status` line at the top of each module says what worked and what nobody has tried yet. The connectors need a Mac. This is an unofficial project with no ties to LinkedIn, Meta or Anthropic.

**Never paste passwords or access tokens into a chat, an email or a messenger.** They belong in a file on your computer and in your password manager.

## LinkedIn (personal profile)

The agent publishes to your own profile after you approve the exact text. It can also keep an idea board in Notion, turn ideas into drafts and add your post analytics to the board.

Tested on a real account in December 2026: the LinkedIn app, the token, the connector, a text post, the board and one analytics import. Not tested yet: posts with an image or a link, deleting through the connector, scheduled tasks.

You need a LinkedIn profile, a Mac with Python 3.9+ and the Claude app, and a password manager. Steps 6 and 7 also need Notion connected to Claude. Fully automatic analytics needs Chrome with the Claude extension.

| Step | Time | What you get | Module |
|---|---|---|---|
| 1. Setup record and rules | 20 min | One document with IDs and dates, and an agent that asks before it posts | [01](instructions-library/linkedin/01-connection-passport.md), [03](instructions-library/linkedin/03-claude-rules.md) |
| 2. LinkedIn Developer app | 15 min | A Client ID and two products. LinkedIn's form asks for a company page, any page will do | [10](instructions-library/linkedin/10-developer-app.md) |
| 3. Token | 10 min | A token file on your Mac, valid for about 60 days | [11](instructions-library/linkedin/11-oauth-token.md) |
| 4. Connector and test | 20 min | Ask "who am I on LinkedIn?" and the agent answers with your name | [12](instructions-library/linkedin/12-organic-connector.md), [13](instructions-library/linkedin/13-connection-test.md) |
| 5. Your company's rules | 15 min | Every draft is checked against your restrictions and NDA | [21](instructions-library/linkedin/21-company-rules.md) |
| 6. Board, topics, drafts (optional) | 30 min | Ideas in Notion become drafts | [22](instructions-library/linkedin/22-content-board.md) |
| 7. Analytics (optional) | 15 min | Views and engagement on each card | [33](instructions-library/linkedin/33-analytics-import.md) |

Some things only you can do: log in to LinkedIn, accept its terms, type the Client Secret into the terminal, and say "yes" to each post and each scheduled task.

LinkedIn's API has no drafts. Once you say "yes", the post is public, so read the final text before you answer. More on daily posting in module [20](instructions-library/linkedin/20-publishing.md).

The token runs out after about 60 days. Module [60](instructions-library/linkedin/60-access-lifecycle.md) shows how to renew it, [61](instructions-library/linkedin/61-troubleshooting.md) covers errors, and [62](instructions-library/linkedin/62-limits-and-api-changes.md) lists what the connector can't do.

## Facebook and Instagram

You need:

- a Facebook account with admin rights in your business portfolio
- a Facebook page linked to a professional Instagram account
- an ad account with a payment method, if you plan to run ads
- a Mac for posting (ads work from any computer)
- a password manager and a private document for your setup record

On Claude's free plan you can add only one external connector.

Go in order. Each module ends with a check, and it's worth passing it before you move on.

| Step | Time | What happens | Module |
|---|---|---|---|
| 1. Setup record | 20 min | Names, IDs and who connected what. No tokens | [01](instructions-library/facebook/01-connection-passport.md) |
| 2. Rules for the agent | 10 min | What it may do alone and what needs your "yes" | [03](instructions-library/facebook/03-claude-rules.md) |
| 3. Meta cleanup | 30-60 min | Roles, two-factor login, and your page, Instagram and ad account in one portfolio | [10](instructions-library/facebook/10-portfolio-and-roles.md), [11](instructions-library/facebook/11-asset-linking.md), [13](instructions-library/facebook/13-portfolio-security.md), optional [14](instructions-library/facebook/14-page-profile-setup.md) |
| 4. Ads | 15 min | Meta's official connector, `https://mcp.facebook.com/ads` | [20](instructions-library/facebook/20-ads-mcp.md) |
| 5. Posts, comments, stats | 1-2 h | A Meta app, the tokens and the `meta-organic` connector | [21](instructions-library/facebook/21-meta-app-organic.md), [22](instructions-library/facebook/22-tokens.md), [23](instructions-library/facebook/23-organic-connector.md), sturdier tokens in [12](instructions-library/facebook/12-system-user-and-partners.md) |
| 6. Full test | 30 min | Reading, a draft, an unpublished post and an ad draft | [25](instructions-library/facebook/25-connection-test.md) |

Meta is switching its ads connector on account by account. If yours isn't ready, finish step 5 and use the backup in module [26](instructions-library/facebook/26-ads-connector.md). That backup hasn't been tested on a live ad account.

After setup, modules [30-33](instructions-library/facebook/30-publishing.md) cover posts, comments and stats, and [40-49](instructions-library/facebook/40-account-check.md) cover ads. You can also add [scheduled reports](instructions-library/facebook/50-scheduled-tasks.md), [ad skills](instructions-library/facebook/53-agency-skill-pack.md) and [calendar posting](instructions-library/facebook/52-autoposting.md).

## When something breaks

Start with the error table at the end of the module you're on, then open troubleshooting for [LinkedIn](instructions-library/linkedin/61-troubleshooting.md) or [Facebook and Instagram](instructions-library/facebook/61-troubleshooting.md). You can also show the error to your agent, without the token.

- **The agent doesn't see its new tools.** Quit the app completely and open it again.
- **It doesn't see your ad account.** Reconnect the ads connector and choose the right portfolio.
- **"Ads MCP is gradually being rolled out".** Meta hasn't enabled your account yet. Use module 26.
- **LinkedIn returns error 426.** The API version is out of date. See module [62](instructions-library/linkedin/62-limits-and-api-changes.md).

Still stuck? Open an issue with the step and the error text. Leave out tokens, IDs and personal data.

## Using another agent

The modules were written for Claude, and I haven't tried them with ChatGPT, Codex or anything else. In principle, any agent that supports MCP (a standard way to plug tools into AI apps) can use the connectors. `install.sh` registers them only in Claude, so elsewhere you add them by hand:

| Connector | Command | Variable with the token file path |
|---|---|---|
| `linkedin-organic` | `python3 ~/.local/share/linkedin-organic-mcp/server.py` | `LINKEDIN_TOKENS_FILE` |
| `meta-organic` | `python3 ~/.local/share/meta-organic-mcp/server.py` | `META_TOKENS_FILE` |

If you try it, open an issue and tell me what happened.

## What's inside

| Path | Contents |
|---|---|
| `AGENTS.md`, `CLAUDE.md` | Instructions for the agent, same text in both |
| `instructions-library/linkedin/` | 15 LinkedIn modules, map in [00-map](instructions-library/linkedin/00-map.md) |
| `instructions-library/facebook/` | 37 Facebook, Instagram and ads modules, map in [00-map](instructions-library/facebook/00-map.md) |
| `automations/` | Two connectors, calendar posting and sample token files |
| `skills/` | Claude skills for Meta ads, plus a safety check for skills you download |
| `tests/` | Made-up data for testing the ad skills |

## License

[MIT](LICENSE). Use it, change it, share it, sell what you build with it. Keep the license text with the author's name. No warranty.
