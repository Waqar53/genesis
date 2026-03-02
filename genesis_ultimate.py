#!/usr/bin/env python3
"""
GENESIS ULTIMATE - Autonomous AI Agent
Uses AI brain to ACTUALLY DO anything you say!
Generates and executes code dynamically to accomplish ANY task.
"""

import asyncio
import subprocess
import sys
import os
import json
import time
import webbrowser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import speech_recognition as sr
import edge_tts
import pyautogui

# Safety settings for PyAutoGUI
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.3

# Groq API
GROQ_API_KEY = os.getenv('GROQ_API_KEY', 'YOUR_GROQ_API_KEY')


class AutonomousExecutor:
    """Executes any action on the computer"""
    
    def __init__(self):
        self.screen_width, self.screen_height = pyautogui.size()
        print(f"🖥️ Screen: {self.screen_width}x{self.screen_height}")
        
    def type_text(self, text: str, interval: float = 0.02):
        """Type text using keyboard"""
        pyautogui.write(text, interval=interval)
        
    def press_key(self, key: str):
        """Press a single key"""
        pyautogui.press(key)
        
    def hotkey(self, *keys):
        """Press key combination like cmd+space"""
        pyautogui.hotkey(*keys)
        
    def click(self, x: int = None, y: int = None):
        """Click at position or current mouse position"""
        if x and y:
            pyautogui.click(x, y)
        else:
            pyautogui.click()
            
    def move_mouse(self, x: int, y: int):
        """Move mouse to position"""
        pyautogui.moveTo(x, y, duration=0.2)
        
    def scroll(self, amount: int):
        """Scroll up (positive) or down (negative)"""
        pyautogui.scroll(amount)
        
    def screenshot(self, path: str = "/tmp/screen.png"):
        """Take a screenshot"""
        pyautogui.screenshot(path)
        return path
        
    def run_command(self, command: str) -> str:
        """Run a shell command"""
        try:
            result = subprocess.run(
                command, shell=True, capture_output=True, text=True, timeout=30
            )
            return result.stdout + result.stderr
        except Exception as e:
            return str(e)
            
    def open_app_spotlight(self, app_name: str):
        """Open app using Spotlight (most reliable on Mac)"""
        pyautogui.hotkey('command', 'space')
        time.sleep(0.5)
        pyautogui.write(app_name, interval=0.02)
        time.sleep(0.3)
        pyautogui.press('enter')
        time.sleep(1)
        
    def close_current_app(self):
        """Close the current app"""
        pyautogui.hotkey('command', 'q')
        
    def new_tab(self):
        """Open new browser tab"""
        pyautogui.hotkey('command', 't')
        
    def close_tab(self):
        """Close current tab"""
        pyautogui.hotkey('command', 'w')
        
    def go_to_url(self, url: str):
        """Navigate to URL in browser"""
        pyautogui.hotkey('command', 'l')  # Focus address bar
        time.sleep(0.2)
        pyautogui.hotkey('command', 'a')  # Select all
        pyautogui.write(url, interval=0.01)
        pyautogui.press('enter')
        
    def search_google(self, query: str):
        """Search Google in browser"""
        self.go_to_url(f"https://google.com/search?q={query.replace(' ', '+')}")
        
    def copy(self):
        """Copy selected text"""
        pyautogui.hotkey('command', 'c')
        
    def paste(self):
        """Paste from clipboard"""
        pyautogui.hotkey('command', 'v')
        
    def select_all(self):
        """Select all"""
        pyautogui.hotkey('command', 'a')
        
    def undo(self):
        """Undo"""
        pyautogui.hotkey('command', 'z')
        
    def save(self):
        """Save file"""
        pyautogui.hotkey('command', 's')


