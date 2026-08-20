# YT Short Clipper v2

A desktop app that automatically creates short-form video content (Shorts, Reels, TikTok) from long-form YouTube videos.

**Tech Stack:** React 19 + TypeScript + Vite | Tauri v2 | Python sidecar

## Features

- AI-powered highlight detection from the video's subtitle transcript (OpenAI / compatible LLMs)
- Optional per-video **AI direction**: name a time range, chase a recurring topic, or rule
  material out — free text, folded into the highlight prompt
- **Output language** for titles and hook text, defaulting to the video's own language
- Smart 9:16 portrait conversion with face tracking (MediaPipe)
- Word-by-word captions burned from the YouTube original subtitle track — no transcription API required
- Optional hook text overlays and logo/credit watermarks
- Direct upload to the Repliz social media platform

> A single AI provider is configured once (in **AI Models**) and shared by both
> highlight detection and title generation. YouTube cookies (`cookies.txt`) are
> uploaded in-app and required for yt-dlp to fetch subtitles and video.

### AI direction

Left empty, the model picks clips on its own. Filled in, the direction outranks the
built-in selection principles:

- An explicit clock range (`2:00 - 2:50`) is used **exactly** — that clip is exempt from
  the usual 58–120s duration filter, and the run samples at a lower temperature so the
  instruction is actually followed.
- Array order is clip order, so "clip pertama dari …" lands first in the list.
- Anything the direction rules out is left out.

Custom system messages (in **AI Models**) can place the direction with a
`{user_direction}` placeholder; without it the direction is appended at the end.

### Sidebar links

The external links at the bottom of the sidebar are served by
`api.ytclip.org/webhook/yt-clipper/menu`, so they can change without an app release.
The four page routes above them stay hardcoded.

Icons are named by the API as kebab-case strings and resolved through the allowlist in
[`src/config/menuIcons.ts`](src/config/menuIcons.ts) — an icon must exist there before
the server can use it. Responses are validated (https-only URLs, capped count and label
length, bad entries dropped individually), cached, and fall back to
`DEFAULT_MENU_ITEMS` in [`src/hooks/menu.ts`](src/hooks/menu.ts) when offline.

## Prerequisites

- [Node.js](https://nodejs.org/) (v18+)
- [Rust](https://www.rust-lang.org/) (latest stable)
- [Python](https://www.python.org/) 3.13+

## Setup

```bash
# 1. Install Node dependencies
npm install

# 2. Install Python dependencies
py -m pip install -r requirements.txt

# 3. Download runtime binaries (FFmpeg, Deno)
#    Existing files are skipped — add -Force to actually re-download them.
powershell -ExecutionPolicy Bypass -File scripts/fetch-deps.ps1

# 4. Build the Python sidecar executable
npm run build:sidecar
```

## Development

```bash
npm run dev          # Start Vite dev server
npm run tauri dev    # Start Tauri dev window
```

> **Python changes need a sidecar rebuild.** `src-tauri/binaries/ytclip-sidecar-*.exe`
> takes precedence over the dev Python module, so edits under `yt_short_clipper_core/`
> do nothing until you run `npm run build:sidecar` — the app keeps running the frozen
> copy without complaining. Frontend and Rust changes hot-reload as usual.

### Updating yt-dlp

```bash
py -m pip install --upgrade yt-dlp   # 1. upgrade the package
                                     # 2. bump the floor in requirements.txt
npm run build:sidecar                # 3. re-freeze it into the sidecar
```

Check the yt-dlp changelog for a raised **Deno** floor while you are there (2026.06.09
raised it to v2.3.0). Deno drives `remote_components` for YouTube's JS challenges, so an
under-floor binary breaks extraction quietly — and `fetch-deps.ps1` will not replace an
existing `deno.exe` without `-Force`.

## Release Build

```bash
# One command: sidecar → frontend → Tauri build → assemble portable zips
npm run release
```

This produces two zips in `src-tauri/target/release/bundle/`:

- `YTShortClipperV2_<version>_x64_portable.zip` — full bundle for new users
- `YTShortClipperV2_<version>_x64_update.zip` — app + sidecar only, for existing users

See [BUILD_GUIDE.md](BUILD_GUIDE.md) for the full release flow, version bumping
(4 files), and the build-only-what-changed shortcuts.
