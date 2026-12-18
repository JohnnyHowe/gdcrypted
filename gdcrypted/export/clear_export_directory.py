import logging
from pathlib import Path


logger = logging.getLogger(__name__)


ALLOWED_FILENAMES = {"crashpad_handler", ".DS_Store"}
ALLOWED_EXTENSIONS = {
    ".exe", ".pck", ".dll", ".so", ".dylib", ".sh", ".app",
    ".x86_64", ".x86_32", ".arm64", ".arm32", ".rv64", ".ppc64", ".loongarch64",
    ".zip", ".dmg", ".pkg",
}


def clear_export_directory(export_path: Path) -> None:
    """Clear the export file's parent only if every entry is an allowed file."""
    directory = export_path.parent
    files = _validate_export_directory(directory)
    if files:
        logger.warning("Clearing export directory %s", directory.resolve())
        _delete_files(files)


def _validate_export_directory(directory: Path) -> list[Path]:
    """Collect all allowed files or reject the entire directory before deletion."""
    for parent in (directory, *directory.parents):
        if parent.is_symlink() or (hasattr(parent, "is_junction") and parent.is_junction()):
            raise ValueError(f"Refusing to clear through a linked directory: {parent}")

    if not directory.exists():
        return []

    files = list(directory.iterdir())
    for entry in files:
        allowed = entry.name in ALLOWED_FILENAMES or entry.suffix.lower() in ALLOWED_EXTENSIONS
        if entry.is_symlink() or not entry.is_file() or not allowed:
            raise ValueError(f"Cannot clear export directory: unexpected entry {entry}")
    return files


def _delete_files(files: list[Path]) -> None:
    """Delete only the files collected during validation."""
    for path in files:
        path.unlink()
