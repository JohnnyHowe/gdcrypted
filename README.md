# GDCrypted

Compile and export an encrypted Godot project in a single, simple command.

## Usage

### Setup

#### 1. Godot Export Preset

Like a regular Godot export, you'll need a preset made for it.

I should put a link here to the official docs, but honestly, if you're reading this you probably already know about presets and likely have them setup anyway.

#### 2. GDCrypted Configuration File

All the configuration for the compilation and exporting needs to be stored in a `json` file.\

This file contains information about how the project is compiled and exported.

Here's a minimum example:
(See [pipelines_example.jsonc](pipelines_example.jsonc) for extended example.)

```jsonc
{
    "pipelines": [
        {
            "name": "windows-release",
            "godot_version": "4.6",

            "editor": {
                "commands": [
                    "scons --quiet target=editor scu_build=yes"
                ]
            },

            "template": {
                "commands": [
                    "scons --quiet platform=windows target=template_release scu_build=yes arch=x86_64"
                ],
                "filename": "godot.windows.template_release.x86_64.exe"
            },

            "export": {
                "preset": "windows",
                "default_path": "../builds/windows/demo.exe",
                "clear_directory": true
            }
        }
    ]
}
```

#### 3. Run It!

```text
python -m gdcrypted <pipelines-json> <pipeline-name> <godot-project-path>
```
