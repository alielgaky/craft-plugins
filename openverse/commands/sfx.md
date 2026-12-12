---
description: Find openly licensed sound effects on Openverse and download the ones you pick, with credits
argument-hint: <what it should sound like> [any license] [up to N seconds]
---

Find sound effects for: $ARGUMENTS

Follow the `openverse-sfx` skill. In short:

1. Turn the request into a short English search query (Openverse indexes English titles and tags; translate if needed) and pick flags:
   - default: commercial-use-and-modification licenses only, clips up to 30 s.
   - "any license" → `--any-license`; a length like "under 2 seconds" → `--max-seconds 2`; "longer"/"ambience" → `--max-seconds 120` or `0`.
2. Run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/openverse.py" search "<query>" [flags]`.
3. Show the numbered list (title, length, license, preview/original, creator) and ask which ones to download. If nothing fits, try one reworded query before asking.
4. Download the chosen numbers with `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/openverse.py" download <n>... --dest sfx` (or the folder the user names), then report the saved paths and any CC BY / BY-SA credit obligation.
