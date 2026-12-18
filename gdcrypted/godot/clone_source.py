import argparse
import os
from pathlib import Path
import shutil
import subprocess

GODOT_GIT_URL = "https://github.com/godotengine/godot.git"


def clone_source(destination: Path, branch: str, force_clear_destination: bool = False) -> None:
	_ensure_dir_clear_and_exists(destination, force_clear_destination)
	command = _build_command(destination, branch)
	subprocess.run(command, check=True)


def _ensure_dir_clear_and_exists(
	path: Path,
	force: bool = False,
	prompt_user_on_force_requried: bool = True
) -> None:
	path.mkdir(parents=True, exist_ok=True)

	if os.listdir(path) == []:
		shutil.rmtree(path)

	# oh no! path contains files!
	elif force or (prompt_user_on_force_requried and _request_rm(path)):
		shutil.rmtree(path)
	else:
		raise RuntimeError(f"Clone cancelled. Destination is not empty: {path}")


def _request_rm(path: Path) -> bool:
	request_message = f"Found files in destination {path.resolve()}. Delete?\n[y/N] "
	request_result = input(request_message).lower()
	return request_result == "y"


def _build_command(destination: Path, branch: str) -> list[str]:
	return [
		"git", "clone",
		GODOT_GIT_URL,
		_path_to_str(destination),
		"-b", branch,
		"--depth", "1"
	]


def _path_to_str(path: Path) -> str:
	return str(path.resolve()).replace("\\", "/").replace("//", "/")


if __name__ == "__main__":
	parser = argparse.ArgumentParser()
	parser.add_argument("destination", type=Path)
	parser.add_argument("branch", type=str, help='Example: "4.6"')
	parser.add_argument("--force-clear-destination", action="store_true")
	args = parser.parse_args()

	clone_source(args.destination, args.branch, args.force_clear_destination)
