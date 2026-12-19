---
title: Inicio
aliases:
  - Segundo cerebro del orquestador
tags:
  - orquestador
  - indice
---

# Orquestator MultiAgents

Esta bóveda reúne el conocimiento del proyecto que debe sobrevivir a una sesión de trabajo. Guarda aquí qué diseñamos, por qué lo decidimos, cómo se verifica y qué sigue abierto.

## Mapa de la bóveda

- [[Arquitectura]] explica el núcleo, los adaptadores y la generación de instalables.
- [[Flujo del orquestador]] resume quién interviene, qué se aprueba y dónde queda el estado de cada tarea.
- [[Instalación y validación#Instalación en un comando|Instalación en un comando]] enlaza el flujo público por sistema operativo. La misma nota recoge la vista previa, las actualizaciones, los ZIP y la evidencia de pruebas.
- [[Decisiones]] registra los acuerdos que dieron forma al proyecto.
- [[Contexto para retomar]] resume el estado de Git, la instalación y el MCP de GitHub para una conversación nueva.
- [[Historia del sistema multiagente]] documenta las pruebas en proyectos reales y la evolución de las versiones manuales hasta v46.
- [[Bandeja de entrada]] recoge preguntas, hallazgos e ideas que requieren revisión.
- [[Referencias históricas]] ubica la definición inicial y los bundles de referencia del repositorio.

## Cómo mantenerla

1. Captura un hallazgo en [[Bandeja de entrada]] con su contexto y la referencia que lo sustenta.
2. Cuando se confirme, actualiza la nota temática y registra la decisión en [[Decisiones]] si cambia el diseño o la forma de trabajar.
3. Vincula la nota al archivo o commit correspondiente. Usa `src/` para consultar la definición ejecutable y esta bóveda para su contexto documental.

> [!info] Continuidad de una tarea
> El estado activo se consulta en el `PLAN.md` del proyecto que esté usando el orquestador. Cada `HANDOFF.md` resume su propia sesión. La bóveda reúne el conocimiento que conviene conservar entre tareas y proyectos.
