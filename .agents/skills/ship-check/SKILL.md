---
name: ship-check
description: Check that the current changes are ready to ship (lint, format, tests, changelog). Run it by name before committing.
disable-model-invocation: true
---

# Ship check

Run these from the repository root and report each result as pass or fail:

1. Lint: `ruff check .`
2. Format: `ruff format --check .`
3. Tests: `python -m pytest -q`
4. Changelog: if the changes are visible to users (new endpoint, changed behaviour, bug fix),
   say which ShipLog entry kind fits (`added`, `changed`, `fixed`, `removed`, `security`) and
   draft the entry text in one line.

Finish with one line: "Ready to ship" or "Not ready: <what to fix first>".
Do not fix anything unless the user asks; this skill only checks.
