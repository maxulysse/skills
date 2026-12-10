---
name: commit-push
description: Deslop, commit and push the current work. Use when the user says "commit and push", "commit", "push", or "let's commit".
---

# Commit and push

1. Load the `pr-workflow` skill. `git status` and `git diff` against the base. If on `main`, `master`, `dev` or `TEMPLATE`, create a branch first, unless the user pushes this repo straight to `main`.
2. Deslop the diff: remove comments a maintainer would not write, defensive checks or fallbacks the surrounding code does not use, needless casts or wrappers, and style that differs from the file.
3. Stage only the files of this change. Commit with a Conventional Commits message: one subject line on what and why, body only if needed. End with the `Co-Authored-By:` line from the session's attribution guidance.
4. If a hook fails, fix the cause or install the hook. Never use `--no-verify`.
5. Push.
6. Report: commit hash, branch, PR link if any. Do not open a PR unless the user asked.

## Changelog

Keep each CHANGELOG entry to about a dozen words: what changed, not how or why. Long entries bloat the changelog and hide major changes among minor ones.
Every PR gets an entry, internal refactors included (e.g. "Simplify `x()` internals; output is unchanged" under Changed); never drop one for having no user-visible change.
Edit only the entries of this change; never edit entries of other PRs.

## Versions

Write versions and tags without a leading `v` (`0.1.0`, not `v0.1.0`): CHANGELOG headings, tags, releases.
Repos whose existing tags use `v` keep their convention.
CHANGELOG version headings carry no release date (`## 0.1.0`, not `## 0.1.0 (2026-12-02)`), unless the repo already sets its own convention.
