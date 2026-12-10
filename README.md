# skills

[Claude Code](https://claude.com/claude-code) skills I use every day.

| Skill                                        | What it does                                                                                                                |
| -------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------- |
| [`commit-push`](skills/commit-push/SKILL.md) | Deslop the diff, commit with a Conventional Commits message, push; `pr` also opens a PR. Changelog and version conventions. |
| [`pr-workflow`](skills/pr-workflow/SKILL.md) | Branch, push and pull-request rules: fresh base, forks, PR descriptions, cleanup after merge.                               |
| [`progress`](skills/progress/SKILL.md)       | Status report on one task, one repo, or every open PR.                                                                      |
| [`cleanup`](skills/cleanup/SKILL.md)         | Survey a workspace of git repos, then prune merged branches, worktrees, test output and container caches, with approval.    |

## Install

Link each skill into `~/.claude/skills`:

```bash
git clone https://github.com/maxulysse/skills.git
mkdir -p ~/.claude/skills
for s in skills/skills/*/; do ln -s "$PWD/$s" ~/.claude/skills/; done
```
