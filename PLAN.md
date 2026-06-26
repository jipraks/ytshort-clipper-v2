# YT Short Clipper v2 — First Step Plan

> **Goal**: Proof-of-Concept (PoC) — design the Tauri v2 framework & UI skeleton **before** connecting to `clipper_core.py`.
> **Architecture**: Tauri v2 (Rust shell) + React/TypeScript frontend + Python sidecar (future).
> **Iteration**: PoC only. IPC with `clipper_core.py` comes next.

---

## 1. Directory Structure

```
yt-short-clipper-v2/
├── PLAN.md                          ← This file
├── src-tauri/                       ← Tauri v2 Rust project
│   ├── Cargo.toml                   ← Rust dependencies
│   ├── tauri.conf.json              ← Tauri config (app name, bundle, etc.)
│   ├── build.rs                     ← Tauri build script
│   ├── capabilities/                ← Tauri v2 capability files
│   │   └── default.json             ← Permission: shell, dialog, fs, etc.
│   ├── icons/                       ← App icons
│   └── src/
│       ├── main.rs                  ← Entry point
│       ├── lib.rs                   ← Tauri plugin setup
│       └── commands/                ← Rust-Tauri commands (future: IPC)
│           └── mod.rs
│
├── src/                             ← React frontend (Vite)
│   ├── main.tsx                     ← React entry
│   ├── App.tsx                      ← Router / layout shell
│   ├── styles/                      ← Global styles, CSS vars
│   │   └── globals.css
│   ├── components/                  ← Reusable UI primitives
│   │   ├── ui/                      ← shadcn-style base components
│   │   │   ├── button.tsx
│   │   │   ├── input.tsx
│   │   │   ├── card.tsx
│   │   │   ├── badge.tsx
│   │   │   ├── progress.tsx
│   │   │   ├── slider.tsx
│   │   │   ├── select.tsx
│   │   │   ├── skeleton.tsx
│   │   │   ├── toast.tsx            ← Notifications
│   │   │   └── ...
│   │   └── layout/                  ← App chrome
│   │       ├── Sidebar.tsx          ← Collapsible sidebar navigation
│   │       └── AppLayout.tsx        ← Main layout wrapper
│   ├── hooks/                       ← Custom React hooks
│   │   ├── useAppConfig.ts          ← Read/write settings (Tauri fs)
│   │   ├── useToast.ts              ← Toast notifications
│   │   └── ...
│   ├── pages/                       ← Route-level components
│   │   ├── CreatePage.tsx           ← URL input, thumbnail, clip params, start
│   │   ├── ProcessingPage.tsx       ← Steps, log stream, progress
│   │   ├── LibraryPage.tsx          ← Session browser (placeholder)
│   │   ├── AIModelsPage.tsx         ← AI API settings (placeholder)
│   │   └── SettingsPage.tsx         ← App settings (placeholder)
│   ├── stores/                      ← State management (Zustand)
│   │   ├── appStore.ts              ← UI state (sidebar, navigation, etc.)
│   │   ├── processingStore.ts       ← Steps, progress %, log lines
│   │   └── settingsStore.ts         ← Config form state
│   └── utils/                       ← Pure helpers
│       ├── youtube.ts               ← Extract video ID, thumbnail URL
│       └── format.ts                ← Time formatting, etc.
│
├── public/
├── package.json
├── vite.config.ts
├── tsconfig.json
└── postcss.config.js
```

---

## 2. Technology Stack

| Layer | Choice | Rationale |
|-------|--------|-----------|
| **Shell** | Tauri v2 | Lightweight (WebView OS), secure, small bundle |
| **Frontend framework** | React 19 + TypeScript | Type safety, ecosystem, future maintainability |
| **Bundler** | Vite | Fast HMR, first-class Tauri integration |
| **Styling** | Tailwind CSS v4 + CSS variables | Rapid, consistent, supports light/dark theming |
| **UI components** | shadcn/ui (Radix + Tailwind) | Accessible, modern, unstyled base we can customize |
| **State management** | Zustand | Lightweight, no boilerplate, devtools support |
| **Routing** | React Router v7 | SPA navigation between pages |
| **Icons** | Lucide React | Clean, consistent, tree-shakeable |
| **Notifications** | Sonner (toast library) | Modern, smooth animations |
| **IPC (later)** | Tauri `@tauri-apps/plugin-shell` + `EventChannel` | Stream stdout/stderr from Python sidecar |

