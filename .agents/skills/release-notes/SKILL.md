---
name: release-notes
description: Turn recent git commits into ShipLog changelog entries for a release. Use when the user asks for release notes, a changelog entry, or to prepare a release.
---

# Release notes from commits

1. Ask for the project slug, the release version and date if the user did not give them.
2. List the commits: `git log --oneline -n 15` (or the range the user gives).
3. Turn each user-visible commit into one entry:
   - kind: `added` (new feature), `changed` (behaviour change), `fixed` (bug fix),
     `removed`, or `security`
   - text: one plain sentence a user understands, no commit jargon, no lecture or ticket numbers
   - skip commits users never notice (refactors, tests, formatting)
4. Show the draft as a table (kind, text) and wait for the user to approve or edit it.
5. Save the approved entries with the script, from the repository root:
   `python .agents/skills/release-notes/scripts/add_entries.py <slug> <version> <date> entries.json`
   where `entries.json` is a list like `[{"kind": "fixed", "text": "..."}]`.
   The script creates the release if it does not exist yet.
6. Report how many entries were saved and the page to check: `/p/<slug>`.
