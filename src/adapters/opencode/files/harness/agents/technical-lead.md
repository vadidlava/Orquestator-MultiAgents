---
description: {{role_description}}
mode: subagent
steps: 20
permissions:
  - action: edit
    resource: "*"
    effect: deny
  - action: shell
    resource: "*"
    effect: deny
---
{{role_body}}