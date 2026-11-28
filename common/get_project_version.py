import argparse
from pathlib import Path
import re


def get_project_version(project_root: Path) -> str:
	project_file = project_root / "project.godot"
	in_application = False

	for line in project_file.read_text(encoding="utf-8").splitlines():
		setting = line.strip()
		if setting.startswith("[") and setting.endswith("]"):
			in_application = setting == "[application]"
			continue

		if in_application and "=" in setting:
			key, value = setting.split("=", 1)
			if key.strip() == "config/features":
				match = re.search(r'"(\d+\.\d+(?:\.\d+)?)"', value)
				if match is None:
					raise ValueError(f"No engine version in application/config/features in {project_file}")
				return match.group(1)

	raise ValueError(f"Missing application/config/features in {project_file}")


def main() -> None:
	parser = argparse.ArgumentParser()
	parser.add_argument("project_root", type=Path, help="Directory containing project.godot")
	args = parser.parse_args()

	try:
		print(get_project_version(args.project_root))
	except (OSError, ValueError) as error:
		parser.error(str(error))


if __name__ == "__main__":
	main()
