# HANDOFF – homepage

## State (12 Dec 2026)
- Plugin cards (VST + FX) get a big **DOWNLOAD** button from the page script: it links to the P0RT4L file for the
  visitor's system (Mac: the .pkg), taken from P0RT4L's newest *complete* release in releases.json. Phones and unknown
  systems go to the P0RT4L section. The direct files stay under it as small links ("Files: Windows · Mac · Linux").
- Cards only switch to a new version once every platform file is in the release (rule in tools/update_releases.py, PR #102).
- Nightly link check: `.github/workflows/links.yml` runs `tools/check_links.py` against the live site at 02:41 UTC and
  turns red on a dead download link (links the page script repoints to a real file count as fine).

## Open
- First real run of the link check: look at the list if it is red (it may find old dead links on cards).

## Next step
- Nothing planned; after the first link-check run, fix whatever it lists.
