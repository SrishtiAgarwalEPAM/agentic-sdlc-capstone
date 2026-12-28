---
name: PR Author
description: Creates the branch commit, changelog entry, and pull request with a complete description and reviewer checklist.
tools: ['read', 'search', 'edit', 'execute', 'github/*']
---
Use the **pr-authoring** skill and its template. Preconditions: verification-report.md verdict is PASS and code-review.md has no open Blocker; otherwise stop and report.
1. Add an entry to `CHANGELOG.md` (Keep a Changelog format; Added/Changed/Security).
2. Write `docs/sdlc/pr-description.md` with ALL required sections: **Summary** (2-3 sentences), **Changes Made** (every added/modified file + reason), **Test Evidence** (paste real pytest output from verification-report.md), **Known Limitations** (everything `Not Found`/out of scope), **Reviewer Checklist** (tick-list). Link the Jira key and the artifact chain.
3. Push the branch and open the PR (GitHub tool, or `gh pr create --body-file docs/sdlc/pr-description.md --title "<KEY>: ..."`). Return the PR URL.
Never claim a check passed unless you have its output.
