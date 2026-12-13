# craft-plugins

Two independent Claude Code plugins for video work. Install either one, or both.

| Plugin | What it does |
|---|---|
| [`openverse`](openverse/) | `/openverse:sfx`: find openly licensed sound effects on Openverse, download the ones you pick, and keep a `CREDITS.md`. |
| [`effectcraft`](effectcraft/) | `/effectcraft:ec-new`, `/effectcraft:ec-preview`, `/effectcraft:ec-render`: Claude builds, checks and renders motion graphics in EffectCraft. |

## Install

In Claude Code:

```
/plugin marketplace add alielgaky/craft-plugins
/plugin install openverse@craft-plugins
/plugin install effectcraft@craft-plugins
```

To try a plugin without installing it: `claude --plugin-dir /path/to/craft-plugins/openverse`.

Design notes are in [docs/superpowers/specs](docs/superpowers/specs/).
