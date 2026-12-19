# Orquestator MultiAgents

Sistema multiagente para harnesses de desarrollo. El orquestador coordina el
trabajo de agentes especializados y cada harness ejecuta sus propios agentes.
El generador empaqueta las definiciones para Codex y OpenCode.

## Instalar en un comando

Desde la raíz del proyecto destino, con [uv](https://docs.astral.sh/uv/getting-started/installation/) disponible:

```sh
uvx --from git+https://github.com/vadidlava/Orquestator-MultiAgents.git orquestator init --harness codex
```

Usa `--harness opencode` para OpenCode. Añade `--dry-run` al final para ver los
cambios previstos o `--target /ruta/al/proyecto` para indicar otro directorio.
Para actualizar desde Git, repite el comando con `uvx --refresh --from …`.
El instalador actualiza copias intactas y reporta conflictos con ediciones locales.

Para probar cambios locales antes de que lleguen a GitHub, ejecuta desde este repositorio:

```sh
python3 -B -m src.cli init --harness codex --target /ruta/al/proyecto
```

## Código fuente

- [`src/core/`](src/core/) contiene las skills, validadores, fixtures, plantillas y
  las instrucciones comunes de cada rol.
- [`src/adapters/`](src/adapters/) contiene los prompts de arranque, los fragmentos
  de rol y los archivos fuente que el instalador copia a las rutas de cada harness.

Edita el contenido compartido en `src/core/` y las diferencias del harness en
su adaptador. Git lleva el historial de las definiciones. El generador empaqueta
el estado actual de `src/`. Para reconstruir un paquete anterior, ejecuta el
generador desde el commit correspondiente.

`main` contiene el código de instalación y empaquetado. La rama `develop` reúne
la guía de contribución, las pruebas y el material histórico de `00-Preview`.

## Generar los paquetes

Desde la raíz del repositorio, con Python 3 y su biblioteca estándar:

```sh
python3 src/build.py
python3 src/build.py --harness codex --out /ruta/de/salida
```

El primer comando genera `dist/orquestator-codex.zip` y
`dist/orquestator-opencode.zip`. Cada ZIP incluye su instalador y los
archivos que necesita el harness. Cada ejecución reemplaza los ZIP del mismo
nombre en el directorio de salida.

## Instalar desde un ZIP

Extrae el ZIP del harness y ejecuta estos comandos desde el directorio extraído:

```sh
python3 install.py --target /ruta/al/proyecto
python3 install.py --target /ruta/al/proyecto --apply
```

El primer comando muestra los cambios previstos. El segundo los aplica si
encuentra el destino libre de conflictos. El instalador guarda un registro de
archivos en `.orquestator/` para actualizar las copias instaladas que siguen
intactas. Si encuentra una edición local en un archivo administrado, informa
el conflicto. Si una revisión retira archivos del paquete, indica cuáles revisar
en el proyecto. En Codex se integra un bloque delimitado en `AGENTS.override.md`
si tiene contenido, o en `AGENTS.md`. Se respeta la configuración propia del
proyecto cuando ya existe. Si antes integraste
el bundle manualmente, revisa los archivos en conflicto antes de migrar.
`PLAN.md` y `HANDOFF.md` son estado del proyecto.

Abre una sesión nueva desde el proyecto instalado. En OpenCode selecciona
`orchestrator` como agente principal. En Codex, acepta la confianza del proyecto
si el harness la solicita. Cada ZIP usa las rutas de proyecto de su harness.
Si ambos paquetes se instalan en el mismo destino, las plantillas compartidas
con contenido diferente se reportan como conflictos.

El adaptador y el plugin de Claude Code son la siguiente etapa. Las skills y
los validadores compartidos ya se pueden reutilizar para generarlos.
