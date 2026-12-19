---
title: Arquitectura
tags:
  - orquestador
  - arquitectura
---

# Arquitectura

Orquestator MultiAgents define el comportamiento de un orquestador y sus roles especializados. El harness anfitrión carga los agentes y ejecuta las delegaciones con sus propias herramientas y permisos.

## Del código fuente al proyecto destino

![[Recursos/arquitectura-instalacion.svg]]

La instalación en línea empieza con `install.sh` o `install.ps1`. El script obtiene la CLI desde `main` y esta instala el conjunto de archivos que resulta de combinar el núcleo compartido con el adaptador elegido. Los ZIP se generan desde las mismas definiciones y se pueden aplicar desde el directorio extraído. Véase [[Instalación y validación]].

| Ruta | Responsabilidad |
| --- | --- |
| `install.sh` e `install.ps1` | Punto de entrada público. Selección del harness y arranque de la CLI. |
| `src/core/roles/` | Instrucciones y descripciones compartidas de los roles de trabajo. |
| `src/core/skills/` | Skills propias del orquestador, con validadores, fixtures y material auxiliar. |
| `src/core/templates/` | Plantillas para el plan, el proyecto, el workflow y la evaluación. |
| `src/adapters/` | Arranque, fragmentos de rol y archivos específicos de cada harness. |
| `src/build.py` | Renderiza los archivos del proyecto destino y genera los ZIP. |
| `src/cli.py` y `src/install.py` | Exponen el comando de instalación y aplican los archivos mediante el mismo motor que los ZIP. |

## Integraciones

- **Codex** arranca desde las instrucciones que el instalador agrega al archivo de instrucciones activo. Los roles de trabajo se registran en `.codex/agents/` del proyecto destino.
- **OpenCode** registra `orchestrator` como agente primario y añade sus agentes y comandos bajo `.opencode/` en el proyecto destino.
- **Claude Code** está pendiente de un adaptador completo y de la validación de arranque y delegación.

El registro de instalación en `.orquestator/` permite distinguir archivos instalados de ediciones locales durante una actualización. Los cambios de comportamiento y sus motivos se registran en [[Decisiones]]. Para el recorrido de una tarea, consulta [[Flujo del orquestador]].
