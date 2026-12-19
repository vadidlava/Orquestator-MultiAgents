# Orquestator MultiAgents

Orquestador multiagente para proyectos de **Codex** y **OpenCode**. Coordina la
planificación, la implementación, las pruebas y la revisión mediante agentes
especializados. Cada harness ejecuta esos agentes con sus propias herramientas
y permisos.

## Inicio rápido

Necesitas **Git en el PATH**, acceso a GitHub y el harness que vas a usar.
Ejecuta el comando de tu sistema desde la raíz del proyecto destino y elige
**Codex** u **OpenCode** cuando el instalador te lo pida.
Los scripts reutilizan `uv` si está instalado o preparan una copia temporal.

### Linux y macOS

```sh
curl -fsSL https://raw.githubusercontent.com/vadidlava/Orquestator-MultiAgents/main/install.sh | sh
```

### Windows

```powershell
irm https://raw.githubusercontent.com/vadidlava/Orquestator-MultiAgents/main/install.ps1 | iex
```

### Opciones de instalación

Para automatizar la instalación o previsualizar los cambios, indica el harness
en el comando.

```sh
curl -fsSL https://raw.githubusercontent.com/vadidlava/Orquestator-MultiAgents/main/install.sh | sh -s -- --harness codex --dry-run
```

```powershell
& ([scriptblock]::Create((irm 'https://raw.githubusercontent.com/vadidlava/Orquestator-MultiAgents/main/install.ps1'))) -Harness codex -DryRun
```

| Acción | Linux y macOS | Windows |
| --- | --- | --- |
| Instalar para OpenCode | `--harness opencode` | `-Harness opencode` |
| Ver los cambios previstos | `--dry-run` | `-DryRun` |
| Elegir otro directorio | `--target /ruta/al/proyecto` | `-Target 'C:\ruta\al\proyecto'` |

### Abrir el proyecto y actualizar

- **Codex**. Abre una sesión nueva desde el proyecto y acepta la confianza si
  Codex la solicita.
- **OpenCode**. Abre el proyecto y selecciona `orchestrator` como agente principal.

Para actualizar, repite el mismo comando. El instalador actualiza los archivos
administrados que siguen intactos y reporta los conflictos con ediciones locales.

## Qué incluye

- Un equipo base con roles de arquitectura, liderazgo técnico, implementación,
  pruebas y revisión bajo la coordinación del orquestador.
- Skills, validadores y plantillas para planificar tareas, comprobar evidencia y
  recuperar el contexto entre sesiones.
- Instalación y actualización por proyecto con registro de los archivos
  administrados en `.orquestator/`.

## Arquitectura y estructura

El generador combina las definiciones compartidas con el adaptador elegido y
produce los archivos que se instalan en el proyecto destino. La CLI y el
generador usan la biblioteca estándar de Python. Los scripts de arranque usan
POSIX shell y PowerShell.

| Ruta | Contenido |
| --- | --- |
| [`src/core/`](src/core/) | Roles, skills, validadores y plantillas compartidas. |
| [`src/adapters/`](src/adapters/) | Arranque, roles y configuración por harness. |
| [`src/cli.py`](src/cli.py) y [`src/install.py`](src/install.py) | Comando `orquestator init` e instalación en el proyecto destino. |
| [`src/build.py`](src/build.py) | Renderizado de definiciones y generación de ZIP. |

## Desarrollo y contribuciones

`main` contiene la CLI y los archivos necesarios para distribuir el proyecto.
En `develop` están la [guía de contribución](AGENTS.md), las pruebas y la
[bóveda de documentación](docs/01-orquestator-vault/Inicio.md).

Los cambios se prueban con `unittest`, incluyendo la generación de paquetes, la
reinstalación y los conflictos con archivos locales. Para los comandos de
desarrollo y los procedimientos para ZIP, consulta
[Instalación y validación](docs/01-orquestator-vault/Operaci%C3%B3n/Instalaci%C3%B3n%20y%20validaci%C3%B3n.md).
Abre `docs/01-orquestator-vault/` en Obsidian para consultar las decisiones y el
[diagrama de arquitectura](docs/01-orquestator-vault/Recursos/arquitectura-instalacion.svg).

## Licencia

[MIT](LICENSE).
