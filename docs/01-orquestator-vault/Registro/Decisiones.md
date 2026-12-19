---
title: Decisiones
tags:
  - orquestador
  - decisiones
---

# Decisiones

Registra aquí qué se decidió, cuál fue la razón y en qué archivo o commit se puede comprobar. Si un acuerdo cambia, enlaza la nota que lo sustituye para conservar el contexto.

## Una fuente para varios harnesses

Las definiciones compartidas viven en `src/core/` y cada integración en `src/adapters/`. El generador produce desde esa misma fuente los archivos que instala `orquestator init` y los ZIP. Esto permite corregir una skill una sola vez y regenerar los paquetes. Véase [[Arquitectura]].

## Un comando por sistema operativo

Adoptamos una sola línea por sistema operativo para instalar en el proyecto activo. Los scripts preguntan si se usará Codex u OpenCode cuando se ejecutan sin argumentos. La selección explícita permite automatizar y previsualizar la instalación. Los dos puntos de entrada delegan en `orquestator init`, que comparte con los ZIP el código que planifica y aplica los cambios.

Los scripts se sirven desde `main` en GitHub. La selección interactiva quedó implementada en `f774a0b`. Véase [[Instalación y validación#Instalación en un comando]].

## Git para el historial y dos ramas para el trabajo

Git lleva el historial de la definición. `main` contiene el código para generar e instalar el orquestador. `develop` reúne las pruebas, la bóveda, la guía de contribución y el material histórico. Las configuraciones personales de los harnesses se excluyen en la raíz del repositorio. La separación inicial quedó en los commits `56e8cdb` y `c8e97ae`.

## Obsidian para la memoria documental

La documentación viva se centraliza en `docs/01-orquestator-vault/`. Las notas enlazan el código o la evidencia que explica cada decisión. [[Inicio]] es el índice y [[Bandeja de entrada]] es el punto de captura.
