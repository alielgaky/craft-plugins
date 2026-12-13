# openverse: sound effects for your videos

Install: `/plugin marketplace add alielgaky/craft-plugins`, then `/plugin install openverse@craft-plugins`.

A Claude Code plugin that finds openly licensed sound effects on [Openverse](https://openverse.org), downloads the ones you pick, and keeps a `CREDITS.md` so attribution is ready when you publish.

```
/openverse:sfx door slam, wooden
/openverse:sfx whoosh under 2 seconds
/openverse:sfx rain ambience longer
```

You can also just ask in plain words ("find me a camera shutter sound"). Claude shows a numbered list with each clip's length, license, quality and creator. You say which ones you want, and they're saved to `sfx/` in your project.

## Defaults

- **Licenses:** only CC0, Public Domain, CC BY and CC BY-SA, which all allow commercial use and editing. Say "any license" to include NC/ND ones for a single search.
- **Length:** clips up to 30 seconds unless you ask for longer.
- **Files:** saved with readable names like `door-slammed_cc0.mp3`. An existing file is never overwritten.
- **Credits:** every download is added to `sfx/CREDITS.md`. CC BY / BY-SA files need that credit shown with your video, for example in its description.
- **Quality:** most Freesound results are 128 kbps MP3 previews, and the list marks them `preview`. For the original WAV, open the source page link and download it there (this needs a free Freesound account).

## Requirements

Python 3.8 or newer. No packages to install.

## Rate limits and an optional API key

Openverse throttles anonymous searches. When that happens, the plugin waits up to a minute and retries once. If you search a lot, register a free key:

```bash
curl -X POST https://api.openverse.org/v1/auth_tokens/register/ \
  -H 'Content-Type: application/json' \
  -d '{"name":"my-sfx-plugin","description":"Personal sound-effect search","email":"you@example.com"}'
```

Confirm the email Openverse sends you. Then put the returned `client_id` and `client_secret` in your environment, for example in `~/.claude/settings.json` under `"env"`:

```json
{ "env": { "OPENVERSE_CLIENT_ID": "…", "OPENVERSE_CLIENT_SECRET": "…" } }
```

## Using the script directly

```bash
python3 scripts/openverse.py search "door slam" --max-seconds 5
python3 scripts/openverse.py download 1 3 --dest sfx
python3 scripts/openverse.py search "sunset" --images
```

Openverse content is provided by its creators under the licenses shown. Always check the license on the source page before you publish.
