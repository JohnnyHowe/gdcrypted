"""Identify compiled Godot executables by platform and filename."""

import argparse
from pathlib import Path
from typing import Iterable


PLATFORMS = ("linux", "bsd", "linuxbsd", "macos", "windows")
ARCH_SUFFIXES = {
    ".x86_64", ".x86_32", ".arm64", ".arm32",
    ".rv64", ".ppc64", ".loongarch64", ".universal",
}


def is_executable(path: Path, platform: str) -> bool:
    """Check whether the filename matches a Godot executable for the target platform.

    `platform` is the operating system the build targets. See PLATFORMS for accepted values.
    """
    if platform not in PLATFORMS:
        raise ValueError(f"Unsupported platform: {platform}")
    if platform in ("linux", "bsd"):
        platform = "linuxbsd"

    if not path.is_file() or not path.name.startswith(f"godot.{platform}."):
        return False

    if platform == "windows":
        return path.suffix == ".exe" and not path.name.endswith(".console.exe")

    return path.suffix in ARCH_SUFFIXES


def find_executables(paths: Iterable[Path], platform: str) -> list[Path]:
    return [path for path in paths if is_executable(path, platform)]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("platform", choices=PLATFORMS)
    parser.add_argument("files", type=Path, nargs="+")
    args = parser.parse_args()
    success = True
    for path in args.files:
        matches = is_executable(path, args.platform)
        print(f"{path}: {matches}")
        success &= matches
    return 0 if success else 1


if __name__ == "__main__":
    raise SystemExit(main())
