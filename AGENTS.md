# Repository Guidelines

## Project Structure & Module Organization

This repository contains Blender Python automation scripts at the root:

- `batch_fbx_to_glb.py` — UI-driven batch FBX import, operator application, and GLB export.
- `actions_to_nla.py` and `clean_nla_names.py` — armature animation/NLA utilities.
- `setup_material_addon.py` and `setup_material_glb.py` — material setup operators.
- `render_icons/` — the multi-file Blender add-on package; `render_icons.zip` is its distributable archive.

There are currently no dedicated test or documentation directories. Keep new reusable Blender modules in a clearly named package or at the root only when they are standalone tools.

## Build, Test, and Development Commands

Blender is the runtime; there is no project build step. Run a script headlessly with:

```text
blender --background --python batch_fbx_to_glb.py
```

For interactive add-on development, install the relevant `.py` file or `render_icons.zip` through Blender’s Preferences > Add-ons, then enable it and inspect the indicated sidebar tab. Use Blender’s supported version for the script (`3.0+` for most tools and `3.6+` for batch export). Validate changes by opening a representative `.blend` file and exercising both success and invalid-selection paths.

## Coding Style & Naming Conventions

Use Python with four-space indentation, standard-library imports before `bpy` imports, and descriptive docstrings for operators and helpers. Follow Blender naming conventions: operator classes use `<DOMAIN>_OT_<action>`, panels use `<DOMAIN>_PT_<name>`, and `bl_idname` values use lowercase dotted names such as `material.setup_material_glb`. Preserve explicit `register()`/`unregister()` functions and guard direct execution with `if __name__ == "__main__":`.

## Testing Guidelines

No automated framework or coverage threshold is configured. Perform manual smoke tests inside Blender, including empty selection, missing files, invalid operator IDs, and a normal export/conversion run. Confirm the Blender UI reports useful errors and that generated GLB files open successfully.

## Commit & Pull Request Guidelines

Existing commits are short and imperative (for example, `adds scripts`). Keep commits focused and use concise action-oriented subjects. Pull requests should describe the affected Blender version, scripts or add-ons changed, manual verification performed, and any behavior or file-format compatibility impact. Include screenshots or a short recording for UI changes and sample input/output details for import/export changes.

## Security & Configuration Tips

Treat input paths and Blender files as untrusted. Review batch paths and operator IDs before running, and avoid committing proprietary `.blend`, FBX, GLB, or texture assets. Do not enable arbitrary presets or execute unknown Blender Python code without inspection.
