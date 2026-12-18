import argparse
import logging
from pathlib import Path

from .clone_source import clone_source
from .get_version import get_version


logger = logging.getLogger(__name__)

CLONE_DIR = Path(__file__).resolve().parents[2] / "~godot-source"


def get_source(version: str) -> Path:
	logger.debug("Godot checkout: %s", CLONE_DIR)
	if not (CLONE_DIR / ".git").exists():
		logger.info("Cloning Godot %s", version)
		clone_source(CLONE_DIR, version)
		return CLONE_DIR

	found_version = get_version(CLONE_DIR)
	if found_version != version:
		logger.warning("Replacing Godot %s with %s in %s", found_version, version, CLONE_DIR)
		clone_source(CLONE_DIR, version, force_clear_destination=True)
	else:
		logger.info("Using existing checkout")

	return CLONE_DIR


def main() -> None:
	parser = argparse.ArgumentParser()
	parser.add_argument("version", type=str)
	args = parser.parse_args()
	print(get_source(args.version))


if __name__ == "__main__":
	main()
