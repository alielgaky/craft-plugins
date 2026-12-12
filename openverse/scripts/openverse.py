#!/usr/bin/env python3
"""Search Openverse for openly licensed sound effects (and images) and download them
with attribution. Standard library only.

  openverse.py search "door slam" [--max-seconds 30] [--count 8] [--any-license] [--images] [--json]
  openverse.py download 1 3 [--dest sfx]

`search` remembers its last results so `download` can take the numbers shown.
Optional: OPENVERSE_CLIENT_ID / OPENVERSE_CLIENT_SECRET for a registered (higher) rate limit.
"""
import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://api.openverse.org/v1"
USER_AGENT = "openverse-claude-code-plugin/0.1"
COMMERCIAL_SAFE = "commercial,modification"  # CC0, PDM, CC BY, CC BY-SA
MAX_WAIT = 60  # seconds we are willing to wait once when throttled


class ApiError(Exception):
    pass


def state_dir() -> Path:
    base = os.environ.get("CLAUDE_PLUGIN_DATA") or os.path.join(
        os.environ.get("XDG_CACHE_HOME", os.path.expanduser("~/.cache")), "openverse-plugin"
    )
    p = Path(base)
    p.mkdir(parents=True, exist_ok=True)
    return p


def _token():
    cid, secret = os.environ.get("OPENVERSE_CLIENT_ID"), os.environ.get("OPENVERSE_CLIENT_SECRET")
    if not (cid and secret):
        return None
    cache = state_dir() / "token.json"
    try:
        t = json.loads(cache.read_text())
        if t.get("expires_at", 0) > time.time() + 60:
            return t["access_token"]
    except (OSError, ValueError, KeyError):
        pass
    body = urllib.parse.urlencode(
        {"client_id": cid, "client_secret": secret, "grant_type": "client_credentials"}
    ).encode()
    req = urllib.request.Request(f"{API}/auth_tokens/token/", data=body, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            t = json.load(r)
    except urllib.error.HTTPError as e:
        print(f"note: Openverse key rejected ({e.code}); continuing without it.", file=sys.stderr)
        return None
    t["expires_at"] = time.time() + int(t.get("expires_in", 3600))
    cache.write_text(json.dumps(t))
    os.chmod(cache, 0o600)
    return t["access_token"]


def api_get(path, params):
    url = f"{API}{path}?{urllib.parse.urlencode(params)}"
    headers = {"User-Agent": USER_AGENT}
    tok = _token()
    if tok:
        headers["Authorization"] = f"Bearer {tok}"
    for attempt in (1, 2):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code != 429:
                raise ApiError(f"Openverse returned HTTP {e.code} for {path}") from e
            try:
                detail = json.load(e).get("detail", "")
            except ValueError:
                detail = ""
            m = re.search(r"(\d+)\s*second", detail)
            wait = int(m.group(1)) if m else 10
            if attempt == 2 or wait > MAX_WAIT:
                raise ApiError(
                    f"Openverse is rate-limiting anonymous searches (try again in about {wait}s). "
                    "For a higher limit, register a free key and set OPENVERSE_CLIENT_ID and "
                    "OPENVERSE_CLIENT_SECRET (see the plugin README)."
                ) from e
            print(f"Openverse rate limit hit; waiting {wait}s and retrying once...", file=sys.stderr)
            time.sleep(wait + 1)
        except urllib.error.URLError as e:
            raise ApiError(f"Could not reach Openverse: {e.reason}") from e


def license_label(r):
    lic = (r.get("license") or "").lower()
    if lic in ("cc0", "pdm"):
        return lic.upper()
    return f"CC {lic.upper()} {r.get('license_version') or ''}".strip()


def quality(r):
    url = r.get("url") or ""
    ft = (r.get("filetype") or Path(urllib.parse.urlparse(url).path).suffix.lstrip(".") or "?").lower()
    is_preview = "/previews/" in url or "preview" in url.lower()
    return ft, ("preview" if is_preview else "original")


def fmt_dur(ms):
    if not ms:
        return "  ?  "
    s = ms / 1000
    return f"{int(s // 60)}:{s % 60:04.1f}" if s >= 60 else f"{s:4.1f}s"


def cmd_search(a):
    kind = "images" if a.images else "audio"
    cap = 50 if _token() else 20  # anonymous requests may ask for at most 20 per page
    params = {"q": a.query, "page_size": min(a.count if a.images else max(a.count * 3, 20), cap)}
    if not a.any_license:
        params["license_type"] = COMMERCIAL_SAFE
    if not a.images:
        if a.category:
            params["category"] = a.category
        if a.max_seconds and a.max_seconds <= 30:
            params["length"] = "shortest"
        elif a.max_seconds and a.max_seconds <= 120:
            params["length"] = "shortest,short"
    data = api_get(f"/{kind}/", params)
    results = data.get("results", [])
    if not a.images and a.max_seconds:
        results = [r for r in results if not r.get("duration") or r["duration"] <= a.max_seconds * 1000]
    results = results[: a.count]

    (state_dir() / "last_search.json").write_text(
        json.dumps({"query": a.query, "kind": kind, "results": results})
    )
    if a.json:
        slim = []
        for i, r in enumerate(results, 1):
            ft, q = quality(r)
            slim.append({"n": i, "id": r["id"], "title": r.get("title"), "creator": r.get("creator"),
                         "license": license_label(r), "duration_ms": r.get("duration"),
                         "filetype": ft, "quality": q, "source": r.get("source"),
                         "page": r.get("foreign_landing_url")})
        print(json.dumps({"query": a.query, "total": data.get("result_count"), "results": slim}, indent=1))
        return 0
    if not results:
        hint = "" if a.any_license else " Try --any-license, a simpler query, or a longer --max-seconds."
        print(f'No {kind} results for "{a.query}".{hint}')
        return 0
    print(f'{kind.capitalize()} results for "{a.query}" ({data.get("result_count")} total, showing {len(results)}):')
    for i, r in enumerate(results, 1):
        ft, q = quality(r)
        title = (r.get("title") or "untitled")[:44]
        extra = fmt_dur(r.get("duration")) if kind == "audio" else f"{r.get('width')}x{r.get('height')}"
        print(f"{i:>2}. {title:<44} {extra:>6}  {license_label(r):<12} {ft} {q:<8} "
              f"{r.get('source')} · by {r.get('creator') or 'unknown'}")
        if r.get("foreign_landing_url"):
            print(f"    {r['foreign_landing_url']}")
    return 0


def slug(text, limit=48):
    text = re.sub(r"\.(wav|aiff?|flac|mp3|ogg|m4a|jpe?g|png)$", "", (text or "").strip(), flags=re.I)
    s = re.sub(r"[^a-z0-9]+", "-", (text or "untitled").lower()).strip("-")
    return (s[:limit].rstrip("-")) or "untitled"


def unique_path(dest: Path, stem: str, ext: str) -> Path:
    p = dest / f"{stem}.{ext}"
    n = 2
    while p.exists():
        p = dest / f"{stem}-{n}.{ext}"
        n += 1
    return p


def credit_line(r, filename):
    title = r.get("title") or "Untitled"
    creator = r.get("creator") or "unknown creator"
    lic = license_label(r)
    lic_url = r.get("license_url") or ""
    page = r.get("foreign_landing_url") or ""
    ft, q = quality(r)
    lic_md = f"[{lic}]({lic_url})" if lic_url else lic
    by = f"[{creator}]({r['creator_url']})" if r.get("creator_url") else creator
    return (f"- `{filename}`: \"[{title}]({page})\" by {by}, licensed under {lic_md}. "
            f"Source: {r.get('source')} via Openverse ({q} {ft}).")


def cmd_download(a):
    try:
        last = json.loads((state_dir() / "last_search.json").read_text())
    except (OSError, ValueError):
        print("No previous search to download from. Run `search` first.", file=sys.stderr)
        return 2
    results = last["results"]
    dest = Path(a.dest)
    dest.mkdir(parents=True, exist_ok=True)
    credits = dest / "CREDITS.md"
    if not credits.exists():
        credits.write_text("# Credits\n\nOpenly licensed media found via [Openverse](https://openverse.org).\n\n")
    saved, failed = [], []
    for n in a.numbers:
        if not 1 <= n <= len(results):
            failed.append(f"#{n}: no such result (last search had {len(results)})")
            continue
        r = results[n - 1]
        ft, q = quality(r)
        lic = (r.get("license") or "lic").lower().replace("-", "")
        path = unique_path(dest, f"{slug(r.get('title'))}_{lic}", ft if ft != "?" else "bin")
        req = urllib.request.Request(r["url"], headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(req, timeout=60) as resp, open(path, "wb") as out:
                while chunk := resp.read(65536):
                    out.write(chunk)
        except (urllib.error.URLError, OSError) as e:
            path.unlink(missing_ok=True)
            failed.append(f"#{n} {r.get('title')}: download failed ({e})")
            continue
        with open(credits, "a") as c:
            c.write(credit_line(r, path.name) + "\n")
        saved.append((n, path, r, q))
    for n, path, r, q in saved:
        note = "  (preview quality; original may be on the source page)" if q == "preview" else ""
        print(f"saved #{n} -> {path} [{license_label(r)}]{note}")
    if saved:
        print(f"credits appended to {credits}")
        if any((r.get("license") or "").startswith("by") for _, _, r, _ in saved):
            print("note: CC BY / BY-SA files need the credit shown with your video (e.g. in the description).")
    for f in failed:
        print(f"error: {f}", file=sys.stderr)
    return 0 if saved and not failed else (1 if saved else 2)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search", help="search Openverse")
    s.add_argument("query")
    s.add_argument("--count", type=int, default=8)
    s.add_argument("--max-seconds", type=float, default=30, help="audio only; 0 for no limit (default 30)")
    s.add_argument("--any-license", action="store_true", help="include non-commercial / no-derivatives licenses")
    s.add_argument("--category", help="audio only: e.g. sound_effect, music (many sound effects are uncategorised, so off by default)")
    s.add_argument("--images", action="store_true", help="search images instead of audio")
    s.add_argument("--json", action="store_true")
    d = sub.add_parser("download", help="download results from the last search by number")
    d.add_argument("numbers", type=int, nargs="+")
    d.add_argument("--dest", default="sfx")
    a = p.parse_args(argv)
    try:
        return cmd_search(a) if a.cmd == "search" else cmd_download(a)
    except ApiError as e:
        print(f"error: {e}", file=sys.stderr)
        return 3


if __name__ == "__main__":
    sys.exit(main())
