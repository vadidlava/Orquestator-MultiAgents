# runtime-auditor approval, revision 4

- Harness: opencode
<!--
- User approval: 2026-12-22 — fixture approval for revision 4
-->

## Project need and workflow stages

Audit runtime settings before verification.

## Name

runtime-auditor

## Description

Audits runtime configuration and reports observations.

## Instructions

Read the configuration files named in the brief. Report observations with file references.

## Least-privilege permissions

Harness-enforced: edit and shell denied.

## Step limit

12, harness-enforced.

## Approved harness definition

````
---
description: "Audits runtime configuration and reports observations."
mode: subagent
steps: 12
permissions:
  - action: edit
    resource: "*"
    effect: deny
  - action: shell
    resource: "*"
    effect: deny
---

Read the configuration files named in the brief. Report observations with file references.
````
