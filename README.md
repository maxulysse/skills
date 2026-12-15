# skills

[Claude Code](https://claude.com/claude-code) skills I use every day.

| Skill                                          | What it does                                                                                                                                                         |
| ---------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [`commit-push`](skills/commit-push/SKILL.md)   | Deslop the diff, commit with a Conventional Commits message, push; `pr` also opens a PR. Changelog and version conventions.                                          |
| [`pr-workflow`](skills/pr-workflow/SKILL.md)   | Branch, push and pull-request rules: fresh base, forks, PR descriptions, cleanup after merge.                                                                        |
| [`progress`](skills/progress/SKILL.md)         | Status report on one task, one repo, or every open PR.                                                                                                               |
| [`cleanup`](skills/cleanup/SKILL.md)           | Survey a workspace of git repos, then prune merged branches, worktrees, test output and container caches, with approval.                                             |
| [`memory-audit`](skills/memory-audit/SKILL.md) | Audit Claude Code memories in every project: find stale, duplicate or misplaced ones, then fix, merge or move them, with approval.                                   |
| [`nf-core-dev`](skills/nf-core-dev/SKILL.md)   | nf-core and Nextflow conventions: `params` only in the root `main.nf`, no `ext.when` gates, patched modules, module layout, containers and tests, template sync PRs. |
| [`nftest`](skills/nftest/SKILL.md)             | Run nf-test the way CI does: agent-mode variables unset, Docker profile, stop at the first failure, targeted snapshot updates.                                       |

## Install

Link each skill into `~/.claude/skills`:

```bash
git clone https://github.com/maxulysse/skills.git
mkdir -p ~/.claude/skills
for s in skills/skills/*/; do ln -s "$PWD/$s" ~/.claude/skills/; done
```

## Evals

`evals/` holds scenario tests for `cleanup`, run with [`claude plugin eval`](https://code.claude.com/docs/en/plugin-evals). Each case builds a throwaway workspace (`evals/fixtures/workspace.sh`) and checks that nothing is deleted before the user approves the list, that unpushed work, dirty worktrees, protected branches and notes folders are kept, and that the skill stays out of unrelated questions.

```bash
claude plugin eval . --scaffold --allow-tools Bash --ablation none --runs 3
```

Each run costs API calls (about $0.15 to $0.20 per case and run).
