python common/compile_and_export.py \
	"/home/jon/Projects/dwarfhold/auto-build/godot/" \
	"linux-release" \
	--no-pause-before-export \
	--compile-option platform=linux \
	--compile-option target=template_release \
	--compile-option scu_build=yes \
	--compile-option arch=x86_64 \
	--preset-field-override export_path=\"/home/jon/Documents/DwarfHold/demo.x86_64\"
