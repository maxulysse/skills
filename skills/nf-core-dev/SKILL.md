---
name: nf-core-dev
description: nf-core and Nextflow code conventions. Use when writing or reviewing Nextflow workflows, subworkflows or modules, or when linting or patching nf-core modules.
---

# nf-core development

## Params

Only the root `main.nf` reads `params`. Subworkflows get every value through `take:` inputs.

## Patched modules

Do not run `nf-core modules lint` on a module with a local patch: its failures are expected.
Do not regenerate an existing patch with `nf-core modules patch`: it rebuilds `modules.json` and drops other modules' patch entries. Edit the `.diff` by hand against the upstream file instead.
