python common/compile_and_export.py \
	"/home/jon/Projects/dwarfhold/auto-build/godot/" \
	"windows-release" \
	--no-pause-before-export \
	--compile-option target=template_release \
	--compile-option scu_build=yes \
	--compile-option arch=x86_64 \
	--preset-field-override export_path=\"/home/jon/Documents/DwarfHold/windows/demo.exe\"