---

## 3. Design System

### 3.1 Color Palette (Light-first, clean & modern with blue accent)

```css
:root {
  /* Backgrounds */
  --bg-primary:    #FFFFFF;          /* Main background */
  --bg-secondary:  #F8FAFC;         /* Page/content area */
  --bg-card:       #F0F4FF;         /* Cards — subtle blue tint */
  --bg-sidebar:    #FAFBFF;         /* Sidebar background */
  --bg-hover:      #E8EEFF;         /* Hover states */
  --bg-input:      #FFFFFF;         /* Input fields */

  /* Borders */
  --border:        #E2E8F0;         /* Default border */
  --border-light:  #F1F5F9;         /* Subtle dividers */
  --border-focus:  #3B82F6;         /* Focus ring */

  /* Accent — Blue */
  --accent:        #2563EB;         /* Primary CTA */
  --accent-hover:  #1D4ED8;         /* CTA hover */
  --accent-light:  #DBEAFE;         /* Accent background */
  --accent-muted:  rgba(37,99,235,0.08); /* Very subtle accent bg */

  /* Text */
  --text-primary:  #0F172A;         /* Headings, primary text */
  --text-secondary:#475569;         /* Body text */
  --text-muted:    #94A3B8;         /* Placeholders, captions */
  --text-on-accent:#FFFFFF;         /* Text on blue buttons */

  /* Semantic */
  --success:       #16A34A;
  --success-bg:    #F0FDF4;
  --warning:       #CA8A04;
  --warning-bg:    #FEFCE8;
  --error:         #DC2626;
  --error-bg:      #FEF2F2;

  /* Radius */
  --radius-sm:     0.5rem;          /* 8px — inputs, small cards */
  --radius:        0.75rem;         /* 12px — cards */
  --radius-lg:     1rem;            /* 16px — large cards, modals */
  --radius-full:   9999px;          /* Pills, rounded buttons */

  /* Shadows */
  --shadow-sm:     0 1px 2px rgba(0,0,0,0.04);
  --shadow:        0 2px 8px rgba(0,0,0,0.06);
  --shadow-lg:     0 4px 16px rgba(0,0,0,0.08);
}
```

### 3.2 Typography

| Token | Size | Weight | Use |
|-------|------|--------|-----|
| `text-xs` | 12px | 500 | Captions, badges |
| `text-sm` | 14px | 400 | Body, inputs |
| `text-base` | 16px | 500 | Default body |
| `text-lg` | 18px | 600 | Section titles |
| `text-xl` | 20px | 700 | Page titles |
| `text-2xl` | 24px | 700 | Hero / logo |

Font family: `Inter` (clean, modern, excellent readability)

### 3.3 Spacing & Layout

- Sidebar width: `220px` (expanded), `64px` (collapsed)
- Content area: fluid, with `max-width: 900px` for readability
- Consistent padding: `16px` (sm), `20px` (md), `24px` (lg)
- Gap between sections: `24px`
- Card border-radius: `12px`
- Card padding: `20px`

---

## 4. UI Wireframes (PoC Scope)

### 4.1 App Shell (Sidebar Layout)

```
┌────────┬─────────────────────────────────────┐
│        │                                     │
│  ⊕     │         Page Content                │
│ Create │                                     │
│        │                                     │
│  📁    │                                     │
│ Library│                                     │
│        │                                     │
│  🤖    │                                     │
│ AI     │                                     │
│ Models │                                     │
│        │                                     │
│  ⚙️    │                                     │
│Settings│                                     │
│        │                                     │
│        │                                     │
│  « ──  │                                     │  ← Collapse toggle at bottom
└────────┴─────────────────────────────────────┘
```

- Sidebar is **collapsible**: expanded shows icon + label, collapsed shows icon only
- Active page highlighted with accent background
- Collapse toggle button at the bottom of sidebar

