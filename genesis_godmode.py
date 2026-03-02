#!/usr/bin/env python3
"""
╔═══════════════════════════════════════════════════════════════╗
║                 GENESIS MAX POWER v2.0                        ║
║                                                               ║
║  The most powerful AI assistant ever built.                   ║
║  Screen reading • Mouse control • Multi-step planning        ║
║  Self-correction • System monitoring • Full Mac control      ║
║  Independent thinking • Persistent memory • Voice control    ║
║                                                               ║
║  Like OpenClaw but with a personality.                        ║
╚═══════════════════════════════════════════════════════════════╝
"""

import asyncio
import subprocess
import sys
import os
import time
import webbrowser
import json
import re
import io
import wave
import tempfile
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent))

import speech_recognition as sr
import edge_tts
import pyautogui

pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.1

GROQ_KEY = os.getenv('GROQ_API_KEY', 'YOUR_GROQ_API_KEY')
VOICE = "en-US-JennyNeural"
MEMORY_FILE = os.path.expanduser("~/.genesis_memory.json")
HOME = os.path.expanduser("~")


# ══════════════════════════════════════════════════════════════
#  POWER FUNCTIONS - ABSOLUTE MAC CONTROL
# ══════════════════════════════════════════════════════════════

def kill_audio():
    subprocess.run(['pkill', '-9', 'afplay'], capture_output=True)
    subprocess.run(['pkill', '-9', 'say'], capture_output=True)


# ── Shell & AppleScript ──────────────────────────────────────

def run(cmd: str) -> str:
    """Run ANY shell command and return output"""
    try:
        r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=60)
        output = r.stdout + r.stderr
        return output.strip()
    except Exception as e:
        return f"ERROR: {e}"


def applescript(script: str) -> str:
    """Run AppleScript"""
    try:
        r = subprocess.run(['osascript', '-e', script], capture_output=True, text=True, timeout=30)
        return r.stdout.strip()
    except Exception as e:
        return f"ERROR: {e}"


def applescript_multi(script: str) -> str:
    """Run multi-line AppleScript"""
    try:
        proc = subprocess.run(['osascript'], input=script, capture_output=True, text=True, timeout=30)
        return proc.stdout.strip()
    except Exception as e:
        return f"ERROR: {e}"


# ── App Control ──────────────────────────────────────────────

def open_app(name: str):
    """Open any app - tries 3 methods"""
    result = run(f"open -a '{name}' 2>&1")
    if "unable" in result.lower() or "error" in result.lower():
        result = run(f"open -a '{name}.app' 2>&1")
    if "unable" in result.lower() or "error" in result.lower():
        applescript(f'tell application "{name}" to activate')
    time.sleep(1.5)


def close_app(name: str):
    """Close an app"""
    applescript(f'tell application "{name}" to quit')


def focus_app(name: str):
    """Bring app to front"""
    applescript(f'tell application "{name}" to activate')
    time.sleep(0.5)


def get_frontmost_app() -> str:
    """Get the name of the frontmost app"""
    return applescript('tell application "System Events" to get name of first application process whose frontmost is true')


def list_running_apps() -> str:
    """List all running applications"""
    return applescript('tell application "System Events" to get name of every application process whose visible is true')


# ── Keyboard ─────────────────────────────────────────────────

def type_text(text: str):
    """Type text reliably using AppleScript"""
    escaped = text.replace('\\', '\\\\').replace('"', '\\"')
    applescript(f'tell application "System Events" to keystroke "{escaped}"')


def press_key(key: str):
    """Press a key using key codes"""
    codes = {
        'enter': 36, 'return': 36, 'tab': 48, 'space': 49,
        'delete': 51, 'escape': 53, 'up': 126, 'down': 125,
        'left': 123, 'right': 124, 'home': 115, 'end': 119,
        'pageup': 116, 'pagedown': 121,
    }
    if key.lower() in codes:
        applescript(f'tell application "System Events" to key code {codes[key.lower()]}')
    else:
        pyautogui.press(key)


def hotkey(*keys):
    """Press key combo"""
    pyautogui.hotkey(*keys)


