# YT Short Clipper v2

A desktop app that automatically creates short-form video content (Shorts, Reels, TikTok) from long-form YouTube videos.

**Tech Stack:** React 19 + TypeScript + Vite | Tauri v2 | Python sidecar

## Features

- AI-powered highlight detection from the video's subtitle transcript (OpenAI / compatible LLMs)
- Smart 9:16 portrait conversion with face tracking (MediaPipe)
- Word-by-word captions burned from the YouTube original subtitle track — no transcription API required
- Optional hook text overlays and logo/credit watermarks
- Direct upload to the Repliz social media platform

> A single AI provider is configured once (in **AI Models**) and shared by both
> highlight detection and title generation. YouTube cookies (`cookies.txt`) are
> uploaded in-app and required for yt-dlp to fetch subtitles and video.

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
powershell -ExecutionPolicy Bypass -File scripts/fetch-deps.ps1

# 4. Build the Python sidecar executable
npm run build:sidecar
```

## Development

```bash
npm run dev          # Start Vite dev server
npm run tauri dev    # Start Tauri dev window
```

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
