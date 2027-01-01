# HANDOFF – homepage

## State (12 Dec 2026)
- Plugin cards (VST + FX) get a big **DOWNLOAD** button from the page script: it links to the P0RT4L file for the
  visitor's system (Mac: the .pkg), taken from P0RT4L's newest *complete* release in releases.json. Phones and unknown
  systems go to the P0RT4L section. The direct files stay under it as small links ("Files: Windows · Mac · Linux").
- Cards only switch to a new version once every platform file is in the release (rule in tools/update_releases.py, PR #102).
- Nightly link check: `.github/workflows/links.yml` runs `tools/check_links.py` against the live site at 02:41 UTC and
  turns red on a dead download link (links the page script repoints to a real file count as fine).

## Discord news: one channel (since 28 Dec 2026)
- Everything (VST, FX, MPC, FM-1, P0RT4L) goes to #plugin-news through DISCORD_WEBHOOK_VST; one post per release, an MPC version
  is named in it. The MPC, FM-1, BETA and SWTD.audio channels and the beta poster (beta.yml, tools/beta.py) are gone.
- The secrets DISCORD_WEBHOOK_MPC, _FM1 and _BETA are no longer used.

## Rules quiz (live since 21 Dec 2026, rebuilt 1 Jan 2027)
- New members only see #rules until they pass it. Buttons are answered by the Cloudflare worker `rules-quiz` (quiz/worker.js);
  the Discord side is tools/rules_quiz.py, run by .github/workflows/rules-quiz.yml (mode = the word in quiz/command.txt, pushed).
- Point of the rebuild: requests (synths, features) belong under the latest YouTube video, not on the server. Three of the seven
  questions are about that, a wrong answer shows the rule at once and goes back to question 1 (60 s wait), and the last button
  before the door is "Got it, requests go on YouTube". `node quiz/test.mjs -v` plays it through; it runs before every deploy.
- Change questions: edit quiz/questions.json and push, the worker redeploys by itself. Text of the quiz post: `post()` in
  tools/rules_quiz.py, then push the word `post`. Undo the lock: `unlock`.
- The rules text itself is a post of the owner's account: no bot can edit it, only he can (or the browser he is signed in to).
- Everybody who joined before 21 Dec got the role Member without the quiz.
- Bot: "swtd presets" (secret DISCORD_BOT_PRESETS). Role "Member" + quiz post: quiz/state.json.

## Postman (live since 25 Dec 2026)
- 25 Dec: the MPE slide post for the 22 synths (promised in the bug chat) is in the queue, with a round of small fixes. It goes out by itself: do not write a second one.
- `tools/postman.py`, last job of "Update website": a post in `announcements/queue/` with `<!-- wait: HYDRATE >3.8 -->` goes to Discord
  once the page shows that version; a DRAFT pull request with the label `after-release` and the same line is merged then.
  So no chat has to wait for a release. How to write one: `announcements/queue/README.txt`.
- What waits longer than 12 hours: issue "Postman: something waits too long". Its first runs had an empty queue; the first real post is still to come.
- auto-merge.yml cannot merge a pull request that changes a workflow (GitHub refuses): merge it with the owner's access.

## Open
- First real run of the link check: look at the list if it is red (it may find old dead links on cards).

## Next step
- Nothing planned; after the first link-check run, fix whatever it lists.
