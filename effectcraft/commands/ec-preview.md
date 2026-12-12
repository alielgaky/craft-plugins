---
description: Show a contact sheet of frames from the current EffectCraft composition
argument-hint: [comp name] [number of frames or specific times]
---

Show a preview of EffectCraft composition: $ARGUMENTS

Use the `effectcraft` skill. With no comp named, use the active one (`get_state`). Read its duration from `get_comp`, then call `render_preview` with `times` spread evenly across it (8 frames unless the user asked for a number or specific times), `labels: true`. Show the sheet and say in a line or two what happens over time. Change nothing.
