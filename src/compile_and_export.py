"""
Does the full thing!
"""

import argparse
import os
from pathlib import Path
import secrets
import subprocess
from typing import Any

from .compiling.create_editor import create_editor
from .compiling.create_template import create_template
from .exporting import export_preset_backup
from .exporting.export_preset_modifier import export_preset_modifier
from .get_project_version import get_project_version
from .godot_cloning.get_source import get_source


class Main:

	def __init__(
		self,
		project_path: Path,
		preset_name: str,
		compile_options: dict[str, Any],
		export_preset_field_overrides: dict[str, Any],
		export_preset_options_overrides: dict[str, Any],
	) -> None:
		self.project_path = project_path
		self.preset_name = preset_name

		self.compile_options = compile_options
		self.export_preset_field_overrides = export_preset_field_overrides
		self.export_preset_options_overrides = export_preset_options_overrides

	def run(self, pause_before_export: bool = True) -> None:
		self.godot_version = get_project_version(self.project_path)

		print("\033[1mGetting Godot Source...\033[0m")
		self.godot_source = get_source(self.godot_version)
		print("\033[1mCreating Editor Executable...\033[0m")
		self.editor_executable = create_editor(self.godot_source)

		secret = self._create_key()
		print("\033[1mCreating Export Template...\033[0m")
		self.template_path = create_template(self.godot_source, self.compile_options, secret)

		if pause_before_export:
			input("Ready to export. Press Enter to continue...")

		print("\033[1mExporting...\033[0m")
		self._export(secret)

	def _create_key(self) -> str:
		return secrets.token_hex(32)

	def _export(self, secret: str) -> None:
		export_preset_backup.backup(self.project_path)

		try:
			# Inject template
			export_preset_modifier(
				self.project_path,
				self.preset_name,
				self.export_preset_options_overrides | {"custom_template/release": self.template_path},
				preset_fields=self.export_preset_field_overrides,
			)

			# Export Project
			env = os.environ.copy()
			env["SCRIPT_AES256_ENCRYPTION_KEY"] = secret
			env["GODOT_SCRIPT_ENCRYPTION_KEY"] = secret
			export_command = [
				str(self.editor_executable),
				"--headless", "--export-release",
				"--path", str(self.project_path),
				self.preset_name,
			]
			print("Exporting project...")
			print("\n" + " ".join(export_command) + "\n")
			subprocess.run(export_command, env=env, check=True)

		finally:
			try:
				export_preset_backup.restore(self.project_path)
			finally:
				export_preset_backup.clear(self.project_path)


def _preset_assignment(value: str) -> str:
	key, separator, _ = value.partition("=")
	if not separator or not key:
		raise argparse.ArgumentTypeError('preset fields and options must be in the form "x=y"')
	return value


def _arg_assignments_to_dict(args: list[str]) -> dict[str, Any]:
	result = {}
	for arg in args:
		parts = arg.split("=")
		if not len(parts) == 2:
			raise Exception('Assignment argument must be in form "x=y"')
		else:
			result[parts[0]] = parts[1]
	return result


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

	Main(
		args.project_path,
		args.preset_name,
		_arg_assignments_to_dict(args.compile_option),
		_arg_assignments_to_dict(args.preset_field_override),
		_arg_assignments_to_dict(args.preset_option_override),
	).run(
		args.pause_before_export
	)


if __name__ == "__main__":
	main()
