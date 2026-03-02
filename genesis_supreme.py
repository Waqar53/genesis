#!/usr/bin/env python3
"""
GENESIS SUPREME - FULL SYSTEM CONTROL
Uses AppleScript + PyAutoGUI + Shell for MAXIMUM Mac control
Generates code dynamically for ANY task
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


def check_accessibility():
    """Check and request accessibility permissions"""
    print("🔐 Checking system permissions...")
    
    # Try a simple pyautogui action to test permissions
    try:
        import pyautogui
        pyautogui.position()
        print("✅ Accessibility permissions OK!")
        return True
    except Exception as e:
        print(f"⚠️ Accessibility permission needed!")
        print("   Go to: System Settings → Privacy & Security → Accessibility")
        print("   Add and enable Terminal (or your Python app)")
        
        # Open accessibility settings
        subprocess.run([
            'osascript', '-e',
            'tell application "System Preferences" to reveal anchor "Privacy_Accessibility" of pane id "com.apple.preference.security"'
        ], capture_output=True)
        subprocess.run(['open', 'x-apple.systempreferences:com.apple.preference.security?Privacy_Accessibility'])
        
        return False


def applescript(script: str) -> str:
    """Run AppleScript - powerful Mac control"""
    result = subprocess.run(['osascript', '-e', script], capture_output=True, text=True)
    return result.stdout.strip()


def shell(cmd: str) -> str:
    """Run shell command"""
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=60)
    return result.stdout + result.stderr


class SupremeBrain:
    """AI brain with FULL Mac control knowledge"""
    
    SYSTEM = """You are GENESIS SUPREME, the most powerful AI assistant for Mac.
You have THREE ways to control the Mac:
1. AppleScript (via osascript) - for app control, GUI scripting
2. Shell commands - for file operations, system tasks
3. PyAutoGUI - for keyboard/mouse control

RESPOND WITH EXECUTABLE PYTHON CODE that uses these methods:

## APPLESCRIPT (Most powerful for Mac!)
applescript('''
    tell application "Safari" to activate
    tell application "Safari" to open location "https://google.com"
''')

applescript('tell application "Finder" to open folder "Desktop" of home')
applescript('tell application "System Events" to keystroke "v" using command down')
applescript('set volume output volume 50')
applescript('display notification "Hello" with title "Genesis"')

## SHELL COMMANDS
shell("open -a 'Google Chrome'")
shell("open https://youtube.com")
shell("mkdir -p ~/Desktop/NewFolder")
shell("ls ~/Desktop")
shell("open .")
shell("say 'Hello world'")

## PYAUTOGUI (for keyboard/mouse)
import pyautogui
pyautogui.hotkey('command', 'space')  # Spotlight
pyautogui.write('text')  # Type
pyautogui.press('enter')  # Press key
pyautogui.click()  # Click

FORMAT YOUR RESPONSE:
SAY: Brief response to speak
CODE:
<your python code here>

EXAMPLES:

User: "Open Chrome"
SAY: Opening Chrome
CODE:
shell("open -a 'Google Chrome'")

User: "Go to YouTube"
SAY: Opening YouTube
CODE:
shell("open https://youtube.com")

User: "Search Google for AI news"
SAY: Searching for AI news
CODE:
shell("open 'https://google.com/search?q=AI+news'")

User: "Create a folder called Work on desktop"
SAY: Creating Work folder
CODE:
shell("mkdir -p ~/Desktop/Work")
shell("open ~/Desktop/Work")

User: "What's on my desktop?"
SAY: Let me check your desktop
CODE:
files = shell("ls ~/Desktop")
print("Desktop files:", files)

User: "Open Finder"
SAY: Opening Finder
CODE:
shell("open -a Finder")

User: "Play music on Spotify"
SAY: Opening Spotify
CODE:
shell("open -a Spotify")
time.sleep(3)
import pyautogui
pyautogui.press('space')

User: "Take a screenshot"
SAY: Taking screenshot
CODE:
shell("screencapture ~/Desktop/screenshot.png")

User: "Set volume to 50%"
SAY: Setting volume
CODE:
applescript("set volume output volume 50")

User: "Show notification"
SAY: Showing notification
CODE:
applescript('display notification "Hello from Genesis!" with title "Genesis Supreme"')

User: "Open Notes and write a reminder"
SAY: Opening Notes to write reminder
CODE:
shell("open -a Notes")
time.sleep(2)
applescript('''
    tell application "Notes"
        activate
        tell account "iCloud"
            make new note at folder "Notes" with properties {body:"Reminder: Check tasks"}
        end tell
    end tell
''')

User: "Close current app"
SAY: Closing
CODE:
applescript('tell application "System Events" to keystroke "q" using command down')

User: "Switch to next app"
SAY: Switching app
CODE:
applescript('tell application "System Events" to keystroke tab using command down')

User: "Hello, how are you?"
SAY: I'm great! I have full control of your Mac. What would you like me to do?
CODE:
pass

