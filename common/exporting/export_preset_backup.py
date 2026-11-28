import argparse
from pathlib import Path
import shutil


BACKUP_SUFFIX = ".backup"


def backup(godot_project: Path) -> None:
	preset_path = _get_export_preset_path(godot_project)
	shutil.copy2(preset_path, _get_backup_path(godot_project))


def restore(godot_project: Path) -> None:
	preset_path = _get_export_preset_path(godot_project)
	shutil.copy2(_get_backup_path(godot_project), preset_path)


def clear(godot_project: Path) -> None:
	_get_backup_path(godot_project).unlink()


def _get_export_preset_path(godot_project: Path) -> Path:
	return godot_project / "export_presets.cfg"


def _get_backup_path(godot_project: Path) -> Path:
	preset_path = _get_export_preset_path(godot_project)
	return preset_path.with_name(preset_path.name + BACKUP_SUFFIX)


def main() -> None:
	parser = argparse.ArgumentParser()
	parser.add_argument("godot_project", type=Path)
	action = parser.add_mutually_exclusive_group()
	action.add_argument("--restore", action="store_true")
	action.add_argument("--clear", action="store_true")
	args = parser.parse_args()

	path = args.godot_project

	if args.restore:
		restore(path)
	elif args.clear:
		clear(path)
	else:
		backup(path)


if __name__ == "__main__":
	main()
