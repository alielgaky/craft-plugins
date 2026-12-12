---
description: Render an EffectCraft composition to video or an image sequence
argument-hint: [comp] [format: mp4 | prores | prores-alpha | webm | png | exr | gif] [output path]
---

Render from EffectCraft: $ARGUMENTS

Use the `effectcraft` skill. Map the format: mp4 → `h264`; prores-alpha → `prores` with `channels: "rgba"` and `proresProfile: 4444`; png/exr → an image sequence with `name_[#####].ext`. Default to `h264` and the active comp. Check `renderQueue.formats` if the user asks for something else. The output must be an absolute path inside the write folder from `agent_folders` (default: `<write folder>/renders/<comp>.<ext>`, numbered if it already exists). Save the project first if it is unsaved. Then `renderQueue.add` and `renderQueue.render {"wait": true}`. Report each item's result truthfully. If any failed, say why and what to fix.
