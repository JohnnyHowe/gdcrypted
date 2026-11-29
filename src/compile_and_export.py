"""
Does the full thing!
"""

import argparse
import os
from pathlib import Path
import secrets
import subprocess
import sys


COMMON = Path(__file__).parent

GET_PROJECT_VERSION = COMMON / "get_project_version.py"

GET_GODOT_SOURCE = COMMON / "godot_cloning/get_source.py"

CREATE_TEMPLATE = COMMON / "compiling/create_template.py"
FIND_TEMPLATE = COMMON / "compiling/find_template.py"
CREATE_EDITOR = COMMON / "compiling/create_editor.py"

EXPORT_BACKUP = COMMON / "exporting/export_preset_backup.py"
EXPORT_MODIFIER = COMMON / "exporting/export_preset_modifier.py"


def compile_and_export(
	project_path: Path,
	preset_name: str,
	compile_options: list[str],
	export_preset_field_overrides: list[str] = [],
	export_preset_options_overrides: list[str] = [],
	pause_before_export: bool = True,
) -> None:
	homework = _create_key()
	godot_version = _get_godot_version(project_path)
	godot_source = _get_godot_source(godot_version)
	editor_executable = _create_editor_executable(godot_source)
	template_path = _create_template(godot_source, compile_options, homework)

	# print("Importing project")
	# import_command = [str(editor_executable), "--path", str(project_path), "--headless", "--import", "--quit"]
	# print("\n" + " ".join(import_command) + "\n")
	# subprocess.run(import_command)

	if pause_before_export:
		input("Ready to export. Press Enter to continue...")

	_export(editor_executable, project_path, preset_name, template_path, homework, export_preset_field_overrides, export_preset_options_overrides)


def _get_godot_version(project_path: Path) -> str:
	command = [sys.executable, str(GET_PROJECT_VERSION), str(project_path)]
	print("\n" + " ".join(command) + "\n")
	return subprocess.run(command, text=True, capture_output=True).stdout.strip()


def _get_godot_source(target_version: str) -> Path:
	command = [sys.executable, str(GET_GODOT_SOURCE), target_version]
	print("Getting godot source...")
	print("\n" + " ".join(command) + "\n")

	command_result = subprocess.run(
		command,
		text=True,
		capture_output=True
	)

	return Path(command_result.stdout.strip())


def _create_editor_executable(godot_source: Path) -> Path:
	command = [
		sys.executable,
		str(CREATE_EDITOR),
		str(godot_source)
	]
	print("Creating editor executable...")
	print("\n" + " ".join(command) + "\n")
	result = subprocess.run(command, text=True, capture_output=True)
	return Path(result.stdout.strip())


def _create_template(godot_source: Path, compile_options: list[str], homework: str) -> Path:
	""" Returns path to template. """
	compile_options_with_arg_names = [item for option in compile_options for item in ("--compile-option", option)]
	compile_command = [
		sys.executable,
		str(CREATE_TEMPLATE),
		str(godot_source),
		homework,
		*compile_options_with_arg_names,
	]

	print("Creating export template...")
	print("\n" + (" ".join(compile_command)).replace(homework, "[hidden]") + "\n")
	subprocess.run(compile_command)

	finder_command = [
		sys.executable,
		str(FIND_TEMPLATE),
		str(godot_source),
		*compile_options_with_arg_names
	]
	print("\n" + " ".join(finder_command) + "\n")
	template_path_finder_result = subprocess.run(
		finder_command,
		capture_output=True,
		text=True
	).stdout.strip()

	return Path(template_path_finder_result)


def _export(editor_executable: Path, project_path: Path, preset_name: str, template_path: Path, homework: str, export_preset_field_overrides: list[str] = [], export_preset_options_overrides:list[str] = []) -> None:
	# Back up export config
	backup_command = [sys.executable, str(EXPORT_BACKUP), str(project_path)]
	print("\n" + " ".join(backup_command) + "\n")
	subprocess.run(backup_command)

	# Inject template
	subprocess.run([
		sys.executable,
		str(EXPORT_MODIFIER),
		str(project_path),
		preset_name,
		"--preset-option", f"custom_template/release=\"{str(template_path)}\"",
		*[item for option in export_preset_field_overrides for item in ("--preset-field", option)],
		*[item for option in export_preset_options_overrides for item in ("--preset-option", option)]
	])

	# Export Project
	env = os.environ.copy()
	env["SCRIPT_AES256_ENCRYPTION_KEY"] = homework
	env["GODOT_SCRIPT_ENCRYPTION_KEY"] = homework
	export_command = [
			str(editor_executable),
			"--headless", "--export-release",
			"--path", str(project_path),
			preset_name,
		]
	print("Exporting project...")
	print("\n" + " ".join(export_command) + "\n")
	subprocess.run(export_command, env=env)

	# Restore export config
	restore_command = [sys.executable, str(EXPORT_BACKUP), str(project_path), "--restore"]
	print("\n" + " ".join(restore_command) + "\n")
	subprocess.run(restore_command)

	# Clear export config backup
	clear_command = [sys.executable, str(EXPORT_BACKUP), str(project_path), "--clear"]
	print("\n" + " ".join(clear_command) + "\n")
	subprocess.run(clear_command)


def _create_key() -> str:
	return secrets.token_hex(32)


def _preset_assignment(value: str) -> str:
	key, separator, _ = value.partition("=")
	if not separator or not key:
		raise argparse.ArgumentTypeError('preset fields and options must be in the form "x=y"')
	return value


def main() -> None:
	parser = argparse.ArgumentParser()
	parser.add_argument("project_path", type=Path)
	parser.add_argument("preset_name", type=str)
	parser.add_argument("--pause-before-export", action=argparse.BooleanOptionalAction, default=True)
	parser.add_argument(
		"--compile-option",
		action="append",
		type=_preset_assignment,
		default=[],
	)
	parser.add_argument(
		"--preset-field-override",
		action="append",
		type=_preset_assignment,
		default=[],
	)
	parser.add_argument(
		"--preset-option-override",
		action="append",
		type=_preset_assignment,
		default=[],
	)

	args = parser.parse_args()

	compile_and_export(
		args.project_path,
		args.preset_name,
		args.compile_option,
		args.preset_field_override,
		args.preset_option_override,
		pause_before_export=args.pause_before_export
	)


if __name__ == "__main__":
	main()