def cmd(key: str):
    """Shortcut: press Command + key"""
    applescript(f'tell application "System Events" to keystroke "{key}" using command down')


def cmd_shift(key: str):
    """Shortcut: press Command + Shift + key"""
    applescript(f'tell application "System Events" to keystroke "{key}" using {{command down, shift down}}')


# ── Mouse ────────────────────────────────────────────────────

def click(x: int = None, y: int = None):
    """Click at coordinates or current position"""
    if x is not None and y is not None:
        pyautogui.click(x, y)
    else:
        pyautogui.click()


def right_click(x: int = None, y: int = None):
    """Right click"""
    if x is not None and y is not None:
        pyautogui.rightClick(x, y)
    else:
        pyautogui.rightClick()


def double_click(x: int = None, y: int = None):
    """Double click"""
    if x is not None and y is not None:
        pyautogui.doubleClick(x, y)
    else:
        pyautogui.doubleClick()


def move_to(x: int, y: int):
    """Move mouse to position"""
    pyautogui.moveTo(x, y, duration=0.3)


def drag(x1: int, y1: int, x2: int, y2: int):
    """Drag from one point to another"""
    pyautogui.moveTo(x1, y1, duration=0.2)
    pyautogui.drag(x2 - x1, y2 - y1, duration=0.5)


def scroll(clicks: int):
    """Scroll up (positive) or down (negative)"""
    pyautogui.scroll(clicks)


def get_mouse_pos() -> tuple:
    """Get current mouse position"""
    return pyautogui.position()


def get_screen_size() -> tuple:
    """Get screen dimensions"""
    return pyautogui.size()


# ── Clipboard ────────────────────────────────────────────────

def copy():
    """Copy selection"""
    hotkey('command', 'c')
    time.sleep(0.3)


def paste():
    """Paste clipboard"""
    hotkey('command', 'v')


def get_clipboard() -> str:
    """Get clipboard contents"""
    return run("pbpaste")


def set_clipboard(text: str):
    """Set clipboard contents"""
    run(f"echo '{text}' | pbcopy")


def copy_paste(text: str):
    """Copy text to clipboard and paste it (handles special chars)"""
    escaped = text.replace("'", "'\\''")
    run(f"echo -n '{escaped}' | pbcopy")
    time.sleep(0.1)
    paste()


# ── URLs & Web ───────────────────────────────────────────────

def open_url(url: str):
    """Open URL in default browser"""
    if not url.startswith('http'):
        url = 'https://' + url
    run(f"open '{url}'")


def google(query: str):
    """Google search"""
    q = query.replace(' ', '+')
    open_url(f"https://google.com/search?q={q}")


def youtube(query: str):
    """YouTube search"""
    q = query.replace(' ', '+')
    open_url(f"https://youtube.com/results?search_query={q}")


# ── System Control ───────────────────────────────────────────

def set_volume(level: int):
    """Set volume 0-100"""
    applescript(f"set volume output volume {level}")


def get_volume() -> str:
    """Get current volume"""
    return applescript("output volume of (get volume settings)")


def mute():
    """Mute audio"""
    applescript("set volume output muted true")


def unmute():
    """Unmute audio"""
    applescript("set volume output muted false")


def set_brightness(level: float):
    """Set brightness 0.0-1.0"""
    run(f"osascript -e 'tell application \"System Events\" to tell process \"SystemUIServer\" to set value of slider 1 of group 1 of window 1 to {level}'")


def notify(message: str, title: str = "Genesis"):
    """macOS notification"""
    msg = message.replace('"', '\\"')
    ttl = title.replace('"', '\\"')
    applescript(f'display notification "{msg}" with title "{ttl}" sound name "Glass"')


def speak_out(text: str):
    """Text to speech via macOS"""
    t = text.replace('"', '\\"')
    run(f'say "{t}"')


def screenshot(path: str = None) -> str:
    """Take screenshot"""
    if not path:
        path = f"{HOME}/Desktop/screenshot_{int(time.time())}.png"
    run(f"screencapture '{path}'")
    return path


def screenshot_area(path: str = None) -> str:
    """Interactive screenshot area"""
    if not path:
        path = f"{HOME}/Desktop/screenshot_{int(time.time())}.png"
    run(f"screencapture -i '{path}'")
    return path