### 4.2 Create Page (Home)

```
┌─────────────────────────────────────────────────┐
│                                                 │
│  ┌─────────────────────────────────────┐ 📋    │
│  │  YouTube URL                        │ Paste  │  ← URL input + paste btn
│  └─────────────────────────────────────┘        │
│                                                 │
│  ┌──────────────────┐  ┌──────────────────────┐│
│  │ Clip Parameters   │  │                      ││
│  │                   │  │   ▶ Video thumbnail  ││
│  │ Subtitle Language │  │     will appear here ││  ← Thumbnail placeholder
│  │ [Indonesian    ▼] │  │                      ││
│  │                   │  │                      ││
│  │ Clip Count: 5     │  └──────────────────────┘│
│  │ ━━━━━━━●━━━━━━━━  │                         │  ← Slider (1-10) + editable
│  │                   │                         │
│  └──────────────────┘                          │
│                                                 │
│         ┌──────────────────────────────┐        │
│         │   ▶ Find Highlights →        │        │  ← Primary CTA (blue, large)
│         └──────────────────────────────┘        │
│                                                 │
└─────────────────────────────────────────────────┘
```

### 4.3 Processing Page

```
┌─────────────────────────────────────────────────┐
│  ◀ Back                                         │
│                                                 │
│  ⏳ Processing video...                         │
│  ━━━━━━━━━━━━━━━━░░░░░░░░░░░░░ 42%             │  ← Progress bar (blue)
│                                                 │
│  Steps:                                         │
│  ✅ Download subtitle                           │
│  🔄 Find highlights...     (running)            │  ← Step indicators
│  ⬜ Process clips                               │
│  ⬜ Finalize                                    │
│                                                 │
│  ┌─────────────────────────────────────┐        │
│  │ [LOG] Connecting to API...          │        │  ← Scrollable log
│  │ [LOG] Downloading...                │        │
│  │ [LOG] Sent 4200 tokens              │        │
│  └─────────────────────────────────────┘        │
│                                                 │
│  [⏹ Cancel]                                    │  ← Cancel button (red outline)
└─────────────────────────────────────────────────┘
```

---

## 5. Sidebar Navigation

| Icon | Label | Route | Maps to v1 |
|------|-------|-------|-------------|
| `PlusCircle` | Create | `/` | Home page (URL input + clip params) |
| `FolderOpen` | Library | `/library` | Session Browser |
| `Bot` | AI Models | `/ai-models` | AI API Settings |
| `Settings` | Settings | `/settings` | Settings page |

### Sidebar Behavior
- **Expanded** (default): 220px wide, shows icon + label
- **Collapsed**: 64px wide, shows icon only with tooltip on hover
- **Toggle**: Button at bottom of sidebar (`«` to collapse, `»` to expand)
- **Persistence**: Sidebar state saved in localStorage
- **Active indicator**: Left border accent + light blue background on active item

---

## 6. State Architecture (Zustand Stores)

### `appStore.ts`

```ts
interface AppState {
  sidebarCollapsed: boolean;
  toggleSidebar: () => void;
  setSidebarCollapsed: (collapsed: boolean) => void;
}
```

### `processingStore.ts`

```ts
interface Step { label: string; status: 'pending' | 'running' | 'done' | 'error'; }

interface ProcessingState {
  isProcessing: boolean;
  steps: Step[];
  progress: number;               // 0–100
  logLines: { level: string; message: string; ts: number }[];
  start: () => void;
  updateStep: (label: string, status: Step['status']) => void;
  setProgress: (pct: number) => void;
  appendLog: (line: ProcessingState['logLines'][number]) => void;
  cancel: () => void;
  reset: () => void;
}
```

### `settingsStore.ts` (stub for PoC)

```ts
interface SettingsState {
  apiKey: string;
  baseUrl: string;
  model: string;
  outputDir: string;
  // ... later mirrors v1 config structure
}
```

---

## 7. Tauri Config (PoC)

### `src-tauri/tauri.conf.json` (key fields)

