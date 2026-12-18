# gdcrypted

Compile and export an encrypted Godot project.

## Usage

Install Python 3.10 or later, Git, SCons, and the [Godot build dependencies](https://docs.godotengine.org/en/4.4/contributing/development/compiling/index.html).

From the repository root, run a named pipeline with a Godot project directory:

```bash
python3 -m gdcrypted pipelines_example.jsonc "Linux Release" /path/to/project
```

From any working directory, point Python at the launcher. No package installation or
`PYTHONPATH` setting is required.

```bash
python3 /path/to/gdcrypted/main.py /path/to/gdcrypted/pipelines_example.jsonc "Linux Release" ./project
```

The Godot checkout is always in `~godot-source/` beside `main.py` in this repository.
Relative configuration and project paths start at the current working directory.

## Console logging

By default, gdcrypted writes progress, the export destination and elapsed time to stderr.

- `-q` or `--quiet` shows only warnings and errors.
- `-v` or `--verbose` adds build commands, resolved paths and preset changes.
- `--no_color` disables colors. Redirecting stderr or setting `NO_COLOR` also disables colors.

These flags affect gdcrypted only. Configure Git, SCons and Godot output separately.

## Pipeline configuration

[`pipelines_example.jsonc`](pipelines_example.jsonc) groups named configurations in a
`pipelines` array. Each pipeline specifies `name`, `godot_version` and three stages.
The loader also accepts older top-level arrays and flat pipeline entries.

- `editor.commands` builds the editor for the host machine.
- `template.commands` builds the encrypted release template named by `template.filename`.
- `export` selects the preset, output path, additional arguments and cleanup behavior.

The pipeline's `export.preset` must match a preset in the project's
`export_presets.cfg`. To override the output file:

```bash
python3 -m gdcrypted pipelines_example.jsonc "Linux Release" /path/to/project --export_path ./dist/demo.x86_64
```

Relative `--export_path` paths start at the current working directory. Omit the flag to use
`export.default_path`, relative to the project directory. The editor and template
commands run in the Godot source directory. Use only trusted pipeline files.

The runner loads `template.filename` from Godot's `bin/` directory and temporarily enables
PCK encryption in the named release preset. Set the preset's encryption include and
exclude filters in Godot to select the files to encrypt.

### Export commands

Use optional command lists in the pipeline’s `export` section, for example

```json
"pre_commands": ["python3 scripts/prepare.py"],
"post_commands": ["python3 scripts/package.py"]
```

Both lists run in order from the project root. Scripts can read the absolute output
filename from the `GDCRYPTED_EXPORT_PATH` environment variable, including any
`--export_path` override. Commands run without a shell.

Pre-export commands run after the template build and before any output cleanup.
Post-export commands run only after a successful export and preset restoration.
A failed command stops the pipeline.

### Godot export arguments

The example sets `export.extra_args` to `["--quiet", "--no-header"]` to suppress
Godot's normal output while keeping errors and gdcrypted progress messages visible.
Omit the field for Godot's default logging. Pass each argument separately, for
example `["--log-file", "/tmp/export log.txt"]`. gdcrypted supplies `--headless`,
`--path` and the export mode. Argument separators (`--` and `++`) are reserved.

### Clearing old exports

Set `export.clear_directory` to `true` to clear the default export directory before
exporting. Cleanup accepts regular files with an
[allowed extension or exact filename](gdcrypted/export/clear_export_directory.py),
including `.DS_Store` and `crashpad_handler`. It also removes entire macOS `.app`
directories containing a regular `Contents/Info.plist` file. Any other top-level
directory, unexpected file or top-level link stops cleanup before deletion.
**Unrelated files and app bundles that match these rules are also deleted.**
Use a dedicated output directory.

The default is `false`. Supplying `--export_path`
disables the pipeline setting. Pass `--clear_export_directory` explicitly to clear
an override destination. Clearing happens immediately before Godot runs, so an
export failure after that point will not restore previous files.
