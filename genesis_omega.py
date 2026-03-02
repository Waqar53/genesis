#!/usr/bin/env python3
"""
GENESIS OMEGA - SELF-PROGRAMMING AI
The AI writes its OWN code to accomplish ANY task.
No hardcoded actions. Pure dynamic code generation.
"""

import asyncio
import subprocess
import sys
import os
import time
import traceback
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import speech_recognition as sr
import edge_tts

GROQ_KEY = os.getenv('GROQ_API_KEY', 'YOUR_GROQ_API_KEY')


class CodeGenerator:
    """AI that generates Python code to accomplish ANY task"""
    
    SYSTEM = """You are GENESIS, an AI that controls a Mac computer by WRITING PYTHON CODE.

When the user asks you to do something, you write Python code that accomplishes it.
You have access to these libraries (already imported):
- os, subprocess, time, webbrowser
- pyautogui (for keyboard/mouse control)

AVAILABLE PYAUTOGUI FUNCTIONS:
- pyautogui.hotkey('command', 'space')  # Open Spotlight
- pyautogui.write('text', interval=0.02)  # Type text
- pyautogui.press('enter')  # Press key
- pyautogui.click(x, y)  # Click position
- pyautogui.moveTo(x, y)  # Move mouse
- pyautogui.scroll(3)  # Scroll
- pyautogui.screenshot('/path/to/file.png')

COMMON PATTERNS:
1. Open app: pyautogui.hotkey('command','space'); time.sleep(0.4); pyautogui.write('AppName'); time.sleep(0.2); pyautogui.press('enter')
2. Open URL: webbrowser.open('https://example.com')
3. Run command: subprocess.run('command', shell=True)
4. Type text: pyautogui.write('text')
5. Keyboard shortcut: pyautogui.hotkey('command', 'c')

RESPOND WITH:
1. A brief spoken response (what you'll do)
2. Python code that accomplishes the task

FORMAT YOUR RESPONSE EXACTLY LIKE THIS:
SPEAK: I'm opening Chrome for you
CODE:
pyautogui.hotkey('command', 'space')
time.sleep(0.4)
pyautogui.write('Google Chrome')
time.sleep(0.2)
pyautogui.press('enter')

EXAMPLES:

User: "Open Safari and go to YouTube"
SPEAK: Opening Safari and going to YouTube
CODE:
pyautogui.hotkey('command', 'space')
time.sleep(0.4)
pyautogui.write('Safari')
time.sleep(0.2)
pyautogui.press('enter')
time.sleep(2)
pyautogui.hotkey('command', 'l')
time.sleep(0.2)
pyautogui.write('youtube.com', interval=0.01)
pyautogui.press('enter')

User: "Create a folder called Projects on desktop"
SPEAK: Creating Projects folder on your desktop
CODE:
os.makedirs(os.path.expanduser('~/Desktop/Projects'), exist_ok=True)

User: "What files are on my desktop?"
SPEAK: Let me check your desktop
CODE:
files = os.listdir(os.path.expanduser('~/Desktop'))
print("Files on Desktop:", files[:10])

User: "Search Google for latest AI news"
SPEAK: Searching for AI news
CODE:
webbrowser.open('https://www.google.com/search?q=latest+AI+news')

User: "Play a song on Spotify"
SPEAK: Opening Spotify to play music
CODE:
pyautogui.hotkey('command', 'space')
time.sleep(0.4)
pyautogui.write('Spotify')
time.sleep(0.2)
pyautogui.press('enter')
time.sleep(3)
pyautogui.press('space')

User: "Take a screenshot"
SPEAK: Taking screenshot
CODE:
pyautogui.hotkey('command', 'shift', '3')

User: "Close this window"
SPEAK: Closing window
CODE:
pyautogui.hotkey('command', 'w')

User: "How are you?"
SPEAK: I'm doing great! I'm ready to help you with anything on your computer.
CODE:
pass

IMPORTANT RULES:
- ALWAYS include both SPEAK: and CODE: sections
- Write clean, working Python code
- The code WILL be executed directly - make it safe
- Use time.sleep() between UI actions
- You can do ANYTHING - file operations, system commands, web browsing, app control
- Be creative! If user asks for something, figure out how to do it with code"""

    def __init__(self):
        from groq import Groq
        self.client = Groq(api_key=GROQ_KEY)
        self.history = []
        print("🧠 Code-generating brain online!")
        
    def generate(self, command: str) -> tuple:
        """Generate code to accomplish the task"""
        
        self.history.append({"role": "user", "content": command})
        
        # Keep history manageable
        if len(self.history) > 10:
            self.history = self.history[-10:]
            
        try:
            response = self.client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[{"role": "system", "content": self.SYSTEM}] + self.history,
                temperature=0.2,
                max_tokens=500,
            )
            
            content = response.choices[0].message.content.strip()
            self.history.append({"role": "assistant", "content": content})
            
            # Parse response
            speak = ""
            code = ""
            
            if "SPEAK:" in content and "CODE:" in content:
                parts = content.split("CODE:")
                speak_part = parts[0]
                code = parts[1].strip()
                
                if "SPEAK:" in speak_part:
                    speak = speak_part.split("SPEAK:")[1].strip()
                    
                # Clean code
                if code.startswith("```python"):
                    code = code[9:]
                if code.startswith("```"):
                    code = code[3:]
                if code.endswith("```"):
                    code = code[:-3]
                code = code.strip()
                
            else:
                speak = content[:100]
                code = "pass"
                
            return speak, code
            
        except Exception as e:
            print(f"Generation error: {e}")
            return "Let me try again", "pass"


