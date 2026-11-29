#!/usr/bin/env bash

if command -v python3 >/dev/null 2>&1; then
	python_cmd=python3
else
	python_cmd=python
fi

"$python_cmd" src/compile_and_export.py \
	"../dwarfhold/godot/" \
	"windows-release" \
	--no-pause-before-export \
	--compile-option platform=windows \
	--compile-option arch=x86_64 \
	--compile-option target=template_release \
	--compile-option scu_build=yes \
	--compile-option d3d12=no \
	--preset-field-override export_path=\"/Users/jon/Projects/dwarfhold-builds/windows/demo.exe\"
