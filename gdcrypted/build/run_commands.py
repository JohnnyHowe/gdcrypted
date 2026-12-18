import logging
import os
from pathlib import Path
import shlex
import subprocess


logger = logging.getLogger(__name__)


def run_commands(godot_source: Path, commands: list[str], env: dict[str, str] | None = None) -> None:
    """Run build commands in the Godot checkout, stopping at the first failure."""
    for command in commands:
        args = shlex.split(command)
        if not args:
            raise ValueError("Command cannot be empty.")

        logger.debug("$ %s", command)
        subprocess.run(args, cwd=godot_source, env=os.environ | (env or {}), check=True)
