# gdcrypted

Compile and export an encrypted Godot project.

## Usage

Install Python 3, Git, SCons, and the [Godot build dependencies](https://docs.godotengine.org/en/4.4/contributing/development/compiling/index.html). From this repository's root, run:

```bash
python3 -m src.compile_and_export /path/to/project PRESET_NAME \
  --compile-option platform=linux \
  --compile-option target=template_release
```

`PRESET_NAME` must match a preset in the project's `export_presets.cfg`. Use `--help` to see optional flags, including `key=value` preset overrides.
