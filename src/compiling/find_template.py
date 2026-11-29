import argparse
from pathlib import Path
from typing import Iterable, Iterator

TEMPLATES_PATH = "bin"

EXTENSIONS = {
	"windows": [".exe"],
	"linux": [".x86_64", ".x86_32"]
}

NON_EXECUTABLES = ["dll"]


def find_template(godot_source: Path, compile_options: dict[str, str]) -> Path:
	candidates = _get_all_candidates(godot_source)
	candidates = _filter_by_platform(candidates, compile_options)
	return _get_best_match(candidates, compile_options)


def _get_all_candidates(godot_source: Path) -> Iterator[Path]:
	templates_folder = godot_source / TEMPLATES_PATH
	for item in templates_folder.iterdir():
		if item.is_file():
			yield item


# region Filtering

def _filter_by_platform(candidates: Iterable[Path], compile_options: dict[str, str]) -> Iterator[Path]:
	if not "platform" in compile_options:
		yield from candidates
		return

	platform = compile_options.get("platform")
	if platform == "macos":
		yield from (candidate for candidate in candidates if ".macos." in candidate.name)
		return

	if not platform in EXTENSIONS:
		yield from candidates
		return

	extensions = EXTENSIONS[platform]
	for candidate in candidates:
		if candidate.suffix.lower() in extensions:
			yield candidate

# endregion

def _get_best_match(candidates: Iterable[Path], compile_options: dict[str, str]):
	scores = {}

	for candidate in candidates:
		candidate_name = candidate.name
		score = 0.0
		for compile_value in compile_options.values():
			if compile_value in candidate_name:
				score += len(compile_value)
		scores[candidate] = score / len(candidate_name)

	if len(scores) == 0:
		raise Exception("No candidates were found!")

	best_match = max(scores, key=lambda candidate: scores[candidate])
	return best_match


def main() -> None:
	parser = argparse.ArgumentParser()
	parser.add_argument("godot_source", type=Path)

	parser.add_argument("--compile-option", action="append", type=str, default=[])

	args = parser.parse_args()
	result = find_template(args.godot_source, _parse_compile_options(args.compile_option))
	print(result.resolve())


def _parse_compile_options(compile_options_args: list[str]) -> dict[str, str]:
	result = {}
	for arg in compile_options_args:
		parts = arg.split("=")
		if len(parts) == 2:
			result[parts[0]] = parts[1]
		else:
			print(f'Could not parse compile-option "{parts}". Must be in format "x=y"')
	return result


if __name__ == "__main__":
	main()
