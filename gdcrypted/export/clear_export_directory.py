import logging
import shutil
from pathlib import Path


logger = logging.getLogger(__name__)


ALLOWED_FILENAMES = {"crashpad_handler", ".DS_Store"}
ALLOWED_EXTENSIONS = {
    ".exe", ".pck", ".dll", ".so", ".dylib", ".sh", ".app",
    ".x86_64", ".x86_32", ".arm64", ".arm32", ".rv64", ".ppc64", ".loongarch64",
    ".zip", ".dmg", ".pkg",
}


def clear_export_directory(export_path: Path) -> None:
    """Clear the export file's parent only if all entries are allowed."""
    directory = export_path.parent
    entries = _validate_export_directory(directory)
    if entries:
        logger.warning("Clearing export directory %s", directory.resolve())
        _delete_entries(entries)


def _is_link(path: Path) -> bool:
    return path.is_symlink() or (hasattr(path, "is_junction") and path.is_junction())


def _is_app_bundle(path: Path) -> bool:
    if path.suffix.lower() != ".app" or not path.is_dir():
        return False
    contents = path / "Contents"
    plist = contents / "Info.plist"
    return not _is_link(contents) and not _is_link(plist) and plist.is_file()


def _validate_export_directory(directory: Path) -> list[Path]:
    """Collect all allowed entries or reject the entire directory before deletion."""
    for parent in (directory, *directory.parents):
        if _is_link(parent):
            raise ValueError(f"Refusing to clear through a linked directory: {parent}")

    if not directory.exists():
        return []

    entries = list(directory.iterdir())
    for entry in entries:
        allowed = entry.name in ALLOWED_FILENAMES or entry.suffix.lower() in ALLOWED_EXTENSIONS
        if _is_link(entry) or not allowed or not (entry.is_file() or _is_app_bundle(entry)):
            raise ValueError(f"Cannot clear export directory: unexpected entry {entry}")
    return entries


def _delete_entries(entries: list[Path]) -> None:
    """Delete only the entries collected during validation."""
    for path in entries:
        if _is_app_bundle(path):
            shutil.rmtree(path)
        else:
            path.unlink()
