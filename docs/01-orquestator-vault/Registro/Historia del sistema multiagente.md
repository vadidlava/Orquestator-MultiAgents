---
title: Historia del sistema multiagente
aliases:
  - Historia del orquestador
date: 2026-12-19
tags:
  - orquestador
  - historial
  - pruebas
---

# Historia del sistema multiagente

Resumen para otro LLM sobre las pruebas en proyectos reales de las versiones manuales del orquestador y los cambios de diseño que surgieron de ellas. La **v46 manual (2026-12-18)** se completó y sirvió de base para Orquestator MultiAgents. Consulta [[Referencias históricas]] para ubicar los artefactos de esa versión y [[Contexto para retomar]] para el estado del repositorio instalable.

## Contexto del diseño

David Lara Valencia, desarrollador profesional, diseña un sistema multiagente propio. El orquestador principal planifica, delega a subagentes especializados, comprueba los resultados a partir de la evidencia y reporta. Toda tarea operativa se asigna a un subagente.

El diseño es común y agnóstico de sistema operativo, lenguaje, framework, modelo, proveedor y harness. Contempla OpenCode, Codex CLI y Claude Code, con un adaptador por harness. Los artefactos del diseño están en inglés y la conversación con David es en español.

- **Roster base**. Orquestador, coder, tester, reviewer, arquitecto y líder técnico. Coder y arquitecto son familias de roles.
- **Roles generables con aprobación de David**. Security, documenter, fixture-author, especialistas de dominio y sub-orquestador, con un máximo de un nivel de sub-orquestación.
- **Verificación de la entrega manual v46**. 29 reglas duras en la definición, 27 por prompt, 13 skills por bundle y 196 casos de validadores en verde.

## Pruebas y reportes de proyectos reales

### 1. Proyecto con sistema de definición de trabajo tipo OpenSpec (noviembre de 2026)

El orquestador falló al detectar el sistema del proyecto. `specs/` era la fuente de verdad y cada cambio tenía su carpeta `changes/<nombre>/`, con propuesta, diseño y tareas. Se perdió trazabilidad y continuidad.

El 16 de noviembre se incorporaron dos reglas duras:

- **NEVER BYPASS THE PROJECT'S WORK-DEFINITION SYSTEM**. Detectar las skills, especificaciones y planes del proyecto y su estado en el primer contacto. Leerlos antes de planificar y seguir el workflow del proyecto. `PLAN.md` §0 enlaza al cambio o tarea activos y refleja sus estados.
- **NEVER IMPOSE A WORKFLOW**. Si falta un workflow, proponerlo o codiseñarlo con el usuario. El trabajo se detiene hasta que el usuario lo aprueba.

Ese día también se asignó el code review al reviewer, se fijó **NEVER DO A CONCRETE TASK YOURSELF**, se definió coder como familia y se reservó la sub-orquestación para roles generados con aprobación. El paralelismo quedó condicionado a áreas disjuntas, un escritor por área, costo justificado y capacidad real de síntesis, sin un tope fijo.

### 2. smalltasker y el postmortem del primer contacto v29 (20–23 de noviembre de 2026)

`POSTMORTEM-PRIMER-CONTACTO.md` registró una corrida que obligó a retrabajar código. Los fallos de raíz fueron dar por cierto `AGENTS.md` sin verificarlo, trabajar con un panorama incompleto del arquitecto y dejar el workflow sin definir con el usuario.

El 21 de noviembre se formularon las lecciones A–K, once reglas candidatas. Entre ellas, un listado vacío no prueba ausencia y las reglas deben ser portables. David fijó que las reglas adoptadas de un postmortem se redacten de forma genérica y portable, sin trasladar los detalles particulares del proyecto donde se probaron.

- **v30 (23 de noviembre)**. Movió procedimientos de la definición a skills y plantillas con validadores. Definió al arquitecto como familia, con un panorama completo y una luz verde explícita antes de codificar. El workflow se define con el usuario.
- **v31–v33**. Incorporaron al arquitecto y al líder técnico como roles obligatorios del roster base, dieron al documenter el mandato de vigilar que las decisiones queden fuera del código y dejaron la bóveda como opción por proyecto.

### 3. Visor FE y la luz verde de alcance declarado (noviembre de 2026)

