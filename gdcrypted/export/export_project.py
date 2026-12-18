import logging
import os
from pathlib import Path
import subprocess

from . import backup_preset
from .clear_export_directory import clear_export_directory
from .modify_preset import modify_preset


logger = logging.getLogger(__name__)


def export_project(
    project_path: Path,
    editor_executable: Path,
    template_path: Path,
    preset_name: str,
    export_path: Path,
    encryption_key: str,
    *,
    clear_directory: bool = False,
    extra_args: list[str] | None = None,
) -> None:
    """Export a release with the key used to compile its custom template."""
    if not template_path.is_file():
        raise FileNotFoundError(f"Export template not found: {template_path}")

    logger.debug("Backing up export presets")
    backup_preset.backup(project_path)
    try:
        logger.debug("Applying custom template")
        modify_preset(
            project_path,
            preset_name,
            preset_options={"custom_template/release": template_path.resolve()},
            preset_fields={"encrypt_pck": True},
        )
        if clear_directory:
            clear_export_directory(export_path)
        export_path = export_path.resolve()
        export_path.parent.mkdir(parents=True, exist_ok=True)
        logger.info("Exporting to %s", export_path)
        subprocess.run(
            [
                str(editor_executable),
                "--headless",
                *(extra_args or []),
                "--path", str(project_path),
                "--export-release", preset_name, str(export_path),
            ],
            env=os.environ | {"GODOT_SCRIPT_ENCRYPTION_KEY": encryption_key},
            check=True,
        )
    finally:
        logger.debug("Restoring export presets")
        backup_preset.restore(project_path)
        backup_preset.clear(project_path)
