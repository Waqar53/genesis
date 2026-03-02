#!/usr/bin/env python3
"""
GENESIS X - DIRECT ACTION AI
No BS. You speak, it DOES. Maximum execution, minimum talk.
"""

import asyncio
import subprocess
import sys
import os
import time
import webbrowser
import re
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import speech_recognition as sr
import edge_tts
import pyautogui

# Configure PyAutoGUI
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.2

GROQ_KEY = os.getenv('GROQ_API_KEY', 'YOUR_GROQ_API_KEY')


class DirectExecutor:
    """Executes actions DIRECTLY on the computer"""
    
    @staticmethod
    def spotlight(app: str):
        """Open app via Spotlight - WORKS ALWAYS"""
        pyautogui.hotkey('command', 'space')
        time.sleep(0.4)
        pyautogui.write(app, interval=0.02)
        time.sleep(0.2)
        pyautogui.press('enter')
        time.sleep(1.5)
        
    @staticmethod
    def close_app():
        """Close current app"""
        pyautogui.hotkey('command', 'q')
        
    @staticmethod
    def type_text(text: str):
        """Type text"""
        pyautogui.write(text, interval=0.02)
        
    @staticmethod
    def press(key: str):
        """Press a key"""
        pyautogui.press(key)
        
    @staticmethod
    def hotkey(*keys):
        """Press hotkey combo"""
        pyautogui.hotkey(*keys)
        
    @staticmethod
    def run_cmd(cmd: str) -> str:
        """Run shell command"""
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=30)
        return result.stdout + result.stderr
        
    @staticmethod
    def browser_url(url: str):
        """Open URL in browser"""
        if not url.startswith('http'):
            url = f'https://{url}'
        webbrowser.open(url)
        
    @staticmethod
    def google_search(query: str):
        """Search Google"""
        webbrowser.open(f"https://www.google.com/search?q={query.replace(' ', '+')}")
        
    @staticmethod
    def youtube_search(query: str):
        """Search YouTube"""
        webbrowser.open(f"https://www.youtube.com/results?search_query={query.replace(' ', '+')}")
        
    @staticmethod
    def screenshot():
        """Take screenshot"""
        pyautogui.hotkey('command', 'shift', '3')
        
    @staticmethod
    def new_tab():
        pyautogui.hotkey('command', 't')
        
    @staticmethod
    def close_tab():
        pyautogui.hotkey('command', 'w')
        
    @staticmethod
    def copy():
        pyautogui.hotkey('command', 'c')
        
    @staticmethod
    def paste():
        pyautogui.hotkey('command', 'v')
        
    @staticmethod
    def save():
        pyautogui.hotkey('command', 's')
        
    @staticmethod
    def undo():
        pyautogui.hotkey('command', 'z')
        
    @staticmethod
    def select_all():
        pyautogui.hotkey('command', 'a')
        
    @staticmethod 
    def minimize():
        pyautogui.hotkey('command', 'm')
        
    @staticmethod
    def maximize():
        pyautogui.hotkey('command', 'ctrl', 'f')
        
    @staticmethod
    def switch_app():
        pyautogui.hotkey('command', 'tab')
        

class SmartBrain:
    """AI that understands intent and returns DIRECT actions"""
    
    def __init__(self):
        from groq import Groq
        self.client = Groq(api_key=GROQ_KEY)
        
    def understand(self, command: str) -> dict:
        """Understand command and return action"""
        
        prompt = f"""You control a Mac computer. Understand this command and return the action.

COMMAND: "{command}"

Return JSON with:
- "action": one of [open_app, close_app, type, search, youtube, url, screenshot, command, hotkey, press, none]
- "target": the app name, text to type, search query, URL, shell command, key(s) to press
- "say": brief response (5 words max)

EXAMPLES:
"open chrome" → {{"action": "open_app", "target": "Google Chrome", "say": "Opening Chrome"}}
"search for weather" → {{"action": "search", "target": "weather today", "say": "Searching weather"}}
"play music on youtube" → {{"action": "youtube", "target": "music", "say": "Opening YouTube music"}}
"go to github" → {{"action": "url", "target": "github.com", "say": "Opening GitHub"}}
"take screenshot" → {{"action": "screenshot", "target": "", "say": "Screenshot taken"}}
"create folder test" → {{"action": "command", "target": "mkdir -p ~/Desktop/test", "say": "Folder created"}}
"close this" → {{"action": "close_app", "target": "", "say": "Closing"}}
"type hello world" → {{"action": "type", "target": "hello world", "say": "Typing"}}
"open notes and write reminder" → {{"action": "open_app", "target": "Notes", "say": "Opening Notes"}}
"save file" → {{"action": "hotkey", "target": "command,s", "say": "Saving"}}
"how are you" → {{"action": "none", "target": "", "say": "I'm great! Ask me to do something!"}}

Return ONLY valid JSON, no explanation."""

        try:
            response = self.client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.1,
                max_tokens=100,
            )
            
            content = response.choices[0].message.content.strip()
            
            # Clean JSON
            if '```' in content:
                content = content.split('```')[1].replace('json', '').strip()
            
            import json
            return json.loads(content)
            
        except Exception as e:
            print(f"Brain error: {e}")
            return {"action": "none", "target": "", "say": "Let me try again"}


