#!/usr/bin/env python3
"""
GENESIS GODMODE - Text Input Version (for testing without microphone)

Run this to test Genesis Godmode with typed commands instead of voice.
"""

import asyncio
import subprocess
import sys
import os
import json
import time
import re
import webbrowser
import traceback
from pathlib import Path
from typing import Tuple, Optional, Dict, Any
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent))

import pyautogui

# Safety settings
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.1

# Import the core components from genesis_godmode
from genesis_godmode import GodmodeBrain, UnrestrictedExecutor

# Groq API
GROQ_API_KEY = os.getenv('GROQ_API_KEY', 'YOUR_GROQ_API_KEY')


class GenesisGodmodeText:
    """Text-input version of Genesis Godmode for testing"""
    
    def __init__(self):
        print("\n" + "═" * 70)
        print("⚡ GENESIS GODMODE - TEXT MODE ⚡")
        print("═" * 70)
        
        self.brain = GodmodeBrain()
        self.executor = UnrestrictedExecutor()
        self.running = True
        
        # Import agents
        try:
            from src.agents.app_agent import AppAgent
            from src.agents.file_agent import FileAgent
            from src.agents.system_agent import SystemAgent
            self.app_agent = AppAgent()
            self.file_agent = FileAgent()
            self.system_agent = SystemAgent()
        except:
            self.app_agent = None
            self.file_agent = None
            self.system_agent = None
            
        self.context = self._build_context()
        print("✅ GODMODE READY - Type your commands!")
        print("═" * 70 + "\n")
        
    def _build_context(self) -> Dict[str, Any]:
        """Build execution context"""
        genesis = self
        
        def speak(text: str):
            print(f"🔊 Genesis: {text}")
            
        def wait(seconds: float):
            time.sleep(seconds)
            
        def run_shell(command: str) -> str:
            return genesis.executor.execute_shell(command)
            
        def run_applescript(script: str) -> str:
            return genesis.executor.execute_applescript(script)
            
        def get_screen_size() -> Tuple[int, int]:
            return pyautogui.size()
            
        def open_app_spotlight(app_name: str):
            pyautogui.hotkey('command', 'space')
            time.sleep(0.5)
            pyautogui.write(app_name, interval=0.02)
            time.sleep(0.3)
            pyautogui.press('enter')
            time.sleep(1)
            
        return {
            'os': os,
            'sys': sys,
            'subprocess': subprocess,
            'time': time,
            'datetime': datetime,
            'Path': Path,
            'json': json,
            're': re,
            'webbrowser': webbrowser,
            'pyautogui': pyautogui,
            'speak': speak,
            'wait': wait,
            'run_shell': run_shell,
            'run_applescript': run_applescript,
            'get_screen_size': get_screen_size,
            'open_app_spotlight': open_app_spotlight,
            'app_agent': self.app_agent,
            'file_agent': self.file_agent,
            'system_agent': self.system_agent,
        }
        
    def execute_command(self, command: str, retry_count: int = 0) -> bool:
        """Execute a command with self-healing"""
        max_retries = 2
        
        context = ""
        if retry_count > 0:
            context = f"Previous attempt failed. Retry {retry_count}. Try different approach."
            
        print("\n🧠 Thinking...")
        result = self.brain.think(command, context)
        
        print(f"💭 {result.get('thinking', '')}")
        
        # Print response
        speak_text = result.get("speak", "")
        if speak_text:
            print(f"🔊 Genesis: {speak_text}")
            
        # Check dangerous
        if result.get("dangerous", False) and retry_count == 0:
            confirm = input("⚠️  This is a sensitive operation. Proceed? (yes/no): ")
            if confirm.lower() not in ['yes', 'y']:
                print("Cancelled.")
                return True
                
        # Execute code
        code = result.get("code", "")
        if code:
            success, error = self.executor.execute_python(code, self.context)
            
            if not success and retry_count < max_retries:
                print(f"⚠️ Retrying... ({retry_count + 1}/{max_retries})")
                return self.execute_command(
                    f"{command}\n\nError: {error}. Try different code.",
                    retry_count + 1
                )
                
            return success
            
        return True
        
    def run(self):
        """Main loop - text input"""
        print("═" * 70)
        print("Type any command. Examples:")
        print("  • 'Open Safari'")
        print("  • 'Create a folder called Test on Desktop'")
        print("  • 'What files are on my Desktop?'")
        print("  • 'Take a screenshot'")
        print("  • 'Search Google for weather'")
        print("")
        print("Type 'exit' to quit")
        print("═" * 70 + "\n")
        
        while self.running:
            try:
                cmd = input("📝 You: ").strip()
                
                if not cmd:
                    continue
                    
                if cmd.lower() in ['exit', 'quit', 'bye']:
                    print("👋 Goodbye!")
                    break
                    
                self.execute_command(cmd)
                print("")
                
            except KeyboardInterrupt:
                print("\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"Error: {e}")
                traceback.print_exc()


def main():
    print("""
    ╔═══════════════════════════════════════════════════════════════════╗
    ║                                                                   ║
    ║     ⚡ GENESIS GODMODE - TEXT INPUT MODE ⚡                       ║
    ║                                                                   ║
    ║     Test Genesis with typed commands (no microphone needed)       ║
    ║                                                                   ║
    ╚═══════════════════════════════════════════════════════════════════╝
    """)
    
    genesis = GenesisGodmodeText()
    genesis.run()


if __name__ == "__main__":
    main()
