---
name: effectcraft
description: Build, edit, preview and render motion graphics in EffectCraft (compositions, layers, keyframes, effects, text, render queue) through the EffectCraft MCP tools. Use when the user wants an animation, title, lower third, logo reveal, kinetic type, transition or other motion graphic made or changed in EffectCraft, or wants an EffectCraft project rendered.
---

# EffectCraft

EffectCraft is a native motion-graphics compositor. Every action in it is an engine command with a stable id and JSON params, and the MCP server exposes them. The tools may come from this plugin's `effectcraft` server or from the ArtCraft Launcher's own registration. Use whichever EffectCraft tools are available, and don't set up a second connection.

If no EffectCraft tools are available, tell the user to install EffectCraft (https://getartcraft.com/apps/effectcraft) or set `EFFECTCRAFT_CLI`, and stop. Don't fake results.

## Orient first

1. `get_state`: shows the version, the active comp, and whether this is the open window or a headless session.
2. `agent_folders`: shows where you may read and write files. Every file path you pass must be absolute and inside these folders. Outside them, opens and saves are refused and footage shows as missing. Only the user can change these folders (Launcher › Settings › AI agents, or EffectCraft › Settings › AI Agents).
3. `get_project`, then `get_comp {}`: keep the returned **ids**. Names can repeat, and `#n` indexes shift when layers are added.

## Build

- Find commands with `list_commands {"filter": "..."}` and check params with `describe_command` before you guess. Unknown keys are rejected with the list of accepted ones.
- New comp: `execute_command comp.new {name, width, height, frameRate, duration}`. Layers: `layer.newText`, `layer.newSolid`, `layer.newShape`, `layer.newNull`… Footage, including audio: `file.import {path}` from inside the read folder, then add it to the comp.
- Animate with `add_keyframe {layer, path, keys:[{time, value}], interpolation: "easyEase"|"linear"|"bezier"|"hold", timeBase: "comp"}`. Always pass `timeBase: "comp"` when you think in comp seconds. Without it, times are layer time.
- Effects: `list_effects {filter}` → `add_effect {layer, effect, values}` (one undo step). Fonts: `list_fonts {query}`.
- Property paths come from `get_layer` (`transform/position`, `transform/opacity`, `effects/#1/blurriness`). Popup (enum) properties take the zero-based `value` from their `options`.
- Several related edits: `batch {steps, label}` makes one atomic undo step and lets later steps use `"$1.layer"` references.
- Expressions (JavaScript, After Effects style) go in `set_property {expression}`. `run_script` is refused in confined sessions, so prefer engine commands.

## Check your work, always

After building or changing motion, look at it: `render_preview {times: [..], columns}` gives a labelled contact sheet of several moments, for example the start, the key beats and the end. Fix what looks wrong (clipping, text off-frame, wrong timing) before reporting. Describe what you checked and show the sheet.

## Save and render

- Headless work lives in memory until you `save_project {path}` to an absolute `.ecproj` path inside the write folder. Save before rendering: queued renders need a saved project.
- Render: `execute_command renderQueue.add {comp, format, output}` (format `h264`, `prores` with `channels: "rgba"` and `proresProfile: 4444` for alpha, `webm`, `png`/`exr` sequences with `name_[#####].png`, `gif`), then `renderQueue.render {"wait": true}`. `renderQueue.formats` lists what this build supports.
- Read the per-item results. A reply with `isError` or `failed > 0` means at least one item didn't render. Report it, and never claim success from the call returning. Missing footage fails the item on purpose; fix the footage rather than passing `allowMissing`.
- Output paths must differ from the project and source footage files, and two items may not write the same file.

## Connection hiccups

If a call fails with an unknown outcome (the connection dropped mid-edit), inspect the project (`get_comp`) before retrying, because the edit may already be applied.
