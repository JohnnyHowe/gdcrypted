import argparse
import configparser
import io
import json
from pathlib import Path
import re
from typing import Any


def export_preset_modifier(
	godot_project: Path,
	preset_name: str,
	preset_options: dict[str, Any],
	preset_fields: dict[str, Any],
) -> None:
	if not preset_options and not preset_fields:
		return

	path = _get_export_preset_path(godot_project)
	config = _CasePreservingConfigParser(interpolation=None)
	config.read_string(_mask_multiline_strings(path.read_text(encoding="utf-8")), source=str(path))

	preset_section = _get_preset_section(config, preset_name)
	options_section = f"{preset_section}.options"
	if preset_options and not config.has_section(options_section):
		raise ValueError(f"Options section not found: {options_section}")

	for key, value in preset_fields.items():
		config.set(preset_section, key, _preset_value_text(value))

	for key, value in preset_options.items():
		config.set(options_section, key, _preset_value_text(value))

	output = io.StringIO()
	config.write(output, space_around_delimiters=False)
	path.write_text(output.getvalue().replace("\x00", "\n"), encoding="utf-8")


def _preset_value_text(value: Any) -> str:
	return value if isinstance(value, str) else json.dumps(value, default=str)


def _get_export_preset_path(godot_project: Path) -> Path:
	return godot_project / "export_presets.cfg"


def _get_preset_section(config: configparser.ConfigParser, preset_name: str) -> str:
	preset_section = next(
		(
			section
			for section in config.sections()
			if re.fullmatch(r"preset\.\d+", section)
			and json.loads(config.get(section, "name")) == preset_name
		),
		None,
	)
	if preset_section is None:
		raise ValueError(f"Export preset not found: {preset_name}")
	return preset_section


class _CasePreservingConfigParser(configparser.ConfigParser):
	"""Preserve Godot option names when reading and writing export presets."""

	def optionxform(self, optionstr: str) -> str:
		return optionstr


def _mask_multiline_strings(contents: str) -> str:
	"""Replace newlines inside quoted values with markers that configparser can read."""
	if "\x00" in contents:
		raise ValueError("Export preset file contains a NUL character")

	result = []
	in_string = False
	escaped = False
	for character in contents:
		if in_string and character == "\n":
			result.append("\x00")
		elif character == '"' and not escaped:
			in_string = not in_string
			result.append(character)
		else:
			result.append(character)

		if in_string and character == "\\" and not escaped:
			escaped = True
		else:
			escaped = False

	return "".join(result)


def _preset_assignment(value: str) -> tuple[str, str]:
	key, separator, assignment_value = value.partition("=")
	if not separator or not key:
		raise argparse.ArgumentTypeError('preset fields and options must be in the form "x=y"')
	return key, assignment_value


def _parse_args() -> argparse.Namespace:
	parser = argparse.ArgumentParser()
	parser.add_argument("godot_project", type=Path)
	parser.add_argument("preset_name", type=str)
	parser.add_argument(
		"--preset-field",
		action="append",
		type=_preset_assignment,
		default=[],
	)
	parser.add_argument(
		"--preset-option",
		action="append",
		type=_preset_assignment,
		default=[],
	)
	return parser.parse_args()


if __name__ == "__main__":
	args = _parse_args()
	export_preset_modifier(
		args.godot_project,
		args.preset_name,
		dict(args.preset_option),
		preset_fields=dict(args.preset_field),
	)
