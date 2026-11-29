"""
Creates an editor build for this system.
"""

import argparse
from pathlib import Path
import subprocess
import sys
from .find_template import find_template


COMPILE_OPTIONS = {
	"target": "editor",
	"scu_build": "yes"
}


def create_editor(godot_source: Path) -> Path:
	""" Returns the path to the editor executable. """
	compile_options = dict(COMPILE_OPTIONS)
	if sys.platform == "darwin":
		compile_options["platform"] = "macos"
	compile_options_args = [f"{key}={value}" for key, value in compile_options.items()]
	build_command = ["scons", *compile_options_args]
	subprocess.run(build_command, cwd=godot_source, check=True)
	return find_template(godot_source, compile_options).resolve()


def main() -> None:
	parser = argparse.ArgumentParser()
	parser.add_argument("source", type=Path)
	args = parser.parse_args()
	print(create_editor(args.source))


if __name__ == "__main__":
	main()
