# YT Short Clipper v2

A desktop app that automatically creates short-form video content (Shorts, Reels, TikTok) from long-form YouTube videos.

**Tech Stack:** React 19 + TypeScript + Vite | Tauri v2 | Python sidecar

## Features

- AI-powered highlight detection from video transcripts (OpenAI / compatible LLMs)
- Smart 9:16 portrait conversion with face tracking (MediaPipe)
- Optional TTS hook text overlays, whisper captions, logo/credit watermarks
- Upload directly to Repliz social media platform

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
# Build sidecar first, then full Tauri installer
npm run build:sidecar
npm run tauri build
```

Output: `src-tauri/target/release/bundle/`