```jsonc
{
  "productName": "YTShortClipperV2",
  "version": "0.1.0",
  "identifier": "com.jipraks.ytshortclipper-v2",
  "build": {
    "frontendDist": "../dist",
    "devUrl": "http://localhost:5173"
  },
  "app": {
    "windows": [
      {
        "title": "YT Short Clipper v2",
        "width": 960,
        "height": 680,
        "resizable": true,
        "decorations": true,
        "transparent": false
      }
    ]
  },
  "bundle": {
    "active": true,
    "icon": ["icons/icon.png"],
    "targets": ["nsis", "dmg"]
  }
}
```

### Capabilities (`capabilities/default.json`)

```json
{
  "identifier": "default",
  "description": "Base permissions for the app",
  "windows": ["main"],
  "permissions": [
    "core:default",
    "dialog:default",
    "fs:default",
    "shell:default"
  ]
}
```

---

## 8. PoC Deliverables (Checklist)

- [ ] **8.1** Scaffold Tauri v2 + React + Vite + TypeScript project
- [ ] **8.2** Install & configure Tailwind CSS v4, shadcn/ui base components, Lucide, Zustand, Sonner, React Router
- [ ] **8.3** Set up global theme (CSS vars, light mode, Inter font)
- [ ] **8.4** Create `App.tsx` with React Router and app shell (collapsible sidebar + content area)
- [ ] **8.5** Build `Sidebar.tsx` — collapsible, 4 nav items, active state, toggle button
- [ ] **8.6** Build `CreatePage` — URL input, paste button, thumbnail preview placeholder, subtitle language dropdown, clip count slider (1-10, editable), CTA button
- [ ] **8.7** Build `ProcessingPage` — progress bar, step indicators, scrollable log console, cancel button
- [ ] **8.8** Build placeholder pages — `LibraryPage`, `AIModelsPage`, `SettingsPage` (simple cards with "Coming soon")
- [ ] **8.9** Wire `appStore` (sidebar state) and `processingStore` (mock progress & log streaming)
- [ ] **8.10** Implement mock flow: clicking "Find Highlights" → navigate to processing → auto-advance steps + stream fake log lines → completion
- [ ] **8.11** Implement "Cancel" button → stop mock flow → return to Create page
- [ ] **8.12** Polish — transitions, hover states, sidebar animation, responsive tweaks
- [ ] **8.13** Verify dev server runs, `cargo tauri dev` opens the window, everything looks smooth

> **Out of scope for PoC**: Python sidecar integration, real API calls, yt-dlp/FFmpeg, cookies, settings persistence, results page, uploaders.

---

## 9. Notes & Decisions

- **Window size**: `960x680` — wider than v1 to accommodate sidebar + content comfortably.
- **Light-first design**: Clean, modern, airy feel. Blue accent for CTAs and active states. Matches the reference screenshot.
- **Sidebar collapsible**: Like modern web apps (VS Code, Notion). Saves space when needed, provides clear navigation always.
- **Clip Count**: Slider (1-10) with an editable number input next to it. Both stay in sync.
- **Shadcn/ui**: We use it as a **copy-paste** base (not a package), so we own the code and can fully customize.
- **Logging in PoC**: Mock data. Once IPC is added, log entries will come from Tauri events emitted by the Python sidecar.
- **Thumbnails**: In PoC, use placeholder. Later, fetch via YouTube oEmbed/thumbnail API from a Tauri command.
- **Font**: Inter — loaded via Google Fonts or bundled. Clean, modern, excellent for UI.

---

## 10. Next Phase (After PoC)

1. Create Python sidecar wrapper (`cli_sidecar.py`) around `clipper_core.py`
2. Define IPC protocol (JSON lines over stdout)
3. Implement Tauri Rust commands to spawn sidecar & stream events
4. Replace mock progress/logs with real sidecar output
5. Build remaining pages (Results, Highlight Selection, Browse)
6. Implement Library page (session browser with real data)
7. Implement AI Models page (provider config, model selector)
8. Implement Settings page (output dir, cookies, watermark, etc.)
9. Integrate cookie management, YouTube/TikTok uploaders
