import argparse
import os
from pathlib import Path
import subprocess
from .find_template import find_template


def create_template(godot_source: Path, compile_options: dict[str, str], encryption_key: str) -> Path:
	_assert_compile_options_contain_required(compile_options)
	_assert_encryption_key_valid(encryption_key)

	command = [
		"scons",
		*[f"{key}={value}" for key, value in compile_options.items()]
	]

	env = os.environ.copy()
	env["SCRIPT_AES256_ENCRYPTION_KEY"] = encryption_key

	print(f"Building from {str(godot_source.resolve())} with command:")
	print(f"\033[1m{" ".join(command)}\033[0m")

	subprocess.run(
		command,
		cwd=godot_source.resolve(),
		env=env,
		check=True
	)

	return find_template(godot_source, compile_options).resolve()


def _assert_compile_options_contain_required(compile_options: dict[str, str]) -> None:
	required = [
		"platform",
		"target",
	]
	for key in compile_options.keys():
		if key in required:
			required.remove(key)

	if len(required) > 0:
		raise Exception(f"Not all required compile options present! Missing: {", ".join(required)}")


def _assert_encryption_key_valid(key: str) -> None:
	if not len(key) == 64:
		raise Exception("encryption_key must be a 64 character hex string!")



def main() -> None:
	parser = argparse.ArgumentParser()
	parser.add_argument("godot_source", type=Path)
	parser.add_argument("encryption_key", type=str)

	parser.add_argument(
		"--compile-option",
		action="append",
		type=str,
		default=[]
	)

	args = parser.parse_args()
	create_template(args.godot_source, args.compile_option, args.encryption_key)


if __name__ == "__main__":
	main()
