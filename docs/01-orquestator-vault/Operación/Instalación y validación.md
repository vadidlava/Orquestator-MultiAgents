---
title: Instalación y validación
tags:
  - orquestador
  - instalacion
  - pruebas
---

# Instalación y validación

## Instalación en un comando

Abre una terminal en la raíz del proyecto destino. Necesitas Git en el `PATH`, acceso a GitHub y el harness que vas a usar. Ejecuta el comando de tu sistema y elige **1** para Codex o **2** para OpenCode.

### Linux y macOS

```sh
curl -fsSL https://raw.githubusercontent.com/vadidlava/Orquestator-MultiAgents/main/install.sh | sh
```

### Windows

```powershell
irm https://raw.githubusercontent.com/vadidlava/Orquestator-MultiAgents/main/install.ps1 | iex
```

> [!info] Disponibilidad desde GitHub
> Estos comandos descargan los scripts publicados en `main`. Consulta [[#Validación desde las URLs públicas]] para ver los resultados de la primera publicación.

Después de instalar, abre una sesión nueva de Codex en el proyecto y acepta la confianza si se solicita. En OpenCode, abre el proyecto y selecciona `orchestrator` como agente principal.

## Vista previa y automatización

Indica el harness explícitamente para omitir la selección interactiva. Estas variantes muestran el plan de escritura desde la raíz del proyecto destino.

```sh
curl -fsSL https://raw.githubusercontent.com/vadidlava/Orquestator-MultiAgents/main/install.sh | sh -s -- --harness codex --dry-run
```

```powershell
& ([scriptblock]::Create((irm 'https://raw.githubusercontent.com/vadidlava/Orquestator-MultiAgents/main/install.ps1'))) -Harness codex -DryRun
```

Cambia `codex` por `opencode` para seleccionar OpenCode. Usa `--target /ruta/al/proyecto` o `-Target 'C:\ruta\al\proyecto'` para indicar un proyecto distinto. Quita `--dry-run` o `-DryRun` para aplicar los cambios.

## Actualización y conflictos

Repite el comando y elige el mismo harness. Los scripts consultan `main` y delegan en `orquestator init`. Reutilizan `uv` si está disponible o preparan una copia temporal.

El registro en `.orquestator/` permite actualizar archivos administrados que siguen intactos. El instalador avisa cuando hay conflictos con ediciones locales o cuando una definición retira un archivo previamente instalado. En Codex integra un bloque delimitado en `AGENTS.override.md` si tiene contenido, o en `AGENTS.md`. Revisa los conflictos de una instalación manual antes de migrarla.

## Pruebas desde el código fuente

Mientras se trabaja con cambios locales, ejecuta este comando desde la raíz del código fuente y apunta a un proyecto de prueba existente.

```sh
python3 -B -m src.cli init --harness codex --target /ruta/al/proyecto
```

Cambia `codex` por `opencode` según el destino. Añade `--dry-run` para revisar el plan de escritura. Ejecuta de nuevo después de aplicar para comprobar que la reinstalación reporta cero cambios.

Desde `develop`, ejecuta la suite y genera ambos ZIP.

```sh
python3 -B -m unittest discover -s src/tests
python3 src/build.py
```

La suite comprueba que la CLI y los ZIP instalan los mismos archivos, que la reinstalación preserva ediciones locales y que el instalador de shell pasa las opciones a la CLI y limpia la copia temporal de `uv`. También comprueba que en shell sin terminal se pida el argumento `--harness`.

## Paquetes ZIP para pruebas y distribución manual

`python3 src/build.py` genera `dist/orquestator-codex.zip` y `dist/orquestator-opencode.zip`. Usa `--harness codex` o `--harness opencode` para generar solo uno y `--out` para elegir otro directorio de salida.

Desde el ZIP extraído, ejecuta el primer comando para revisar los cambios y el segundo para aplicarlos.

```sh
python3 install.py --target /ruta/al/proyecto
python3 install.py --target /ruta/al/proyecto --apply
```

Usa un proyecto temporal por harness. Cuando dos adaptadores escriben plantillas compartidas con contenido distinto en el mismo destino, el instalador informa el conflicto. El estado de cada proyecto se guarda en `PLAN.md` y `HANDOFF.md`.

## Evidencia registrada

- Pasaron las 14 pruebas automatizadas del cambio `d64d0cd`. En macOS se probó la selección interactiva por tubería en ambos scripts con el paquete de `main` local. El script de shell instaló Codex y PowerShell instaló OpenCode. La vista previa en PowerShell se comprobó en un directorio temporal separado.
- En pruebas del paquete anterior, Codex incluyó las instrucciones instaladas en su entrada de arranque y OpenCode descubrió los agentes generados.
- Los pendientes de publicación, Windows nativo y delegación con un modelo se registran en [[Bandeja de entrada#Pendientes conocidos]].

### Verificación del 19 de diciembre de 2026

- En `develop` pasaron las 14 pruebas. El validador de sistema de trabajo aceptó `plan-section0-pass.md` y rechazó `plan-section0-no-link-fail.md` con el mensaje esperado por falta de enlace al cambio activo.
- En dos proyectos temporales, cada ZIP anunció 161 cambios en vista previa, aplicó los 161 y reportó cero cambios al reinstalar. El código de ejecución y empaquetado coincide con `main` local en `d64d0cd`.
- En macOS, `install.sh` para Codex e `install.ps1` para OpenCode completaron la vista previa, la instalación y la reinstalación con cero cambios. Se usó `uv` con un espejo local de `main` en `d64d0cd`, en destinos temporales con espacios en el nombre.
- Las URLs públicas de `install.sh` e `install.ps1` respondieron HTTP 404. GitHub mostraba una única rama protegida `main`, en `93186e7`, sin los instaladores. El flujo público queda pendiente de publicar la rama.
- La validación de PowerShell en Windows nativo sigue pendiente. El inventario de UTM del equipo de prueba no ofrecía una máquina de Windows.

#### Delegación de arranque en Codex

Codex CLI 0.179.0 leyó `AGENTS.md`, el prompt de orquestación y la definición instalada en `.codex/agents/tester.toml`. El intento de delegar por nombre devolvió `unknown agent_type 'tester'`. El mismo rechazo se observó en una sesión con registro, con la configuración habitual de Codex y con el valor de confianza del proyecto temporal pasado como opción de esa ejecución.

En otra corrida, el orquestador transfirió las instrucciones del `tester` a un subagente y esperó su respuesta. El subagente ejecutó este único comando de solo lectura:

```sh
python3 -B .agents/skills/detecting-work-system/scripts/check-work-system.py .agents/skills/detecting-work-system/scripts/fixtures/plan-section0-pass.md
```

El subagente devolvió código `0` y la salida que confirma el enlace de OpenSpec y el workflow `develop` acordado. Se observó el envío, la ejecución y la devolución de evidencia. Quedaron por verificar la selección nativa del rol instalado y el cierre del primer contacto. [Documentación de subagentes de Codex](https://learn.chatgpt.com/docs/agent-configuration/subagents)

#### Delegación de arranque en OpenCode

En otro proyecto temporal se abrió el agente `orchestrator`. El registro de la sesión muestra que llamó a `subagent` con el `tester` instalado por nombre y le envió un encargo fijo de solo lectura. El `tester` ejecutó el mismo comando documentado arriba con código `0`. El orquestador recibió el resultado y devolvió la salida literal:

```text
OK: section 0 links the work system (framework: OpenSpec); workflow states: develop=agreed version 1 approved on 2026-12-09, document=none; task work type: develop; governing workflow: develop (agreed version 1 approved on 2026-12-09)
```

La prueba cubrió el despacho de arranque, la ejecución del validador y la devolución de evidencia. El cierre del primer contacto abarca etapas adicionales y sigue pendiente.

### Validación desde las URLs públicas

Después de la fusión del PR #1, ambas URLs respondieron HTTP 200. Los scripts descargados de `main` coincidieron byte por byte con los de la rama de distribución en `d64d0cd`, y `uv` compiló el paquete desde el commit de fusión `241ee81`.

En macOS se ejecutó `install.sh` para Codex e `install.ps1` para OpenCode con PowerShell 7.6.11, usando destinos temporales separados y el harness explícito. En ambos casos la vista previa anunció 161 cambios y dejó el destino vacío. La primera aplicación realizó 161 cambios y la reinstalación reportó cero cambios.

- **Codex**. Se comprobó `AGENTS.md`, `.codex/orchestrator.md`, `.codex/agents/tester.toml`, `.agents/skills/briefing/SKILL.md` y `.orquestator/codex.json`.
- **OpenCode**. Se comprobó `.opencode/agents/orchestrator.md`, `.opencode/agents/tester.md`, `.agents/skills/briefing/SKILL.md` y `.orquestator/opencode.json`.

La comprobación en Windows nativo continúa pendiente. [PR #1](https://github.com/vadidlava/Orquestator-MultiAgents/pull/1)

Parte de [[Arquitectura]] para ubicar cada archivo fuente y usa [[Bandeja de entrada]] para capturar nuevas verificaciones por hacer.
