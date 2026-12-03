
#!/usr/bin/env python3

import shutil
from pathlib import Path

# Project configuration
ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "userland" / "files"
CONFIG = ROOT / "pkgfetch.cfg"

PACKAGES_DIR = ROOT.parent / "Zen Packages" / "packages"


def get_next_index():
    PACKAGES_DIR.mkdir(parents=True, exist_ok=True)

    indices = [
        int(p.name)
        for p in PACKAGES_DIR.iterdir()
        if p.is_dir() and p.name.isdigit()
    ]

    return max(indices, default=-1) + 1


def read_config():
    files = []

    if not CONFIG.exists():
        return files

    for line in CONFIG.read_text().splitlines():
        line = line.strip()

        if not line or line.startswith("#"):
            continue

        if "|" not in line:
            raise ValueError(f"Invalid config line: {line}")

        path, description = map(str.strip, line.split("|", 1))

        if not path:
            raise ValueError(f"Missing file path: {line}")

        files.append((path, description))

    return files


def main():
    index = get_next_index()
    destination = PACKAGES_DIR / str(index)
    destination.mkdir()

    print(f"[pkgfetch] Creating package {index}")

    # Collect ELF applications
    elf_files = sorted(SOURCE.glob("*/*.elf"))

    package_names = []

    for elf in elf_files:
        name = elf.stem
        target = destination / f"{name}.txt"

        if target.exists():
            raise FileExistsError(f"Duplicate package filename: {target.name}")

        shutil.copy2(elf, target)
        package_names.append(name)

        print(f"[pkgfetch] Added application: {name}")

    # Collect additional resources
    additional_files = read_config()
    available_files = []

    for relative_path, description in additional_files:
        source = (ROOT / relative_path).resolve()

        if not source.is_relative_to(ROOT):
            raise ValueError(f"Path outside project root: {relative_path}")

        if not source.is_file():
            raise FileNotFoundError(f"Missing resource: {source}")

        target = destination / source.name

        if target.exists():
            raise FileExistsError(f"Duplicate package filename: {target.name}")

        shutil.copy2(source, target)

        available_files.append((source.name, description))

        print(f"[pkgfetch] Added resource: {source.name}")

    # Generate package manifest
    package_names.sort()

    manifest = "Available packages:\n"

    for i in range(0, len(package_names), 8):
        manifest += ", ".join(package_names[i:i + 8])

        if i + 8 < len(package_names):
            manifest += ","

        manifest += "\n"

    manifest += "\nAvailable files:\n"

    if available_files:
        width = max(len(name) for name, _ in available_files)

        for name, description in available_files:
            manifest += f"{name:<{width}}  ({description})\n"

    (destination / "list.txt.txt").write_text(manifest)

    print(f"\n[pkgfetch] Package {index} generated successfully!")
    print(f"[pkgfetch] Location: {destination}")
    print(f"[pkgfetch] Applications: {len(package_names)}")
    print(f"[pkgfetch] Additional files: {len(available_files)}")


if __name__ == "__main__":
    main()
