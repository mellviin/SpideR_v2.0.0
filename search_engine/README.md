<div align="center">

<h1>🕷️ SpideR</h1>

<p><strong>Intelligent Desktop Search Engine</strong></p>

<p>A high-performance, real-time local file search engine with an inverted indexing engine, fuzzy matching, relevance ranking, and a Spotlight-style desktop launcher — built entirely in Python.</p>

<p>
  <img src="https://img.shields.io/badge/Python-3.7%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python"/>
  <img src="https://img.shields.io/badge/PyQt6-Desktop_UI-41CD52?style=for-the-badge&logo=qt&logoColor=white" alt="PyQt6"/>
  <img src="https://img.shields.io/badge/Flask-Web_Interface-000000?style=for-the-badge&logo=flask&logoColor=white" alt="Flask"/>
  <img src="https://img.shields.io/badge/Watchdog-File_Monitor-FF6B35?style=for-the-badge" alt="Watchdog"/>
  <img src="https://img.shields.io/badge/Docker-Supported-2496ED?style=for-the-badge&logo=docker&logoColor=white" alt="Docker"/>
  <img src="https://img.shields.io/badge/License-MIT-green?style=for-the-badge" alt="MIT License"/>
  <img src="https://img.shields.io/badge/Status-Active-brightgreen?style=for-the-badge" alt="Active"/>
</p>

<br/>

<p align="center">
  <img src="assets/demo.gif" alt="SpideR Demo" width="800"/>
</p>

</div>

---

## 📑 Table of Contents