class GeniusBrain:
    """AI Brain that can figure out how to do ANYTHING"""
    
    SYSTEM_PROMPT = """You are GENESIS, an autonomous AI that controls a Mac computer.
Your job is to understand what the user wants and generate the EXACT actions to do it.

YOU CAN CONTROL THE COMPUTER WITH THESE ACTIONS:
- open_app: Open any app using Spotlight
- type: Type text on keyboard
- press: Press a key (enter, tab, escape, up, down, left, right, space, delete, etc.)
- hotkey: Press key combo like ["command", "c"] for copy
- click: Click at position or current position
- url: Go to a URL in browser
- search: Search Google
- command: Run a terminal/shell command
- wait: Wait for seconds
- speak: Say something to user

ALWAYS respond with JSON array of actions:
{"speak": "message to user", "actions": [
  {"type": "open_app", "app": "Chrome"},
  {"type": "wait", "seconds": 2},
  {"type": "url", "url": "youtube.com"},
  {"type": "type", "text": "lofi music"},
  {"type": "press", "key": "enter"}
]}

EXAMPLES:

User: "Open YouTube and search for lofi music"
{"speak": "Opening YouTube and searching for lofi music", "actions": [
  {"type": "open_app", "app": "Google Chrome"},
  {"type": "wait", "seconds": 2},
  {"type": "url", "url": "youtube.com"},
  {"type": "wait", "seconds": 2},
  {"type": "hotkey", "keys": ["command", "k"]},
  {"type": "type", "text": "lofi music"},
  {"type": "press", "key": "enter"}
]}

User: "Create a new folder on desktop called Projects"
{"speak": "Creating a folder called Projects on your desktop", "actions": [
  {"type": "command", "cmd": "mkdir -p ~/Desktop/Projects"},
  {"type": "speak", "text": "Done! The folder is created."}
]}

User: "Open Notes and write a reminder to buy groceries"
{"speak": "Opening Notes and writing your reminder", "actions": [
  {"type": "open_app", "app": "Notes"},
  {"type": "wait", "seconds": 2},
  {"type": "hotkey", "keys": ["command", "n"]},
  {"type": "type", "text": "Reminder: Buy groceries"},
  {"type": "hotkey", "keys": ["command", "s"]}
]}

User: "What's 25 times 48?"
{"speak": "25 times 48 equals 1200", "actions": []}

User: "Play some music on Spotify"
{"speak": "Opening Spotify to play music", "actions": [
  {"type": "open_app", "app": "Spotify"},
  {"type": "wait", "seconds": 3},
  {"type": "press", "key": "space"}
]}

User: "Close this window"
{"speak": "Closing the window", "actions": [
  {"type": "hotkey", "keys": ["command", "w"]}
]}

User: "Take a screenshot"
{"speak": "Taking a screenshot", "actions": [
  {"type": "hotkey", "keys": ["command", "shift", "3"]}
]}

User: "Show me the weather"
{"speak": "Searching for weather", "actions": [
  {"type": "open_app", "app": "Google Chrome"},
  {"type": "wait", "seconds": 2},
  {"type": "search", "query": "weather today"}
]}

IMPORTANT:
- Always respond with valid JSON
- Break complex tasks into small steps
- Add wait times between app opens
- You can do ANYTHING on the computer through these actions
- For conversations (jokes, questions, advice), just use speak with empty actions
- Be creative in solving tasks!"""

    def __init__(self):
        self.history = []
        from groq import Groq
        self.client = Groq(api_key=GROQ_API_KEY)
        print("🧠 Genius brain activated!")
        
    def think(self, user_input: str) -> dict:
        """Figure out what to do"""
        self.history.append({"role": "user", "content": user_input})
        
        if len(self.history) > 20:
            self.history = self.history[-20:]
            
        try:
            response = self.client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[{"role": "system", "content": self.SYSTEM_PROMPT}] + self.history,
                temperature=0.3,
                max_tokens=500,
            )
            
            content = response.choices[0].message.content.strip()
            self.history.append({"role": "assistant", "content": content})
            
            # Clean JSON
            if "```" in content:
                content = content.split("```")[1]
                if content.startswith("json"):
                    content = content[4:]
                content = content.strip()
                
            return json.loads(content)
            
        except Exception as e:
            print(f"🧠 Error: {e}")
            return {"speak": "Sorry, let me try again. What did you want me to do?", "actions": []}


