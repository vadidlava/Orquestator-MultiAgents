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
