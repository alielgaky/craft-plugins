---
name: openverse-sfx
description: Find and download openly licensed sound effects (and images) from Openverse with attribution. Use when the user wants a sound effect, SFX, foley, whoosh, ambience or other free/Creative Commons audio for a video or project, or asks to search Openverse.
---

# Openverse sound effects

Openverse (openverse.org) indexes openly licensed audio and images, mostly from Freesound for sound effects. The helper script uses only the Python standard library:

```
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/openverse.py" search "<query>" [--max-seconds 30] [--count 8] [--any-license] [--category sound_effect|music] [--images] [--json]
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/openverse.py" download <n> [<n>...] [--dest sfx]
```

`download` takes the numbers from the most recent `search`, so always download right after the search the user picked from.

## Workflow

1. **Query.** Short English keywords work best ("door slam wood", "whoosh fast", "crowd cheer"). Translate non-English requests. Leave out words like "sound effect".
2. **Defaults.** Only licenses that allow commercial use and modification (CC0, Public Domain Mark, CC BY, CC BY-SA), and clips up to 30 seconds. Use `--any-license` only when the user asks; then warn plainly about NC (no commercial use) and ND (no modifications, which rules out editing into a video).
3. **Show results** as the numbered list the script prints, and ask which to download. Don't download without the user's pick, unless they said to just grab the best one.
4. **Download** into `sfx/` in the current project unless the user names another folder. The script never overwrites: it adds `-2`, `-3`… and appends each file to `sfx/CREDITS.md`.
5. **Report** the saved paths. For CC BY / BY-SA files, tell the user the credit (already in CREDITS.md) has to appear with the published video, e.g. in its description. CC0 needs no credit.

## Things to know

- Most Freesound results are **128 kbps MP3 previews** (marked `preview`). If the user needs the original WAV/AIFF, give them the source page link; downloading originals there needs a Freesound account.
- **Rate limits.** Anonymous use is throttled. The script waits and retries once for waits up to 60 s, then stops with a message. Don't loop retries. If the user searches a lot, point them to the README to set `OPENVERSE_CLIENT_ID` and `OPENVERSE_CLIENT_SECRET`.
- Many sound effects have no category, so don't add `--category sound_effect` unless results are full of music.
- `--images` searches images instead (width × height is shown in place of duration). The same license defaults and credits apply.
