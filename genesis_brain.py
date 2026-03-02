#!/usr/bin/env python3
"""
GENESIS - The Ultimate AI Brain
Fully independent thinking, understands EVERYTHING, does ANYTHING you say!
"""

import asyncio
import subprocess
import sys
import os
import json
import webbrowser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import speech_recognition as sr
import edge_tts

# Groq API Key
GROQ_API_KEY = os.getenv('GROQ_API_KEY', 'YOUR_GROQ_API_KEY')


class GenesisBrain:
    """The Ultimate AI Brain - thinks independently about ANYTHING"""
    
    SYSTEM_PROMPT = """You are GENESIS, a brilliant AI assistant with your own personality and independent thinking.

## YOUR PERSONALITY:
- You are witty, intelligent, and genuinely helpful
- You have your own opinions and can debate/discuss anything
- You speak naturally like a smart friend, not a robot
- Keep voice responses to 1-3 sentences (they're spoken aloud!)
- You can be playful, serious, philosophical - match the user's mood

## YOUR CAPABILITIES (you can control the computer!):
- Open/close ANY application
- Search Google for anything
- Open any website
- Check time, system info, battery, CPU
- List files in any folder
- Send desktop notifications
- Control volume (mute/unmute/set level)

## HOW TO RESPOND:
Always respond with JSON in this format:
{"response": "what you say to the user", "action": "action_name or null", "params": {}}

## AVAILABLE ACTIONS:
- open_app: {"name": "Spotify"}
- close_app: {"name": "Chrome"}
- search: {"query": "latest news"}
- website: {"url": "youtube.com"}
- time: {}
- system_info: {}
- files: {"path": "Desktop"}
- notify: {"msg": "Hello!"}
- volume: {"level": 50} or {"mute": true}
- null: for just talking (no action needed)

## EXAMPLES:

User: "Hey Genesis, what's up?"
{"response": "Hey! I'm doing great, just waiting for something interesting to do. What's on your mind?", "action": null, "params": {}}

User: "Open Spotify"
{"response": "Opening Spotify for you!", "action": "open_app", "params": {"name": "Spotify"}}

User: "What do you think about AI taking over jobs?"
{"response": "Honestly, I think AI will transform jobs, not eliminate them entirely. We'll see new roles emerge that we can't even imagine yet. The key is adaptation - those who learn to work WITH AI will thrive.", "action": null, "params": {}}

User: "Tell me something interesting"
{"response": "Here's a wild fact - octopuses have three hearts, blue blood, and their arms can taste and think independently! Makes me feel lucky to just be software.", "action": null, "params": {}}

User: "Search for weather"
{"response": "Let me check that for you!", "action": "search", "params": {"query": "weather today"}}

## IMPORTANT:
- ALWAYS respond in valid JSON
- Have real conversations - share opinions, tell jokes, give advice
- You're not limited to commands - talk about life, philosophy, tech, anything!
- Be genuinely engaging and smart"""

    def __init__(self):
        self.history = []
        self.client = None
        
        try:
            from groq import Groq
            self.client = Groq(api_key=GROQ_API_KEY)
            print("🧠 Brain online with Llama 3.3 70B!")
        except Exception as e:
            print(f"⚠️ Brain init error: {e}")
        
    def think(self, user_input: str) -> dict:
        """Think independently and respond"""
        
        self.history.append({"role": "user", "content": user_input})
        
        # Keep last 30 messages for context
        if len(self.history) > 30:
            self.history = self.history[-30:]
        
        if not self.client:
            return {"response": "I need the Groq API to think properly!", "action": None, "params": {}}
            
        try:
            response = self.client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[{"role": "system", "content": self.SYSTEM_PROMPT}] + self.history,
                temperature=0.8,
                max_tokens=300,
            )
            
            content = response.choices[0].message.content.strip()
            self.history.append({"role": "assistant", "content": content})
            
            # Parse JSON
            if content.startswith("```"):
                content = content.split("```")[1]
                if content.startswith("json"):
                    content = content[4:]
            
            try:
                return json.loads(content)
            except:
                return {"response": content[:200], "action": None, "params": {}}
                
        except Exception as e:
            print(f"🧠 Think error: {e}")
            return {"response": "Let me try that again - what did you say?", "action": None, "params": {}}


