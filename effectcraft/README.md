# effectcraft: motion graphics with Claude

Install: `/plugin marketplace add alielgaky/craft-plugins`, then `/plugin install effectcraft@craft-plugins`.

A Claude Code plugin that lets Claude build, preview and render animations in [EffectCraft](https://getartcraft.com/apps/effectcraft), the free, open-source motion-graphics app from ArtCraft. It connects to EffectCraft's own agent interface (`effectcraft-cli mcp`), so anything you can do in the app, Claude can do too.

```
/effectcraft:ec-new 5 second lower third: "Sara Ali", "Producer", blue accent, slides in from the left
/effectcraft:ec-preview Intro 12
/effectcraft:ec-render Intro prores-alpha
```

You can also just ask: "make the title bounce in", "add a glow to the logo", "render this as an MP4".

## What you get

- **Connection:** the plugin starts EffectCraft's agent server. It finds `effectcraft-cli` on your PATH, in the app bundle on macOS, or in the default install folders on Windows and Linux. To point it at a different copy, set `EFFECTCRAFT_CLI`.
- **Skill:** good working habits for Claude. It checks which folders it may use, works by layer ids, uses eased keyframes, looks at a contact sheet of frames before saying it's done, and reads the render results instead of assuming success.
- **Commands:**
  - `/effectcraft:ec-new` builds an animation from your description.
  - `/effectcraft:ec-preview` shows a contact sheet of frames and changes nothing.
  - `/effectcraft:ec-render` renders to mp4, prores, prores-alpha, webm, png, exr or gif.

## Requirements

- EffectCraft 0.26 or newer, installed. The CLI ships with the desktop app. On macOS it's also a separate `effectcraft-cli-…-macos-universal.zip` download.
- **macOS:** the app that ArtCraft Launcher 0.20 installs (EffectCraft 0.26) doesn't include `effectcraft-cli` yet. Install the separate CLI into `~/.local/bin`:
  ```bash
  curl -L -o /tmp/ec-cli.zip https://github.com/storytold/effectcraft/releases/download/v0.26.0/effectcraft-cli-0.26.0-macos-universal.zip && mkdir -p ~/.local/bin && unzip -o -j /tmp/ec-cli.zip '*effectcraft-cli' -d ~/.local/bin && chmod +x ~/.local/bin/effectcraft-cli && ~/.local/bin/effectcraft-cli --version
  ```
- Python 3, which is used only to find and start the CLI.
- **Windows:** if `python3` isn't on your PATH, skip the plugin's server and register the CLI directly:
  ```powershell
  claude mcp add effectcraft -- "$env:LOCALAPPDATA\Programs\ArtCraft\EffectCraft\effectcraft-cli.exe" mcp
  ```
  The skill and commands still work with that connection.

## Open window or headless?

When the ArtCraft Launcher's **Settings › AI agents › Let AI agents use Craft apps** switch is on, Claude works in your open EffectCraft window and you see every change live. When it's off, Claude works in a headless session with no window.

> If you turned that Launcher switch on, the Launcher has already added EffectCraft to Claude Code. You'll then see two sets of EffectCraft tools. They work the same way, and the skill uses whichever is there. If you'd rather have one set, disable this plugin's server with `/mcp`.

**Files:** EffectCraft only lets agents open and save files inside its agent folders. By default that's `Documents/ArtCraft/Agents/EffectCraft`, and you can change it in EffectCraft's Settings › AI Agents. Put footage and sound effects there, for example the files from the `openverse` plugin, and find your renders there. In a headless session with no agent folders set, Claude can't save at all. Set the folders, or add `--automation-write-root /some/folder` to the server's args.

## Notes

The skill is based on EffectCraft's own agent docs ([docs/agents.md](https://github.com/storytold/effectcraft/blob/main/docs/agents.md), [docs/mcp.md](https://github.com/storytold/effectcraft/blob/main/docs/mcp.md)). EffectCraft is developed quickly, so if a command name changes, Claude can still find the current ones with `list_commands`.
