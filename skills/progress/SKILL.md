---
name: progress
description: Status report on current work. Use when the user asks "how are we doing?", "where are we on X", "how are we with X".
---

# Status

Pick the scope from the question and the working directory.

## One task or one repo

1. If the question is about work in this session, answer from the session: done, pending, blocked. No commands.
2. Otherwise, in the repo: `git status -sb`, `git log --oneline -5`, and `gh pr view --json number,state,statusCheckRollup,reviewDecision` for the current branch.

## Everything (working directory holds many repos)

1. Read the memories that list the repos the user maintains, and any `project` memory with pending items.
2. `gh search prs --author @me --state open --json repository,number,title,updatedAt --limit 50`
3. Only for PRs in those repos: `gh pr checks <n> -R <repo>`, keep only the pass/fail/pending summary. List the other PRs by title alone.

## Report

One table: repo, PR or branch, state (CI, review), next action. Then one line per memory item that is still pending.
Skip repos with nothing open. No logs.