- [Why SpideR?](#-why-spider)
- [Features](#-features)
- [Architecture](#-architecture)
- [Performance](#-performance)
- [Screenshots](#-screenshots)
- [Demo](#-demo)
- [Project Structure](#-project-structure)
- [Tech Stack](#-tech-stack)
- [Installation](#-installation)
- [Running SpideR](#-running-spider)
- [Deployment](#-deployment)
- [How It Works](#-how-it-works)
- [Flask API Routes](#-flask-api-routes)
- [Configuration](#-configuration)
- [Engineering Challenges Solved](#-engineering-challenges-solved)
- [Roadmap](#-roadmap)
- [Troubleshooting](#-troubleshooting)
- [License](#-license)

---

## 💡 Why SpideR?

Developer workflows generate hundreds of files — notes, research PDFs, documentation, source files, configuration — spread across dozens of folders. Finding the right file at the right moment is a friction point that breaks focus.

**The problem with built-in search tools:**

Windows Search and macOS Spotlight index the entire operating system on a fixed schedule, making them slow to reflect recent changes, resource-heavy, and poorly suited to targeted, project-scoped searches. They offer no relevance ranking, no fuzzy matching, and no developer-friendly file type awareness. Grep and `find` are powerful but require context-switching to a terminal every time.

**SpideR is built differently:**

| Problem | SpideR's Solution |
|---|---|
| Full OS index is overkill | Indexes only user-selected folders |
| Slow to reflect file changes | Real-time monitoring via `watchdog` |
| Full rebuild on every update | Incremental indexing — only changed files |
| No typo tolerance | Fuzzy matching with Levenshtein Distance |
| No result ranking | Custom relevance scoring engine |
| Slow to access | Global hotkey launcher (`Alt+Shift+R`) from anywhere |
| Heavy resource usage | Lightweight background process with system tray |

SpideR is designed to disappear into your workflow — always running, always current, and always one keystroke away.

---

## ✨ Features

### 🔍 Search
- Full-text search powered by an inverted index — O(1) lookup per keyword
- Filename search with developer-friendly file type awareness
- Multi-word AND queries — all terms must be present to surface a result
- Real-time result highlighting with context-aware document snippets
- Fuzzy search using Levenshtein Distance to handle typos and near-matches
- Relevance ranking based on filename matches, term frequency, and exact phrase detection
- Search result caching to accelerate repeated queries

### ⚡ Indexing
- Inverted index built from scratch — no external search engine dependency
- **Incremental indexing**: only modified files are re-indexed, not the entire corpus
- Filesystem events (`Created`, `Modified`, `Deleted`) trigger targeted index updates
- Index persisted to JSON for instant cold-start load

### 🖥️ Desktop
- Spotlight-style floating launcher — frameless, keyboard-driven, minimal
- Live document preview panel alongside results
- Open File and Open File Location directly from the launcher
- Global hotkey: **`Alt + Shift + R`** — activates from any application
- System tray integration for silent background operation

### 📂 Multi-Format Support

**Full-text content indexing:**

| Format | Extension |
|---|---|
| PDF | `.pdf` |
| Word Document | `.docx` |
| Plain Text | `.txt` |
| Markdown | `.md` |

**Filename indexing (code-aware):**

`Python` · `Java` · `C/C++` · `HTML` · `CSS` · `JavaScript` · `TypeScript` · `JSX/TSX` · `PHP` · `Go` · `Rust` · `Kotlin` · `Swift`

### 🚀 Performance
- Sub-second search on local indexes via inverted index lookups
- Background watcher consumes minimal CPU when idle
- Incremental updates keep index current without full rebuilds
- Result caching eliminates redundant work on repeated queries

### ⚙️ Configuration
- First-run wizard: detects missing config, prompts folder selection, auto-builds index
- Folder configuration persisted in `folders.json` — edit directly or via UI
- No database, no external services — fully offline and self-contained

---

## 🏗️ Architecture

SpideR has two independent pipelines: a **Search Pipeline** triggered by user queries, and an **Indexing Pipeline** triggered by filesystem events. They communicate through the shared JSON index store.

```
╔══════════════════════════════════════════════════════════════╗
║                     SEARCH PIPELINE                         ║
╚══════════════════════════════════════════════════════════════╝

         User
          │
          │  Alt + Shift + R
          ▼
   ┌─────────────────┐
   │  Global Hotkey  │
   └────────┬────────┘
            │
            ▼
   ┌─────────────────┐
   │ Desktop Launcher│  (PyQt6 — Spotlight-style UI)
   │   SR_launcher   │
   └────────┬────────┘
            │  query string
            ▼
   ┌─────────────────┐
   │  Search Engine  │  (search_engine.py)
   └────────┬────────┘
            │
     ┌──────┴──────┐
     │             │
     ▼             ▼
┌─────────┐  ┌──────────────┐
│Filename │  │   Content    │
│ Search  │  │    Search    │
│(O(1)   │  │ (Inverted    │
│ lookup) │  │   Index)     │
└────┬────┘  └──────┬───────┘
     │              │
     └──────┬───────┘
            │  merged candidates
            ▼
   ┌─────────────────┐
   │  Fuzzy Matching │  (Levenshtein Distance)
   └────────┬────────┘
            │
            ▼
   ┌─────────────────┐
   │ Ranking Engine  │  (ranking.py — frequency, filename, exact phrase)
   └────────┬────────┘
            │
            ▼
   ┌─────────────────┐
   │  Result Cache   │  (in-memory, keyed by query)
   └────────┬────────┘
            │
            ▼
   ┌─────────────────┐
   │  Results UI     │  (snippets · highlights · file actions)
   └─────────────────┘


╔══════════════════════════════════════════════════════════════╗
║                    INDEXING PIPELINE                        ║
╚══════════════════════════════════════════════════════════════╝

         Filesystem
          │
          │  file created / modified / deleted
          ▼
   ┌─────────────────┐
   │    Watchdog     │  (watcher.py — real-time event monitoring)
   └────────┬────────┘
            │
            ▼
   ┌──────────────────────┐
   │  Incremental Indexer │  (incremental_indexer.py)
   │  — diff only changed │
   │    files             │
   └────────┬─────────────┘
            │
     ┌──────┴──────┐
     │             │
     ▼             ▼
┌──────────┐  ┌──────────────────┐
│index.json│  │filename_index.json│
│(inverted │  │(filename → path  │
│ index)   │  │ mapping)         │
└──────────┘  └──────────────────┘
```

---

## 📊 Performance

### Capability Status

| Capability | Status |
|---|---|
| Incremental Indexing | ✅ |
| Background File Monitoring | ✅ |
| Relevance Ranking | ✅ |
| Global Hotkey Activation | ✅ |
| System Tray Integration | ✅ |
| Live Search with Preview | ✅ |
| Search Result Caching | ✅ |
| Docker Support | ✅ |
| Multi-format Document Parsing | ✅ |
| Fuzzy Typo Tolerance | ✅ |

### Benchmarks

> Fill these in after profiling your local environment.

| Metric | Value |
|---|---|
| Indexed Files | _(add yours)_ |
| Average Search Time | _(add yours)_ |
| Memory Usage (idle) | _(add yours)_ |
| Index Build Time (cold) | _(add yours)_ |
| Incremental Update Time | _(add yours)_ |

---

## 📸 Screenshots

> Screenshots will be added after UI polish. Placeholders shown below.

| Desktop Launcher | Search Results |
|:---:|:---:|
| ![Launcher](assets/screenshots/launcher.png) | ![Results](assets/screenshots/results.png) |

| System Tray | Folder Selection |
|:---:|:---:|
| ![Tray](assets/screenshots/tray.png) | ![Folders](assets/screenshots/folders.png) |

| Live Preview | | 
|:---:|:---:|
| ![Preview](assets/screenshots/preview.png) | |

---

## 🎬 Demo

> Full demo content coming soon.

<p align="center">
  <img src="assets/demo.gif" alt="SpideR in action" width="760"/>
</p>

🎥 **YouTube Walkthrough:** _(link coming soon)_

📸 **Desktop Screenshots:** See [Screenshots](#-screenshots) section above.

---

## 📁 Project Structure

```
search_engine/
│
├── app.py                    # Flask application and API routes
├── search_engine.py          # Core search logic — index lookup, merge, cache
├── indexer.py                # Full index build from document corpus
├── incremental_indexer.py    # Differential index updates on file change
├── watcher.py                # Watchdog-based real-time filesystem monitor
├── ranking.py                # Relevance scoring engine
├── SR_launcher.py            # PyQt6 Spotlight-style desktop launcher
├── crawl.py                  # Document crawling entry point
├── crawling.py               # Crawling utilities and text extractors
│
├── index.json                # Inverted word → document index
├── filename_index.json       # Filename → filepath mapping
├── folders.json              # User-configured monitored folder paths
│
├── templates/
│   └── index.html            # Flask web search interface
│
└── static/
    └── style.css             # Web UI styling
```

---

## 🛠️ Tech Stack

| Library | Version | Purpose |
|---|---|---|
| PyQt6 | Latest | Desktop launcher and system tray UI |
| Flask | Latest | Web-based search interface |
| Watchdog | Latest | Real-time filesystem event monitoring |
| PyPDF | Latest | PDF text extraction |
| python-docx | Latest | DOCX document parsing |
| Levenshtein | Latest | Fuzzy string matching |
| JSON | stdlib | Lightweight index persistence |

---

## ⚙️ Installation

### Prerequisites

- Python 3.7+
- pip
- _(Optional)_ Docker

### Local Setup

```bash
# 1. Clone the repository
git clone <repository-url>
cd search_engine

# 2. Create a virtual environment
python -m venv .venv
```

**Activate the virtual environment:**

| Platform | Command |
|---|---|
| Windows (PowerShell) | `.venv\Scripts\Activate.ps1` |
| Windows (CMD) | `.venv\Scripts\activate.bat` |
| macOS / Linux | `source .venv/bin/activate` |

```bash
# 3. Install dependencies
pip install -r requirements.txt
```

> [!NOTE]
> On Windows PowerShell, if you encounter a script execution policy error, run:
> `Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned`

---

## ▶️ Running SpideR

### Step 1 — Build the Index

```bash
python indexer.py
```

Scans all configured folders, extracts text, and builds `index.json` and `filename_index.json` from scratch.

### Step 2 — Start the Background Watcher

```bash
python watcher.py
```

Monitors configured folders in the background and triggers incremental index updates on any file change.

### Step 3 — Launch the Desktop Launcher

```bash
python SR_launcher.py
```

Press **`Alt + Shift + R`** from anywhere to open the Spotlight-style search launcher.

> [!TIP]
> SpideR minimizes to the system tray after launch. Right-click the tray icon to access **Show SpideR** or **Quit**.

---

## 🐳 Deployment

### Running Locally

Follow the [Installation](#-installation) and [Running SpideR](#-running-spider) steps above.

### Docker Deployment

```bash
# Build the image
docker build -t spider-search .

# Run the container
docker run -p 5000:5000 -v /your/documents:/app/documents spider-search
```

Then navigate to `http://localhost:5000` for the web interface.

> [!NOTE]
> The desktop launcher (PyQt6) requires a display environment. For headless Docker deployments, use the Flask web interface instead.

### Windows Installer _(Planned)_

A standalone `.exe` installer with automatic updates is planned for **Version 4.0**. It will bundle Python, dependencies, and SpideR into a single installable package — no Python installation required.

---

## 🔎 How It Works

### Indexing Pipeline

1. `indexer.py` scans all folders listed in `folders.json`
2. Text is extracted from each file based on its format (PDF → PyPDF, DOCX → python-docx, TXT/MD → plain read)
3. An **inverted index** is built: each unique word maps to a list of documents containing it
4. The index is serialised to `index.json` and `filename_index.json`
5. On subsequent file events, `incremental_indexer.py` removes stale entries and inserts updated ones — no full rebuild required

### Search Pipeline

1. The user's query is tokenised into individual keywords
2. Each keyword is looked up in the inverted index (O(1) per keyword)
3. For multi-word queries, results are intersected — only documents containing **all** terms are returned
4. Fuzzy matching extends the result set to cover approximate matches (Levenshtein Distance ≤ threshold)
5. The `ranking.py` engine scores results by filename match bonus, term frequency, and exact phrase detection
6. Results are assembled with highlighted snippets and cached by query string
7. The UI renders ranked results with file actions (Open, Open Location)

### Fuzzy Matching

```
User types:  "algoritm"
                 │
                 ▼
      Levenshtein Distance check
      against indexed vocabulary
                 │
                 ▼
      Match found: "algorithm" (distance = 1)
                 │
                 ▼
      Included in result set
```

---

## 🌐 Flask API Routes

| Method | Route | Parameters | Response |
|---|---|---|---|
| `GET` / `POST` | `/` | `query` (string) | Rendered HTML with search results |
| `GET` | `/open` | `path` (string) | `204 No Content` — opens file |
| `GET` | `/open_location` | `path` (string) | `204 No Content` — reveals in Explorer/Finder |

---

## ⚙️ Configuration

### Watched Folders

On first run, SpideR prompts for folder selection and persists the paths to `folders.json`. To update later, either:

- Edit `folders.json` directly, or
- Delete `folders.json` to re-trigger the first-run setup wizard on next launch

### Index Files

| File | Purpose | Regenerate |
|---|---|---|
| `index.json` | Inverted word-to-document index | `python indexer.py` |
| `filename_index.json` | Filename-to-path mapping | `python indexer.py` |
| `folders.json` | Monitored folder configuration | Delete to re-run setup |

> [!IMPORTANT]
> After adding new documents to a watched folder, the background watcher (`watcher.py`) will update the index automatically. If the watcher is not running, re-run `python indexer.py` manually.

---

## 🧠 Engineering Challenges Solved

Building a production-quality desktop search engine from scratch involved solving several non-trivial systems engineering problems:

| Challenge | Solution |
|---|---|
| **Inverted Indexing Engine** | Designed and implemented a word-level inverted index from first principles, mapping tokens to document sets for O(1) keyword lookup — no external search library used |
| **Incremental Indexing** | Built a differential indexer that computes only the changed portion of the index on file modification, avoiding full corpus rebuilds and keeping the system fast at scale |
| **Real-Time Filesystem Monitoring** | Integrated `watchdog` to listen for `Created`, `Modified`, and `Deleted` events across arbitrary folder trees, triggering targeted index updates without polling |
| **Relevance Ranking** | Developed a custom multi-signal ranking engine scoring results by filename match bonus, keyword frequency, and exact phrase co-occurrence — purely heuristic, no ML dependency |
| **Fuzzy Search** | Implemented Levenshtein Distance–based approximate matching to surface results despite typos, misspellings, or partial terms |
| **Spotlight-Style Desktop Launcher** | Built a frameless, always-on-top PyQt6 floating window with keyboard navigation, live preview, and smooth show/hide transitions — matching the UX of native OS search tools |
| **Global Hotkey Registration** | Registered a system-wide hotkey (`Alt+Shift+R`) that activates SpideR from any foreground application without requiring focus |
| **System Tray Integration** | Implemented persistent background operation via the system tray, enabling SpideR to run silently and remain accessible without occupying the taskbar |
| **First-Run Configuration Wizard** | Designed a zero-config first-launch experience: detects missing setup, guides folder selection, builds the initial index, and enters the ready state — no manual configuration files required |

---

## 🗺️ Roadmap

### Version 1.0 — Core Search Engine ✅
- Full-text inverted indexing
- Multi-word AND query support
- Filename indexing for developer file types
- Fuzzy search with Levenshtein Distance
- Relevance ranking engine
- Search result caching

### Version 2.0 — Desktop Integration ✅
- Spotlight-style PyQt6 desktop launcher
- Global hotkey activation (`Alt+Shift+R`)
- System tray background operation
- Real-time file monitoring via Watchdog
- Incremental indexing engine
- First-run folder configuration wizard

### Version 3.0 — Semantic & Advanced Search _(Planned)_
- Semantic search using Sentence Transformers
- FAISS vector index for embedding-based retrieval
- Hybrid search: keyword + semantic re-ranking
- File type filters and date range filters
- Search analytics and query history

### Version 4.0 — Extended Capabilities _(Planned)_
- OCR support for scanned PDFs and images
- Image search by visual similarity
- Voice search input
- Windows standalone installer (`.exe`) with auto-update
- Search statistics dashboard

---

## 🔧 Troubleshooting

| Symptom | Likely Cause | Fix |
|---|---|---|
| No search results returned | Index not built or documents outside watched folder | Re-run `python indexer.py`; verify `folders.json` paths |
| Flask server fails to start | Port 5000 in use or missing dependency | Free port 5000 or change it in `app.py`; re-run `pip install -r requirements.txt` |
| PDF or DOCX files not opening | Incorrect file path or missing library | Verify paths are absolute; ensure `pypdf` and `python-docx` are installed |
| Global hotkey not responding | Hotkey conflict with another application | Check for conflicting `Alt+Shift+R` bindings in other apps |
| Index not updating after file changes | Background watcher not running | Run `python watcher.py` in a separate terminal |

---

## 📄 License

Distributed under the [MIT License](LICENSE). Free for personal, educational, and commercial use.

---

<div align="center">

Built with ❤️ using Python · PyQt6 · Flask · Watchdog

_SpideR — because every file deserves to be found._

</div>