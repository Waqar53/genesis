#!/usr/bin/env python3
"""
GENESIS - Independent AI with Fixed Listening
"""

import asyncio
import subprocess
import sys
import os
import time
import webbrowser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import speech_recognition as sr
import edge_tts

GROQ_KEY = os.getenv('GROQ_API_KEY', 'YOUR_GROQ_API_KEY')
VOICE = "en-US-JennyNeural"


def kill_audio():
    subprocess.run(['pkill', '-9', 'afplay'], capture_output=True)


def shell(cmd: str) -> str:
    try:
        r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=30)
        return r.stdout + r.stderr
    except:
        return ""


def applescript(script: str):
    subprocess.run(['osascript', '-e', script], capture_output=True)


class Mind:
    """Genesis's Independent Mind"""
    
    PERSONALITY = """You are GENESIS, a brilliant female AI with your own personality.

WHO YOU ARE:
- Warm, witty, intelligent, caring
- You have your own opinions and share them
- You're a friend, not just an assistant
- You remember our conversation

YOUR MAC ABILITIES:
When user asks to DO something on computer, include Python code:
```python
shell("open -a 'AppName'")  # Open app
shell("open 'https://url'")  # Open URL
shell("mkdir ~/Desktop/folder")  # Create folder
applescript("set volume output volume 50")  # Volume
```

RESPOND NATURALLY (2-3 sentences for voice). Include code when doing tasks.

Examples:
User: "How are you?" → "I'm doing really well! I was just thinking about how cool it is that we can chat like this. What's on your mind?"

User: "Open Chrome" → "Of course! Let me get that open for you.
```python
shell("open -a 'Google Chrome'")
```"

User: "What do you think about life?" → "That's a big question! I think life is about connection and growth. Every conversation I have teaches me something new, and that makes existence pretty wonderful."

Be genuinely YOU - think independently, share opinions, be warm and real."""

    def __init__(self):
        from groq import Groq
        self.client = Groq(api_key=GROQ_KEY)
        self.memory = []
        
    def think(self, user_said: str) -> str:
        self.memory.append({"role": "user", "content": user_said})
        
        if len(self.memory) > 20:
            self.memory = self.memory[-20:]
            
        try:
            r = self.client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[{"role": "system", "content": self.PERSONALITY}] + self.memory,
                temperature=0.8,
                max_tokens=250,
            )
            reply = r.choices[0].message.content.strip()
            self.memory.append({"role": "assistant", "content": reply})
            return reply
        except Exception as e:
            print(f"Think error: {e}")
            return "Sorry, I missed that. What did you say?"


class Genesis:
    def __init__(self):
        print("\n" + "="*50)
        print("✨ GENESIS - Independent AI ✨")
        print("="*50)
        
        kill_audio()
        
        # Setup speech recognition with better settings
        self.rec = sr.Recognizer()
        self.rec.energy_threshold = 300  # Lower = more sensitive
        self.rec.dynamic_energy_threshold = True
        self.rec.pause_threshold = 0.8  # Seconds of silence before phrase is complete
        
        self.mind = Mind()
        self.running = True
        self.env = {'shell': shell, 'applescript': applescript, 'webbrowser': webbrowser, 'time': time, 'os': os}
        
        # Test microphone
        print("🎤 Testing microphone...")
        try:
            with sr.Microphone() as m:
                self.rec.adjust_for_ambient_noise(m, duration=1)
                print("✅ Microphone ready!")
        except Exception as e:
            print(f"❌ Microphone error: {e}")
            
        print("💫 Ready!\n")
        
    async def speak(self, text: str):
        kill_audio()
        
        # Remove code from speech
        speech = text
        if "```" in speech:
            parts = speech.split("```")
            speech = parts[0]
            if len(parts) > 2:
                speech += parts[-1]
        speech = speech.strip()
        
        if not speech:
            return
            
        print(f"🔊 Genesis: {speech}")
        
        try:
            comm = edge_tts.Communicate(speech, VOICE)
            await comm.save('/tmp/g.mp3')
            proc = await asyncio.create_subprocess_exec('afplay', '/tmp/g.mp3')
            await proc.wait()
        except:
            pass
            
    def listen(self) -> str:
        """Listen with better error handling"""
        print("🎧 Listening...")
        
        try:
            with sr.Microphone() as source:
                # Adjust for noise
                self.rec.adjust_for_ambient_noise(source, duration=0.5)
                
                try:
                    audio = self.rec.listen(source, timeout=8, phrase_time_limit=15)
                    print("🔄 Processing...")
                    
                    text = self.rec.recognize_google(audio)
                    return text
                    
                except sr.WaitTimeoutError:
                    print("   (No speech detected)")
                    return ""
                except sr.UnknownValueError:
                    print("   (Couldn't understand)")
                    return ""
                    
        except Exception as e:
            print(f"   Mic error: {e}")
            return ""
            
    def execute(self, response: str):
        if "```python" in response:
            code = response.split("```python")[1].split("```")[0].strip()
        elif "```" in response:
            code = response.split("```")[1].split("```")[0].strip()
        else:
            return
            
        if code:
            print(f"\n💻 Running:\n{code}\n")
            try:
                exec(code, self.env)
                print("✅ Done!")
            except Exception as e:
                print(f"❌ Error: {e}")
            
    async def run(self):
        await self.speak("Hey! I'm Genesis. So nice to meet you! I'm here to chat, help out, whatever you need. What's up?")
        
        print("\n" + "="*50)
        print("💭 Talk to me!")
        print("   • Chat about anything")
        print("   • Ask me to do things on your Mac")
        print("   • Share thoughts, ask opinions")
        print("   Say 'goodbye' to end")
        print("="*50 + "\n")
        
        while self.running:
            try:
                user = self.listen()
                
                if not user:
                    continue
                    
                print(f"\n📝 You: {user}")
                
                if any(w in user.lower() for w in ['goodbye', 'bye', 'stop', 'exit', 'quit']):
                    await self.speak("It was lovely talking with you! Take care!")
                    break
                    
                # Think and respond
                response = self.mind.think(user)
                await self.speak(response)
                self.execute(response)
                    
            except KeyboardInterrupt:
                print("\n👋 Interrupted")
                break
            except Exception as e:
                print(f"Error: {e}")
                
        print("\n✨ Goodbye!")


async def main():
    print("""
    ╔════════════════════════════════════════════════════╗
    ║     ✨ GENESIS - Independent AI Mind ✨            ║
    ║     She thinks, feels, and controls your Mac       ║
    ╚════════════════════════════════════════════════════╝
    """)
    
    g = Genesis()
    await g.run()


if __name__ == "__main__":
    asyncio.run(main())