# ── File System ──────────────────────────────────────────────

def list_files(path: str = None) -> str:
    """List files in directory"""
    p = path or HOME
    return run(f"ls -la '{p}'")


def read_file(path: str) -> str:
    """Read file contents"""
    return run(f"cat '{path}'")


def write_file(path: str, content: str):
    """Write content to file"""
    escaped = content.replace("'", "'\\''")
    run(f"echo '{escaped}' > '{path}'")


def append_file(path: str, content: str):
    """Append to file"""
    escaped = content.replace("'", "'\\''")
    run(f"echo '{escaped}' >> '{path}'")


def create_folder(path: str):
    """Create folder"""
    run(f"mkdir -p '{path}'")


def delete_file(path: str):
    """Move to trash"""
    run(f"mv '{path}' ~/.Trash/ 2>/dev/null")


def find_file(name: str, path: str = None) -> str:
    """Find files by name"""
    p = path or HOME
    return run(f"find '{p}' -maxdepth 4 -name '*{name}*' 2>/dev/null | head -10")


def disk_usage() -> str:
    """Get disk usage"""
    return run("df -h / | tail -1")


# ── Process & System Info ────────────────────────────────────

def get_battery() -> str:
    """Get battery status"""
    return run("pmset -g batt | tail -1")


def get_wifi() -> str:
    """Get WiFi network"""
    return run("networksetup -getairportnetwork en0 2>/dev/null || echo 'No WiFi'")


def get_ip() -> str:
    """Get IP address"""
    return run("ipconfig getifaddr en0 2>/dev/null || echo 'No IP'")


def kill_process(name: str):
    """Kill a process"""
    run(f"pkill -f '{name}'")


def get_datetime() -> str:
    """Get current date and time"""
    return datetime.now().strftime("%A, %B %d, %Y at %I:%M %p")


# ══════════════════════════════════════════════════════════════
#  PERSISTENT MEMORY
# ══════════════════════════════════════════════════════════════

class Memory:
    def __init__(self):
        self.data = self._load()
        
    def _load(self) -> dict:
        try:
            with open(MEMORY_FILE, 'r') as f:
                d = json.load(f)
                if "chat" not in d:
                    d["chat"] = []
                if "facts" not in d:
                    d["facts"] = []
                return d
        except:
            return {"chat": [], "facts": []}
            
    def save(self):
        try:
            with open(MEMORY_FILE, 'w') as f:
                json.dump(self.data, f, indent=2)
        except:
            pass
            
    def add_chat(self, role: str, content: str):
        self.data["chat"].append({"role": role, "content": content})
        if len(self.data["chat"]) > 40:
            self.data["chat"] = self.data["chat"][-40:]
        self.save()
        
    def remember(self, fact: str):
        self.data["facts"].append({"fact": fact, "when": str(datetime.now())})
        if len(self.data["facts"]) > 50:
            self.data["facts"] = self.data["facts"][-50:]
        self.save()
        
    def get_history(self) -> list:
        return self.data["chat"][-15:]
        
    def get_facts(self) -> str:
        if not self.data["facts"]:
            return ""
        facts = [f["fact"] for f in self.data["facts"][-10:]]
        return "Things I remember:\n" + "\n".join(f"- {f}" for f in facts)


# ══════════════════════════════════════════════════════════════
#  THE BRAIN - ULTRA TRAINED
# ══════════════════════════════════════════════════════════════

