#!/usr/bin/env python3
"""
GENESIS - Full Conversational Voice AI
Talk naturally and it will understand and execute ANY command
"""

import asyncio
import subprocess
import sys
import os
import json
import re
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import speech_recognition as sr
import edge_tts

# Suppress warnings
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"

class GenesisAI:
    """Fully conversational AI voice assistant"""
    
    def __init__(self):
        print("\n" + "="*60)
        print("🚀 GENESIS AI - Initializing...")
        print("="*60)
        
        self.recognizer = sr.Recognizer()
        self.is_running = True
        self.conversation_history = []
        
        # Load agents
        self._load_agents()
        
        # Check if Ollama is available
        self.ollama_available = self._check_ollama()
        
        # Use Groq as fallback if needed
        self.groq_key = os.getenv('GROQ_API_KEY', '')
        
        print("✅ GENESIS Ready!")
        print("="*60 + "\n")
        
    def _load_agents(self):
        """Load all available agents"""
        print("📦 Loading agents...")
        
        from src.agents.system_agent import SystemAgent
        from src.agents.file_agent import FileAgent
        from src.agents.app_agent import AppAgent
        from src.agents.messaging_agent import NotificationAgent
        
        self.system_agent = SystemAgent()
        self.file_agent = FileAgent()
        self.app_agent = AppAgent()
        self.notification_agent = NotificationAgent()
        
        print("  ✅ System, File, App, Notification agents loaded")
        
    def _check_ollama(self):
        """Check if Ollama is available with a model"""
        try:
            result = subprocess.run(['ollama', 'list'], capture_output=True, text=True, timeout=5)
            if result.returncode == 0 and 'llama' in result.stdout.lower():
                print("  ✅ Ollama available with model")
                return True
        except:
            pass
        print("  ⚠️ Ollama not available - using pattern matching")
        return False
        
    async def speak(self, text: str):
        """Text-to-speech"""
        print(f"🔊 Genesis: {text}")
        try:
            communicate = edge_tts.Communicate(text, 'en-US-GuyNeural')
            await communicate.save('/tmp/genesis_speech.mp3')
            subprocess.run(['afplay', '/tmp/genesis_speech.mp3'], capture_output=True)
        except Exception as e:
            print(f"  (TTS error: {e})")
            
    def listen(self, timeout: int = 8) -> str:
        """Listen for voice input"""
        try:
            with sr.Microphone() as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=0.3)
                print("🎧 Listening...")
                audio = self.recognizer.listen(source, timeout=timeout, phrase_time_limit=15)
                
            print("🔄 Processing...")
            text = self.recognizer.recognize_google(audio)
            return text
        except sr.WaitTimeoutError:
            return ""
        except sr.UnknownValueError:
            return ""
        except Exception as e:
            print(f"  (Listen error: {e})")
            return ""
            
    async def understand_and_execute(self, command: str):
        """Understand the command and execute appropriate action"""
        
        cmd_lower = command.lower()
        
        # Store in conversation history
        self.conversation_history.append({"role": "user", "content": command})
        
        # ============ APP CONTROL ============
        if any(word in cmd_lower for word in ['open', 'launch', 'start', 'run']):
            # Extract app name
            apps = {
                'chrome': 'Google Chrome',
                'browser': 'Google Chrome', 
                'safari': 'Safari',
                'firefox': 'Firefox',
                'finder': 'Finder',
                'terminal': 'Terminal',
                'code': 'Visual Studio Code',
                'vscode': 'Visual Studio Code',
                'spotify': 'Spotify',
                'slack': 'Slack',
                'discord': 'Discord',
                'notes': 'Notes',
                'messages': 'Messages',
                'mail': 'Mail',
                'calendar': 'Calendar',
                'photos': 'Photos',
                'music': 'Music',
                'settings': 'System Preferences',
                'preferences': 'System Preferences',
            }
            
            for key, app_name in apps.items():
                if key in cmd_lower:
                    success = self.app_agent.open_app(app_name)
                    if success:
                        await self.speak(f"Opening {app_name}")
                    else:
                        await self.speak(f"Could not open {app_name}")
                    return
                    
            # Try to extract custom app name
            match = re.search(r'(?:open|launch|start|run)\s+(.+)', cmd_lower)
            if match:
                app_name = match.group(1).strip()
                success = self.app_agent.open_app(app_name)
                await self.speak(f"Opening {app_name}" if success else f"Could not find {app_name}")
                return
                
        # ============ CLOSE APPS ============
        elif any(word in cmd_lower for word in ['close', 'quit', 'exit', 'kill']):
            apps = ['chrome', 'safari', 'firefox', 'spotify', 'slack', 'discord', 'terminal', 'finder']
            for app in apps:
                if app in cmd_lower:
                    self.app_agent.close_app(app.title())
                    await self.speak(f"Closing {app}")
                    return
                    
        # ============ TIME & DATE ============
        elif any(word in cmd_lower for word in ['time', 'date', 'day', "what's the time", 'clock']):
            current_time = self.system_agent.get_current_time()
            await self.speak(f"The current time is {current_time}")
            return
            
        # ============ SYSTEM INFO ============
        elif any(word in cmd_lower for word in ['system', 'cpu', 'memory', 'ram', 'battery', 'info']):
            info = self.system_agent.get_system_info()
            
            if 'battery' in cmd_lower:
                battery = self.system_agent.get_battery_status()
                if battery:
                    await self.speak(f"Battery is at {battery['percent']}%")
                else:
                    await self.speak("Battery status not available")
            elif 'cpu' in cmd_lower:
                await self.speak(f"CPU usage is at {info.get('cpu_percent', 0)}%")
            elif 'memory' in cmd_lower or 'ram' in cmd_lower:
                await self.speak(f"Memory usage is at {info.get('memory_percent', 0)}%")
            else:
                await self.speak(f"You're running {info.get('os')} with {info.get('cpu_count', 0)} CPU cores. CPU is at {info.get('cpu_percent', 0)}%")
            return
            
        # ============ FILE OPERATIONS ============
        elif any(word in cmd_lower for word in ['files', 'folder', 'list', 'show', 'desktop', 'documents']):
            
            if 'desktop' in cmd_lower:
                path = os.path.expanduser('~/Desktop')
            elif 'documents' in cmd_lower:
                path = os.path.expanduser('~/Documents')
            elif 'downloads' in cmd_lower:
                path = os.path.expanduser('~/Downloads')
            else:
                path = os.path.expanduser('~')
                
            files = self.file_agent.list_directory(path)
            count = len(files)
            await self.speak(f"Found {count} items in that folder")
            
            # Say first few files
            if count > 0:
                first_files = [f['name'] for f in files[:3]]
                await self.speak(f"Including: {', '.join(first_files)}")
            return
            
        # ============ NOTIFICATIONS ============
        elif any(word in cmd_lower for word in ['notification', 'notify', 'alert', 'reminder']):
            # Extract message
            match = re.search(r'(?:saying|with|message)\s+(.+)', cmd_lower)
            message = match.group(1) if match else "Genesis notification"
            
            self.notification_agent.send_notification("GENESIS", message)
            await self.speak("Notification sent!")
            return
            
        # ============ VOLUME CONTROL ============
        elif any(word in cmd_lower for word in ['volume', 'mute', 'unmute', 'louder', 'quieter']):
            if 'mute' in cmd_lower:
                self.system_agent.mute(True)
                await self.speak("Muted")
            elif 'unmute' in cmd_lower:
                self.system_agent.mute(False)
                await self.speak("Unmuted")
            elif any(word in cmd_lower for word in ['up', 'louder', 'higher']):
                self.system_agent.set_volume(80)
                await self.speak("Volume increased")
            elif any(word in cmd_lower for word in ['down', 'quieter', 'lower']):
                self.system_agent.set_volume(30)
                await self.speak("Volume decreased")
            return
            
        # ============ CLIPBOARD ============
        elif 'clipboard' in cmd_lower or 'copy' in cmd_lower or 'paste' in cmd_lower:
            if 'what' in cmd_lower or 'show' in cmd_lower or 'read' in cmd_lower:
                content = self.system_agent.get_clipboard()
                if content:
                    short = content[:100] + "..." if len(content) > 100 else content
                    await self.speak(f"Clipboard contains: {short}")
                else:
                    await self.speak("Clipboard is empty")
            return
            
        # ============ SEARCH (Browser) ============
        elif any(word in cmd_lower for word in ['search', 'google', 'look up', 'find online']):
            # Extract search query
            query = cmd_lower
            for word in ['search', 'google', 'look up', 'find online', 'for', 'search for']:
                query = query.replace(word, '')
            query = query.strip()
            
            if query:
                # Open browser with search
                import webbrowser
                webbrowser.open(f"https://www.google.com/search?q={query}")
                await self.speak(f"Searching Google for {query}")
            else:
                await self.speak("What would you like me to search for?")
            return
            
        # ============ WEBSITE NAVIGATION ============
        elif any(word in cmd_lower for word in ['go to', 'visit', 'open website', 'navigate to']):
            # Extract URL
            match = re.search(r'(?:go to|visit|navigate to|open)\s+(?:website\s+)?(.+)', cmd_lower)
            if match:
                site = match.group(1).strip()
                # Add common domains
                if not site.startswith('http') and '.' not in site:
                    site = f"https://www.{site}.com"
                elif not site.startswith('http'):
                    site = f"https://{site}"
                    
                import webbrowser
                webbrowser.open(site)
                await self.speak(f"Opening {site}")
            return
            
        # ============ GREETINGS ============
        elif any(word in cmd_lower for word in ['hello', 'hi', 'hey', 'good morning', 'good afternoon', 'good evening']):
            await self.speak("Hello! How can I help you?")
            return
            
        # ============ WHAT CAN YOU DO ============
        elif any(phrase in cmd_lower for phrase in ['what can you do', 'help', 'capabilities', 'commands']):
            await self.speak("I can open and close apps, search the web, show files, check system info, send notifications, control volume, and much more. Just ask!")
            return
            
        # ============ STOP / EXIT ============
        elif any(word in cmd_lower for word in ['stop', 'exit', 'quit', 'goodbye', 'bye', 'shut down', 'turn off']):
            await self.speak("Goodbye! See you next time.")
            self.is_running = False
            return
            
        # ============ THANK YOU ============
        elif any(word in cmd_lower for word in ['thank', 'thanks', 'appreciate']):
            await self.speak("You're welcome!")
            return
            
        # ============ DEFAULT - Try AI or acknowledge ============
        else:
            # If Ollama available, try to use it for complex understanding
            if self.ollama_available:
                response = self._query_ollama(command)
                await self.speak(response)
            else:
                await self.speak(f"I heard: {command}. I can open apps, search Google, check time, show files, and more. Try being more specific!")
                
    def _query_ollama(self, prompt: str) -> str:
        """Query Ollama for natural language understanding"""
        try:
            import ollama
            
            system_prompt = """You are GENESIS, a helpful AI voice assistant. 
            Give brief, spoken responses (1-2 sentences max).
            If asked to do something you can't do directly, explain what the user should say instead."""
            
            response = ollama.chat(model='llama3.2:1b', messages=[
                {'role': 'system', 'content': system_prompt},
                {'role': 'user', 'content': prompt}
            ])
            
            return response['message']['content']
        except Exception as e:
            return f"I understood: {prompt}. But I need a specific command to help you."
            
    async def run(self):
        """Main conversation loop"""
        await self.speak("Genesis is ready. Talk to me!")
        
        print("\n" + "="*60)
        print("💡 Try saying:")
        print("   • 'Open Chrome'")
        print("   • 'What time is it'")
        print("   • 'Search for weather'")
        print("   • 'Show my desktop files'")
        print("   • 'Send a notification'")
        print("   • 'Check CPU usage'")
        print("   • 'Goodbye' to exit")
        print("="*60 + "\n")
        
        while self.is_running:
            try:
                command = self.listen()
                
                if command:
                    print(f"\n📝 You: {command}")
                    await self.understand_and_execute(command)
                    print()
                    
            except KeyboardInterrupt:
                await self.speak("Goodbye!")
                break
            except Exception as e:
                print(f"Error: {e}")
                
        print("\n✅ Genesis stopped.")


async def main():
    print("""
    ╔════════════════════════════════════════════════════════════╗
    ║          🌟 GENESIS - Conversational AI Assistant 🌟        ║
    ║                                                            ║
    ║  Talk naturally! Say anything and I'll understand.         ║
    ║  Say 'goodbye' or press Ctrl+C to exit.                    ║
    ╚════════════════════════════════════════════════════════════╝
    """)
    
    genesis = GenesisAI()
    await genesis.run()


if __name__ == "__main__":
    asyncio.run(main())
