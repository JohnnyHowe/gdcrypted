"""
Creates an editor build for this system.
"""

import argparse
from pathlib import Path
import subprocess
import sys


FIND_EXECUTABLE = str(Path(__file__).parent / "find_template.py")


def create_editor(godot_source: Path) -> Path:
    """ Returns the path to the editor executable. """
    compile_options = ["target=editor", "scu_build=yes"]
    build_command = ["scons", *compile_options]
    subprocess.run(build_command, cwd=godot_source, check=True)


    find_executable_command = [
        sys.executable, FIND_EXECUTABLE,
        str(godot_source),
        *[item for option in compile_options for item in ("--compile-option", option)]
    ]
    find_command_result = subprocess.run(
        find_executable_command,
        text=True,
        capture_output=True,
        check=True
    )

    return Path(find_command_result.stdout.strip().splitlines()[-1].strip())


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    args = parser.parse_args()
    print(create_editor(args.source))


if __name__ == "__main__":
    main()
