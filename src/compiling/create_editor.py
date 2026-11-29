"""
Creates an editor build for this system.
"""

import argparse
from pathlib import Path
import subprocess
from .find_template import find_template


COMPILE_OPTIONS = {
	"target": "editor",
	"scu_build": "yes"
}


def create_editor(godot_source: Path) -> Path:
	""" Returns the path to the editor executable. """
	compile_options_args = [f"{key}={value}" for key, value in COMPILE_OPTIONS.items()]
	build_command = ["scons", *compile_options_args]
	subprocess.run(build_command, cwd=godot_source, check=True)
	return find_template(godot_source, COMPILE_OPTIONS).resolve()


def main() -> None:
	parser = argparse.ArgumentParser()
	parser.add_argument("source", type=Path)
	args = parser.parse_args()
	print(create_editor(args.source))


if __name__ == "__main__":
	main()
