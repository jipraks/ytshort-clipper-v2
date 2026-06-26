"""Download video sections from YouTube via yt-dlp."""

import os
import re
from pathlib import Path
from typing import Any, Callable

from .cookies import validate_cookies
from .helpers import debug_log, get_deno_path, get_ffmpeg_path, is_ytdlp_module_available
from .helpers import _get_app_dir

LogFn = Callable[[str], None]


def _parse_timestamp(ts: str) -> float:
    """Convert timestamp HH:MM:SS,mmm or HH:MM:SS.mmm to seconds."""
    ts = ts.replace(",", ".")
    parts = ts.split(":")
    return int(parts[0]) * 3600 + int(parts[1]) * 60 + float(parts[2])


def _find_downloaded_file(output_path: str) -> str:
    """yt-dlp may change the extension; find the actual file."""
    if Path(output_path).exists():
        return output_path
    output_dir = Path(output_path).parent
    output_stem = Path(output_path).stem
    mp4 = output_dir / f"{output_stem}.mp4"
    if mp4.exists():
        return str(mp4)
    candidates = [
        c for c in output_dir.glob(f"{output_stem}.*")
        if c.suffix in (".mp4", ".mkv", ".webm")
    ]
    if candidates:
        return str(candidates[0])
    raise RuntimeError(f"Downloaded section file not found: {output_path}")


def _setup_ytdlp_env() -> None:
    """Ensure Deno is in PATH for yt-dlp remote components."""
    deno_path = get_deno_path()
    if deno_path and Path(deno_path).exists():
        deno_dir = str(Path(deno_path).parent)
        os.environ["PATH"] = f"{deno_dir}{os.pathsep}{os.environ.get('PATH', '')}"


def _yt_dlp_progress_hook(d: dict, log: LogFn) -> None:
    """Report yt-dlp download progress as percentage."""
    if d.get("status") == "downloading":
        pct = d.get("_percent_str", "0%").strip()
        # Extract numeric value
        match = re.search(r"(\d+\.?\d*)%", pct)
        if match:
            log(f"Download progress: {match.group(1)}%")
    elif d.get("status") == "finished":
        log("Download complete, merging...")


def _get_cookies_path() -> str:
    """Find cookies.txt in cwd, app dir, or Tauri app data dir."""
    app_dir = _get_app_dir()
    for loc in [Path("cookies.txt"), app_dir / "cookies.txt"]:
        if loc.exists():
            return str(loc)
    # Tauri app data dir
    try:
        import platform
        if platform.system() == "Windows":
            data_dir = Path(os.environ.get("APPDATA", ""))
        elif platform.system() == "Darwin":
            data_dir = Path.home() / "Library" / "Application Support"
        else:
            data_dir = Path.home() / ".config"
        app_data = data_dir / "com.jipraks.ytshortclipper-v2"
        ck = app_data / "cookies.txt"
        if ck.exists():
            return str(ck)
    except Exception:
        pass
    raise RuntimeError("cookies.txt not found. Please upload cookies first.")


def download_video_section(
    url: str,
    start_time: str,
    end_time: str,
    output_path: str,
    log: LogFn | None = None,
) -> str:
    """Download a specific section of a YouTube video.

    Returns path to the downloaded file.
    """
    log = log or debug_log
    start_clean = start_time.replace(",", ".")
    end_clean = end_time.replace(",", ".")

    if is_ytdlp_module_available():
        return _download_section_module(url, start_clean, end_clean, output_path, log)
    else:
        raise RuntimeError(
            "yt-dlp Python module is required for downloading video sections. "
            "Install it with: pip install yt-dlp"
        )


def _download_section_module(
    url: str,
    start_time: str,
    end_time: str,
    output_path: str,
    log: LogFn,
) -> str:
    import yt_dlp

    log(f"Downloading section {start_time} -> {end_time}...")

    _setup_ytdlp_env()
    ffmpeg_path = get_ffmpeg_path()
    cookies_path = _get_cookies_path()

    format_selector = (
        "best[height>=720][height<=2160]/"
        "bestvideo[height>=720][height<=2160]+bestaudio/"
        "bestvideo+bestaudio/best"
    )

    ydl_opts: dict[str, Any] = {
        "format": format_selector,
        "format_sort": ["res", "br"],
        "merge_output_format": "mp4",
        "outtmpl": output_path,
        "quiet": True,
        "no_warnings": False,
        "hls_prefer_native": True,
        "concurrent_fragment_downloads": 1,
        "download_ranges": yt_dlp.utils.download_range_func(
            None, [(_parse_timestamp(start_time), _parse_timestamp(end_time))]
        ),
        "force_keyframes_at_cuts": True,
        "cookiefile": cookies_path,
        "progress_hooks": [
            lambda d: _yt_dlp_progress_hook(d, log)
        ],
    }

    deno_path = get_deno_path()
    if deno_path and Path(deno_path).exists():
        ydl_opts["js_runtimes"] = {"deno": {"path": deno_path}}
        ydl_opts["remote_components"] = ["ejs:github"]

    if ffmpeg_path and Path(ffmpeg_path).exists():
        ffmpeg_dir = str(Path(ffmpeg_path).parent)
        ydl_opts["ffmpeg_location"] = ffmpeg_dir
        os.environ["PATH"] = f"{ffmpeg_dir}{os.pathsep}{os.environ.get('PATH', '')}"
        log(f"FFmpeg path resolved: {ffmpeg_path}")
    else:
        log(f"WARNING: FFmpeg not found. Path checked: {ffmpeg_path}")

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
    except Exception as e:
        msg = str(e)
        log(f"Section download failed: {msg[:200]}")
        if "403" in msg or "Forbidden" in msg:
            raise RuntimeError(
                "YouTube rejected access (HTTP 403). Your cookies may have expired. "
                "Please export fresh cookies while logged into YouTube."
            )

        # Retry with fallback: simple format, no download_ranges
        if "ffmpeg" in msg.lower():
            log("Retrying with fallback options (simple format + no ranges)...")
            fallback_opts = dict(ydl_opts)
            fallback_opts.pop("download_ranges", None)
            fallback_opts.pop("force_keyframes_at_cuts", None)
            fallback_opts["format"] = "best[height>=720][height<=2160]/bestvideo+bestaudio/best"
            try:
                with yt_dlp.YoutubeDL(fallback_opts) as ydl:
                    ydl.download([url])
            except Exception as e2:
                msg2 = str(e2)
                log(f"Fallback download also failed: {msg2[:200]}")
                raise RuntimeError(f"Failed to download video section: {msg2}")

            # Manually cut with ffmpeg since we downloaded the full video
            log("Cutting downloaded video to requested section...")
            cut_output = output_path + ".cut.mp4"
            full_path = _find_downloaded_file(output_path)
            ffmpeg_path = get_ffmpeg_path()
            cut_cmd = [
                str(ffmpeg_path), "-y",
                "-ss", start_time,
                "-to", end_time,
                "-i", full_path,
                "-c", "copy",
                "-avoid_negative_ts", "make_zero",
                str(cut_output),
            ]
            import subprocess
            import sys
            flags = subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
            result = subprocess.run(cut_cmd, capture_output=True, text=True, creationflags=flags)
            if result.returncode != 0:
                raise RuntimeError(f"Failed to cut video section with ffmpeg: {result.stderr[:500]}")
            import shutil
            shutil.move(cut_output, output_path)
            return output_path

        raise RuntimeError(f"Failed to download video section: {msg}")

    return _find_downloaded_file(output_path)
