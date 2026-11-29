import argparse
from pathlib import Path
import subprocess
import sys


CLONE_DIR = Path("~godot-source")
GET_VERSION = Path(__file__).parent / "get_version.py"
CLONE_GODOT_SOURCE = Path(__file__).parent / "clone_godot_source.py"


def get_source(version: str) -> Path:
	result = subprocess.run([sys.executable, GET_VERSION, CLONE_DIR], capture_output=True, text=True)

	if result.returncode == 1:
		subprocess.run(
			[
				sys.executable, CLONE_GODOT_SOURCE,
				CLONE_DIR,
				version
			],
			check=True
		)
		return CLONE_DIR

	found_version = result.stdout.strip()
	if found_version != version:
		subprocess.run(
			[
				sys.executable,
				CLONE_GODOT_SOURCE,
				CLONE_DIR,
				version,
				"--force-clear-destination"
			],
			check=True
		)

	return CLONE_DIR


def main() -> None:
	parser = argparse.ArgumentParser()
	parser.add_argument("version", type=str)
	args = parser.parse_args()
	print(get_source(args.version))


if __name__ == "__main__":
	main()