class GenesisOmega:
    """Self-programming AI assistant"""
    
    def __init__(self):
        print("\n" + "="*60)
        print("🌌 GENESIS OMEGA - SELF-PROGRAMMING AI 🌌")
        print("="*60)
        
        self.recognizer = sr.Recognizer()
        self.brain = CodeGenerator()
        self.running = True
        
        # Pre-import for code execution
        self.exec_globals = {
            'os': __import__('os'),
            'subprocess': __import__('subprocess'),
            'time': __import__('time'),
            'webbrowser': __import__('webbrowser'),
            'pyautogui': __import__('pyautogui'),
            'Path': Path,
        }
        
        # Configure pyautogui
        import pyautogui
        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 0.1
        
        print("🎯 I write my own code to do ANYTHING you ask!")
        print("="*60 + "\n")
        
    async def speak(self, text: str, wait: bool = True):
        """Speak to user"""
        print(f"🔊 Genesis: {text}")
        try:
            subprocess.run(['pkill', '-9', 'afplay'], capture_output=True)
            communicate = edge_tts.Communicate(text, 'en-US-GuyNeural')
            await communicate.save('/tmp/omega.mp3')
            if wait:
                proc = await asyncio.create_subprocess_exec('afplay', '/tmp/omega.mp3')
                await proc.wait()
            else:
                subprocess.Popen(['afplay', '/tmp/omega.mp3'])
        except:
            pass
            
    def listen(self) -> str:
        """Listen for voice command"""
        try:
            with sr.Microphone() as mic:
                self.recognizer.adjust_for_ambient_noise(mic, duration=0.2)
                print("🎧 Listening...")
                audio = self.recognizer.listen(mic, timeout=10, phrase_time_limit=20)
            print("🔄 Processing speech...")
            return self.recognizer.recognize_google(audio)
        except Exception as e:
            return ""
            
    def execute_code(self, code: str) -> bool:
        """Execute the generated Python code"""
        print(f"\n💻 Executing:\n{'-'*40}")
        print(code)
        print(f"{'-'*40}\n")
        
        try:
            exec(code, self.exec_globals)
            print("✅ Code executed successfully!")
            return True
        except Exception as e:
            print(f"❌ Execution error: {e}")
            traceback.print_exc()
            return False
            
    async def run(self):
        """Main loop"""
        
        await self.speak("Genesis Omega online. I can do anything you ask - I write my own code!", wait=True)
        
        print("\n" + "="*60)
        print("🌌 I GENERATE CODE FOR ANY TASK!")
        print("   Examples:")
        print("   • 'Open Chrome and search for news'")
        print("   • 'Create a file called notes.txt'")
        print("   • 'Show what's on my desktop'")
        print("   • 'Open Terminal and run a command'")
        print("   • 'Play music on Spotify'")
        print("   • LITERALLY ANYTHING ELSE!")
        print("   Say 'stop' to exit")
        print("="*60 + "\n")
        
        while self.running:
            try:
                cmd = self.listen()
                if not cmd:
                    continue
                    
                print(f"\n📝 You said: {cmd}")
                
                # Exit check
                if any(w in cmd.lower() for w in ['stop', 'exit', 'quit', 'goodbye']):
                    await self.speak("Goodbye!", wait=False)
                    break
                    
                # Generate code
                print("🧠 Generating code...")
                speak_text, code = self.brain.generate(cmd)
                
                # Speak what we're doing
                await self.speak(speak_text, wait=False)
                time.sleep(0.5)
                
                # Execute the generated code
                if code and code != "pass":
                    self.execute_code(code)
                    
            except KeyboardInterrupt:
                await self.speak("Goodbye!", wait=False)
                break
            except Exception as e:
                print(f"Error: {e}")
                traceback.print_exc()
                
        print("\n✅ Genesis Omega stopped.")


async def main():
    print("""
    ╔════════════════════════════════════════════════════════════════╗
    ║                                                                ║
    ║     🌌 GENESIS OMEGA - THE SELF-PROGRAMMING AI 🌌             ║
    ║                                                                ║
    ║     I don't have hardcoded actions.                            ║
    ║     I WRITE MY OWN CODE to accomplish any task.                ║
    ║     Tell me what to do, and I'll figure it out.                ║
    ║                                                                ║
    ╚════════════════════════════════════════════════════════════════╝
    """)
    
    genesis = GenesisOmega()
    await genesis.run()


if __name__ == "__main__":
    asyncio.run(main())
