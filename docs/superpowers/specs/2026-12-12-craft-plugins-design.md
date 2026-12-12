# craft-plugins design (2026-12-12)

## Intent
Help with video work in Claude Code: sound effects from Openverse, motion graphics in EffectCraft. Two separate plugins in one marketplace; each works alone.

## openverse
- Goal: `/sfx <description>` (or plain language) → numbered list → user picks → files in `sfx/` + `sfx/CREDITS.md`.
- Defaults: licenses that allow commercial use and modification (CC0, PDM, CC BY, CC BY-SA); clips ≤ 30 s; never overwrite; label MP3 previews vs originals; on throttling wait ≤ 60 s and retry once; optional OPENVERSE_CLIENT_ID/SECRET.
- Built as: one stdlib-only Python script plus a skill and a command (no MCP server: nothing to gain for two operations).
- Found while building: anonymous requests may ask for at most 20 results (more → 401); the audio `category=sound_effect` filter drops almost all Freesound results (category is mostly empty), so it is opt-in.
- Non-goals: audio editing/trimming; rich image search.

## effectcraft
- EffectCraft already ships an MCP server (`effectcraft-cli mcp`), so the plugin adds: a launcher that finds the CLI across platforms, a skill with good working habits (orient, ids, comp-time keys, contact-sheet check, truthful render results, agent folders), and `/ec-new`, `/ec-preview`, `/ec-render`.
- Approaches considered: (1) plugin registers the server + skill (chosen); (2) skill only, relying on the ArtCraft Launcher to register the server (doesn't work without the Launcher switch); (3) wrap the CLI's one-shot commands in scripts (loses live window editing and previews).
- Known overlap: with the Launcher switch on, tools appear twice; documented, the skill uses whichever exists.

## Verification
- openverse: live searches, downloads, duplicate naming, bad index, credits file, JSON output.
- effectcraft: launcher tested against a stand-in CLI (args, stdio relay, not-installed message). Not yet tested against a real EffectCraft build: building it here was not permitted.
- Both: `claude plugin validate`, installed from the local marketplace, components listed by `claude plugin details`.
