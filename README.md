# swtdr34mz — website

The homepage for the synth plugins and FM-1 mods by **swtdr34mz**.

- `index.html` — the whole page (styles and scripts inside)
- `img/` — logo and screenshots
- `tools/update_releases.py` — writes `releases.json` with the newest release of every project on the page
- `tools/hub_catalog.py` — writes `hub.json`, the plugin list of the [P0RT4L](https://github.com/swtdr34mz-afk/P0RT4L) hub (the VST cards with their newest version and downloads)
- `.github/workflows/pages.yml` — builds and publishes the site on every change and once an hour, so new releases show up by themselves

A new project needs a new card in `index.html` with `data-repo="REPO-NAME"`; its version is then filled in automatically.
A VST card also gets its category, `data-cat="synth"`, `"drum"` or `"fx"`: the filter above the VST plugins and P0RT4L's
SYNTHS / DRUMS / FX sort it by that.
A renamed repo: change `data-repo` to the new name and add `data-was="OLD-NAME"`, so the next run does not announce it as a new instrument.
FM-1 mods also get an **⚡ Install** button that links to their card on The Firmware Hub:
`https://thefirmwarehub.com/#fw-ID`, where ID is the mod's id in https://thefirmwarehub.com/catalog.json (e.g. `offworld`).

## Discord announcements

After every deploy, `tools/announce.py` compares the releases the site showed before with the new ones and posts each
new release in **#plugin-news**: VST, FX, MPC and FM-1 mods together, one post per release. A project that
was not on the page before is announced as a new instrument. The channel is a Discord webhook in the repository
secret `DISCORD_WEBHOOK_VST`. To post a release again by hand:
Actions → "Update website" → Run workflow, and type the repo name (e.g. `RAND`).
