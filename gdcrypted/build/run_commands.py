import logging
import os
from pathlib import Path
import shlex
import subprocess


logger = logging.getLogger(__name__)


def run_commands(working_directory: Path, commands: list[str], env: dict[str, str] | None = None) -> None:
    """Run commands in order, stopping at the first failure."""
    for command in commands:
        args = shlex.split(command)
        if not args:
            raise ValueError("Command cannot be empty.")

        logger.debug("$ %s", command)
        subprocess.run(args, cwd=working_directory, env=os.environ | (env or {}), check=True)
