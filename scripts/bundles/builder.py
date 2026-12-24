"""Generate installable ZIPs from the common source and each harness adapter."""

import argparse
import json
from pathlib import Path
from tempfile import NamedTemporaryFile
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from ._version import __version__
from .rendering import ADAPTERS, PACKAGE, SOURCE, read_source, render_installation


def package_files(harness):
    payload, startup = render_installation(harness)
    files = {f"payload/{name}": content for name, content in payload.items()}
    if startup is not None:
        files["startup.md"] = startup

    files["LICENSE"] = read_source(SOURCE.parent / "LICENSE")
    files["install.py"] = read_source(PACKAGE / "installer/project.py")
    metadata = {"harness": harness, "version": __version__}
    files["bundle.json"] = (json.dumps(metadata) + "\n").encode()
    files["README.md"] = f"""# Orquestator MultiAgents {__version__} for {harness}

Extract the ZIP, then preview and apply the installation from the extracted directory.

```sh
python3 install.py --target /path/to/project
python3 install.py --target /path/to/project --apply
```

{ADAPTERS[harness]["start"]}

For an upgrade, use the same commands from the new ZIP. The installer reports
local edits and conflicts before writing. Review the resulting project diff
before committing any installed files. Project plans and handoffs stay in the
target project. Validators use the Python standard library.
""".encode("utf-8")
    return files


def write_package(destination, files):
    with NamedTemporaryFile(dir=destination.parent, delete=False) as temporary:
        temp_path = Path(temporary.name)
    try:
        with ZipFile(temp_path, "w") as archive:
            for name, data in sorted(files.items()):
                member = ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
                member.create_system = 3
                member.external_attr = 0o100644 << 16
                archive.writestr(
                    member, data, compress_type=ZIP_DEFLATED, compresslevel=9
                )
        temp_path.chmod(0o644)
        temp_path.replace(destination)
    finally:
        temp_path.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--harness", choices=ADAPTERS, help="Build only the selected harness."
    )
    parser.add_argument("--out", type=Path, default=SOURCE.parent / "dist")
    args = parser.parse_args()

    try:
        args.out.mkdir(parents=True, exist_ok=True)
        harnesses = (args.harness,) if args.harness else ADAPTERS
        for harness in harnesses:
            destination = args.out / f"orquestator-{harness}.zip"
            write_package(destination, package_files(harness))
            print(destination)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Build failed: {error}\n")


if __name__ == "__main__":
    main()
