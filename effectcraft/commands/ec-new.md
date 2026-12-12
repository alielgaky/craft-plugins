---
description: Describe an animation and have Claude build it in EffectCraft, then show a preview
argument-hint: <what the animation should be, e.g. "5s lower third, name Sara Ali, title Producer, blue accent">
---

Build this motion graphic in EffectCraft: $ARGUMENTS

Use the `effectcraft` skill. Orient first (`get_state`, `agent_folders`, `get_project`). If the request leaves the size, length or frame rate open, use 1920×1080, 30 fps and a sensible length, and say so. Build it in a new composition with clear layer names and eased keyframes. Then render a contact sheet with `render_preview` at about six moments, fix anything that looks wrong, and save the project into the write folder. Finish with a short summary: the comp name, its layers and timing, the saved path, and the contact sheet.