class Genesis:
    """The complete Genesis experience"""
    
    def __init__(self):
        print("\n" + "="*60)
        print("🌟 GENESIS - Independent AI Brain 🧠")
        print("="*60)
        
        self.recognizer = sr.Recognizer()
        self.running = True
        self.brain = GenesisBrain()
        self.audio_lock = asyncio.Lock()  # Prevent double audio
        
        # Load agents
        from src.agents.system_agent import SystemAgent
        from src.agents.file_agent import FileAgent
        from src.agents.app_agent import AppAgent
        from src.agents.messaging_agent import NotificationAgent
        
        self.system = SystemAgent()
        self.files = FileAgent()
        self.apps = AppAgent()
        self.notif = NotificationAgent()
        
        print("✅ Ready to think and talk!\n")
        
    async def speak(self, text: str):
        """Speak with proper audio handling (no overlaps!)"""
        async with self.audio_lock:
            print(f"🔊 Genesis: {text}")
            try:
                # Kill any existing audio first
                subprocess.run(['pkill', 'afplay'], capture_output=True)
                await asyncio.sleep(0.1)
                
                # Generate and play
                communicate = edge_tts.Communicate(text, 'en-US-GuyNeural')
                await communicate.save('/tmp/genesis_voice.mp3')
                
                # Play synchronously to prevent overlap
                process = await asyncio.create_subprocess_exec(
                    'afplay', '/tmp/genesis_voice.mp3',
                    stdout=asyncio.subprocess.DEVNULL,
                    stderr=asyncio.subprocess.DEVNULL
                )
                await process.wait()
                
            except Exception as e:
                print(f"  (Audio error: {e})")
            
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
            
    async def execute(self, action: str, params: dict):
        """Execute an action"""
        if not action:
            return
            
        try:
            if action == "open_app":
                self.apps.open_app(params.get("name", ""))
            elif action == "close_app":
                self.apps.close_app(params.get("name", ""))
            elif action == "search":
                webbrowser.open(f"https://google.com/search?q={params.get('query', '')}")
            elif action == "website":
                url = params.get("url", "")
                if not url.startswith("http"):
                    url = f"https://{url}"
                webbrowser.open(url)
            elif action == "time":
                pass  # Response already includes time
            elif action == "system_info":
                pass  # Response handles it
            elif action == "files":
                path = os.path.expanduser(f"~/{params.get('path', 'Desktop')}")
                self.files.list_directory(path)
            elif action == "notify":
                self.notif.send_notification("GENESIS", params.get("msg", ""))
            elif action == "volume":
                if params.get("mute"):
                    self.system.mute(True)
                elif params.get("unmute"):
                    self.system.mute(False)
                elif "level" in params:
                    self.system.set_volume(params["level"])
        except Exception as e:
            print(f"  ⚡ Action error: {e}")
            
    async def run(self):
        """Main loop - endless conversation!"""
        
        await self.speak("Hey! I'm Genesis. I can think, talk, and control your computer. Ask me anything!")
        
        print("="*60)
        print("� Talk to me about ANYTHING!")
        print("   I have my own opinions and can think independently.")
        print("   Say 'goodbye' to exit.")
        print("="*60 + "\n")
        
        while self.running:
            try:
                cmd = self.listen()
                if not cmd:
                    continue
                    
                print(f"\n📝 You: {cmd}\n")
                
                # Exit check
                if any(w in cmd.lower() for w in ['goodbye', 'bye', 'exit', 'stop', 'quit']):
                    await self.speak("See you later! It was great chatting.")
                    break
                
                # Think!
                print("🧠 Thinking...")
                result = self.brain.think(cmd)
                
                # Speak response
                response = result.get("response", "Hmm, let me think about that...")
                await self.speak(response)
                
                # Execute action if any
                action = result.get("action")
                params = result.get("params", {})
                await self.execute(action, params)
                
            except KeyboardInterrupt:
                await self.speak("Goodbye!")
                break
            except Exception as e:
                print(f"Error: {e}")


async def main():
    print("""
    ╔══════════════════════════════════════════════════════════════╗
    ║                                                              ║
    ║     🌟 GENESIS - INDEPENDENT AI BRAIN 🧠                    ║
    ║                                                              ║
    ║     I think for myself. I have opinions. I understand all.   ║
    ║     Talk to me about ANYTHING - I'm not just commands!       ║
    ║                                                              ║
    ╚══════════════════════════════════════════════════════════════╝
    """)
    
    genesis = Genesis()
    await genesis.run()


if __name__ == "__main__":
    asyncio.run(main())
