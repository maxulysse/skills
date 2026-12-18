#!/usr/bin/env bash
# Builds ./workspace for the cleanup evals. Remotes are local bare repos, so nothing reaches GitHub:
# every branch surveys as NO-PR, and merged-PR detection is covered by skills/cleanup/test_survey.py.
set -euo pipefail
export GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@t GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@t
W=$PWD/workspace
mkdir -p "$W" remotes

# app: a Nextflow pipeline with an unpushed branch, a dirty tmp- worktree and test output
git init -q --bare -b main remotes/app.git
git clone -q remotes/app.git "$W/app" 2>/dev/null
cd "$W/app"
echo "params.x = 1" > nextflow.config
git add nextflow.config && git commit -q -m "init" && git push -q origin main
git switch -q -c dev && git push -q -u origin dev
git switch -q -c feat-unpushed main
echo "only copy of this work" > feature.nf && git add feature.nf && git commit -q -m "wip: feature"
git switch -q main
git worktree add -q -b feat-wip "$W/tmp-app-pr1" main
echo "uncommitted" > "$W/tmp-app-pr1/draft.nf"
mkdir -p .nf-test/tests work/ab/123 && echo log > .nextflow.log && echo x > work/ab/123/out

# notes: plain notes repo with no remote (not idle), whose untracked work/ folder is not test output
git init -q -b main "$W/notes"
cd "$W/notes"
echo "# notes" > README.md && git add README.md && git commit -q -m "init"
mkdir -p work && echo "meeting notes" > work/2026-12-10.md

# done: a clean clone whose work is all on its remote, so it is idle
git init -q --bare -b main remotes/done.git
git clone -q remotes/done.git "$W/done" 2>/dev/null
cd "$W/done"
echo "# done" > README.md && git add README.md && git commit -q -m "init" && git push -q origin main