Entre los ítems de primer contacto, Visor FE aportó la luz verde de alcance declarado. El arquitecto puede darla cuando explicita la cobertura, las zonas ciegas, las condiciones y el alcance de modificación. El alcance de conocimiento y el alcance de modificación se declaran por separado. El arquitecto conserva su veto: «sin traza al requisito, no hay firma».

### 4. Proyecto real cuyo reporte de cierre originó la v39 (2 de diciembre de 2026)

El reporte de cierre de una corrida real registró nueve problemas. El texto original quedó en el workspace del diseño. La v39 incorporó estos cambios:

- Chequeo de la skill frente a los permisos efectivos.
- Regla dura **APPEND TO PLAN.md, NEVER REWRITE**. `PLAN.md` es append-only y conserva la evidencia.
- Leer las piezas antes de delegar y transcribir lo pertinente en el brief con citas de archivo y línea. Si el trabajo requiere descubrimiento, encargarlo como un paso propio.
- Chequeo de conformidad (5) del plan consigo mismo y exigencia de artefactos para ejercer autoridad.
- Registro del disparador de evaluación periódica mediante el contador de delegaciones en `PLAN.md`.
- Ejercicio de cada mecanismo nuevo en la tarea que lo crea.
- Precedencia del validador sobre su paráfrasis y relectura del núcleo inmutable antes de cada lote.

La evaluación periódica vencida siguió abierta como acción en ese proyecto.

### 5. Primer contacto real v44 (12 de diciembre de 2026)

`REPORTE-ORQUESTACION-PRIMER-CONTACTO-2026-12-12.md` se compartió el 13 de diciembre. El primer contacto quedó incompleto. Según David, el fallo principal fue que una decisión del propio orquestador le impidió cumplir sus tareas.

| ID | Hallazgo |
| --- | --- |
| FC-01 | Validación circular. Validar el primer encargo del tester exigía delegar al tester. El primer envío nunca ocurrió y faltaba una ruta de arranque. |
| FC-02 | El orquestador pidió a David ejecutar los validadores. |
| FC-03 | Quedaron sin medir las capacidades efectivas de shell, modelo hijo y permisos. |
| FC-04 | El primer contacto quedó sin workflow aprobado ni archivo raíz de instrucciones. |
| FC-05 | El coder debía verificar Tier 0, aunque su definición le negaba shell y reservaba la suite al tester. |
| FC-06a | El validador de evaluación leía la primera línea histórica del contador en vez de la última. |
| FC-06b | El validador del sistema de trabajo anunciaba un workflow acordado que todavía no existía. |
| FC-07 | La descripción del tester solo anunciaba la verificación posterior al coder y omitía sus demás puntos de uso. |
| FC-08 | Hallazgos del repositorio, entre ellos tests que exigían archivos raíz ausentes y falta de `package-lock.json`. |
| FC-09 | El validador de briefs resolvía mal las citas con segmentos que incluían guiones o carpetas ocultas. |

El reporte también registró turnos vacíos del orquestador con OpenAI `gpt-6.2-sol`, variante `high`, y aclaró que esos turnos no explicaban FC-01, FC-06a, FC-06b ni FC-09.

David estableció el proceso de corrección: listar primero los fallos, luego razonar las correcciones e investigar las mejores prácticas oficiales de definición de agentes. La propuesta se ajusta punto por punto y se implementa solo con su aprobación explícita («implementa»).

## Respuesta del diseño

### v45 (13 de diciembre de 2026)

- Añadió **ROUTE OPERATIONAL WORK BEFORE ACTING — NEVER DO IT, NEVER HAND IT TO THE USER** y un bloque de restricciones al principio de la definición. Antes de una acción operativa, el orquestador debe identificar al subagente responsable y delegar. Si falta cobertura, propone crear o modificar un subagente con autorización de David. Ante un bloqueo, reporta la evidencia y pide al usuario la decisión. El usuario decide y el subagente ejecuta. El recuento quedó en 29 reglas duras en la definición y 27 en cada prompt.
- Clasificó el trabajo por tipo, como desarrollo, documentación o despliegue. Cada tipo tiene un workflow que se acuerda, valida y aprueba por separado. Las versiones anteriores usaban un workflow común para todos los tipos.
- Creó una ruta de arranque con una clase cerrada de delegaciones preautorizadas. Incluye validadores de solo lectura con comando exacto, validación de fondo del workflow y validadores de primer contacto. Usa un encargo fijo en la skill `briefing`, incluida una sonda de capacidades. Las capacidades que el harness no expone se registran como `not measured`.
- Completó la descripción de los puntos de uso del tester, corrigió tres validadores con fixtures de una sola mutación e incorporó un estado intermedio explícito del workflow en `PLAN.md` §0. Separó `adopting-work-system` en `detecting-work-system` y `designing-workflow`. El recuento quedó en 11 skills por bundle.

