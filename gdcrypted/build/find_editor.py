import argparse
import logging
from pathlib import Path
import sys

from .is_executable import find_executables

logger = logging.getLogger(__name__)

PLATFORM_MAP = {
    "win32": "windows",
    "darwin": "macos",
    "linux": "linuxbsd",
    "freebsd": "linuxbsd",
    "openbsd": "linuxbsd",
    "netbsd": "linuxbsd",
}
BIN_DIR = Path("bin")
EDITOR_GLOB = "godot.*.editor.*"


def find_editor(godot_source: Path) -> Path:
    """Find the single editor built for the current desktop platform."""
    bin_dir = godot_source / BIN_DIR
    platform = _get_platform()
    logger.debug("Searching for %s editor in %s", platform, bin_dir)
    candidates = find_executables(bin_dir.glob(EDITOR_GLOB), platform)

    if not candidates:
        raise FileNotFoundError(f"No {platform} editor executable found in {bin_dir}")
    if len(candidates) > 1:
        names = ", ".join(sorted(path.name for path in candidates))
        raise RuntimeError(f"Multiple editor executables found in {bin_dir}: {names}")

    return candidates[0].resolve()


def _get_platform() -> str:
    """Return the Godot platform name for the host OS.

    Raise RuntimeError if the host OS is unsupported.
    """
    host = sys.platform
    if host.startswith(("freebsd", "openbsd", "netbsd")):
        host = host.rstrip("0123456789.")
    platform = PLATFORM_MAP.get(host)
    if platform is None:
        message = f"Unsupported host platform: {sys.platform}"
        raise RuntimeError(message)
    return platform


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Print the Godot editor executable path.")
    parser.add_argument("godot_source", type=Path)
    args = parser.parse_args()
    print(find_editor(args.godot_source))