class GenesisX:
    """The ULTIMATE action-focused AI"""
    
    def __init__(self):
        print("\n" + "="*60)
        print("⚡ GENESIS X - MAXIMUM ACTION ⚡")
        print("="*60)
        
        self.recognizer = sr.Recognizer()
        self.executor = DirectExecutor()
        self.brain = SmartBrain()
        self.running = True
        
        print("🎯 I DO, not just talk.")
        print("="*60 + "\n")
        
    async def speak(self, text: str, wait: bool = True):
        """Quick speak"""
        print(f"🔊 {text}")
        try:
            subprocess.run(['pkill', '-9', 'afplay'], capture_output=True)
            communicate = edge_tts.Communicate(text, 'en-US-GuyNeural')
            await communicate.save('/tmp/g.mp3')
            if wait:
                proc = await asyncio.create_subprocess_exec('afplay', '/tmp/g.mp3')
                await proc.wait()
            else:
                subprocess.Popen(['afplay', '/tmp/g.mp3'])
        except:
            pass
            
    def listen(self) -> str:
        """Listen for command"""
        try:
            with sr.Microphone() as mic:
                self.recognizer.adjust_for_ambient_noise(mic, duration=0.2)
                print("🎧 Listening...")
                audio = self.recognizer.listen(mic, timeout=8, phrase_time_limit=15)
            print("Processing...")
            return self.recognizer.recognize_google(audio)
        except:
            return ""
            
    def execute(self, action: str, target: str):
        """Execute the action DIRECTLY"""
        
        print(f"⚡ Executing: {action} → {target}")
        
        try:
            if action == "open_app":
                self.executor.spotlight(target)
                
            elif action == "close_app":
                self.executor.close_app()
                
            elif action == "type":
                self.executor.type_text(target)
                
            elif action == "search":
                self.executor.google_search(target)
                
            elif action == "youtube":
                self.executor.youtube_search(target)
                
            elif action == "url":
                self.executor.browser_url(target)
                
            elif action == "screenshot":
                self.executor.screenshot()
                
            elif action == "command":
                result = self.executor.run_cmd(target)
                print(f"   Result: {result[:100]}")
                
            elif action == "hotkey":
                keys = target.split(',')
                self.executor.hotkey(*keys)
                
            elif action == "press":
                self.executor.press(target)
                
            elif action == "new_tab":
                self.executor.new_tab()
                
            elif action == "close_tab":
                self.executor.close_tab()
                
            print("✅ Done!")
            return True
            
        except Exception as e:
            print(f"❌ Error: {e}")
            return False
            
    async def run(self):
        """Main loop - PURE ACTION"""
        
        await self.speak("Genesis X ready. Give me commands!", wait=True)
        
        print("\n" + "="*60)
        print("🎯 DIRECT COMMANDS:")
        print("   'Open Chrome'")
        print("   'Search for AI news'")
        print("   'Play music on YouTube'")  
        print("   'Take screenshot'")
        print("   'Create folder Projects on desktop'")
        print("   'Open Notes'")
        print("   'Go to Twitter'")
        print("   Say 'stop' to exit")
        print("="*60 + "\n")
        
        while self.running:
            try:
                cmd = self.listen()
                if not cmd:
                    continue
                    
                print(f"\n📝 You: {cmd}")
                
                # Quick exit
                if any(w in cmd.lower() for w in ['stop', 'exit', 'quit', 'bye']):
                    await self.speak("Goodbye!", wait=False)
                    break
                    
                # Get action from AI
                result = self.brain.understand(cmd)
                
                action = result.get("action", "none")
                target = result.get("target", "")
                say = result.get("say", "Done")
                
                # Speak briefly and execute
                if action != "none":
                    await self.speak(say, wait=False)
                    time.sleep(0.3)
                    self.execute(action, target)
                else:
                    await self.speak(say, wait=True)
                    
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"Error: {e}")
                
        print("\n✅ Genesis X stopped.")


async def main():
    print("""
    ╔═══════════════════════════════════════════════════════════════╗
    ║                                                               ║
    ║     ⚡ GENESIS X - PURE ACTION MODE ⚡                        ║
    ║                                                               ║
    ║     You speak. I DO.                                          ║
    ║     No excess talk. Maximum execution.                        ║
    ║                                                               ║
    ╚═══════════════════════════════════════════════════════════════╝
    """)
    
    genesis = GenesisX()
    await genesis.run()


if __name__ == "__main__":
    asyncio.run(main())
