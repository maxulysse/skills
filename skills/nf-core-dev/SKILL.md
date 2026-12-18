---
name: nf-core-dev
description: nf-core and Nextflow code conventions. Use when writing or reviewing Nextflow workflows, subworkflows, modules or their nf-test tests, when linting or patching nf-core modules, building module containers, or resolving template sync PRs.
---

# nf-core development

## Params

Only the root `main.nf` reads `params`. Subworkflows get every value through `take:` inputs.
Never gate a process with `ext.when` in config (`ext.when = { !params.bwa }`): decide in the workflow whether it runs, from its inputs.

## Channels

Write channel factories in lowercase: `channel.of(...)`, `channel.value(...)`. In files a change touches, lowercase the existing `Channel.` calls too.

## Includes

Group `include` statements by type, one blank line between groups, alphabetical by included name (case-insensitive) within each:

1. Local functions, then plugin functions (`plugin/...`)
2. Local modules, then nf-core modules
3. Local subworkflows, then nf-core subworkflows
4. Workflows

A local function is a lowercase name imported from a local file (e.g. `intervalsChecked` from `utils_nfcore_*_pipeline`). Aliases of one component sort by alias. Drop the trailing `/main` from include paths (`from '../modules/nf-core/fastqc'`): Nextflow loads the folder's `main.nf`. Apply this to every file a change touches, keeping each file's banners and dropping `//` step comments between includes.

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
After `nf-core modules lint`, check `git diff`: it re-sorts `environment.yml` and drops its comments without saying so. Restore any file outside the change.
`main_nf_version_topic` failing on `multiqc` and `multiqcsav` is expected (MultiQC reads the `versions` topic, so emitting to it would hang): do not report it.

## Module citations

Pipelines build citations from `meta.yml`, matching each `tools:` key to a tool name in the `versions` topic:

- The key equals the topic's tool name, and every tool the module emits has its own entry, secondary tools included (e.g. `samtools` in `cnvkit/batch`).
- Modules sharing a key cite the same paper: citations merge by key, so different ones overwrite each other.
- Add `doi` and `publication` only for a real paper: the journal article, or the preprint if there is none. A Zenodo or software DOI does not count.
- Renaming a key in `meta.yml` is cheap. Renaming the tool in the topic also renames the emit and breaks callers: do it in its own PR.

## Module containers

Build module containers with `nf-core modules containers create <module>`, never the plain `wave` CLI.
It uses the nf-core Wave template (Ubuntu base with `tar`, `procps`, `gzip`), builds amd64 and arm64, and writes the `containers:` block and conda lock files.

## Module tests

Snapshot process and workflow outputs through nft-utils: `snapshot(sanitizeOutput(process.out)).match()`, never `snapshot(process.out)`.
Pick tests that each add coverage: one per input format, one with several files when the input takes a list, one stub. Drop near-duplicates, such as separate single-end and paired-end tests when one multi-file test covers the loop.
Give stub tests dummy inputs (`[]`, or `file('name')` when a name is needed), and keep downloads and `extract()` in the `setup` of the non-stub tests. Exception: a stub that reads its input's contents keeps a small real file.
A deprecated module has one `deprecated` test with dummy inputs, asserting `process.failed` and the deprecation message. No stub, setup, snapshot or test config.

## GitHub Actions

Tags are fine for `nf-core/*` and `seqeralabs/*` actions (e.g. `@v3`). Flag a missing SHA pin only for other organisations.

## Template sync PRs

Resolve a template sync PR by merging dev into its `nf-core-template-merge-X.Y.Z` branch and pushing straight to it.
Never apply the template changes by hand, never close the bot PR, never open an intermediate PR into the merge branch.
Only the nf-core bot commits to `TEMPLATE`, except during a manual `nf-core pipelines sync`.
Prefer a merge commit for template PRs: it keeps `TEMPLATE` an ancestor of the default branch, so the next sync merges against a current base.
If sync fails with "Workflow config variable `manifest.name` not found!" while `nextflow config -flat` shows it, delete the stale `~/.nextflow/nf-core/wf-config-cache-*.json`.
