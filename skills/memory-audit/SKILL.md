---
name: memory-audit
description: Audit Claude Code memories across all project folders - find obsolete, duplicate, contradicting or misplaced ones, then fix, merge, delete or move them with approval. Use when the user says "audit/clean up/reassess memories" or asks whether memories belong in skills or CLAUDE.md.
---

# Memory audit

Survey first, then change only what the user approves.

## 1. Survey (read-only)

Run `python3 -I <this skill's base directory>/audit.py [workspace]` (default `~/workspace`). It covers every project's memory folder and prints sessions per start folder, index and link problems, dead pointers between folders, names used in several folders, the largest and oldest files, files changed in the last 2 hours, missing paths, and the live state of every PR and issue given as a URL or `owner/repo#n`.

Then read every memory, the global `CLAUDE.md` and the user's own skills. The script cannot see:

- bare `#n` references: work out the repo and check them;
- claims about releases, branches, settings or files: check them against the repo;
- contradictions between memories, skills and `CLAUDE.md`: the newest decision of the user wins, ask if unclear.

## 2. Judge

| Verdict | When                                                                                                                                                                    |
| ------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Keep    | True, and not recorded in the repo, a skill or `CLAUDE.md`                                                                                                              |
| Fix     | Partly stale, or finished history around a decision that still matters                                                                                                  |
| Merge   | Several memories on one topic: keep one, and point to it from the other folders' `MEMORY.md`                                                                            |
| Delete  | Finished, or already covered elsewhere                                                                                                                                  |
| Move    | A procedure goes to a skill; a rule true everywhere goes to `CLAUDE.md`, since a session loads only the memories of its git repo, or of its start folder outside a repo |

A merged PR does not make its memory obsolete: keep the decisions and gotchas that outlive it.

## 3. Report

List the verdicts by group, with the reason for each fix and deletion, the follow-ups found on the way (something was waiting on a PR that has merged), and what could not be checked. Then stop and wait for approval.

## 4. Apply

1. Back up: `python3 -I <this skill's base directory>/audit.py --backup ~/.claude/backups/memory-<YYYYMMDD>`. Continue only if it reports that the files were compared.
2. Leave alone memories another session is working on: ask about the recently changed ones.
3. Delete, fix and merge. With each deletion, update the folder's `MEMORY.md` and every `[[link]]` to it.
4. Move rules: show the exact `CLAUDE.md` lines before editing; skills go through their repo's own workflow. Delete the memory only once its new home is live.
5. Run the survey again and fix index problems and dead pointers. A `[[link]]` to no memory may mark one still to write: remove it only if it pointed to a memory deleted here.
