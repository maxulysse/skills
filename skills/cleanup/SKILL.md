---
name: cleanup
description: Clean up ~/workspace and the machine - prune merged branches and their tmp- folders and worktrees, delete idle clones, delete untracked test output (.nf-test, .nextflow, work, results), clear Docker, Singularity/Apptainer and nf-test caches. Use when the user says "clean up", "prune branches", "free disk space" or "reassess the clean up".
---

# Cleanup

Survey first, then delete only what the user approves. Never delete anything the survey did not list.
Always stop after the report and wait for the user to approve the specific items, even when the request already says to delete or not to ask: the user has not seen what the survey found.

## 1. Survey (read-only)

Read any memory notes on branches and clones kept on purpose first.
Run `python3 -I <this skill's base directory>/survey.py [workspace]` (default `~/workspace`) in the background (about 2 minutes: one `gh` call per branch).
It prints:

- **Branches** that are not protected, not the default branch and have no open PR:
  - `MERGED-OK`: every commit is in the merged PR head or in the base branch;
  - `MERGED-EXTRA(n)`: n commits are in neither;
  - `UNKNOWN`: merged PR, but the check could not run (offline, missing base branch);
  - `CLOSED`;
  - `NO-PR`.
- **Idle clones**, with sizes: only the default or protected branches, no uncommitted or untracked files, no stash, no unpushed commit, no other worktree, so GitHub has everything.
- **tmp- folders**: worktree or clone, branch, count of uncommitted changes.
- **Untracked test output**, with sizes: `.nf-test`, `.nextflow`, and `work` or `results` next to a Nextflow run.
- **Containers and caches**: `docker system df`, the nf-test and Singularity/Apptainer caches, and `~/.cache` entries over 1 GB.
- **Running nextflow/nf-test** processes.

Report as: what can go (with sizes), what stays and why, and what needs a decision. Give every PR as a full URL. Ask before deleting.

## 2. Delete

- **`MERGED-OK` branch**: remove its worktree (`git worktree remove`), switch the checkout to the default branch if the branch is checked out, run `git pull --ff-only`, then `git branch -D`. If the remote branch still exists, delete it with `gh api -X DELETE repos/<owner>/<repo>/git/refs/heads/<branch>`, not `git push --delete`, so pre-push hooks do not run.
- **Idle clone**: `rm -rf` it, unless memory keeps it on purpose. Ignored files (build output, logs) go with it: name any that are not test output or build output in the report.
- **tmp- folder**: delete it once its PR has merged and it has no uncommitted changes and no unpushed commits.
- **Test output**: `rm -rf` the listed folders.
- **Caches**: if nothing is running, run `docker image prune -a -f && docker builder prune -f` (containers and volumes stay: they may hold data) and `rm -rf ~/.cache/nf-test/tests ~/.apptainer/cache ~/.cache/singularity/*`. Then report `df -h ~`.

## Never, without asking

- `TEMPLATE`, `dev`, `main`, `master`, fork branches, or branches and clones kept on purpose in memory, even when the request names them.
- A repo with both `main` and `master`: flag it; `main` is the one to keep.
- `MERGED-EXTRA`, `UNKNOWN`, `CLOSED` and `NO-PR` branches, and folders with uncommitted changes.
- Package caches, `node_modules`, `target/`, `.venv`, `miniconda3`: they cost rebuild time. List them only when the user asks for more space.

## After

Record the date of the prune, and anything kept on purpose, in memory.
