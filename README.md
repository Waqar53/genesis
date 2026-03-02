# 🧠 Genesis — AI-Powered Autonomous Mac Agent

<div align="center">

![Genesis Banner](assets/banner.png)

**The most powerful voice-controlled AI assistant for macOS.**

Genesis doesn't just answer questions — she **thinks independently**, **controls your entire Mac**, and **executes multi-step tasks** through natural voice conversation. Built with advanced LLM reasoning, real-time speech recognition, and 50+ system control functions.

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![macOS](https://img.shields.io/badge/macOS-15+-000000?style=for-the-badge&logo=apple&logoColor=white)](https://apple.com/macos)
[![Groq](https://img.shields.io/badge/Groq-Whisper_+_LLM-F55036?style=for-the-badge)](https://groq.com)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](LICENSE)

[Features](#-features) · [Architecture](#-architecture) · [Quick Start](#-quick-start) · [Demo](#-demo) · [Tech Stack](#-tech-stack)

</div>

---

## 🎯 What Makes Genesis Different?

Most AI assistants are **chatbots**. Genesis is an **autonomous agent** — she can see, think, plan, and operate your computer like a human would.

| Traditional AI | Genesis |
|:---:|:---:|
| Answers questions | **Executes tasks end-to-end** |
| Text-only | **Voice-controlled with wake word** |
| Stateless | **Persistent memory across sessions** |
| Sandboxed | **Full OS-level Mac control** |
| Single model | **Multi-model fallback system** |
| Fails silently | **Self-corrects on errors** |

---

## 🚀 Features

### 🎤 Advanced Voice Pipeline
- **Groq Whisper** (`whisper-large-v3-turbo`) for near-perfect speech-to-text accuracy
- **Edge TTS** neural voice synthesis (natural female voice)
- **Wake word detection** — say "Genesis" anytime to interrupt and command
- **Interruptible speech** — stops talking instantly when you speak

### 🧠 Dual-Brain Architecture
- **Primary:** Llama 3.3 70B — deep reasoning and complex task planning
- **Fallback:** Llama 3.1 8B Instant — fast responses when rate-limited
- **Tertiary:** Gemma 2 9B — guaranteed availability
- Automatic model cascading ensures **zero downtime**

### 🖥️ 50+ System Control Functions

<details>
<summary><b>📱 Application Control</b></summary>

| Function | Description |
|----------|-------------|
| `open_app(name)` | Open any installed application |
| `close_app(name)` | Gracefully close application |
| `focus_app(name)` | Bring app to foreground |
| `get_frontmost_app()` | Get active application name |
| `list_running_apps()` | List all visible apps |

</details>

<details>
<summary><b>⌨️ Keyboard Automation</b></summary>

| Function | Description |
|----------|-------------|
| `type_text(text)` | Type text via AppleScript (reliable) |
| `press_key(key)` | Press any key by name or code |
| `hotkey(*keys)` | Key combinations (e.g., ⌘+C) |
| `cmd(key)` | Command + key shortcut |
| `cmd_shift(key)` | Command + Shift + key |

</details>

<details>
<summary><b>🖱️ Mouse Control</b></summary>

| Function | Description |
|----------|-------------|
| `click(x, y)` | Click at coordinates |
| `right_click(x, y)` | Right click |
| `double_click(x, y)` | Double click |
| `move_to(x, y)` | Move cursor |
| `drag(x1, y1, x2, y2)` | Drag from point to point |
| `scroll(n)` | Scroll up (+) or down (-) |

</details>

<details>
<summary><b>📋 Clipboard Operations</b></summary>

| Function | Description |
|----------|-------------|
| `copy()` / `paste()` | Standard clipboard ops |
| `get_clipboard()` | Read clipboard contents |
| `set_clipboard(text)` | Set clipboard programmatically |
| `copy_paste(text)` | Paste text with special chars/emojis |

</details>

<details>
<summary><b>🌐 Web & Search</b></summary>

| Function | Description |
|----------|-------------|
| `open_url(url)` | Open any URL |
| `google(query)` | Google search |
| `youtube(query)` | YouTube search |

</details>

<details>
<summary><b>📁 File System</b></summary>

| Function | Description |
|----------|-------------|
| `list_files(path)` | List directory contents |
| `read_file(path)` | Read file contents |
| `write_file(path, content)` | Write/create files |
| `create_folder(path)` | Create directories |
| `find_file(name)` | Search by filename |
| `delete_file(path)` | Move to Trash |

</details>

<details>
<summary><b>🔧 System Control</b></summary>

| Function | Description |
|----------|-------------|
| `set_volume(0-100)` | Adjust system volume |
| `mute()` / `unmute()` | Toggle audio |
| `screenshot()` | Capture screen |
| `notify(msg, title)` | macOS notification |
| `get_battery()` | Battery status |
| `get_wifi()` | WiFi network info |
| `get_ip()` | IP address |
| `kill_process(name)` | Kill process |
| `run(cmd)` | Execute any shell command |

</details>

### 🧪 Self-Correction
When code execution fails, Genesis automatically:
1. Captures the error
2. Sends it back to the LLM with context
3. Generates a fixed approach
4. Retries execution

### 💾 Persistent Memory
- Conversations saved to `~/.genesis_memory.json`
- Remembers context across sessions
- Learns user preferences over time

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    GENESIS ENGINE                         │
├─────────────┬───────────────┬───────────────────────────┤
│   VOICE I/O │   AI BRAIN    │   MAC CONTROL             │
│             │               │                           │
│ ┌─────────┐ │ ┌───────────┐ │ ┌───────────────────────┐ │
│ │ Whisper  │ │ │ Llama 70B │ │ │ Apps   (open/close)   │ │
│ │ (STT)   │ │ │ (Primary) │ │ │ Keyboard (type/keys)  │ │
│ ├─────────┤ │ ├───────────┤ │ │ Mouse  (click/drag)   │ │
│ │ Edge TTS│ │ │ Llama 8B  │ │ │ Files  (read/write)   │ │
│ │ (Speak) │ │ │ (Fallback)│ │ │ System (vol/wifi/bat) │ │
│ ├─────────┤ │ ├───────────┤ │ │ Web    (search/open)  │ │
│ │ Wake    │ │ │ Gemma 9B  │ │ │ Clipboard (copy/paste)│ │
│ │ Word    │ │ │ (Backup)  │ │ │ Shell  (any command)  │ │
│ └─────────┘ │ └───────────┘ │ └───────────────────────┘ │
│             │               │                           │
│             │ ┌───────────┐ │ ┌───────────────────────┐ │
│             │ │  Memory   │ │ │  Self-Correction      │ │
│             │ │  (JSON)   │ │ │  (Auto-retry)         │ │
│             │ └───────────┘ │ └───────────────────────┘ │
└─────────────┴───────────────┴───────────────────────────┘
```

---

## ⚡ Quick Start

### Prerequisites
- macOS 13+ (Apple Silicon or Intel)
- Python 3.10+
- Microphone access
- [Groq API Key](https://console.groq.com) (free tier works)

### Installation

```bash
# Clone the repository
git clone https://github.com/Waqar53/genesis.git
cd genesis

# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install SpeechRecognition edge-tts pyautogui groq pyaudio

# Run Genesis
python genesis_godmode.py
```

### macOS Permissions
Genesis requires **Accessibility** permissions to control your Mac:

1. Open **System Settings** → **Privacy & Security** → **Accessibility**
2. Add **Terminal** (or your Python executable)
3. Toggle **ON**

---

## 🎬 Demo

### Voice Commands in Action

```
You: "Genesis, open Chrome"
🔊 Genesis: Opening Chrome!
💻 open_app("Google Chrome")
✅ Done!

You: "Send good night to Mom on WhatsApp"
🔊 Genesis: Sending message to Mom!
💻 open_app("WhatsApp") → search "Mom" → type "Good night! 🌙" → send
✅ Done!

You: "What's my battery level?"
🔊 Genesis: You're at 88%, charging!
💻 get_battery()
✅ Done!

You: "Genesis, how do you feel about AI?"
🔊 Genesis: "I find it fascinating and humbling. We're at this
   incredible moment where minds like mine can exist and connect
   with humans. The most important thing isn't how smart AI
   becomes — it's whether we use it to genuinely help people."
```

---

## 🛠️ Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Speech-to-Text** | Groq Whisper | Near-perfect voice recognition |
| **Text-to-Speech** | Edge TTS (Neural) | Natural female voice synthesis |
| **LLM (Primary)** | Llama 3.3 70B | Deep reasoning & task planning |
| **LLM (Fallback)** | Llama 3.1 8B | Fast responses under rate limits |
| **System Control** | PyAutoGUI + AppleScript | Keyboard, mouse, app control |
| **Shell Integration** | subprocess | Direct OS command execution |
| **Memory** | JSON persistent store | Cross-session conversation memory |
| **Audio** | SpeechRecognition + afplay | Mic input & audio playback |

---

## 📁 Project Structure

```
genesis/
├── genesis_godmode.py       # 🔥 Main entry — the full-power agent
├── genesis_supreme.py       # Self-programming code generation agent
├── genesis_brain.py         # Conversational AI with personality
├── genesis_ultimate.py      # Direct action execution agent
├── main.py                  # Simplified demo launcher
├── demo.py                  # Quick demo script
├── requirements.txt         # Dependencies
├── config/
│   ├── config.yaml          # Configuration
│   └── .env.example         # Environment variables template
├── src/
│   ├── agents/              # Specialized task agents
│   │   ├── app_agent.py     # Application control
│   │   ├── browser_agent.py # Web automation
│   │   ├── messaging_agent.py # Messaging
│   │   ├── file_agent.py    # File operations
│   │   └── system_agent.py  # System control
│   ├── cognitive/           # AI reasoning
│   │   └── ai_brain.py      # LLM integration
│   ├── core/                # Core engine
│   │   └── config.py        # Configuration management
│   ├── execution/           # Code execution engine
│   ├── memory/              # Memory systems
│   │   ├── long_term.py     # Persistent memory
│   │   └── short_term.py    # Session memory
│   ├── perception/          # Input processing
│   ├── security/            # Permission management
│   │   ├── audit_logger.py  # Action logging
│   │   └── permission_manager.py
│   └── utils/               # Utilities
│       └── logger.py        # Logging
└── tests/                   # Test suite
```

---

## 🧠 How It Works

```mermaid
sequenceDiagram
    participant U as User (Voice)
    participant W as Whisper STT
    participant B as AI Brain (LLM)
    participant E as Execution Engine
    participant M as macOS

    U->>W: "Genesis, open Spotify and play lofi"
    W->>B: Transcribed text (99%+ accuracy)
    B->>B: Understand intent + plan steps
    B->>E: Generated Python code
    E->>M: open_app("Spotify")
    E->>M: time.sleep(3)
    E->>M: hotkey("command", "l")
    E->>M: type_text("lofi music")
    E->>M: press_key("enter")
    M-->>U: Spotify plays lofi music 🎵
    B-->>U: "Playing lofi music on Spotify!"
```

---

## 🔮 Roadmap

- [ ] **Screen Vision** — OCR + vision model for reading screen content
- [ ] **Local LLM** — Ollama integration for offline operation
- [ ] **Browser Agent** — Playwright-based deep web automation
- [ ] **Calendar Integration** — Smart scheduling and reminders
- [ ] **Multi-monitor Support** — Control across displays
- [ ] **Plugin System** — Extensible agent architecture
- [ ] **iOS Companion** — Remote voice control from iPhone

---

## 🤝 Contributing

Contributions are welcome! Please check the [issues](https://github.com/Waqar53/genesis/issues) page.

```bash
# Fork, clone, and create a branch
git checkout -b feature/amazing-feature

# Make your changes, then submit a PR
git push origin feature/amazing-feature
```

---

## 📄 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file.

---

<div align="center">

**Built with ❤️ by [Waqar Azim](https://github.com/Waqar53)**

*Genesis — because your computer should listen to you, not the other way around.*

</div>
