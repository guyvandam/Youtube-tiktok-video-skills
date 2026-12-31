import os
import shutil
import subprocess
from pathlib import Path

from tools.paths import ROOT
from tools.validate import ClipStop

def _find_deno() -> str | None:
    on_path = shutil.which("deno")
    if on_path:
        return "deno"
    local_app_data = os.environ.get("LOCALAPPDATA", "").strip()
    if local_app_data:
        winget_deno = (
            Path(local_app_data)
            / "Microsoft"
            / "WinGet"
            / "Packages"
            / "DenoLand.Deno_Microsoft.Winget.Source_8wekyb3d8bbwe"
            / "deno.exe"
        )
        if winget_deno.is_file():
            return f"deno:{winget_deno}"
    return None


_AUTH_MARKERS = ("sign in to confirm you", "not a bot", "use --cookies")


def default_cookies_path() -> Path:
    return ROOT / "cookies.txt"


def resolve_cookies_path(explicit: str | Path | None = None) -> Path | None:
    if explicit is not None and str(explicit).strip():
        path = Path(explicit)
        if not path.is_file():
            raise ClipStop(f"Cookies file not found: {path}")
        return path
    env_value = os.environ.get("YTDLP_COOKIES", "").strip()
    if env_value:
        path = Path(env_value)
        if not path.is_file():
            raise ClipStop(f"YTDLP_COOKIES file not found: {path}")
        return path
    default_path = default_cookies_path()
    if default_path.is_file() and default_path.stat().st_size > 0:
        return default_path
    return None


def build_ytdlp_cmd(*parts, cookies: str | Path | None = None) -> list[str]:
    cmd = ["yt-dlp"]
    deno_runtime = _find_deno()
    if deno_runtime:
        cmd.extend(["--js-runtimes", deno_runtime])
    cookies_path = resolve_cookies_path(cookies)
    if cookies_path is not None:
        cmd.extend(["--cookies", str(cookies_path)])
    cmd.extend(parts)
    return cmd


def _cookie_arg_used(args: list[str]) -> str | None:
    for idx, token in enumerate(args):
        if token == "--cookies" and idx + 1 < len(args):
            return str(args[idx + 1])
    return None


def run_ytdlp(args: list[str], dest=None):
    completed = subprocess.run(args, capture_output=True, text=True)
    if completed.returncode != 0:
        combined = f"{completed.stderr or ''}\n{completed.stdout or ''}".lower()
        if any(marker in combined for marker in _AUTH_MARKERS):
            cookie_arg = _cookie_arg_used(args)
            if cookie_arg:
                raise ClipStop(
                    f"YouTube rejected the cookies at {cookie_arg} (expired or rotated). "
                    "Re-export fresh YouTube cookies to that file and retry."
                )
            raise ClipStop(
                f"YouTube requires sign-in cookies for this video. Save exported YouTube cookies to "
                f"{default_cookies_path()} (or pass --cookies / set YTDLP_COOKIES) and retry."
            )
        raise subprocess.CalledProcessError(
            completed.returncode,
            args,
            output=completed.stdout,
            stderr=completed.stderr,
        )
    if dest is not None:
        return dest
    return completed.stdout
