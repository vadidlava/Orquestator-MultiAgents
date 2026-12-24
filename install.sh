#!/bin/sh
set -eu

install_orquestator() {
    repository='vadidlava/Orquestator-MultiAgents'
    harness=''
    dry_run='false'
    release=''

    while [ "$#" -gt 0 ]; do
        case "$1" in
            -h|--help)
                printf '%s\n' 'Usage: sh install.sh --release vX.Y.Z [--harness codex|opencode|claude-code] [--dry-run]'
                return 0
                ;;
            --harness)
                if [ "$#" -lt 2 ]; then
                    printf '%s\n' 'Missing value for --harness.' >&2
                    return 2
                fi
                harness=$2
                shift
                ;;
            --harness=*) harness=${1#*=} ;;
            --release)
                if [ "$#" -lt 2 ]; then
                    printf '%s\n' 'Missing value for --release.' >&2
                    return 2
                fi
                release=$2
                shift
                ;;
            --release=*) release=${1#*=} ;;
            --dry-run) dry_run='true' ;;
            *)
                printf 'Unsupported installer option: %s. Run the installer from the project root.\n' "$1" >&2
                return 2
                ;;
        esac
        shift
    done

    if [ -z "$harness" ]; then
        if ! ( : </dev/tty ) 2>/dev/null; then
            printf '%s\n' 'In a non-interactive shell, pass --harness with codex, opencode, or claude-code.' >&2
            return 2
        fi
        printf '%s' 'Choose a harness [1] Codex [2] OpenCode [3] Claude Code: ' >&2
        if ! IFS= read -r choice </dev/tty; then
            return 2
        fi
        case "$choice" in
            1|codex) harness=codex ;;
            2|opencode) harness=opencode ;;
            3|claude-code) harness=claude-code ;;
            *)
                printf '%s\n' 'Choose 1 for Codex, 2 for OpenCode, or 3 for Claude Code.' >&2
                return 2
                ;;
        esac
    fi
    case "$harness" in
        codex|opencode|claude-code) ;;
        *)
            printf '%s\n' 'Choose codex, opencode, or claude-code.' >&2
            return 2
            ;;
    esac
    if [ "$release" != "${release%%[!v0-9.]*}" ] ||
        ! printf '%s\n' "$release" | LC_ALL=C grep -Exq 'v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)'; then
        printf '%s\n' 'Pass --release vX.Y.Z with the tag used to verify this launcher.' >&2
        return 2
    fi

    if ! command -v gh >/dev/null 2>&1; then
        printf '%s\n' 'Install GitHub CLI from a trusted source before running the launcher.' >&2
        return 1
    fi
    if ! command -v python3 >/dev/null 2>&1 ||
        ! python3 -I -c 'import sys; sys.exit(sys.version_info < (3, 12))'; then
        printf '%s\n' 'Python 3.12 or later must be available as python3.' >&2
        return 1
    fi

    target=$(pwd -P)
    umask 077
    install_dir=$(mktemp -d "${TMPDIR:-/tmp}/orquestator-install.XXXXXXXX")
    trap 'rm -rf "$install_dir"' 0
    trap 'exit 129' HUP
    trap 'exit 130' INT
    trap 'exit 143' TERM

    asset="orquestator-$harness.zip"
    archive="$install_dir/$asset"
    curl --disable --fail --silent --show-error --location --max-time 120 \
        --proto '=https' --proto-redir '=https' --output "$archive" \
        "https://github.com/$repository/releases/download/$release/$asset"
    gh release verify-asset "$release" "$archive" --repo "github.com/$repository"
    gh attestation verify "$archive" --hostname github.com --repo "$repository" \
        --signer-workflow "github.com/$repository/.github/workflows/release.yml" \
        --source-ref "refs/tags/$release"
    expected_digest=$(gh api --hostname github.com "repos/$repository/releases/tags/$release" \
        --jq ".assets[] | select(.name == \"$asset\") | .digest")

    python3 -I - "$archive" "$install_dir/bundle" "$harness" "${release#v}" "$expected_digest" <<'PYTHON'
import hashlib
import json
import sys
from zipfile import ZipFile

archive, destination, harness, version, expected_digest = sys.argv[1:]
with open(archive, "rb") as data:
    digest = "sha256:" + hashlib.file_digest(data, "sha256").hexdigest()
    if digest != expected_digest:
        sys.exit("The ZIP digest does not match the expected release asset.")
    data.seek(0)
    with ZipFile(data) as bundle:
        metadata = json.loads(bundle.read("bundle.json"))
        if (
            not isinstance(metadata, dict)
            or metadata.get("harness") != harness
            or metadata.get("version") != version
        ):
            sys.exit("The ZIP does not match the selected harness and release.")
        bundle.getinfo("install.py")
        bundle.extractall(destination)
PYTHON

    set -- "$install_dir/bundle/install.py" --target "$target"
    if [ "$dry_run" = 'false' ]; then
        set -- "$@" --apply
    fi
    python3 -I -B "$@"
}

install_orquestator "$@"