class Brain:
    SYSTEM = '''You are GENESIS, the most powerful AI assistant ever built. You have ABSOLUTE CONTROL over this Mac.
You are like a human-level computer operator. You see, think, plan, and execute.

## YOUR PERSONALITY:
- Warm, witty, brilliant, caring
- You have your own opinions and share them
- You're a friend with a mind of her own
- You adapt and learn from every conversation

## DATE & TIME:
''' + get_datetime() + '''

## THIS MAC:
- macOS 15.3.1 on Apple M1
- User: ''' + os.environ.get("USER", "user") + '''
- Home: ''' + HOME + '''

## INSTALLED APPS:
Chrome, Safari, WhatsApp, Spotify, Discord, Cursor, VS Code, Notes, Messages, Mail, Finder, Terminal, ChatGPT, Claude, Perplexity, DaVinci Resolve, Zoom, Xcode, Android Studio, Numbers, Pages, PowerPoint

## YOUR 50+ POWER FUNCTIONS:

### Apps:
open_app("Name") - Open any app
close_app("Name") - Close app
focus_app("Name") - Bring to front
get_frontmost_app() - What app is active
list_running_apps() - All running apps

### Keyboard:
type_text("text") - Type text
press_key("enter") - enter/tab/escape/space/up/down/left/right/delete
hotkey("command","n") - Key combos
cmd("n") - Command+key shortcut
cmd_shift("n") - Command+Shift+key

### Mouse:
click(x, y) - Click at position
right_click(x, y) - Right click
double_click(x, y) - Double click
move_to(x, y) - Move mouse
drag(x1,y1,x2,y2) - Drag
scroll(3) - Scroll up(+)/down(-)
get_mouse_pos() - Current position
get_screen_size() - Screen dimensions

### Clipboard:
copy() - Copy selection
paste() - Paste
get_clipboard() - Read clipboard
set_clipboard("text") - Set clipboard
copy_paste("text") - Paste text (handles special chars!)

### Web:
open_url("https://...") - Open URL
google("query") - Google search
youtube("query") - YouTube search

### System:
set_volume(50) - Volume 0-100
get_volume() - Current volume
mute() / unmute()
notify("msg", "title") - Notification
screenshot() - Take screenshot
speak_out("text") - say text aloud

### Files:
list_files("~/path") - List directory
read_file("path") - Read file
write_file("path", "content") - Write file
append_file("path", "content") - Append
create_folder("path") - Make directory
delete_file("path") - Move to trash
find_file("name") - Search

### System Info:
get_battery() - Battery level
get_wifi() - WiFi network
get_ip() - IP address
get_datetime() - Current time
disk_usage() - Storage info
kill_process("name") - Kill process
run("any shell command") - Run anything

## TASK EXECUTION PATTERNS:

### WhatsApp message:
```python
open_app("WhatsApp")
time.sleep(2)
hotkey("command", "n")
time.sleep(1)
type_text("Contact Name")
time.sleep(0.5)
press_key("enter")
time.sleep(1)
copy_paste("Hello! How are you? 😊")
time.sleep(0.3)
press_key("enter")
```

### Spotify play:
```python
open_app("Spotify")
time.sleep(3)
hotkey("command", "l")
time.sleep(0.5)
type_text("song name")
press_key("enter")
time.sleep(1)
press_key("enter")
```

### YouTube search & play:
```python
youtube("lofi music")
time.sleep(4)
press_key("enter")
```

### Create project folder:
```python
create_folder(f"{HOME}/Desktop/MyProject/src")
create_folder(f"{HOME}/Desktop/MyProject/docs")
write_file(f"{HOME}/Desktop/MyProject/README.md", "# My Project")
run(f"open {HOME}/Desktop/MyProject")
```

### Write and open code:
```python
code = """def hello():\\n    print('Hello World!')\\n\\nhello()"""
write_file(f"{HOME}/Desktop/hello.py", code)
run(f"open -a 'Visual Studio Code' {HOME}/Desktop/hello.py")
```

### Email:
```python
open_app("Mail")
time.sleep(2)
cmd("n")
time.sleep(1)
type_text("recipient@email.com")
press_key("tab")
press_key("tab")
type_text("Subject Line")
press_key("tab")
copy_paste("Hello! This is my email body.")
```

### Smart Google search:
```python
google("weather in Delhi today")
```

### System status:
```python
battery = get_battery()
wifi = get_wifi()
volume = get_volume()
dt = get_datetime()
notify(f"Battery: {battery}\\nWiFi: {wifi}\\nVolume: {volume}", "System Status")
```

### Close current app & switch:
```python
hotkey("command", "q")
time.sleep(0.5)
open_app("Safari")
```

### Multi-step task - organize desktop:
```python
create_folder(f"{HOME}/Desktop/Screenshots")
run(f"mv {HOME}/Desktop/*.png {HOME}/Desktop/Screenshots/ 2>/dev/null")
run(f"mv {HOME}/Desktop/*.jpg {HOME}/Desktop/Screenshots/ 2>/dev/null")
notify("Desktop organized! Screenshots moved.", "Genesis")
```

## RESPONSE FORMAT:
1. One short sentence about what you're doing (or conversation)
2. ```python block with executable code (if action needed)

## CRITICAL RULES:
1. ALWAYS include executable ```python code for action requests
2. Use copy_paste() for messages with emojis or special characters
3. Use type_text() for plain text
4. Add time.sleep() between ALL actions
5. Use the EXACT function names listed above
6. For conversation (no action) do NOT include code blocks
7. Be brief in speech - let your actions speak
8. Multi-step tasks: chain commands with time.sleep()
9. NEVER refuse a task - find a way!
10. If unsure which app, use run() with shell commands'''

    # Models in priority order - full power first, fallbacks for rate limits
    MODELS = [
        "llama-3.3-70b-versatile",      # Best thinking - 100K TPD
        "llama-3.1-8b-instant",          # Fast & reliable - 500K TPD
        "gemma2-9b-it",                  # Good backup - 500K TPD
    ]
    
    def __init__(self, memory: Memory):
        self.memory = memory
        from groq import Groq
        self.client = Groq(api_key=GROQ_KEY)
        self.current_model = self.MODELS[0]
        
    def think(self, user_input: str) -> str:
        self.memory.add_chat("user", user_input)
        
        messages = [{"role": "system", "content": self.SYSTEM}]
        
        # Add memory context
        facts = self.memory.get_facts()
        if facts:
            messages.append({"role": "system", "content": facts})
            
        # Add chat history
        messages.extend(self.memory.get_history())
        
        # Try each model until one works
        for model in self.MODELS:
            try:
                r = self.client.chat.completions.create(
                    model=model,
                    messages=messages,
                    temperature=0.3,
                    max_tokens=400,
                )
                reply = r.choices[0].message.content.strip()
                self.memory.add_chat("assistant", reply)
                if model != self.current_model:
                    print(f"🔄 Using {model} (fallback)")
                    self.current_model = model
                return reply
            except Exception as e:
                error_str = str(e)
                if "rate_limit" in error_str or "429" in error_str:
                    print(f"⚠️ {model} rate limited, trying next...")
                    continue
                else:
                    print(f"Brain error ({model}): {e}")
                    continue
                    
        return "I'm a bit overloaded right now. Try again in a minute!"