David reservó la configuración del esfuerzo para la implementación. Dejó la lista blanca `permission.task` de OpenCode como candidata futura. Es específica de un harness y una lista estática podría impedir la delegación a roles nuevos.

### v46 (18 de diciembre de 2026)

David ajustó y aprobó siete puntos:

1. Matriz de consistencia obligatoria en el primer contacto y en cada evaluación periódica. Compara descripción, instrucciones, permisos y puntos de uso e identifica cuáles restricciones impone el harness y cuáles solo constan en las instrucciones. En Codex, el subagente hereda el sandbox y los permisos del padre.
2. Lista cerrada de puntos de uso para roles base y generables. Un punto sin cobertura queda como `improve` diferido y bloquea únicamente las tareas que lo necesitan.
3. Tres chequeos mecánicos en el validador de evaluación. Un fallo mecánico detiene la delegación.
4. Prueba del disparador periódico para alcance bajo, con registro del evento y fixtures de frontera.
5. Bloque `Original request (verbatim)` antes de `TASK` en cada brief.
6. Resolución de Tier 0 según la opción A de FC-05. El tester ejecuta el único comando.
7. Dos comandos de uso exclusivo del usuario mediante las skills compartidas `optimizing-plan` y `saving-context-handoff`, con adaptadores finos por harness. El mecanismo común es la skill. `optimizing-plan` traslada filas cerradas textuales con un manifiesto aprobado a un único `docs/PLAN-ARCHIVE.md` append-only, con hash por bloque. Es la única excepción enumerada a la regla append-only de `PLAN.md`. `saving-context-handoff` mantiene un único `HANDOFF.md` vigente junto a `PLAN.md`.

La verificación reportada registró 857 líneas y 29 reglas duras en la definición, con el total de reglas igual al de v45. El prompt de OpenCode quedó en 907 líneas y el de Codex en 994, ambos con 27 reglas duras. Cada bundle incluyó 13 skills. Pasaron los 196 casos de validadores, la guía quedó sincronizada byte por byte y se conservó el snapshot v45.

## Candidatos y pendientes al cierre del reporte

- **Git worktrees para coders en paralelo**. El diagnóstico del 18 de diciembre lo dejó como modo condicional y candidato a v47 después del smoke test. Identificó cuatro problemas por resolver: soporte desigual entre harnesses, responsabilidad por el ciclo de vida, `PLAN.md` como fuente única e integración por definir. David decidió conservarlo como candidato, sin propuesta todavía.
- **Smoke test vivo de la entrega manual v46**. El reporte del 18 de diciembre lo registró como pendiente, a cargo de David. Abarcaba el primer contacto y los dos comandos de usuario.
- **Skills por ID en Codex depth-1**. Carga pendiente de confirmación en documentación oficial.
- **`managing-roster`**. Sigue sin validador ejecutable.
- **Conformidad semántica**. La revisión humana determina si la evidencia es cierta. Los chequeos mecánicos C1–C12 verifican condiciones formales.
- **Esfuerzo y lista blanca de delegación**. Quedaron fuera de v45 y v46 por decisión de David, según lo registrado arriba.

## Reglas permanentes de trabajo con David

- Mantener un diseño agnóstico. Priorizar mecanismos compartidos entre los harnesses, como las skills, cuando exista una alternativa común.
- Reservar el archivo de cada agente para su prompt. Colocar las notas humanas en el README o en el chat.
- Usar las skills como guías completas de procedimiento. La definición conserva el rol, los límites, los disparadores, el juicio y las restricciones que deben estar siempre presentes.
- Investigar documentación oficial y mejores prácticas antes de proponer reglas. Si falta documentación, decirlo y preguntar.
- Usar la expresión «evaluaciones a los agentes» en lugar de «validaciones a los subagentes».
- Ante un reporte de fallos, listar primero los hallazgos, razonar e investigar las correcciones, ajustar la propuesta punto por punto y modificar solo con aprobación explícita de David.
