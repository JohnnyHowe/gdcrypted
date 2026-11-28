import argparse
import configparser
import json
from pathlib import Path
import re


def get_preset_platform(project_path: Path, preset_name: str) -> str:
	path = project_path / "export_presets.cfg"
	contents = path.read_text(encoding="utf-8")
	contents = re.sub(
		r'"(?:\\.|[^"\\])*"',
		lambda match: match.group().replace("\n", "\x00"),
		contents,
	)
	config = configparser.ConfigParser(interpolation=None)
	config.read_string(contents, source=str(path))

	for section in config.sections():
		if section.startswith("preset.") and config.has_option(section, "name"):
			if json.loads(config[section]["name"]) == preset_name:
				return json.loads(config[section]["platform"])

	raise ValueError(f"Export preset not found: {preset_name}")


def main() -> None:
	parser = argparse.ArgumentParser()
	parser.add_argument("project_path", type=Path)
	parser.add_argument("preset_name", type=str)
	args = parser.parse_args()

	print(get_preset_platform(args.project_path, args.preset_name))


if __name__ == "__main__":
	main()
