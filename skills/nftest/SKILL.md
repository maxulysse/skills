---
name: nftest
description: Run nf-test the CI-like way for pipelines, modules, subworkflows and nf-test plugins. Use whenever running, updating snapshots of, or debugging nf-test tests.
---

# nf-test

Nextflow switches to agent-mode output when `CLAUDECODE`, `AGENT`, `AI_AGENT` or `NXF_AGENT_MODE` is set, so snapshots differ from CI. Always unset them.

## Command

```bash
env -u CLAUDECODE -u AGENT -u AI_AGENT -u NXF_AGENT_MODE NXF_ANSI_LOG=false \
  nf-test test <path | --tag X> --verbose --profile=+docker --stop-on-first-failure
```

- Pipelines, modules, subworkflows: keep `--profile=+docker`.
- nf-test plugins (e.g. nft-utils): drop `--profile=+docker` if their `nextflow.config` has no `docker` profile. With it, every run fails at launch.
- Stop at the first failure (`--stop-on-first-failure`): fix it, rerun, stop again. Running on after a failure wastes time.
- Pipelines: set `NXF_VER` to the minimum version in `manifest.nextflowVersion`, which CI tests; a newer local Nextflow can change snapshots. If results still differ from CI, use that version's own launcher.
- Rerun failures one `<file>@<hash>` per command: a second filter is ignored.
- Snapshot update: add `--update-snapshot`, only for the tests the change touches. Then show the snapshot diff.

## Reading results

- Report pass/fail counts and, for each failure, the test name and the shortest decisive error line.
- A pipeline snapshot that fails locally only on a missing `WARN: ...` line, while CI passes, is a local capture issue (`log.warn` not recorded). Say so; do not "fix" the snapshot by deleting the line.
- `Unable to parse config file: nextflow.config` with no cause, a bare `Command exit status: -`, or a test lasting hours usually means the machine slept or lost network (the config fetches nf-core/configs). Check that before the code.

## Params in tests

Groovy code in `when` or `setup` sees `params` from the Nextflow config as `null` (nf-test 0.9.5). Only the `process { """ ... """ }` string, which Nextflow runs, sees them.
