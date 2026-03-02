#!/usr/bin/env python3
"""
GENESIS - AI Voice Assistant
Main entry point

Usage:
    python main.py              # Start voice assistant
    python main.py --test       # Run in test mode
    python main.py --help       # Show help
"""

import sys
import argparse
from loguru import logger


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description="GENESIS - AI Voice Assistant")
    parser.add_argument("--test", action="store_true", help="Run in test mode")
    parser.add_argument("--command", "-c", type=str, help="Execute single command")
    parser.add_argument("--no-voice", action="store_true", help="Disable voice (text only)")
    args = parser.parse_args()
    
    print("""
    ╔═══════════════════════════════════════════════════════════╗
    ║                                                           ║
    ║     ██████╗ ███████╗███╗   ██╗███████╗███████╗██╗███████╗ ║
    ║    ██╔════╝ ██╔════╝████╗  ██║██╔════╝██╔════╝██║██╔════╝ ║
    ║    ██║  ███╗█████╗  ██╔██╗ ██║█████╗  ███████╗██║███████╗ ║
    ║    ██║   ██║██╔══╝  ██║╚██╗██║██╔══╝  ╚════██║██║╚════██║ ║
    ║    ╚██████╔╝███████╗██║ ╚████║███████╗███████║██║███████║ ║
    ║     ╚═════╝ ╚══════╝╚═╝  ╚═══╝╚══════╝╚══════╝╚═╝╚══════╝ ║
    ║                                                           ║
    ║        AI Voice Assistant - Control Your Computer         ║
    ║                      100% FREE                            ║
    ╚═══════════════════════════════════════════════════════════╝
    """)
    
    if args.test:
        run_test_mode()
        return
        
    if args.command:
        run_single_command(args.command)
        return
        
    # Start normal mode
    try:
        from src.core.orchestrator import Orchestrator
        
        orchestrator = Orchestrator()
        orchestrator.start()
        
    except KeyboardInterrupt:
        logger.info("Shutting down...")
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        sys.exit(1)


def run_test_mode():
    """Run in test mode - test each component"""
    print("\n🧪 Running in TEST MODE\n")
    
    # Test 1: Configuration
    print("━" * 50)
    print("1️⃣  Testing Configuration...")
    try:
        from src.core.config import config
        print(f"   ✅ Config loaded")
        print(f"   - AI Provider: {config.ai.provider}")
        print(f"   - Wake word: {config.voice.wake_word}")
    except Exception as e:
        print(f"   ❌ Config error: {e}")
        
    # Test 2: AI Brain
    print("\n" + "━" * 50)
    print("2️⃣  Testing AI Brain...")
    try:
        from src.cognitive.ai_brain import AIBrain
        brain = AIBrain()
        
        # Test command
        result = brain.process_command("open chrome")
        print(f"   ✅ AI Brain working")
        print(f"   - Intent: {result.get('intent', 'unknown')}")
        print(f"   - Steps: {len(result.get('steps', []))}")
    except Exception as e:
        print(f"   ❌ AI Brain error: {e}")
        
    # Test 3: Vision
    print("\n" + "━" * 50)
    print("3️⃣  Testing Vision System...")
    try:
        from src.perception.vision_system import VisionSystem
        vision = VisionSystem()
        
        screenshot = vision.capture_screen()
        if screenshot:
            print(f"   ✅ Screenshot captured: {screenshot.size}")
        
        text = vision.extract_text(screenshot)
        print(f"   ✅ OCR: Found {len(text)} characters")
    except Exception as e:
        print(f"   ❌ Vision error: {e}")
        
    # Test 4: Controller
    print("\n" + "━" * 50)
    print("4️⃣  Testing Controller...")
    try:
        from src.execution.controller import UniversalController
        controller = UniversalController()
        print(f"   ✅ Controller ready")
        print(f"   - Screen: {controller.screen_width}x{controller.screen_height}")
    except Exception as e:
        print(f"   ❌ Controller error: {e}")
        
    print("\n" + "━" * 50)
    print("✅ Test complete!\n")


def run_single_command(command: str):
    """Execute a single command"""
    print(f"\n📝 Executing: {command}\n")
    
    try:
        from src.core.orchestrator import Orchestrator
        
        orchestrator = Orchestrator()
        result = orchestrator.process_single_command(command)
        
        print(f"\n✅ Executed: {result.get('intent', 'unknown')}")
        
    except Exception as e:
        logger.error(f"Command failed: {e}")


if __name__ == "__main__":
    main()
