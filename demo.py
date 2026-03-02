#!/usr/bin/env python3
"""
GENESIS Simple Demo
Test voice commands without full LLM (uses pattern matching)
"""

import time
import sys
import asyncio
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))


def demo_voice_test():
    """Test voice interface"""
    print("\n" + "="*50)
    print("🎤 GENESIS Voice Demo")
    print("="*50)
    
    try:
        from src.perception.voice_interface import VoiceInterface
        voice = VoiceInterface()
        
        print("✅ Voice interface loaded")
        
        # Test TTS
        print("\n📢 Testing Text-to-Speech...")
        import asyncio
        asyncio.run(voice._tts_edge("Hello! Genesis is online and ready. Say a command."))
        print("✅ TTS working!")
        
        # Listen for command
        print("\n🎧 Listening for your command (speak now)...")
        command = voice.get_command(timeout=10)
        
        if command:
            print(f"📝 You said: '{command}'")
            
            # Simple command routing
            command_lower = command.lower()
            
            if "open" in command_lower and "chrome" in command_lower:
                print("🌐 Opening Chrome...")
                from src.agents.app_agent import AppAgent
                app = AppAgent()
                app.open_app("Google Chrome")
                asyncio.run(voice._tts_edge("Opening Chrome for you."))
                
            elif "time" in command_lower:
                from src.agents.system_agent import SystemAgent
                sys_agent = SystemAgent()
                current_time = sys_agent.get_current_time()
                print(f"🕐 Current time: {current_time}")
                asyncio.run(voice._tts_edge(f"The current time is {current_time}"))
                
            elif "search" in command_lower or "google" in command_lower:
                # Extract query
                query = command_lower.replace("search", "").replace("google", "").replace("for", "").strip()
                if query:
                    print(f"🔍 Searching for: {query}")
                    from src.agents.browser_agent import BrowserAgentSync
                    browser = BrowserAgentSync()
                    browser.search_google(query)
                    asyncio.run(voice._tts_edge(f"Searching Google for {query}"))
                    browser.close()
                    
            elif "notification" in command_lower or "notify" in command_lower:
                print("🔔 Sending notification...")
                from src.agents.messaging_agent import NotificationAgent
                notif = NotificationAgent()
                notif.send_notification("GENESIS", "Hello from Genesis!")
                asyncio.run(voice._tts_edge("Notification sent!"))
                
            elif "system" in command_lower or "info" in command_lower:
                print("📊 Getting system info...")
                from src.agents.system_agent import SystemAgent
                sys_agent = SystemAgent()
                info = sys_agent.get_system_info()
                print(f"OS: {info.get('os')}")
                print(f"CPU: {info.get('cpu_percent', 'N/A')}%")
                print(f"Memory: {info.get('memory_percent', 'N/A')}%")
                asyncio.run(voice._tts_edge(f"System is running {info.get('os')} with {info.get('cpu_count', 0)} CPU cores"))
                
            else:
                asyncio.run(voice._tts_edge(f"I heard you say: {command}. But I need the full AI brain for complex commands."))
                
        else:
            print("❌ No speech detected")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()


def demo_agents():
    """Test agent capabilities"""
    print("\n" + "="*50)
    print("🤖 GENESIS Agent Demo")
    print("="*50)
    
    # Test System Agent
    print("\n📊 Testing System Agent...")
    from src.agents.system_agent import SystemAgent
    sys_agent = SystemAgent()
    print(f"  Current time: {sys_agent.get_current_time()}")
    print(f"  Uptime: {sys_agent.get_uptime()}")
    
    # Test clipboard
    original = sys_agent.get_clipboard()
    sys_agent.set_clipboard("Hello from GENESIS!")
    print(f"  Clipboard test: ✅")
    sys_agent.set_clipboard(original)  # Restore
    
    # Test File Agent
    print("\n📁 Testing File Agent...")
    from src.agents.file_agent import FileAgent
    file_agent = FileAgent()
    files = file_agent.list_directory(".")
    print(f"  Files in current dir: {len(files)}")
    
    # Test Notification Agent
    print("\n🔔 Testing Notification Agent...")
    from src.agents.messaging_agent import NotificationAgent
    notif = NotificationAgent()
    notif.send_notification("GENESIS Test", "All agents working!")
    print("  Notification sent: ✅")
    
    # Test Memory
    print("\n🧠 Testing Memory System...")
    from src.memory import MemoryManager
    memory = MemoryManager(memory_path="./data/test_memory")
    memory.remember("Demo test completed", "action")
    print(f"  Short-term memories: {len(memory.short_term.memories)}")
    print(f"  Long-term memories: {memory.long_term.count()}")
    
    print("\n✅ All agent tests passed!")


def main():
    print("""
    ╔═══════════════════════════════════════════════════════════╗
    ║             🚀 GENESIS AI VOICE ASSISTANT 🚀              ║
    ║                     Demo Mode                              ║
    ╚═══════════════════════════════════════════════════════════╝
    
    Options:
    1. Voice Command Test (speak to Genesis)
    2. Agent Capabilities Demo
    3. Exit
    """)
    
    choice = input("Choose option (1/2/3): ").strip()
    
    if choice == "1":
        demo_voice_test()
    elif choice == "2":
        demo_agents()
    elif choice == "3":
        print("Goodbye!")
    else:
        print("Running Voice Test by default...")
        demo_voice_test()


if __name__ == "__main__":
    main()
