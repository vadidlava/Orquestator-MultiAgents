---
title: Flujo del orquestador
tags:
  - orquestador
  - flujo
---

# Flujo del orquestador

## Primer contacto

El orquestador identifica el stack y el sistema con el que el proyecto define su trabajo, evalúa el equipo y registra el estado del workflow. Adopta el workflow existente si está acordado o prepara una propuesta para el usuario. `PLAN.md` §0 guarda las evidencias de ese primer contacto.

## De la solicitud a la verificación

1. Clasifica la tarea según su tamaño, riesgo y grado de conocimiento del área. Los cambios pequeños tienen un flujo acotado. El trabajo que toca varios subsistemas, cruza sesiones o implica riesgo requiere un `PLAN.md` y aprobación antes de implementar.
2. El arquitecto verifica el contexto y emite su aprobación explícita para el alcance antes de delegar código. El alcance de esa revisión se ajusta al tamaño de la tarea.
3. El orquestador asigna el trabajo mediante encargos acotados. El líder técnico ayuda a elegir un rol, el desarrollador implementa, el tester corre las verificaciones y el revisor examina los cambios cuando corresponde al nivel de la tarea.
4. El orquestador contrasta la evidencia con los criterios de aceptación y registra el estado de la tarea y el próximo paso en `PLAN.md` §10.

## Continuidad y archivo

- `PLAN.md` reúne alcance, evidencias, evaluación y estado de la tarea dentro del proyecto destino.
- `HANDOFF.md` guarda un resumen para otra sesión tras una invocación explícita del usuario. Para reanudar, el estado de `PLAN.md` §10 prevalece ante discrepancias.
- La optimización del plan también requiere invocación explícita. Archiva filas cerradas en `docs/PLAN-ARCHIVE.md` mediante el procedimiento de la skill `optimizing-plan`.

Las instrucciones exactas de los agentes y las puertas de aprobación se mantienen en el código fuente. Consulta [[Arquitectura]] para ubicarlas.
