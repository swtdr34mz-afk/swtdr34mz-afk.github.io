# HANDOFF – homepage

## State (12 Dec 2026)
- Plugin cards (VST + FX) get a big **DOWNLOAD** button from the page script: it links to the P0RT4L file for the
  visitor's system (Mac: the .pkg), taken from P0RT4L's newest *complete* release in releases.json. Phones and unknown
  systems go to the P0RT4L section. The direct files stay under it as small links ("Files: Windows · Mac · Linux").
- Cards only switch to a new version once every platform file is in the release (rule in tools/update_releases.py, PR #102).
- Nightly link check: `.github/workflows/links.yml` runs `tools/check_links.py` against the live site at 02:41 UTC and
  turns red on a dead download link (links the page script repoints to a real file count as fine).

## Rules quiz (21 Dec 2026, in progress)
- New members only see #rules until they pass a 5-question quiz (quiz/questions.json). Buttons are answered by the
  Cloudflare worker `rules-quiz` (quiz/worker.js); one-off Discord setup in tools/rules_quiz.py, run by
  .github/workflows/rules-quiz.yml (mode = the word in quiz/command.txt, pushed; or Run workflow).
- Bot: "swtd presets" (secret DISCORD_BOT_PRESETS, it has Manage Roles). Role "Member" + quiz post exist (quiz/state.json).
- Blocked: the secret CLOUDFLARE_API_TOKEN is missing in this repo (wrangler says so) – Tom adds it.
- Then: mode `setup` (deploys the worker, sets it as the bot's interactions URL), check it went green, then mode `lock`
  (all current members get Member, @everyone loses View channels). Undo: mode `unlock`.

## Open
- First real run of the link check: look at the list if it is red (it may find old dead links on cards).

## Next step
- Nothing planned; after the first link-check run, fix whatever it lists.
