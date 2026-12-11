# SysCards live rules sync

This adds an automatic content sync while keeping the existing `rules.html` UI and chapter navigation.

## Add these files to the root of your GitHub Pages repository

- Replace the repository's existing `rules.html` with this folder's `rules.html`.
- Copy `.github/workflows/sync-rules.yml` into the same path in your repository.
- Copy `scripts/sync_rules.py` into `scripts/sync_rules.py`.

## One GitHub setting

In the repository, open **Settings → Actions → General → Workflow permissions** and select **Read and write permissions**, then save.

## Test it

Open **Actions → Sync SysCards rules from Google Docs → Run workflow**. The first run downloads the published Google Doc and creates `rules-content.json`. Later runs check every 15 minutes and commit only when the rules have changed.

The published Google Doc must remain publicly viewable. Keep its existing automatic republishing setting enabled.

The current text bundled inside `rules.html` remains as a fallback if the sync file is unavailable. The sync script refuses to overwrite the last good version if it cannot detect all eight chapter headings.
