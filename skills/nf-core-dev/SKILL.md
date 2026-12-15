---
name: nf-core-dev
description: nf-core and Nextflow code conventions. Use when writing or reviewing Nextflow workflows, subworkflows, modules or their nf-test tests, when linting or patching nf-core modules, building module containers, or resolving template sync PRs.
---

# nf-core development

## Params

Only the root `main.nf` reads `params`. Subworkflows get every value through `take:` inputs.
Never gate a process with `ext.when` in config (`ext.when = { !params.bwa }`): decide in the workflow whether it runs, from its inputs.

## Runtime warnings

Warn once per run, naming the affected IDs: `filter` → `map { meta -> meta.id }` → `collect()` → `subscribe { ids -> log.warn("... ${ids.join(', ')}") }`.
Never call `log.warn` inside `map`, or repeat `.ifEmpty { log.warn(...) }` per channel.

## Patched modules

Do not run `nf-core modules lint` on a module with a local patch: its failures are expected.
Do not regenerate an existing patch with `nf-core modules patch`: it rebuilds `modules.json` and drops other modules' patch entries. Edit the `.diff` by hand against the upstream file instead.

## Modules

Format a module's `main.nf` with `nextflow lint -format`. Do not hand-align the `container` directive: the formatter starts the image lines with `? '...'` and `: '...'`, indented 8 spaces.
Many existing modules have `?` and `:` at column 0 instead; that is not the formatter's layout.
Leave conda dependencies unquoted in `environment.yml` (`- bioconda::seqtk=1.4`).
Sort `keywords` and each `ontologies` list in `meta.yml` alphabetically.

## Module containers

Build module containers with `nf-core modules containers create <module>`, never the plain `wave` CLI.
It uses the nf-core Wave template (Ubuntu base with `tar`, `procps`, `gzip`), builds amd64 and arm64, and writes the `containers:` block and conda lock files.

## Module tests

Snapshot process and workflow outputs through nft-utils: `snapshot(sanitizeOutput(process.out)).match()`, never `snapshot(process.out)`.
Pick tests that each add coverage: one per input format, one with several files when the input takes a list, one stub. Drop near-duplicates, such as separate single-end and paired-end tests when one multi-file test covers the loop.

## Template sync PRs

Resolve a template sync PR by merging dev into its `nf-core-template-merge-X.Y.Z` branch and pushing straight to it.
Never apply the template changes by hand, never close the bot PR, never open an intermediate PR into the merge branch.
Only the nf-core bot commits to `TEMPLATE`, except during a manual `nf-core pipelines sync`.
Prefer a merge commit for template PRs: it keeps `TEMPLATE` an ancestor of the default branch, so the next sync merges against a current base.
If sync fails with "Workflow config variable `manifest.name` not found!" while `nextflow config -flat` shows it, delete the stale `~/.nextflow/nf-core/wf-config-cache-*.json`.
