import argparse
from pathlib import Path

from .clone_godot_source import clone_godot_source
from .get_version import get_version


CLONE_DIR = Path("~godot-source")


def get_source(version: str) -> Path:
	if not (CLONE_DIR / ".git").exists():
		print("Cloning Godot Source...")
		clone_godot_source(CLONE_DIR, version)
		return CLONE_DIR

	found_version = get_version(CLONE_DIR)
	if found_version != version:
		print("Returning Found Godot Source...")
		clone_godot_source(CLONE_DIR, version, force_clear_destination=True)

	return CLONE_DIR


def main() -> None:
	parser = argparse.ArgumentParser()
	parser.add_argument("version", type=str)
	args = parser.parse_args()
	print(get_source(args.version))


if __name__ == "__main__":
	main()
