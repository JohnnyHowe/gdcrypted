import logging
from pathlib import Path
import secrets

from ..build.find_editor import find_editor
from ..build.run_commands import run_commands
from ..export.export_project import export_project
from ..godot.get_source import get_source
from .pipeline import Pipeline


logger = logging.getLogger(__name__)


class PipelineRunner:
    def __init__(self, pipeline: Pipeline, project_path: Path, export_path: Path | None = None, *, clear_export_directory: bool = False) -> None:
        self.pipeline = pipeline
        self.project_path = project_path.resolve()
        self.export_path = (export_path or self.project_path / pipeline.export.default_path).resolve()
        self.clear_export_directory = clear_export_directory or (
            export_path is None and pipeline.export.clear_directory
        )

    def run(self) -> None:
        logger.info("gdcrypted | %s", self.pipeline)
        logger.info("Project: %s", self.project_path)
        logger.info("Preset: %s", self.pipeline.export.preset)

        logger.info("Preparing Godot source", extra={"heading": True})
        self.godot_source = get_source(self.pipeline.godot_version)

        logger.info("Building editor", extra={"heading": True})
        run_commands(self.godot_source, self.pipeline.editor.commands)
        self.editor_executable = find_editor(self.godot_source)
        logger.debug("Editor: %s", self.editor_executable)

        logger.info("Building encrypted template", extra={"heading": True})
        self.encryption_key = secrets.token_hex(32)
        run_commands(
            self.godot_source,
            self.pipeline.template.commands,
            env={"SCRIPT_AES256_ENCRYPTION_KEY": self.encryption_key},
        )
        self.template_path = self.godot_source / "bin" / self.pipeline.template.filename
        logger.debug("Template: %s", self.template_path)

        hook_env = {"GDCRYPTED_EXPORT_PATH": str(self.export_path)}
        if self.pipeline.export.pre_commands:
            logger.info("Running pre-export commands", extra={"heading": True})
            run_commands(self.project_path, self.pipeline.export.pre_commands, env=hook_env)

        logger.info("Exporting project", extra={"heading": True})
        export_project(
            project_path=self.project_path,
            editor_executable=self.editor_executable,
            template_path=self.template_path,
            preset_name=self.pipeline.export.preset,
            export_path=self.export_path,
            encryption_key=self.encryption_key,
            clear_directory=self.clear_export_directory,
            extra_args=self.pipeline.export.extra_args,
        )

        if self.pipeline.export.post_commands:
            logger.info("Running post-export commands", extra={"heading": True})
            run_commands(self.project_path, self.pipeline.export.post_commands, env=hook_env)