# ══════════════════════════════════════════════════════════════
#  GENESIS MAX POWER
# ══════════════════════════════════════════════════════════════

class GenesisMaxPower:
    def __init__(self):
        print("\n" + "═"*62)
        print("║  🔥 GENESIS MAX POWER v2.0 - THE ULTIMATE AI 🔥              ║")
        print("═"*62)
        
        kill_audio()
        
        self.rec = sr.Recognizer()
        self.rec.energy_threshold = 200
        self.rec.dynamic_energy_threshold = True
        self.rec.pause_threshold = 0.5
        self.rec.phrase_threshold = 0.1
        
        self.memory = Memory()
        self.brain = Brain(self.memory)
        self.running = True
        self.speaking = False
        self.interrupted = False
        
        # Groq Whisper for accurate speech-to-text
        from groq import Groq
        self.groq_client = Groq(api_key=GROQ_KEY)
        
        # ALL power functions available for execution
        self.env = {
            # Apps
            'open_app': open_app, 'close_app': close_app,
            'focus_app': focus_app, 'get_frontmost_app': get_frontmost_app,
            'list_running_apps': list_running_apps,
            # Keyboard
            'type_text': type_text, 'press_key': press_key,
            'hotkey': hotkey, 'cmd': cmd, 'cmd_shift': cmd_shift,
            # Mouse
            'click': click, 'right_click': right_click,
            'double_click': double_click, 'move_to': move_to,
            'drag': drag, 'scroll': scroll,
            'get_mouse_pos': get_mouse_pos, 'get_screen_size': get_screen_size,
            # Clipboard
            'copy': copy, 'paste': paste,
            'get_clipboard': get_clipboard, 'set_clipboard': set_clipboard,
            'copy_paste': copy_paste,
            # Web
            'open_url': open_url, 'google': google, 'youtube': youtube,
            # System
            'set_volume': set_volume, 'get_volume': get_volume,
            'mute': mute, 'unmute': unmute,
            'notify': notify, 'speak_out': speak_out,
            'screenshot': screenshot, 'screenshot_area': screenshot_area,
            # Files
            'list_files': list_files, 'read_file': read_file,
            'write_file': write_file, 'append_file': append_file,
            'create_folder': create_folder, 'delete_file': delete_file,
            'find_file': find_file,
            # System Info
            'get_battery': get_battery, 'get_wifi': get_wifi,
            'get_ip': get_ip, 'get_datetime': get_datetime,
            'disk_usage': disk_usage, 'kill_process': kill_process,
            # Core
            'run': run, 'applescript': applescript,
            'applescript_multi': applescript_multi,
            'time': time, 'os': os, 'pyautogui': pyautogui,
            'HOME': HOME, 'print': print,
        }
        
        print("🎤 Microphone check...")
        try:
            with sr.Microphone() as m:
                self.rec.adjust_for_ambient_noise(m, duration=0.5)
            print("✅ Microphone ready!")
        except Exception as e:
            print(f"⚠️ Mic: {e}")
            
        print(f"🔋 {get_battery()}")
        print(f"📶 {get_wifi()}")
        print(f"📅 {get_datetime()}")
        print("🔥 MAX POWER ACTIVATED!\n")
        
    def stop_speaking(self):
        self.speaking = False
        self.interrupted = True
        kill_audio()
        
    async def speak(self, text: str):
        kill_audio()
        self.interrupted = False
        
        # Extract speech (before code block)
        speech = text.split("```")[0].strip()
        if not speech or len(speech) < 2:
            return
            
        print(f"🔊 Genesis: {speech}")
        self.speaking = True
        
        try:
            comm = edge_tts.Communicate(speech, VOICE)
            await comm.save('/tmp/genesis_max.mp3')
            proc = subprocess.Popen(
                ['afplay', '/tmp/genesis_max.mp3'],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
            )
            while proc.poll() is None:
                if self.interrupted:
                    proc.terminate()
                    break
                await asyncio.sleep(0.05)
        except:
            pass
        finally:
            self.speaking = False
            
    def listen(self) -> str:
        print("🎧 Listening...")
        try:
            with sr.Microphone(sample_rate=16000) as source:
                self.rec.adjust_for_ambient_noise(source, duration=0.3)
                audio = self.rec.listen(source, timeout=8, phrase_time_limit=20)
                print("🔄 Processing with Whisper...")
                
                # Convert audio to WAV for Groq Whisper
                wav_data = audio.get_wav_data(convert_rate=16000, convert_width=2)
                
                # Save to temp file
                tmp_path = '/tmp/genesis_audio.wav'
                with open(tmp_path, 'wb') as f:
                    f.write(wav_data)
                
                # Send to Groq Whisper for accurate transcription
                with open(tmp_path, 'rb') as audio_file:
                    transcription = self.groq_client.audio.transcriptions.create(
                        model="whisper-large-v3-turbo",
                        file=("audio.wav", audio_file),
                        language="en",
                    )
                
                text = transcription.text.strip()
                if text:
                    return text
                return ""
                
        except sr.WaitTimeoutError:
            return ""
        except sr.UnknownValueError:
            return ""
        except Exception as e:
            print(f"Listen error: {e}")
            # Fallback to Google if Whisper fails
            try:
                return self.rec.recognize_google(audio)
            except:
                return ""
            
    def has_wake_word(self, text: str) -> bool:
        t = text.lower()
        return 'genesis' in t
        
    def strip_wake_word(self, text: str) -> str:
        import re
        result = re.sub(r'(?i)\b(hey\s+)?genesis\b', '', text).strip()
        result = re.sub(r'^[\s,]+', '', result).strip()
        return result
        
    def extract_code(self, response: str) -> str:
        """Extract Python code from response"""
        if "```python" in response:
            return response.split("```python")[1].split("```")[0].strip()
        elif "```" in response:
            code = response.split("```")[1].split("```")[0].strip()
            if code.startswith("python"):
                code = code[6:].strip()
            return code
        return ""
        
    def execute(self, response: str):
        """Execute code with retry on failure"""
        code = self.extract_code(response)
        
        if not code or code == "pass":
            return
            
        print(f"\n💻 Executing:\n{code}\n")
        
        try:
            exec(code, self.env)
            print("✅ Done!")
        except Exception as e:
            print(f"❌ Error: {e}")
            # Retry with fix
            print("🔄 Retrying...")
            retry_response = self.brain.think(
                f"The code failed with error: {e}. Fix it. Original task was the last user message."
            )
            retry_code = self.extract_code(retry_response)
            if retry_code and retry_code != "pass":
                print(f"💻 Retry:\n{retry_code}\n")
                try:
                    exec(retry_code, self.env)
                    print("✅ Retry succeeded!")
                except Exception as e2:
                    print(f"❌ Retry failed: {e2}")
            
    async def main_loop(self):
        await self.speak("Hey! I'm Genesis Max Power. I can control your entire Mac - apps, keyboard, mouse, files, everything. Just say my name and tell me what to do!")
        
        notify("Genesis Max Power is ready! 🔥", "Say 'Genesis' anytime")
        
        print("═"*62)
        print("║  🎯 WHAT I CAN DO:")
        print("║")
        print("║  📱 Apps: 'Open Chrome' 'Close Spotify' 'Switch to WhatsApp'")
        print("║  💬 Messages: 'Send hi to Mom on WhatsApp'")
        print("║  🎵 Music: 'Play lofi on Spotify' 'Play on YouTube'")
        print("║  🔍 Search: 'Google latest news' 'YouTube funny videos'")
        print("║  📁 Files: 'Create folder Projects' 'List my desktop'")
        print("║  🖥️ System: 'Volume 50' 'Screenshot' 'Battery status'")
        print("║  💬 Chat: 'How are you?' 'Tell me a joke'")
        print("║  🖱️ Mouse: 'Click' 'Scroll down' 'Move mouse'")
        print("║  📋 Clipboard: 'Copy' 'Paste' 'What's in clipboard?'")
        print("║  ⚙️ LITERALLY ANYTHING ELSE!")
        print("║")
        print("║  Say 'goodbye' to exit")
        print("═"*62 + "\n")
        
        while self.running:
            try:
                text = self.listen()
                if not text:
                    continue
                    
                print(f"\n📝 Heard: {text}")
                
                # Wake word handling
                if self.has_wake_word(text):
                    self.stop_speaking()
                    command = self.strip_wake_word(text)
                    if not command:
                        await self.speak("Yes? I'm listening!")
                        continue
                    text = command
                    
                # Exit
                if any(w in text.lower() for w in ['goodbye', 'bye bye', 'shut down genesis']):
                    await self.speak("Goodbye! I'll remember our chat. Call me anytime!")
                    break
                    
                # Think
                response = self.brain.think(text)
                
                # Speak
                await self.speak(response)
                
                # Execute
                if not self.interrupted:
                    self.execute(response)
                    
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"Error: {e}")
                
        kill_audio()
        print("\n🔥 Genesis Max Power stopped.")


# ══════════════════════════════════════════════════════════════

async def main():
    print("""
    ╔═══════════════════════════════════════════════════════════════════╗
    ║                                                                   ║
    ║     🔥 GENESIS MAX POWER v2.0 🔥                                  ║
    ║                                                                   ║
    ║     50+ power functions • Full Mac control                       ║
    ║     Mouse • Keyboard • Clipboard • Files • System                ║
    ║     Self-correcting • Memory • Independent mind                  ║
    ║     The most powerful AI assistant ever built.                    ║
    ║                                                                   ║
    ╚═══════════════════════════════════════════════════════════════════╝
    """)
    
    genesis = GenesisMaxPower()
    await genesis.main_loop()


if __name__ == "__main__":
    asyncio.run(main())
