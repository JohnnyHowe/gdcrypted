import argparse
from pathlib import Path
import subprocess


def get_version(path: Path) -> str:
	if not (path / ".git").exists():
		raise ValueError(f"Not a Git checkout: {path}")

	result = subprocess.run(
		["git", "-C", str(path), "symbolic-ref", "--quiet", "--short", "HEAD"],
		check=True,
		capture_output=True,
		text=True,
	)
	return result.stdout.strip()


def main() -> None:
	parser = argparse.ArgumentParser()
	parser.add_argument("path", type=Path)
	print(get_version(parser.parse_args().path))


if __name__ == "__main__":
	main()