RULES:
- ALWAYS include both SAY: and CODE: sections
- shell("open -a 'AppName'") is the BEST way to open apps
- shell("open URL") is the BEST way to open websites
- Use AppleScript for complex app interactions
- You can do LITERALLY ANYTHING on this Mac
- Be creative and figure out solutions!"""

    def __init__(self):
        from groq import Groq
        self.client = Groq(api_key=GROQ_KEY)
        print("🧠 Supreme brain online with full Mac access!")
        
    def generate(self, command: str) -> tuple:
        """Generate code for the task"""
        try:
            response = self.client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                    {"role": "system", "content": self.SYSTEM},
                    {"role": "user", "content": command}
                ],
                temperature=0.1,
                max_tokens=600,
            )
            
            content = response.choices[0].message.content.strip()
            
            # Parse
            say = ""
            code = ""
            
            if "SAY:" in content and "CODE:" in content:
                parts = content.split("CODE:")
                say = parts[0].split("SAY:")[-1].strip()
                code = parts[1].strip()
                
                # Clean code
                if code.startswith("```python"):
                    code = code[9:]
                if code.startswith("```"):
                    code = code[3:]
                if code.endswith("```"):
                    code = code[:-3]
                code = code.strip()
            else:
                say = content[:100]
                code = "pass"
                
            return say, code
            
        except Exception as e:
            print(f"Brain error: {e}")
            return "Let me try again", "pass"


class GenesisSupreme:
    """The supreme Mac controller"""
    
    def __init__(self):
        print("\n" + "="*60)
        print("👑 GENESIS SUPREME - FULL MAC CONTROL 👑")
        print("="*60)
        
        # Check permissions
        check_accessibility()
        
        self.recognizer = sr.Recognizer()
        self.brain = SupremeBrain()
        self.running = True
        
        # Global scope for code execution
        self.exec_globals = {
            'os': os,
            'subprocess': subprocess,
            'time': time,
            'Path': Path,
            'applescript': applescript,
            'shell': shell,
        }
        
        # Try to import pyautogui
        try:
            import pyautogui
            pyautogui.FAILSAFE = True
            pyautogui.PAUSE = 0.1
            self.exec_globals['pyautogui'] = pyautogui
        except:
            print("⚠️ PyAutoGUI not available")
            
        print("✅ Ready with FULL Mac control!")
        print("="*60 + "\n")
        
    async def speak(self, text: str, wait: bool = True):
        """Speak"""
        print(f"🔊 Genesis: {text}")
        try:
            subprocess.run(['pkill', '-9', 'afplay'], capture_output=True)
            communicate = edge_tts.Communicate(text, 'en-US-GuyNeural')
            await communicate.save('/tmp/supreme.mp3')
            if wait:
                proc = await asyncio.create_subprocess_exec('afplay', '/tmp/supreme.mp3')
                await proc.wait()
            else:
                subprocess.Popen(['afplay', '/tmp/supreme.mp3'])
        except:
            pass
            
    def listen(self) -> str:
        """Listen for voice"""
        try:
            with sr.Microphone() as mic:
                self.recognizer.adjust_for_ambient_noise(mic, duration=0.2)
                print("🎧 Listening...")
                audio = self.recognizer.listen(mic, timeout=10, phrase_time_limit=20)
            print("Processing...")
            return self.recognizer.recognize_google(audio)
        except:
            return ""
            
    def execute(self, code: str):
        """Execute generated code"""
        print(f"\n💻 Code:\n{'-'*40}\n{code}\n{'-'*40}")
        
        try:
            exec(code, self.exec_globals)
            print("✅ Executed!")
            return True
        except Exception as e:
            print(f"❌ Error: {e}")
            traceback.print_exc()
            return False
            
    async def run(self):
        """Main loop"""
        
        await self.speak("Genesis Supreme ready. I have full control of your Mac!", wait=True)
        
        # Show notification
        applescript('display notification "Genesis is ready!" with title "👑 Genesis Supreme"')
        
        print("\n" + "="*60)
        print("👑 FULL MAC CONTROL - SAY ANYTHING:")
        print("   • 'Open Chrome and go to YouTube'")
        print("   • 'Create a folder Projects on desktop'")
        print("   • 'Search for Python tutorials'")
        print("   • 'Play music on Spotify'")
        print("   • 'Take a screenshot'")
        print("   • 'Set volume to 50 percent'")
        print("   • ANYTHING you want!")
        print("   Say 'stop' to exit")
        print("="*60 + "\n")
        
        while self.running:
            try:
                cmd = self.listen()
                if not cmd:
                    continue
                    
                print(f"\n📝 You: {cmd}")
                
                if any(w in cmd.lower() for w in ['stop', 'exit', 'quit', 'goodbye']):
                    await self.speak("Goodbye!", wait=False)
                    break
                    
                # Generate and execute
                say, code = self.brain.generate(cmd)
                
                await self.speak(say, wait=False)
                time.sleep(0.5)
                
                if code and code.strip() != "pass":
                    self.execute(code)
                    
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"Error: {e}")
                
        print("\n✅ Genesis Supreme stopped.")


async def main():
    print("""
    ╔═══════════════════════════════════════════════════════════════════╗
    ║                                                                   ║
    ║     👑 GENESIS SUPREME - FULL MAC CONTROL 👑                      ║
    ║                                                                   ║
    ║     I use AppleScript + Shell + PyAutoGUI for MAXIMUM power.      ║
    ║     I can do ANYTHING on your Mac. Just tell me what to do!       ║
    ║                                                                   ║
    ╚═══════════════════════════════════════════════════════════════════╝
    """)
    
    genesis = GenesisSupreme()
    await genesis.run()


if __name__ == "__main__":
    asyncio.run(main())
