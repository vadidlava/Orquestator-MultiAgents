---
title: Decisions
tags:
  - orchestrator
  - decisions
---

# Decisions

Record each decision, its rationale, and the file or commit that supports it. Link to the replacement when a decision changes.

## Shared source across harnesses

Shared definitions live in `src/core/` and integrations in `src/adapters/`. The generator renders the same source for `orquestator init` and the ZIPs. See [[Architecture]].

## One installation command per operating system

Each launcher installs into the current project. The interactive menu chooses the harness, and explicit options support automation and previews. Both launchers delegate to `orquestator init`, which shares the ZIP installer.

GitHub serves the public scripts from `main`. Commit `d64d0cd` added interactive selection for the first release. See [[Installation and Validation#One-command installation]].

## Git history and branch roles

Git records changes to the definitions. `main` carries the runtime and installer. `develop` carries the tests, vault, contributor guidance, and historical references. Root-level personal harness settings are ignored. Commits `6ddf783` and `ed10061` established the split.

## Documentation in Obsidian

The vault lives in `docs/01-orquestator-vault/`. Notes link to source or evidence. [[Home]] is the index and [[Inbox]] tracks follow-ups.
