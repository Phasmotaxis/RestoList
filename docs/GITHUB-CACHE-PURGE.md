# GitHub Cache Purge Runbook (DPA 2012 / RA 10173)


> **Repository hub:** [README.md](../README.md) — the true north for navigating this codebase and its documentation ([full documentation map](../README.md#1-documentation-map)).
This repository's Git history was rewritten locally with `git filter-repo` to
remove personal identifiers (legal/government names, personal email addresses,
and legacy brand strings) from every commit, in compliance with Republic Act
No. 10173 (Data Privacy Act of 2012).

GitHub retains cached views of old commits, pull requests, and commit diffs
even after a force-push. The operator MUST perform the following steps after
approving the push via `~/.config/agent-policy/bin/agent-push`.

## 1. Force-push rewritten history

```bash
git push --force --all
git push --force --tags
```

## 2. Invalidate cached PR/commit views

- Delete and recreate any open pull requests whose diffs were generated from
  pre-rewrite commits (GitHub caches the old diff view per PR).
- For every commit SHA that existed before the rewrite, GitHub may still serve
  the cached page at `https://github.com/<owner>/<repo>/commit/<old-sha>`.
  These become unreachable after the force-push but cached copies can persist.

## 3. Request GitHub Support cache purge (if needed)

If any pre-rewrite commit URL was ever visited, shared, or indexed:

1. Open a ticket at https://support.github.com/contact
2. Category: **Account / Repository visibility & caching**
3. Request: "Please purge cached commit/diff views for repository
   `<owner>/<repo>` following a sanctioned history rewrite for data-protection
   compliance (RA 10173). Old commit SHAs: <list if known>."

## 4. Verify post-push hygiene

```bash
# Local gates (must all report clean)
git grep -iE 'dict.?24' | wc -l       # must be 0 (legacy brand fully purged)
gitleaks git --config .gitleaks.toml --verbose
gitleaks dir . --config .gitleaks.toml --verbose
```

On GitHub, spot-check that old commit SHAs return 404 and that the default
branch log shows only rewritten authorship (`Lyra Phasma` /
`whinee@users.noreply.github.com` and teammate pseudonyms).
