#!/usr/bin/env bash

if command -v python3 >/dev/null 2>&1; then
	python_cmd=python3
else
	python_cmd=python
fi

"$python_cmd" -m src.compile_and_export \
	"/home/jon/Projects/dwarfhold/auto-build/godot/" \
	"linux-release" \
	--no-pause-before-export \
	--compile-option platform=linux \
	--compile-option target=template_release \
	--compile-option scu_build=yes \
	--compile-option arch=x86_64 \
	--preset-field-override export_path=\"/home/jon/Documents/DwarfHold/linux/demo.x86_64\"
