---
name: nf-core-dev
description: nf-core and Nextflow code conventions. Use when writing or reviewing Nextflow workflows, subworkflows, modules or their nf-test tests, or when linting or patching nf-core modules.
---

# nf-core development

## Params

Only the root `main.nf` reads `params`. Subworkflows get every value through `take:` inputs.

## Patched modules

Do not run `nf-core modules lint` on a module with a local patch: its failures are expected.
Do not regenerate an existing patch with `nf-core modules patch`: it rebuilds `modules.json` and drops other modules' patch entries. Edit the `.diff` by hand against the upstream file instead.

## Modules

Format a module's `main.nf` with `nextflow lint -format`. Do not hand-align the `container` directive: the formatter starts the image lines with `? '...'` and `: '...'`, indented 8 spaces.
Many existing modules have `?` and `:` at column 0 instead; that is not the formatter's layout.
Leave conda dependencies unquoted in `environment.yml` (`- bioconda::seqtk=1.4`).
Sort `keywords` and each `ontologies` list in `meta.yml` alphabetically.

## Module tests

Snapshot process and workflow outputs through nft-utils: `snapshot(sanitizeOutput(process.out)).match()`, never `snapshot(process.out)`.
Pick tests that each add coverage: one per input format, one with several files when the input takes a list, one stub. Drop near-duplicates, such as separate single-end and paired-end tests when one multi-file test covers the loop.
