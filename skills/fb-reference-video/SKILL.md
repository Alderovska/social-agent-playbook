---
name: fb-reference-video
description: Breakdown of a reference video (your own video, a Reels/TikTok link, an ad from the Meta Ad Library) - structure, hook, pace, shot list, on-screen text, sound - and a plan to remake it in OpenMotion for your brand. Use when asked to "break down this video", "use this as a reference", "make one like this for us", "remake this clip", "OpenMotion".
---

# Reference video breakdown and remake

Goal: understand why someone else's video works and build your own with the same mechanics but your own shots, texts and brand. We don't use other people's footage, music, voice, texts or logos.

## 0. What you need
- The reference: a file, a social media link or an `ad_snapshot_url` from the Ad Library (`ads_library_search`). Downloading someone else's video needs the person's separate permission (file name, source, size). Without a file, go through the shots in a browser on the ad's page. There will be no sound, so restore lines from the subtitles and say so in the breakdown. Direct video links (fbcdn) are temporary.
- The brand: logo, colors, fonts, product, tone, facts you may state. If there's a brief (`fb-creative-brief`), take them from there.
- **OpenMotion** (an open video editor for agents, github.com/nexu-io/openmotion). Check whether its MCP server `openmotion` is connected: look at the list of tools (`/mcp` in Claude Code). It appears after installing the OpenDesign desktop app, or the `openmotion` skill with Cloud MCP. There's no separate CLI command, it works as an MCP server (stdio). Tools checked on 2026-12-11: `openmotion_get_project`, `openmotion_create_project`, `openmotion_import_assets`, `openmotion_open_preview` (begin / complete_generation / open), `openmotion_edit_project`, `openmotion_export_request`. If the names differ, take them from the list, don't guess. If the first call fails because editor credentials are required, the editor is still starting: wait and retry once.
- If OpenMotion isn't connected: break the video down another way (steps 1-2 with a video viewing skill, frames + a transcript, or the person's timecodes), and offer the remake (step 4) for when OpenMotion is in place.

## 1. Breakdown
Go through the video from start to end and fill in the table:

| # | Time | Shot (what we see) | Camera move / transition | On-screen text | Sound / voice | Why this shot |
|---|---|---|---|---|---|---|

Also count and write down:
- **Hook (0-3 s):** what stops the scroll - an action, a question, an unusual shot, a promise. Is it clear without sound.
- **Pace:** number of cuts, average shot length, where the pace changes.
- **Story:** problem → solution → proof → call to action, or another scheme. At which second the product and brand appear.
- **Text and subtitles:** size, position, whether they're in the 9:16 safe zone.
- **Sound:** music, voice, effects. Does the video work without sound.
- **Call to action:** what it asks for and when.

## 2. Why it works and what we take
Three columns: "mechanics we take" (hook, pace, order of blocks, type of transitions), "what we replace with our own" (product, shots, texts, voice, music, brand), "what doesn't suit the brand" (tone, promises, niche, Meta's rules for the niche).

## 3. Motion.md for the remake
OpenMotion doesn't read Motion.md (order of shots, length, transitions, what's replaced, a Brand Kit section) as a script. It's a written task from which Claude writes the scenes. Build it from the breakdown:
- shots in the same rhythm, but with the brand's content
- Brand Kit: logo, colors, fonts, tone, allowed facts, forbidden words
- 9:16 format, length, subtitles in the safe zone
- media list: what the person has (photos, video, screenshots), what to film, what to generate

Show the person the breakdown and Motion.md. Wait for a "yes" before step 4.

## 4. Remake in OpenMotion (after a "yes")
1. Create a project in OpenMotion, import the person's material and build the scenes from Motion.md. Put each scene in its own file, `compositions/<scene>.html`, otherwise the project linter rejects the build.
2. Generate missing images, clips, music or a voice through paid services with the person's keys only after a separate "yes" with an estimated price. OpenMotion shows generation prices only after login. If you aren't logged in, say so and don't start. Without generation, build from the person's material and animated text.
3. Show a preview, make changes the person describes, export an MP4 and save the project source. The editor opens only locally on that computer (127.0.0.1), so send the person the finished MP4 or frames, not a link to the editor.
4. Run the result through `fb-creative-qa`.

## 5. Next
- Script and caption for Reels: `fb-reels-script` (give it the breakdown table and Motion.md).
- Publishing: the posts connector (module 30), only after a "yes" to the exact text and file.
- Ads: `fb-campaign-draft`, only as a draft.

## Limits
- Templates and media from the OpenMotion library have their own licenses. Check them before commercial use.
- Don't recreate recognizable people, characters, voices or brands from the reference.
- Don't publish or launch anything within this skill.