class GenesisUltimate:
    """The Ultimate Autonomous AI Assistant"""
    
    def __init__(self):
        print("\n" + "="*60)
        print("⚡ GENESIS ULTIMATE - Autonomous Computer Control ⚡")
        print("="*60)
        
        self.recognizer = sr.Recognizer()
        self.executor = AutonomousExecutor()
        self.brain = GeniusBrain()
        self.running = True
        self.audio_lock = asyncio.Lock()
        
        print("✅ I can now do ANYTHING you say!\n")
        
    async def speak(self, text: str):
        """Speak to user"""
        async with self.audio_lock:
            print(f"🔊 Genesis: {text}")
            try:
                subprocess.run(['pkill', '-9', 'afplay'], capture_output=True)
                communicate = edge_tts.Communicate(text, 'en-US-GuyNeural')
                await communicate.save('/tmp/genesis_voice.mp3')
                proc = await asyncio.create_subprocess_exec(
                    'afplay', '/tmp/genesis_voice.mp3',
                    stdout=asyncio.subprocess.DEVNULL,
                    stderr=asyncio.subprocess.DEVNULL
                )
                await proc.wait()
            except:
                pass
            
    def listen(self) -> str:
        """Listen for voice"""
        try:
            with sr.Microphone() as mic:
                self.recognizer.adjust_for_ambient_noise(mic, duration=0.3)
                print("🎧 Listening...")
                audio = self.recognizer.listen(mic, timeout=10, phrase_time_limit=20)
            print("🔄 Processing...")
            return self.recognizer.recognize_google(audio)
        except:
            return ""
            
    async def execute_actions(self, actions: list):
        """Execute a list of actions"""
        for action in actions:
            action_type = action.get("type", "")
            
            try:
                if action_type == "open_app":
                    app = action.get("app", "")
                    print(f"  ▶ Opening {app}")
                    self.executor.open_app_spotlight(app)
                    
                elif action_type == "type":
                    text = action.get("text", "")
                    print(f"  ▶ Typing: {text[:30]}...")
                    self.executor.type_text(text)
                    
                elif action_type == "press":
                    key = action.get("key", "")
                    print(f"  ▶ Pressing {key}")
                    self.executor.press_key(key)
                    
                elif action_type == "hotkey":
                    keys = action.get("keys", [])
                    print(f"  ▶ Hotkey: {'+'.join(keys)}")
                    self.executor.hotkey(*keys)
                    
                elif action_type == "click":
                    x, y = action.get("x"), action.get("y")
                    print(f"  ▶ Clicking")
                    self.executor.click(x, y)
                    
                elif action_type == "url":
                    url = action.get("url", "")
                    print(f"  ▶ Going to {url}")
                    self.executor.go_to_url(url)
                    
                elif action_type == "search":
                    query = action.get("query", "")
                    print(f"  ▶ Searching: {query}")
                    self.executor.search_google(query)
                    
                elif action_type == "command":
                    cmd = action.get("cmd", "")
                    print(f"  ▶ Running: {cmd}")
                    result = self.executor.run_command(cmd)
                    print(f"    Result: {result[:100]}")
                    
                elif action_type == "wait":
                    seconds = action.get("seconds", 1)
                    print(f"  ▶ Waiting {seconds}s")
                    await asyncio.sleep(seconds)
                    
                elif action_type == "speak":
                    text = action.get("text", "")
                    await self.speak(text)
                    
            except Exception as e:
                print(f"  ❌ Action error: {e}")
                
    async def run(self):
        """Main loop"""
        await self.speak("I'm Genesis Ultimate. I can control your entire computer. Just tell me what to do!")
        
        print("="*60)
        print("🚀 I CAN DO ANYTHING! Examples:")
        print("   • 'Open YouTube and play lofi music'")
        print("   • 'Create a folder on my desktop'")
        print("   • 'Search for news about AI'")
        print("   • 'Open Notes and write a reminder'")
        print("   • 'Take a screenshot'")
        print("   • 'Close this window'")
        print("   Say 'goodbye' to exit")
        print("="*60 + "\n")
        
        while self.running:
            try:
                cmd = self.listen()
                if not cmd:
                    continue
                    
                print(f"\n📝 You: {cmd}\n")
                
                if any(w in cmd.lower() for w in ['goodbye', 'bye', 'exit', 'stop listening']):
                    await self.speak("Goodbye! I'll be here when you need me.")
                    break
                    
                print("🧠 Figuring out what to do...")
                result = self.brain.think(cmd)
                
                # Speak response
                speak_text = result.get("speak", "")
                if speak_text:
                    await self.speak(speak_text)
                    
                # Execute actions
                actions = result.get("actions", [])
                if actions:
                    print(f"⚡ Executing {len(actions)} actions...")
                    await self.execute_actions(actions)
                    print("✅ Done!")
                    
            except KeyboardInterrupt:
                await self.speak("Goodbye!")
                break
            except Exception as e:
                print(f"Error: {e}")


async def main():
    print("""
    ╔═══════════════════════════════════════════════════════════════════╗
    ║                                                                   ║
    ║     ⚡ GENESIS ULTIMATE - AUTONOMOUS COMPUTER CONTROL ⚡          ║
    ║                                                                   ║
    ║     I can control your ENTIRE computer with my voice!             ║
    ║     Open apps, browse web, type, click, create files, ANYTHING!   ║
    ║                                                                   ║
    ╚═══════════════════════════════════════════════════════════════════╝
    """)
    
    genesis = GenesisUltimate()
    await genesis.run()


if __name__ == "__main__":
    asyncio.run(main())
