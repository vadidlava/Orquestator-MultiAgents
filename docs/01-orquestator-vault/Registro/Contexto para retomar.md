---
title: Contexto para retomar
date: 2026-12-19
tags:
  - orquestador
  - continuidad
---

# Contexto para retomar

## Objetivo del proyecto

Orquestator MultiAgents empaqueta un sistema multiagente para harnesses de desarrollo. `src/` es la fuente mantenida, incluidas las definiciones del orquestador, sus roles, skills y validadores. `src/core/` reúne las piezas compartidas y `src/adapters/` integra Codex y OpenCode. Claude Code queda pendiente. Git conserva el historial de las definiciones. El material original está en `docs/00-Preview/`. Véase [[Arquitectura]] y [[Referencias históricas]].

La v46 manual se completó y sirvió de base para este proyecto instalable. [[Historia del sistema multiagente]] recoge las pruebas en proyectos reales de las versiones manuales y los cambios de diseño que llevaron a esa entrega.

## Estado del repositorio

- **Remoto**. La rama `main` está protegida. Los commits de distribución se subieron a `release/initial-orchestrator` y están en revisión en el [PR #1 a main](https://github.com/vadidlava/Orquestator-MultiAgents/pull/1).
- **`main` local**. Está en `d64d0cd`, cinco commits por delante de la referencia local `origin/main`. Contiene la CLI, los instaladores y el README público. Las configuraciones activas de Codex y OpenCode quedan fuera de la distribución.
- **`develop`**. Reúne la guía de contribución, las pruebas, la bóveda y el material histórico. Usa `git status --short --branch` para ver el estado de una copia de trabajo al retomar.

## Instalación y validación

El README muestra `curl … | sh` para macOS y Linux e `irm … | iex` para Windows. Ambos scripts preguntan qué harness instalar. Las opciones explícitas permiten automatizar y previsualizar. Los scripts delegan en `orquestator init`, reutilizan `uv` o preparan una copia temporal y comparten el motor de instalación con los ZIP. Véase [[Instalación y validación]] y [[Decisiones]].

Pasaron 14 pruebas. En macOS se verificaron los dos ZIP y se repitió la instalación con los lanzadores de `main` local. OpenCode completó una delegación de arranque al `tester` instalado. En Codex se recibió evidencia de un subagente, con la selección por nombre aún pendiente. Ambas URLs públicas respondieron HTTP 404 y sigue abierta la prueba de PowerShell en Windows nativo. Consulta [[Instalación y validación#Verificación del 19 de diciembre de 2026]] y [[Bandeja de entrada#Pendientes conocidos]].

## GitHub en Codex

El MCP oficial `github` se usó para consultar las ramas y abrir el [PR #1](https://github.com/vadidlava/Orquestator-MultiAgents/pull/1). Git publicó la rama de distribución con las credenciales del llavero.

## Al retomar

Consulta el estado actual de Git y del remoto al retomar. Usa [[Inicio]] para navegar la bóveda en Obsidian. Para preparar un PR, revisa el diff entre la rama de trabajo y la rama base.
