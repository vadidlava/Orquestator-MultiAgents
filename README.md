# Orquestator MultiAgents

Instala un orquestador multiagente en tus proyectos de **Codex** y **OpenCode**.
El orquestador planifica el trabajo, lo asigna a roles especializados y reúne la
evidencia de implementación, pruebas y revisión. Cada harness ejecuta los
agentes con sus propias herramientas y permisos.

## Instalar en un comando

Ejecuta el comando de tu sistema desde la raíz del proyecto destino. Los
scripts requieren Git y reutilizan `uv` si ya está disponible. Si falta,
preparan una copia temporal.

### Linux y macOS

```sh
curl -fsSL https://raw.githubusercontent.com/vadidlava/Orquestator-MultiAgents/main/install.sh | sh -s -- --harness codex
```

Usa `--harness opencode` para OpenCode. Añade `--dry-run` para ver los cambios
previstos o `--target /ruta/al/proyecto` para elegir otro directorio.

### Windows

```powershell
& ([scriptblock]::Create((Invoke-RestMethod -Uri 'https://raw.githubusercontent.com/vadidlava/Orquestator-MultiAgents/main/install.ps1' -UseBasicParsing))) -Harness codex
```

Usa `-Harness opencode` para OpenCode. Añade `-DryRun` para ver los cambios
previstos o `-Target 'C:\ruta\al\proyecto'` para elegir otro directorio.

### Abrir el proyecto y actualizar

- **Codex**. Abre una sesión nueva desde el proyecto y acepta la confianza si
  Codex la solicita.
- **OpenCode**. Abre el proyecto y selecciona `orchestrator` como agente principal.

Para actualizar, repite el mismo comando. El instalador actualiza los archivos
administrados que siguen intactos y reporta los conflictos con ediciones locales.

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
