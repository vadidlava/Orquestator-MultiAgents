#!/bin/sh
set -eu

install_orquestator() {
    source_url='git+https://github.com/vadidlava/Orquestator-MultiAgents.git@main'

    case "${1:-}" in
        -h|--help)
            printf '%s\n' 'Usage: sh install.sh [--harness codex|opencode [--target DIRECTORY] [--dry-run]]'
            return 0
            ;;
    esac

    if [ "$#" -eq 0 ]; then
        if ! ( : </dev/tty ) 2>/dev/null; then
            printf '%s\n' 'In a non-interactive shell, pass --harness codex or --harness opencode.' >&2
            return 2
        fi
        printf '%s' 'Choose a harness [1] Codex [2] OpenCode: ' >&2
        if ! IFS= read -r choice </dev/tty; then
            return 2
        fi
        case "$choice" in
            1|codex) set -- --harness codex ;;
            2|opencode) set -- --harness opencode ;;
            *)
                printf '%s\n' 'Choose 1 for Codex or 2 for OpenCode.' >&2
                return 2
                ;;
        esac
    fi
    if ! command -v git >/dev/null 2>&1; then
        printf '%s\n' 'Git must be available on PATH to install Orquestator from GitHub.' >&2
        return 1
    fi

    if command -v uvx >/dev/null 2>&1; then
        exec uvx --refresh --from "$source_url" orquestator init "$@"
    fi
    if command -v uv >/dev/null 2>&1; then
        exec uv tool run --refresh --from "$source_url" orquestator init "$@"
    fi

    uv_dir=$(mktemp -d "${TMPDIR:-/tmp}/orquestator-uv.XXXXXXXX")
    trap 'rm -rf "$uv_dir"' 0
    trap 'exit 129' HUP
    trap 'exit 130' INT
    trap 'exit 143' TERM
    printf '%s\n' 'Preparing a temporary copy of uv...' >&2
    curl --fail --silent --show-error --location --proto '=https' \
        --output "$uv_dir/uv-install.sh" 'https://astral.sh/uv/install.sh'
    UV_UNMANAGED_INSTALL="$uv_dir/bin" sh "$uv_dir/uv-install.sh"
    "$uv_dir/bin/uvx" --refresh --from "$source_url" orquestator init "$@"
}

install_orquestator "$@"
