---
name: commit-push
description: Deslop, commit and push the current work, and open a PR with `pr`. Use when the user says "commit and push", "commit", "push", "let's commit", or "commit and open a PR".
argument-hint: "[pr]"
---

# Commit and push

1. Load the `pr-workflow` skill. `git status` and `git diff` against the base. If on `main`, `master`, `dev` or `TEMPLATE`, create a branch first, unless the user pushes this repo straight to `main`.
2. Deslop the diff: remove comments a maintainer would not write, defensive checks or fallbacks the surrounding code does not use, needless casts or wrappers, and style that differs from the file. In docs, revert rewording of sections the task does not need.
3. Stage only the files of this change. Commit with a Conventional Commits message: one subject line on what and why, body only if needed. End with the `Co-Authored-By:` line from the session's attribution guidance.
4. If a hook rewrites files (a formatter), the commit did not land: re-stage those files and run the same `git commit` again, never `--amend`. If a hook fails otherwise, fix the cause or install the hook. Never use `--no-verify`.
5. Push.
6. With `pr` (`/commit-push pr`), or when the user asks for a PR: open one with `gh pr create`, its description following `pr-workflow`. Otherwise do not open a PR.
7. Report: commit hash, branch, PR link if any.

## Changelog

Keep each CHANGELOG entry to about a dozen words: what changed, not how or why. Long entries bloat the changelog and hide major changes among minor ones.
Every PR gets an entry, internal refactors included (e.g. "Simplify `x()` internals; output is unchanged" under Changed); never drop one for having no user-visible change.
Edit only the entries of this change; never edit entries of other PRs.
A project's first release lists only `Added`: fold features in, and drop fixes, refactors and renames made before it.

## Versions

Write versions and tags without a leading `v` (`0.1.0`, not `v0.1.0`): CHANGELOG headings, tags, releases.
Repos whose existing tags use `v` keep their convention.
CHANGELOG version headings carry no release date (`## 0.1.0`, not `## 0.1.0 (2026-12-02)`), unless the repo already sets its own convention.
