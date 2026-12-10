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

Write the `container` directive with `?` at the end of the first line and both image lines indented 8 spaces, ending in `:` and ` }"`:

```nextflow
    container "${ workflow.containerEngine in ['singularity', 'apptainer'] && !task.ext.singularity_pull_docker_container ?
        'https://community-cr-prod.seqera.io/docker/registry/v2/blobs/sha256/.../data' :
        'community.wave.seqera.io/library/<tool>:<version>--<hash>' }"
```

Some tools and existing modules write `?` and `:` at the start of the image lines instead; fix that by hand until the tools do.

## Module tests

Snapshot process and workflow outputs through nft-utils: `snapshot(sanitizeOutput(process.out)).match()`, never `snapshot(process.out)`.
