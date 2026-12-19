# Orquestator MultiAgents

Instala un orquestador multiagente en tus proyectos de **Codex** y **OpenCode**.
El orquestador planifica el trabajo, lo asigna a roles especializados y reúne la
evidencia de implementación, pruebas y revisión. Cada harness ejecuta los
agentes con sus propias herramientas y permisos.

## Instalar en un comando

Con [uv](https://docs.astral.sh/uv/getting-started/installation/) disponible,
ejecuta este comando desde la raíz del proyecto destino.

```sh
uvx --from git+https://github.com/vadidlava/Orquestator-MultiAgents.git@main orquestator init --harness codex
```

Usa `--harness opencode` para OpenCode. Añade `--dry-run` para ver los cambios
previstos, o `--target /ruta/al/proyecto` para elegir otro directorio.

- **Codex**. Abre una sesión nueva desde el proyecto y acepta la confianza si
  Codex la solicita.
- **OpenCode**. Abre el proyecto y selecciona `orchestrator` como agente principal.

Para actualizar, repite el comando con `--refresh` inmediatamente después de
`uvx`. El instalador actualiza los archivos administrados que siguen intactos y
reporta los conflictos con ediciones locales.

## Arquitectura y código fuente

La CLI usa una definición compartida y aplica el adaptador del harness elegido.
El mismo generador produce los archivos que se instalan en el proyecto destino.

- [`src/core/`](src/core/) reúne roles, skills, validadores y plantillas compartidas.
- [`src/adapters/`](src/adapters/) contiene el arranque y la configuración de cada harness.
- [`src/cli.py`](src/cli.py) define `orquestator init` y [`src/install.py`](src/install.py)
  aplica la instalación y registra los archivos administrados.

## Documentación y contribuciones

`main` contiene la CLI y los archivos necesarios para distribuir el proyecto.
En `develop` están la guía de contribución, las pruebas y la bóveda de Obsidian
en `docs/01-orquestator-vault/`. Consulta allí cómo probar cambios locales,
generar los ZIP y revisar las decisiones de arquitectura.

## Licencia

[MIT](LICENSE).
