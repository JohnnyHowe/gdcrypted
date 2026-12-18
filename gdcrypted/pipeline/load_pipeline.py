import json
from pathlib import Path
import re
from typing import Union

from .pipeline import Pipeline


# Match quoted strings first so comment markers inside commands stay intact.
_JSONC_TOKEN = re.compile(r'"(?:[^"\\]|\\.)*"|//[^\r\n]*|/\*.*?\*/', re.DOTALL)


def load_pipeline(filepath: Union[str, Path], name: str) -> Pipeline:
	"""Load the first pipeline whose name matches exactly."""
	source = Path(filepath).read_text(encoding="utf-8")
	data = _JSONC_TOKEN.sub(
		lambda match: match[0] if match[0].startswith('"') else " ",
		source,
	)
	config = json.loads(data)
	entries = config.get("pipelines") if isinstance(config, dict) else config
	if not isinstance(entries, list):
		raise ValueError(f"Expected a list of pipelines in {filepath}")

	for entry in entries:
		if entry["name"] == name:
			if "godot-version" in entry:
				entry = _convert_flat_pipeline(entry)
			return Pipeline.from_dict(entry)

	raise ValueError(f"Pipeline {name!r} not found in {filepath}")


def _convert_flat_pipeline(entry: dict) -> dict:
	"""Translate the original flat JSON fields into stage configurations."""
	return {
		"name": entry["name"],
		"godot_version": entry["godot-version"],
		"editor": {"commands": entry["editor_compile_commands"]},
		"template": {
			"commands": entry["template_compile_commands"],
			"filename": entry["template_name"],
		},
		"export": {
			"pre_commands": entry.get("pre_export_commands", []),
			"post_commands": entry.get("post_export_commands", []),
			"preset": entry["export_preset_name"],
			"default_path": entry["default_export_path"],
			"extra_args": entry.get("export_extra_args", []),
			"clear_directory": entry.get("clear_export_directory", False),
		},
	}
