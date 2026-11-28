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
	template_path = _create_template(godot_source, compile_options, homework)

	if pause_before_export:
		input("Ready to export. Press Enter to continue...")

	_export(project_path, preset_name, template_path, homework, export_preset_field_overrides, export_preset_options_overrides)


def _get_godot_version(project_path: Path) -> str:
	command = [sys.executable, GET_PROJECT_VERSION, str(project_path)]
	return subprocess.run(command, text=True, capture_output=True).stdout.strip()


def _get_godot_source(target_version: str) -> Path:
	command_result = subprocess.run(
		[
			sys.executable,
			GET_GODOT_SOURCE,
			target_version,
		],
		text=True,
		capture_output=True
	).stdout

	return Path(command_result.strip())


def _create_template(godot_source: Path, compile_options: list[str], homework: str) -> Path:
	""" Returns path to template. """
	compile_options_with_arg_names = [item for option in compile_options for item in ("--compile-option", option)]

	subprocess.run(
		[
			sys.executable,
			CREATE_TEMPLATE,
			str(godot_source),
			homework,
			*compile_options_with_arg_names,
		]
	)

	template_path_finder_result = subprocess.run(
		[sys.executable, FIND_TEMPLATE, str(godot_source), *compile_options_with_arg_names],
		capture_output=True,
		text=True
	).stdout.strip()

	return Path(template_path_finder_result)


def _export(project_path: Path, preset_name: str, template_path: Path, homework: str, export_preset_field_overrides: list[str] = [], export_preset_options_overrides:list[str] = []) -> None:
	# Back up export config
	subprocess.run([sys.executable, EXPORT_BACKUP, str(project_path)])

	# Inject template
	subprocess.run([
		sys.executable, EXPORT_MODIFIER,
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
	subprocess.run(
		[
			"godot",
			"--headless", "--export-release",
			"--path", str(project_path),
			preset_name,
		],
		env=env,
		check=True
	)

	# Restore export config
	subprocess.run([sys.executable, EXPORT_BACKUP, str(project_path), "--restore"])

	# Clear export config backup
	subprocess.run([sys.executable, EXPORT_BACKUP, str(project_path), "--clear"])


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
