#!/usr/bin/env python3
"""Start EffectCraft's own MCP server (`effectcraft-cli mcp`) for Claude Code.

Finds effectcraft-cli, then replaces this process with it so stdio passes straight through.
Extra arguments are forwarded (e.g. --headless, --autosave, --automation-write-root DIR).

Lookup order: $EFFECTCRAFT_CLI, PATH, then the default install locations of the
EffectCraft / ArtCraft packages on macOS, Windows and Linux.
"""
import glob
import os
import shutil
import subprocess
import sys


def candidates():
    home = os.path.expanduser("~")
    local = os.environ.get("LOCALAPPDATA", os.path.join(home, "AppData", "Local"))
    pf = os.environ.get("ProgramFiles", r"C:\Program Files")
    pf86 = os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")
    yield os.environ.get("EFFECTCRAFT_CLI")
    yield shutil.which("effectcraft-cli")
    # macOS: the CLI ships inside the app bundle
    for apps in ("/Applications", os.path.join(home, "Applications")):
        yield os.path.join(apps, "EffectCraft.app", "Contents", "MacOS", "effectcraft-cli")
        yield from glob.glob(os.path.join(apps, "ArtCraft*", "EffectCraft.app", "Contents", "MacOS", "effectcraft-cli"))
    # Windows (MSI per-user and all-users installs)
    for base in (os.path.join(local, "Programs"), pf, pf86):
        yield os.path.join(base, "ArtCraft", "EffectCraft", "effectcraft-cli.exe")
    # Linux packages, AppImage/tarball users who put it in ~/.local/bin, a source build
    yield "/usr/bin/effectcraft-cli"
    yield "/usr/local/bin/effectcraft-cli"
    yield os.path.join(home, ".local", "bin", "effectcraft-cli")
    yield os.path.join(home, "effectcraft", "target", "release", "effectcraft-cli")


def find_cli():
    for c in candidates():
        if c and os.path.isfile(c) and os.access(c, os.X_OK):
            return c
    return None


def main():
    cli = find_cli()
    if not cli:
        sys.stderr.write(
            "effectcraft plugin: could not find effectcraft-cli.\n"
            "Install EffectCraft (https://getartcraft.com/apps/effectcraft), or set EFFECTCRAFT_CLI "
            "to the full path of effectcraft-cli (macOS: EffectCraft.app/Contents/MacOS/effectcraft-cli; "
            "Windows: %LOCALAPPDATA%\\Programs\\ArtCraft\\EffectCraft\\effectcraft-cli.exe).\n"
        )
        return 1
    args = [cli, "mcp", *sys.argv[1:]]
    if os.name == "nt":  # execv on Windows does not keep stdio semantics well
        return subprocess.call(args)
    os.execv(cli, args)


if __name__ == "__main__":
    sys.exit(main())
