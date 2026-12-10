---
name: pr-workflow
description: Branch, push and pull-request rules. Use before creating a branch, pushing to a PR branch, opening or describing a PR, or cleaning up after a PR is merged.
---

# PR workflow

## Creating PRs

Ask before creating a PR, every time, even if the work is finished or the base branch is ready, unless the user just asked for one (e.g. `/commit-push pr`).
Unless told otherwise, new work for an open PR goes on that PR, not on a new one.

## Fresh base

Start every new branch from the freshly fetched upstream base (`git fetch <upstream> <base>`, then branch from `<upstream>/<base>`), never from a stale local copy.
Before adding commits to an existing branch that is behind its base, merge the updated base in first (merge, not rebase, so no force-push).
In shallow clones with no merge base, deepen the history first (`git fetch --shallow-since=<date>`).

## Forks

Push new branches to the upstream repo when the user has push access there, and open PRs from them, not from a fork.
Existing PRs from a fork stay there until merged; before pushing to a PR branch, check its head repo (`gh pr view <n> --json headRepositoryOwner`) and push to that remote.
Never delete a fork or its branches without asking.

## Pushing to PR branches

Before pushing to an existing PR branch, check the PR is still open (`gh pr view <n> --json state`).
If it is merged or closed, do not push there: branch from the updated base and open a new PR.

## PR descriptions

Precise yet concise: one line on what and why, then one bullet per change, with exact names (functions, params, files, versions).
No walkthroughs, no list of things left unchanged, no long check logs; at most one line on what was tested.
Never mention the PR's own number in its description; say "this PR" if needed.
End with only the "Generated with Claude Code" line.
To update a description, edit the live body (`gh pr view <n> --json body`), never a local copy written earlier: keep every line the user added.

## Merged PRs

Once a PR is merged, delete its branch locally and on the remote, after checking its content is in the base.
Enable "Automatically delete head branches" (`gh repo edit --delete-branch-on-merge`) on repos where the user has admin rights.
Also delete everything made only for that PR: `tmp-` folders, worktrees, scratch files, servers or watchers you started.
Branches on forks still follow the Forks rule: ask first.
