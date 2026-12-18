from dataclasses import dataclass, field
from typing import Any


RESERVED_EXPORT_ARGS = {
	"--headless", "--path", "--export", "--export-release", "--export-debug",
	"--export-pack", "--export-patch", "--", "++",
}


@dataclass
class EditorConfig:
	commands: list[str]


@dataclass
class TemplateConfig:
	commands: list[str]
	filename: str


@dataclass
class ExportConfig:
	preset: str
	default_path: str
	extra_args: list[str] = field(default_factory=list)
	clear_directory: bool = False
	pre_commands: list[str] = field(default_factory=list)
	post_commands: list[str] = field(default_factory=list)


@dataclass
class Pipeline:
	"""One named editor build, template build and release export."""

	name: str
	godot_version: str
	editor: EditorConfig
	template: TemplateConfig
	export: ExportConfig

	def __str__(self) -> str:
		return f"{self.name} (Godot {self.godot_version})"

	@classmethod
	def from_dict(cls, entry: dict[str, Any]) -> "Pipeline":
		export = entry["export"]
		clear = export.get("clear_directory", False)
		if not isinstance(clear, bool):
			raise ValueError("export.clear_directory must be a JSON boolean")

		for key in ("pre_commands", "post_commands"):
			commands = export.get(key, [])
			if not isinstance(commands, list) or not all(isinstance(c, str) and c.strip() for c in commands):
				raise ValueError(f"export.{key} must be a list of non-empty strings")

		extra_args = export.get("extra_args", [])
		if not isinstance(extra_args, list) or not all(isinstance(arg, str) for arg in extra_args):
			raise ValueError("export.extra_args must be a list of strings")
		for arg in extra_args:
			if arg.partition("=")[0] in RESERVED_EXPORT_ARGS:
				raise ValueError(f"Reserved argument in export.extra_args: {arg}")

		return cls(
			name=entry["name"],
			godot_version=entry["godot_version"],
			editor=EditorConfig(commands=entry["editor"]["commands"]),
			template=TemplateConfig(
				commands=entry["template"]["commands"],
				filename=entry["template"]["filename"],
			),
			export=ExportConfig(
				preset=export["preset"],
				default_path=export["default_path"],
				extra_args=extra_args,
				clear_directory=clear,
				pre_commands=export.get("pre_commands", []),
				post_commands=export.get("post_commands", []),
			),
		)
