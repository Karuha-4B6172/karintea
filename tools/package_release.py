#!/usr/bin/env python3
"""Copy the built mod into dist/, create a source archive, and write SHA-256 sums."""

from __future__ import annotations

import hashlib
import shutil
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
JAR_NAME = "karintea-1.21.1-1.0.0.jar"
SOURCE_NAME = "karintea-1.21.1-1.0.0-source.zip"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> None:
    built_jar = ROOT / "build" / "libs" / JAR_NAME
    if not built_jar.is_file():
        raise SystemExit(f"Build the mod first; missing {built_jar}")

    DIST.mkdir(exist_ok=True)
    dist_jar = DIST / JAR_NAME
    shutil.copy2(built_jar, dist_jar)

    files: list[Path] = []
    for folder in ("src", "tools", "docs", "gradle", ".github"):
        for path in sorted((ROOT / folder).rglob("*")):
            if path.is_file() and "__pycache__" not in path.parts:
                files.append(path)
    for name in (
        ".editorconfig",
        ".gitattributes",
        ".gitignore",
        "CHANGELOG.md",
        "CONTRIBUTING.md",
        "LICENSE",
        "README.md",
        "build.gradle",
        "gradle.properties",
        "gradlew",
        "gradlew.bat",
        "settings.gradle",
    ):
        path = ROOT / name
        if path.is_file():
            files.append(path)
    files.append(dist_jar)

    source_zip = DIST / SOURCE_NAME
    with zipfile.ZipFile(source_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in files:
            archive.write(path, path.relative_to(ROOT).as_posix())

    sums = [f"{sha256(dist_jar)}  {JAR_NAME}", f"{sha256(source_zip)}  {SOURCE_NAME}"]
    (DIST / "SHA256SUMS.txt").write_text("\n".join(sums) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(sums))
    print(f"Packaged {len(files)} files into {source_zip.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
