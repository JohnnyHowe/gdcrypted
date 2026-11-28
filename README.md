# Overview

Easily compile and export **encrypted** Godot projects.

## Usage

Run `src/compile_and_export.py`

```bash
$ python3 src/compile_and_export.py --help
usage: compile_and_export.py [-h] [--pause-before-export | --no-pause-before-export] [--compile-option COMPILE_OPTION]
                             [--preset-field-override PRESET_FIELD_OVERRIDE] [--preset-option-override PRESET_OPTION_OVERRIDE]
                             project_path preset_name

positional arguments:
  project_path
  preset_name

options:
  -h, --help            show this help message and exit
  --pause-before-export, --no-pause-before-export
  --compile-option COMPILE_OPTION
  --preset-field-override PRESET_FIELD_OVERRIDE
  --preset-option-override PRESET_OPTION_OVERRIDE
```

If your system provides Python 3 as `python` instead, use that command. The scripts use the same interpreter for their subprocesses.

## Setup

You will need to have other things installed.
Check out the offical Godot docs on compiling.

https://docs.godotengine.org/en/4.4/contributing/development/compiling/index.html

Or, just try and it should say what you're missing.

### What Jon did to get Windows builds working on Linux

```bash
sudo dnf install mingw64-gcc-c++ mingw64-winpthreads-static
```

With godot source as cwd

```bash
python3 misc/scripts/install_d3d12_sdk_windows.py
```
